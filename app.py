"""MyAI Presenter: Streamlit web app.

Run:  streamlit run app.py
"""

from __future__ import annotations

import hmac
import tempfile
from pathlib import Path

import streamlit as st

from myai_presenter import ui
from myai_presenter.config import get_settings
from myai_presenter.pipeline import (Project, RenderOptions, create_project, draft_scripts,
                                     render_video, set_photo)
from myai_presenter.script_writer import write_slide_script

st.set_page_config(page_title="MyAI Presenter", page_icon="🎤", layout="wide")
settings = get_settings()
ui.inject_css()


def _save_upload(upload, suffix: str) -> Path:
    tmp = Path(tempfile.mkdtemp()) / f"upload{suffix}"
    tmp.write_bytes(upload.getbuffer())
    return tmp


def _project() -> Project | None:
    root = st.session_state.get("project_root")
    return Project.load(Path(root)) if root else None


# --- Password gate (only when APP_PASSWORD is set) -------------------------------------
if settings.app_password and not st.session_state.get("authed"):
    ui.gate()
    _, mid, _ = st.columns([1, 1.2, 1])
    with mid:
        pw = st.text_input("Password", type="password", label_visibility="collapsed", placeholder="Password")
        if pw:
            if hmac.compare_digest(pw.encode(), settings.app_password.encode()):
                st.session_state.authed = True
                st.rerun()
            st.error("That password isn't right. Try again.")
    st.stop()


VOICE_LABELS = {"d-id": "D-ID voice", "free": "Free neural voice", "openai": "OpenAI voice"}

# --- Sidebar: studio settings --------------------------------------------------------
with st.sidebar:
    st.header("Studio settings")
    provider_options = ["d-id", "mock"] if settings.has_did else ["mock"]
    provider = st.selectbox("Presenter", provider_options,
                            format_func=lambda p: {"d-id": "Lip-synced (D-ID)", "mock": "Preview (no lip sync)"}[p],
                            help="Add DID_API_KEY in the app's Secrets to turn on lip sync.")
    voice_options = (["d-id"] if provider == "d-id" else []) + ["free"] + (["openai"] if settings.has_openai else [])
    voice_mode = st.selectbox("Voice", voice_options, format_func=VOICE_LABELS.get)
    voice_id = st.text_input("Voice name", settings.did_voice_id,
                             help="e.g. en-IN-NeerjaNeural (female), en-IN-PrabhatNeural (male), "
                                  "en-US-JennyNeural") if voice_mode != "openai" else None
    tts_style = st.text_input("Speaking style", "Speak warmly and clearly, like a confident student presenter.") \
        if voice_mode == "openai" else ""

    st.subheader("Look")
    style = st.radio("Video background", ["stage", "light"], horizontal=True,
                     format_func={"stage": "Dark stage", "light": "Light"}.get)
    layout = st.radio("Layout", ["sidebar", "overlay"], horizontal=True,
                      format_func={"sidebar": "Side by side", "overlay": "Over slide"}.get,
                      help="Side by side shrinks the slide so you never cover its content.")
    position = st.selectbox("Presenter position", ["bottom-right", "bottom-left", "top-right", "top-left"],
                            format_func=lambda p: p.replace("-", " ").capitalize()) \
        if layout == "overlay" else st.selectbox("Presenter side", ["bottom-right", "bottom-left"],
                                                 format_func=lambda p: p.split("-")[1].title())
    shape = st.radio("Presenter frame", ["circle", "rounded"], horizontal=True,
                     format_func=str.capitalize)
    show_label = st.checkbox("Show 'AI-generated presenter' label", value=True)
    music = st.file_uploader("Background music (optional)", type=["mp3", "wav", "m4a"])
    music_volume = st.slider("Music volume", 0.0, 0.3, 0.08, 0.01) if music else 0.08

    st.divider()
    st.caption(("✅ OpenAI connected" if settings.has_openai else "○ OpenAI not connected") + "\n\n"
               + ("✅ D-ID connected" if settings.has_did else "○ D-ID not connected"))


ui.hero()
if not (settings.has_openai and settings.has_did):
    notes = []
    if not settings.has_openai:
        notes.append("scripts are simple drafts built from your slide text")
    if not settings.has_did:
        notes.append("your photo moves gently but isn't lip-synced")
    st.info("Preview mode: " + " and ".join(notes) + ". Add API keys in the app's Secrets for the full version.")

proj = _project()
has_scripts = bool(proj and any(proj.scripts))

# --- Step 1: uploads --------------------------------------------------------------
ui.step(1, "Upload your deck and photo",
        "A .pptx file, plus a clear, front-facing photo with good light.",
        "done" if proj else "active")
c1, c2 = st.columns([3, 2], gap="large")
deck = c1.file_uploader("PowerPoint deck (.pptx)", type=["pptx"])
photo = c2.file_uploader("Your photo", type=["jpg", "jpeg", "png"])
if photo:
    c2.image(photo, width=160)
consent = st.checkbox("This is my own photo, or I have the person's permission, and I understand the video "
                      "will be AI-generated.")

if st.button("Read slides", type="primary", disabled=not (deck and photo and consent)):
    with st.spinner("Reading your slides…"):
        proj = create_project(_save_upload(deck, ".pptx"), _save_upload(photo, Path(photo.name).suffix), settings)
    for k in [k for k in st.session_state if k.startswith(("script_", "ok_", "pending_", "video"))]:
        del st.session_state[k]
    st.session_state.project_root = str(proj.root)
    if proj.render_method != "libreoffice":
        st.session_state.render_note = True
    st.rerun()

