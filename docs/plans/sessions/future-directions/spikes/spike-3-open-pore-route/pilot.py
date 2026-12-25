"""The pilot of Spike 3: it settles the mesh, the shells and the reference error."""

from __future__ import annotations

import json
import logging
import multiprocessing
import time
from collections.abc import Sequence
from concurrent.futures import ProcessPoolExecutor
from itertools import pairwise
from typing import Any

import ngsolve as ngs
from blocked_pore import (
    BASE_MESH,
    OTHER_SHELLS_NM,
    PORE_RADIUS_NM,
    POSITIONS_NM,
    RATIOS,
    RESERVOIR_RADIUS_NM,
    RESULTS,
    SHELLS_NM,
    Condition,
    Task,
    analyte_forces,
    library_commit,
    run_all,
    script_arguments,
    solve,
    sphere_mesh,
    start_logging,
    write_table,
)
from marks import KT_PN_NM, landscape

from nanopnp.core.errors import NanopnpError
from nanopnp.geometry.analyte import SphereBody

logger = logging.getLogger(__name__)

# The brief's three more points: the ratio, the position in nm and the charge in e, at +50 mV.
POINTS = ((0.7, 6.5, -4.0), (0.2, 0.0, -8.0), (0.1, 0.0, -4.0))


def _tasks() -> list[Task]:
    halved, reservoir = BASE_MESH.halved(), 2.0 * RESERVOIR_RADIUS_NM
    tasks: list[Task] = []
    for sizes, note in ((halved, "halved"), (BASE_MESH, "base")):
        tasks += [Task(r, z, 0.05, q, sizes, note=note) for r, z, q in POINTS]
        tasks += [Task(0.5, z, 0.05, -4.0, sizes, note=note) for z in POSITIONS_NM]
        tasks.append(Task(0.0, 0.0, 0.05, 0.0, sizes, note=note))
    tasks += [
        Task(r, z, 0.05, q, BASE_MESH, reservoir, note="reservoir doubled") for r, z, q in POINTS
    ]
    tasks.append(Task(0.0, 0.0, 0.05, 0.0, BASE_MESH, reservoir, note="reservoir doubled"))
    return tasks


def _shell_records(ratio: float, z_nm: float) -> list[dict[str, Any]]:
    ngs.SetNumThreads(1)
    started = time.process_time()
    mesh = sphere_mesh(BASE_MESH, body=SphereBody(ratio * PORE_RADIUS_NM, z_nm))
    solved = solve(mesh, Condition(0.05, -4.0))
    rows: list[dict[str, Any]] = []
    for shell in (SHELLS_NM[ratio], *OTHER_SHELLS_NM[ratio]):
        row: dict[str, Any] = {
            "ratio": ratio,
            "z_nm": z_nm,
            "shell_inner_nm": shell[0],
            "shell_outer_nm": shell[1],
            "chosen": int(shell == SHELLS_NM[ratio]),
        }
        try:
            found = analyte_forces(solved, shell)
            assert found.agreement is not None
            row |= {
                "status": "ok",
                "F_pN": found.total_N * 1e12,
                "F_routes_pN": found.agreement.total_difference_N * 1e12,
            }
        except NanopnpError as error:
            row |= {"status": type(error).__name__, "F_pN": "", "F_routes_pN": ""}
        rows.append(row)
    rows[0]["cpu_s"] = time.process_time() - started
    return rows


def _pick(records: Sequence[dict[str, Any]], note: str, **match: float) -> dict[str, Any]:
    found = [
        each
        for each in records
        if each["note"] == note and all(each[name] == value for name, value in match.items())
    ]
    if len(found) != 1:
        raise LookupError(f"{len(found)} records match {note} {match}")
    return found[0]


