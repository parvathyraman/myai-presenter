"""Your own voice, cloned once with Sarvam AI (Bulbul instant voice cloning, beta).

1. create_voice(): upload a 30-60 s sample of the presenter reading anything -> voice_id ("svc-...")
2. synthesize_clone(): read any script in that voice -> MP3 (long scripts are split, max 1000 chars per call)
"""

import base64
import re
import subprocess
import tempfile
from pathlib import Path

MAX_CHARS = 900  # Sarvam allows 1000 characters per request; keep a margin


class CloneError(RuntimeError):
    pass


def _client(api_key: str):
    try:
        from sarvamai import SarvamAI
    except ImportError as e:  # pragma: no cover
        raise CloneError("The 'sarvamai' package isn't installed (pip install sarvamai).") from e
    if not api_key:
        raise CloneError("Add SARVAM_API_KEY to the app's Secrets to use your cloned voice.")
    return SarvamAI(api_subscription_key=api_key)


def _friendly(e: Exception) -> CloneError:
    msg = str(e)
    code = getattr(e, "status_code", None)
    if code in (401, 403) or "401" in msg or "403" in msg or "invalid api" in msg.lower():
        return CloneError("Sarvam didn't accept the API key, or voice cloning isn't switched on for your account. "
                          "Check SARVAM_API_KEY in Secrets and that Voice Cloning appears in your Sarvam dashboard.")
    if code == 402 or "credit" in msg.lower() or "insufficient" in msg.lower():
        return CloneError("Your Sarvam account is out of credits. Add credits in the Sarvam dashboard.")
    if code == 429 or "429" in msg:
        return CloneError("Sarvam is busy (too many requests). Wait a minute and try again.")
    return CloneError(f"Sarvam voice cloning failed: {msg[:300]}")


def create_voice(sample: Path, api_key: str, name: str = "presently-voice", language: str = "en-IN",
                 gender: str | None = None, ffmpeg: str = "ffmpeg") -> str:
    """Create a cloned voice from a recording and return its voice_id."""
    client = _client(api_key)
    # normalise to a clean 16-bit mono WAV, which every speech API accepts
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / "sample.wav"
        subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-i", str(sample), "-ac", "1", "-ar", "24000",
                        "-sample_fmt", "s16", str(wav)], check=True, timeout=120)
        kwargs = dict(name=name, language=language, remove_background_noise=True)
        if gender in ("male", "female"):
            kwargs["gender"] = gender
        try:
            with open(wav, "rb") as f:
                res = client.voice_cloning.create_voice(file=("sample.wav", f, "audio/wav"), **kwargs)
        except Exception as e:  # noqa: BLE001
            raise _friendly(e) from e
    voice_id = _find_voice_id(res)
    if not voice_id:
        raise CloneError("Sarvam didn't return a voice id. Try recording the sample again.")
    return voice_id


def _find_voice_id(res):
    """Sarvam returns {"status": "success", "data": {"voice_id": "svc-...", ...}}."""
    for obj in (getattr(res, "data", None), res):
        if obj is None:
            continue
        if isinstance(obj, dict):
            vid = obj.get("voice_id") or (obj.get("data") or {}).get("voice_id")
        else:
            vid = getattr(obj, "voice_id", None)
        if vid:
            return vid
    return None


def split_text(text: str, limit: int = MAX_CHARS) -> list[str]:
    """Split on sentence ends so each piece fits Sarvam's per-request limit."""
    text = " ".join(text.split())
    if len(text) <= limit:
        return [text] if text else []
    parts, cur = [], ""
    for sent in re.split(r"(?<=[.!?])\s+", text):
        while len(sent) > limit:  # one very long sentence: cut at a comma or space
            cut = max(sent.rfind(",", 0, limit), sent.rfind(" ", 0, limit))
            cut = cut if cut > 0 else limit
            if cur:
                parts.append(cur)
                cur = ""
            parts.append(sent[:cut + 1].strip())
            sent = sent[cut + 1:].strip()
        if cur and len(cur) + 1 + len(sent) > limit:
            parts.append(cur)
            cur = sent
        else:
            cur = f"{cur} {sent}".strip()
    if cur:
        parts.append(cur)
    return parts


def synthesize_clone(text: str, dest: Path, voice_id: str, api_key: str, language: str = "en-IN",
                     pace: float = 1.0, ffmpeg: str = "ffmpeg") -> Path:
    """Read `text` in the cloned voice and save it as an MP3 at `dest`."""
    client = _client(api_key)
    pieces = split_text(text)
    if not pieces:
        raise CloneError("There's no script text to read for this slide.")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        files = []
        for k, piece in enumerate(pieces):
            try:
                res = client.voice_cloning.convert(text=piece, voice_id=voice_id, language_code=language,
                                                   pace=pace, output_audio_codec="mp3")
            except Exception as e:  # noqa: BLE001
                raise _friendly(e) from e
            b64 = getattr(res, "audio_b64", None) or getattr(res, "audio", None)
            if not b64:
                raise CloneError("Sarvam returned no audio for this slide.")
            p = Path(tmp) / f"part_{k:02d}.mp3"
            p.write_bytes(base64.b64decode(b64))
            files.append(p)
        if len(files) == 1:
            dest.write_bytes(files[0].read_bytes())
        else:
            lst = Path(tmp) / "list.txt"
            lst.write_text("".join(f"file '{f}'\n" for f in files))
            subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
                            "-ar", "44100", "-ac", "1", "-b:a", "128k", str(dest)], check=True, timeout=180)
    if dest.stat().st_size < 1000:
        raise CloneError("The cloned-voice audio came back empty. Try again.")
    return dest
