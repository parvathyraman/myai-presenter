"""Presently (MyAI Presenter): Streamlit web app.

Run:  streamlit run app.py
"""

import math
import tempfile
from pathlib import Path

import streamlit as st

from myai_presenter import ui
from myai_presenter.config import get_settings
from myai_presenter.pipeline import (Project, RenderOptions, create_project, draft_scripts,
                                     render_video, set_photo)
from myai_presenter.script_writer import write_slide_script
from myai_presenter.tts import clean_recording
from myai_presenter.voice_clone import CloneError, create_voice, synthesize_clone

HERE = Path(__file__).parent
SAMPLE = HERE / "static" / "sample"

st.set_page_config(page_title="Presently · Your deck, presented by you", layout="wide",
                   initial_sidebar_state="collapsed", page_icon=str(HERE / "static" / "logo.png"))
settings = get_settings()
ui.inject_css()

# Friendly voice names -> Microsoft neural voice ids (used by D-ID and the free voice)
VOICES = {
    "Neerja · Indian English, female": "en-IN-NeerjaNeural",
    "Prabhat · Indian English, male": "en-IN-PrabhatNeural",
    "Jenny · American English, female": "en-US-JennyNeural",
    "Guy · American English, male": "en-US-GuyNeural",
    "Sonia · British English, female": "en-GB-SoniaNeural",
    "Ryan · British English, male": "en-GB-RyanNeural",
}
MY_VOICE = "My voice (cloned)"
SAMPLE_TEXT = ("Hi, I'm recording this so Presently can learn how I sound. I usually speak clearly and at a steady pace, "
               "with a little energy when something excites me. Today I'm reading a few sentences about my work, my "
               "projects, and the ideas I care about. Data tells a story when you ask it the right questions, and good "
               "presentations make that story easy to follow. Thank you for listening, and let's get started.")
PRESENTERS = {"d-id": "Talking photo (lip-synced)", "mock": "Moving photo (free preview)"}


def _save_upload(upload, suffix: str) -> Path:
    tmp = Path(tempfile.mkdtemp()) / f"upload{suffix}"
    tmp.write_bytes(upload.getbuffer())
    return tmp


def _project():
    root = st.session_state.get("project_root")
    if not root or not (Path(root) / "project.json").exists():
        return None
    return Project.load(Path(root))


def _start_over():
    for k in list(st.session_state):
        if k != "clone_voice_id":  # keep the cloned voice for the next project
            del st.session_state[k]


def _credits(scripts, recordings_count=0):
    """Rough D-ID usage: one credit per started 15 seconds of each slide clip."""
    secs = [max(3, len(s.split()) / 2.4) + 0.5 for s in scripts]
    return sum(math.ceil(x / 15) for x in secs), sum(secs)


# Settings live in Step 3 (so they work on phones too); read them here for the summary panel.
provider_options = ["d-id", "mock"] if settings.has_did else ["mock"]
provider = st.session_state.get("opt_provider", provider_options[0])
if provider not in provider_options:
    provider = provider_options[0]
VOICE_CHOICES = ([MY_VOICE] if settings.has_sarvam else []) + list(VOICES)
voice_label = st.session_state.get("opt_voice", VOICE_CHOICES[0])
if voice_label not in VOICE_CHOICES:
    voice_label = VOICE_CHOICES[0]
style = st.session_state.get("opt_style", "stage")
layout = st.session_state.get("opt_layout", "sidebar")

# --- Header ----------------------------------------------------------------------------
top_l, top_r = st.columns([3, 2], vertical_alignment="center")
with top_l:
    ui.topbar()
with top_r:
    view = st.segmented_control("View as", ["Laptop", "Tablet", "Phone"], default="Laptop", key="mp_view",
                                label_visibility="collapsed") or "Laptop"
ui.apply_view(view)
ui.hero()

proj = _project()
has_scripts = bool(proj and any(proj.scripts))
all_ok = bool(proj and proj.approved and all(proj.approved))
video_done = bool(st.session_state.get("video") and Path(st.session_state.video).exists())
current = 0 if not proj else (1 if not all_ok else 2)

# One clear "what now" line, always
if not proj:
    hint = "Add your PowerPoint and a photo of yourself below, then press **Continue**."
elif not has_scripts:
    hint = "Press **Write scripts** to get a narration script for every slide."
elif not all_ok:
    left = len(proj.slides) - sum(proj.approved)
    hint = (f"Read each script, change anything you like, then approve it. **{left} of {len(proj.slides)}** to go, "
            "or press **Approve all slides**.")
elif not video_done:
    hint = "All approved. Pick a voice and press **Make video**."