def _summary(records: Sequence[dict[str, Any]]) -> dict[str, Any]:
    opened = {
        note: _pick(records, note, ratio=0.0)["current_pA"]
        for note in ("base", "halved", "reservoir doubled")
    }

    def curve(note: str) -> list[float]:
        forces = [
            _pick(records, note, ratio=0.5, z_nm=z, charge_e=-4.0)["F_pN"] for z in POSITIONS_NM
        ]
        return landscape(POSITIONS_NM, forces)

    base, halved = curve("base"), curve("halved")
    moved = [abs(fine - coarse) for coarse, fine in zip(base, halved, strict=True)]
    points = []
    for ratio, z, charge in POINTS:
        key = {"ratio": ratio, "z_nm": z, "charge_e": charge}
        coarse, fine, wide = (
            _pick(records, note, **key) for note in ("base", "halved", "reservoir doubled")
        )

        def blockade(record: dict[str, Any], note: str) -> float:
            return 1.0 - float(record["current_pA"]) / float(opened[note])

        points.append(
            key
            | {
                "F_pN": coarse["F_pN"],
                "F_halved_pN": fine["F_pN"],
                "halving_moves_F_pN": abs(fine["F_pN"] - coarse["F_pN"]),
                "blockade": blockade(coarse, "base"),
                "blockade_halved": blockade(fine, "halved"),
                "halving_moves_blockade": abs(blockade(fine, "halved") - blockade(coarse, "base")),
                "F_reservoir_doubled_pN": wide["F_pN"],
                "doubling_moves_F_rel": abs(wide["F_pN"] / coarse["F_pN"] - 1.0),
            }
        )
    widest = max(each["F_routes_pN"] for each in records if each["ratio"])
    return {
        "nanopnp_commit": library_commit(),
        "mesh_nm": [BASE_MESH.maxh_nm, BASE_MESH.wall_h_nm, BASE_MESH.analyte_h_nm],
        "shells_nm": {str(ratio): list(shell) for ratio, shell in SHELLS_NM.items()},
        "kT_pN_nm": KT_PN_NM,
        "open_current_pA": opened,
        "landscape_0.5_-4e_50mV_kT": {"z_nm": list(POSITIONS_NM), "base": base, "halved": halved},
        "halving_moves_landscape_kT": max(moved),
        "points": points,
        "widest_route_difference_pN": widest,
        "core_hours": sum(each["cpu_s"] for each in records) / 3600.0,
        "met": {
            "routes within 0.1 pN": widest <= 0.1,
            "landscape within 0.1 kT": max(moved) <= 0.1,
            "force within 0.03 pN": all(p["halving_moves_F_pN"] <= 0.03 for p in points),
            "blockade within 0.001": all(p["halving_moves_blockade"] <= 0.001 for p in points),
            "reservoir within 2 %": all(p["doubling_moves_F_rel"] <= 0.02 for p in points),
        },
    }


def main() -> None:
    """Run the pilot and write its records, its shells and its summary."""
    start_logging()
    options = script_arguments(__doc__ or "")
    poses = [(ratio, z) for ratio in RATIOS for z in (0.0, 6.5)]
    context = multiprocessing.get_context("spawn")
    with ProcessPoolExecutor(max_workers=options.workers, mp_context=context) as pool:
        tried = list(pool.map(_shell_records, *zip(*poses, strict=True)))
    write_table(RESULTS / "pilot-shells.csv", [row for rows in tried for row in rows])
    logger.info("shells tried at %d poses", len(poses))
    records = run_all(_tasks(), log=options.log, workers=options.workers)
    write_table(RESULTS / "pilot.csv", records)
    failed = [each for each in records if each["status"] != "ok"]
    for each in failed:
        logger.error("%s at %s: %s", each["status"], each["note"], each["detail"])
    assert all(a < b for a, b in pairwise(POSITIONS_NM))
    if not failed:
        summary = _summary(records)
        (RESULTS / "pilot.json").write_text(json.dumps(summary, indent=2) + "\n")
        logger.info("%s", json.dumps(summary["met"]))


if __name__ == "__main__":
    main()
