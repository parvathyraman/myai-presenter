# Presently

<img src="static/logo.svg" width="72" alt="Presently logo">

**Your deck, presented by you.** (Project name: MyAI Presenter)

Turn a PowerPoint deck and one photo of yourself into a narrated presentation video, with your photo animated as a talking presenter beside the slides.

```
deck.pptx ─► read slides ─► AI drafts a script per slide ─► YOU edit & approve
                                                              │
photo.jpg ─────────────────────────► talking-avatar video per slide (D-ID)
                                                              │
slide images (LibreOffice) ─► FFmpeg: slide + presenter window ─► presentation.mp4
```

## Features
- Reads titles, bullet points, tables and **speaker notes** from every slide (`python-pptx`)
- Renders slides as real images through LibreOffice, with a plain-text fallback
- Drafts natural first-person narration with the OpenAI API, using the speaker notes as the presenter's intent and told not to invent facts
- **Edit-and-approve step:** the video can't be rendered until every script is approved
- Voice options: D-ID built-in neural voices, a **free neural voice** (no key), OpenAI TTS, or **your own recording per slide**
- Lip-synced talking avatar from a single photo (D-ID Talks API)
- Navy-and-gold design with Instrument Serif and Inter Tight (bundled, no Google Fonts needed) and a spotlight intro; videos in a matching dark stage or light style
- Layouts: side by side (nothing covered) or over the slide; circle or rounded frame; four positions
- "AI-generated presenter" label on by default; optional background music
- Caching: re-rendering after editing one slide only re-generates (and re-bills) that slide
- **Demo mode:** works with no API keys at all (simple scripts, free voice, no lip sync)
- Pluggable avatar providers (`myai_presenter/avatar/`), so HeyGen or a local model can be added

## Project structure
```
app.py                      Streamlit web app
cli.py                      Command-line runner
myai_presenter/
  pptx_reader.py            Slide text, tables, notes
  slide_renderer.py         PPTX → PDF → 1920×1080 PNGs
  script_writer.py          OpenAI narration (+ offline fallback)
  tts.py                    Optional OpenAI text-to-speech
  avatar/did.py             D-ID: upload photo/audio → create talk → poll → download
  avatar/mock.py            Free offline stand-in
  composer.py               FFmpeg compositing and joining
  pipeline.py               The workflow, saved as a project folder
tests/                      pytest suite + sample deck/photo generator
```

## Setup
1. **Install Python 3.10+**, **FFmpeg** and **LibreOffice**, and make sure `ffmpeg` and `soffice` run from a terminal.
   - Windows: `winget install Gyan.FFmpeg` and `winget install TheDocumentFoundation.LibreOffice`
   - macOS: `brew install ffmpeg` and `brew install --cask libreoffice`
   - Ubuntu: `sudo apt install ffmpeg libreoffice`
2. Create a virtual environment and install the dependencies:
   ```bash
   python -m venv .venv
   # Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
   pip install -r requirements.txt
   ```
   (use `requirements-dev.txt` instead if you want to run the tests)
3. Copy `.env.example` to `.env` and add your keys (optional: without them the app runs in demo mode):
   - `OPENAI_API_KEY` from platform.openai.com (pay-as-you-go; script writing costs very little)
   - `DID_API_KEY` from the D-ID Studio → API Keys page (D-ID charges credits per video)
4. Run the tests: `pytest -q`
5. Start the app: `streamlit run app.py`

## Deploy on Streamlit Community Cloud (free)
1. Push this folder to a GitHub repository.
2. Go to share.streamlit.io, sign in with GitHub, and click **Create app** → *Deploy a public app from GitHub*.
3. Pick the repository, branch `main`, main file `app.py`. Under **Advanced settings**, choose Python 3.12 and paste your secrets (see `.streamlit/secrets.toml.example`):
   ```toml
   OPENAI_API_KEY = "sk-..."     # optional
   DID_API_KEY = "..."           # optional
   ```
4. Click **Deploy**. `packages.txt` makes Streamlit install FFmpeg and LibreOffice automatically, so the first build takes a few minutes.
5. To add keys later: app menu → **Settings** → **Secrets**, then save. The app restarts with the new keys.

The app has no login, so anyone with the link can use it. That's fine in free preview mode. Once you add OpenAI or D-ID keys, anyone using the app spends your credits, so share the link carefully or set spending limits in those accounts.

## Using it
1. Upload your `.pptx` and a clear, front-facing, well-lit photo (head and shoulders, neutral background, no sunglasses).
2. Tick the consent box and click **Extract slides**.
3. Click **Draft scripts**, then read each one, fix terms the AI got wrong, and tick **Approve**.
4. Choose a voice and layout in the sidebar. Try **mock** first to check timing for free, then switch to **d-id**.
5. Click **Generate** and download the MP4.

Command-line alternative:
```bash
python cli.py deck.pptx photo.jpg --provider mock --yes          # free preview
python cli.py deck.pptx photo.jpg --draft-only                   # write scripts, then edit project.json
python cli.py --project workspace/<id> --render --yes            # render with D-ID
```

## Costs and limits
- D-ID uses credits for each slide clip, so try a 3–5 slide deck first. Check D-ID's current pricing and trial credits before rendering a long deck.
- Scripts are written per slide. Keep each slide's narration under about 2 minutes.
- OpenAI says `gpt-4o-mini-tts` shuts down on 6 January 2027. The default voice here is D-ID's built-in voice, so the app is unaffected.

## Responsible use
Only animate your own photo, or a photo of someone who has given permission. Keep the AI-generated label on when you share the video. Don't commit `.env`, personal photos or confidential decks (`.gitignore` already excludes them).

## Roadmap
- HeyGen provider and a local open-source provider (SadTalker / Wav2Lip) for free rendering on a GPU
- Voice cloning from a consented voice sample (e.g. ElevenLabs), passed to D-ID as audio
- Read slide images with a vision model so charts and diagrams get explained too
- Subtitles (.srt) generated from the approved scripts

## Your own cloned voice (optional, Sarvam AI)
Add `SARVAM_API_KEY` to Secrets and a **My voice (cloned)** option appears in Step 3. Record a short sample once
(30–60 s, the app gives you text to read), tick the consent box and press **Create my voice**. Every script is then read in
your voice and lip-synced by D-ID. Paste the voice id into `SARVAM_VOICE_ID` to keep it across sessions.
Sarvam's instant voice cloning is in beta and billed per character.
