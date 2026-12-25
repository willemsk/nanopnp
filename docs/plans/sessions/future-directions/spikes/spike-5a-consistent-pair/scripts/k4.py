"""Run spike 5a's K4: v1 on the ClyA reference pore by its ladder, then C warm from its solution.

The warm start of C is refused by the program as it stands, because the model's name is among the
keys a stored state is gated on. This script lifts that one key in its own process, which changes
no source file; v1's solve runs before the key is lifted and in another process.
"""

from __future__ import annotations

import argparse
import csv
import json
import logging
import time
from pathlib import Path
from typing import Any

from lab import MODELS, RESULTS, SPIKE, require_one_thread, solve_record

from nanopnp import Case, Session, Store
from nanopnp.pipeline.run import run_document
from nanopnp.solve import state

log = logging.getLogger("spike5a.k4")

EXAMPLE = SPIKE.parents[5] / "examples" / "05-clya-reference" / "clya-0.5M-plus50mV.case.yaml"

GATED_NAME = "model.model"
"""The warm start's key on the model's name, which the brief lets a listed patch lift for K4."""


def _case(model: str, mesh: Path) -> Case:
    case = Case.load(EXAMPLE).with_({"inputs.mesh.path": str(mesh)})
    if model == "A":
        return case
    choice = MODELS[model]
    return case.with_(
        {
            "name": f"spike5a-k4-{model.replace('_', '').lower()}",
            "physics.model": choice.model,
            "physics.dielectric_gradient_forces": choice.dielectric,
            "numerics.continuation": "none",
        }
    )


def collect(work: Path) -> None:
    """Write ``results/k4.csv``: every solved model beside its shift from v1."""
    found = {
        path.stem[3:]: json.loads(path.read_text(encoding="utf-8"))
        for path in sorted(work.glob("k4-*.json"))
    }
    v1 = found["A"]
    names = ("current_A", "transport_number", "eof_m3_s")
    kept = ("start", "warm_start", "iterations", "newton_seconds", "forced_steps", "elements")
    with (RESULTS / "k4.csv").open("w", newline="", encoding="utf-8") as stream:
        shifts = ("current_shift_%", "transport_number_shift", "flow_shift_%")
        header = ["model", *names, *shifts, *kept, "manifest"]
        writer = csv.DictWriter(stream, fieldnames=header, lineterminator="\n")
        writer.writeheader()
        for model, one in found.items():
            measured = {name: f"{one[name]:.6g}" for name in names}
            moved = (
                100.0 * (one["current_A"] / v1["current_A"] - 1.0),
                one["transport_number"] - v1["transport_number"],
                100.0 * (one["eof_m3_s"] / v1["eof_m3_s"] - 1.0),
            )
            measured.update(zip(shifts, (f"{value:.4g}" for value in moved), strict=True))
            measured.update({name: one[name] for name in kept})
            writer.writerow({"model": model, **measured, "manifest": one["manifest"]})


def main() -> None:
    """Solve one model on K4 and write its record, or tabulate the records."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--mesh", type=Path)
    parser.add_argument("--model", choices=["A", "B", "C", "E"])
    parser.add_argument("--start", choices=["A", "B", "E"], default="A")
    parser.add_argument("--collect", action="store_true")
    given = parser.parse_args()
    if given.collect:
        collect(given.work)
        return
    if given.mesh is None or given.model is None:
        parser.error("Give --mesh and --model, or --collect.")
    require_one_thread()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
    given.work.mkdir(parents=True, exist_ok=True)
    session = Session(Store(given.work / "store"))
    case = _case(given.model, given.mesh.resolve())
    wall, cpu = time.perf_counter(), time.process_time()
    if given.model == "A":
        result = session.run(case)
    else:
        directory = json.loads((given.work / f"k4-{given.start}.json").read_text(encoding="utf-8"))[
            "directory"
        ]
        start = session.open(directory).artefacts["solve"]
        state.SPACE_KEYS = tuple(key for key in state.SPACE_KEYS if key != GATED_NAME)
        result = run_document(
            case,
            case_text=case.source.text,
            base=case.source.base,
            store=session.store,
            arguments={"solve": {"warm_start": start}},
        )
    record: dict[str, Any] = {
        "case": "k4",
        "model": given.model,
        "start": None if given.model == "A" else given.start,
        "directory": str(result.directory),
        "wall_s": time.perf_counter() - wall,
        "cpu_s": time.process_time() - cpu,
        **solve_record(result),
    }
    (given.work / f"k4-{given.model}.json").write_text(
        json.dumps(record, indent=1) + "\n", encoding="utf-8"
    )
    log.info("%s", json.dumps(record))


if __name__ == "__main__":
    main()
