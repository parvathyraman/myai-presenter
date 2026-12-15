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


def make_background(slide_png: Path, out_png: Path, *, position: str, size: int, margin: int,
                    shape: str, label: str | None, layout: str = "overlay") -> Path:
    """Slide + drop shadow + ring where the avatar will sit + optional disclosure label."""
    src = Image.open(slide_png).convert("RGB")
    if layout == "sidebar":
        slide = Image.new("RGB", (W, H), (236, 239, 244))
        sw = W - size - 3 * margin
        small = src.resize((sw, round(sw * 9 / 16)), Image.LANCZOS)
        sx = 2 * margin + size if "left" in position else margin
        sy = (H - small.height) // 2
        frame = Image.new("L", (W, H), 0)
        ImageDraw.Draw(frame).rectangle([sx, sy + 6, sx + small.width, sy + small.height + 6], fill=90)
        slide.paste((0, 0, 0), (0, 0), frame.filter(ImageFilter.GaussianBlur(10)))
        slide.paste(small, (sx, sy))
    else:
        slide = src.resize((W, H), Image.LANCZOS)
    x, y = avatar_box(position, size, margin, layout)
    ring = 8

    shadow = Image.new("L", (W, H), 0)
    sd = ImageDraw.Draw(shadow)
    box = [x - ring, y - ring + 6, x + size + ring, y + size + ring + 6]
    sd.ellipse(box, fill=120) if shape == "circle" else sd.rounded_rectangle(box, 24, fill=120)
    shadow = shadow.filter(ImageFilter.GaussianBlur(14))
    slide.paste((0, 0, 0), (0, 0), shadow)

    d = ImageDraw.Draw(slide)
    box = [x - ring, y - ring, x + size + ring, y + size + ring]
    d.ellipse(box, fill="white") if shape == "circle" else d.rounded_rectangle(box, 24, fill="white")

    if label:
        f = _font(22)
        tw = d.textlength(label, font=f)
        lx = x + (size - tw) / 2
        ly = y - ring - 40 if ("bottom" in position and layout != "sidebar") else y + size + ring + 14
        d.rounded_rectangle([lx - 12, ly - 6, lx + tw + 12, ly + 30], 8, fill=(0, 0, 0))
        d.text((lx, ly), label, font=f, fill="white")

    slide.save(out_png)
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
                    layout: str = "sidebar", ffmpeg: str = "ffmpeg", ffprobe: str = "ffprobe") -> Path:
    info = probe(avatar_mp4, ffprobe)
    total = info["duration"] + tail
    if layout == "sidebar":
        size = min(size, 340)
    bg = make_background(slide_png, work_dir / f"{out_mp4.stem}_bg.png", position=position,
                         size=size, margin=margin, shape=shape, label=label, layout=layout)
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
