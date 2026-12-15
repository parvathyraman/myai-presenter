"""Put the talking avatar over each slide and join everything into one MP4 (FFmpeg)."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1920, 1080
FPS = 30
POSITIONS = ("bottom-right", "bottom-left", "top-right", "top-left")


# --- probing -----------------------------------------------------------------
def probe(path: Path, ffprobe: str = "ffprobe") -> dict:
    out = subprocess.run(
        [ffprobe, "-v", "error", "-show_entries", "format=duration:stream=codec_type",
         "-of", "json", str(path)],
        check=True, capture_output=True, text=True,
    ).stdout
    data = json.loads(out)
    return {
        "duration": float(data["format"]["duration"]),
        "has_audio": any(s.get("codec_type") == "audio" for s in data.get("streams", [])),
    }


# --- layout ------------------------------------------------------------------
LAYOUTS = ("sidebar", "overlay")   # sidebar: slide shrinks so nothing is covered


def avatar_box(position: str, size: int, margin: int, layout: str = "overlay") -> tuple[int, int]:
    if layout == "sidebar":
        x = W - size - margin if "right" in position else margin
        return x, (H - size) // 2
    x = W - size - margin if "right" in position else margin
    y = H - size - margin if "bottom" in position else margin
    return x, y


def _font(size):
    for name in ("DejaVuSans.ttf", "Arial.ttf", "LiberationSans-Regular.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


STYLES = {
    # background top/bottom, ring, label colours, glow colour/strength, shadow strength
    "stage": dict(top=(38, 31, 68), bottom=(21, 18, 42), ring=(187, 169, 255), label=(255, 176, 208),
                  label_text=(26, 21, 48), glow=(156, 134, 255), glow_alpha=70, shadow=170),
    "light": dict(top=(240, 242, 247), bottom=(228, 232, 240), ring=(255, 255, 255), label=(14, 23, 38),
                  label_text=(255, 255, 255), glow=None, glow_alpha=0, shadow=110),
}


def _gradient(top, bottom) -> Image.Image:
    g = Image.new("RGB", (1, 2))
    g.putpixel((0, 0), top)
    g.putpixel((0, 1), bottom)
    return g.resize((W, H), Image.BICUBIC)


def make_background(slide_png: Path, out_png: Path, *, position: str, size: int, margin: int,
                    shape: str, label: str | None, layout: str = "overlay", style: str = "stage") -> Path:
    """Background, slide, presenter ring and optional disclosure label, as one still image."""
    sty = STYLES.get(style, STYLES["stage"])
    src = Image.open(slide_png).convert("RGB")
    x, y = avatar_box(position, size, margin, layout)
    ring = 8

    if layout == "sidebar":
        canvas = _gradient(sty["top"], sty["bottom"])
        if sty["glow"]:  # soft spotlight behind the presenter, painted before the slide
            glow = Image.new("L", (W, H), 0)
            pad = int(size * 0.45)
            ImageDraw.Draw(glow).ellipse([x - pad, y - pad, x + size + pad, y + size + pad], fill=sty["glow_alpha"])
            canvas.paste(sty["glow"], (0, 0), glow.filter(ImageFilter.GaussianBlur(70)))
        sw = W - size - 3 * margin
        small = src.resize((sw, round(sw * 9 / 16)), Image.LANCZOS)
        sx = 2 * margin + size if "left" in position else margin
        sy = (H - small.height) // 2
        shadow = Image.new("L", (W, H), 0)
        ImageDraw.Draw(shadow).rounded_rectangle([sx, sy + 10, sx + small.width, sy + small.height + 14], 18,
                                                 fill=sty["shadow"])
        canvas.paste((0, 0, 0), (0, 0), shadow.filter(ImageFilter.GaussianBlur(18)))
        corners = Image.new("L", small.size, 0)
        ImageDraw.Draw(corners).rounded_rectangle([0, 0, small.width - 1, small.height - 1], 14, fill=255)
        canvas.paste(small, (sx, sy), corners)
    else:
        canvas = src.resize((W, H), Image.LANCZOS)

    shadow = Image.new("L", (W, H), 0)
    sd = ImageDraw.Draw(shadow)
    box = [x - ring, y - ring + 6, x + size + ring, y + size + ring + 6]
    sd.ellipse(box, fill=120) if shape == "circle" else sd.rounded_rectangle(box, 24, fill=120)
    canvas.paste((0, 0, 0), (0, 0), shadow.filter(ImageFilter.GaussianBlur(14)))

    d = ImageDraw.Draw(canvas)
    box = [x - ring, y - ring, x + size + ring, y + size + ring]
    d.ellipse(box, fill=sty["ring"]) if shape == "circle" else d.rounded_rectangle(box, 24, fill=sty["ring"])

    if label:
        f = _font(22)
        tw = d.textlength(label, font=f)
        lx = x + (size - tw) / 2
        ly = y - ring - 40 if ("bottom" in position and layout != "sidebar") else y + size + ring + 16
        d.rounded_rectangle([lx - 14, ly - 6, lx + tw + 14, ly + 30], 16, fill=sty["label"])
        d.text((lx, ly), label, font=f, fill=sty["label_text"])

    canvas.save(out_png)
    return out_png


def make_mask(size: int, shape: str, out_png: Path) -> Path:
    m = Image.new("L", (size * 4, size * 4), 0)
    d = ImageDraw.Draw(m)
    if shape == "circle":
        d.ellipse([0, 0, size * 4 - 1, size * 4 - 1], fill=255)
    else:
        d.rounded_rectangle([0, 0, size * 4 - 1, size * 4 - 1], 64, fill=255)
    m.resize((size, size), Image.LANCZOS).save(out_png)  # antialiased edge
    return out_png


# --- per-slide segment ---------------------------------------------------------
def compose_segment(slide_png: Path, avatar_mp4: Path, out_mp4: Path, *, work_dir: Path,
                    position: str = "bottom-right", shape: str = "circle", size: int = 380,
                    margin: int = 48, tail: float = 0.7, label: str | None = "AI-generated presenter",
                    layout: str = "sidebar", style: str = "stage",
                    ffmpeg: str = "ffmpeg", ffprobe: str = "ffprobe") -> Path:
    info = probe(avatar_mp4, ffprobe)
    total = info["duration"] + tail
    if layout == "sidebar":
        size = min(size, 340)
    bg = make_background(slide_png, work_dir / f"{out_mp4.stem}_bg.png", position=position,
                         size=size, margin=margin, shape=shape, label=label, layout=layout, style=style)
    mask = make_mask(size, shape, work_dir / f"mask_{shape}_{size}.png")
    x, y = avatar_box(position, size, margin, layout)

    s = "min(iw\\,ih)"
    vf = (
        f"[1:v]crop={s}:{s}:(iw-{s})/2:(ih-{s})/3,scale={size}:{size},fps={FPS},"
        f"tpad=stop_mode=clone:stop_duration={tail},format=rgba[av];"
        f"[2:v]format=gray[m];[av][m]alphamerge[avm];"
        f"[0:v][avm]overlay={x}:{y}:format=auto,format=yuv420p[v]"
    )
    cmd = [ffmpeg, "-y", "-loglevel", "error",
           "-loop", "1", "-framerate", str(FPS), "-i", str(bg),
           "-i", str(avatar_mp4),
           "-loop", "1", "-i", str(mask)]
    if info["has_audio"]:
        audio = ["-map", "1:a", "-af", "apad,aresample=44100", ]
    else:
        cmd += ["-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo"]
        audio = ["-map", "3:a"]
    cmd += ["-filter_complex", vf, "-map", "[v]", *audio, "-t", f"{total:.3f}",
            "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
            "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-ac", "2",
            "-movflags", "+faststart", str(out_mp4)]
    subprocess.run(cmd, check=True)
    return out_mp4


# --- final assembly ------------------------------------------------------------
def concat_segments(segments: list[Path], out_mp4: Path, *, music: Path | None = None,
                    music_volume: float = 0.08, ffmpeg: str = "ffmpeg") -> Path:
    list_file = out_mp4.with_suffix(".txt")
    list_file.write_text("".join(f"file '{p.resolve()}'\n" for p in segments))
    joined = out_mp4 if music is None else out_mp4.with_name(out_mp4.stem + "_nomusic.mp4")
    subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
                    "-i", str(list_file), "-c", "copy", "-movflags", "+faststart", str(joined)], check=True)

    if music is not None:
        subprocess.run([
            ffmpeg, "-y", "-loglevel", "error", "-i", str(joined), "-stream_loop", "-1", "-i", str(music),
            "-filter_complex",
            f"[1:a]volume={music_volume}[m];[0:a][m]amix=inputs=2:duration=first:dropout_transition=0:normalize=0[a]",
            "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
            "-movflags", "+faststart", str(out_mp4)], check=True)
        joined.unlink(missing_ok=True)
    list_file.unlink(missing_ok=True)
    return out_mp4
