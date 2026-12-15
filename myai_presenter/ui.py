"""Visual styling for the Streamlit app: navy and gold.

Palette
  navy     #0E1726  page background
  panel    #16223A  panels, inputs
  gold     #C9A45C  accent: buttons, focus, progress, spotlight
  ivory    #F3EEE3  headings
  mist     #C9D1DE  body text
Type: Instrument Serif (headings), Inter Tight (body). Both are bundled in
static/fonts (SIL Open Font License) so they load without Google Fonts.
"""

from __future__ import annotations

import html

import streamlit as st

CSS = """
<style>
@font-face { font-family: 'Instrument Serif'; font-style: normal; font-weight: 400; font-display: swap;
  src: url('app/static/fonts/InstrumentSerif-Regular.woff2') format('woff2'); }
@font-face { font-family: 'Instrument Serif'; font-style: italic; font-weight: 400; font-display: swap;
  src: url('app/static/fonts/InstrumentSerif-Italic.woff2') format('woff2'); }
@font-face { font-family: 'Inter Tight'; font-style: normal; font-weight: 100 900; font-display: swap;
  src: url('app/static/fonts/InterTight-Variable.woff2') format('woff2'); }

:root {
  --night: #0E1726;
  --velvet: #16223A;
  --velvet-2: #1D2B47;
  --line: rgba(220, 228, 240, 0.10);
  --iris: #C9A45C;
  --iris-deep: #B48D45;
  --on-accent: #0E1726;
  --spot: #C9A45C;
  --lavender: #C9D1DE;
  --white: #F3EEE3;
  --muted: #8D98AB;
}

/* ---- base ---------------------------------------------------------------- */
html, body, [data-testid="stAppViewContainer"], [data-testid="stSidebar"],
.stMarkdown, p, label, input, textarea, button, li {
  font-family: 'Inter Tight', system-ui, sans-serif !important;
}
[data-testid="stAppViewContainer"] {
  background:
    radial-gradient(1200px 600px at 50% -10%, rgba(201, 164, 92, 0.18), transparent 60%),
    var(--night);
  color: var(--lavender);
}
[data-testid="stHeader"] { background: transparent; }
[data-testid="stMainBlockContainer"], .block-container { max-width: 1120px; padding-top: 2.5rem; }
h1, h2, h3, h4 {
  font-family: 'Instrument Serif', Georgia, serif !important;
  font-weight: 400 !important;
  color: var(--white) !important;
  letter-spacing: -0.01em;
}
p, li, label, [data-testid="stCaptionContainer"] { color: var(--lavender); }
[data-testid="stCaptionContainer"] { color: var(--muted) !important; }
a { color: var(--iris) !important; }
::selection { background: rgba(201, 164, 92, 0.40); color: var(--white); }

/* ---- hero: the one orchestrated moment ---------------------------------- */
.mp-hero {
  position: relative;
  overflow: hidden;
  padding: 3.2rem 2.6rem 2.8rem;
  margin-bottom: 2.4rem;
  border-radius: 28px;
  background: linear-gradient(180deg, #142036 0%, #0E1726 100%);
  border: 1px solid var(--line);
}
.mp-hero .beam {
  position: absolute;
  top: -40%;
  left: 8%;
  width: 46%;
  height: 190%;
  background: linear-gradient(180deg, rgba(201, 164, 92, 0.24), rgba(201, 164, 92, 0.04) 55%, transparent 80%);
  clip-path: polygon(42% 0, 58% 0, 100% 100%, 0 100%);
  filter: blur(18px);
  transform-origin: 50% 0;
  animation: mp-sweep 2.4s cubic-bezier(.22, .9, .28, 1) both;
  pointer-events: none;
}
.mp-hero .pool {
  position: absolute;
  left: 4%;
  bottom: -60px;
  width: 54%;
  height: 120px;
  border-radius: 50%;
  background: radial-gradient(closest-side, rgba(201, 164, 92, 0.18), transparent);
  animation: mp-pool 2.4s ease-out both;
  pointer-events: none;
}
.mp-hero .brand {
  position: relative;
  display: inline-flex;
  align-items: center;
  gap: .55rem;
  margin: 0 0 1.4rem;
  color: var(--muted);
  font-weight: 600;
  font-size: .95rem;
}
.mp-hero .brand i {
  width: 10px; height: 10px; border-radius: 50%;
  background: var(--spot);
  box-shadow: 0 0 14px var(--spot);
}
.mp-hero h1 {
  position: relative;
  margin: 0;
  font-size: clamp(3.2rem, 7.4vw, 5.8rem) !important;
  line-height: .98 !important;
  font-weight: 400 !important;
  max-width: none;
  text-wrap: balance;
  animation: mp-lit 2.4s ease-out both;
}
.mp-hero p.sub {
  position: relative;
  max-width: 46ch;
  margin: 1.2rem 0 0;
  font-size: 1.15rem;
  line-height: 1.55;
  color: var(--lavender);
  animation: mp-lit 2.4s .25s ease-out both;
}
.mp-hero h1 span.l { display: block; }
@media (min-width: 641px) { .mp-hero h1 span.l { white-space: nowrap; } }
.mp-hero h1 a, .mp-hero h1 [data-testid="stHeaderActionElements"] { display: none !important; }
@keyframes mp-sweep {
  0%   { transform: rotate(-38deg); opacity: 0; }
  30%  { opacity: 1; }
  100% { transform: rotate(-12deg); opacity: 1; }
}
@keyframes mp-pool { 0% { opacity: 0; } 60% { opacity: 0; } 100% { opacity: 1; } }
@keyframes mp-lit  { 0% { opacity: .25; } 55% { opacity: .25; } 100% { opacity: 1; } }

/* ---- steps (a real sequence, so they are numbered) ----------------------- */
.mp-step {
  display: flex;
  gap: 1rem;
  align-items: flex-start;
  margin: 2.6rem 0 1.1rem;
}
.mp-step .n {
  flex: none;
  display: grid; place-items: center;
  width: 2.6rem; height: 2.6rem;
  border-radius: 50%;
  font-family: 'Inter Tight', sans-serif;
  font-weight: 600;
  font-size: 1.05rem;
  color: var(--white);
  background: var(--velvet-2);
  border: 1px solid var(--line);
}
.mp-step.active .n {
  color: var(--on-accent);
  background: linear-gradient(135deg, #D4B26C, var(--iris-deep));
  border-color: transparent;
  box-shadow: 0 0 0 6px rgba(201, 164, 92, 0.18);
}
.mp-step.done .n { background: #2F6B57; border-color: transparent; }
.mp-step h3 { margin: 0 0 .15rem !important; padding: 0 !important; font-size: 2.1rem !important; line-height: 1.1 !important; }
.mp-step p { margin: 0; color: var(--muted); }
.mp-step > div { padding-top: .1rem; }

/* ---- inputs ------------------------------------------------------------------ */
[data-testid="stFileUploaderDropzone"] {
  background: var(--velvet) !important;
  border: 1.5px dashed rgba(201, 164, 92, 0.40) !important;
  border-radius: 18px !important;
  transition: border-color .2s ease, background .2s ease;
}
[data-testid="stFileUploaderDropzone"]:hover {
  border-color: var(--iris) !important;
  background: #1A2843 !important;
}
textarea, input[type="text"], input[type="password"], [data-baseweb="select"] > div {
  background: var(--velvet) !important;
  color: var(--white) !important;
  border-radius: 12px !important;
  border-color: var(--line) !important;
}
textarea { line-height: 1.6 !important; font-size: 1rem !important; }
textarea:focus, input:focus { border-color: var(--iris) !important; box-shadow: 0 0 0 3px rgba(201, 164, 92, .25) !important; }
[data-testid="stExpander"] details {
  background: var(--velvet);
  border: 1px solid var(--line) !important;
  border-radius: 16px;
}

/* ---- buttons: motion answers the click ----------------------------------- */
.stButton > button, .stDownloadButton > button {
  border-radius: 999px !important;
  padding: .6rem 1.4rem !important;
  font-weight: 600 !important;
  border: 1px solid var(--line) !important;
  background: var(--velvet-2) !important;
  color: var(--white) !important;
  transition: transform .15s ease, box-shadow .2s ease, background .2s ease;
}
.stButton > button:hover { background: #243556 !important; }
.stButton > button[kind="primary"] *, .stDownloadButton > button * { color: var(--on-accent) !important; font-weight: 600 !important; }
.stButton > button[kind="primary"], .stDownloadButton > button {
  background: linear-gradient(135deg, #D4B26C, var(--iris-deep)) !important;
  color: var(--on-accent) !important;
  border-color: transparent !important;
  box-shadow: 0 8px 26px -10px rgba(201, 164, 92, .55);
}
.stButton > button[kind="primary"]:hover, .stDownloadButton > button:hover {
  transform: translateY(-1px);
  box-shadow: 0 12px 32px -10px rgba(201, 164, 92, .8);
}
.stButton > button:active { transform: translateY(1px) scale(.98); }
.stButton > button:disabled { opacity: .4; box-shadow: none !important; }
button:focus-visible { outline: 2px solid var(--white) !important; outline-offset: 3px; }

/* ---- slide rows, progress, alerts ---------------------------------------- */
[data-testid="stImage"] img { border-radius: 14px; border: 1px solid var(--line); }
[data-testid="stProgress"] div[role="progressbar"] > div > div {
  background: linear-gradient(90deg, var(--iris-deep), var(--iris), #E3C98F) !important;
}
[data-testid="stAlert"] > div {
  border-radius: 14px !important;
  background: var(--velvet) !important;
  border: 1px solid var(--line) !important;
  border-left: 3px solid var(--iris) !important;
  color: var(--lavender) !important;
}
[data-testid="stAlertContentSuccess"], [data-testid="stAlert"]:has([data-testid="stAlertContentSuccess"]) > div { border-left-color: #4FD1A5 !important; }
[data-testid="stAlert"]:has([data-testid="stAlertContentWarning"]) > div { border-left-color: var(--spot) !important; }
[data-testid="stAlert"]:has([data-testid="stAlertContentError"]) > div { border-left-color: #FF6B8B !important; }
hr { border-color: var(--line) !important; }
[data-testid="stVideo"] video, video { border-radius: 20px; box-shadow: 0 30px 80px -30px rgba(0,0,0,.55); }

/* ---- sidebar --------------------------------------------------------------------- */
[data-testid="stSidebar"] {
  background: #0B1320;
  border-right: 1px solid var(--line);
}
[data-testid="stSidebar"] h2 { font-size: 1.9rem !important; }
[data-testid="stSidebar"] h3 { font-size: 1.45rem !important; }

/* ---- password screen ---------------------------------------------------------------- */
.mp-gate { max-width: 420px; margin: 12vh auto 1.5rem; text-align: center; }
.mp-gate h1 { font-size: 3.6rem !important; margin-bottom: .4rem; }
.mp-gate p { color: var(--muted); }

@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation: none !important; transition: none !important; }
}
@media (max-width: 640px) {
  .mp-hero { padding: 2.2rem 1.4rem 2rem; border-radius: 22px; }
}
</style>
"""


def inject_css() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


def hero() -> None:
    st.markdown(
        """
<div class="mp-hero">
  <div class="beam"></div><div class="pool"></div>
  <p class="brand"><i></i>MyAI Presenter</p>
  <h1><span class="l">Your deck,</span> <span class="l">presented by you.</span></h1>
  <p class="sub">Upload your slides and one photo. Check the script for each slide, and get back a video of you presenting it.</p>
</div>
""",
        unsafe_allow_html=True,
    )


def step(n: int, title: str, text: str, state: str = "") -> None:
    """state: '' | 'active' | 'done'"""
    mark = "✓" if state == "done" else str(n)
    st.markdown(
        f'<div class="mp-step {state}"><span class="n">{mark}</span>'
        f"<div><h3>{html.escape(title)}</h3><p>{html.escape(text)}</p></div></div>",
        unsafe_allow_html=True,
    )


def gate() -> None:
    st.markdown(
        '<div class="mp-gate"><h1>MyAI Presenter</h1>'
        "<p>Enter the password to open the studio.</p></div>",
        unsafe_allow_html=True,
    )
