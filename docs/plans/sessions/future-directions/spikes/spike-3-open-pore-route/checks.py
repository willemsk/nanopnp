"""The checks of Spike 3 that come before any comparison of a route with the reference."""

from __future__ import annotations

import json
import logging
import multiprocessing
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

import ngsolve as ngs
from blocked_pore import (
    BASE_MESH,
    PORE_RADIUS_NM,
    RESULTS,
    SHELLS_NM,
    Condition,
    MeshSizes,
    analyte_forces,
    library_commit,
    script_arguments,
    solve,
    sphere_mesh,
    start_logging,
)
from marks import check_the_marks
from open_pore_routes import (
    CURRENT_ROUTES,
    Carried,
    LoneSphere,
    OpenPore,
    carry,
    force_routes,
    henry_function,
    load,
    lone_sphere,
    solve_open_pore,
    stokes_drag_N_s_m,
    store,
    transfer_errors,
    tube_mesh,
    unit_solve,
)

from nanopnp.geometry.analyte import SphereBody

logger = logging.getLogger(__name__)

# The brief's drags, over 6 pi eta a, and its bound.
TUBE_DRAGS = {0.3: 2.37, 0.5: 5.95}
TUBE_BOUND = 0.02
# Haberman & Sayre, David Taylor Model Basin Report 1143 (1958), Table 1, "Exact Theory": a rigid
# sphere moving in still liquid in an infinite tube. https://dome.mit.edu/handle/1721.3/48988
HABERMAN_SAYRE = {0.1: 1.263, 0.2: 1.680, 0.3: 2.371, 0.5: 5.970, 0.7: 24.955}

# The brief's values of f and of 2f/3; the latter are the Tier 2 evidence's, to its digits.
HENRY_LIMITS = {0.01: 1.0, 1000.0: 1.5}
HENRY_SCALED = {0.50: 0.676, 2.08: 0.711, 16.47: 0.885}

RECIPROCAL_BOUND = 0.02
# The poses, a ratio and a position in nm, at which every size of the routes is halved.
RESOLUTION_POSES = ((0.1, 0.0), (0.3, 6.5), (0.5, -4.0), (0.7, -6.5))
BIAS_V, CHARGE_E = 0.05, -4.0


def _tube(ratio: float) -> dict[str, float]:
    ngs.SetNumThreads(1)
    unit = unit_solve(tube_mesh(ratio), 1.0, held="wall", enclosed=True)
    drag = unit.drag_N_s_m / stokes_drag_N_s_m(ratio * PORE_RADIUS_NM)
    return {
        "ratio": ratio,
        "drag_over_stokes": drag,
        "haberman_sayre": HABERMAN_SAYRE[ratio],
        "from_haberman_sayre": drag / HABERMAN_SAYRE[ratio] - 1.0,
    }


def _reciprocal() -> dict[str, float]:
    ngs.SetNumThreads(1)
    ratio = 0.3
    mesh = sphere_mesh(BASE_MESH, body=SphereBody(ratio * PORE_RADIUS_NM, 0.0))
    solved = solve(mesh, Condition(BIAS_V, CHARGE_E))
    solution = solved.solution
    measured = analyte_forces(solved, SHELLS_NM[ratio])
    own = Carried(
        potential=solution.potential,
        velocity=solution.velocity,
        concentrations={name: solution.concentration(name) for name in solution.model.species},
        distance_nm=solved.distance_nm,
    )
    scales = solution.model.scales
    unit = unit_solve(mesh, own.viscosity(scales))
    work_N = unit.work_N(own.charge_density(scales) * own.field_V_m(scales))
    return {
        "ratio": ratio,
        "z_nm": 0.0,
        "bias_mV": BIAS_V * 1e3,
        "charge_e": CHARGE_E,
        "F_hd_pN": measured.forces.hd_N * 1e12,
        "work_pN": work_N * 1e12,
        "relative_difference": work_N / measured.forces.hd_N - 1.0,
    }


def _open(sizes: MeshSizes) -> OpenPore:
    ngs.SetNumThreads(1)
    return solve_open_pore(BIAS_V, sizes)


def _alone(ratio: float, refine: float) -> LoneSphere:
    ngs.SetNumThreads(1)
    return lone_sphere(ratio * PORE_RADIUS_NM, CHARGE_E, refine=refine)


def _routes_at(
    path: Path, sizes: MeshSizes, pose: tuple[float, float], lone: LoneSphere
) -> dict[str, float]:
    ngs.SetNumThreads(1)
    pore = load(path)[BIAS_V]
    body = SphereBody(pose[0] * PORE_RADIUS_NM, pose[1])
    mesh = sphere_mesh(sizes, body=body)
    carried = carry(pore, mesh)
    flow_rate, drop = transfer_errors(pore, carried)
    unit = unit_solve(mesh, carried.viscosity(pore.scales))
    parts = force_routes(pore, carried, unit, body, lone)
    return {
        "gamma_over_stokes": unit.drag_N_s_m / stokes_drag_N_s_m(body.radius_nm),
        "O1_pN": parts.O1_N * 1e12,
        "O2_pN": parts.O2_N * 1e12,
        "flow_O1_pN": parts.flow_O1_N * 1e12,
        "flow_O2_pN": parts.flow_O2_N * 1e12,
        "charge_pN": parts.charge_N * 1e12,
        "charge_diagnostic_pN": parts.charge_diagnostic_N * 1e12,
        **{name: route(pore, body) for name, route in CURRENT_ROUTES.items()},
        "flow_rate_lost": flow_rate,
        "lumen_drop_lost": drop,
    }


