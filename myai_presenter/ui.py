"""Visual styling for Presently (formerly MyAI Presenter): "Midnight pastel".

Palette
  plum   #15122A  page background
  card   #211C3A  panels
  card2  #2A2448  raised elements, inputs
  ink    #F4EFFF  headings
  soft   #B3ABD0  body text
  lilac  #BBA9FF  primary accent
  pink   #FFB0D0  highlight accent
  mint   #9FE3CB  success / done
Type: Instrument Serif (headings), Inter Tight (everything else), both bundled in static/fonts.
Motion: a slow wave-and-aurora background, plus responses to clicks. Respects reduced motion.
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
  --plum: #15122A;
  --card: #211C3A;
  --card2: #2A2448;
  --line: rgba(255, 255, 255, 0.09);
  --line2: rgba(255, 255, 255, 0.16);
  --ink: #F4EFFF;
  --soft: #B3ABD0;
  --muted: #8E86AE;
  --lilac: #BBA9FF;
  --lilac-deep: #9C86FF;
  --pink: #FFB0D0;
  --mint: #9FE3CB;
  --sun: #FFE08A;
  --on-accent: #1A1530;
}

/* ---- base ---------------------------------------------------------------- */
html, body, [data-testid="stAppViewContainer"], [data-testid="stSidebar"],
.stMarkdown, p, label, input, textarea, button, li {
  font-family: 'Inter Tight', system-ui, sans-serif !important;
}
[data-testid="stAppViewContainer"] { background: var(--plum); color: var(--soft); }
[data-testid="stHeader"] { background: transparent; }
[data-testid="stToolbarActions"], [data-testid="stAppDeployButton"], [data-testid="stMainMenu"] { display: none !important; }
[data-testid="stMain"] { position: relative; z-index: 1; background: transparent; }
[data-testid="stMainBlockContainer"], .block-container { max-width: 1180px; padding-top: 2rem; }
h1, h2, h3, h4 {
  font-family: 'Instrument Serif', Georgia, serif !important;
  font-weight: 400 !important; color: var(--ink) !important; letter-spacing: -0.01em;
}
p, li, label { color: var(--soft); font-size: 1rem; }
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p { color: var(--muted) !important; font-size: .92rem !important; }
[data-testid="stWidgetLabel"] p { color: var(--ink) !important; font-weight: 500; font-size: .95rem !important; }
a { color: var(--lilac) !important; }
::selection { background: rgba(255, 176, 208, .35); color: var(--ink); }
mark { background: none; color: var(--ink); box-shadow: inset 0 -.42em 0 rgba(255, 176, 208, .30); padding: 0 .08em; }

/* ---- animated wave background ------------------------------------------ */
.mp-bg { position: fixed; inset: 0; z-index: 0; pointer-events: none; overflow: hidden; }
.mp-bg .blob { position: absolute; border-radius: 50%; filter: blur(90px); opacity: .45; }
.mp-bg .b1 { width: 620px; height: 620px; left: -160px; top: -200px; background: #6B4FD8; animation: mp-drift1 26s ease-in-out infinite alternate; }
.mp-bg .b2 { width: 520px; height: 520px; right: -140px; top: 18%; background: #C2477F; opacity: .32; animation: mp-drift2 30s ease-in-out infinite alternate; }
.mp-bg .b3 { width: 460px; height: 460px; left: 35%; bottom: -220px; background: #2E9C86; opacity: .28; animation: mp-drift1 34s ease-in-out infinite alternate-reverse; }
@keyframes mp-drift1 { to { transform: translate(120px, 80px) scale(1.12); } }
@keyframes mp-drift2 { to { transform: translate(-140px, 60px) scale(.9); } }
.mp-bg .waves { position: absolute; left: 0; right: 0; bottom: 0; height: 46vh; }
.mp-bg .waves svg { position: absolute; bottom: 0; left: 0; width: 200%; height: 100%; }
.mp-bg .w1 { animation: mp-flow 38s linear infinite; opacity: .55; }
.mp-bg .w2 { animation: mp-flow 26s linear infinite reverse; opacity: .45; }
.mp-bg .w3 { animation: mp-flow 18s linear infinite; opacity: .35; }
@keyframes mp-flow { from { transform: translateX(0); } to { transform: translateX(-50%); } }
.mp-bg .grain { position: absolute; inset: 0;
  background: radial-gradient(rgba(255,255,255,.035) 1px, transparent 1.2px) 0 0 / 22px 22px; }

/* ---- top bar ------------------------------------------------------------- */
.mp-top { display: flex; align-items: center; gap: .9rem; padding: .4rem 0; margin: 0; }
.mp-top .logo { width: 40px; height: 40px; display: block; filter: drop-shadow(0 6px 14px rgba(187,169,255,.35)); }
.mp-top .logo svg { width: 100%; height: 100%; display: block; }
.mp-top .name { color: var(--ink); font-weight: 600; font-size: 1.05rem; }
.mp-top .ver { color: var(--muted); font-size: .85rem; margin-left: .2rem; }
.mp-top .pills { margin-left: auto; display: flex; gap: .5rem; flex-wrap: wrap; }
.mp-pill { display: inline-flex; align-items: center; gap: .45rem; font-size: .88rem; color: var(--soft);
  padding: .4rem .75rem; border-radius: 999px; background: var(--card2); border: 1px solid var(--line); }
.mp-pill i { width: 8px; height: 8px; border-radius: 50%; background: #5B547A; }
.mp-pill i.on { background: var(--mint); box-shadow: 0 0 10px var(--mint); }

/* ---- hero ------------------------------------------------------------------- */
.mp-hero { display: grid; grid-template-columns: 1.25fr 1fr; gap: 2.6rem; align-items: center; margin: .4rem 0 2.2rem; }
.mp-hero h1 { margin: 0; font-size: clamp(3rem, 6.6vw, 5.4rem) !important; line-height: .98 !important; }
.mp-hero h1 span.l { display: block; }
@media (min-width: 900px) { .mp-hero h1 span.l { white-space: nowrap; } }
.mp-hero h1 a, .mp-hero h1 [data-testid="stHeaderActionElements"] { display: none !important; }
.mp-hero .u { position: relative; display: inline-block; }
.mp-hero .u svg { position: absolute; left: 0; bottom: -.12em; width: 100%; height: .22em; overflow: visible; }
.mp-hero .u path { fill: none; stroke: url(#mpgrad); stroke-width: 4; stroke-linecap: round;
  stroke-dasharray: 700; stroke-dashoffset: 700; animation: mp-draw 1.2s .5s cubic-bezier(.6,.1,.2,1) forwards; }
@keyframes mp-draw { to { stroke-dashoffset: 0; } }
.mp-hero p.sub { max-width: 46ch; margin: 1.3rem 0 0; font-size: 1.12rem; line-height: 1.6; color: var(--soft); }
.mp-hero .facts { display: flex; gap: 1.6rem; margin-top: 1.6rem; padding-top: 1.2rem; border-top: 1px solid var(--line); }
.mp-hero .facts div { display: flex; flex-direction: column; gap: .15rem; }
.mp-hero .facts b { color: var(--ink); font-weight: 600; font-size: 1rem; }
.mp-hero .facts span { color: var(--muted); font-size: .88rem; }

.mp-live { position: relative; border-radius: 26px; padding: 1.1rem; background: rgba(33, 28, 58, .82);
  border: 1px solid var(--line2); box-shadow: 0 40px 80px -40px rgba(0, 0, 0, .8); backdrop-filter: blur(10px);
  animation: mp-rise .9s .3s cubic-bezier(.2,.8,.2,1) both; }
@keyframes mp-rise { from { opacity: 0; transform: translateY(16px); } to { opacity: 1; transform: none; } }
.mp-live .bar { display: flex; align-items: center; gap: .5rem; font-size: .88rem; color: var(--soft); margin-bottom: .9rem; }
.mp-live .rec { width: 8px; height: 8px; border-radius: 50%; background: #FF6B8A; animation: mp-blink 1.6s ease-in-out infinite; }
.mp-live .bar .t { margin-left: auto; color: var(--muted); font-variant-numeric: tabular-nums; }
@keyframes mp-blink { 50% { opacity: .25; } }
.mp-live .slide { border-radius: 14px; background: #F7F4FF; padding: 1.1rem 1.2rem; display: flex; flex-direction: column; gap: .55rem; }
.mp-live .slide b { height: 12px; width: 58%; border-radius: 4px; background: #6F5BD6; }
.mp-live .slide i { height: 8px; border-radius: 4px; background: #E2DCF3; }
.mp-live .slide i.m { width: 72%; background: var(--mint); }
.mp-live .slide i.p { width: 44%; background: var(--pink); }
.mp-live .row { display: flex; align-items: center; gap: .9rem; margin-top: 1rem; }
.mp-live .av { position: relative; flex: none; width: 58px; height: 58px; border-radius: 50%;
  background: radial-gradient(circle at 50% 38%, #F1D2BD 0 22%, transparent 23%),
              radial-gradient(circle at 50% 100%, #8C78F0 0 42%, transparent 43%), #EDE8FF;
  border: 3px solid var(--lilac); }
.mp-live .av::after { content: ""; position: absolute; inset: -8px; border-radius: 50%; border: 2px solid var(--pink);
  opacity: 0; animation: mp-ring 2.4s ease-out infinite; }
@keyframes mp-ring { 0% { transform: scale(.9); opacity: .7; } 100% { transform: scale(1.28); opacity: 0; } }
.mp-live .wave { flex: 1; display: flex; align-items: center; gap: 3px; height: 38px; }
.mp-live .wave i { flex: 1; height: 100%; border-radius: 3px; background: linear-gradient(180deg, var(--pink), var(--lilac));
  animation: mp-wave 1.2s ease-in-out infinite; }
@keyframes mp-wave { 0%, 100% { transform: scaleY(.2); } 50% { transform: scaleY(1); } }
.mp-live .cap { margin: .9rem 0 0; font-size: .95rem; color: var(--ink); line-height: 1.45; }

/* ---- step cards (navigation + status) -------------------------------------- */
.mp-steps { display: grid; grid-template-columns: repeat(3, 1fr); gap: .9rem; margin: 0 0 1.4rem; }
.mp-sc { position: relative; display: flex; align-items: center; gap: .9rem; padding: 1rem 1.1rem; border-radius: 18px;
  background: rgba(33, 28, 58, .78); border: 1px solid var(--line); backdrop-filter: blur(8px); transition: border-color .3s, box-shadow .3s; }
.mp-sc .ic { flex: none; width: 46px; height: 46px; border-radius: 14px; display: grid; place-items: center; color: var(--ink); }
.mp-sc .ic svg { width: 24px; }
.mp-sc.s1 .ic { background: rgba(159, 227, 203, .18); color: var(--mint); }
.mp-sc.s2 .ic { background: rgba(255, 176, 208, .18); color: var(--pink); }
.mp-sc.s3 .ic { background: rgba(187, 169, 255, .20); color: var(--lilac); }
.mp-sc h4 { margin: 0 !important; padding: 0 !important; font-family: 'Inter Tight', sans-serif !important; font-size: 1.02rem !important;
  font-weight: 600 !important; letter-spacing: 0; }
.mp-sc p { margin: .1rem 0 0; font-size: .9rem; color: var(--muted); }
.mp-sc .st { margin-left: auto; font-size: .82rem; font-weight: 600; padding: .25rem .6rem; border-radius: 999px;
  color: var(--muted); border: 1px solid var(--line); white-space: nowrap; }
.mp-sc.active { border-color: rgba(255, 176, 208, .55); box-shadow: 0 14px 30px -18px rgba(255, 176, 208, .7); }
.mp-sc.active .st { color: var(--on-accent); background: var(--pink); border-color: transparent; }
.mp-sc.done .st { color: var(--on-accent); background: var(--mint); border-color: transparent; }

/* ---- section cards ------------------------------------------------------------- */
[data-testid="stVerticalBlockBorderWrapper"] {
  background: rgba(33, 28, 58, .80) !important; border: 1px solid var(--line) !important;
  border-radius: 22px !important; backdrop-filter: blur(10px);
}
.mp-sec { display: flex; align-items: flex-start; gap: .9rem; margin: .2rem 0 1rem; padding-bottom: 1rem; border-bottom: 1px solid var(--line); }
.mp-sec .badge { flex: none; font-size: .85rem; font-weight: 600; padding: .3rem .7rem; border-radius: 999px; margin-top: .45rem;
  color: var(--pink); background: rgba(255, 176, 208, .13); border: 1px solid rgba(255, 176, 208, .30); }
.mp-sec.done .badge { color: var(--mint); background: rgba(159, 227, 203, .12); border-color: rgba(159, 227, 203, .30); }
.mp-sec h3 { margin: 0 !important; padding: 0 !important; font-size: 2rem !important; line-height: 1.15 !important; }
.mp-sec p { margin: .25rem 0 0; color: var(--soft); }
.mp-sec .meta { margin-left: auto; margin-top: .55rem; font-size: .88rem; color: var(--muted); white-space: nowrap; }
.mp-note { display: flex; gap: .7rem; align-items: flex-start; padding: .85rem 1rem; border-radius: 14px; margin: 0 0 1.2rem;
  background: rgba(187, 169, 255, .08); border: 1px solid rgba(187, 169, 255, .22); color: var(--soft); font-size: .95rem; }
.mp-note svg { flex: none; width: 18px; margin-top: .15rem; color: var(--lilac); }

/* ---- summary panel ---------------------------------------------------------------- */
.mp-sum h4 { margin: 0 0 .9rem !important; font-size: 1.6rem !important; }
.mp-sum dl { margin: 0; display: grid; grid-template-columns: auto 1fr; gap: .65rem 1rem; }
.mp-sum dt { color: var(--muted); font-size: .92rem; }
.mp-sum dd { margin: 0; color: var(--ink); font-size: .95rem; text-align: right; font-variant-numeric: tabular-nums; }
.mp-sum .meter { height: 8px; border-radius: 999px; background: var(--card2); overflow: hidden; margin: 1.1rem 0 .4rem; }
.mp-sum .meter i { display: block; height: 100%; border-radius: inherit; background: linear-gradient(90deg, var(--lilac), var(--pink));
  transition: width .8s cubic-bezier(.2,.8,.2,1); }
.mp-sum .ml { display: flex; justify-content: space-between; font-size: .88rem; color: var(--muted); }

/* ---- inputs ------------------------------------------------------------------------ */
[data-testid="stFileUploaderDropzone"] {
  background: rgba(42, 36, 72, .75) !important; border: 1.5px dashed rgba(187, 169, 255, .40) !important;
  border-radius: 16px !important; transition: border-color .2s ease, background .2s ease;
}
[data-testid="stFileUploaderDropzone"]:hover { border-color: var(--lilac) !important; background: rgba(52, 44, 90, .85) !important; }
textarea, input[type="text"], input[type="password"], [data-baseweb="select"] > div {
  background: var(--card2) !important; color: var(--ink) !important; border-radius: 12px !important; border-color: var(--line) !important;
}
textarea { line-height: 1.65 !important; font-size: 1rem !important; }
textarea:focus, input:focus { border-color: var(--lilac) !important; box-shadow: 0 0 0 3px rgba(187, 169, 255, .25) !important; }
[data-testid="stExpander"] details { background: rgba(42, 36, 72, .55); border: 1px solid var(--line) !important; border-radius: 14px; }
[data-testid="stExpander"] summary p { color: var(--ink) !important; font-weight: 500; }
[data-baseweb="tab-list"], [role="tablist"] { gap: .4rem; border-bottom: 1px solid var(--line); }
button[role="tab"] { border-radius: 10px 10px 0 0 !important; padding: .5rem .9rem !important; }
button[role="tab"] p { font-size: .95rem !important; }
button[role="tab"][aria-selected="true"] p { color: var(--ink) !important; font-weight: 600; }

/* ---- buttons --------------------------------------------------------------------------- */
.stButton > button, .stDownloadButton > button {
  border-radius: 999px !important; padding: .6rem 1.35rem !important; font-weight: 600 !important;
  border: 1px solid var(--line2) !important; background: var(--card2) !important; color: var(--ink) !important;
  transition: transform .15s ease, box-shadow .2s ease, background .2s ease;
}
.stButton > button:hover { background: #352E5A !important; }
.stButton > button[kind="primary"], .stDownloadButton > button {
  background: linear-gradient(120deg, var(--lilac), #D6B4F2 55%, var(--pink)) !important;
  border-color: transparent !important; box-shadow: 0 10px 26px -12px rgba(187, 169, 255, .9);
}
.stButton > button[kind="primary"] *, .stDownloadButton > button * { color: var(--on-accent) !important; font-weight: 600 !important; }
.stButton > button[kind="primary"]:hover, .stDownloadButton > button:hover { transform: translateY(-1px); box-shadow: 0 14px 32px -12px rgba(255, 176, 208, .9); }
.stButton > button:active { transform: translateY(1px) scale(.98); }
.stButton > button:disabled { opacity: .38; box-shadow: none !important; }
button:focus-visible { outline: 2px solid var(--pink) !important; outline-offset: 3px; }

/* ---- media, progress, alerts ------------------------------------------------------- */
[data-testid="stImage"] img { border-radius: 14px; border: 1px solid var(--line); }
[data-testid="stProgress"] div[role="progressbar"] > div > div { background: linear-gradient(90deg, var(--lilac), var(--pink)) !important; }
[data-testid="stAlert"] > div { border-radius: 14px !important; background: rgba(42, 36, 72, .7) !important; border: 1px solid var(--line) !important;
  border-left: 3px solid var(--lilac) !important; color: var(--soft) !important; }
[data-testid="stAlert"]:has([data-testid="stAlertContentSuccess"]) > div { border-left-color: var(--mint) !important; }
[data-testid="stAlert"]:has([data-testid="stAlertContentWarning"]) > div { border-left-color: var(--sun) !important; }
[data-testid="stAlert"]:has([data-testid="stAlertContentError"]) > div { border-left-color: #FF6B8A !important; }
hr { border-color: var(--line) !important; }
[data-testid="stVideo"] video, video { border-radius: 18px; box-shadow: 0 30px 70px -30px rgba(0, 0, 0, .8); }

/* ---- sidebar ---------------------------------------------------------------------------- */
[data-testid="stSidebar"] { background: rgba(20, 17, 40, .96); border-right: 1px solid var(--line); }
.mp-side-title { font-family: 'Instrument Serif', serif; font-size: 2rem; color: var(--ink); margin: 0; }
.mp-side-sub { color: var(--muted); font-size: .92rem; margin: .1rem 0 1rem; }


/* ---- rotating headline word ------------------------------------------------ */
.mp-hero .rot { display: inline-block; height: 1.04em; overflow: hidden; vertical-align: bottom; }
.mp-hero .rl { display: flex; flex-direction: column; animation: mp-rot 13s cubic-bezier(.7, 0, .2, 1) infinite; }
.mp-hero .rl span { display: block; height: 1.04em; line-height: 1.04em; padding-right: .06em;
  background: linear-gradient(100deg, var(--lilac) 10%, var(--pink) 80%); -webkit-background-clip: text; background-clip: text; color: transparent; }
@keyframes mp-rot {
  0%, 16%   { transform: translateY(0); }
  20%, 36%  { transform: translateY(-1.04em); }
  40%, 56%  { transform: translateY(-2.08em); }
  60%, 76%  { transform: translateY(-3.12em); }
  80%, 96%  { transform: translateY(-4.16em); }
  100%      { transform: translateY(-5.20em); }
}
.mp-top .live { display: inline-flex; align-items: center; gap: .45rem; margin-left: .6rem; font-size: .85rem; color: var(--mint); }
.mp-top .live i { position: relative; width: 8px; height: 8px; border-radius: 50%; background: var(--mint); }
.mp-top .live i::after { content: ""; position: absolute; inset: -5px; border-radius: 50%; border: 2px solid var(--mint);
  animation: mp-ping 2s ease-out infinite; }
@keyframes mp-ping { 0% { transform: scale(.5); opacity: .8; } 100% { transform: scale(1.6); opacity: 0; } }

/* ---- next-step banner + checklist ------------------------------------------------ */
.mp-next { display: flex; align-items: center; gap: .85rem; margin: 0 0 1.4rem; padding: .9rem 1.1rem;
  border-radius: 16px; background: rgba(255, 176, 208, .10); border: 1px solid rgba(255, 176, 208, .35); }
.mp-next.done { background: rgba(159, 227, 203, .10); border-color: rgba(159, 227, 203, .40); }
.mp-next .tag { flex: none; font-size: .8rem; font-weight: 700; padding: .3rem .65rem; border-radius: 999px;
  color: var(--on-accent); background: var(--pink); }
.mp-next.done .tag { background: var(--mint); }
.mp-next p { margin: 0; color: var(--ink); font-size: 1rem; line-height: 1.5; }
.mp-next p strong { color: var(--ink); }
.mp-check { display: flex; flex-wrap: wrap; gap: .5rem; margin: .4rem 0 .9rem; }
.mp-check span { display: inline-flex; align-items: center; gap: .4rem; font-size: .9rem; padding: .35rem .7rem;
  border-radius: 999px; border: 1px solid var(--line); color: var(--muted); background: rgba(42, 36, 72, .6); }
.mp-check span.ok { color: var(--ink); border-color: rgba(159, 227, 203, .45); }
.mp-check span b { display: grid; place-items: center; width: 18px; height: 18px; border-radius: 50%; font-size: .7rem;
  background: var(--card2); color: var(--muted); border: 1px solid var(--line2); }
.mp-check span.ok b { background: var(--mint); color: var(--on-accent); border-color: transparent; }
[data-testid="stAudioInput"] { border-radius: 14px; }

/* ---- phones -------------------------------------------------------------------------- */
@media (max-width: 640px) {__PHONE__}

/* ---- logo animation: a pop on load, then the voice bars "speak" ------------------- */
.mp-top .logo { animation: mp-pop .9s cubic-bezier(.3, 1.6, .5, 1) both; }
.mp-top .logo svg .vb path { transform-box: fill-box; transform-origin: center; animation: mp-talk 1.1s ease-in-out infinite; }
.mp-top .logo svg .vb path:nth-child(2) { animation-delay: -.25s; animation-duration: .9s; }
.mp-top .logo svg .vb path:nth-child(3) { animation-delay: -.5s; animation-duration: 1.25s; }
.mp-top .logo svg .vb path:nth-child(4) { animation-delay: -.15s; animation-duration: .95s; }
.mp-top .logo svg .vb path:nth-child(5) { animation-delay: -.7s; }
.mp-top .logo:hover { animation: mp-wiggle .6s ease; }
@keyframes mp-pop { 0% { transform: scale(.4) rotate(-14deg); opacity: 0; } 100% { transform: none; opacity: 1; } }
@keyframes mp-talk { 0%, 100% { transform: scaleY(.45); } 50% { transform: scaleY(1.15); } }
@keyframes mp-wiggle { 0%, 100% { transform: none; } 30% { transform: rotate(-8deg) scale(1.08); } 65% { transform: rotate(6deg); } }

/* ---- slim progress tracker (replaces the three step cards + banner) --------------- */
.mp-track { margin: 0 0 1.4rem; padding: .9rem 1.1rem; border-radius: 18px; background: rgba(33, 28, 58, .72);
  border: 1px solid var(--line); backdrop-filter: blur(10px); }
.mp-track ol { display: flex; align-items: center; gap: .5rem; list-style: none; margin: 0 0 .7rem; padding: 0; }
.mp-track li { display: flex; align-items: center; gap: .5rem; color: var(--muted); font-size: .92rem; font-weight: 500; margin: 0; }
.mp-track li b { display: grid; place-items: center; width: 26px; height: 26px; border-radius: 50%; font-size: .8rem;
  border: 1px solid var(--line2); background: var(--card2); color: var(--soft); }
.mp-track li.active { color: var(--ink); }
.mp-track li.active b { background: var(--lilac); color: var(--on-accent); border-color: transparent;
  box-shadow: 0 0 0 4px rgba(187, 169, 255, .18); }
.mp-track li.done b { background: var(--mint); color: var(--on-accent); border-color: transparent; }
.mp-track li.done { color: var(--soft); }
.mp-track .sep { flex: 1; height: 2px; min-width: 14px; border-radius: 2px; background: var(--line2); }
.mp-track .sep.done { background: linear-gradient(90deg, var(--mint), var(--lilac)); }
.mp-track p { margin: 0; color: var(--soft); font-size: .98rem; line-height: 1.5; }
.mp-track p strong { color: var(--ink); font-weight: 600; }
.mp-track.finished { border-color: rgba(159, 227, 203, .4); }

/* view switcher sits on the right of the top bar */
.st-key-mp_view [data-testid="stButtonGroup"] { justify-content: flex-end; }
.st-key-mp_view { margin-top: .15rem; }
@media (max-width: 640px) { .st-key-mp_view { display: none; } }

/* ==== Moodboard polish: soft paper, washi tape, polaroids, gradient hairlines ======= */
/* cards: gradient hairline edge + soft lavender glow */
[class*="st-key-mpcard_"] {
  padding: 1.4rem 1.5rem 1.5rem !important; gap: .9rem;
  border: 1px solid transparent !important; border-radius: 28px !important;
  background: linear-gradient(rgba(31, 26, 56, .86), rgba(31, 26, 56, .86)) padding-box,
              linear-gradient(140deg, rgba(187,169,255,.55), rgba(255,176,208,.25) 45%, rgba(159,227,203,.35)) border-box !important;
  box-shadow: 0 24px 60px -28px rgba(120, 90, 230, .55), 0 2px 0 rgba(255,255,255,.04) inset !important; }
.mp-sec .badge { background: linear-gradient(135deg, #FFD9E8, #E4DBFF) !important; color: #2A2050 !important;
  border: none !important; box-shadow: 0 6px 16px -6px rgba(255,176,208,.6); }
.mp-sec.done .badge { background: linear-gradient(135deg, #C9F2E3, #E4DBFF) !important; }
.mp-sec h3 { letter-spacing: -.01em; }

/* drop zones: soft pastel paper */
[data-testid="stFileUploaderDropzone"] { border-radius: 20px !important; border: 1.5px dashed rgba(255,176,208,.45) !important;
  background: radial-gradient(120% 140% at 0% 0%, rgba(255,176,208,.10), transparent 55%),
              radial-gradient(120% 140% at 100% 100%, rgba(187,169,255,.14), transparent 55%), rgba(42,36,72,.55) !important; }

/* every slide / photo preview is a polaroid */
[data-testid="stImage"] { display: inline-block; padding: 10px 10px 30px; background: #FBF9FF; border-radius: 6px;
  transform: rotate(-1.6deg); box-shadow: 0 18px 34px -14px rgba(0,0,0,.6); transition: transform .35s ease; }
[data-testid="stImage"]:hover { transform: rotate(0deg) scale(1.015); }
[data-testid="stImage"] img { border-radius: 2px !important; border: none !important; }
[data-testid="stImage"] [data-testid="stImageCaption"], [data-testid="stImage"] [data-testid="caption"] {
  color: #4A4270 !important; font-size: .82rem; margin-top: .45rem; }

/* tracker: pastel paper strip */
.mp-track { border-radius: 22px; border: 1px solid transparent;
  background: linear-gradient(rgba(31,26,56,.82), rgba(31,26,56,.82)) padding-box,
              linear-gradient(90deg, rgba(187,169,255,.5), rgba(255,176,208,.35), rgba(159,227,203,.4)) border-box; }

/* hero collage */
.mp-collage { position: relative; padding: 2.8rem 2.2rem 1.6rem 1rem; margin-top: 1.2rem; }
.mp-collage .back { position: absolute; top: .4rem; right: 0; width: 58%; aspect-ratio: 4 / 3; border-radius: 6px;
  padding: 10px 10px 34px; background: #FBF9FF; transform: rotate(7deg); box-shadow: 0 20px 40px -18px rgba(0,0,0,.6);
  animation: mp-float 7s ease-in-out infinite; }
.mp-collage .back div { height: 100%; border-radius: 3px; display: flex; align-items: flex-end; gap: 8%; padding: 14% 12% 10%;
  background: linear-gradient(160deg, #EDE6FF, #FFE3EE 60%, #DFF6EE); }
.mp-collage .back div i { flex: 1; border-radius: 4px 4px 0 0; background: #8E78E8; }
.mp-collage .back div i:nth-child(2) { background: #F08DB4; } .mp-collage .back div i:nth-child(3) { background: #5FC6A6; }
.mp-collage .back span { position: absolute; left: 12px; bottom: 9px; font-size: .78rem; color: #6B6390; }
.mp-collage .mp-live { transform: rotate(-1.2deg); z-index: 1; }
.mp-collage .tape { position: absolute; z-index: 2; top: 1.9rem; left: 40%; width: 110px; height: 28px; transform: rotate(-4deg);
  background: repeating-linear-gradient(45deg, rgba(255,214,231,.78) 0 8px, rgba(255,226,238,.78) 8px 16px);
  box-shadow: 0 4px 10px rgba(0,0,0,.18); border-radius: 2px; }
.mp-collage .sticker { position: absolute; z-index: 3; bottom: .2rem; right: 1.2rem; transform: rotate(-6deg);
  padding: .45rem .8rem; border-radius: 999px; font-size: .84rem; font-weight: 600; color: #22403A;
  background: linear-gradient(135deg, #C9F2E3, #E4DBFF); box-shadow: 0 10px 22px -8px rgba(0,0,0,.5); }
.mp-collage .sticker2 { position: absolute; z-index: 3; top: .3rem; left: -.6rem; transform: rotate(5deg);
  padding: .38rem .7rem; border-radius: 10px; font-size: .78rem; font-weight: 600; color: #4A2440;
  background: #FFD9E8; box-shadow: 0 8px 18px -8px rgba(0,0,0,.5); }
.mp-hero .spark { color: var(--pink); font-size: .32em; vertical-align: super; margin-left: .12em; opacity: .9; }
@keyframes mp-float { 0%, 100% { transform: rotate(7deg) translateY(0); } 50% { transform: rotate(5.5deg) translateY(-8px); } }
@media (max-width: 900px) { .mp-collage { padding: 1.4rem .4rem .8rem; } }

@media (prefers-reduced-motion: reduce) {
  .mp-collage .back { animation: none !important; }
  .mp-top .logo, .mp-top .logo svg .vb path { animation: none !important; }
  *, *::before, *::after { animation: none !important; transition: none !important; }
  .mp-hero .u path { stroke-dashoffset: 0; }
}
@media (max-width: 900px) {
  .mp-hero { grid-template-columns: 1fr; }
  .mp-steps { grid-template-columns: 1fr; }
  .mp-top .ver { display: none; }
}
</style>
"""

