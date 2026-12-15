"""MyAI Presenter: Streamlit web app.

Run:  streamlit run app.py
"""

from __future__ import annotations

import hmac
import tempfile
from pathlib import Path

import streamlit as st

from myai_presenter.config import get_settings
from myai_presenter.pipeline import (Project, RenderOptions, create_project, draft_scripts,
                                     render_video, set_photo)
from myai_presenter.script_writer import write_slide_script

st.set_page_config(page_title="MyAI Presenter", page_icon="🎤", layout="wide")
settings = get_settings()


def _save_upload(upload, suffix: str) -> Path:
    tmp = Path(tempfile.mkdtemp()) / f"upload{suffix}"
    tmp.write_bytes(upload.getbuffer())
    return tmp


def _project() -> Project | None:
    root = st.session_state.get("project_root")
    return Project.load(Path(root)) if root else None


# --- Password gate (only when APP_PASSWORD is set) -------------------------------------
if settings.app_password and not st.session_state.get("authed"):
    st.title("🎤 MyAI Presenter")
    pw = st.text_input("Password", type="password")
    if pw:
        if hmac.compare_digest(pw.encode(), settings.app_password.encode()):
            st.session_state.authed = True
            st.rerun()
        st.error("Wrong password")
    st.stop()


VOICE_LABELS = {"d-id": "D-ID built-in voice", "free": "Free neural voice", "openai": "OpenAI TTS"}

# --- Sidebar: settings ------------------------------------------------------------
with st.sidebar:
    st.header("Settings")
    provider_options = ["d-id", "mock"] if settings.has_did else ["mock"]
    provider = st.selectbox("Avatar engine", provider_options,
                            format_func=lambda p: {"d-id": "D-ID (lip-synced)", "mock": "Demo (no lip sync, free)"}[p],
                            help="Add DID_API_KEY to the app's secrets to enable D-ID lip sync.")
    voice_options = (["d-id"] if provider == "d-id" else []) + ["free"] + (["openai"] if settings.has_openai else [])
    voice_mode = st.selectbox("Voice", voice_options, format_func=VOICE_LABELS.get)
    voice_id = st.text_input("Voice name", settings.did_voice_id,
                             help="Microsoft neural voice, e.g. en-IN-NeerjaNeural (female), en-IN-PrabhatNeural "
                                  "(male), en-US-JennyNeural") if voice_mode != "openai" else None
    tts_style = st.text_input("OpenAI voice style", "Speak warmly and clearly, like a confident student presenter.") \
        if voice_mode == "openai" else ""

    st.subheader("Layout")
    layout = st.radio("Layout", ["sidebar", "overlay"], horizontal=True,
                      help="Sidebar shrinks the slide so the presenter never covers content.")
    position = st.selectbox("Presenter position", ["bottom-right", "bottom-left", "top-right", "top-left"]) \
        if layout == "overlay" else st.selectbox("Presenter side", ["bottom-right", "bottom-left"],
                                                 format_func=lambda p: p.split("-")[1].title())
    shape = st.radio("Presenter window", ["circle", "rounded"], horizontal=True)
    show_label = st.checkbox("Show 'AI-generated presenter' label", value=True)
    music = st.file_uploader("Background music (optional)", type=["mp3", "wav", "m4a"])
    music_volume = st.slider("Music volume", 0.0, 0.3, 0.08, 0.01) if music else 0.08

    st.divider()
    st.caption(f"OpenAI: {'✅' if settings.has_openai else '❌ (offline script drafts)'}  ·  "
               f"D-ID: {'✅' if settings.has_did else '❌ (mock only)'}")


st.title("🎤 MyAI Presenter")
st.write("Turn your PowerPoint and a photo of yourself into a narrated presentation video.")
if not (settings.has_openai and settings.has_did):
    missing = [n for n, ok in (("OpenAI", settings.has_openai), ("D-ID", settings.has_did)) if not ok]
    st.info(f"**Demo mode** ({' and '.join(missing)} key not set). "
            + ("Scripts are simple drafts built from your slide text. " if not settings.has_openai else "")
            + ("The presenter moves gently but isn't lip-synced. " if not settings.has_did else "")
            + "Add the keys in the app's Secrets for the full version.")

# --- Step 1: uploads --------------------------------------------------------------
st.header("1 · Upload")
c1, c2 = st.columns(2)
deck = c1.file_uploader("PowerPoint (.pptx)", type=["pptx"])
photo = c2.file_uploader("Front-facing photo of yourself", type=["jpg", "jpeg", "png"])
if photo:
    c2.image(photo, width=180)
consent = st.checkbox("This is my own photo (or I have the person's permission), and I understand the video "
                      "will be AI-generated.")

