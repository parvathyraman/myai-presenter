"""Interface every talking-avatar provider implements.

Adding HeyGen, a local SadTalker/Wav2Lip model, etc. means writing one class
with this `generate` method and registering it in avatar/__init__.py.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path


class AvatarProvider(ABC):
    name = "base"

    def __init__(self, settings):
        self.settings = settings

    @abstractmethod
    def generate(
        self,
        photo_path: Path,
        out_path: Path,
        *,
        text: str | None = None,
        audio_path: Path | None = None,
        voice_id: str | None = None,
    ) -> Path:
        """Create a talking-head MP4 (with audio) from a photo and either text or audio."""