PHONE_RULES = """
  [data-testid="stMainBlockContainer"], .block-container { padding-left: .9rem !important; padding-right: .9rem !important; padding-top: 1rem !important; }
  .mp-top { flex-wrap: wrap; gap: .6rem; }
  .mp-top .pills { margin-left: 0; width: 100%; }
  .mp-top .live { margin-left: auto; }
  .mp-hero { gap: 1.4rem; margin-bottom: 1.4rem; }
  .mp-hero h1 { font-size: 2.7rem !important; }
  .mp-hero p.sub { font-size: 1rem; }
  .mp-hero .facts { gap: 1rem; flex-wrap: wrap; }
  .mp-collage { display: none; }
  .mp-sc { padding: .8rem .9rem; }
  .mp-sec { flex-wrap: wrap; gap: .5rem; }
  .mp-sec h3 { font-size: 1.6rem !important; }
  .mp-sec .meta { margin-left: 0; }
  .stButton > button, .stDownloadButton > button { width: 100%; min-height: 48px; }
  [data-testid="stVerticalBlockBorderWrapper"] { padding: .2rem !important; }"""
CSS = CSS.replace("__PHONE__", PHONE_RULES)

ICON_MIC = ('<svg viewBox="0 0 32 32"><rect x="12" y="4" width="8" height="15" rx="4" fill="none" stroke="currentColor" '
            'stroke-width="2.4"/><path d="M8 15a8 8 0 0 0 16 0M16 23v5" fill="none" stroke="currentColor" stroke-width="2.4" '
            'stroke-linecap="round"/></svg>')
