"""A2-1, the ion cloud at the mouth: one of Spike 2's pores as its wall charge rises.

Run from the worktree of Spike 2b's branch at 271764f, after ``uv sync --frozen --all-extras``::

    export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
    run="uv run --frozen python <report-out>/scripts/showcase/a21.py --work <scratch>"
    $run solve     # the sweep, by Spike 2's own reference.py, and the fields' samples
    $run frames    # both 1D pictures and the table, with no solve

``solve`` runs ``reference.run_task`` on the factorial's own sweep of this pore, less its one
positive charge, which lies on the other side of the sweep's origin.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from dataclasses import replace
from itertools import pairwise
from pathlib import Path
from types import ModuleType

import common
import numpy as np

COMMIT = "271764f"
BRANCH = "claude/spike-2b-mouth-terms"
FOLDER = f"{common.SPIKES}/spike-2b-mouth-terms"
CONCENTRATION_M, RADIUS_NM, THICKNESS_NM = 0.01, 1.0, 6.0
SCORED = (0.0, -0.01, -0.03, -0.1)

STEP_NM = 0.025
WINDOW_NM = (6.0, 9.0)
"""The map's extent, r from the axis and z from the membrane's mid-plane, around the upper mouth."""

AXIS_NM = 12.0
AXIS_STEP_NM = 0.1
INSET_NM = 1.0e-6
"""How far a sample on the wall or on the membrane's face is moved into the electrolyte."""

LEVELS = (0.8, 1.25, 2.0, 5.0, 10.0, 20.0, 50.0, 100.0, 200.0, 500.0)
"""The bounds of the map's bands of Na+ over bulk, one scale for every frame and picture."""


def load(worktree: Path) -> tuple[ModuleType, ModuleType, ModuleType]:
    """Import Spike 2's ``reference.py`` by its path, then ``terms.py`` and the ``rom.py`` it uses.

    Spike 2b's own ``reference.py`` has functions of the same names, so the name is not imported.
    """
    sys.dont_write_bytecode = True
    folder = worktree / FOLDER
    spec = importlib.util.spec_from_file_location(
        "spike2_reference", folder / "spike2/reference.py"
    )
    assert spec is not None and spec.loader is not None
    reference = importlib.util.module_from_spec(spec)
    sys.modules["spike2_reference"] = reference
    spec.loader.exec_module(reference)
    sys.path.insert(0, str(folder))
    import terms  # its designs.py puts spike2/ on the path, where rom.py is

    return reference, terms.rom, terms


def the_task(reference: ModuleType) -> object:
    """Return the factorial's sweep of this pore, without its positive charge."""
    (task,) = (
        each
        for each in reference.factorial_tasks()
        if (each.concentration_M, each.radius_nm, each.thickness_nm)
        == (CONCENTRATION_M, RADIUS_NM, THICKNESS_NM)
    )
    return replace(task, charges_C_m2=tuple(q for q in task.charges_C_m2 if q <= 0.0))


def grid() -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return the map's r and z and where a node lies in the electrolyte or on its edge."""
    r = np.round(np.arange(0.0, WINDOW_NM[0] + STEP_NM / 2, STEP_NM), 6)
    z = np.round(np.arange(0.0, WINDOW_NM[1] + STEP_NM / 2, STEP_NM), 6)
    rr, zz = np.meshgrid(r, z)
    wet = (rr <= RADIUS_NM + 1e-9) | (zz >= 0.5 * THICKNESS_NM - 1e-9)
    return r, z, wet


