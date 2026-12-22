"""Command line interface:  python -m pathfinder <command>"""
from __future__ import annotations

import argparse
import random
from pathlib import Path

from .algorithms import ALGORITHMS, CORE
from .benchmark import density_experiment, maze_experiment, scenario_experiment, summarize
from .grid import load_map, load_scen, maze_grid, random_grid, random_problem
from .plots import draw_search, plot_metric

import matplotlib.pyplot as plt

METRICS = {"avg_expanded": "Nodes expanded", "avg_cost": "Path cost",
           "avg_time_ms": "Time (ms)", "success_rate": "Success rate",
           "gap_pct": "Optimality gap (%)"}


def cmd_demo(a):
    grid = random_grid(a.size, a.size, a.density, seed=a.seed)
    start, goal = random_problem(grid, random.Random(a.seed))
    fig, axes = plt.subplots(1, len(CORE), figsize=(5 * len(CORE), 5))
    print(f"{a.size}x{a.size} grid, density {grid.density:.2f}, {start} -> {goal}\n")
    print(f"{'algo':10}{'found':7}{'cost':>8}{'expanded':>10}{'frontier':>10}{'ms':>8}")
    for ax, name in zip(axes, CORE):
        r = ALGORITHMS[name](grid, start, goal, diagonal=a.diagonal, record=True)
        cost = f"{r.cost:.1f}" if r.cost is not None else "-"
        print(f"{name:10}{str(r.found):7}{cost:>8}{r.expanded:>10}{r.max_frontier:>10}{r.time_ms:>8.2f}")
        draw_search(grid, start, goal, r, ax=ax, title=f"{name}: expanded {r.expanded}")
    Path(a.out).mkdir(exist_ok=True)
    fig.tight_layout(); fig.savefig(Path(a.out) / "demo.png", dpi=150)
    print(f"\nSaved {Path(a.out) / 'demo.png'}")


def _save(df, out, stem, by):
    out = Path(out); out.mkdir(exist_ok=True)
    df.to_csv(out / f"{stem}_raw.csv", index=False)
    s = summarize(df, by)
    s.to_csv(out / f"{stem}_summary.csv", index=False)
    print(s.to_string(index=False))
    for m, label in METRICS.items():
        plot_metric(s, m, label, x=by).savefig(out / f"{stem}_{m}.png", dpi=150)
    print(f"\nSaved CSVs and plots to {out}/")


def cmd_density(a):
    dens = [float(x) for x in a.densities.split(",")]
    df = density_experiment(a.size, dens, a.trials, diagonal=a.diagonal, seed=a.seed,
                            algorithms=a.algos.split(","))
    _save(df, a.out, "density", "density")


def cmd_maze(a):
    sizes = [int(x) for x in a.sizes.split(",")]

    df = maze_experiment(sizes, a.trials, diagonal=a.diagonal, seed=a.seed)
    _save(df, a.out, "maze", "size")


def cmd_scen(a):
    grid = load_map(a.map)
    df = scenario_experiment(grid, load_scen(a.scen), a.limit, a.algos.split(","),
                             diagonal=not a.four_connected, spread=a.spread)   
    print(f"Map {grid.name}: {grid.width}x{grid.height}, density {grid.density:.2%}\n")
    out = Path(a.out); out.mkdir(exist_ok=True)
    df.to_csv(out / f"scen_{grid.name}_raw.csv", index=False)
    s = summarize(df, "map")
    s.to_csv(out / f"scen_{grid.name}_summary.csv", index=False)
    print(s.to_string(index=False))


def cmd_sample(a):
    d = Path("data"); d.mkdir(exist_ok=True)
    grid = random_grid(64, 64, 0.25, seed=7)
    rng = random.Random(7)
    (d / "sample.map").write_text(
        f"type octile\nheight {grid.height}\nwidth {grid.width}\nmap\n"
        + "\n".join("".join("@" if v else "." for v in row) for row in grid.blocked) + "\n")
    from .algorithms import astar
    lines, tries = ["version 1"], 0
    while len(lines) < 41 and tries < 1000:
        tries += 1
        s, g = random_problem(grid, rng)
        r = astar(grid, s, g, diagonal=True)
        if r.found:
            lines.append(f"0\tsample.map\t{grid.width}\t{grid.height}\t{s[1]}\t{s[0]}\t{g[1]}\t{g[0]}\t{r.cost:.8f}")
    (d / "sample.scen").write_text("\n".join(lines) + "\n")
    print("Wrote data/sample.map and data/sample.scen (stand-ins; use real Moving AI files for the report)")


def main(argv=None):
    p = argparse.ArgumentParser(prog="pathfinder", description="Grid pathfinding lab")
    sub = p.add_subparsers(dest="cmd", required=True)

    def add(name, fn, **kw):
        sp = sub.add_parser(name, **kw)
        sp.set_defaults(fn=fn)
        sp.add_argument("--out", default="results")
        return sp

    s = add("demo", cmd_demo, help="run all 3 algorithms on one grid and plot")
    s.add_argument("--size", type=int, default=40); s.add_argument("--density", type=float, default=0.25)
    s.add_argument("--seed", type=int, default=1); s.add_argument("--diagonal", action="store_true")

    s = add("density", cmd_density, help="obstacle density experiment")
    s.add_argument("--size", type=int, default=50); s.add_argument("--trials", type=int, default=30)
    s.add_argument("--densities", default="0.1,0.2,0.3,0.4"); s.add_argument("--seed", type=int, default=0)
    s.add_argument("--algos", default=",".join(CORE)); s.add_argument("--diagonal", action="store_true")

    s = add("maze", cmd_maze, help="maze size experiment")
    s.add_argument("--sizes", default="21,41,61"); s.add_argument("--trials", type=int, default=10)
    s.add_argument("--seed", type=int, default=0); s.add_argument("--diagonal", action="store_true")

    s = add("scen", cmd_scen, help="run a Moving AI .map/.scen benchmark")
    s.add_argument("map"); s.add_argument("scen"); s.add_argument("--limit", type=int, default=50)
    s.add_argument("--algos", default=",".join(CORE)); s.add_argument("--four-connected", action="store_true")    
    s.add_argument("--spread", action="store_true", help="sample scenarios across all buckets")

    add("sample", cmd_sample, help="write a small sample .map/.scen into data/")
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
