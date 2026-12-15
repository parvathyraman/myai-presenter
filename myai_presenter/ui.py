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


/* ---- hero layout + live presenter card ----------------------------------- */
.mp-hero .grid { position: relative; display: grid; grid-template-columns: 1.35fr 1fr; gap: 2.4rem; align-items: center; }
.mp-hero h1 span.u { position: relative; display: inline-block; }
.mp-hero h1 span.u svg { position: absolute; left: -2%; bottom: -.16em; width: 104%; height: .32em; overflow: visible; }
.mp-hero h1 span.u path {
  fill: none; stroke: var(--spot); stroke-width: 5; stroke-linecap: round;
  stroke-dasharray: 620; stroke-dashoffset: 620;
  animation: mp-draw 1.1s 1.5s cubic-bezier(.6, .1, .2, 1) forwards;
}
@keyframes mp-draw { to { stroke-dashoffset: 0; } }
.mp-hero .flow { position: relative; display: flex; flex-wrap: wrap; gap: .5rem; margin-top: 1.6rem; }
.mp-hero .flow span {
  font-size: .88rem; color: var(--lavender); padding: .38rem .8rem; border-radius: 999px;
  border: 1px solid var(--line); background: rgba(255, 255, 255, .03);
}
.mp-hero .flow span b { color: var(--spot); font-weight: 600; margin-right: .3rem; }