ICON_SLIDES = ('<svg viewBox="0 0 32 32"><rect x="4" y="6" width="24" height="16" rx="3" fill="none" stroke="currentColor" '
               'stroke-width="2.2"/><path d="M16 22v5M11 27h10M9 12h9M9 16h6" stroke="currentColor" stroke-width="2.2" '
               'stroke-linecap="round"/></svg>')
ICON_FILM = ('<svg viewBox="0 0 32 32"><rect x="4" y="7" width="24" height="18" rx="4" fill="none" stroke="currentColor" '
             'stroke-width="2.2"/><path d="M14 12.5v7l6-3.5z" fill="currentColor"/></svg>')
LOGO_SVG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><defs><linearGradient id="pl{uid}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#BBA9FF"/><stop offset="1" stop-color="#FFB0D0"/></linearGradient></defs><rect width="64" height="64" rx="16" fill="url(#pl{uid})"/><rect x="10" y="14" width="44" height="30" rx="8" fill="none" stroke="#1A1530" stroke-width="4.5"/><path d="M20 44 L18 54 L30 44" fill="#1A1530" stroke="#1A1530" stroke-width="3" stroke-linejoin="round"/><g class="vb" stroke="#1A1530" stroke-width="4.5" stroke-linecap="round"><path d="M22 27v4"/><path d="M28 24v10"/><path d="M34 21v16"/><path d="M40 25v8"/><path d="M46 27v4"/></g></svg>'


