"""A5b-1, stabilisation rescue: Spike 5b's coupled law S on the pinned configuration of pore P.

Run from the worktree of Spike 5b's branch at 08427d0, after ``uv sync --frozen --all-extras``::

    export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
    spikes=docs/plans/sessions/future-directions/spikes
    git archive aa1c4f6 $spikes/spike-5a-consistent-pair/extension | tar x -C <scratch>
    git archive 08427d0 $spikes/spike-5b-coupled-flux/extension | tar x -C <scratch>
    uv run --frozen --with-editable <scratch>/$spikes/spike-5b-coupled-flux/extension \
        --with-editable <scratch>/$spikes/spike-5a-consistent-pair/extension \
        python <report-out>/scripts/showcase/a5b1.py --work <scratch>

It walks ``lab.charge_path`` under ``none`` and under ``sl``, as ``run.py --groups rescue`` does.
Two watchers read what the solve stage already evaluates: the positivity gate's own concentrations
at the iterate that fails it, and the cell Peclet number of each converged state. Neither changes a
value.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

import common
import numpy as np

COMMIT = "08427d0"
BRANCH = "claude/spike-5b-coupled-flux"
FOLDER = f"{common.SPIKES}/spike-5b-coupled-flux"
WALL_H_NM, CHARGE_C_M2 = 1.0, -0.12
MODES = ("none", "sl")
ANION = "Cl-"
RADIUS_NM, HALF_NM = 2.0, 6.5
INSET_NM = 3.0e-5
"""How far inside the wall its profile is read: about where the gate's own samples lie."""

WINDOW_NM = (3.0, 7.5)
"""The part of the mesh that is drawn: r from the axis, and z on both sides of the mid-plane."""


