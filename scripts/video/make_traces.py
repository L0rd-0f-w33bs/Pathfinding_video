"""Run the real algorithms on the demo scenario and save their trace.

The demo uses ``16room_000`` scenario 0: the same scenario as the report's ACO
convergence figure.  A* and JPS both return the grid optimum; Theta* returns a
shorter any-angle path.  The script runs on the full 512x512 map, not on a
cropped copy, so the displayed counters are the real full-map counts.  The
renderer shows a 128x128 viewport that contains all expanded cells.

Usage (from ``Pathfinding/``):

    PYTHONPATH=src ../.report-tools/venv/bin/python scripts/video/make_traces.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from pathfinding.algorithms.aco import ACParams  # noqa: E402
from pathfinding.algorithms.aco_informed import InformedAntColony  # noqa: E402
from pathfinding.algorithms.astar import AStar  # noqa: E402
from pathfinding.algorithms.jps import JPS  # noqa: E402
from pathfinding.algorithms.theta_star import ThetaStar  # noqa: E402
from pathfinding.grid import load_movingai_map  # noqa: E402
from pathfinding.scenario import load_scenarios  # noqa: E402

from trace_recorder import TraceRecorder  # noqa: E402


MAP_STEM = "16room_000"
SCENARIO_INDEX = 0
OUT_DIR = ROOT / "video" / "traces"

#: Viewport in grid coordinates: (x0, y0, width, height).  The expanded
#: region and every jump ray of scenario 0 fit inside this 88x88 window.
VIEWPORT = {"x0": 266, "y0": 4, "size": 88}


def _run(algo, grid, scenario, name: str):
    recorder = TraceRecorder()
    algo.trace = recorder
    result = algo.solve(grid, scenario.start, scenario.goal)
    recorder.write(OUT_DIR / f"{name}.json")
    return result, len(recorder.events)


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    grid = load_movingai_map(ROOT / "Data" / f"{MAP_STEM}.map")
    scenario = load_scenarios(ROOT / "Data" / f"{MAP_STEM}.map.scen")[SCENARIO_INDEX]

    algo_runs = [
        ("astar", AStar()),
        ("thetastar", ThetaStar()),
        ("jps", JPS()),
        (
            "aco_informed",
            InformedAntColony(
                ACParams(
                    seed=0,
                    beta=2.5,
                    max_iterations=13,
                    time_budget_ms=None,
                ),
                potential="dijkstra",
            ),
        ),
    ]

    summary = {}
    for name, algo in algo_runs:
        result, n_events = _run(algo, grid, scenario, name)
        summary[name] = {
            "success": result.success,
            "cost": result.cost if result.success else None,
            "expanded": result.expanded,
            "evaluations": result.evaluations,
            "iterations": result.extra.get("iterations"),
            "los_calls": result.extra.get("los_calls"),
            "jump_points": result.extra.get("jump_points"),
            "cells_scanned": result.extra.get("cells_scanned"),
            "path_len": result.path_len,
            "events": n_events,
        }
        print(
            f"{name:14s} success={result.success} cost={result.cost:.6f} "
            f"expanded={result.expanded} evaluations={result.evaluations} "
            f"iterations={result.extra.get('iterations')} events={n_events}"
        )

    manifest = {
        "map": f"{MAP_STEM}.map",
        "scenario_index": SCENARIO_INDEX,
        "start": list(scenario.start),
        "goal": list(scenario.goal),
        "optimal_distance": scenario.optimal_distance,
        "viewport": VIEWPORT,
        "algorithms": summary,
    }
    (OUT_DIR.parent / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"Wrote {OUT_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
