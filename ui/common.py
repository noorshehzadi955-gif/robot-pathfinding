"""Theme (black + orange glass), banner and HTML embedding helpers."""
import base64

import streamlit as st

PAGES = {}  # filled by app.py, used by st.page_link
ALGO_COLORS = {"A*": "#ff6a1a", "BFS": "#38d6e8", "DFS": "#a9b4ff", "Dijkstra": "#ffc857", "Greedy": "#3ee6a8"}

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;700;800&display=swap');
.stApp{font-family:Manrope,system-ui,sans-serif;background:radial-gradient(900px 500px at 92% -8%,rgba(255,106,26,.22),transparent 62%),radial-gradient(700px 500px at -10% 110%,rgba(255,106,26,.10),transparent 60%),#08090b}
.stApp::before{content:"";position:fixed;inset:0;pointer-events:none;background-image:linear-gradient(rgba(255,255,255,.025) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.025) 1px,transparent 1px);background-size:56px 56px}
header[data-testid="stHeader"]{background:transparent}
.stApp h1,.stApp h2,.stApp h3{font-family:Manrope,sans-serif!important;font-weight:800!important;letter-spacing:-.03em}
section[data-testid="stSidebar"]{background:#0b0c0f;border-right:1px solid rgba(255,255,255,.08)}
section[data-testid="stSidebar"] a{border-radius:10px;transition:transform .25s,background .25s}
section[data-testid="stSidebar"] a:hover{transform:translateX(5px);background:rgba(255,106,26,.12)}
section[data-testid="stSidebar"] a[aria-current="page"]{background:linear-gradient(90deg,rgba(255,106,26,.28),transparent);box-shadow:inset 3px 0 0 #ff6a1a}
.block-container{padding-top:3rem;max-width:1250px}
div[data-testid="stMetric"],[class*="st-key-card_"],[class*="st-key-panel_"]{background:linear-gradient(160deg,rgba(255,255,255,.07),rgba(255,255,255,.015));border:1px solid rgba(255,255,255,.11);border-radius:18px;box-shadow:inset 0 1px 0 rgba(255,255,255,.08);animation:rise .6s ease backwards;transition:transform .3s cubic-bezier(.2,.8,.2,1),box-shadow .3s,border-color .3s}
div[data-testid="stMetric"]{padding:14px 18px}
div[data-testid="stMetric"]:hover,[class*="st-key-card_"]:hover{transform:translateY(-7px);border-color:#ff6a1a;box-shadow:0 20px 44px -18px rgba(255,106,26,.7)}
[class*="st-key-panel_"]{padding:16px}
[class*="st-key-panel_"]:hover{border-color:rgba(255,106,26,.55)}
div[data-testid="stMetricValue"]{font-weight:800;letter-spacing:-.03em}
.banner{position:relative;overflow:hidden;border-radius:22px;padding:clamp(22px,3vw,38px);margin-bottom:20px;border:1px solid rgba(255,255,255,.11);background:linear-gradient(210deg,rgba(255,106,26,.30),transparent 58%),rgba(255,255,255,.03);animation:rise .6s ease backwards}
.banner::after{content:"";position:absolute;left:-40%;bottom:0;width:40%;height:2px;background:linear-gradient(90deg,transparent,#ff6a1a,transparent);animation:scan 4.5s linear infinite}
.banner small{color:#ff6a1a;font-weight:700;letter-spacing:.18em;font-size:.72rem}
.banner h1{margin:4px 0 6px;padding:0;font-size:clamp(2rem,4vw,3.1rem);line-height:1.05}
.banner p{margin:0;max-width:62ch;color:#a9a5a1}
button[kind="primary"]{background:#ff6a1a;border:1px solid #ff6a1a;color:#180a02;font-weight:700}
div.stButton button,div.stDownloadButton button,a[data-testid="stPageLink-NavLink"]{transition:transform .25s,box-shadow .25s,border-color .25s,background .25s}
div.stButton button:not(:disabled):hover,div.stDownloadButton button:hover{transform:translateY(-3px);border-color:#ff6a1a;box-shadow:0 10px 26px -10px #ff6a1a}
a[data-testid="stPageLink-NavLink"]:hover{transform:translateX(5px);background:rgba(255,106,26,.14)}
.board{display:block;width:100%;border-radius:14px}
.stars{display:flex;gap:8px;font-size:0}
.stars svg{width:46px;height:46px;animation:pop .6s cubic-bezier(.2,1.6,.4,1) backwards;filter:drop-shadow(0 0 10px rgba(255,106,26,.8))}
.stars svg.off{filter:none;opacity:.25}
.stMainBlockContainer [data-testid="stElementContainer"]{animation:enter .55s cubic-bezier(.2,.8,.2,1) backwards}
[data-testid="stColumn"]:nth-child(2) [data-testid="stElementContainer"]{animation-delay:.08s}
[data-testid="stColumn"]:nth-child(3) [data-testid="stElementContainer"]{animation-delay:.16s}
[data-testid="stColumn"]:nth-child(4) [data-testid="stElementContainer"]{animation-delay:.24s}
[data-testid="stProgress"] div[role="progressbar"] div{transition:width .8s ease,transform .8s ease;box-shadow:0 0 12px #ff6a1a}
button[data-baseweb="tab"]{transition:color .25s,transform .25s}
button[data-baseweb="tab"]:hover{transform:translateY(-2px)}
@keyframes enter{from{opacity:0;transform:translateY(14px)}}
[data-testid="stMetricValue"] *,[data-testid="stMetricLabel"] *{white-space:normal!important;overflow:visible!important;text-overflow:clip!important}
[data-testid="stMetricValue"]{font-size:clamp(1.15rem,1.7vw,1.75rem)!important;line-height:1.2;word-break:normal!important;overflow-wrap:normal!important}
[data-testid="stMetricValue"] *{word-break:normal!important;overflow-wrap:normal!important}
div[data-testid="stAlertContainer"]{background:linear-gradient(90deg,rgba(255,106,26,.22),rgba(255,106,26,.05));border:1px solid rgba(255,106,26,.45);color:#ffe4d3}
div[data-testid="stAlertContainer"] *{color:#ffe4d3!important}
@keyframes pop{from{opacity:0;transform:scale(.2) rotate(-60deg)}}
@keyframes rise{from{opacity:0;transform:translateY(18px)}}
@keyframes scan{to{left:110%}}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
</style>
"""


def inject_css():
    st.html(CSS)


def banner(title, text, tag="PATHFINDING LAB"):
    st.markdown(f'<div class="banner"><small>{tag}</small><h1>{title}</h1><p>{text}</p></div>', unsafe_allow_html=True)


def show_svg(svg, alt=""):
    """Animated SVG as an image: CSS animations run and the page does not flicker on reruns."""
    data = base64.b64encode(svg.encode()).decode()
    st.markdown(f'<img class="board" alt="{alt}" src="data:image/svg+xml;base64,{data}">', unsafe_allow_html=True)


def embed(html, height):
    """HTML in a frame, so charts keep their hover tooltips."""
    if hasattr(st, "iframe"):
        st.iframe(html, height=height)
    else:
        import streamlit.components.v1 as components
        components.html(html, height=height)
