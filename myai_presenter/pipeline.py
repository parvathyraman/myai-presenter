"""The whole workflow, stored as a project folder so scripts can be edited and re-rendered.

workspace/<project_id>/
    deck.pptx, photo.jpg
    slides/slide_001.png ...
    audio/        TTS output or the presenter's own recordings
    avatar/       one talking-head clip per slide (cached by content hash)
    segments/     slide + avatar composited, one per slide
    project.json  slide content, scripts, approval state
    presentation.mp4
"""


import hashlib
import json
import shutil
import time
import uuid
from dataclasses import dataclass, field
from pathlib import Path

from . import composer
from .avatar import get_provider
from .pptx_reader import SlideContent, read_pptx
from .script_writer import write_all_scripts
from .slide_renderer import render_slides
from .tts import synthesize_free, synthesize_openai
from .voice_clone import synthesize_clone

SAMPLE_PHOTO = Path(__file__).resolve().parent.parent / "static" / "sample" / "sample_photo.jpg"


def _sha(*parts) -> str:
    h = hashlib.sha1()
    for p in parts:
        h.update(p if isinstance(p, bytes) else str(p).encode())
    return h.hexdigest()[:16]


def _file_sha(path: Path) -> str:
    return _sha(Path(path).read_bytes())


@dataclass
class RenderOptions:
    provider: str = "d-id"              # "d-id" or "mock"
    voice_mode: str = "d-id"            # "d-id" (D-ID built-in) | "free" (edge-tts) | "openai" | "clone" (Sarvam)
    clone_voice_id: str | None = None   # Sarvam cloned voice id (svc-...) for voice_mode="clone"
    voice_id: str | None = None         # Microsoft neural voice name, e.g. en-IN-NeerjaNeural
    tts_instructions: str = ""          # OpenAI TTS style prompt
    style: str = "stage"                # "stage" (dark) | "light"
    layout: str = "sidebar"             # "sidebar" (nothing covered) | "overlay"
    position: str = "bottom-right"
    shape: str = "circle"               # "circle" | "rounded"
    size: int = 380
    label: str | None = "AI-generated presenter"
    music_path: str | None = None
    music_volume: float = 0.08


@dataclass
class Project:
    root: Path
    slides: list[SlideContent] = field(default_factory=list)
    slide_images: list[str] = field(default_factory=list)
    scripts: list[str] = field(default_factory=list)
    approved: list[bool] = field(default_factory=list)
    recordings: dict[str, str] = field(default_factory=dict)   # slide index -> own audio file
    render_method: str = ""

    # --- persistence ---------------------------------------------------------
    @property
    def json_path(self) -> Path:
        return self.root / "project.json"

    def save(self) -> None:
        data = {
            "slides": [s.to_dict() for s in self.slides],
            "slide_images": self.slide_images,
            "scripts": self.scripts,
            "approved": self.approved,
            "recordings": self.recordings,
            "render_method": self.render_method,
        }
        self.json_path.write_text(json.dumps(data, indent=2))

    @classmethod
    def load(cls, root: Path) -> "Project":
        root = Path(root)
        data = json.loads((root / "project.json").read_text())
        return cls(
            root=root,
            slides=[SlideContent(**s) for s in data["slides"]],
            slide_images=data["slide_images"],
            scripts=data["scripts"],
            approved=data["approved"],
            recordings=data.get("recordings", {}),
            render_method=data.get("render_method", ""),
        )

    @property
    def photo_path(self) -> Path:
        matches = sorted(self.root.glob("photo.*"))
        if not matches:
            raise FileNotFoundError("No photo uploaded for this project")
        return matches[0]

    @property
    def output_path(self) -> Path:
        return self.root / "presentation.mp4"


# --- steps -----------------------------------------------------------------------
def cleanup_old_projects(settings) -> None:
    """Delete projects older than settings.keep_hours (keeps a shared server's disk small)."""
    base = Path(settings.work_dir)
    if not base.exists():
        return
    cutoff = time.time() - settings.keep_hours * 3600
    for d in base.iterdir():
        if d.is_dir() and d.stat().st_mtime < cutoff:
            shutil.rmtree(d, ignore_errors=True)


def create_project(pptx_path: Path, photo_path: Path | None, settings) -> Project:
    cleanup_old_projects(settings)
    root = Path(settings.work_dir) / uuid.uuid4().hex[:10]
    root.mkdir(parents=True, exist_ok=True)
    shutil.copy(pptx_path, root / "deck.pptx")
    if photo_path:
        set_photo(root, photo_path)

    slides = read_pptx(root / "deck.pptx")
    if not slides:
        raise ValueError("The presentation has no slides")
    images, method = render_slides(root / "deck.pptx", slides, root / "slides", settings.soffice_bin)

    proj = Project(root=root, slides=slides, slide_images=[str(p) for p in images],
                   scripts=[""] * len(slides), approved=[False] * len(slides), render_method=method)
    proj.save()
    return proj


def set_photo(root: Path, photo_path: Path) -> Path:
    for old in Path(root).glob("photo.*"):
        old.unlink()
    dest = Path(root) / f"photo{Path(photo_path).suffix.lower() or '.jpg'}"
    shutil.copy(photo_path, dest)
    return dest


def draft_scripts(proj: Project, settings, progress=None, **style) -> Project:
    proj.scripts = write_all_scripts(proj.slides, settings, progress=progress, **style)
    proj.approved = [False] * len(proj.slides)
    proj.save()
    return proj


