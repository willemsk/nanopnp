"""A5c-1, pH through the pore: Spike 5c's three models of the buffer over nine biases.

Run from the worktree of Spike 5c's branch at 542fe70, after ``uv sync --frozen --all-extras``::

    OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
        uv run --frozen python <report-out>/scripts/showcase/a5c1.py --work <scratch>

It takes ``buffer.py limit``'s own steps, from rest outwards, and stops the ladder of *s* at 1.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import common

COMMIT = "542fe70"
BRANCH = "claude/spike-5c-species-buffer-cost"
FOLDER = f"{common.SPIKES}/spike-5c-species-buffer-cost"
STEPS_V = (0.025, 0.05, 0.075, 0.10)
MODELS = {"Bf": None, "s=1": 1.0, "s=0": 0.0}
SPIKE_RAN_MV = {
    "Bf": (-100, -50, 0, 25, 50, 100),
    "s=1": (-100, 25, 50, 100),
    "s=0": (-100, 100),
}
"""The points that ``figures.md`` lists as the spike's; every other one is new."""


def main() -> None:
    """Solve the three models outwards from rest and write the frames."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work", type=Path, required=True, help="a folder outside the worktree")
    given = parser.parse_args()
    worktree = Path.cwd()
    common.begin(worktree, COMMIT, "A5c-1")
    own = given.work.resolve() / "results"
    own.mkdir(parents=True, exist_ok=True)

    sys.dont_write_bytecode = True
    sys.path.insert(0, str(worktree / FOLDER / "scripts"))
    import buffer
    import lab

    # Whatever a script of the spike writes goes to the wrapper's own folder.
    lab.RESULTS = buffer.RESULTS = own
    lab.HOURS = own / "core-hours.csv"

    with common.Tally("A5c-1", "sweep"):
        bench = lab.k1_bench("working", given.work)
        frames: dict[int, dict[str, object]] = {}
        for name, factor in MODELS.items():
            model = (
                lab.buffer_model(bench, lab.ACETATE)
                if factor is None
                else lab.reacting_model(bench, lab.ACETATE, factor)
            )
            rest = buffer.walk(bench, model, (0.0,))[0]
            solved = [rest]
            for sign in (1.0, -1.0):
                last = rest
                for step in STEPS_V:
                    last = lab.solve(bench, model, sign * step, start=last)
                    common.log.info(
                        "%s %+.0f mV: %d iterations", name, 1e3 * sign * step, last.iterations
                    )
                    solved.append(last)
            for each in solved:
                bias_mV = round(1e3 * each.bias_V)
                record = each.record()
                if not record["converged"]:
                    raise SystemExit(f"{name} did not converge at {bias_mV} mV.")
                frames.setdefault(bias_mV, {})[name] = {
                    "origin": "spike" if bias_mV in SPIKE_RAN_MV[name] else "new",
                    "solver": {
                        key: record[key]
                        for key in ("converged", "iterations", "final_update", "residual")
                    },
                    "pH": buffer._profiles(bench, each)["axis"],
                }
    common.clean(worktree)

    half = 0.5 * bench.length_nm + 3.0
    count = 481
    path = f"{FOLDER}/scripts/buffer.py"
    models_file = f"{FOLDER}/extension/nanopnp_spike5c.py"
    ordered = []
    for bias_mV in sorted(frames):
        models = frames[bias_mV]
        reference = models["Bf"]["pH"]
        for each in models.values():
            each["gap"] = [round(a - b, 7) for a, b in zip(each["pH"], reference, strict=True)]
            each["largest_gap"] = round(max(abs(gap) for gap in each["gap"]), 7)
            each["pH"] = [round(value, 7) for value in each["pH"]]
        ordered.append({"bias_mV": bias_mV, "models": models})
    common.write_table(
        "A5c-1",
        {
            "figure": "A5c-1",
            "sources": [
                common.source(BRANCH, COMMIT, each, common.committed(worktree, COMMIT, each))
                for each in (path, f"{FOLDER}/scripts/lab.py", models_file)
            ],
            "mesh_hash": bench.mesh_hash,
            "gates": {
                "wall distance": bench.summary()["wall_distance"],
                "positivity and packing": "inside every solve; each frame's solve passed them",
            },
            "membrane_nm": [-0.5 * bench.length_nm, 0.5 * bench.length_nm],
            "z_nm": [round(-half + 2 * half * i / (count - 1), 6) for i in range(count)],
            "frames": ordered,
        },
    )
    common.log.info("wrote %d frames", len(ordered))


if __name__ == "__main__":
    main()
