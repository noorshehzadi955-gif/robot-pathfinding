# """Animated SVG boards for the game, the search replay and the sensor robot. One cell = 10 units."""
# import math

# C = 10


# def _cells(cells, pad=.4):
#     s = C - 2 * pad
#     return "".join(f"M{c * C + pad} {r * C + pad}h{s}v{s}h{-s}z" for r, c in cells)


# def _pts(path):
#     return " ".join(f"{c * C + 5},{r * C + 5}" for r, c in path)


# def _walls(grid):
#     return [(r, c) for r in range(grid.height) for c in range(grid.width) if grid.blocked[r][c]]


# def _wrap(grid, body, css="", note=""):
#     w, h = grid.width * C, grid.height * C
#     return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-4 -4 {w + 8} {h + 8}" width="{w * 4}" height="{h * 4}">'
#             f'<!--{note}--><style>.glow{{filter:drop-shadow(0 0 2.5px #ff6a1a)}}.pulse{{animation:pu 1.6s ease-in-out infinite alternate;transform-box:fill-box;transform-origin:center}}'
#             '@keyframes pu{to{transform:scale(1.3);filter:drop-shadow(0 0 5px #ff6a1a)}}@keyframes in{from{opacity:0}}@keyframes draw{from{stroke-dashoffset:1}}'
#             '.spin{animation:sp 2s linear infinite}@keyframes sp{to{transform:rotate(360deg)}}.tread{animation:tr 1s linear infinite}@keyframes tr{to{stroke-dashoffset:-3.4}}'
#             '.sweep{animation:sp 3.5s linear infinite}'
#             '.eye{animation:bl 3.5s infinite;transform-box:fill-box;transform-origin:center}@keyframes bl{0%,92%,100%{transform:scaleY(1)}96%{transform:scaleY(.1)}}'
#             f'{css}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>'
#             f'<rect x="-4" y="-4" width="{w + 8}" height="{h + 8}" rx="6" fill="#0e0f13"/>{body}</svg>')


# def _star(p, size=1.0):
#     x, y = p[1] * C + 5, p[0] * C + 5
#     return (f'<g transform="translate({x} {y}) scale({size})"><path class="pulse" fill="#ff6a1a" '
#             'd="M0-5.5 1.5-1.8 5.4-1.6 2.4.9 3.4 4.7 0 2.6-3.4 4.7-2.4.9-5.4-1.6-1.5-1.8z"/></g>')


# def _start(p):
#     return f'<circle cx="{p[1] * C + 5}" cy="{p[0] * C + 5}" r="3" fill="#0e0f13" stroke="#8d99ae" stroke-width="1.4"/>'


# def _bot():
#     """Top-down survey rover drawn around (0, 0), front pointing up."""
#     treads = "".join(f'<rect x="{x}" y="-4.6" width="2.1" height="9.2" rx="1" fill="#1b1d22" stroke="#6b707c" stroke-width=".35"/>'
#                      f'<path class="tread" d="M{x + 1.05} -4V4" stroke="#565b66" stroke-width="1.4" stroke-dasharray=".5 1.2"/>' for x in (-5.2, 3.1))
#     eyes = "".join(f'<circle class="eye" cx="{x}" cy="-2.4" r=".55" fill="#ffb37a"/>' for x in (-1.1, 1.1))
#     return ('<defs><linearGradient id="hull" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#fff"/><stop offset=".5" stop-color="#cfd5de"/><stop offset="1" stop-color="#8b93a3"/></linearGradient>'
#             '<radialGradient id="aura"><stop stop-color="#ff6a1a" stop-opacity=".5"/><stop offset="1" stop-color="#ff6a1a" stop-opacity="0"/></radialGradient>'
#             '<linearGradient id="beam" x1="0" y1="1" x2="0" y2="0"><stop stop-color="#ffd6b4" stop-opacity=".45"/><stop offset="1" stop-color="#ffd6b4" stop-opacity="0"/></linearGradient></defs>'
#             '<circle r="9.5" fill="url(#aura)"/><path d="M-1.8-4.2-4.6-11H4.6L1.8-4.2Z" fill="url(#beam)"/>'
#             f'{treads}<rect x="-3.4" y="-4.5" width="6.8" height="9" rx="2.3" fill="url(#hull)" stroke="#ff6a1a" stroke-width=".4"/>'
#             f'<rect x="-2.5" y="-3.6" width="5" height="2.4" rx="1.1" fill="#11141b"/>{eyes}'
#             '<rect x="-1.6" y="3.1" width="3.2" height=".5" fill="#ff6a1a"/><circle cy="1" r="1.75" fill="#262a33" stroke="#ff6a1a" stroke-width=".4"/>'
#             '<g transform="translate(0 1)"><path class="spin" d="M0 0H1.45M0 0H-1.45" stroke="#ffd2b3" stroke-width=".45"/></g>')


