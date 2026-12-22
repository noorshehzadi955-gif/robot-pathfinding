"""Matplotlib visualizations."""
from __future__ import annotations

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import ListedColormap

_CMAP = ListedColormap(["#ffffff", "#2b2d42", "#a8dadc"])  # free, wall, explored
COLORS = {"DFS": "#e76f51", "BFS": "#2a9d8f", "A*": "#264653", "Dijkstra": "#8d99ae",
          "Greedy": "#e9c46a"}


def draw_search(grid, start, goal, result=None, ax=None, upto: int | None = None, title=None):
    """Draw grid, explored cells (first `upto` expansions) and the final path."""
    if ax is None:
        _, ax = plt.subplots(figsize=(5, 5))
    img = np.array(grid.blocked, dtype=int)
    if result is not None and result.explored:
        shown = result.explored if upto is None else result.explored[:upto]
        for r, c in shown:
            img[r, c] = 2
    ax.imshow(img, cmap=_CMAP, vmin=0, vmax=2, interpolation="nearest")
    if result is not None and result.path and (upto is None or upto >= len(result.explored)):
        ys, xs = zip(*result.path)
        ax.plot(xs, ys, color=COLORS.get(result.algorithm, "#d62828"), lw=2)
    ax.scatter(start[1], start[0], c="#2ecc71", s=70, zorder=3, edgecolors="k")
    ax.scatter(goal[1], goal[0], c="#e63946", s=70, zorder=3, edgecolors="k", marker="*")
    ax.set_xticks([]); ax.set_yticks([])
    if title:
        ax.set_title(title, fontsize=10)
    return ax


def plot_metric(summary, metric: str, ylabel: str | None = None, x: str = "density"):
    fig, ax = plt.subplots(figsize=(6, 4))
    for name, sub in summary.groupby("algo"):
        ax.plot(sub[x], sub[metric], marker="o", label=name, color=COLORS.get(name))
    ax.set_xlabel(x.replace("_", " ")); ax.set_ylabel(ylabel or metric)
    ax.grid(alpha=0.3); ax.legend()
    fig.tight_layout()
    return fig
