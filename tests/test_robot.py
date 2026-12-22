import random
import pytest
from pathfinder import Grid, maze_grid, random_grid
from pathfinder.algorithms import astar
from pathfinder.grid import random_problem
from pathfinder.robot import run_robot, sensing_experiment


def solvable(seed, size=20, dens=0.25):
    rng = random.Random(seed)
    g = random_grid(size, size, dens, seed=seed)
    s, t = random_problem(g, rng)
    return (g, s, t) if astar(g, s, t).found else solvable(seed + 1000, size, dens)


def test_full_vision_matches_optimal():
    g, s, t = solvable(1)
    run = run_robot(g, s, t, radius=100)
    assert run.success and run.replans == 0 and run.steps == run.optimal


@pytest.mark.parametrize("planner", ["A*", "BFS", "Dijkstra"])
@pytest.mark.parametrize("seed", range(6))
def test_limited_sensor_reaches_goal_with_valid_moves(planner, seed):
    g, s, t = solvable(seed)
    run = run_robot(g, s, t, radius=1, planner=planner)
    assert run.success and run.trajectory[-1] == t
    for a, b in zip(run.trajectory, run.trajectory[1:]):
        assert g.is_free(b) and abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1
    assert run.steps >= run.optimal


def test_unreachable_goal_fails():
    g = Grid([[False, False, True, False, False]] * 5)
    run = run_robot(g, (0, 0), (0, 4), radius=1)
    assert not run.success and run.optimal is None


def test_maze_with_radius_one():
    g = maze_grid(21, 21, seed=2)
    run = run_robot(g, (1, 1), (19, 19), radius=1)
    assert run.success and run.replans > 0


def test_experiment_shape():
    df = sensing_experiment(size=15, trials=4, radii=(1, 3), planners=("A*",))
    assert set(df.radius) == {1, 3} and df.success.all()