def logo(uid: str = 'a') -> str:
    return LOGO_SVG.replace('{uid}', uid)


ICON_INFO = ('<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="2"/>'
             '<path d="M12 11v6M12 7.5v.5" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>')


def _rich(text: str) -> str:
    """Escape text, then turn **phrase** into a highlight."""
    parts = html.escape(text).split("**")
    return "".join(f"<mark>{p}</mark>" if i % 2 else p for i, p in enumerate(parts))


def _waves() -> str:
    def path(y, amp, n=8, w=2880, h=400):
        step = w / n
        d = f"M0 {y}"
        for k in range(n):
            x1 = k * step + step / 2
            x2 = (k + 1) * step
            d += f" Q {x1:.0f} {y - amp if k % 2 == 0 else y + amp} {x2:.0f} {y}"
        return d + f" L {w} {h} L 0 {h} Z"
    return f"""
<svg viewBox="0 0 2880 400" preserveAspectRatio="none" class="w1"><defs>
 <linearGradient id="g1" x1="0" x2="1"><stop offset="0" stop-color="#7A5CF0"/><stop offset=".5" stop-color="#C2477F"/><stop offset="1" stop-color="#7A5CF0"/></linearGradient>
 <linearGradient id="g2" x1="0" x2="1"><stop offset="0" stop-color="#2E9C86"/><stop offset=".5" stop-color="#6B4FD8"/><stop offset="1" stop-color="#2E9C86"/></linearGradient>
 <linearGradient id="g3" x1="0" x2="1"><stop offset="0" stop-color="#FFB0D0"/><stop offset=".5" stop-color="#BBA9FF"/><stop offset="1" stop-color="#FFB0D0"/></linearGradient>
</defs><path d="{path(170, 60)}" fill="url(#g1)" fill-opacity=".35"/></svg>
<svg viewBox="0 0 2880 400" preserveAspectRatio="none" class="w2"><path d="{path(230, 50, 6)}" fill="url(#g2)" fill-opacity=".35"/></svg>
<svg viewBox="0 0 2880 400" preserveAspectRatio="none" class="w3"><path d="{path(300, 34, 10)}" fill="url(#g3)" fill-opacity=".22"/></svg>"""