# def _heading(a, b):
#     """Degrees to turn the rover so it faces from cell a to cell b."""
#     return math.degrees(math.atan2(b[1] - a[1], a[0] - b[0]))


# def _facing(path):
#     for a, b in zip(reversed(path[:-1]), reversed(path[1:])):
#         if tuple(a) != tuple(b):
#             return _heading(a, b)
#     return 90


# def _line(path, color, width, extra=""):
#     return (f'<polyline points="{_pts(path)}" fill="none" stroke="{color}" stroke-width="{width}" '
#             f'stroke-linecap="round" stroke-linejoin="round" {extra}/>') if len(path) > 1 else ""


# def game_svg(grid, start, goal, pos, prev, trail, hint=None, bumps=0, bumped=False):
#     x, y = pos[1] * C + 5, pos[0] * C + 5
#     dx, dy = (prev[1] - pos[1]) * C, (prev[0] - pos[0]) * C
#     css = f".mv{{animation:mv .28s ease-out}}@keyframes mv{{from{{transform:translate({dx}px,{dy}px)}}}}"
#     if bumped:
#         css += ".mv{animation:sh .4s}@keyframes sh{20%,60%{transform:translateX(-2.5px)}40%,80%{transform:translateX(2.5px)}}"
#     body = (f'<path d="{_cells(_walls(grid))}" fill="#33343c"/>'
#             + (_line(hint, "#ff6a1a", 1.6, 'stroke-dasharray="3 3"') if hint else "")
#             + _line(trail, "#ffd2b3", 2.2, 'class="glow"') + _start(start) + _star(goal, 1.15)
#             + f'<g transform="translate({x} {y})"><g class="mv"><g transform="rotate({_facing(list(trail)) if tuple(prev) == tuple(pos) else _heading(prev, pos):.0f}) scale(1.05)">{_bot()}</g></g></g>')
#     return _wrap(grid, body, css, f"{pos}{bumps}")


# def search_svg(grid, start, goal, result, color, upto=None, nonce=0):
#     """Explored cells appear in waves, then the path draws itself."""
#     explored = list(result.explored or [])
#     shown = explored if upto is None else explored[:upto]
#     n, waves, seconds = len(shown), 36, 2.4
#     step = max(1, -(-n // waves))
#     body = ""
#     for i in range(0, n, step):
#         body += (f'<path d="{_cells(shown[i:i + step])}" fill="{color}" fill-opacity=".30" '
#                  f'style="animation:in .35s {i / max(n, 1) * seconds:.2f}s backwards"/>')
#     body += f'<path d="{_cells(_walls(grid))}" fill="#3a3b44"/>'
#     if result.path and (upto is None or upto >= len(explored)):
#         body += _line(result.path, "#fff", 3, f'pathLength="1" stroke-dasharray="1" '
#                       f'style="animation:draw 1s {seconds}s ease-in-out backwards;filter:drop-shadow(0 0 3px {color})"')
#     body += _start(start) + _star(goal, 1.3)
#     return _wrap(grid, body, note=nonce)


# def robot_svg(grid, run, step, xray=False, play=False, nonce=0):
#     """Fog of war. With play=True the whole walk is animated."""
#     walls = set(_walls(grid))
#     seen = list(run.seen_order)
#     gw, gh = grid.width * C, grid.height * C
#     lines = "".join(f"M{i * C} 0V{gh}" for i in range(grid.width + 1)) + "".join(f"M0 {i * C}H{gw}" for i in range(grid.height + 1))
#     body = f'<path d="{lines}" stroke="#fff" stroke-opacity=".055" stroke-width=".4" fill="none"/>'
#     body += f'<path d="{_cells(walls)}" fill="#24262e"/>' if xray else ""

