"""Orange glass charts as animated SVG. Hover a point or bar to see its value."""
import math

from ui.common import ALGO_COLORS, embed

W, H, L, R, T, B = 520, 320, 54, 16, 58, 42


def _fmt(v):
    return f"{v:,.0f}" if abs(v) >= 100 else f"{v:.3g}"


def _page(title, body, legend=(), height=300):
    keys = ""
    x = L
    for name in legend:
        keys += f'<circle cx="{x}" cy="42" r="4" fill="{ALGO_COLORS.get(name, "#ff6a1a")}"/><text x="{x + 9}" y="46">{name}</text>'
        x += 34 + 7 * len(name)
    embed(f'''<!doctype html><meta charset="utf-8"><style>
body{{margin:0;font-family:Manrope,system-ui,sans-serif;background:#08090b}}
.c{{border:1px solid #27282e;border-radius:18px;background:linear-gradient(160deg,#17181d,#0c0d10);height:{height - 8}px;transition:border-color .3s}}
.c:hover{{border-color:#ff6a1a}}svg{{width:100%;height:100%}}text{{fill:#a9a5a1;font-size:12px}}.t{{fill:#f4f1ee;font-size:15px;font-weight:700}}
.line{{fill:none;stroke-width:2.6;stroke-dasharray:1;animation:d 1.3s ease both}}@keyframes d{{from{{stroke-dashoffset:1}}}}
.area{{animation:f 1.2s .4s ease backwards}}@keyframes f{{from{{opacity:0}}}}
.bar{{transform-box:fill-box;transform-origin:bottom;animation:g .9s cubic-bezier(.2,.9,.3,1) backwards}}@keyframes g{{from{{transform:scaleY(0)}}}}
.h{{transition:opacity .2s,r .2s}}circle.h:hover{{r:7}}rect.h:hover{{opacity:.7}}
@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<div class="c"><svg viewBox="0 0 {W} {H}"><text class="t" x="20" y="25">{title}</text>{keys}{body}</svg></div>''', height)


def _axis(top):
    out = ""
    for i in range(5):
        y = H - B - i / 4 * (H - B - T)
        out += f'<path d="M{L} {y}H{W - R}" stroke="#24252b"/><text x="{L - 8}" y="{y + 4}" text-anchor="end">{_fmt(top * i / 4)}</text>'
    return out


def line_chart(df, metric, title, x="density", height=300):
    xs = sorted(df[x].unique())
    names = list(dict.fromkeys(df["algo"]))
    vals = [v for v in df[metric] if not math.isnan(v)]
    top = max(vals, default=0) * 1.12 or 1
    px = {v: L + 14 + (i / max(len(xs) - 1, 1)) * (W - L - R - 28) for i, v in enumerate(xs)}
    py = lambda v: H - B - v / top * (H - B - T)
    body = "<defs>" + "".join(
        f'<linearGradient id="g{i}" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{ALGO_COLORS.get(n, "#ff6a1a")}" stop-opacity=".35"/>'
        f'<stop offset="1" stop-color="{ALGO_COLORS.get(n, "#ff6a1a")}" stop-opacity="0"/></linearGradient>' for i, n in enumerate(names)) + "</defs>" + _axis(top)
    for v in xs:
        label = f"{v:.0%}" if x == "density" else v
        body += f'<text x="{px[v]}" y="{H - B + 18}" text-anchor="middle">{label}</text>'
    body += f'<text x="{W / 2}" y="{H - 6}" text-anchor="middle">{"obstacle density" if x == "density" else x}</text>'
    for i, name in enumerate(names):
        rows = df[df.algo == name].sort_values(x)
        pts = [(px[a], py(b), a, b) for a, b in zip(rows[x], rows[metric]) if not math.isnan(b)]
        if not pts:
            continue
        color = ALGO_COLORS.get(name, "#ff6a1a")
        d = f"M{pts[0][0]} {pts[0][1]}"
        for (x0, y0, *_), (x1, y1, *_) in zip(pts, pts[1:]):
            mid = (x0 + x1) / 2
            d += f" C{mid} {y0} {mid} {y1} {x1} {y1}"
        body += f'<path class="area" d="{d} L{pts[-1][0]} {H - B} L{pts[0][0]} {H - B}Z" fill="url(#g{i})"/>'
        body += f'<path class="line" pathLength="1" d="{d}" stroke="{color}" style="filter:drop-shadow(0 0 4px {color})"/>'
        for cx, cy, a, b in pts:
            body += f'<circle class="h" cx="{cx}" cy="{cy}" r="4" fill="{color}"><title>{name} at {a}: {_fmt(b)}</title></circle>'
    _page(title, body, names, height)