def inject_css() -> None:
    st.markdown(CSS, unsafe_allow_html=True)
    st.markdown(
        '<div class="mp-bg" aria-hidden="true"><div class="blob b1"></div><div class="blob b2"></div>'
        f'<div class="blob b3"></div><div class="grain"></div><div class="waves">{_waves()}</div></div>',
        unsafe_allow_html=True,
    )


def topbar() -> None:
    st.markdown(
        f'<div class="mp-top"><span class="logo" title="Presently">{logo("top")}</span><span class="name">Presently</span>'
        '<span class="live"><i></i>Online</span></div>',
        unsafe_allow_html=True,
    )


def hero() -> None:
    bars = "".join(f'<i style="animation-delay:-{(k * 0.137) % 1.2:.2f}s;animation-duration:{0.9 + (k * 7 % 5) / 10:.1f}s"></i>'
                   for k in range(20))
    st.markdown(
        f"""
<div class="mp-hero">
  <div>
    <h1><span class="l">Your <span class="rot" aria-label="deck"><span class="rl"><span>deck,</span><span>thesis,</span><span>pitch,</span><span>lecture,</span><span>report,</span><span>deck,</span></span></span></span> <span class="l">presented <span class="u">by you.<span class="spark">✦</span><svg viewBox="0 0 300 16" preserveAspectRatio="none">
      <defs><linearGradient id="mpgrad" x1="0" x2="1"><stop offset="0" stop-color="#BBA9FF"/><stop offset="1" stop-color="#FFB0D0"/></linearGradient></defs>
      <path d="M2 10 Q 20 2, 38 10 T 74 10 T 110 10 T 146 10 T 182 10 T 218 10 T 254 10 T 298 10"/></svg></span></span></h1>
    <p class="sub">Add your slides and one photo. Get back a <mark>video of you presenting them</mark>.</p>
  </div>
  <div class="mp-collage" aria-hidden="true">
  <div class="back"><div><i style="height:45%"></i><i style="height:78%"></i><i style="height:60%"></i></div><span>slide 2 · results</span></div>
  <span class="tape"></span>
  <span class="sticker2">✦ your face, your voice</span>
  <div class="mp-live">
    <div class="bar"><span class="rec"></span>Presenting slide 2 of 6<span class="t">00:41</span></div>
    <div class="slide"><b></b><i></i><i class="m"></i><i class="p"></i></div>
    <div class="row"><div class="av"></div><div class="wave">{bars}</div></div>
    <p class="cap">"Hi everyone. Today I'll walk you through <mark>our key results</mark> and what they mean."</p>
  </div>
  <span class="sticker">● lip-synced, in 1080p</span>
  </div>
</div>
""",
        unsafe_allow_html=True,
    )