else:
    hint = "Your video is ready. Play it below and press **Download video**."
ui.tracker(current, [bool(proj), all_ok, video_done], hint)

if view == "Laptop":
    main, side = st.columns([2.35, 1], gap="large")
else:  # tablet / phone preview: one column, summary at the end
    main, side = st.container(), None


def _summary_panel():
    with st.container(border=True, key="mpcard_1"):
        total_words = sum(len(s.split()) for s in proj.scripts) if proj else 0
        mins, secs = divmod(round(total_words / 2.4), 60)
        ui.summary([
            ("Slides", str(len(proj.slides)) if proj else "–"),
            ("Video length", f"about {mins}:{secs:02d}" if has_scripts else "–"),
            ("Presenter", PRESENTERS[provider].split(" (")[0]),
        ], sum(proj.approved) if proj else 0, len(proj.slides) if proj else 0)
        if proj:
            st.button("Start a new project", on_click=_start_over, use_container_width=True)
    if not (settings.has_openai and settings.has_did):
        missing = []
        if not settings.has_openai:
            missing.append("**AI-written scripts**")
        if not settings.has_did:
            missing.append("**lip sync**")
        ui.note("Not switched on yet: " + " and ".join(missing) + ". Add the API keys in the app's Secrets.")


if side is not None:
    with side:
        _summary_panel()