.mp-live {
  position: relative; border-radius: 22px; padding: 1.1rem 1.1rem 1.2rem;
  background: linear-gradient(180deg, rgba(29, 43, 71, .9), rgba(16, 26, 44, .9));
  border: 1px solid var(--line);
  box-shadow: 0 30px 60px -30px rgba(0, 0, 0, .7);
  animation: mp-rise 1s .6s cubic-bezier(.2, .8, .2, 1) both;
}
@keyframes mp-rise { from { opacity: 0; transform: translateY(14px); } to { opacity: 1; transform: none; } }
.mp-live .top { display: flex; align-items: center; gap: .5rem; font-size: .85rem; color: var(--muted); margin-bottom: .9rem; }
.mp-live .rec { width: 8px; height: 8px; border-radius: 50%; background: #E5484D; animation: mp-blink 1.6s ease-in-out infinite; }
@keyframes mp-blink { 50% { opacity: .25; } }
.mp-live .stage { display: grid; grid-template-columns: 1fr auto; gap: .9rem; align-items: center; }
.mp-live .slide {
  aspect-ratio: 16 / 10; border-radius: 10px; background: #F6F4EF; padding: 12% 10%;
  display: flex; flex-direction: column; gap: 9%;
}
.mp-live .slide b { display: block; height: 14%; width: 62%; border-radius: 4px; background: #1D2B47; }
.mp-live .slide i { display: block; height: 8%; border-radius: 4px; background: #C9D1DE; }
.mp-live .slide i:nth-of-type(1) { width: 88%; } .mp-live .slide i:nth-of-type(2) { width: 74%; }
.mp-live .slide i:nth-of-type(3) { width: 52%; background: var(--spot); opacity: .8; }
.mp-live .avatar {
  position: relative; width: 84px; height: 84px; border-radius: 50%;
  background: radial-gradient(circle at 50% 38%, #E9D6B8 0 22%, transparent 23%),
              radial-gradient(circle at 50% 100%, #3B5B8C 0 42%, transparent 43%), #D9E2EE;
  border: 3px solid var(--spot);
}
.mp-live .avatar::after {
  content: ""; position: absolute; inset: -9px; border-radius: 50%;
  border: 2px solid var(--spot); opacity: 0; animation: mp-ring 2.4s ease-out infinite;
}
@keyframes mp-ring { 0% { transform: scale(.9); opacity: .7; } 100% { transform: scale(1.25); opacity: 0; } }
.mp-live .wave { display: flex; align-items: center; gap: 4px; height: 34px; margin: 1rem 0 .7rem; }
.mp-live .wave i {
  flex: 1; height: 100%; border-radius: 3px; background: linear-gradient(180deg, #E3C98F, var(--iris-deep));
  transform-origin: 50% 50%; animation: mp-wave 1.2s ease-in-out infinite;
}
@keyframes mp-wave { 0%, 100% { transform: scaleY(.18); } 50% { transform: scaleY(1); } }
.mp-live .cap { font-size: .92rem; line-height: 1.45; color: var(--lavender); margin: 0; }
.mp-live .cap mark { background: none; color: var(--white); box-shadow: inset 0 -.45em 0 rgba(201, 164, 92, .35); }

/* ---- progress rail ------------------------------------------------------------ */
.mp-rail { position: relative; margin: .4rem 0 2rem; padding: 1.3rem 1.4rem 1.1rem; border-radius: 20px;
  background: var(--velvet); border: 1px solid var(--line); }
.mp-rail .track { position: absolute; left: calc(1.4rem + 18px); right: calc(1.4rem + 18px); top: calc(1.3rem + 17px);
  height: 2px; background: var(--line); }
.mp-rail .fill { height: 100%; background: linear-gradient(90deg, #E3C98F, var(--iris)); transition: width .9s cubic-bezier(.2, .8, .2, 1);
  box-shadow: 0 0 12px rgba(201, 164, 92, .6); }
.mp-rail .nodes { position: relative; display: flex; justify-content: space-between; }
.mp-rail .node { display: flex; flex-direction: column; align-items: center; gap: .35rem; width: 33%; text-align: center; }
.mp-rail .node:first-child { align-items: flex-start; text-align: left; }
.mp-rail .node:last-child { align-items: flex-end; text-align: right; }
.mp-rail .dot { width: 36px; height: 36px; border-radius: 50%; display: grid; place-items: center; font-weight: 600;
  background: var(--velvet-2); border: 1px solid var(--line); color: var(--muted); }
.mp-rail .node.active .dot { background: linear-gradient(135deg, #D4B26C, var(--iris-deep)); color: var(--on-accent); border-color: transparent;
  box-shadow: 0 0 0 6px rgba(201, 164, 92, .16); }
.mp-rail .node.done .dot { background: #2F6B57; color: #fff; border-color: transparent; }
.mp-rail .lbl { color: var(--white); font-weight: 600; font-size: .98rem; }
.mp-rail .node:not(.active):not(.done) .lbl { color: var(--muted); }
.mp-rail .hint { color: var(--muted); font-size: .82rem; }

/* ---- section cards, titles, highlights -------------------------------------- */
[data-testid="stVerticalBlockBorderWrapper"]:has(> div > [data-testid="stVerticalBlock"]) ,
div[data-testid="stVerticalBlock"][class*="border"] {
  border-radius: 22px !important;
}
.mp-step h3 { position: relative; display: inline-block; }
.mp-step h3::after {
  content: ""; position: absolute; left: 0; bottom: -.28rem; height: 2px; width: 2.6rem;
  background: var(--spot); border-radius: 2px; transition: width .5s ease;
}
.mp-step.active h3::after { width: 100%; opacity: .55; }
.mp-step p mark, .mp-note mark {
  background: none; color: var(--white);
  box-shadow: inset 0 -.42em 0 rgba(201, 164, 92, .30);
  padding: 0 .08em;
}
.mp-note { color: var(--muted); font-size: .95rem; margin: -.2rem 0 1rem; }
.mp-chip { display: inline-block; font-size: .8rem; padding: .2rem .6rem; border-radius: 999px; margin-left: .5rem;
  vertical-align: middle; border: 1px solid rgba(201, 164, 92, .45); color: var(--spot); font-family: 'Inter Tight', sans-serif; }

/* ---- sidebar categories ------------------------------------------------------- */
[data-testid="stSidebar"] [data-testid="stExpander"] details { background: rgba(255, 255, 255, .02); }
[data-testid="stSidebar"] [data-testid="stExpander"] summary p { font-weight: 600; color: var(--white); }
[data-testid="stSidebar"] .mp-side-title { font-family: 'Instrument Serif', serif; font-size: 2rem; color: var(--white); margin: 0 0 .2rem; }
[data-testid="stSidebar"] .mp-side-sub { color: var(--muted); font-size: .88rem; margin: 0 0 1rem; }
.mp-status { display: flex; flex-direction: column; gap: .45rem; font-size: .88rem; }
.mp-status span { display: flex; align-items: center; gap: .5rem; color: var(--lavender); }
.mp-status i { width: 8px; height: 8px; border-radius: 50%; background: #4A5568; }
.mp-status i.on { background: #4FD1A5; box-shadow: 0 0 8px #4FD1A5; }

@media (max-width: 900px) {
  .mp-hero .grid { grid-template-columns: 1fr; }
  .mp-rail .hint { display: none; }
}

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


def _rich(text: str) -> str:
    """Escape text, then turn **phrase** into a gold highlight."""
    parts = html.escape(text).split("**")
    return "".join(f"<mark>{p}</mark>" if i % 2 else p for i, p in enumerate(parts))


def hero() -> None:
    bars = "".join(f'<i style="animation-delay:-{(k * 0.137) % 1.2:.2f}s;animation-duration:{0.9 + (k * 7 % 5) / 10:.1f}s"></i>'
                   for k in range(22))
    st.markdown(
        f"""
<div class="mp-hero">
  <div class="beam"></div><div class="pool"></div>
  <div class="grid">
    <div>
      <p class="brand"><i></i>MyAI Presenter</p>
      <h1><span class="l">Your deck,</span> <span class="l"><span class="u">presented by you.<svg viewBox="0 0 600 30" preserveAspectRatio="none"><path d="M4 20 C 150 6, 300 26, 596 10"/></svg></span></span></h1>
      <p class="sub">Upload your slides and one photo. Check the script for each slide, and get back a video of you presenting it.</p>
      <div class="flow"><span><b>1</b>Slides in</span><span><b>2</b>Script you approve</span><span><b>3</b>Video out</span></div>
    </div>
    <div class="mp-live" aria-hidden="true">
      <div class="top"><span class="rec"></span>Presenting slide 2 of 6</div>
      <div class="stage"><div class="slide"><b></b><i></i><i></i><i></i></div><div class="avatar"></div></div>
      <div class="wave">{bars}</div>
      <p class="cap">"Gradient boosting lifts recall to <mark>0.75</mark>, so we catch three in four students at risk."</p>
    </div>
  </div>
</div>
""",
        unsafe_allow_html=True,
    )


STAGES = [("Upload", "Deck and photo"), ("Script", "Review and approve"), ("Video", "Render and download")]


def rail(current: int, done: list[bool]) -> None:
    """Progress rail across the top. current is 0, 1 or 2."""
    filled = sum(done)
    width = min(100, filled * 50)
    nodes = []
    for i, (label, hint) in enumerate(STAGES):
        state = "done" if done[i] else ("active" if i == current else "")
        mark = "✓" if done[i] else str(i + 1)
        nodes.append(f'<div class="node {state}"><span class="dot">{mark}</span>'
                     f'<span class="lbl">{label}</span><span class="hint">{hint}</span></div>')
    st.markdown(f'<div class="mp-rail"><div class="track"><div class="fill" style="width:{width}%"></div></div>'
                f'<div class="nodes">{"".join(nodes)}</div></div>', unsafe_allow_html=True)


def step(n: int, title: str, text: str, state: str = "", chip: str = "") -> None:
    """state: '' | 'active' | 'done'. Wrap words in **double asterisks** to highlight them."""
    mark = "✓" if state == "done" else str(n)
    chip_html = f'<span class="mp-chip">{html.escape(chip)}</span>' if chip else ""
    st.markdown(
        f'<div class="mp-step {state}"><span class="n">{mark}</span>'
        f"<div><h3>{html.escape(title)}</h3>{chip_html}<p>{_rich(text)}</p></div></div>",
        unsafe_allow_html=True,
    )


def note(text: str) -> None:
    st.markdown(f'<p class="mp-note">{_rich(text)}</p>', unsafe_allow_html=True)


def sidebar_header() -> None:
    st.markdown('<p class="mp-side-title">Studio</p><p class="mp-side-sub">Settings for your presenter and video.</p>',
                unsafe_allow_html=True)


def status(openai_on: bool, did_on: bool) -> None:
    def row(on, name, off_text):
        return f'<span><i class="{"on" if on else ""}"></i>{name}{"" if on else f" <em>({off_text})</em>"}</span>'
    st.markdown('<div class="mp-status">' + row(openai_on, "AI scripts", "add OPENAI_API_KEY")
                + row(did_on, "Lip sync", "add DID_API_KEY") + "</div>", unsafe_allow_html=True)


def gate() -> None:
    st.markdown(
        '<div class="mp-gate"><h1>MyAI Presenter</h1>'
        "<p>Enter the password to open the studio.</p></div>",
        unsafe_allow_html=True,
    )
