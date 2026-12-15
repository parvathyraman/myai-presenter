"""D-ID Talks API: photo + (text or audio) -> lip-synced talking-head video.

Docs: https://docs.d-id.com/reference/createtalk
Flow: upload image (and audio) -> POST /talks -> poll GET /talks/{id} -> download result_url
"""

from __future__ import annotations

import base64
import mimetypes
import time
from pathlib import Path

import requests

from .base import AvatarProvider


class DIDError(RuntimeError):
    pass


class OutOfCreditsError(DIDError):
    """D-ID account has no credits left."""


class DIDProvider(AvatarProvider):
    name = "d-id"

    def __init__(self, settings, poll_seconds: float = 3.0, timeout_seconds: float = 600.0):
        super().__init__(settings)
        self.base = settings.did_base_url.rstrip("/")
        self.poll_seconds = poll_seconds
        self.timeout_seconds = timeout_seconds
        self.session = requests.Session()
        # D-ID documents sending the key in a Basic auth header. Depending on where the key was copied from it
        # may already be encoded or not, so try it as-is first and fall back to base64 on a 401.
        key = settings.did_api_key.strip()
        self._auth_options = [key]
        if ":" in key:
            self._auth_options.append(base64.b64encode(key.encode()).decode())
        self._auth_index = 0
        self._set_auth()
        self.session.headers.update({"accept": "application/json"})
        self._image_cache: dict[str, str] = {}

    def _set_auth(self):
        self.session.headers["Authorization"] = f"Basic {self._auth_options[self._auth_index]}"

    def _send(self, method: str, url: str, **kw) -> requests.Response:
        """Send a request; on 401 switch to the other key format once and retry."""
        files = kw.get("files")
        r = self.session.request(method, url, **kw)
        if r.status_code == 401 and self._auth_index + 1 < len(self._auth_options):
            self._auth_index += 1
            self._set_auth()
            if files:  # rewind uploaded file handles before retrying
                for f in files.values():
                    f[1].seek(0)
            r = self.session.request(method, url, **kw)
        return r

    # --- helpers -------------------------------------------------------------
    def _check(self, r: requests.Response) -> dict:
        if r.status_code >= 400:
            body = r.text[:400]
            low = body.lower()
            if r.status_code == 401:
                hint = "D-ID rejected the API key. Copy it again from D-ID Studio > API and update the app's Secrets."
            elif r.status_code == 402 or "credit" in low or "insufficient" in low:
                raise OutOfCreditsError("Your D-ID account is out of credits. Add credits or start a plan in "
                                        f"D-ID Studio. (HTTP {r.status_code})")
            elif "face" in low:
                hint = "D-ID couldn't find a face in the photo. Use a clear, front-facing photo of a real person."
            elif r.status_code == 429:
                hint = "D-ID is rate-limiting requests. Wait a minute and try again."
            else:
                hint = "D-ID returned an error."
            raise DIDError(f"{hint} (HTTP {r.status_code}: {body})")
        return r.json()

    def _upload(self, endpoint: str, field: str, path: Path) -> str:
        mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        with open(path, "rb") as fh:
            r = self._send("POST", f"{self.base}/{endpoint}", files={field: (path.name, fh, mime)}, timeout=120)
        return self._check(r)["url"]

    @staticmethod
    def prepare_photo(photo_path: Path) -> Path:
        """Upright, RGB, at least 1024 px on the short side: gives D-ID's face detector the best chance."""
        from PIL import Image, ImageOps

        out = photo_path.with_name(photo_path.stem + "_did.jpg")
        im = ImageOps.exif_transpose(Image.open(photo_path)).convert("RGB")
        short = min(im.size)
        if short < 1024:
            scale = 1024 / short
            im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
        if max(im.size) > 2048:
            im.thumbnail((2048, 2048), Image.LANCZOS)
        im.save(out, "JPEG", quality=92)
        return out

    def upload_image(self, photo_path: Path) -> str:
        key = str(photo_path.resolve())
        if key not in self._image_cache:
            self._image_cache[key] = self._upload("images", "image", self.prepare_photo(photo_path))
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
        talk = self._check(self._send("POST", f"{self.base}/talks", json=body, timeout=60))
        talk_id = talk["id"]

        deadline = time.time() + self.timeout_seconds
        while True:
            info = self._check(self._send("GET", f"{self.base}/talks/{talk_id}", timeout=60))
            status = info.get("status")
            if status == "done":
                break
            if status in ("error", "rejected"):
                err = str(info.get("error") or info)
                hint = ("D-ID couldn't find a face in the photo. Use a clear, front-facing photo of a real person."
                        if "face" in err.lower() else f"D-ID could not make this clip ({status}).")
                raise DIDError(f"{hint} Details: {err[:300]}")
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