if st.button("Extract slides", type="primary", disabled=not (deck and photo and consent)):
    with st.spinner("Reading and rendering slides…"):
        proj = create_project(_save_upload(deck, ".pptx"), _save_upload(photo, Path(photo.name).suffix), settings)
    for k in [k for k in st.session_state if k.startswith(("script_", "ok_", "pending_", "video"))]:
        del st.session_state[k]
    st.session_state.project_root = str(proj.root)
    st.success(f"Found {len(proj.slides)} slides (rendered via {proj.render_method}).")
    if proj.render_method != "libreoffice":
        st.warning("LibreOffice was not found, so slides are shown as plain text. Install LibreOffice for full slide visuals.")

proj = _project()
if not proj:
    st.stop()

if photo and consent:  # allow swapping the photo without re-extracting
    set_photo(proj.root, _save_upload(photo, Path(photo.name).suffix))

# --- Step 2: scripts --------------------------------------------------------------
st.header("2 · Narration script")
with st.expander("Script style", expanded=not any(proj.scripts)):
    s1, s2, s3 = st.columns(3)
    audience = s1.text_input("Audience", "university classmates and professors")
    tone = s2.text_input("Tone", "clear, confident and friendly")
    seconds = s3.slider("Seconds per slide", 15, 120, 45, 5)
    extra = st.text_area("Anything the AI should know (terms, pronunciation, what to emphasise)", "")

if st.button("✍️ Draft scripts for all slides" if not any(proj.scripts) else "✍️ Re-draft all scripts"):
    bar = st.progress(0.0)
    draft_scripts(proj, settings, progress=lambda i, n, m: bar.progress(i / n, m),
                  audience=audience, tone=tone, seconds=seconds, extra_instructions=extra)
    for i in range(len(proj.slides)):  # refresh the editors with the new drafts
        st.session_state[f"script_{i}"] = proj.scripts[i]
        st.session_state[f"ok_{i}"] = False
    st.rerun()

if any(proj.scripts):
    st.info("Read every script, fix anything the AI misunderstood, then tick **Approve**. "
            "The video can only be rendered once all slides are approved.")
    for i, slide in enumerate(proj.slides):
        # Apply a pending rewrite before the widgets are drawn
        if f"pending_{i}" in st.session_state:
            st.session_state[f"script_{i}"] = st.session_state.pop(f"pending_{i}")
            st.session_state[f"ok_{i}"] = False
        st.session_state.setdefault(f"script_{i}", proj.scripts[i])
        st.session_state.setdefault(f"ok_{i}", proj.approved[i])

        left, right = st.columns([2, 3])
        left.image(proj.slide_images[i], caption=f"Slide {slide.index}: {slide.title}")
        with right:
            text = st.text_area(f"Script – slide {slide.index}", height=170, key=f"script_{i}")
            words = len(text.split())
            st.caption(f"{words} words · about {round(words / 2.4)} s")
            b1, b2, b3 = st.columns([1, 1, 2])
            ok = b1.checkbox("Approve", key=f"ok_{i}")
            if settings.has_openai and b2.button("↻ Rewrite", key=f"re_{i}"):
                from openai import OpenAI
                with st.spinner("Rewriting…"):
                    st.session_state[f"pending_{i}"] = write_slide_script(
                        OpenAI(api_key=settings.openai_api_key), settings.openai_model, proj.slides, slide,
                        audience=audience, tone=tone, seconds=seconds, extra_instructions=extra)
                st.rerun()
            rec = b3.file_uploader("…or use my own recording", type=["mp3", "wav", "m4a"], key=f"rec_{i}",
                                   label_visibility="collapsed")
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
    st.header("3 · Create video")
    approved = sum(proj.approved)
    st.write(f"Approved: **{approved}/{len(proj.slides)}** slides")
    if provider == "d-id":
        st.caption("Each slide is one D-ID video and uses credits. Unchanged slides are cached and not re-billed.")
    if st.button("🎬 Generate presentation video", type="primary", disabled=approved < len(proj.slides)):
        bar = st.progress(0.0)
        music_path = str(_save_upload(music, Path(music.name).suffix)) if music else None
        opts = RenderOptions(provider=provider, voice_mode=voice_mode, voice_id=voice_id, tts_instructions=tts_style,
                             layout=layout, position=position, shape=shape,
                             label="AI-generated presenter" if show_label else None,
                             music_path=music_path, music_volume=music_volume)
        warnings: list[str] = []
        try:
            out = render_video(proj, settings, opts, warnings=warnings,
                               progress=lambda i, n, m: bar.progress(min(i / n, 1.0), m))
            st.session_state.video = str(out)
            bar.progress(1.0, "Done")
        except Exception as e:  # noqa: BLE001
            st.error(f"Rendering failed: {e}")
        for w in warnings:
            st.warning(w)

    if st.session_state.get("video") and Path(st.session_state.video).exists():
        st.video(st.session_state.video)
        st.download_button("⬇️ Download MP4", Path(st.session_state.video).read_bytes(),
                           file_name="my_presentation.mp4", mime="video/mp4")
