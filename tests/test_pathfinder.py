import math, random
import pytest
from pathfinder import ALGORITHMS, Grid, astar, bfs, dfs, dijkstra, parse_map, parse_scen, maze_grid, random_grid
from pathfinder.benchmark import density_experiment, summarize

OPEN = Grid([[False] * 5 for _ in range(5)])
WALLED = Grid([[False, False, True, False, False]] * 5)  # column 2 fully blocked


def valid(grid, path, diagonal=False):
    for a, b in zip(path, path[1:]):
        assert grid.is_free(b)
        assert max(abs(a[0] - b[0]), abs(a[1] - b[1])) == 1
        if not diagonal:
            assert abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1


@pytest.mark.parametrize("name", list(ALGORITHMS))
def test_finds_valid_path(name):
    r = ALGORITHMS[name](OPEN, (0, 0), (4, 4))
    assert r.found and r.path[0] == (0, 0) and r.path[-1] == (4, 4)
    valid(OPEN, r.path)


@pytest.mark.parametrize("name", list(ALGORITHMS))
def test_unreachable(name):
    r = ALGORITHMS[name](WALLED, (0, 0), (0, 4))
    assert not r.found and r.path is None


def test_blocked_start_raises():
    with pytest.raises(ValueError):
        bfs(WALLED, (0, 2), (0, 0))


@pytest.mark.parametrize("diag", [False, True])
def test_optimal_algorithms_agree(diag):
    for seed in range(25):
        rng = random.Random(seed)
        g = random_grid(25, 25, 0.25, seed=seed)
        free = g.free_cells()
        s, t = rng.sample(free, 2)
        d, a = dijkstra(g, s, t, diagonal=diag), astar(g, s, t, diagonal=diag)
        assert d.found == a.found
        if d.found:
            assert math.isclose(d.cost, a.cost)
            assert a.expanded <= d.expanded
        if not diag:
            b = bfs(g, s, t)
            assert b.found == d.found
            if d.found:
                assert math.isclose(b.cost, d.cost)
                assert dfs(g, s, t).cost >= d.cost


def test_diagonal_cost_and_no_corner_cutting():
    assert math.isclose(astar(OPEN, (0, 0), (4, 4), diagonal=True).cost, 4 * math.sqrt(2))
    g = Grid([[False, True], [True, False]])
    assert not astar(g, (0, 0), (1, 1), diagonal=True).found


def test_weighted_astar_bounded_suboptimality():
    g = random_grid(30, 30, 0.2, seed=3)
    s, t = g.free_cells()[0], g.free_cells()[-1]
    opt = astar(g, s, t)
    w = astar(g, s, t, weight=2.0)
    if opt.found:
        assert opt.cost <= w.cost <= 2.0 * opt.cost + 1e-9
        assert w.expanded <= opt.expanded


def test_parsers():
    g = parse_map("type octile\nheight 2\nwidth 3\nmap\n.@G\nT..\n")
    assert (g.height, g.width) == (2, 3) and g.blocked == [[False, True, False], [True, False, False]]
    sc = parse_scen("version 1\n0\tm.map\t3\t2\t0\t1\t2\t0\t2.0\n")
    assert sc[0].start == (1, 0) and sc[0].goal == (0, 2)  # (row, col) = (y, x)


def test_maze_is_solvable():
    g = maze_grid(31, 31, seed=1)
    assert bfs(g, (1, 1), (g.height - 2, g.width - 2)).found


def test_experiment_and_summary():
    df = density_experiment(size=15, densities=[0.1, 0.3], trials=5, seed=1)
    s = summarize(df, "density")
    assert set(s.algo) == {"DFS", "BFS", "A*"}
    assert (s[s.algo.isin(["BFS", "A*"])].gap_pct.fillna(0) < 1e-6).all()