def render_video(proj: Project, settings, opts: RenderOptions, progress=None,
                 warnings: list[str] | None = None) -> Path:
    """Render the final MP4. Non-fatal problems are appended to `warnings`.

    If D-ID runs out of credits, the video is still made with the free moving photo and free voice.
    """
    from dataclasses import replace
    from .avatar.did import OutOfCreditsError

    warnings = warnings if warnings is not None else []
    try:
        return _render(proj, settings, opts, progress, warnings)
    except OutOfCreditsError:
        if opts.provider != "d-id":
            raise
        warnings.append("Your D-ID credits ran out, so this video uses the free moving photo (no lip sync). "
                        "Add D-ID credits, then press Make video again to get the lip-synced version. "
                        "Slides already lip-synced are kept and won't be charged again.")
        if progress:
            progress(0, 1, "D-ID is out of credits, switching to the free version")
        return _render(proj, settings, replace(opts, provider="mock",
                                              voice_mode="clone" if opts.voice_mode == "clone" else "free"),
                       progress, warnings)


def _render(proj: Project, settings, opts: RenderOptions, progress, warnings: list[str]) -> Path:
    if not all(proj.approved):
        missing = [str(s.index) for s, ok in zip(proj.slides, proj.approved) if not ok]
        raise ValueError(f"Approve every slide script first (not approved: {', '.join(missing)})")

    if opts.provider == "d-id" and proj.photo_path.read_bytes() == SAMPLE_PHOTO.read_bytes():
        raise ValueError("The sample deck is using the illustrated sample face, which D-ID can't animate. "
                         "Upload your own photo in Step 1 (and tick the consent box), then click Make video again.")
    provider = get_provider(opts.provider, settings)
    voice_mode = opts.voice_mode
    if opts.provider == "mock" and voice_mode == "d-id":
        voice_mode = "free"  # the mock avatar has no voice of its own
    voice_name = opts.voice_id or settings.did_voice_id
    free_voice_ok = True
    photo = proj.photo_path
    photo_hash = _file_sha(photo)
    dirs = {k: proj.root / k for k in ("audio", "avatar", "segments", "tmp")}
    for d in dirs.values():
        d.mkdir(exist_ok=True)

    segments = []
    n = len(proj.slides)
    for i, (slide, script, img) in enumerate(zip(proj.slides, proj.scripts, proj.slide_images)):
        step = f"Slide {slide.index}/{n}"
        own_audio = proj.recordings.get(str(slide.index))
        audio_path: Path | None = None

        if own_audio:
            audio_path = Path(own_audio)
            voice_key = "rec:" + _file_sha(audio_path)
        elif voice_mode == "free" and free_voice_ok:
            audio_path = dirs["audio"] / f"slide_{slide.index:03d}_{_sha('free', voice_name, script)}.mp3"
            if not audio_path.exists():
                if progress:
                    progress(i, n, f"{step}: generating voice")
                try:
                    synthesize_free(script, audio_path, voice_name)
                except Exception as e:  # noqa: BLE001
                    if opts.provider != "mock":
                        raise RuntimeError(f"Free voice failed: {e}. Choose another voice option.") from e
                    warnings.append("The free voice service couldn't be reached, so this preview has no sound. "
                                    f"Try again in a minute, or pick another voice. (Details: {str(e)[:80]})")
                    free_voice_ok = False
                    audio_path = None
            voice_key = "free:" + audio_path.name if audio_path else "silent"
        elif voice_mode == "clone":
            vid = opts.clone_voice_id or settings.sarvam_voice_id
            if not vid:
                raise ValueError("Record your voice sample first (Step 3 → Your voice), then press Make video.")
            audio_path = dirs["audio"] / f"slide_{slide.index:03d}_{_sha('clone', vid, script)}.mp3"
            if not audio_path.exists():
                if progress:
                    progress(i, n, f"{step}: reading the script in your voice")
                synthesize_clone(script, audio_path, vid, settings.sarvam_api_key, ffmpeg=settings.ffmpeg_bin)
            voice_key = "clone:" + audio_path.name
        elif voice_mode == "openai":
            audio_path = dirs["audio"] / f"slide_{slide.index:03d}_{_sha(script, opts.tts_instructions, settings.openai_tts_voice)}.mp3"
            if not audio_path.exists():
                if progress:
                    progress(i, n, f"{step}: generating voice")
                synthesize_openai(script, audio_path, settings, opts.tts_instructions)
            voice_key = "tts:" + audio_path.name
        elif voice_mode == "d-id":
            voice_key = f"did:{voice_name}:{script}"
        else:
            voice_key = "silent"

        if not script.strip() and audio_path is None:
            raise ValueError(f"Slide {slide.index} has an empty script")

        clip = dirs["avatar"] / f"slide_{slide.index:03d}_{_sha(opts.provider, photo_hash, voice_key)}.mp4"
        if not clip.exists():  # cache: unchanged slides are not re-billed
            if progress:
                progress(i, n, f"{step}: animating avatar ({opts.provider})")
            provider.generate(photo, clip, text=None if audio_path else script,
                              audio_path=audio_path, voice_id=voice_name)

        if progress:
            progress(i, n, f"{step}: compositing")
        seg = dirs["segments"] / f"seg_{slide.index:03d}.mp4"
        composer.compose_segment(Path(img), clip, seg, work_dir=dirs["tmp"], position=opts.position,
                                 shape=opts.shape, size=opts.size, label=opts.label, layout=opts.layout, style=opts.style,
                                 ffmpeg=settings.ffmpeg_bin, ffprobe=settings.ffprobe_bin)
        segments.append(seg)

    if progress:
        progress(n, n, "Joining slides into the final video")
    music = Path(opts.music_path) if opts.music_path else None
    return composer.concat_segments(segments, proj.output_path, music=music,
                                    music_volume=opts.music_volume, ffmpeg=settings.ffmpeg_bin)