#     def layer(cells, style=""):
#         cells = [tuple(p) for p in cells]
#         return (f'<g {style}><path d="{_cells([p for p in cells if p not in walls])}" fill="#1d202a"/>'
#                 f'<path d="{_cells([p for p in cells if p in walls])}" fill="#767d8f"/></g>')

#     css = ""
#     k = run.radius
#     reach = (k + .5) * C
#     corner = min(12, reach * .45)
#     marks = "".join(f"M{sx * reach} {sy * (reach - corner)}V{sy * reach}H{sx * (reach - corner)}" for sx in (-1, 1) for sy in (-1, 1))
#     wedge = "".join(f'<path d="M0 0L{reach * math.cos(math.radians(-7 * (i + 1))):.1f} {reach * math.sin(math.radians(-7 * (i + 1))):.1f}'
#                     f'A{reach} {reach} 0 0 1 {reach * math.cos(math.radians(-7 * i)):.1f} {reach * math.sin(math.radians(-7 * i)):.1f}Z" fill="#ff6a1a" fill-opacity="{.22 * (1 - i / 12):.3f}"/>' for i in range(12))
#     box = (f'<circle r="{reach}" fill="#ff6a1a" fill-opacity=".07" stroke="#ff9a5a" stroke-opacity=".5" stroke-width=".7"/>'
#            f'<circle r="{reach * .5}" fill="none" stroke="#ff9a5a" stroke-opacity=".35" stroke-width=".6"/>'
#            f'<g class="sweep">{wedge}</g><path d="{marks}" fill="none" stroke="#ff6a1a" stroke-width="1.4"/>')
#     if play:
#         traj = list(run.trajectory)
#         last = max(len(traj) - 1, 1)
#         secs = min(max(last * .16, 3), 20)
#         waves = min(last + 1, 60)
#         before = 0
#         for i in range(waves):
#             s = round(i * last / max(waves - 1, 1))
#             upto = run.seen_counts[s]
#             body += layer(seen[before:upto], f'style="animation:in .3s {s / last * secs:.2f}s backwards"')
#             before = upto
#         frames = "".join(f"{i / last * 100:.2f}%{{transform:translate({c * C + 5}px,{r * C + 5}px)}}" for i, (r, c) in enumerate(traj))
#         angle, turns = None, []
#         for i, (a, b) in enumerate(zip(traj, traj[1:])):
#             target = _heading(a, b)
#             angle = target if angle is None else angle + (target - angle + 180) % 360 - 180  # shortest turn
#             turns.append(f"{i / last * 100:.2f}%{{transform:rotate({angle:.0f}deg)}}")
#         turns.append(f"100%{{transform:rotate({90 if angle is None else angle:.0f}deg)}}")
#         css = (f"@keyframes walk{{{frames}}}.walk{{animation:walk {secs}s linear both}}"
#                f"@keyframes turn{{{''.join(turns)}}}.turn{{animation:turn {secs}s linear both}}")
#         r, c = traj[-1]
#         body += _line(traj, "#ffd2b3", 2.2, f'class="glow" pathLength="1" stroke-dasharray="1" style="animation:draw {secs}s linear both"')
#         body += _start(traj[0]) + _star(run.goal, 1.4)
#         body += f'<g class="walk" style="transform:translate({c * C + 5}px,{r * C + 5}px)">{box}<g class="turn" style="transform:rotate({_facing(traj):.0f}deg)"><g transform="scale(1.25)">{_bot()}</g></g></g>'
#     else:
#         body += layer(seen[:run.seen_counts[step]])
#         plan = [p for i, p in run.plans if i <= step][-1]
#         r, c = run.trajectory[step]
#         if plan:
#             body += _line(plan, "#ff6a1a", 1.8, 'stroke-dasharray="4 3"')
#         body += _line(run.trajectory[:step + 1], "#ffd2b3", 2.4, 'class="glow"') + _start(run.trajectory[0]) + _star(run.goal, 1.4)
#         body += f'<g transform="translate({c * C + 5} {r * C + 5})">{box}<g transform="rotate({_facing(list(run.trajectory[:step + 1])):.0f}) scale(1.25)">{_bot()}</g></g>'
#     return _wrap(grid, body, css, nonce)
# new
"""Animated SVG boards for the game, the search replay and the sensor robot. One cell = 10 units."""
import math

