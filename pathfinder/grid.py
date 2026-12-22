# """Grid model, Moving AI map/scenario I/O, and grid generators."""
# from __future__ import annotations

# import math
# import random
# from dataclasses import dataclass
# from pathlib import Path
# from typing import Iterator

# Cell = tuple[int, int]  # (row, col)
# SQRT2 = math.sqrt(2)
# ORTHO = ((-1, 0), (1, 0), (0, -1), (0, 1))
# DIAG = ((-1, -1), (-1, 1), (1, -1), (1, 1))


# class Grid:
#     """2D occupancy grid. blocked[r][c] is True for an obstacle."""

#     def __init__(self, blocked, name: str = "grid"):
#         self.blocked = [[bool(v) for v in row] for row in blocked]
#         self.height = len(self.blocked)
#         self.width = len(self.blocked[0]) if self.height else 0
#         self.name = name

#     @property
#     def density(self) -> float:
#         total = self.height * self.width
#         return sum(map(sum, self.blocked)) / total if total else 0.0

#     def in_bounds(self, cell: Cell) -> bool:
#         return 0 <= cell[0] < self.height and 0 <= cell[1] < self.width

#     def is_free(self, cell: Cell) -> bool:
#         return self.in_bounds(cell) and not self.blocked[cell[0]][cell[1]]

#     def free_cells(self) -> list[Cell]:
#         return [(r, c) for r in range(self.height) for c in range(self.width)
#                 if not self.blocked[r][c]]

#     def neighbors(self, cell: Cell, diagonal: bool = False) -> Iterator[tuple[Cell, float]]:
#         """Yield (neighbor, step_cost). Diagonal moves never cut corners."""
#         r, c = cell
#         b, h, w = self.blocked, self.height, self.width
#         for dr, dc in ORTHO:
#             nr, nc = r + dr, c + dc
#             if 0 <= nr < h and 0 <= nc < w and not b[nr][nc]:
#                 yield (nr, nc), 1.0
#         if diagonal:
#             for dr, dc in DIAG:
#                 nr, nc = r + dr, c + dc
#                 if (0 <= nr < h and 0 <= nc < w and not b[nr][nc]
#                         and not b[r + dr][c] and not b[r][c + dc]):
#                     yield (nr, nc), SQRT2

#     def to_ascii(self, path=None, start: Cell | None = None, goal: Cell | None = None) -> str:
#         on_path = set(path or [])
#         lines = []
#         for r in range(self.height):
#             row = []
#             for c in range(self.width):
#                 if (r, c) == start:
#                     row.append("S")
#                 elif (r, c) == goal:
#                     row.append("G")
#                 elif self.blocked[r][c]:
#                     row.append("#")
#                 elif (r, c) in on_path:
#                     row.append("*")
#                 else:
#                     row.append(".")
#             lines.append("".join(row))
#         return "\n".join(lines)


# # ---------------------------------------------------------------- I/O
# def parse_map(text: str, name: str = "map", free_chars: str = ".G") -> Grid:
#     """Parse the Moving AI .map format (x = column, y = row)."""
#     lines = text.splitlines()
#     height = int(lines[1].split()[1])
#     width = int(lines[2].split()[1])
#     rows = lines[4:4 + height]
#     blocked = [[ch not in free_chars for ch in row[:width]] for row in rows]
#     return Grid(blocked, name=name)


# def load_map(path, free_chars: str = ".G") -> Grid:
#     p = Path(path)
#     return parse_map(p.read_text(), name=p.stem, free_chars=free_chars)


# @dataclass(frozen=True)
# class Scenario:
#     bucket: int
#     start: Cell
#     goal: Cell
#     optimal: float  # optimal length for 8-connected moves (diag cost sqrt2)


# def parse_scen(text: str) -> list[Scenario]:
#     out = []
#     for line in text.splitlines()[1:]:
#         p = line.split()
#         if len(p) < 9:
#             continue
#         out.append(Scenario(int(p[0]), (int(p[5]), int(p[4])), (int(p[7]), int(p[6])), float(p[8])))
#     return out


# def load_scen(path) -> list[Scenario]:
#     return parse_scen(Path(path).read_text())


# # ---------------------------------------------------------------- generators
# def random_grid(height: int, width: int, density: float, seed=None) -> Grid:
#     rng = random.Random(seed)
#     cells = [[rng.random() < density for _ in range(width)] for _ in range(height)]
#     return Grid(cells, name=f"random_{density:.2f}")


# def maze_grid(height: int, width: int, seed=None) -> Grid:
#     """Perfect maze (recursive backtracker). Dimensions are rounded up to odd."""
#     rng = random.Random(seed)
#     h = height if height % 2 else height + 1
#     w = width if width % 2 else width + 1
#     blocked = [[True] * w for _ in range(h)]
#     blocked[1][1] = False
#     stack = [(1, 1)]
#     while stack:
#         r, c = stack[-1]
#         opts = [(r + 2 * dr, c + 2 * dc, dr, dc) for dr, dc in ORTHO
#                 if 0 < r + 2 * dr < h - 1 and 0 < c + 2 * dc < w - 1
#                 and blocked[r + 2 * dr][c + 2 * dc]]
#         if not opts:
#             stack.pop()
#             continue
#         nr, nc, dr, dc = rng.choice(opts)
#         blocked[r + dr][c + dc] = False
#         blocked[nr][nc] = False
#         stack.append((nr, nc))
#     return Grid(blocked, name="maze")


# def random_problem(grid: Grid, rng: random.Random) -> tuple[Cell, Cell]:
#     free = grid.free_cells()
#     if len(free) < 2:
#         raise ValueError("grid has fewer than two free cells")
#     start, goal = rng.sample(free, 2)
#     return start, goal
# new
"""Grid model, Moving AI map/scenario I/O, and grid generators."""
from __future__ import annotations

