"""Offline stand-in for a real avatar service.

Turns the photo into a video with a gentle 'breathing' zoom and either the
supplied audio or silence of the estimated speaking length. No lip sync, but it
lets you test layout, timing and the whole pipeline without spending credits.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

from .base import AvatarProvider


def estimate_seconds(text: str) -> float:
    return max(2.0, len(text.split()) / 2.5 + 0.5)


class MockProvider(AvatarProvider):
    name = "mock"

    def generate(self, photo_path, out_path, *, text=None, audio_path=None, voice_id=None):
        ff = self.settings.ffmpeg_bin
        out_path = Path(out_path)
        out_path.parent.mkdir(parents=True, exist_ok=True)

        vf = (
            "scale=720:720:force_original_aspect_ratio=increase,crop=720:720,"
            "scale=w='2*trunc(360*(1.02+0.015*sin(2*PI*t/3)))':h=-2:eval=frame,crop=720:720,format=yuv420p"
        )
        cmd = [ff, "-y", "-loglevel", "error", "-loop", "1", "-framerate", "25", "-i", str(photo_path)]
        if audio_path:
            cmd += ["-i", str(audio_path), "-shortest"]
        else:
            dur = estimate_seconds(text or "")
            cmd += ["-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", f"{dur:.2f}"]
        cmd += ["-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-c:a", "aac", "-b:a", "128k", str(out_path)]
        subprocess.run(cmd, check=True)
        return out_path
