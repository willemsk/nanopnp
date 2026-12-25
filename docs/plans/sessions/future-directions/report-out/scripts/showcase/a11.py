"""A1-1, sensitivity along the wall: Spike 1's adjoint gradient on the wall over five biases.

Run from the worktree of Spike 1's branch at 3dbeea8, after ``uv sync --frozen --all-extras``::

    OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
        uv run --frozen python <report-out>/scripts/showcase/a11.py --work <scratch>

It calls ``reported.wall`` for the spike's three states and for three new ones, which it adds to its
own copy of ``kit.STATES`` in memory.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

import common

COMMIT = "3dbeea8"
BRANCH = "claude/spike-1-adjoint"
FOLDER = f"{common.SPIKES}/spike-1-adjoint"
NEW = {"0.1M-50mV": (0.1, -0.05), "0.1M+0mV": (0.1, 0.0), "0.1M+50mV": (0.1, 0.05)}
ORDER = ("0.1M-100mV", "0.1M-50mV", "0.1M+0mV", "0.1M+50mV", "0.1M+100mV", "1M+100mV")
CURVES = ("per_nm_of_normal_displacement_per_nm", "per_C_m2_per_nm")


def main() -> None:
    """Solve each state, take the current's gradient on the wall, and write the frames."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work", type=Path, required=True, help="a folder outside the worktree")
    given = parser.parse_args()
    worktree, own = Path.cwd(), given.work.resolve()
    common.begin(worktree, COMMIT, "A1-1")
    own.mkdir(parents=True, exist_ok=True)

    sys.dont_write_bytecode = True
    sys.path.insert(0, str(worktree / FOLDER))
    import kit
    import reported

    # The spike's cache of states and its results go to the wrapper's own folder.
    kit.RESULTS, kit.CACHE = own / "results", own / "cache"
    kit.STATES = {**kit.STATES, **NEW}
    reached: dict[str, Any] = {}
    base = kit.Problem.base

    def watched(problem: Any, label: str) -> Any:  # noqa: ANN401
        state = base(problem, label)
        reached[label] = {**state.record, "mesh_hash": problem.data.content_hash}
        return state

    kit.Problem.base = watched
    ordered, z = [], None
    with common.Tally("A1-1", "states and gradients"):
        for label in ORDER:
            found = reported.wall(label)
            concentration_M, bias_V = kit.STATES[label]
            record = reached[label]
            common.log.info("%s: %s", label, record)
            if z is None:
                z = [round(float(v), 7) for v in found["z_nm"]]
            assert [round(float(v), 7) for v in found["z_nm"]] == z
            ordered.append(
                {
                    "state": label,
                    "concentration_M": concentration_M,
                    "bias_mV": round(1e3 * bias_V),
                    "origin": "new" if label in NEW else "spike",
                    "solver": {
                        "status": "ok",
                        "iterations": record["iterations_per_bias"][-1],
                        "iterations_per_bias": record["iterations_per_bias"],
                        "last_update": float(f"{record['last_updates'][-1]:.3g}"),
                        "gates": "passed",
                    },
                    **{
                        curve: [float(f"{float(v):.10g}") for v in found["I"][curve]]
                        for curve in CURVES
                    },
                }
            )
    common.clean(worktree)
    meshes = {record["mesh_hash"] for record in reached.values()}
    files = ("kit.py", "reported.py", "adjoint.py", "shape.py")
    common.write_table(
        "A1-1",
        {
            "figure": "A1-1",
            "sources": [
                common.source(
                    BRANCH,
                    COMMIT,
                    f"{FOLDER}/{each}",
                    common.committed(worktree, COMMIT, f"{FOLDER}/{each}"),
                )
                for each in files
            ],
            "mesh_hashes": sorted(meshes),
            "radius_nm": 2.0,
            "membrane_nm": [-3.0, 3.0],
            "z_nm": z,
            "frames": ordered,
        },
    )
    common.log.info("wrote %d frames", len(ordered))


if __name__ == "__main__":
    main()
