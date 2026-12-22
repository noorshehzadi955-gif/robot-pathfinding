import random

import streamlit as st

from pathfinder.algorithms import astar
from pathfinder.grid import maze_grid, random_grid, random_problem
from pathfinder.robot import run_robot, sensing_experiment
from ui.board import robot_svg
from ui.charts import line_chart
from ui.common import banner, show_svg


def explored_chart(run, grid, step):
    """Area chart: how much of the map the robot has seen, up to this step."""
    pct = [n / (grid.height * grid.width) * 100 for n in run.seen_counts[:step + 1]]
    top = max(20, (int(max(pct)) // 20 + 1) * 20)
    x = lambda i: 40 + i / max(step, 1) * 540
    y = lambda v: 200 - v / top * 170
    line = " ".join(f"{x(i):.1f},{y(v):.1f}" for i, v in enumerate(pct))
    grid_lines = "".join(
        f'<path d="M40 {y(v)}H580" stroke="#2a2b31"/><text x="30" y="{y(v) + 4}" text-anchor="end">{v:g}</text>'
        for v in [top * k / 4 for k in range(5)])
    dots = "".join(f'<circle cx="{x(i):.1f}" cy="{y(pct[i]):.1f}" r="4" fill="#fff" stroke="#ff6a1a" stroke-width="2"/>'
                   for i, _ in run.plans[1:] if i <= step)
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 250" width="1200" height="500" '
            'font-family="Manrope,Segoe UI,sans-serif" font-size="11" fill="#a9a5a1">'
            '<defs><linearGradient id="f" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#ff6a1a" stop-opacity=".55"/>'
            '<stop offset="1" stop-color="#ff6a1a" stop-opacity="0"/></linearGradient></defs>'
            f'{grid_lines}<polygon points="40,200 {line} {x(step):.1f},200" fill="url(#f)"/>'
            f'<polyline points="{line}" fill="none" stroke="#ff6a1a" stroke-width="2"/>{dots}'
            f'<text x="40" y="220">step 0</text><text x="580" y="220" text-anchor="end">step {step}</text>'
            '<text x="310" y="240" text-anchor="middle">white dots mark replans</text></svg>')


def page_robot():
    banner("Robot with sensors",
           "The robot cannot see the whole map. It senses a small window, plans, moves, "
           "and replans whenever it discovers a wall in its way.")
    flow = [("radar", "1. Sense", "Look at nearby cells"), ("route", "2. Plan", "Find a path to the goal"),
            ("directions_run", "3. Move", "Walk along the plan"), ("autorenew", "4. Replan", "Wall found? Plan again")]
    for i, (col, (icon, title, text)) in enumerate(zip(st.columns(4), flow)):
        with col.container(border=True, key=f"card_flow{i}"):
            st.markdown(f"#### :orange[:material/{icon}:] {title}")
            st.caption(text)
    tab_w, tab_e = st.tabs(["Watch the robot", "Sensor experiment"])

    with tab_w:
        c = st.columns(5)
        kind = c[0].selectbox("Map", ["Random", "Maze"], key="rb_kind")
        size = c[1].slider("Size", 10, 60, 30, key="rb_size")
        dens = c[2].slider("Obstacle density", 0.05, 0.45, 0.25, 0.05, key="rb_d", disabled=kind == "Maze")
        seed = c[3].number_input("Seed", 0, 9999, 3, key="rb_seed")
        radius = c[4].slider("Sensor radius", 1, 8, 2, key="rb_r")
        c2 = st.columns([1, 1, 2])
        planner = c2[0].selectbox("Planner", ["A*", "BFS", "Dijkstra", "DFS", "Greedy"], key="rb_p")
        xray = c2[1].checkbox("X-ray (show hidden walls)", key="rb_x")

        if kind == "Maze":
            grid = maze_grid(size, size, seed=int(seed))
            start, goal = (1, 1), (grid.height - 2, grid.width - 2)
        else:
            for k in range(200):
                rng = random.Random(f"{seed}-{k}")
                grid = random_grid(size, size, dens, seed=rng.random())
                if len(grid.free_cells()) < 2:
                    continue
                start, goal = random_problem(grid, rng)
                if astar(grid, start, goal).found:
                    break
        run = run_robot(grid, start, goal, radius, planner)
        run.goal = goal

        m = st.columns(6)
        m[0].metric("Result", "Reached goal" if run.success else "Failed")
        m[1].metric("Steps walked", run.steps)
        m[2].metric("Best possible", run.optimal if run.optimal is not None else "-",
                    help="Steps if the robot knew the whole map in advance")
        m[3].metric("Extra walking", "-" if run.overhead_pct is None else f"+{run.overhead_pct:.0f}%")
        m[4].metric("Replans", run.replans)
        m[5].metric("Nodes expanded", run.expanded, help="Summed over every planning call")

        step = st.slider("Robot step", 0, run.steps, run.steps)
        b = st.columns([1, 1, 4])
        if b[0].button("Play walk", icon=":material/play_arrow:", type="primary"):
            st.session_state["rb_play"] = (st.session_state.get("rb_play") or 0) + 1
        if b[1].button("Stop", icon=":material/stop:"):
            st.session_state["rb_play"] = None
        nonce = st.session_state.get("rb_play")
        with st.columns([1, 3, 1])[1], st.container(key="panel_robot"):
            show_svg(robot_svg(grid, run, step, xray, play=bool(nonce), nonce=nonce), "robot map")
        st.caption("Dark is unexplored. The orange radar shows what the sensor sees right now. "
                   "Each time a wall blocks the dashed plan, the robot plans again from where it stands.")

        with st.container(key="panel_explored"):
            st.markdown("**Map explored (%) during the walk**")
            seen = run.seen_counts[step] / (grid.height * grid.width)
            st.caption(f"Step {step}: {seen:.0%} of the map explored")
            show_svg(explored_chart(run, grid, step), "map explored chart")

    with tab_e:
        c = st.columns(4)
        e_size = c[0].slider("Grid size", 15, 50, 30, key="re_size")
        e_dens = c[1].slider("Obstacle density", 0.05, 0.40, 0.25, 0.05, key="re_d")
        e_trials = c[2].slider("Trials", 5, 40, 15, key="re_t")
        e_rad = c[3].multiselect("Sensor radii", [1, 2, 3, 4, 5, 8], default=[1, 2, 3, 5, 8], key="re_r")
        e_plan = st.multiselect("Planners", ["A*", "BFS", "DFS", "Dijkstra", "Greedy"],
                                default=["A*", "BFS"], key="re_p")
        if st.button("Run sensor experiment", icon=":material/play_arrow:", type="primary") and e_rad and e_plan:
            bar = st.progress(0.0)
            st.session_state["rb_df"] = sensing_experiment(e_size, e_dens, sorted(e_rad), e_trials,
                                                           e_plan, seed=0, progress=bar.progress)
            bar.empty()
        if "rb_df" in st.session_state:
            df = st.session_state["rb_df"]
            s = (df.groupby(["radius", "planner"]).agg(
                success_rate=("success", "mean"), overhead_pct=("overhead_pct", "mean"),
                replans=("replans", "mean"), expanded=("expanded", "mean")).round(2)
                .reset_index().rename(columns={"planner": "algo"}))
            lo, hi = s.radius.min(), s.radius.max()
            a = s[s.algo == s.algo.iloc[0]].set_index("radius")["overhead_pct"]
            st.info(f"With radius {lo} the {s.algo.iloc[0]} robot walked on average "
                    f"**{a[lo]:.0f}% farther** than the best path. With radius {hi}: **{a[hi]:.0f}%**.")
            cols = st.columns(3)
            for col, (mcol, label) in zip(cols, [("overhead_pct", "Extra walking (%)"),
                                                  ("replans", "Replans"), ("expanded", "Nodes expanded")]):
                with col:
                    line_chart(s, mcol, label, x="radius")
            st.dataframe(s, hide_index=True, width="stretch")
