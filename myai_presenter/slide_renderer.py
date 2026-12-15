"""Render each slide to a 1920x1080 PNG.

Preferred path: LibreOffice converts the .pptx to PDF, then PyMuPDF rasterises
each page. If LibreOffice is not installed, a plain text-only slide is drawn
with Pillow so the rest of the pipeline still works.
"""

from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .pptx_reader import SlideContent

WIDTH, HEIGHT = 1920, 1080


def _fit_to_canvas(img: Image.Image) -> Image.Image:
    """Letterbox any aspect ratio onto a 16:9 1920x1080 canvas."""
    img = img.convert("RGB")
    img.thumbnail((WIDTH, HEIGHT), Image.LANCZOS)
    canvas = Image.new("RGB", (WIDTH, HEIGHT), "white")
    canvas.paste(img, ((WIDTH - img.width) // 2, (HEIGHT - img.height) // 2))
    return canvas


def render_with_libreoffice(pptx_path: Path, out_dir: Path, soffice_bin: str = "soffice") -> list[Path]:
    import pymupdf

    out_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        # A private profile dir avoids clashes with a running LibreOffice instance
        profile = f"-env:UserInstallation=file://{tmp_path / 'lo-profile'}"
        subprocess.run(
            [soffice_bin, profile, "--headless", "--convert-to", "pdf", "--outdir", str(tmp_path), str(pptx_path)],
            check=True,
            capture_output=True,
            timeout=300,
        )
        pdf_path = tmp_path / (pptx_path.stem + ".pdf")
        if not pdf_path.exists():
            raise RuntimeError("LibreOffice did not produce a PDF")

        paths = []
        with pymupdf.open(pdf_path) as doc:
            for i, page in enumerate(doc, 1):
                zoom = WIDTH / page.rect.width
                pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), alpha=False)
                img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
                p = out_dir / f"slide_{i:03d}.png"
                _fit_to_canvas(img).save(p)
                paths.append(p)
    return paths


def _font(size: int):
    for name in ("DejaVuSans.ttf", "Arial.ttf", "LiberationSans-Regular.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def render_text_fallback(slides: list[SlideContent], out_dir: Path) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    title_font, body_font = _font(64), _font(38)
    paths = []
    for s in slides:
        img = Image.new("RGB", (WIDTH, HEIGHT), "white")
        d = ImageDraw.Draw(img)
        d.rectangle([0, 0, WIDTH, 12], fill=(30, 64, 175))
        d.text((100, 90), s.title or f"Slide {s.index}", font=title_font, fill=(20, 20, 20))
        y = 230
        for b in s.bullets[:10]:
            d.text((130, y), "•  " + b.strip(), font=body_font, fill=(60, 60, 60))
            y += 62
        p = out_dir / f"slide_{s.index:03d}.png"
        img.save(p)
        paths.append(p)
    return paths


def render_slides(pptx_path: Path, slides: list[SlideContent], out_dir: Path, soffice_bin: str = "soffice") -> tuple[list[Path], str]:
    """Returns (image paths, method used)."""
    if shutil.which(soffice_bin):
        try:
            paths = render_with_libreoffice(pptx_path, out_dir, soffice_bin)
            if len(paths) == len(slides):
                return paths, "libreoffice"
        except Exception:  # noqa: BLE001 - fall through to the text renderer
            pass
    return render_text_fallback(slides, out_dir), "text-fallback"
