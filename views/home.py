import math

import streamlit as st

from pathfinder.algorithms import ALGORITHMS
from ui.common import PAGES, show_svg
from ui.history import load_history


HERO = """<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Instrument+Serif&family=Manrope:wght@400;500&display=swap" rel="stylesheet">
<style>
:root{--ink:#f4efe9;--mut:#9b928a;--ln:rgba(255,255,255,.14);--g:#ff6a1a}
*{box-sizing:border-box}body{margin:0;background:transparent;color:var(--ink);font:16px/1.6 Manrope,sans-serif;text-align:center;overflow:hidden}
.beam{position:absolute;top:-30%;right:-10%;width:60%;height:80%;background:linear-gradient(205deg,var(--g),transparent 62%);filter:blur(70px);opacity:.28;transform:rotate(-10deg);animation:bm 9s ease-in-out infinite alternate}
@keyframes bm{to{opacity:.1;transform:rotate(-4deg) translateX(-6%)}}
.w{position:relative;padding:34px 10px 0}
.pill{display:inline-block;border:1px solid var(--ln);border-radius:99px;padding:5px 14px;font-size:.8rem;color:var(--mut);background:rgba(255,255,255,.03)}.pill b{color:var(--g);font-weight:500;margin-right:8px}
h1{font:400 clamp(2.6rem,6vw,4.8rem)/1.02 "Instrument Serif",Georgia,serif;letter-spacing:-.02em;margin:18px auto 10px;max-width:13ch;min-height:2.1em}
p{color:var(--mut);max-width:48ch;margin:0 auto}
svg{width:min(900px,100%);height:auto;margin-top:18px;overflow:visible}
.tr{fill:none;stroke:var(--ln);stroke-width:1.5}.pl{fill:none;stroke:var(--g);stroke-width:2.6;stroke-linecap:round;stroke-dasharray:18 282;animation:fl 3.2s linear infinite;filter:drop-shadow(0 0 5px var(--g))}
@keyframes fl{from{stroke-dashoffset:300}to{stroke-dashoffset:0}}
.nd rect{fill:rgba(255,255,255,.04);stroke:var(--ln)}.nd text{fill:var(--ink);font:500 12px Manrope,sans-serif;text-anchor:middle}
.bx{fill:#0d0b0a;stroke:var(--g);stroke-width:1.6;filter:drop-shadow(0 0 14px var(--g));animation:cg 3s ease-in-out infinite alternate}@keyframes cg{to{filter:drop-shadow(0 0 28px var(--g))}}
.fc{fill:var(--g)}.ln{stroke:var(--g);stroke-width:3;stroke-linecap:round;fill:none}.cap{fill:var(--mut);font:500 12px Manrope,sans-serif;text-anchor:middle}
@media(prefers-reduced-motion:reduce){*{animation:none!important}}
</style></head><body><div class="beam"></div><div class="w">
<span class="pill"><b>Beta</b>AI course project</span>
<h1 id="h">Teach a robot to find its way.</h1>
<p>Five search algorithms, one grid full of walls. Play against them, watch them think, and keep a record of every game.</p>
<svg id="ck" viewBox="0 0 1000 340"></svg></div>
<script>
const NL=[['DFS',30],['BFS',138],['Dijkstra',246]],NR=[['Greedy',30],['Sensors',138],['Replan',246]],
P=['M84 62H200V140H440','M84 170H440','M84 278H200V200H440','M916 62H800V140H560','M916 170H560','M916 278H800V200H560'];
const nd=(x,y,t)=>`<g class="nd"><rect x="${x}" y="${y}" width="64" height="64" rx="14"/><text x="${x+32}" y="${y+36}">${t}</text></g>`;
document.getElementById('ck').innerHTML=P.map((d,i)=>`<path d="${d}" class="tr"/><path d="${d}" class="pl" pathLength="300" style="animation-delay:${i*.5}s"/>`).join('')+NL.map(([t,y])=>nd(20,y,t)).join('')+NR.map(([t,y])=>nd(916,y,t)).join('')+
'<rect class="bx" x="440" y="110" width="120" height="120" rx="24"/><circle class="fc" cx="472" cy="165" r="8"/><circle class="fc" cx="528" cy="165" r="8"/><path class="ln" d="M478 196H522M500 110V96"/><circle class="fc" cx="500" cy="91" r="5"/><text class="cap" x="500" y="262">A* robot</text>';
const el=document.getElementById('h'),txt=el.textContent,GL='abcdefghijklmnopqrstuvwxyz*#%&?',t0=performance.now();
if(!matchMedia('(prefers-reduced-motion:reduce)').matches){const f=t=>{const p=Math.min(1,(t-t0)/1500);let s='';for(let i=0;i<txt.length;i++)s+=(txt[i]===' '||p>=i/txt.length*.85+.15)?txt[i]:GL[Math.random()*GL.length|0];el.textContent=s;if(p<1)requestAnimationFrame(f)};requestAnimationFrame(f)}
</script></body></html>"""


def ring(label, value, part):
    """Dotted progress ring."""
    dots = "".join(
        f'<circle cx="{100 + 80 * math.sin(i / 48 * math.tau):.1f}" cy="{100 - 80 * math.cos(i / 48 * math.tau):.1f}" r="2.6" '
        + (f'fill="#ff6a1a" style="animation:in .3s {i * .025:.2f}s backwards"/>' if i < part * 48 else 'fill="#33343c"/>')
        for i in range(48))
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200" font-family="Manrope,Segoe UI,sans-serif" text-anchor="middle">'
            '<style>@keyframes in{from{opacity:0}}</style>' + dots +
            f'<text x="100" y="106" font-size="34" font-weight="800" fill="#f4f1ee">{value}</text>'
            f'<text x="100" y="132" font-size="12" fill="#a9a5a1">{label}</text></svg>')


def page_home():
    if hasattr(st, "iframe"):
        st.iframe(HERO, height=660)
    else:  # older Streamlit versions
        import streamlit.components.v1 as components
        components.html(HERO, height=660)    
    

    b = st.columns([1, 1, 3])
    b[0].page_link(PAGES["challenge"], label="Play the challenge", icon=":material/sports_esports:")
    b[1].page_link(PAGES["website"], label="Open the showcase", icon=":material/language:")

    hist = load_history()
    n = len(hist)
    avg_stars = sum(g["stars"] for g in hist) / n if n else 0
    eff = sum(g["best"] / g["moves"] for g in hist) / n * 100 if n else 0
    stats = [("Games played", str(n), min(n / 20, 1)), ("Average stars", f"{avg_stars:.1f} / 3", avg_stars / 3),
             ("Average efficiency", f"{eff:.0f}%", min(eff / 100, 1)), ("Search algorithms", str(len(ALGORITHMS)), 1)]
    for col, (label, value, part) in zip(st.columns(4), stats):
        with col:
            show_svg(ring(label, value, part), f"{label}: {value}")

    st.subheader("Explore")
    cards = [("Challenge", "challenge", "Play against A*."),
             ("Visualizer", "visualizer", "Watch algorithms search."),
             ("Sensors", "robot", "Robot with limited view."),
             ("Experiment", "experiments", "Test obstacle levels."),
             ("Benchmarks", "benchmarks", "Test on game maps."),
             ("History", "history", "Your saved games."),
             ("Website", "website", "Project showcase.")]
    for row in (cards[:4], cards[4:]):
        cols = st.columns(4)
        for col, (title, page, text) in zip(cols, row):
            with col.container(border=True, key=f"card_{page}", height=190):
                st.markdown(f"### {title}")
                st.caption(text)
                st.page_link(PAGES[page], label="Open →")