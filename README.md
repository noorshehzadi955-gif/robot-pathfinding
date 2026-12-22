# Robot Pathfinding Lab

DFS, BFS and A* (plus Dijkstra, Weighted A* and Greedy) for a robot on a grid with obstacles,
with a benchmark engine, command line tool, interactive dashboard and tests.

## Setup
    python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    python -m pytest -q                                   # 40 tests should pass

## Use
    python -m streamlit run app.py                        # interactive dashboard
    python -m pathfinder demo --size 40 --seed 3          # one grid, 3 algorithms, saves results/demo.png
    python -m pathfinder density --size 50 --trials 50    # density sweep, saves CSVs + 5 plots in results/
    python -m pathfinder maze --sizes 21,41,61            # maze experiment
    python -m pathfinder sample                           # creates a small sample .map/.scen in data/
    python -m pathfinder scen results/arena.map results/arena.map.scen --limit 50

## Dashboard pages
- **Challenge:** drive the robot and compare with A*, BFS and DFS
- **Visualizer:** replay the search algorithms
- **Robot (sensors):** the robot sees only nearby cells and replans
- **Density experiment:** effect of obstacles on each algorithm
- **Benchmark maps:** run algorithms on uploaded maps
- **History:** saved games (set `ROBOT_LAB_SHARED=1` on an online server)
- **Website:** project showcase

## Benchmarks
Maps and scenarios are in `results/`. More can be downloaded from
https://www.movingai.com/benchmarks/grids.html

`.scen` optimal lengths assume 8-directional moves, so the `scen` command uses them by default
(add `--four-connected` to switch). Free cells are `.` and `G`; everything else is an obstacle.

## Project layout
    app.py                    dashboard entry point and navigation
    pathfinder/grid.py        grid model, map/scen parsers, random and maze generators
    pathfinder/algorithms.py  search algorithms, heuristics, SearchResult
    pathfinder/robot.py       sensor robot and sensing experiment
    pathfinder/benchmark.py   experiments (density, maze, scenarios) and summarize()
    pathfinder/plots.py       grid/path drawing and metric charts
    pathfinder/cli.py         command line
    ui/                       theme, drawing helpers, saved history
    views/                    one file per dashboard page
    web/index.html            showcase website
    results/                  maps, scenarios and command line output
    Graphs/                   saved experiment graphs and CSVs
    tests/                    pytest test suite

## Metrics
- `success_rate`: how often a path was found
- `avg_cost`: average path length
- `gap_pct`: extra length compared with the best path found
- `avg_expanded`: nodes checked
- `avg_frontier`: largest waiting list (memory estimate)
- `avg_time_ms`: average run time