STAGES = [("Upload", "Deck and photo", ICON_SLIDES), ("Script", "Review and approve", ICON_MIC),
          ("Video", "Render and download", ICON_FILM)]


def steps(current: int, done: list[bool]) -> None:
    cards = []
    for i, (label, hint, icon) in enumerate(STAGES):
        state = "done" if done[i] else ("active" if i == current else "")
        tag = "Done" if done[i] else ("In progress" if i == current else "Up next")
        cards.append(f'<div class="mp-sc s{i + 1} {state}"><span class="ic">{icon}</span>'
                     f'<div><h4>{label}</h4><p>{hint}</p></div><span class="st">{tag}</span></div>')
    st.markdown(f'<div class="mp-steps">{"".join(cards)}</div>', unsafe_allow_html=True)


def section(n: int, title: str, text: str, done: bool = False, meta: str = "") -> None:
    """Header row inside a section card. Wrap words in **double asterisks** to highlight them."""
    meta_html = f'<span class="meta">{html.escape(meta)}</span>' if meta else ""
    st.markdown(
        f'<div class="mp-sec {"done" if done else ""}"><span class="badge">{"✓ " if done else ""}Step {n}</span>'
        f"<div><h3>{html.escape(title)}</h3><p>{_rich(text)}</p></div>{meta_html}</div>",
        unsafe_allow_html=True,
    )