C = 10


def _cells(cells, pad=.4):
    s = C - 2 * pad
    return "".join(f"M{c * C + pad} {r * C + pad}h{s}v{s}h{-s}z" for r, c in cells)


def _pts(path):
    return " ".join(f"{c * C + 5},{r * C + 5}" for r, c in path)


def _walls(grid):
    return [(r, c) for r in range(grid.height) for c in range(grid.width) if grid.blocked[r][c]]


def _wrap(grid, body, css="", note=""):
    w, h = grid.width * C, grid.height * C
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-4 -4 {w + 8} {h + 8}" width="{w * 4}" height="{h * 4}">'
            f'<!--{note}--><style>.glow{{filter:drop-shadow(0 0 2.5px #ff6a1a)}}.pulse{{animation:pu 1.6s ease-in-out infinite alternate;transform-box:fill-box;transform-origin:center}}'
            '@keyframes pu{to{transform:scale(1.3);filter:drop-shadow(0 0 5px #ff6a1a)}}@keyframes in{from{opacity:0}}@keyframes draw{from{stroke-dashoffset:1}}'
            '.spin{animation:sp 2s linear infinite}@keyframes sp{to{transform:rotate(360deg)}}.tread{animation:tr 1s linear infinite}@keyframes tr{to{stroke-dashoffset:-3.4}}'
            '.sweep{animation:sp 3.5s linear infinite}'
            '.eye{animation:bl 3.5s infinite;transform-box:fill-box;transform-origin:center}@keyframes bl{0%,92%,100%{transform:scaleY(1)}96%{transform:scaleY(.1)}}'
            f'{css}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>'
            f'<rect x="-4" y="-4" width="{w + 8}" height="{h + 8}" rx="6" fill="#0e0f13"/>{body}</svg>')


def _star(p, size=1.0):
    x, y = p[1] * C + 5, p[0] * C + 5
    return (f'<g transform="translate({x} {y}) scale({size})"><path class="pulse" fill="#ff6a1a" '
            'd="M0-5.5 1.5-1.8 5.4-1.6 2.4.9 3.4 4.7 0 2.6-3.4 4.7-2.4.9-5.4-1.6-1.5-1.8z"/></g>')


def _start(p):
    return f'<circle cx="{p[1] * C + 5}" cy="{p[0] * C + 5}" r="3" fill="#0e0f13" stroke="#8d99ae" stroke-width="1.4"/>'


def _bot():
    """Top-down survey rover drawn around (0, 0), front pointing up."""
    treads = "".join(f'<rect x="{x}" y="-4.6" width="2.1" height="9.2" rx="1" fill="#1b1d22" stroke="#6b707c" stroke-width=".35"/>'
                     f'<path class="tread" d="M{x + 1.05} -4V4" stroke="#565b66" stroke-width="1.4" stroke-dasharray=".5 1.2"/>' for x in (-5.2, 3.1))
    eyes = "".join(f'<circle class="eye" cx="{x}" cy="-2.4" r=".55" fill="#ffb37a"/>' for x in (-1.1, 1.1))
    return ('<defs><linearGradient id="hull" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#fff"/><stop offset=".5" stop-color="#cfd5de"/><stop offset="1" stop-color="#8b93a3"/></linearGradient>'
            '<radialGradient id="aura"><stop stop-color="#ff6a1a" stop-opacity=".5"/><stop offset="1" stop-color="#ff6a1a" stop-opacity="0"/></radialGradient>'
            '<linearGradient id="beam" x1="0" y1="1" x2="0" y2="0"><stop stop-color="#ffd6b4" stop-opacity=".45"/><stop offset="1" stop-color="#ffd6b4" stop-opacity="0"/></linearGradient></defs>'
            '<circle r="9.5" fill="url(#aura)"/><path d="M-1.8-4.2-4.6-11H4.6L1.8-4.2Z" fill="url(#beam)"/>'
            f'{treads}<rect x="-3.4" y="-4.5" width="6.8" height="9" rx="2.3" fill="url(#hull)" stroke="#ff6a1a" stroke-width=".4"/>'
            f'<rect x="-2.5" y="-3.6" width="5" height="2.4" rx="1.1" fill="#11141b"/>{eyes}'
            '<rect x="-1.6" y="3.1" width="3.2" height=".5" fill="#ff6a1a"/><circle cy="1" r="1.75" fill="#262a33" stroke="#ff6a1a" stroke-width=".4"/>'
            '<g transform="translate(0 1)"><path class="spin" d="M0 0H1.45M0 0H-1.45" stroke="#ffd2b3" stroke-width=".45"/></g>')


