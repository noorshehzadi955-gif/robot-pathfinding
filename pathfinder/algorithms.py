# """DFS, BFS, Dijkstra, A*, Weighted A* and Greedy best-first on a Grid."""
# from __future__ import annotations

# import heapq
# import math
# from collections import deque
# from dataclasses import dataclass, field
# from time import perf_counter
# from typing import Callable

# from .grid import Cell, Grid


# @dataclass
# class SearchResult:
#     algorithm: str
#     found: bool
#     path: list[Cell] | None
#     cost: float | None
#     expanded: int
#     max_frontier: int
#     time_ms: float
#     explored: list[Cell] = field(default_factory=list)  # expansion order

#     @property
#     def steps(self) -> int | None:
#         return len(self.path) - 1 if self.path else None


# # ---------------------------------------------------------------- heuristics
# def manhattan(a: Cell, b: Cell) -> float:
#     return abs(a[0] - b[0]) + abs(a[1] - b[1])


# def octile(a: Cell, b: Cell) -> float:
#     dx, dy = abs(a[0] - b[0]), abs(a[1] - b[1])
#     return (dx + dy) + (math.sqrt(2) - 2) * min(dx, dy)


# def euclidean(a: Cell, b: Cell) -> float:
#     return math.hypot(a[0] - b[0], a[1] - b[1])


# HEURISTICS = {"manhattan": manhattan, "octile": octile, "euclidean": euclidean}


# # ---------------------------------------------------------------- helpers
# def _reconstruct(parent: dict, goal: Cell) -> list[Cell]:
#     path, node = [], goal
#     while node is not None:
#         path.append(node)
#         node = parent[node]
#     return path[::-1]


# def path_cost(path: list[Cell]) -> float:
#     return sum(math.hypot(a[0] - b[0], a[1] - b[1]) for a, b in zip(path, path[1:]))


# def _check(grid: Grid, start: Cell, goal: Cell) -> None:
#     for name, cell in (("start", start), ("goal", goal)):
#         if not grid.is_free(cell):
#             raise ValueError(f"{name} {cell} is blocked or out of bounds")


# def _result(name, parent, goal, found, expanded, maxf, t0, explored):
#     path = _reconstruct(parent, goal) if found else None
#     return SearchResult(name, found, path, path_cost(path) if path else None,
#                         expanded, maxf, (perf_counter() - t0) * 1000, explored)


# # ---------------------------------------------------------------- uninformed
# def dfs(grid: Grid, start: Cell, goal: Cell, diagonal=False, record=False, **_) -> SearchResult:
#     _check(grid, start, goal)
#     t0 = perf_counter()
#     stack, parent = [start], {start: None}
#     expanded, maxf, explored = 0, 1, []
#     while stack:
#         cur = stack.pop()
#         expanded += 1
#         if record:
#             explored.append(cur)
#         if cur == goal:
#             return _result("DFS", parent, goal, True, expanded, maxf, t0, explored)
#         for nxt, _c in grid.neighbors(cur, diagonal):
#             if nxt not in parent:
#                 parent[nxt] = cur
#                 stack.append(nxt)
#         maxf = max(maxf, len(stack))
#     return _result("DFS", parent, goal, False, expanded, maxf, t0, explored)


# def bfs(grid: Grid, start: Cell, goal: Cell, diagonal=False, record=False, **_) -> SearchResult:
#     _check(grid, start, goal)
#     t0 = perf_counter()
#     queue, parent = deque([start]), {start: None}
#     expanded, maxf, explored = 0, 1, []
#     while queue:
#         cur = queue.popleft()
#         expanded += 1
#         if record:
#             explored.append(cur)
#         if cur == goal:
#             return _result("BFS", parent, goal, True, expanded, maxf, t0, explored)
#         for nxt, _c in grid.neighbors(cur, diagonal):
#             if nxt not in parent:
#                 parent[nxt] = cur
#                 queue.append(nxt)
#         maxf = max(maxf, len(queue))
#     return _result("BFS", parent, goal, False, expanded, maxf, t0, explored)


