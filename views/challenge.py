import inspect
import random
import time

import streamlit as st

from pathfinder.algorithms import ALGORITHMS, astar
from pathfinder.grid import Grid, maze_grid, random_grid, random_problem
from ui.board import game_svg, search_svg
from ui.common import ALGO_COLORS, banner, show_svg
from ui.history import save_game


# ============================================================ game helpers
LEVELS = {
    "Level 1 - Warm-up": ("random", 15, 0.15),
    "Level 2 - Scattered": ("random", 20, 0.25),
    "Level 3 - Rubble": ("random", 25, 0.32),
    "Level 4 - Small maze": ("maze", 21, 0.0),
    "Level 5 - Big maze": ("maze", 31, 0.0),
}
MOVES = {"up": (-1, 0), "down": (1, 0), "left": (0, -1), "right": (0, 1)}


@st.cache_data(show_spinner=False)
def make_level(level, seed):
    kind, size, dens = LEVELS[level]
    if kind == "maze":
        g = maze_grid(size, size, seed=seed)
        return g.blocked, (1, 1), (g.height - 2, g.width - 2)
    for k in range(300):  # find a solvable, reasonably long problem
        rng = random.Random(f"{seed}-{k}")
        g = random_grid(size, size, dens, seed=rng.random())
        if len(g.free_cells()) < 2:
            continue
        s, t = random_problem(g, rng)
        r = astar(g, s, t)
        if r.found and r.steps >= size * 0.8:
            break
    return g.blocked, s, t


def new_game():
    ss = st.session_state
    ss.g_seed = random.randrange(10 ** 6)
    _, start, _ = make_level(ss.g_level, ss.g_seed)
    ss.g_pos, ss.g_trail, ss.g_seen = start, [start], {start}
    ss.g_moves, ss.g_bumps, ss.g_msg = 0, 0, ""
    ss.g_prev, ss.g_bumped = start, False
    ss.g_t0 = 0
    ss.g_hint, ss.g_hint_used = False, False


def change_level():
    st.session_state.g_level = st.session_state.g_level_pick
    new_game()


def do_move(direction):
    ss = st.session_state
    blocked, _, goal = make_level(ss.g_level, ss.g_seed)
    if ss.g_pos == goal:
        return
    dr, dc = MOVES[direction]
    nxt = (ss.g_pos[0] + dr, ss.g_pos[1] + dc)
    if Grid(blocked).is_free(nxt):
        ss.g_t0 = ss.get("g_t0") or time.time()
        ss.g_prev, ss.g_bumped = ss.g_pos, False
        ss.g_pos = nxt
        ss.g_trail.append(nxt)
        ss.g_seen.add(nxt)
        ss.g_moves += 1
        ss.g_msg = ""
    else:
        ss.g_bumps += 1
        ss.g_prev, ss.g_bumped = ss.g_pos, True
        ss.g_msg = "Wall. Try another way."


def do_undo():
    ss = st.session_state
    if len(ss.g_trail) > 1:
        ss.g_trail.pop()
        ss.g_prev, ss.g_bumped = ss.g_pos, False
        ss.g_pos = ss.g_trail[-1]
        ss.g_moves += 1  # stepping back costs a move
        ss.g_msg = "Stepped back (costs 1 move)"


def key_for(name):
    """Keyboard arrow shortcut, on Streamlit versions that support it."""
    return {"shortcut": name} if "shortcut" in inspect.signature(st.button).parameters else {}


def star_row(stars):
    path = "M12 2l3 6.6 7 .8-5.2 4.8 1.4 7L12 17.7 5.800 21.200l1.400-7L2 9.400l7-.8z"
    icons = "".join(f'<svg class="{"on" if i < stars else "off"}" style="animation-delay:{i * .25}s" viewBox="0 0 24 24">'
                    f'<path fill="#ff6a1a" d="{path}"/></svg>' for i in range(3))
    return f'<div class="stars" role="img" aria-label="{stars} of 3 stars">{icons}</div>'