def _halving(
    pose: tuple[float, float], base: dict[str, float], halved: dict[str, float]
) -> dict[str, Any]:
    """Return what halving every size changes; no route's own force is written here.

    The pilot has shown some of the reference's forces, and the comparison comes later.
    """
    lost = ("flow_rate_lost", "lumen_drop_lost")
    return {
        "ratio": pose[0],
        "z_nm": pose[1],
        "relative_change": {
            name: halved[name] / base[name] - 1.0 for name in base if name not in lost
        },
        "lost_by_the_transfer": {name: [base[name], halved[name]] for name in lost},
    }


def _passed(report: dict[str, Any]) -> dict[str, bool]:
    tubes = {each["ratio"]: each["drag_over_stokes"] for each in report["tube"]}
    transfers = [
        abs(error)
        for each in report["resolution"]
        for errors in each["lost_by_the_transfer"].values()
        for error in errors
    ]
    return {
        "tube drag within 2 %": all(
            abs(tubes[ratio] / drag - 1.0) <= TUBE_BOUND for ratio, drag in TUBE_DRAGS.items()
        ),
        "reciprocal force within 2 %": abs(report["reciprocal"]["relative_difference"])
        <= RECIPROCAL_BOUND,
        "Henry's limits within 1 %": all(
            abs(henry_function(x) / f - 1.0) <= 0.01 for x, f in HENRY_LIMITS.items()
        ),
        "Henry's scaled values to three digits": all(
            round(2.0 * henry_function(x) / 3.0, 3) == f for x, f in HENRY_SCALED.items()
        ),
        "transfer within 0.5 %": max(transfers) <= 0.005,
        "the marks read made-up data as the brief does": all(report["marks"].values()),
    }


def main() -> None:
    """Run every check and write its output; the exit status is 1 where one fails."""
    start_logging()
    options = script_arguments(__doc__ or "")
    started = time.perf_counter()
    context = multiprocessing.get_context("spawn")
    base, halved = BASE_MESH, BASE_MESH.halved()
    paths = {name: options.log.with_suffix(f".{name}.pickle") for name in ("base", "halved")}
    with ProcessPoolExecutor(max_workers=options.workers, mp_context=context) as pool:
        opening = {
            "halved": pool.submit(_open, halved),
            "base": pool.submit(_open, base),
        }
        reciprocal = pool.submit(_reciprocal)
        ratios = [ratio for ratio, _ in RESOLUTION_POSES]
        resting = {
            (name, ratio): pool.submit(_alone, ratio, refine)
            for name, refine in (("halved", 0.5), ("base", 1.0))
            for ratio in ratios
        }
        tubes = [pool.submit(_tube, ratio) for ratio in HABERMAN_SAYRE]
        for name, future in opening.items():
            store(paths[name], {BIAS_V: future.result()})
        found = {
            (name, pose): pool.submit(
                _routes_at, paths[name], sizes, pose, resting[name, pose[0]].result()
            )
            for name, sizes in (("base", base), ("halved", halved))
            for pose in RESOLUTION_POSES
        }
        report: dict[str, Any] = {
            "nanopnp_commit": library_commit(),
            "tube": [each.result() for each in tubes],
            "reciprocal": reciprocal.result(),
            "henry": [
                {"kappa_a": x, "f": henry_function(x), "2f/3": 2.0 * henry_function(x) / 3.0}
                for x in (*HENRY_LIMITS, *HENRY_SCALED)
            ],
            "lone_spheres": [
                {
                    "ratio": ratio,
                    "charge_e": CHARGE_E,
                    "mesh": name,
                    "zeta_mV": each.result().zeta_V * 1e3,
                    "cloud_charge_e": each.result().cloud_charge_e,
                }
                for (name, ratio), each in resting.items()
            ],
            "resolution": [
                _halving(pose, found["base", pose].result(), found["halved", pose].result())
                for pose in RESOLUTION_POSES
            ],
            "marks": check_the_marks(),
        }
    report["passed"] = _passed(report)
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "checks.json").write_text(json.dumps(report, indent=2) + "\n")
    for name, passed in report["passed"].items():
        logger.info("%s: %s", "pass" if passed else "FAIL", name)
    logger.info("%.0f s", time.perf_counter() - started)
    sys.exit(0 if all(report["passed"].values()) else 1)


if __name__ == "__main__":
    main()
