# import random

# import streamlit as st

# from pathfinder.algorithms import ALGORITHMS, CORE
# from pathfinder.grid import maze_grid, random_grid, random_problem
# from ui.board import search_svg
# from ui.common import ALGO_COLORS, banner, show_svg


# def page_visualizer():
#     banner("Visualizer", "Watch DFS, BFS, A* and friends search the same grid, step by step.")

#     c = st.columns(6)
#     kind = c[0].selectbox("Grid", ["Random", "Maze"])
#     size = c[1].slider("Size", 10, 80, 40)
#     density = c[2].slider("Obstacle density", 0.0, 0.6, 0.25, 0.05, disabled=kind == "Maze")
#     seed = c[3].number_input("Seed", 0, 9999, 1)
#     diagonal = c[4].checkbox("8-directional moves")
#     weight = c[5].slider("A* weight", 1.0, 5.0, 1.0, 0.5)
#     algos = st.multiselect("Algorithms", list(ALGORITHMS), default=CORE)

#     if kind == "Maze":
#         grid = maze_grid(size, size, seed=int(seed))
#         start, goal = (1, 1), (grid.height - 2, grid.width - 2)
#     else:
#         grid = random_grid(size, size, density, seed=int(seed))
#         start, goal = random_problem(grid, random.Random(int(seed)))

#     results = {n: ALGORITHMS[n](grid, start, goal, diagonal=diagonal, record=True,
#                                 **({"weight": weight} if n == "A*" else {})) for n in algos}

#     if results:
#         found = [r for r in results.values() if r.found]
#         best = min((r.cost for r in found), default=None)
#         top = st.columns(4)
#         top[0].metric("Grid", f"{grid.width}x{grid.height}")
#         top[1].metric("Actual obstacle density", f"{grid.density:.1%}")
#         top[2].metric("Success rate", f"{len(found) / len(results):.0%}")
#         ref = results.get("BFS") or results.get("Dijkstra")
#         if "A*" in results and ref and results["A*"].found and ref.found:
#             top[3].metric(f"A* vs {ref.algorithm}",
#                           f"{ref.expanded / max(results['A*'].expanded, 1):.1f}x fewer nodes")
#         else:
#             top[3].metric("Best path cost", "-" if best is None else f"{best:.1f}")

#         max_steps = max(r.expanded for r in results.values())
#         progress = st.slider("Search progress (replay)", 0, max_steps, max_steps)

#         st.button("Play animation", icon=":material/play_arrow:", type="primary",
#                   on_click=lambda: st.session_state.update(viz_run=st.session_state.get("viz_run", 0) + 1))

#         cols = st.columns(len(results))
#         for col, (name, r) in zip(cols, results.items()):
#             with col, st.container(key=f"panel_viz_{list(results).index(name)}"):
#                 st.markdown(f"**{r.algorithm}**")
#                 show_svg(search_svg(grid, start, goal, r, ALGO_COLORS.get(name, "#ff6a1a"), progress,
#                                     st.session_state.get("viz_run", 0)), f"{name} search")
#                 st.progress(min(r.expanded / max(max_steps, 1), 1.0), text="search effort")
#                 if not r.found:
#                     st.error("No path found")
#                     continue
#                 gap = (r.cost / best - 1) * 100 if best else 0
#                 st.metric("Nodes expanded", r.expanded)
#                 st.metric("Path cost", f"{r.cost:.1f}",
#                           delta=f"+{gap:.0f}% vs best" if gap > 0.05 else "optimal",
#                           delta_color="inverse" if gap > 0.05 else "normal")
#                 st.caption(f"frontier {r.max_frontier}  |  {r.time_ms:.2f} ms")
# new

import random

import streamlit as st

from pathfinder.algorithms import ALGORITHMS, CORE
from pathfinder.grid import add_mud, maze_grid, random_grid, random_problem
from ui.board import search_svg
from ui.common import ALGO_COLORS, banner, show_svg


def page_visualizer():
    banner("Visualizer", "Watch DFS, BFS, A* and friends search the same grid, step by step.")

    c = st.columns(6)
    kind = c[0].selectbox("Grid", ["Random", "Maze"])
    size = c[1].slider("Size", 10, 80, 40)
    density = c[2].slider("Obstacle density", 0.0, 0.6, 0.25, 0.05, disabled=kind == "Maze")
    seed = c[3].number_input("Seed", 0, 9999, 1)
    diagonal = c[4].checkbox("8-directional moves")
    weight = c[5].slider("A* weight", 1.0, 5.0, 1.0, 0.5)
    algos = st.multiselect("Algorithms", list(ALGORITHMS), default=CORE)
    mud = st.slider("Mud (brown cells cost 5x)", 0.0, 0.6, 0.0, 0.05)

    if kind == "Maze":
        grid = maze_grid(size, size, seed=int(seed))
        start, goal = (1, 1), (grid.height - 2, grid.width - 2)
    else:
        grid = random_grid(size, size, density, seed=int(seed))
        start, goal = random_problem(grid, random.Random(int(seed)))

    if mud:
        add_mud(grid, mud, seed=int(seed))

    results = {n: ALGORITHMS[n](grid, start, goal, diagonal=diagonal, record=True,
                                **({"weight": weight} if n == "A*" else {})) for n in algos}

    if results:
        found = [r for r in results.values() if r.found]
        best = min((r.cost for r in found), default=None)
        top = st.columns(4)
        top[0].metric("Grid", f"{grid.width}x{grid.height}")
        top[1].metric("Actual obstacle density", f"{grid.density:.1%}")
        top[2].metric("Success rate", f"{len(found) / len(results):.0%}")
        ref = results.get("BFS") or results.get("Dijkstra")
        if "A*" in results and ref and results["A*"].found and ref.found:
            top[3].metric(f"A* vs {ref.algorithm}",
                          f"{ref.expanded / max(results['A*'].expanded, 1):.1f}x fewer nodes")
        else:
            top[3].metric("Best path cost", "-" if best is None else f"{best:.1f}")

        max_steps = max(r.expanded for r in results.values())
        progress = st.slider("Search progress (replay)", 0, max_steps, max_steps)

        st.button("Play animation", icon=":material/play_arrow:", type="primary",
                  on_click=lambda: st.session_state.update(viz_run=st.session_state.get("viz_run", 0) + 1))

        cols = st.columns(len(results))
        for col, (name, r) in zip(cols, results.items()):
            with col, st.container(key=f"panel_viz_{list(results).index(name)}"):
                st.markdown(f"**{r.algorithm}**")
                show_svg(search_svg(grid, start, goal, r, ALGO_COLORS.get(name, "#ff6a1a"), progress,
                                    st.session_state.get("viz_run", 0)), f"{name} search")
                st.progress(min(r.expanded / max(max_steps, 1), 1.0), text="search effort")
                if not r.found:
                    st.error("No path found")
                    continue
                gap = (r.cost / best - 1) * 100 if best else 0
                st.metric("Nodes expanded", r.expanded)
                st.metric("Path cost", f"{r.cost:.1f}",
                          delta=f"+{gap:.0f}% vs best" if gap > 0.05 else "optimal",
                          delta_color="inverse" if gap > 0.05 else "normal")
                st.caption(f"frontier {r.max_frontier}  |  {r.time_ms:.2f} ms")
