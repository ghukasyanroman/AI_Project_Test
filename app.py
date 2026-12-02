"""Streamlit entry point for the Delivery Route Optimization Lab."""

import streamlit as st

from src.ui.explorer import explorer
from src.ui.lab import compare, playground, settings_panel
from src.ui.learn import learn
from src.ui.research import experiments_page
from src.ui.state import prepare_session

st.set_page_config(page_title="Delivery Route Optimization Lab", page_icon="📍", layout="wide",
                   initial_sidebar_state="auto")

PAGES = {
    "Route Playground": ("Delivery Route Optimization Lab",
                         "Build a delivery map, then see how local search shortens the same round trip.", playground),
    "Algorithm Explorer": ("Algorithm Explorer", "Replay recorded decisions one evaluation at a time.", explorer),
    "Compare Algorithms": ("Compare Algorithms", "Compare returned tours, search effort and runtime from one shared start.", compare),
    "Experiments and Insights": ("Experiments and Insights", "Explore repeatable results across instance sizes and paired trials.",
                                 experiments_page),
    "Learn and About": ("Learn and About", "The problem, search rules and measurements behind the lab.", learn),
}

STYLE = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500&display=swap');
:root {
    --ink: #10201e; --muted: #5b6e6a; --line: #e3ebe8; --line-strong: #d3dfdb;
    --brand: #0b7066; --brand-deep: #073b35; --brand-soft: #e7f3f0; --surface: #ffffff; --canvas: #f6f8f7;
    --shadow: 0 1px 2px rgba(16, 32, 30, .04), 0 4px 16px rgba(16, 32, 30, .05);
}
html, body, .stApp, .stApp p, .stApp li, .stApp label, .stApp input, .stApp textarea, .stApp button,
.stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5, .stApp td, .stApp th {
    font-family: "Inter", system-ui, -apple-system, "Segoe UI", sans-serif !important;
}
.stApp { background: var(--canvas); }
.stApp code, .stApp pre { font-family: "JetBrains Mono", ui-monospace, monospace !important; }
.stApp h2, .stApp h3, .stApp h4 { letter-spacing: -.02em; font-weight: 650; color: var(--ink); }
.stApp h3 { font-size: 1.3rem; }
[data-testid="stCaptionContainer"] { color: var(--muted); }
[data-testid="stHeader"] { background: transparent; }
[data-testid="stMainBlockContainer"] { max-width: 1400px; padding-top: 2.6rem;
    padding-inline: clamp(1rem, 3vw, 3rem); }