def page_challenge():
    banner("Challenge", "Drive the robot to the star. Fewer moves, more stars. Every game is saved to History.")
    ss = st.session_state
    ss.setdefault("g_level", list(LEVELS)[0])
    ss.setdefault("g_best", {})
    if "g_pos" not in ss:
        new_game()
    # Streamlit drops widget state when you leave a page, so restore the selectbox from g_level.
    ss.g_level_pick = ss.g_level

    st.subheader("Can you beat A*?")
    st.caption("Drive the robot to the orange star with the arrow buttons or your keyboard arrows. Fewer moves = more stars. "
               "Then see how A*, BFS and DFS solved the same map.")

    blocked, start, goal = make_level(ss.g_level, ss.g_seed)
    grid = Grid(blocked)
    opt = astar(grid, start, goal)
    won = ss.g_pos == goal

    left, right = st.columns([3, 2])
    with right, st.container(key="panel_controls"):
        st.selectbox("Level", list(LEVELS), key="g_level_pick", on_change=change_level)
        st.toggle(":material/route: Show best path", key="g_hint", help="Using this limits you to 1 star.")
        
        if ss.g_hint:
            ss.g_hint_used = True

        pad = st.columns(3)
        pad[1].button("Up", icon=":material/arrow_upward:", **key_for("Up"), key="g_up", on_click=do_move, args=("up",), disabled=won, width="stretch")
        pad = st.columns(3)
        pad[0].button("Left", icon=":material/arrow_back:", **key_for("Left"), key="g_left", on_click=do_move, args=("left",), disabled=won, width="stretch")
        pad[1].button("Down", icon=":material/arrow_downward:", **key_for("Down"), key="g_down", on_click=do_move, args=("down",), disabled=won, width="stretch")
        pad[2].button("Right", icon=":material/arrow_forward:", **key_for("Right"), key="g_right", on_click=do_move, args=("right",), disabled=won, width="stretch")
        b = st.columns(2)
        b[0].button("Undo", icon=":material/undo:", on_click=do_undo, disabled=won, width="stretch")
        b[1].button("New map", icon=":material/refresh:", on_click=new_game, width="stretch")

        m = st.columns(3)
        m[0].metric("Moves", ss.g_moves)
        m[1].metric("Wall bumps", ss.g_bumps)
        m[2].metric("Fewest moves", ss.g_best.get(ss.g_level, "-"))
        if ss.g_msg:
            st.warning(ss.g_msg)

    with left, st.container(key="panel_board"):
        show_svg(game_svg(grid, start, goal, ss.g_pos, ss.get("g_prev", ss.g_pos), ss.g_trail,
                          opt.path if ss.g_hint else None, ss.g_bumps, ss.get("g_bumped", False)), "game board")

    if won:
        ratio = ss.g_moves / opt.steps
        stars = 3 if ratio <= 1.0 else 2 if ratio <= 1.3 else 1 if ratio <= 2.0 else 0
        if ss.g_hint_used:
            stars = min(stars, 1)
        best = ss.g_best.get(ss.g_level)
        ss.g_best[ss.g_level] = ss.g_moves if best is None else min(best, ss.g_moves)
        if ss.get("g_saved") != (ss.g_level, ss.g_seed):
            ss.g_saved = (ss.g_level, ss.g_seed)
            save_game({"t": time.time(), "level": list(LEVELS).index(ss.g_level) + 1,
                       "moves": ss.g_moves, "best": opt.steps, "stars": stars, "bumps": ss.g_bumps,
                       "hint": bool(ss.g_hint_used), "sec": round(time.time() - (ss.get("g_t0") or time.time()))})
        st.markdown(star_row(stars), unsafe_allow_html=True)
        st.success(f"### Goal reached in {ss.g_moves} moves (A* needs {opt.steps})")
        runs = {n: ALGORITHMS[n](grid, start, goal, record=True) for n in ["A*", "BFS", "DFS"]}
        cmp_ = st.columns(4)
        cmp_[0].metric("You (cells explored)", len(ss.g_seen), delta=f"{ss.g_moves} moves", delta_color="off")
        for col, (n, r) in zip(cmp_[1:], runs.items()):
            col.metric(f"{n} (nodes expanded)", r.expanded, delta=f"{r.steps} steps", delta_color="off")
        cols = st.columns(3)
        for col, (n, r) in zip(cols, runs.items()):
            with col:
                st.markdown(f"**{n}**")
                show_svg(search_svg(grid, start, goal, r, ALGO_COLORS[n]), f"{n} search")
        st.button("Play again", icon=":material/replay:", on_click=new_game, key="g_again", type="primary")