import math
import random
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator

Cell = tuple[int, int]  # (row, col)
SQRT2 = math.sqrt(2)
ORTHO = ((-1, 0), (1, 0), (0, -1), (0, 1))
DIAG = ((-1, -1), (-1, 1), (1, -1), (1, 1))


class Grid:
    """2D occupancy grid. blocked[r][c] is True for an obstacle."""

    def __init__(self, blocked, name: str = "grid"):
        self.blocked = [[bool(v) for v in row] for row in blocked]
        self.height = len(self.blocked)
        self.width = len(self.blocked[0]) if self.height else 0
        self.name = name
        self.mud: dict[Cell, float] = {}  # cell -> cost of stepping into it (default 1)

    @property
    def density(self) -> float:
        total = self.height * self.width
        return sum(map(sum, self.blocked)) / total if total else 0.0

    def in_bounds(self, cell: Cell) -> bool:
        return 0 <= cell[0] < self.height and 0 <= cell[1] < self.width

    def is_free(self, cell: Cell) -> bool:
        return self.in_bounds(cell) and not self.blocked[cell[0]][cell[1]]

    def free_cells(self) -> list[Cell]:
        return [(r, c) for r in range(self.height) for c in range(self.width)
                if not self.blocked[r][c]]

    def neighbors(self, cell: Cell, diagonal: bool = False) -> Iterator[tuple[Cell, float]]:
        """Yield (neighbor, step_cost). Diagonal moves never cut corners."""
        r, c = cell
        b, h, w = self.blocked, self.height, self.width
        for dr, dc in ORTHO:
            nr, nc = r + dr, c + dc
            if 0 <= nr < h and 0 <= nc < w and not b[nr][nc]:
                yield (nr, nc), self.mud.get((nr, nc), 1.0)
        if diagonal:
            for dr, dc in DIAG:
                nr, nc = r + dr, c + dc
                if (0 <= nr < h and 0 <= nc < w and not b[nr][nc]
                        and not b[r + dr][c] and not b[r][c + dc]):
                    yield (nr, nc), SQRT2 * self.mud.get((nr, nc), 1.0)

    def to_ascii(self, path=None, start: Cell | None = None, goal: Cell | None = None) -> str:
        on_path = set(path or [])
        lines = []
        for r in range(self.height):
            row = []
            for c in range(self.width):
                if (r, c) == start:
                    row.append("S")
                elif (r, c) == goal:
                    row.append("G")
                elif self.blocked[r][c]:
                    row.append("#")
                elif (r, c) in on_path:
                    row.append("*")
                else:
                    row.append(".")
            lines.append("".join(row))
        return "\n".join(lines)


# ---------------------------------------------------------------- I/O
def parse_map(text: str, name: str = "map", free_chars: str = ".G") -> Grid:
    """Parse the Moving AI .map format (x = column, y = row)."""
    lines = text.splitlines()
    height = int(lines[1].split()[1])
    width = int(lines[2].split()[1])
    rows = lines[4:4 + height]
    blocked = [[ch not in free_chars for ch in row[:width]] for row in rows]
    return Grid(blocked, name=name)


def load_map(path, free_chars: str = ".G") -> Grid:
    p = Path(path)
    return parse_map(p.read_text(), name=p.stem, free_chars=free_chars)


@dataclass(frozen=True)
class Scenario:
    bucket: int
    start: Cell
    goal: Cell
    optimal: float  # optimal length for 8-connected moves (diag cost sqrt2)


def parse_scen(text: str) -> list[Scenario]:
    out = []
    for line in text.splitlines()[1:]:
        p = line.split()
        if len(p) < 9:
            continue
        out.append(Scenario(int(p[0]), (int(p[5]), int(p[4])), (int(p[7]), int(p[6])), float(p[8])))
    return out


def load_scen(path) -> list[Scenario]:
    return parse_scen(Path(path).read_text())


# ---------------------------------------------------------------- generators
def random_grid(height: int, width: int, density: float, seed=None) -> Grid:
    rng = random.Random(seed)
    cells = [[rng.random() < density for _ in range(width)] for _ in range(height)]
    return Grid(cells, name=f"random_{density:.2f}")


def maze_grid(height: int, width: int, seed=None) -> Grid:
    """Perfect maze (recursive backtracker). Dimensions are rounded up to odd."""
    rng = random.Random(seed)
    h = height if height % 2 else height + 1
    w = width if width % 2 else width + 1
    blocked = [[True] * w for _ in range(h)]
    blocked[1][1] = False
    stack = [(1, 1)]
    while stack:
        r, c = stack[-1]
        opts = [(r + 2 * dr, c + 2 * dc, dr, dc) for dr, dc in ORTHO
                if 0 < r + 2 * dr < h - 1 and 0 < c + 2 * dc < w - 1
                and blocked[r + 2 * dr][c + 2 * dc]]
        if not opts:
            stack.pop()
            continue
        nr, nc, dr, dc = rng.choice(opts)
        blocked[r + dr][c + dc] = False
        blocked[nr][nc] = False
        stack.append((nr, nc))
    return Grid(blocked, name="maze")


def add_mud(grid: Grid, density: float, cost: float = 5.0, seed=None) -> Grid:
    """Turn some free cells into mud: passable, but more expensive."""
    rng = random.Random(f"mud-{seed}")
    grid.mud = {cell: cost for cell in grid.free_cells() if rng.random() < density}
    return grid


def random_problem(grid: Grid, rng: random.Random) -> tuple[Cell, Cell]:
    free = grid.free_cells()
    if len(free) < 2:
        raise ValueError("grid has fewer than two free cells")
    start, goal = rng.sample(free, 2)
    return start, goal
