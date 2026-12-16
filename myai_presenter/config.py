"""Settings, read from (in order) environment variables / a .env file, then Streamlit secrets.

Locally, put keys in .env. On Streamlit Community Cloud, put them in the app's
Settings -> Secrets box (same names). Keys are never stored in the code.
"""


import os
from dataclasses import dataclass, field

from dotenv import load_dotenv

load_dotenv()


def _secret(name: str) -> str:
    try:
        import streamlit as st

        value = st.secrets.get(name, "")
        return str(value) if value is not None else ""
    except Exception:  # noqa: BLE001 - no secrets file, or not running under Streamlit
        return ""


def _env(name: str, default: str = "") -> str:
    value = os.getenv(name) or _secret(name) or default
    return value.strip()


@dataclass
class Settings:
    # OpenAI (script writing + optional text-to-speech)
    openai_api_key: str = field(default_factory=lambda: _env("OPENAI_API_KEY"))
    openai_model: str = field(default_factory=lambda: _env("OPENAI_MODEL", "gpt-4o-mini"))
    openai_tts_model: str = field(default_factory=lambda: _env("OPENAI_TTS_MODEL", "gpt-4o-mini-tts"))
    openai_tts_voice: str = field(default_factory=lambda: _env("OPENAI_TTS_VOICE", "coral"))

    # D-ID (talking avatar)
    did_api_key: str = field(default_factory=lambda: _env("DID_API_KEY"))
    sarvam_api_key: str = field(default_factory=lambda: _env("SARVAM_API_KEY"))
    sarvam_voice_id: str = field(default_factory=lambda: _env("SARVAM_VOICE_ID"))  # optional: reuse a cloned voice
    did_voice_id: str = field(default_factory=lambda: _env("DID_VOICE_ID", "en-IN-NeerjaNeural"))
    did_base_url: str = field(default_factory=lambda: _env("DID_BASE_URL", "https://api.d-id.com"))

    # Local tools
    soffice_bin: str = field(default_factory=lambda: _env("SOFFICE_BIN", "soffice"))
    ffmpeg_bin: str = field(default_factory=lambda: _env("FFMPEG_BIN", "ffmpeg"))
    ffprobe_bin: str = field(default_factory=lambda: _env("FFPROBE_BIN", "ffprobe"))

    # Where projects are stored, and how long they are kept
    work_dir: str = field(default_factory=lambda: _env("WORK_DIR", "workspace"))
    keep_hours: float = field(default_factory=lambda: float(_env("KEEP_HOURS", "24")))

    @property
    def has_openai(self) -> bool:
        return bool(self.openai_api_key)

    @property
    def has_did(self) -> bool:
        return bool(self.did_api_key)

    @property
    def has_sarvam(self) -> bool:
        return bool(self.sarvam_api_key)


def get_settings() -> Settings:
    return Settings()
