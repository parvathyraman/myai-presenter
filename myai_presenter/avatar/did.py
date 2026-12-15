"""D-ID Talks API: photo + (text or audio) -> lip-synced talking-head video.

Docs: https://docs.d-id.com/reference/createtalk
Flow: upload image (and audio) -> POST /talks -> poll GET /talks/{id} -> download result_url
"""

from __future__ import annotations

import mimetypes
import time
from pathlib import Path

import requests

from .base import AvatarProvider


class DIDError(RuntimeError):
    pass


class DIDProvider(AvatarProvider):
    name = "d-id"

    def __init__(self, settings, poll_seconds: float = 3.0, timeout_seconds: float = 600.0):
        super().__init__(settings)
        self.base = settings.did_base_url.rstrip("/")
        self.poll_seconds = poll_seconds
        self.timeout_seconds = timeout_seconds
        self.session = requests.Session()
        # D-ID keys are used as-is in a Basic auth header
        self.session.headers.update({"Authorization": f"Basic {settings.did_api_key}", "accept": "application/json"})
        self._image_cache: dict[str, str] = {}

    # --- helpers -------------------------------------------------------------
    def _check(self, r: requests.Response) -> dict:
        if r.status_code >= 400:
            raise DIDError(f"D-ID {r.request.method} {r.url} failed ({r.status_code}): {r.text[:500]}")
        return r.json()

    def _upload(self, endpoint: str, field: str, path: Path) -> str:
        mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        with open(path, "rb") as fh:
            r = self.session.post(f"{self.base}/{endpoint}", files={field: (path.name, fh, mime)}, timeout=120)
        return self._check(r)["url"]

    def upload_image(self, photo_path: Path) -> str:
        key = str(photo_path.resolve())
        if key not in self._image_cache:
            self._image_cache[key] = self._upload("images", "image", photo_path)
        return self._image_cache[key]

    def upload_audio(self, audio_path: Path) -> str:
        return self._upload("audios", "audio", audio_path)

    # --- main ----------------------------------------------------------------
    def generate(self, photo_path, out_path, *, text=None, audio_path=None, voice_id=None):
        photo_path, out_path = Path(photo_path), Path(out_path)
        source_url = self.upload_image(photo_path)

        if audio_path:
            script = {"type": "audio", "audio_url": self.upload_audio(Path(audio_path))}
        elif text:
            script = {
                "type": "text",
                "input": text,
                "provider": {"type": "microsoft", "voice_id": voice_id or self.settings.did_voice_id},
            }
        else:
            raise ValueError("Either text or audio_path is required")

        body = {
            "source_url": source_url,
            "script": script,
            # stitch=True returns the whole photo animated, not just a face crop
            "config": {"stitch": True, "result_format": "mp4"},
        }
        talk = self._check(self.session.post(f"{self.base}/talks", json=body, timeout=60))
        talk_id = talk["id"]

        deadline = time.time() + self.timeout_seconds
        while True:
            info = self._check(self.session.get(f"{self.base}/talks/{talk_id}", timeout=60))
            status = info.get("status")
            if status == "done":
                break
            if status in ("error", "rejected"):
                raise DIDError(f"D-ID talk {talk_id} {status}: {info.get('error') or info}")
            if time.time() > deadline:
                raise DIDError(f"D-ID talk {talk_id} timed out (last status: {status})")
            time.sleep(self.poll_seconds)

        out_path.parent.mkdir(parents=True, exist_ok=True)
        with requests.get(info["result_url"], stream=True, timeout=300) as r:
            r.raise_for_status()
            with open(out_path, "wb") as fh:
                for chunk in r.iter_content(1 << 16):
                    fh.write(chunk)
        return out_path