with main:
    # --- Step 1: uploads --------------------------------------------------------------
    with st.container(border=True, key="mpcard_2"):
        ui.section(1, "Add your deck and photo",
                   "A **.pptx** file and a **clear, front-facing photo** of yourself, with good light.", done=bool(proj))
        c1, c2 = st.columns([3, 2], gap="large")
        deck = c1.file_uploader("Your PowerPoint (.pptx)", type=["pptx"])
        photo = c2.file_uploader("Your photo (.jpg or .png)", type=["jpg", "jpeg", "png"])
        if photo:
            c2.image(photo, width=140)
        consent = st.checkbox("This is my photo (or I have permission to use it), and I understand the video "
                              "will be AI-generated.")

        ui.checklist([("PowerPoint added", bool(deck)), ("Photo added", bool(photo)),
                      ("Permission ticked", bool(consent))])
        if st.button("Continue", type="primary", disabled=not (deck and photo and consent)):
            with st.spinner("Reading your slides…"):
                proj = create_project(_save_upload(deck, ".pptx"), _save_upload(photo, Path(photo.name).suffix),
                                      settings)
            for k in [k for k in st.session_state if k.startswith(("script_", "ok_", "pending_", "video", "mic_", "rec_"))]:
                del st.session_state[k]
            st.session_state.project_root = str(proj.root)
            st.session_state.render_note = proj.render_method != "libreoffice"
            st.rerun()

        with st.expander("No deck handy? Try the 3-slide sample"):
            st.caption("Loads a short demo deck so you can see how Presently works. For a talking video, add your "
                       "photo above and tick the permission box first.")
            if st.button("Use the sample deck"):
                sample_photo = (_save_upload(photo, Path(photo.name).suffix) if (photo and consent)
                                else SAMPLE / "sample_photo.jpg")
                proj = create_project(SAMPLE / "sample_deck.pptx", sample_photo, settings)
                for k in [k for k in st.session_state if k.startswith(("script_", "ok_", "pending_", "video", "mic_", "rec_"))]:
                    del st.session_state[k]
                st.session_state.project_root = str(proj.root)
                st.rerun()

        if proj:
            st.success(f"Ready: {len(proj.slides)} slides read.")
            if st.session_state.get("render_note"):
                st.warning("Slides are shown as plain text because LibreOffice isn't installed on this server.")
            if photo and consent:  # allow swapping the photo without re-reading the deck
                set_photo(proj.root, _save_upload(photo, Path(photo.name).suffix))

    if not proj:
        st.stop()

    # --- Step 2: scripts --------------------------------------------------------------
    with st.container(border=True, key="mpcard_3"):
        ui.section(2, "Check what you'll say",
                   "Each slide gets a script. **Edit it freely**, or **record your own voice**, then approve it.",
                   done=all_ok, meta=f"{sum(proj.approved)} of {len(proj.slides)} approved" if has_scripts else "")
        with st.expander("Script settings", expanded=False):
            s1, s2 = st.columns(2)
            audience = s1.text_input("Who's watching?", "university classmates and professors")
            tone = s2.text_input("Tone", "clear, confident and friendly")
            seconds = st.slider("Seconds per slide", 15, 120, 30, 5)
            extra = st.text_area("Anything the AI should know (terms, pronunciation, what to stress)", "")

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
                        text = st.text_area(f"Script for slide {slide.index}", height=170, key=f"script_{i}")
                        words = len(text.split())
                        st.caption(f"{words} words · about {round(words / 2.4)} seconds")

                        st.markdown("**🎙️ Say it in your own voice** (optional)")
                        mic = st.audio_input("Press the mic, read the script above, press stop",
                                             key=f"mic_{i}", label_visibility="visible")
                        with st.expander("…or upload a recording instead"):
                            rec = st.file_uploader("Audio file (.mp3, .wav, .m4a)", type=["mp3", "wav", "m4a"],
                                                   key=f"rec_{i}")
                        source = mic or rec
                        if source:
                            raw = proj.root / "audio" / f"raw_slide_{slide.index:03d}{Path(source.name).suffix or '.wav'}"
                            raw.parent.mkdir(exist_ok=True)
                            data = bytes(source.getbuffer())
                            if not raw.exists() or raw.read_bytes() != data or str(slide.index) not in proj.recordings:
                                raw.write_bytes(data)
                                dest = clean_recording(raw, raw.with_name(f"own_slide_{slide.index:03d}.mp3"),
                                                       settings.ffmpeg_bin)
                                proj.recordings[str(slide.index)] = str(dest)
                                proj.save()
                            st.audio(proj.recordings[str(slide.index)])
                            st.caption("✓ Your voice will be used for this slide (cleaned up automatically).")
                        elif str(slide.index) in proj.recordings:
                            proj.recordings.pop(str(slide.index))
                            proj.save()

                        b1, b2 = st.columns([1, 1])
                        ok = b1.checkbox("Approve this slide", key=f"ok_{i}")
                        if settings.has_openai and b2.button("Rewrite with AI", key=f"re_{i}"):
                            from openai import OpenAI
                            with st.spinner("Rewriting…"):
                                st.session_state[f"pending_{i}"] = write_slide_script(
                                    OpenAI(api_key=settings.openai_api_key), settings.openai_model, proj.slides, slide,
                                    audience=audience, tone=tone, seconds=seconds, extra_instructions=extra)
                            st.rerun()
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

            st.button("Approve all slides", type="primary" if not all(proj.approved) else "secondary",
                      disabled=all(proj.approved), on_click=_approve_all)

    if not has_scripts:
        st.stop()

    # --- Step 3: settings + render ---------------------------------------------------------
    approved = sum(proj.approved)
    with st.container(border=True, key="mpcard_4"):
        ui.section(3, "Make your video", "Pick how you'll look and sound, then press **Make video**.",
                   done=video_done)

        v1, v2 = st.columns(2)
        provider = v1.selectbox("Presenter", provider_options, format_func=PRESENTERS.get, key="opt_provider",
                                help="Talking photo moves your lips in sync with the voice (uses D-ID credits). "
                                     "Moving photo is a free preview without lip sync.")
        voice_label = v2.selectbox("Voice", VOICE_CHOICES, key="opt_voice",
                                   help="Used for any slide where you didn't record yourself in Step 2. "
                                        "'My voice (cloned)' reads every script in your own voice.")
        clone_id = st.session_state.get("clone_voice_id") or settings.sarvam_voice_id
        if voice_label == MY_VOICE:
            with st.container(border=True, key="mpcard_voice"):
                if clone_id:
                    st.success("Your voice is ready. Every script will be read in your voice.")
                    if not settings.sarvam_voice_id:
                        st.caption(f"To keep this voice for next time, add `SARVAM_VOICE_ID = \"{clone_id}\"` "
                                   "to the app's Secrets.")
                    h1, h2 = st.columns(2)
                    if h1.button("Hear a preview", use_container_width=True):
                        first = next((x for x in proj.scripts if x.strip()), "Hi everyone, welcome to my presentation.")
                        preview = proj.root / "audio" / "clone_preview.mp3"
                        try:
                            with st.spinner("Reading in your voice…"):
                                synthesize_clone(" ".join(first.split()[:40]), preview, clone_id,
                                                 settings.sarvam_api_key, ffmpeg=settings.ffmpeg_bin)
                            st.audio(str(preview))
                        except CloneError as e:
                            st.error(str(e))
                    if h2.button("Record a new sample", use_container_width=True):
                        st.session_state.pop("clone_voice_id", None)
                        st.rerun()
                else:
                    st.markdown("**Teach Presently your voice (one time, about a minute)**")
                    st.caption("Find a quiet room, press the mic, and read this out at your normal pace:")
                    st.info(SAMPLE_TEXT)
                    sample = st.audio_input("Record your voice sample (30–60 seconds)", key="clone_mic")
                    with st.expander("…or upload a recording of yourself instead"):
                        sample_up = st.file_uploader("Audio file", type=["mp3", "wav", "m4a"], key="clone_up")
                    src = sample or sample_up
                    agree = st.checkbox("This is my own voice, and I agree to Presently creating an AI copy of it "
                                        "with Sarvam AI.", key="clone_ok")
                    if st.button("Create my voice", type="primary", disabled=not (src and agree)):
                        raw = proj.root / "audio" / f"voice_sample{Path(src.name).suffix or '.wav'}"
                        raw.parent.mkdir(exist_ok=True)
                        raw.write_bytes(src.getbuffer())
                        try:
                            with st.spinner("Creating your voice… (about 10 seconds)"):
                                st.session_state.clone_voice_id = create_voice(raw, settings.sarvam_api_key,
                                                                               ffmpeg=settings.ffmpeg_bin)
                            st.rerun()
                        except CloneError as e:
                            st.error(str(e))
        recorded = len(proj.recordings)
        if recorded:
            other = "your cloned voice" if voice_label == MY_VOICE else "the AI voice"
            st.caption(f"🎙️ {recorded} of {len(proj.slides)} slides use your own recording; the rest use {other}.")

        with st.expander("Video look and music"):
            l1, l2 = st.columns(2)
            style = l1.radio("Background", ["stage", "light"], horizontal=True, key="opt_style",
                             format_func={"stage": "Midnight", "light": "Light"}.get)
            layout = l2.radio("Layout", ["sidebar", "overlay"], horizontal=True, key="opt_layout",
                              format_func={"sidebar": "Side by side", "overlay": "Over the slide"}.get)
            l3, l4 = st.columns(2)
            position = l3.selectbox("Where you appear", ["bottom-right", "bottom-left"] if layout == "sidebar"
                                    else ["bottom-right", "bottom-left", "top-right", "top-left"],
                                    format_func=lambda p: p.replace("-", " ").capitalize())
            shape = l4.radio("Frame", ["circle", "rounded"], horizontal=True, format_func=str.capitalize)
            show_label = st.checkbox("Show the 'AI-generated presenter' label", value=True)
            music = st.file_uploader("Background music (optional)", type=["mp3", "wav", "m4a"])
            music_volume = st.slider("Music volume", 0.0, 0.3, 0.08, 0.01) if music else 0.08

        if provider == "d-id":
            credits, total = _credits(proj.scripts)
            msg = (f"This video will use about **{credits} D-ID credits** (~{math.ceil(credits / 4)} min of D-ID time). "
                   "Unchanged slides aren't charged again if you re-make the video.")
            (st.warning if credits > 12 else st.info)(
                msg + (" That's more than a free trial usually has, so try fewer slides first." if credits > 12 else ""))
        else:
            st.caption("Free preview: no lip sync, ready in about a minute.")

        if approved < len(proj.slides):
            st.caption(f"Approve the remaining {len(proj.slides) - approved} slide(s) in Step 2 to unlock this button.")
        need_sample = voice_label == MY_VOICE and not clone_id
        if need_sample:
            st.caption("Create your voice above to unlock this button.")
        if st.button("Make video", type="primary", disabled=approved < len(proj.slides) or need_sample,
                     use_container_width=True):
            bar = st.progress(0.0, "Starting…")
            music_path = str(_save_upload(music, Path(music.name).suffix)) if music else None
            mine = voice_label == MY_VOICE
            opts = RenderOptions(provider=provider,
                                 voice_mode="clone" if mine else ("d-id" if provider == "d-id" else "free"),
                                 voice_id=None if mine else VOICES[voice_label], clone_voice_id=clone_id if mine else None,
                                 style=style, layout=layout, position=position,
                                 shape=shape, label="AI-generated presenter" if show_label else None,
                                 music_path=music_path, music_volume=music_volume)
            warnings: list[str] = []
            try:
                out = render_video(proj, settings, opts, warnings=warnings,
                                   progress=lambda i, n, m: bar.progress(min(i / n, 1.0), m))
                st.session_state.video = str(out)
                st.session_state.video_warnings = warnings
                st.rerun()
            except Exception as e:  # noqa: BLE001
                st.error(f"The video couldn't be made. {e}")

        if video_done:
            for w in st.session_state.get("video_warnings", []):
                st.warning(w)
            st.video(st.session_state.video)
            st.download_button("Download video (MP4)", Path(st.session_state.video).read_bytes(),
                               file_name="my_presentation.mp4", mime="video/mp4", use_container_width=True)

if side is None and proj:
    _summary_panel()
