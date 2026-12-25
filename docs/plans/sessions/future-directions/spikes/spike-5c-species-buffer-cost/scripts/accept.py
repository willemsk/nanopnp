"""Run ``nanopnp run`` with ``epnp-ns`` on every mesh the spike solves, and record what it says.

The scripts solve through the library, so this shows that the program accepts each mesh by its own
gates. ClyA's mesh has its own such run, A's ladder. Writes ``results/accepted-meshes.csv``.
"""

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path
from typing import Any

from consistent import SALT_M as PART_III_SALT_M
from consistent import write_solid_fraction
from lab import RESULTS, Tally, begin, k1_bench, k1_case, log, write_csv


def main() -> None:
    """Run each case from its file, as a user would."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work", type=Path, required=True)
    work = parser.parse_args().work.resolve()
    work.mkdir(parents=True, exist_ok=True)
    begin("accept")
    blend = {
        "inputs.eps_r": {"path": str(write_solid_fraction(work / "fields")), "format": "field1"}
    }
    cases: dict[str, tuple[str, float, dict[str, Any]]] = {
        "K1, working": ("working", 6.0, {}),
        "K1, third level": ("level3", 6.0, {}),
        "K1, finest": ("level4", 6.0, {}),
        "K1 at 13 nm, working": ("working", 13.0, {}),
        "K1 at 30 nm, working": ("working", 30.0, {}),
        "K2, third level": ("level3", 6.0, {"salt_M": PART_III_SALT_M, **blend}),
    }
    rows = []
    with Tally("accept"):
        for title, (mesh, length_nm, edits) in cases.items():
            # At rest, where every path of the spike starts: a cold start at +50 mV takes Cl- below
            # zero in the longer pores, and the program's positivity gate stops it.
            case = k1_case(
                mesh, length_nm=length_nm, **edits, **{"boundary_conditions.bias_V": 0.0}
            )
            name = title.replace(", ", "-").replace(" ", "-")
            file = case.dump(work / f"{name}.case.yaml")
            run = work / f"run-{name}"
            command = ["nanopnp", "run", str(file), "--store", str(work / "store")]
            done = subprocess.run(
                [*command, "--run-dir", str(run), "--json"], capture_output=True, text=True
            )
            bench = k1_bench(mesh, work / "bench", length_nm=length_nm)
            manifest = json.loads((run / "manifest.json").read_text("utf-8"))
            row = {
                "case": title,
                "model": "epnp-ns",
                "bias_V": 0.0,
                "exit_code": done.returncode,
                "elements": int(bench.mesh.ne),
                "mesh_hash": bench.mesh_hash,
                "same_mesh_in_the_run": bench.mesh_hash in json.dumps(manifest),
            }
            log.info("%s", row)
            rows.append(row)
    write_csv(RESULTS / "accepted-meshes.csv", rows)


if __name__ == "__main__":
    main()