def solve(worktree: Path, work: Path) -> None:
    """Run the sweep and sample Na+ over its bulk value from each stored solution."""
    from nanopnp.api.results import RunData

    reference, _, _ = load(worktree)
    task = the_task(reference)
    with common.Tally("A2-1", "sweep"):
        record = reference.run_task(task, work)
    common.log.info("the sweep's exits: %s", record["exit_codes"])
    text = (work / "sweeps" / task.tag / "log.txt").read_text(encoding="utf-8")
    for line in text.splitlines():
        common.log.info("nanopnp: %s", line)
    if any(record["exit_codes"]):
        raise SystemExit("The sweep did not finish.")
    r, z, wet = grid()
    rr, zz = np.meshgrid(r, z)
    half = 0.5 * THICKNESS_NM
    r_in = np.where((np.abs(rr - RADIUS_NM) < 1e-9) & (zz < half), rr - INSET_NM, rr)
    z_in = np.where((np.abs(zz - half) < 1e-9) & (rr >= RADIUS_NM - 1e-9), zz + INSET_NM, zz)
    axis = np.round(np.arange(-AXIS_NM, AXIS_NM + AXIS_STEP_NM / 2, AXIS_STEP_NM), 6)
    far = task.reservoir_nm - 0.5
    angles = np.radians([5.0, 30.0, 60.0, 90.0])
    found = {}
    with common.Tally("A2-1", "samples"):
        for row in reference._rows(task, work):
            charge = float(row["assignments"][reference.CHARGE])
            if row["status"] != "ok":
                raise SystemExit(f"The sweep's member at {charge} C/m2 is {row['status']}.")
            fields = RunData.open(row["directory"]).fields(write=True)
            assert fields is not None
            key = next(each for each in fields.species if "Na" in each)
            bulk = fields.bulk_mol_m3[key]

            def read(r_nm: np.ndarray, z_nm: np.ndarray) -> np.ndarray:
                return np.asarray(fields.locate(r_nm, z_nm).read(key)) / bulk  # noqa: B023

            field = np.full(rr.shape, np.nan)
            field[wet] = read(r_in[wet], z_in[wet])
            edge = [
                float(v)
                for side in (1.0, -1.0)
                for v in read(far * np.cos(angles), side * (half + far * np.sin(angles)))
            ]
            np.save(work / f"map{charge:g}.npy", field)
            manifest = json.loads((Path(row["directory"]) / "manifest.json").read_text("utf-8"))
            found[f"{charge:g}"] = {
                "bulk_mol_m3": bulk,
                "axis": [float(v) for v in read(np.zeros_like(axis), axis)],
                "far_edge": edge,
                "row": {
                    k: row[k] for k in ("status", "quantities", "warm_start", "route_agreement")
                },
                "manifest": manifest,
            }
    (work / "samples.json").write_text(
        json.dumps({"axis_z_nm": axis.tolist(), "members": found}, default=str), encoding="utf-8"
    )
    common.clean(worktree)


def bands(r: np.ndarray, z: np.ndarray, field: np.ndarray) -> list[list[str]]:
    """Return the outline of each band of ``LEVELS``, polygons with holes, as SVG paths in nm.

    The contours are taken of the logarithm, on the sampling grid, by linear interpolation. A path
    is in the map's own frame: r to the right and z upwards from the window's lower left corner.
    """
    from contourpy import FillType, contour_generator

    shown = np.ma.masked_invalid(np.log10(field))
    if not (LEVELS[0] <= np.nanmin(field) and np.nanmax(field) <= LEVELS[-1]):
        raise SystemExit("A value lies outside the colour scale.")
    drawing = contour_generator(
        r, z, shown, name="serial", corner_mask=False, fill_type=FillType.OuterOffset
    )
    found = []
    for low, high in pairwise(LEVELS):
        paths = []
        for points, offsets in zip(*drawing.filled(np.log10(low), np.log10(high)), strict=True):
            path = ""
            for start, end in pairwise(offsets):
                path += "M" + "L".join(f"{x:g} {y:g}" for x, y in thinned(points[start:end])) + "Z"
            paths.append(path)
        found.append(paths)
    return found


def thinned(ring: np.ndarray) -> list[tuple[float, float]]:
    """Drop the points of a closed ring that lie on a straight line, and round the rest to 0.001."""
    kept = [ring[0]]
    for here, after in pairwise(ring[1:]):
        (ax, ay), (bx, by) = here - kept[-1], after - kept[-1]
        size = float(np.hypot(bx, by))
        if size == 0.0 or abs(ax * by - ay * bx) / size > 0.0015:
            kept.append(here)
    return [(round(float(x), 3), round(float(y), 3)) for x, y in kept]


def gates_of(manifest: dict[str, object]) -> dict[str, object]:
    """Return what nanopnp's gates measured on a member; a gate that fails ends its solve."""

    def number(value: object) -> float:
        held = value["__f__"] if isinstance(value, dict) else value
        found = float.fromhex(held) if isinstance(held, str) else float(held)
        return float(f"{found:.4g}")

    run, quality = manifest["solver"]["run"], manifest["geometry_and_mesh"]["quality"]
    return {
        "outcome": "passed",
        "mesh_least_sicn": number(quality["min_sicn"]),
        "mesh_least_gamma": number(quality["min_gamma"]),
        "mesh_floor": number(quality["floor"]),
        "wall_distance_negative_fraction": number(run["wall_distance"]["negative_fraction"]),
        "cell_peclet_maximum": number(run["peclet"]["maximum"]),
        "cells_over_peclet_1": run["peclet"]["exceeding"],
    }