# # ---------------------------------------------------------------- best-first family
# def _best_first(name, grid, start, goal, diagonal, record, h, weight, use_g) -> SearchResult:
#     _check(grid, start, goal)
#     t0 = perf_counter()
#     g, parent = {start: 0.0}, {start: None}
#     counter = 0
#     heap = [(weight * h(start, goal), counter, start)]
#     closed: set[Cell] = set()
#     expanded, maxf, explored = 0, 1, []
#     while heap:
#         _, _, cur = heapq.heappop(heap)
#         if cur in closed:
#             continue  # stale entry
#         closed.add(cur)
#         expanded += 1
#         if record:
#             explored.append(cur)
#         if cur == goal:
#             return _result(name, parent, goal, True, expanded, maxf, t0, explored)
#         for nxt, step in grid.neighbors(cur, diagonal):
#             if nxt in closed:
#                 continue
#             ng = g[cur] + step
#             if nxt not in g or (use_g and ng < g[nxt]):
#                 g[nxt] = ng
#                 parent[nxt] = cur
#                 counter += 1
#                 f = (ng if use_g else 0.0) + weight * h(nxt, goal)
#                 heapq.heappush(heap, (f, counter, nxt))
#         maxf = max(maxf, len(heap))
#     return _result(name, parent, goal, False, expanded, maxf, t0, explored)


# def _default_h(diagonal: bool, heuristic: str | None):
#     return HEURISTICS[heuristic or ("octile" if diagonal else "manhattan")]


# def dijkstra(grid, start, goal, diagonal=False, record=False, **_):
#     return _best_first("Dijkstra", grid, start, goal, diagonal, record,
#                        lambda a, b: 0.0, 1.0, True)


# def astar(grid, start, goal, diagonal=False, record=False, heuristic=None, weight=1.0, **_):
#     name = "A*" if weight == 1.0 else f"WA*({weight:g})"
#     return _best_first(name, grid, start, goal, diagonal, record,
#                        _default_h(diagonal, heuristic), weight, True)


# def greedy(grid, start, goal, diagonal=False, record=False, heuristic=None, **_):
#     return _best_first("Greedy", grid, start, goal, diagonal, record,
#                        _default_h(diagonal, heuristic), 1.0, False)


# ALGORITHMS: dict[str, Callable[..., SearchResult]] = {
#     "DFS": dfs, "BFS": bfs, "Dijkstra": dijkstra, "A*": astar, "Greedy": greedy,
# }
# CORE = ["DFS", "BFS", "A*"]
# new

"""DFS, BFS, Dijkstra, A*, Weighted A* and Greedy best-first on a Grid."""
from __future__ import annotations

import heapq
import math
from collections import deque
from dataclasses import dataclass, field
from time import perf_counter
from typing import Callable

from .grid import Cell, Grid


@dataclass
class SearchResult:
    algorithm: str
    found: bool
    path: list[Cell] | None
    cost: float | None
    expanded: int
    max_frontier: int
    time_ms: float
    explored: list[Cell] = field(default_factory=list)  # expansion order

    @property
    def steps(self) -> int | None:
        return len(self.path) - 1 if self.path else None


# ---------------------------------------------------------------- heuristics
def manhattan(a: Cell, b: Cell) -> float:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def octile(a: Cell, b: Cell) -> float:
    dx, dy = abs(a[0] - b[0]), abs(a[1] - b[1])
    return (dx + dy) + (math.sqrt(2) - 2) * min(dx, dy)


def euclidean(a: Cell, b: Cell) -> float:
    return math.hypot(a[0] - b[0], a[1] - b[1])


HEURISTICS = {"manhattan": manhattan, "octile": octile, "euclidean": euclidean}


# ---------------------------------------------------------------- helpers
def _reconstruct(parent: dict, goal: Cell) -> list[Cell]:
    path, node = [], goal
    while node is not None:
        path.append(node)
        node = parent[node]
    return path[::-1]


def path_cost(path: list[Cell], mud: dict | None = None) -> float:
    mud = mud or {}
    return sum(math.hypot(a[0] - b[0], a[1] - b[1]) * mud.get(b, 1.0) for a, b in zip(path, path[1:]))


def _check(grid: Grid, start: Cell, goal: Cell) -> None:
    for name, cell in (("start", start), ("goal", goal)):
        if not grid.is_free(cell):
            raise ValueError(f"{name} {cell} is blocked or out of bounds")