def _heading(a, b):
    """Degrees to turn the rover so it faces from cell a to cell b."""
    return math.degrees(math.atan2(b[1] - a[1], a[0] - b[0]))


def _facing(path):
    for a, b in zip(reversed(path[:-1]), reversed(path[1:])):
        if tuple(a) != tuple(b):
            return _heading(a, b)
    return 90


def _line(path, color, width, extra=""):
    return (f'<polyline points="{_pts(path)}" fill="none" stroke="{color}" stroke-width="{width}" '
            f'stroke-linecap="round" stroke-linejoin="round" {extra}/>') if len(path) > 1 else ""


def game_svg(grid, start, goal, pos, prev, trail, hint=None, bumps=0, bumped=False):
    x, y = pos[1] * C + 5, pos[0] * C + 5
    dx, dy = (prev[1] - pos[1]) * C, (prev[0] - pos[0]) * C
    css = f".mv{{animation:mv .28s ease-out}}@keyframes mv{{from{{transform:translate({dx}px,{dy}px)}}}}"
    if bumped:
        css += ".mv{animation:sh .4s}@keyframes sh{20%,60%{transform:translateX(-2.5px)}40%,80%{transform:translateX(2.5px)}}"
    body = (f'<path d="{_cells(_walls(grid))}" fill="#33343c"/>'
            + (_line(hint, "#ff6a1a", 1.6, 'stroke-dasharray="3 3"') if hint else "")
            + _line(trail, "#ffd2b3", 2.2, 'class="glow"') + _start(start) + _star(goal, 1.15)
            + f'<g transform="translate({x} {y})"><g class="mv"><g transform="rotate({_facing(list(trail)) if tuple(prev) == tuple(pos) else _heading(prev, pos):.0f}) scale(1.05)">{_bot()}</g></g></g>')
    return _wrap(grid, body, css, f"{pos}{bumps}")