/* Sidebar: brand mark and navigation list */
[data-testid="stSidebar"] { background: #fbfcfc; border-right: 1px solid var(--line); }
[data-testid="stSidebarContent"] { padding-top: .4rem; }
.lab-brand { display: flex; align-items: center; gap: .7rem; margin: .1rem 0 1.1rem; }
.lab-brand .mark { width: 2.35rem; height: 2.35rem; border-radius: .7rem; display: grid; place-items: center;
    background: linear-gradient(145deg, #0e8a7d, var(--brand-deep)); box-shadow: 0 4px 12px rgba(11, 112, 102, .28); }
.lab-brand .name { font-weight: 750; font-size: 1.08rem; color: var(--ink); letter-spacing: -.01em; line-height: 1.1; }
.lab-brand .sub { font-size: .74rem; color: var(--muted); font-weight: 500; }
.nav-label { font-size: .7rem; font-weight: 650; letter-spacing: .09em; text-transform: uppercase; color: #8a9a96;
    margin: .2rem 0 .45rem .15rem; }
[data-testid="stSidebar"] [role="radiogroup"] { gap: .15rem; }
[data-testid="stSidebar"] [role="radiogroup"] > label { width: 100%; margin: 0; padding: .52rem .75rem;
    border-radius: .6rem; transition: background .15s ease, color .15s ease; cursor: pointer; }
[data-testid="stSidebar"] [role="radiogroup"] > label > div:first-child { display: none; }
[data-testid="stSidebar"] [role="radiogroup"] > label p { font-size: .93rem; font-weight: 500; color: #3b4f4b; }
[data-testid="stSidebar"] [role="radiogroup"] > label:hover { background: #eef4f2; }
[data-testid="stSidebar"] [role="radiogroup"] > label:has(input:checked) { background: var(--brand-soft);
    box-shadow: inset 3px 0 0 var(--brand); }
[data-testid="stSidebar"] [role="radiogroup"] > label:has(input:checked) p { color: var(--brand-deep); font-weight: 650; }
[data-testid="stSidebar"] hr { margin: 1.1rem 0 .9rem; border-color: var(--line); }

/* Page header */
.lab-hero { position: relative; overflow: hidden; margin-bottom: 1.6rem;
    border-radius: 1.1rem; padding: clamp(1.25rem, 2.8vw, 2.1rem) clamp(1.25rem, 3.6vw, 2.6rem);
    color: #f3fffa; background-color: var(--brand-deep);
    background-image: radial-gradient(ellipse at 100% 0%, rgba(94, 214, 176, .30), transparent 55%),
        radial-gradient(ellipse at 0% 120%, rgba(14, 138, 125, .45), transparent 50%),
        linear-gradient(rgba(170, 235, 208, .06) 1px, transparent 1px),
        linear-gradient(90deg, rgba(170, 235, 208, .06) 1px, transparent 1px);
    background-size: auto, auto, 28px 28px, 28px 28px; box-shadow: 0 10px 30px rgba(7, 59, 53, .18); }
.lab-hero svg.route { position: absolute; right: clamp(-3rem, -1vw, 0rem); top: 50%; transform: translateY(-50%);
    width: min(36%, 380px); height: auto; opacity: .9; pointer-events: none; }
.lab-hero .copy { position: relative; max-width: min(50rem, 72%); }
.lab-hero h1 { color: #f6fffb; letter-spacing: -.035em; font-weight: 750; margin: 0;
    font-size: clamp(1.9rem, 3.6vw, 3rem); line-height: 1.08; padding: 0; text-wrap: balance; }
.lab-hero p { color: #cfeee2; font-size: clamp(.95rem, 1.3vw, 1.1rem); margin: .6rem 0 0; line-height: 1.5; }
.lab-hero .course { display: inline-block; color: #bfe9da; font-size: .7rem; font-weight: 650; letter-spacing: .1em;
    text-transform: uppercase; margin: 0 0 .8rem; padding: .28rem .62rem; border-radius: 99px;
    background: rgba(255, 255, 255, .08); border: 1px solid rgba(191, 233, 218, .22); }
.lab-hero.compact { padding-block: clamp(1.05rem, 2vw, 1.45rem); }
.lab-hero.compact h1 { font-size: clamp(1.6rem, 3vw, 2.3rem); }
.lab-hero.compact svg.route { width: min(26%, 260px); }
@media (max-width: 640px) { .lab-hero svg.route { display: none; } .lab-hero .copy { max-width: 100%; } }
.lab-hero h1 a, .lab-hero [data-testid="stHeaderActionElements"] { display: none !important; }

/* Cards, metrics, tabs, controls */
/* Bordered st.container cards. Plain layout wrappers carry the empty emotion class (Streamlit 1.44). */
[data-testid="stMain"] [data-testid="stVerticalBlockBorderWrapper"]:not(.st-emotion-cache-0) {
    background: var(--surface); border-color: var(--line); border-radius: 1rem; box-shadow: var(--shadow); }
[data-testid="stMain"] [data-testid="stVerticalBlockBorderWrapper"]:not(.st-emotion-cache-0)
    [data-testid="stVerticalBlockBorderWrapper"]:not(.st-emotion-cache-0) { box-shadow: none; }
[data-testid="stMetricLabel"] p { font-size: .78rem !important; font-weight: 600; letter-spacing: .05em;
    text-transform: uppercase; color: var(--muted); }
[data-testid="stMetricValue"] { font-variant-numeric: tabular-nums; font-weight: 700; letter-spacing: -.03em; color: var(--ink); }
.stTabs [data-baseweb="tab-list"] { gap: .1rem !important; background: #edf2f0; padding: .25rem; border-radius: .75rem;
    width: fit-content; max-width: 100%; overflow-x: auto; }
.stTabs [data-baseweb="tab"] { height: auto; padding: .4rem .6rem !important; border-radius: .55rem; background: transparent; }
.stTabs [data-baseweb="tab"] p { font-weight: 550; font-size: .88rem; white-space: nowrap; }
.stTabs [aria-selected="true"] { background: var(--surface); box-shadow: 0 1px 3px rgba(16, 32, 30, .12); }
.stTabs [aria-selected="true"] p { color: var(--brand-deep); }
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] { display: none; }
.stButton > button, .stDownloadButton > button, .stFormSubmitButton > button {
    border-radius: .65rem; font-weight: 550; border-color: var(--line-strong); min-height: 2.6rem;
    transition: transform .08s ease, box-shadow .15s ease, background .15s ease; }
.stButton > button:hover, .stDownloadButton > button:hover, .stFormSubmitButton > button:hover { box-shadow: var(--shadow); }
.stButton > button[kind="primary"], .stFormSubmitButton > button[kind="primaryFormSubmit"] {
    background: linear-gradient(180deg, #0d8074, var(--brand)); border: 0; font-weight: 650;
    box-shadow: 0 2px 8px rgba(11, 112, 102, .3); }
.stButton > button:active { transform: translateY(1px); }
[data-baseweb="select"] > div, [data-baseweb="input"], [data-testid="stNumberInputContainer"] { border-radius: .6rem !important; }
[data-baseweb="tag"] { border-radius: .45rem !important; }
[data-testid="stExpander"] details { border-radius: .8rem; border-color: var(--line); background: var(--surface); }
[data-testid="stExpander"] summary p { font-weight: 550; }
[data-testid="stDataFrame"] { border-radius: .7rem; overflow: hidden; border: 1px solid var(--line); }
[data-testid="stAlertContainer"] { border-radius: .8rem; }
[data-testid="stPlotlyChart"] { border-radius: .75rem; overflow: hidden; }
[data-testid="stSliderThumbValue"], [data-testid="stSliderTickBarMin"], [data-testid="stSliderTickBarMax"] {
    font-family: "Inter", system-ui, sans-serif !important; font-variant-numeric: tabular-nums; }
</style>
"""# Small route glyph for the sidebar mark and a decorative tour for the page header.
BRAND = (
    '<div class="lab-brand"><div class="mark"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" '
    'stroke="#e9fff7" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<circle cx="5" cy="18" r="2.2"/><circle cx="19" cy="6" r="2.2"/><path d="M7 17.2c4-1.2 2-6.4 6-7.6 1.6-.5 3-.8 4-2"/>'
    '</svg></div><div><div class="name">Route Lab</div><div class="sub">Local search for delivery tours</div></div></div>'
)
HERO_ROUTE = (
    '<svg class="route" viewBox="0 0 320 200" aria-hidden="true">'
    '<path d="M40 150 L96 62 L168 92 L236 38 L286 112 L214 164 L132 140 Z" fill="none" stroke="#8be3c6" '
    'stroke-width="2.5" stroke-linejoin="round" stroke-opacity=".75"/>'
    '<path d="M40 150 L168 92 L286 112" fill="none" stroke="#8be3c6" stroke-width="1.5" stroke-dasharray="4 6" '
    'stroke-opacity=".35"/>'
    + "".join(f'<circle cx="{x}" cy="{y}" r="5" fill="#073b35" stroke="#bff3e0" stroke-width="2"/>'
              for x, y in ((96, 62), (168, 92), (236, 38), (286, 112), (214, 164), (132, 140)))
    + '<rect x="32" y="142" width="16" height="16" rx="3" transform="rotate(45 40 150)" fill="#f59f5b" '
      'stroke="#073b35" stroke-width="2"/></svg>'
)
st.markdown(STYLE, unsafe_allow_html=True)
prepare_session()
with st.sidebar:
    st.markdown(BRAND, unsafe_allow_html=True)
    st.markdown('<div class="nav-label">Explore</div>', unsafe_allow_html=True)
    page = st.radio("Navigation", tuple(PAGES), key="navigation", label_visibility="collapsed")
    if page in ("Route Playground", "Compare Algorithms"):
        settings_panel()
    else:
        st.caption("CS246/346 Artificial Intelligence · AUA")
if page != "Algorithm Explorer":
    st.session_state.playing = False
title, subtitle, render = PAGES[page]
course = '<p class="course">CS246/346 · American University of Armenia</p>' if page == "Route Playground" else ""
hero_class = "lab-hero" if course else "lab-hero compact"
st.markdown(f'<section class="{hero_class}">{HERO_ROUTE}<div class="copy">{course}<h1>{title}</h1>'
            f'<p>{subtitle}</p></div></section>', unsafe_allow_html=True)
render()
