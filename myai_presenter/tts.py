"""Text-to-speech options.

free   - Microsoft Edge neural voices through the `edge-tts` package. No key needed,
         good quality, same voice names as D-ID (e.g. en-IN-NeerjaNeural). It uses an
         unofficial endpoint, so it can occasionally fail; callers fall back gracefully.
openai - OpenAI TTS. OpenAI has announced that tts-1, tts-1-hd and gpt-4o-mini-tts
         shut down on 6 January 2027.
"""

from __future__ import annotations

import asyncio
from pathlib import Path


def synthesize_free(text: str, out_path: Path, voice: str = "en-IN-NeerjaNeural", rate: str = "+0%") -> Path:
    import edge_tts

    out_path.parent.mkdir(parents=True, exist_ok=True)
    tmp = out_path.with_suffix(".part.mp3")
    comm = edge_tts.Communicate(text, voice, rate=rate)
    if hasattr(comm, "save_sync"):
        comm.save_sync(str(tmp))
    else:  # older edge-tts versions
        asyncio.run(comm.save(str(tmp)))
    if not tmp.exists() or tmp.stat().st_size < 1000:
        tmp.unlink(missing_ok=True)
        raise RuntimeError("Free voice service returned no audio")
    tmp.replace(out_path)
    return out_path


def synthesize_openai(text: str, out_path: Path, settings, instructions: str = "") -> Path:
    from openai import OpenAI

    client = OpenAI(api_key=settings.openai_api_key)
    kwargs = dict(model=settings.openai_tts_model, voice=settings.openai_tts_voice, input=text)
    if instructions:
        kwargs["instructions"] = instructions
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with client.audio.speech.with_streaming_response.create(**kwargs) as resp:
        resp.stream_to_file(out_path)
    return out_path


def clean_recording(src: Path, dest: Path, ffmpeg: str = "ffmpeg") -> Path:
    """Turn a browser or phone recording into a clean MP3: trim silence at both ends, even out the volume.

    If trimming would leave almost nothing (a very quiet mic), keep the whole recording and only even out the volume.
    """
    import subprocess

    def _run(af: str) -> bool:
        cmd = [ffmpeg, "-y", "-loglevel", "error", "-i", str(src)] + (["-af", af] if af else []) + [
            "-ar", "44100", "-ac", "1", "-b:a", "128k", str(dest)]
        try:
            subprocess.run(cmd, check=True, timeout=120)
        except subprocess.CalledProcessError:
            return False
        try:
            out = subprocess.run([ffmpeg.replace("ffmpeg", "ffprobe"), "-v", "error", "-show_entries",
                                  "format=duration", "-of", "csv=p=0", str(dest)],
                                 capture_output=True, text=True, timeout=30).stdout.strip()
            return float(out) >= 0.5
        except (ValueError, OSError, subprocess.SubprocessError):
            return dest.exists() and dest.stat().st_size > 2000

    trim = ("silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.15,"
            "areverse,silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.3,areverse")
    norm = "loudnorm=I=-16:TP=-1.5:LRA=11"
    for af in (f"{trim},{norm}", norm, ""):
        if _run(af):
            break
    return dest