def main() -> None:
    """Walk both paths, sample every state, and write the frames."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work", type=Path, required=True, help="a folder outside the worktree")
    given = parser.parse_args()
    worktree, own = Path.cwd(), given.work.resolve()
    common.begin(worktree, COMMIT, "A5b-1")
    own.mkdir(parents=True, exist_ok=True)
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(worktree / FOLDER / "scripts"))
    import lab

    from nanopnp.numerics.gates import GateViolationError, PecletDiagnostic, PositivityGate

    lab.RESULTS = own / "results"
    height = np.round(np.linspace(-HALF_NM, HALF_NM, 261), 4)
    failures: list[dict[str, Any]] = []
    peclets: list[tuple[Any, np.ndarray]] = []
    check, measure = PositivityGate.check, PecletDiagnostic.measure

    def along_wall(mesh: Any, value: Any) -> list[float]:  # noqa: ANN401
        inside = np.clip(height, -HALF_NM + INSET_NM, HALF_NM - INSET_NM)
        points = mesh(np.full(height.size, RADIUS_NM - INSET_NM), inside)
        return [float(v) for v in np.asarray(value(points)).ravel()]

    def checked(gate: Any) -> None:  # noqa: ANN401
        try:
            check(gate)
        except GateViolationError as error:
            value, where = gate.sampler.minimum(gate.concentrations[ANION])
            failures.append(
                {
                    "message": str(error),
                    "least": value,
                    "at_nm": [float(v) for v in where],
                    "wall": along_wall(gate.sampler.mesh, gate.concentrations[ANION]),
                }
            )
            raise

    def measured(diagnostic: Any) -> Any:  # noqa: ANN401
        sampler = diagnostic.sampler
        values = [sampler.evaluate(each) for each in diagnostic.peclet.values()]
        peclets.append((sampler, np.max(values, axis=0)))
        return measure(diagnostic)

    PositivityGate.check, PecletDiagnostic.measure = checked, measured

    runs: dict[str, list[dict[str, Any]]] = {}
    drawn: dict[int, list[list[float]]] = {}
    for mode in MODES:
        setup = lab.Setup("p", 0.5, f"wall-{WALL_H_NM:g}", "S", mode, CHARGE_C_M2)
        walk = lab.Walk(setup, lab.store_of(setup, own))
        frames = runs[mode] = []
        solve = walk.solve

        def followed(
            start: Any,  # noqa: ANN401
            frames: Any = frames,  # noqa: ANN401
            solve: Any = solve,  # noqa: ANN401
            mode: str = mode,
            **at: Any,  # noqa: ANN401
        ) -> Any:  # noqa: ANN401
            failures.clear()
            peclets.clear()
            point = solve(start, **at)
            frame: dict[str, Any] = {
                "wall_charge_C_m2": at["wall_charge_C_m2"],
                "bias_mV": round(1e3 * at["bias_V"]),
                "origin": "spike",
            }
            if point.status != "ok":
                # The first failure is the step's from its neighbour; a cold start may follow it.
                first = failures[0]
                frame |= {
                    "solver": {"status": "aborted", "gate": first["message"]},
                    "solution": False,
                    "least_Cl_mol_m3": first["least"],
                    "least_at_nm": first["at_nm"],
                    "wall_Cl_mol_m3": [round(v, 5) for v in first["wall"]],
                }
            else:
                solution = lab.solution_of(point.result)
                scale = lab.transport_model(solution).scales.concentration_mol_m3
                mesh = solution.space.mesh
                sampler, values = peclets[-1]
                number = np.asarray(sampler.located["nr"]).ravel()
                cells = triangles(mesh, sampler.materials)
                drawn.update(cells)
                record = point.record
                frame |= {
                    "solver": {
                        "status": "ok",
                        "iterations": record["iterations"],
                        "warm_start": record["warm_start"],
                        "gates": "passed",
                    },
                    "solution": True,
                    "current_A": record.get("current_A"),
                    "largest_cell_peclet": record["peclet"]["maximum"],
                    "wall_Cl_mol_m3": [
                        round(v, 5) for v in along_wall(mesh, scale * solution.concentration(ANION))
                    ],
                    "cell_peclet": [
                        float(f"{values[number == cell].max():.4g}") for cell in sorted(cells)
                    ],
                }
            common.log.info("%s %s: %s", mode, at, frame["solver"])
            frames.append(frame)
            return point

        walk.solve = followed
        with common.Tally("A5b-1", f"path under {mode}"):
            lab.charge_path(walk)
    common.clean(worktree)
    files = (
        "scripts/run.py",
        "scripts/lab.py",
        "extension/nanopnp_spike5b.py",
        "cases/p.case.yaml",
    )
    common.write_table(
        "A5b-1",
        {
            "figure": "A5b-1",
            "sources": [
                common.source(
                    BRANCH,
                    COMMIT,
                    f"{FOLDER}/{each}",
                    common.committed(worktree, COMMIT, f"{FOLDER}/{each}"),
                )
                for each in files
            ],
            "radius_nm": RADIUS_NM,
            "membrane_nm": [-HALF_NM, HALF_NM],
            "wall_h_nm": WALL_H_NM,
            "bulk_mol_m3": 500.0,
            "window_nm": list(WINDOW_NM),
            "z_nm": height.tolist(),
            "cells": [drawn[cell] for cell in sorted(drawn)],
            "runs": runs,
        },
    )
    common.log.info("wrote %s", {mode: len(frames) for mode, frames in runs.items()})


def triangles(mesh: Any, materials: str) -> dict[int, list[list[float]]]:  # noqa: ANN401
    """Return the electrolyte's elements in the window, by their number, as corners in nm."""
    import ngsolve as ngs

    chosen = mesh.Materials(materials).Mask()
    found = {}
    for element in mesh.Elements(ngs.VOL):
        corners = [[round(float(c), 4) for c in mesh[v].point] for v in element.vertices]
        inside = any(r <= WINDOW_NM[0] and abs(z) <= WINDOW_NM[1] for r, z in corners)
        if chosen[element.index] and inside:
            found[element.nr] = corners
    return found


if __name__ == "__main__":
    main()