def note(text: str) -> None:
    st.markdown(f'<div class="mp-note">{ICON_INFO}<span>{_rich(text)}</span></div>', unsafe_allow_html=True)


def summary(rows: list[tuple[str, str]], approved: int, total: int) -> None:
    pct = 0 if not total else round(100 * approved / total)
    items = "".join(f"<dt>{html.escape(k)}</dt><dd>{html.escape(v)}</dd>" for k, v in rows)
    st.markdown(
        f'<div class="mp-sum"><h4>Your project</h4><dl>{items}</dl>'
        + (f'<div class="meter"><i style="width:{pct}%"></i></div>'
           f'<div class="ml"><span>Scripts approved</span><span>{approved} of {total}</span></div>' if total else "")
        + "</div>",
        unsafe_allow_html=True,
    )


def sidebar_header() -> None:
    st.markdown('<p class="mp-side-title">Settings</p><p class="mp-side-sub">Your presenter, voice and video look.</p>',
                unsafe_allow_html=True)


def next_step(text: str, done: bool = False) -> None:
    parts = html.escape(text).split("**")
    body = "".join(f"<strong>{p}</strong>" if i % 2 else p for i, p in enumerate(parts))
    st.markdown(f'<div class="mp-next {"done" if done else ""}"><span class="tag">{"Done" if done else "Next step"}</span>'
                f"<p>{body}</p></div>", unsafe_allow_html=True)


