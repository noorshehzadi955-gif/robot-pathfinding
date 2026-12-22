"""A robot with limited sensing: sense, plan on what it knows, move, replan.

The robot does not know the map. It starts with every unseen cell assumed free
(the "free-space assumption"), plans a path with a chosen search algorithm,
walks it, and whenever its sensor reveals a wall on the planned route it
replans from where it stands.
"""
from __future__ import annotations

import random
from dataclasses import dataclass, field
from time import perf_counter

import pandas as pd

from .algorithms import ALGORITHMS, astar
from .grid import Cell, Grid, random_grid, random_problem


@dataclass
class RobotRun:
    success: bool
    trajectory: list[Cell]
    plans: list[tuple[int, list[Cell] | None]]  # (trajectory index, path planned there)
    replans: int
    expanded: int                # nodes expanded over ALL planning calls
    optimal: int | None          # steps with full knowledge of the map
    seen_order: list[Cell]       # every cell the sensor has revealed, in order
    seen_counts: list[int]       # how many cells were revealed at each trajectory index
    radius: int
    planner: str
    time_ms: float = 0.0

    @property
    def steps(self) -> int:
        return len(self.trajectory) - 1

    @property
    def overhead_pct(self) -> float | None:
        if self.success and self.optimal:
            return (self.steps / self.optimal - 1) * 100
        return None


def run_robot(grid: Grid, start: Cell, goal: Cell, radius: int = 2,
              planner: str = "A*", max_steps: int | None = None) -> RobotRun:
    """Simulate the robot. Sensing window is a square of side 2*radius+1."""
    if not (grid.is_free(start) and grid.is_free(goal)):
        raise ValueError("start or goal is blocked or out of bounds")
    t0 = perf_counter()
    h, w = grid.height, grid.width
    belief = Grid([[False] * w for _ in range(h)])  # what the robot knows is blocked
    seen: set[Cell] = set()
    seen_order: list[Cell] = []

    def sense(cell: Cell) -> None:
        r0, c0 = cell
        for r in range(max(0, r0 - radius), min(h, r0 + radius + 1)):
            for c in range(max(0, c0 - radius), min(w, c0 + radius + 1)):
                if (r, c) not in seen:
                    seen.add((r, c))
                    seen_order.append((r, c))
                    if grid.blocked[r][c]:
                        belief.blocked[r][c] = True

    plan_fn = ALGORITHMS[planner]
    expanded = 0

    def plan(pos: Cell):
        nonlocal expanded
        res = plan_fn(belief, pos, goal, diagonal=False)
        expanded += res.expanded
        return res.path

    pos, traj = start, [start]
    sense(pos)
    seen_counts = [len(seen_order)]
    path = plan(pos)
    plans = [(0, path)]
    replans, idx = 0, 0
    limit = max_steps or 20 * h * w
    while path and pos != goal and len(traj) < limit:
        idx += 1
        pos = path[idx]
        traj.append(pos)
        sense(pos)
        seen_counts.append(len(seen_order))
        if pos == goal:
            break
        if any(belief.blocked[r][c] for r, c in path[idx + 1:]):
            replans += 1
            path = plan(pos)
            plans.append((len(traj) - 1, path))
            idx = 0

    opt = astar(grid, start, goal)
    return RobotRun(pos == goal, traj, plans, replans, expanded,
                    opt.steps if opt.found else None, seen_order, seen_counts,
                    radius, planner, (perf_counter() - t0) * 1000)


def sensing_experiment(size=30, density=0.25, radii=(1, 2, 3, 5), trials=20,
                       planners=("A*", "BFS"), seed=0, progress=None) -> pd.DataFrame:
    """Same solvable grids for every radius and planner (paired comparison)."""
    rows = []
    for t in range(trials):
        rng = random.Random(f"{seed}-{density}-{t}")
        grid = random_grid(size, size, density, seed=rng.random())
        if len(grid.free_cells()) < 2:
            continue
        start, goal = random_problem(grid, rng)
        if not astar(grid, start, goal).found:
            continue
        for r in radii:
            for p in planners:
                run = run_robot(grid, start, goal, r, p)
                rows.append({"trial": t, "radius": r, "planner": p, "success": run.success,
                             "steps": run.steps, "optimal": run.optimal,
                             "overhead_pct": run.overhead_pct, "replans": run.replans,
                             "expanded": run.expanded})
        if progress:
            progress((t + 1) / trials)
    return pd.DataFrame(rows)