if not proj:
    st.stop()

st.success(f"Read {len(proj.slides)} slides.")
if st.session_state.get("render_note"):
    st.warning("Slides are shown as plain text because LibreOffice isn't installed on this server.")

if photo and consent:  # allow swapping the photo without re-reading the deck
    set_photo(proj.root, _save_upload(photo, Path(photo.name).suffix))

# --- Step 2: scripts --------------------------------------------------------------
all_ok = bool(proj.approved) and all(proj.approved)
ui.step(2, "Check the script for each slide",
        "Edit anything the AI got wrong, then approve each slide.",
        "done" if all_ok else "active")
with st.expander("Script style", expanded=not has_scripts):
    s1, s2, s3 = st.columns(3)
    audience = s1.text_input("Audience", "university classmates and professors")
    tone = s2.text_input("Tone", "clear, confident and friendly")
    seconds = s3.slider("Seconds per slide", 15, 120, 45, 5)
    extra = st.text_area("Anything the AI should know (terms, pronunciation, what to emphasise)", "")

if st.button("Write scripts" if not has_scripts else "Rewrite all scripts",
             type="primary" if not has_scripts else "secondary"):
    bar = st.progress(0.0)
    draft_scripts(proj, settings, progress=lambda i, n, m: bar.progress(i / n, m),
                  audience=audience, tone=tone, seconds=seconds, extra_instructions=extra)
    for i in range(len(proj.slides)):  # refresh the editors with the new drafts
        st.session_state[f"script_{i}"] = proj.scripts[i]
        st.session_state[f"ok_{i}"] = False
    st.rerun()

if not has_scripts:
    st.stop()

for i, slide in enumerate(proj.slides):
    # Apply a pending rewrite before the widgets are drawn
    if f"pending_{i}" in st.session_state:
        st.session_state[f"script_{i}"] = st.session_state.pop(f"pending_{i}")
        st.session_state[f"ok_{i}"] = False
    st.session_state.setdefault(f"script_{i}", proj.scripts[i])
    st.session_state.setdefault(f"ok_{i}", proj.approved[i])

    left, right = st.columns([2, 3], gap="large")
    left.image(proj.slide_images[i], caption=f"Slide {slide.index} · {slide.title}")
    with right:
        text = st.text_area(f"Script for slide {slide.index}", height=170, key=f"script_{i}")
        words = len(text.split())
        st.caption(f"{words} words, about {round(words / 2.4)} seconds")
        b1, b2, b3 = st.columns([1, 1, 2])
        ok = b1.checkbox("Approve", key=f"ok_{i}")
        if settings.has_openai and b2.button("Rewrite", key=f"re_{i}"):
            from openai import OpenAI
            with st.spinner("Rewriting…"):
                st.session_state[f"pending_{i}"] = write_slide_script(
                    OpenAI(api_key=settings.openai_api_key), settings.openai_model, proj.slides, slide,
                    audience=audience, tone=tone, seconds=seconds, extra_instructions=extra)
            st.rerun()
        rec = b3.file_uploader("Use my own recording instead", type=["mp3", "wav", "m4a"], key=f"rec_{i}")
        if rec:
            dest = proj.root / "audio" / f"own_slide_{slide.index:03d}{Path(rec.name).suffix}"
            dest.parent.mkdir(exist_ok=True)
            dest.write_bytes(rec.getbuffer())
            proj.recordings[str(slide.index)] = str(dest)
            st.caption("🎙️ Your recording will be used for this slide.")
        elif str(slide.index) in proj.recordings:
            proj.recordings.pop(str(slide.index))
    proj.scripts[i] = text
    proj.approved[i] = ok
    st.divider()
proj.save()

# --- Step 3: render ---------------------------------------------------------------
approved = sum(proj.approved)
done = bool(st.session_state.get("video") and Path(st.session_state.video).exists())
ui.step(3, "Make your video",
        f"{approved} of {len(proj.slides)} slides approved."
        + (" Each slide uses D-ID credits; unchanged slides aren't charged again." if provider == "d-id" else ""),
        "done" if done else ("active" if approved == len(proj.slides) else ""))
if st.button("Make video", type="primary", disabled=approved < len(proj.slides)):
    bar = st.progress(0.0)
    music_path = str(_save_upload(music, Path(music.name).suffix)) if music else None
    opts = RenderOptions(provider=provider, voice_mode=voice_mode, voice_id=voice_id, tts_instructions=tts_style,
                         style=style, layout=layout, position=position, shape=shape,
                         label="AI-generated presenter" if show_label else None,
                         music_path=music_path, music_volume=music_volume)
    warnings: list[str] = []
    try:
        out = render_video(proj, settings, opts, warnings=warnings,
                           progress=lambda i, n, m: bar.progress(min(i / n, 1.0), m))
        st.session_state.video = str(out)
        st.session_state.video_warnings = warnings
        st.rerun()
    except Exception as e:  # noqa: BLE001
        st.error(f"The video couldn't be made: {e}")

if done:
    for w in st.session_state.get("video_warnings", []):
        st.warning(w)
    st.video(st.session_state.video)
    st.download_button("Download video (MP4)", Path(st.session_state.video).read_bytes(),
                       file_name="my_presentation.mp4", mime="video/mp4")