def _result(name, grid, parent, goal, found, expanded, maxf, t0, explored):
    path = _reconstruct(parent, goal) if found else None
    return SearchResult(name, found, path, path_cost(path, grid.mud) if path else None,
                        expanded, maxf, (perf_counter() - t0) * 1000, explored)


# ---------------------------------------------------------------- uninformed
def dfs(grid: Grid, start: Cell, goal: Cell, diagonal=False, record=False, **_) -> SearchResult:
    _check(grid, start, goal)
    t0 = perf_counter()
    stack, parent = [start], {start: None}
    expanded, maxf, explored = 0, 1, []
    while stack:
        cur = stack.pop()
        expanded += 1
        if record:
            explored.append(cur)
        if cur == goal:
            return _result("DFS", grid, parent, goal, True, expanded, maxf, t0, explored)
        for nxt, _c in grid.neighbors(cur, diagonal):
            if nxt not in parent:
                parent[nxt] = cur
                stack.append(nxt)
        maxf = max(maxf, len(stack))
    return _result("DFS", grid, parent, goal, False, expanded, maxf, t0, explored)


def bfs(grid: Grid, start: Cell, goal: Cell, diagonal=False, record=False, **_) -> SearchResult:
    _check(grid, start, goal)
    t0 = perf_counter()
    queue, parent = deque([start]), {start: None}
    expanded, maxf, explored = 0, 1, []
    while queue:
        cur = queue.popleft()
        expanded += 1
        if record:
            explored.append(cur)
        if cur == goal:
            return _result("BFS", grid, parent, goal, True, expanded, maxf, t0, explored)
        for nxt, _c in grid.neighbors(cur, diagonal):
            if nxt not in parent:
                parent[nxt] = cur
                queue.append(nxt)
        maxf = max(maxf, len(queue))
    return _result("BFS", grid, parent, goal, False, expanded, maxf, t0, explored)


# ---------------------------------------------------------------- best-first family
def _best_first(name, grid, start, goal, diagonal, record, h, weight, use_g) -> SearchResult:
    _check(grid, start, goal)
    t0 = perf_counter()
    g, parent = {start: 0.0}, {start: None}
    counter = 0
    heap = [(weight * h(start, goal), counter, start)]
    closed: set[Cell] = set()
    expanded, maxf, explored = 0, 1, []
    while heap:
        _, _, cur = heapq.heappop(heap)
        if cur in closed:
            continue  # stale entry
        closed.add(cur)
        expanded += 1
        if record:
            explored.append(cur)
        if cur == goal:
            return _result(name, grid, parent, goal, True, expanded, maxf, t0, explored)
        for nxt, step in grid.neighbors(cur, diagonal):
            if nxt in closed:
                continue
            ng = g[cur] + step
            if nxt not in g or (use_g and ng < g[nxt]):
                g[nxt] = ng
                parent[nxt] = cur
                counter += 1
                f = (ng if use_g else 0.0) + weight * h(nxt, goal)
                heapq.heappush(heap, (f, counter, nxt))
        maxf = max(maxf, len(heap))
    return _result(name, grid, parent, goal, False, expanded, maxf, t0, explored)


def _default_h(diagonal: bool, heuristic: str | None):
    return HEURISTICS[heuristic or ("octile" if diagonal else "manhattan")]


def dijkstra(grid, start, goal, diagonal=False, record=False, **_):
    return _best_first("Dijkstra", grid, start, goal, diagonal, record,
                       lambda a, b: 0.0, 1.0, True)


def astar(grid, start, goal, diagonal=False, record=False, heuristic=None, weight=1.0, **_):
    name = "A*" if weight == 1.0 else f"WA*({weight:g})"
    return _best_first(name, grid, start, goal, diagonal, record,
                       _default_h(diagonal, heuristic), weight, True)


def greedy(grid, start, goal, diagonal=False, record=False, heuristic=None, **_):
    return _best_first("Greedy", grid, start, goal, diagonal, record,
                       _default_h(diagonal, heuristic), 1.0, False)


ALGORITHMS: dict[str, Callable[..., SearchResult]] = {
    "DFS": dfs, "BFS": bfs, "Dijkstra": dijkstra, "A*": astar, "Greedy": greedy,
}
CORE = ["DFS", "BFS", "A*"]
