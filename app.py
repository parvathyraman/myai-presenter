"""Presently (MyAI Presenter): Streamlit web app.

Run:  streamlit run app.py
"""

from __future__ import annotations

import tempfile
from pathlib import Path

import streamlit as st

from myai_presenter import ui
from myai_presenter.config import get_settings
from myai_presenter.pipeline import (Project, RenderOptions, create_project, draft_scripts,
                                     render_video, set_photo)
from myai_presenter.script_writer import write_slide_script

st.set_page_config(page_title="Presently · Your deck, presented by you", layout="wide",
                   page_icon=str(Path(__file__).parent / "static" / "logo.png"))
settings = get_settings()
ui.inject_css()


def _save_upload(upload, suffix: str) -> Path:
    tmp = Path(tempfile.mkdtemp()) / f"upload{suffix}"
    tmp.write_bytes(upload.getbuffer())
    return tmp


def _project() -> Project | None:
    root = st.session_state.get("project_root")
    if not root or not (Path(root) / "project.json").exists():
        return None
    return Project.load(Path(root))


VOICE_LABELS = {"d-id": "D-ID voice", "free": "Free neural voice", "openai": "OpenAI voice"}

# --- Sidebar: studio settings, grouped ----------------------------------------------
with st.sidebar:
    ui.sidebar_header()

    with st.expander("🎙️  Presenter and voice", expanded=True):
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

    with st.expander("🎬  Video look", expanded=True):
        style = st.radio("Background", ["stage", "light"], horizontal=True,
                         format_func={"stage": "Midnight stage", "light": "Light"}.get)
        layout = st.radio("Layout", ["sidebar", "overlay"], horizontal=True,
                          format_func={"sidebar": "Side by side", "overlay": "Over slide"}.get,
                          help="Side by side shrinks the slide so you never cover its content.")
        position = st.selectbox("Presenter position", ["bottom-right", "bottom-left", "top-right", "top-left"],
                                format_func=lambda p: p.replace("-", " ").capitalize()) \
            if layout == "overlay" else st.selectbox("Presenter side", ["bottom-right", "bottom-left"],
                                                     format_func=lambda p: p.split("-")[1].title())
        shape = st.radio("Frame", ["circle", "rounded"], horizontal=True, format_func=str.capitalize)
        show_label = st.checkbox("Show 'AI-generated presenter' label", value=True)

    with st.expander("🎵  Background music", expanded=False):
        music = st.file_uploader("Music file (optional)", type=["mp3", "wav", "m4a"])
        music_volume = st.slider("Volume", 0.0, 0.3, 0.08, 0.01) if music else 0.08



# --- Header ----------------------------------------------------------------------------
ui.topbar(settings.has_openai, settings.has_did)
ui.hero()

proj = _project()
has_scripts = bool(proj and any(proj.scripts))
all_ok = bool(proj and proj.approved and all(proj.approved))
video_done = bool(st.session_state.get("video") and Path(st.session_state.video).exists())
current = 0 if not proj else (1 if not all_ok else 2)
ui.steps(current, [bool(proj), all_ok, video_done])

if not (settings.has_openai and settings.has_did):
    notes = []
    if not settings.has_openai:
        notes.append("scripts are **simple drafts** built from your slide text")
    if not settings.has_did:
        notes.append("your photo moves gently but **isn't lip-synced**")
    ui.note("Preview mode: " + " and ".join(notes) + ". Add API keys in the app's Secrets for the full version.")

main, side = st.columns([2.35, 1], gap="large")

with side:
    with st.container(border=True):
        total_words = sum(len(s.split()) for s in proj.scripts) if proj else 0
        mins, secs = divmod(round(total_words / 2.4), 60)
        ui.summary([
            ("Slides", str(len(proj.slides)) if proj else "–"),
            ("Script length", f"{total_words} words" if has_scripts else "–"),
            ("Video length", f"about {mins}:{secs:02d}" if has_scripts else "–"),
            ("Presenter", "Lip-synced" if provider == "d-id" else "Preview"),
            ("Voice", VOICE_LABELS.get(voice_mode, voice_mode)),
            ("Look", ("Midnight" if style == "stage" else "Light") + (", side by side" if layout == "sidebar" else ", over slide")),
        ], sum(proj.approved) if proj else 0, len(proj.slides) if proj else 0)