def checklist(items: list[tuple[str, bool]]) -> None:
    spans = "".join(f'<span class="{"ok" if ok else ""}"><b>{"✓" if ok else ""}</b>{html.escape(label)}</span>'
                    for label, ok in items)
    st.markdown(f'<div class="mp-check">{spans}</div>', unsafe_allow_html=True)


def tracker(current: int, done: list[bool], text: str) -> None:
    """One slim box: where you are (Upload / Script / Video) and exactly what to do next."""
    items = []
    for i, label in enumerate(["Upload", "Script", "Video"]):
        cls = "done" if done[i] else ("active" if i == current else "")
        items.append(f'<li class="{cls}"><b>{"✓" if done[i] else i + 1}</b>{label}</li>')
        if i < 2:
            items.append(f'<span class="sep {"done" if done[i] else ""}"></span>')
    parts = html.escape(text).split("**")
    body = "".join(f"<strong>{p}</strong>" if i % 2 else p for i, p in enumerate(parts))
    st.markdown(f'<div class="mp-track {"finished" if all(done) else ""}"><ol>{"".join(items)}</ol><p>{body}</p></div>',
                unsafe_allow_html=True)


VIEW_CSS = {
    "Tablet": """[data-testid="stMainBlockContainer"], .block-container { max-width: 820px !important; }""",
    "Phone": """[data-testid="stMainBlockContainer"], .block-container { max-width: 430px !important; }
  [data-testid="stHorizontalBlock"] { flex-direction: column !important; gap: .8rem !important; }
  [data-testid="stColumn"] { width: 100% !important; flex: 1 1 100% !important; min-width: 100% !important; }
  .st-key-mp_view [data-testid="stButtonGroup"] { justify-content: flex-start; }
  .mp-hero { grid-template-columns: 1fr !important; }
""",
}


def apply_view(view: str) -> None:
    """Preview the app at tablet or phone width (laptop = full width; real phones adapt on their own)."""
    if view not in VIEW_CSS:
        return
    frame = ("[data-testid=\"stMainBlockContainer\"], .block-container { margin: 1rem auto !important; "
             "border: 1px solid rgba(187,169,255,.28); border-radius: 28px; background: rgba(21,18,42,.55); "
             "box-shadow: 0 30px 80px rgba(0,0,0,.45); transition: max-width .35s ease; }")
    css = VIEW_CSS[view] + frame + (PHONE_RULES if view == "Phone" else "")
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)

TOP_FLAT = ".mp-top { background: none !important; border: none !important; box-shadow: none !important; backdrop-filter: none !important; padding-left: 0 !important; margin-bottom: 0 !important; }"

CSS = CSS.replace("</style>", '[data-testid="stImage"] * { color: #4A4270 !important; }\n</style>', 1)
