"""Experiment runners and summary statistics."""
from __future__ import annotations

import random
from typing import Callable, Iterable

import pandas as pd

from .algorithms import ALGORITHMS, CORE
from .grid import Grid, load_map, load_scen, maze_grid, random_grid, random_problem


def _row(res, **meta) -> dict:
    return {**meta, "algo": res.algorithm, "found": res.found, "steps": res.steps,
            "cost": res.cost, "expanded": res.expanded,
            "max_frontier": res.max_frontier, "time_ms": res.time_ms}


def density_experiment(size=50, densities: Iterable[float] = (0.1, 0.2, 0.3, 0.4),
                       trials=30, algorithms: list[str] | None = None, diagonal=False,
                       seed=0, progress: Callable[[float], None] | None = None) -> pd.DataFrame:
    """Same grid + same start/goal for every algorithm (paired comparison)."""
    algorithms = algorithms or CORE
    densities = list(densities)
    rows, total, done = [], len(densities) * trials, 0
    for d in densities:
        for t in range(trials):
            rng = random.Random(f"{seed}-{d}-{t}")
            grid = random_grid(size, size, d, seed=rng.random())
            if len(grid.free_cells()) < 2:
                continue
            start, goal = random_problem(grid, rng)
            for name in algorithms:
                res = ALGORITHMS[name](grid, start, goal, diagonal=diagonal)
                rows.append(_row(res, density=d, trial=t))
            done += 1
            if progress:
                progress(done / total)
    return pd.DataFrame(rows)


def maze_experiment(sizes=(21, 41, 61), trials=10, algorithms=None, diagonal=False, seed=0):
    algorithms = algorithms or CORE
    rows = []
    for n in sizes:
        for t in range(trials):
            grid = maze_grid(n, n, seed=f"{seed}-{n}-{t}")
            start, goal = (1, 1), (grid.height - 2, grid.width - 2)
            for name in algorithms:
                rows.append(_row(ALGORITHMS[name](grid, start, goal, diagonal=diagonal),
                                 size=n, trial=t))
    return pd.DataFrame(rows)


def scenario_experiment(grid: Grid, scenarios, limit=50, algorithms=None, diagonal=True,
                        spread=False, progress: Callable[[float], None] | None = None) -> pd.DataFrame:
    """Run Moving AI scenarios; compare against the file's optimal length."""
    algorithms = algorithms or CORE
    scenarios = list(scenarios)
    if spread:  # evenly sample across all buckets (short -> long problems)
        scenarios = scenarios[::max(1, len(scenarios) // limit)]
    scenarios = scenarios[:limit]
    rows = []
    for i, sc in enumerate(scenarios):
        for name in algorithms:
            res = ALGORITHMS[name](grid, sc.start, sc.goal, diagonal=diagonal)
            rows.append(_row(res, map=grid.name, density=grid.density, scenario=i,
                             bucket=sc.bucket, reference=sc.optimal))
        if progress:
            progress((i + 1) / len(scenarios))
    return pd.DataFrame(rows)


def summarize(df: pd.DataFrame, by: str | list[str] = "density") -> pd.DataFrame:
    """Per-algorithm means. Cost/gap are computed only on instances where
    the algorithm found a path; gap is relative to the best cost any
    algorithm found on the same instance."""
    by = [by] if isinstance(by, str) else list(by)
    inst = by + ["trial"] if "trial" in df.columns else by + ["scenario"]
    d = df.copy()
    d["best"] = d.groupby(inst)["cost"].transform("min")
    d["gap_pct"] = (d["cost"] / d["best"] - 1.0) * 100
    out = d.groupby(by + ["algo"]).agg(
        success_rate=("found", "mean"),
        avg_cost=("cost", "mean"),
        gap_pct=("gap_pct", "mean"),
        avg_expanded=("expanded", "mean"),
        avg_frontier=("max_frontier", "mean"),
        avg_time_ms=("time_ms", "mean"),
    ).round(3)
    return out.reset_index()