with main:
    # --- Step 1: uploads --------------------------------------------------------------
    with st.container(border=True):
        ui.section(1, "Upload your deck and photo",
                   "A **.pptx file**, plus a **clear, front-facing photo** with good light.", done=bool(proj))
        c1, c2 = st.columns([3, 2], gap="large")
        deck = c1.file_uploader("PowerPoint deck (.pptx)", type=["pptx"])
        photo = c2.file_uploader("Your photo", type=["jpg", "jpeg", "png"])
        if photo:
            c2.image(photo, width=150)
        consent = st.checkbox("This is my own photo, or I have the person's permission, and I understand the video "
                              "will be AI-generated.")

        SAMPLE = Path(__file__).parent / "static" / "sample"
        b1, b2, _ = st.columns([1, 1.4, 2])
        read_clicked = b1.button("Read slides", type="primary", disabled=not (deck and photo and consent))
        sample_clicked = b2.button("Try a sample deck", help="Loads a 3-slide demo deck. Uses your photo if you've uploaded one; otherwise an illustrated face, "
                                       "which works for the preview but not for D-ID lip sync.")
        if read_clicked or sample_clicked:
            with st.spinner("Reading your slides…"):
                if sample_clicked:
                    # Use the uploaded photo if there is one: D-ID needs a real face, not the illustrated sample.
                    sample_photo = (_save_upload(photo, Path(photo.name).suffix) if (photo and consent)
                                    else SAMPLE / "sample_photo.jpg")
                    proj = create_project(SAMPLE / "sample_deck.pptx", sample_photo, settings)
                else:
                    proj = create_project(_save_upload(deck, ".pptx"), _save_upload(photo, Path(photo.name).suffix),
                                          settings)
            for k in [k for k in st.session_state if k.startswith(("script_", "ok_", "pending_", "video"))]:
                del st.session_state[k]
            st.session_state.project_root = str(proj.root)
            st.session_state.render_note = proj.render_method != "libreoffice"
            st.rerun()

        if proj:
            st.success(f"Read {len(proj.slides)} slides.")
            if st.session_state.get("render_note"):
                st.warning("Slides are shown as plain text because LibreOffice isn't installed on this server.")
            if photo and consent:  # allow swapping the photo without re-reading the deck
                set_photo(proj.root, _save_upload(photo, Path(photo.name).suffix))

    if not proj:
        st.stop()

    # --- Step 2: scripts --------------------------------------------------------------
    with st.container(border=True):
        ui.section(2, "Check the script for each slide",
                   "Edit anything the AI got wrong, then **approve each slide**. Nothing is rendered until you do.",
                   done=all_ok, meta=f"{sum(proj.approved)} of {len(proj.slides)} approved" if has_scripts else "")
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

        if has_scripts:
            tabs = st.tabs([f"Slide {s.index}" + (" ✓" if ok else "") for s, ok in zip(proj.slides, proj.approved)])
            for i, (slide, tab) in enumerate(zip(proj.slides, tabs)):
                if f"pending_{i}" in st.session_state:  # apply a pending rewrite before the widgets are drawn
                    st.session_state[f"script_{i}"] = st.session_state.pop(f"pending_{i}")
                    st.session_state[f"ok_{i}"] = False
                st.session_state.setdefault(f"script_{i}", proj.scripts[i])
                st.session_state.setdefault(f"ok_{i}", proj.approved[i])
                with tab:
                    left, right = st.columns([2, 3], gap="large")
                    left.image(proj.slide_images[i], caption=slide.title or f"Slide {slide.index}")
                    with right:
                        text = st.text_area(f"Script for slide {slide.index}", height=190, key=f"script_{i}")
                        words = len(text.split())
                        st.caption(f"{words} words, about {round(words / 2.4)} seconds")
                        b1, b2 = st.columns([1, 1])
                        ok = b1.checkbox("Approve this slide", key=f"ok_{i}")
                        if settings.has_openai and b2.button("Rewrite", key=f"re_{i}"):
                            from openai import OpenAI
                            with st.spinner("Rewriting…"):
                                st.session_state[f"pending_{i}"] = write_slide_script(
                                    OpenAI(api_key=settings.openai_api_key), settings.openai_model, proj.slides, slide,
                                    audience=audience, tone=tone, seconds=seconds, extra_instructions=extra)
                            st.rerun()
                        rec = st.file_uploader("Use my own recording instead (optional)", type=["mp3", "wav", "m4a"],
                                               key=f"rec_{i}")
                        if rec:
                            dest = proj.root / "audio" / f"own_slide_{slide.index:03d}{Path(rec.name).suffix}"
                            dest.parent.mkdir(exist_ok=True)
                            dest.write_bytes(rec.getbuffer())
                            proj.recordings[str(slide.index)] = str(dest)
                            st.caption("🎙️ Your recording will be used for this slide.")
                        elif str(slide.index) in proj.recordings:
                            proj.recordings.pop(str(slide.index))
                changed = proj.scripts[i] != text or proj.approved[i] != ok
                proj.scripts[i] = text
                proj.approved[i] = ok
                if changed:
                    proj.save()
                    st.rerun()
            proj.save()
            def _approve_all(n=len(proj.slides), root=proj.root):
                for i in range(n):
                    st.session_state[f"ok_{i}"] = True
                p = Project.load(root)
                p.approved = [True] * n
                p.save()

            st.button("Approve all slides", disabled=all(proj.approved), on_click=_approve_all)

    if not has_scripts:
        st.stop()

    # --- Step 3: render ---------------------------------------------------------------
    approved = sum(proj.approved)
    with st.container(border=True):
        ui.section(3, "Make your video",
                ("All slides approved. " if approved == len(proj.slides) else
                 f"Approve the remaining **{len(proj.slides) - approved} slides** first. ")
                + ("Each slide uses **D-ID credits**; unchanged slides aren't charged again." if provider == "d-id"
                   else "This preview is **free** and takes about a minute."),
                done=video_done)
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

        if video_done:
            for w in st.session_state.get("video_warnings", []):
                st.warning(w)
            st.video(st.session_state.video)
            st.download_button("Download video (MP4)", Path(st.session_state.video).read_bytes(),
                               file_name="my_presentation.mp4", mime="video/mp4")