def box_chart(df, metric, title, algos, height=300):
    """Spread per density: whiskers, quartile box and median."""
    dens = sorted(df["density"].unique())
    top = df[metric].max()
    top = 1 if math.isnan(top) or top <= 0 else top * 1.08
    py = lambda v: H - B - v / top * (H - B - T)
    group = (W - L - R) / max(len(dens), 1)
    width = group * .8 / max(len(algos), 1)
    body = _axis(top)
    for j, d in enumerate(dens):
        body += f'<text x="{L + group * (j + .5)}" y="{H - B + 18}" text-anchor="middle">{d:.0%}</text>'
        for i, name in enumerate(algos):
            data = df[(df.algo == name) & (df.density == d)][metric].dropna()
            if data.empty:
                continue
            q1, med, q3 = data.quantile([.25, .5, .75])
            reach = 1.5 * (q3 - q1)
            lo, hi = data[data >= q1 - reach].min(), data[data <= q3 + reach].max()
            x = L + group * j + group * .1 + width * i
            color = ALGO_COLORS.get(name, "#ff6a1a")
            body += (f'<path d="M{x + width / 2} {py(hi)}V{py(lo)}" stroke="{color}" stroke-opacity=".6"/>'
                     f'<rect class="bar h" x="{x + 1}" y="{py(q3)}" width="{max(width - 2, 1)}" height="{max(py(q1) - py(q3), 2)}" rx="3" fill="{color}" fill-opacity=".8">'
                     f'<title>{name} at {d:.0%}: median {_fmt(med)}, middle half {_fmt(q1)} to {_fmt(q3)}</title></rect>'
                     f'<path d="M{x + 1} {py(med)}h{max(width - 2, 1)}" stroke="#fff" stroke-width="2"/>')
    body += f'<text x="{W / 2}" y="{H - 6}" text-anchor="middle">obstacle density</text>'
    _page(title, body, algos, height)


def bar_chart(labels, values, title, unit="%", height=300):
    top = max(max(values, default=0), 100 if unit == "%" else 1)
    slot = (W - L - R) / max(len(values), 4)
    body = ('<defs><linearGradient id="o" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#ff8a3d"/>'
            '<stop offset="1" stop-color="#ff6a1a" stop-opacity=".12"/></linearGradient></defs>') + _axis(top)
    for i, (label, v) in enumerate(zip(labels, values)):
        x, h = L + slot * (i + .5) - min(slot * .6, 46) / 2, v / top * (H - B - T)
        body += (f'<rect class="bar h" style="animation-delay:{i * .05}s" x="{x}" y="{H - B - h}" width="{min(slot * .6, 46)}" height="{h}" rx="5" fill="url(#o)">'
                 f'<title>{label}: {_fmt(v)}{unit}</title></rect>'
                 f'<circle cx="{x + min(slot * .6, 46) / 2}" cy="{H - B - h}" r="3" fill="#ffd2b3" style="filter:drop-shadow(0 0 5px #ff6a1a)" class="area"/>'
                 f'<text x="{x + min(slot * .6, 46) / 2}" y="{H - B + 18}" text-anchor="middle">{label}</text>')
    _page(title, body, (), height)