def frames(worktree: Path, work: Path) -> None:
    """Write the table: the solved field's bands and axis, and the two 1D pictures beside them."""
    _, rom, terms = load(worktree)
    held = json.loads((work / "samples.json").read_text(encoding="utf-8"))
    r, z, _ = grid()
    rr, zz = np.meshgrid(r, z)
    axis = np.array(held["axis_z_nm"])
    half = 0.5 * THICKNESS_NM
    # A 1D picture steps at the membrane's faces, so each face is there twice: inside, then outside.
    inner = axis[np.abs(axis) < half - 1e-9]
    lower_z, upper_z = axis[axis <= -half + 1e-9], axis[axis >= half - 1e-9]
    picture_z = np.concatenate([lower_z, [-half], inner, [half], upper_z])
    in_lumen = np.zeros(picture_z.size, dtype=bool)
    in_lumen[lower_z.size : lower_z.size + inner.size + 2] = True
    ordered = []
    for charge in sorted((float(q) for q in held["members"]), reverse=True):
        member = held["members"][f"{charge:g}"]
        design = rom.Design(CONCENTRATION_M, RADIUS_NM, THICKNESS_NM, charge)
        parts = terms.lumen(design)
        profile = rom.solve_profile(design, rom.V3.bulk(CONCENTRATION_M), rom.V3.intervals)
        radial = profile.cation / design.concentration
        enrichment, screening_nm = parts.enrichment[0], parts.screening_length * 1e9

        def outside(rho_nm: np.ndarray) -> np.ndarray:
            # The brief's psi, for rho from the radius outwards; nearer the mouth's centre than the
            # radius the brief defines nothing, and the mouth's own value is drawn.
            rho = np.maximum(rho_nm, RADIUS_NM)
            fall = np.exp(-(rho - RADIUS_NM) / screening_nm) * RADIUS_NM / rho  # noqa: B023
            return np.exp(0.5 * np.log(enrichment) * fall)  # noqa: B023

        lumen = np.interp(rr, profile.r * 1e9, radial)
        pictures, along = {}, {}
        for name, beyond, on_axis in (
            ("V3", np.ones_like(rr), np.ones_like(picture_z)),
            ("W2", outside(np.hypot(rr, zz - half)), outside(np.abs(picture_z) - half)),
        ):
            # The lumen and the reservoir are drawn apart: the picture steps at the membrane's face.
            lower = np.where((zz <= half + 1e-9) & (rr <= RADIUS_NM + 1e-9), lumen, np.nan)
            rows = z >= half - 1e-9
            pictures[name] = [
                one + other
                for one, other in zip(
                    bands(r, z, lower), bands(r, z[rows], beyond[rows]), strict=True
                )
            ]
            along[name] = np.where(in_lumen, radial[0], on_axis)
        run = member["manifest"]["solver"]["run"]
        quantities = member["row"]["quantities"]
        factor = terms.mouth_factor(enrichment, design.radius, parts.screening_length)
        ordered.append(
            {
                "wall_charge_C_m2": charge,
                "origin": "spike",
                "scored": charge in SCORED,
                "solver": {
                    "status": member["row"]["status"],
                    "iterations": run["iterations"],
                    "route_agreement": member["row"]["route_agreement"],
                    "deviations": member["manifest"]["deviations"]["count"],
                },
                "gates": gates_of(member["manifest"]),
                "conductance_S": quantities["conductance_S"],
                "V3_G_S": terms.evaluate("V3", design).conductance_S,
                "W2_G_S": terms.evaluate("W2", design).conductance_S,
                "W2_enrichment": round(enrichment, 4),
                "W2_mouth_factor": round(factor, 5),
                "far_edge": [round(v, 6) for v in member["far_edge"]],
                "mouths": [
                    round(member["axis"][int(np.argmin(np.abs(axis - side * half)))], 3)
                    for side in (1.0, -1.0)
                ],
                "axis": {
                    "solved": [round(v, 4) for v in member["axis"]],
                    **{
                        name: [round(float(v), 4) for v in values] for name, values in along.items()
                    },
                },
                "bands": {"solved": bands(r, z, np.load(work / f"map{charge:g}.npy")), **pictures},
            }
        )
    files = ("spike2/reference.py", "spike2/rom.py", "terms.py")
    common.write_table(
        "A2-1",
        {
            "figure": "A2-1",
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
            "membrane_nm": [-half, half],
            "window_nm": list(WINDOW_NM),
            "levels": list(LEVELS),
            "axis_z_nm": [round(float(v), 4) for v in axis],
            "picture_z_nm": [round(float(v), 4) for v in picture_z],
            "frames": ordered,
        },
    )
    common.clean(worktree)
    common.log.info("wrote %d frames", len(ordered))


def main() -> None:
    """Run the command named on the command line."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("solve", "frames"))
    parser.add_argument("--work", type=Path, required=True, help="a folder outside the worktree")
    given = parser.parse_args()
    worktree, work = Path.cwd(), given.work.resolve()
    work.mkdir(parents=True, exist_ok=True)
    common.begin(worktree, COMMIT, "A2-1", keep=given.command == "solve")
    if given.command == "solve":
        solve(worktree, work)
    else:
        frames(worktree, work)


if __name__ == "__main__":
    main()