def search_svg(grid, start, goal, result, color, upto=None, nonce=0):
    """Explored cells appear in waves, then the path draws itself."""
    explored = list(result.explored or [])
    shown = explored if upto is None else explored[:upto]
    n, waves, seconds = len(shown), 36, 2.4
    step = max(1, -(-n // waves))
    body = ""
    for i in range(0, n, step):
        body += (f'<path d="{_cells(shown[i:i + step])}" fill="{color}" fill-opacity=".30" '
                 f'style="animation:in .35s {i / max(n, 1) * seconds:.2f}s backwards"/>')
    if grid.mud:
        body += f'<path d="{_cells(grid.mud)}" fill="#c8862d" fill-opacity=".55"/>'
    body += f'<path d="{_cells(_walls(grid))}" fill="#3a3b44"/>'
    if result.path and (upto is None or upto >= len(explored)):
        body += _line(result.path, "#fff", 3, f'pathLength="1" stroke-dasharray="1" '
                      f'style="animation:draw 1s {seconds}s ease-in-out backwards;filter:drop-shadow(0 0 3px {color})"')
    body += _start(start) + _star(goal, 1.3)
    return _wrap(grid, body, note=nonce)


def robot_svg(grid, run, step, xray=False, play=False, nonce=0):
    """Fog of war. With play=True the whole walk is animated."""
    walls = set(_walls(grid))
    seen = list(run.seen_order)
    gw, gh = grid.width * C, grid.height * C
    lines = "".join(f"M{i * C} 0V{gh}" for i in range(grid.width + 1)) + "".join(f"M0 {i * C}H{gw}" for i in range(grid.height + 1))
    body = f'<path d="{lines}" stroke="#fff" stroke-opacity=".055" stroke-width=".4" fill="none"/>'
    body += f'<path d="{_cells(walls)}" fill="#24262e"/>' if xray else ""

    def layer(cells, style=""):
        cells = [tuple(p) for p in cells]
        return (f'<g {style}><path d="{_cells([p for p in cells if p not in walls])}" fill="#1d202a"/>'
                f'<path d="{_cells([p for p in cells if p in walls])}" fill="#767d8f"/></g>')

    css = ""
    k = run.radius
    reach = (k + .5) * C
    corner = min(12, reach * .45)
    marks = "".join(f"M{sx * reach} {sy * (reach - corner)}V{sy * reach}H{sx * (reach - corner)}" for sx in (-1, 1) for sy in (-1, 1))
    wedge = "".join(f'<path d="M0 0L{reach * math.cos(math.radians(-7 * (i + 1))):.1f} {reach * math.sin(math.radians(-7 * (i + 1))):.1f}'
                    f'A{reach} {reach} 0 0 1 {reach * math.cos(math.radians(-7 * i)):.1f} {reach * math.sin(math.radians(-7 * i)):.1f}Z" fill="#ff6a1a" fill-opacity="{.22 * (1 - i / 12):.3f}"/>' for i in range(12))
    box = (f'<circle r="{reach}" fill="#ff6a1a" fill-opacity=".07" stroke="#ff9a5a" stroke-opacity=".5" stroke-width=".7"/>'
           f'<circle r="{reach * .5}" fill="none" stroke="#ff9a5a" stroke-opacity=".35" stroke-width=".6"/>'
           f'<g class="sweep">{wedge}</g><path d="{marks}" fill="none" stroke="#ff6a1a" stroke-width="1.4"/>')
    if play:
        traj = list(run.trajectory)
        last = max(len(traj) - 1, 1)
        secs = min(max(last * .16, 3), 20)
        waves = min(last + 1, 60)
        before = 0
        for i in range(waves):
            s = round(i * last / max(waves - 1, 1))
            upto = run.seen_counts[s]
            body += layer(seen[before:upto], f'style="animation:in .3s {s / last * secs:.2f}s backwards"')
            before = upto
        frames = "".join(f"{i / last * 100:.2f}%{{transform:translate({c * C + 5}px,{r * C + 5}px)}}" for i, (r, c) in enumerate(traj))
        angle, turns = None, []
        for i, (a, b) in enumerate(zip(traj, traj[1:])):
            target = _heading(a, b)
            angle = target if angle is None else angle + (target - angle + 180) % 360 - 180  # shortest turn
            turns.append(f"{i / last * 100:.2f}%{{transform:rotate({angle:.0f}deg)}}")
        turns.append(f"100%{{transform:rotate({90 if angle is None else angle:.0f}deg)}}")
        css = (f"@keyframes walk{{{frames}}}.walk{{animation:walk {secs}s linear both}}"
               f"@keyframes turn{{{''.join(turns)}}}.turn{{animation:turn {secs}s linear both}}")
        r, c = traj[-1]
        body += _line(traj, "#ffd2b3", 2.2, f'class="glow" pathLength="1" stroke-dasharray="1" style="animation:draw {secs}s linear both"')
        body += _start(traj[0]) + _star(run.goal, 1.4)
        body += f'<g class="walk" style="transform:translate({c * C + 5}px,{r * C + 5}px)">{box}<g class="turn" style="transform:rotate({_facing(traj):.0f}deg)"><g transform="scale(1.25)">{_bot()}</g></g></g>'
    else:
        body += layer(seen[:run.seen_counts[step]])
        plan = [p for i, p in run.plans if i <= step][-1]
        r, c = run.trajectory[step]
        if plan:
            body += _line(plan, "#ff6a1a", 1.8, 'stroke-dasharray="4 3"')
        body += _line(run.trajectory[:step + 1], "#ffd2b3", 2.4, 'class="glow"') + _start(run.trajectory[0]) + _star(run.goal, 1.4)
        body += f'<g transform="translate({c * C + 5} {r * C + 5})">{box}<g transform="rotate({_facing(list(run.trajectory[:step + 1])):.0f}) scale(1.25)">{_bot()}</g></g>'
    return _wrap(grid, body, css, nonce)
