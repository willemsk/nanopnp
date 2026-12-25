"""Every route of Spike 3 at every position and condition, from the open pore's fields alone."""

from __future__ import annotations

import logging
import multiprocessing
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

import ngsolve as ngs
from blocked_pore import (
    BASE_MESH,
    BIASES_V,
    PORE_RADIUS_NM,
    POSITIONS_NM,
    RATIOS,
    RESULTS,
    conditions_at,
    script_arguments,
    sphere_mesh,
    start_logging,
    write_table,
)
from open_pore_routes import (
    CURRENT_ROUTES,
    VISCOSITY_BIAS_V,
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
    unit_solve,
)

from nanopnp.geometry.analyte import SphereBody

logger = logging.getLogger(__name__)

# The brief's bound on what the transfer may lose of the flow rate and of the lumen's drop.
TRANSFER_BOUND = 0.005

_LONE: dict[tuple[float, float], LoneSphere] = {}
_PORES: dict[float, OpenPore] = {}


def _start(path: Path, lone: dict[tuple[float, float], LoneSphere]) -> None:
    ngs.SetNumThreads(1)
    _PORES.update(load(path))
    _LONE.update(lone)


def _open(bias_V: float) -> tuple[OpenPore, float]:
    ngs.SetNumThreads(1)
    started = time.process_time()
    return solve_open_pore(bias_V), time.process_time() - started


def _alone(key: tuple[float, float]) -> tuple[LoneSphere, float]:
    ngs.SetNumThreads(1)
    started = time.process_time()
    return lone_sphere(key[0] * PORE_RADIUS_NM, key[1]), time.process_time() - started


def _position(pose: tuple[float, float]) -> list[dict[str, Any]]:
    ratio, z_nm = pose
    started = time.process_time()
    body = SphereBody(ratio * PORE_RADIUS_NM, z_nm)
    mesh = sphere_mesh(BASE_MESH, body=body)
    carried = {bias: carry(pore, mesh) for bias, pore in _PORES.items()}
    lost = {bias: transfer_errors(_PORES[bias], each) for bias, each in carried.items()}
    if max(abs(error) for pair in lost.values() for error in pair) > TRANSFER_BOUND:
        raise RuntimeError(f"The transfer at ratio {ratio}, z = {z_nm} nm loses {lost}.")
    slow = _PORES[VISCOSITY_BIAS_V]
    unit = unit_solve(mesh, carried[VISCOSITY_BIAS_V].viscosity(slow.scales))
    rows: list[dict[str, Any]] = []
    for condition in conditions_at(ratio):
        pore = _PORES[condition.bias_V]
        lone = _LONE.get((ratio, condition.charge_e))
        parts = force_routes(pore, carried[condition.bias_V], unit, body, lone)
        rows.append(
            {
                "ratio": ratio,
                "radius_nm": body.radius_nm,
                "z_nm": z_nm,
                "bias_mV": condition.bias_V * 1e3,
                "charge_e": condition.charge_e,
                "O1_pN": parts.O1_N * 1e12,
                "O2_pN": parts.O2_N * 1e12,
                "flow_O1_pN": parts.flow_O1_N * 1e12,
                "flow_O2_pN": parts.flow_O2_N * 1e12,
                "charge_pN": parts.charge_N * 1e12,
                "charge_diagnostic_pN": parts.charge_diagnostic_N * 1e12,
                "gamma_N_s_m": parts.drag_N_s_m,
                "gamma_over_stokes": parts.drag_N_s_m / stokes_drag_N_s_m(body.radius_nm),
                "mean_u_z_m_s": parts.mean_velocity_m_s,
                "mean_E_z_V_m": parts.mean_field_V_m,
            }
            | {name: route(pore, body) for name, route in CURRENT_ROUTES.items()}
            | {
                "flow_rate_lost": lost[condition.bias_V][0],
                "lumen_drop_lost": lost[condition.bias_V][1],
            }
        )
    rows[0]["cpu_s"] = time.process_time() - started
    return rows


def main() -> None:
    """Solve the open pore and the lone spheres, then every unit solve, and write the routes."""
    start_logging()
    options = script_arguments(__doc__ or "")
    context = multiprocessing.get_context("spawn")
    keys = [
        (ratio, charge)
        for ratio in RATIOS
        for charge in sorted({each.charge_e for each in conditions_at(ratio)})
        if charge != 0.0
    ]
    with ProcessPoolExecutor(max_workers=options.workers, mp_context=context) as pool:
        opening = pool.map(_open, BIASES_V)
        resting = pool.map(_alone, keys)
        opened = dict(zip(BIASES_V, opening, strict=True))
        alone = dict(zip(keys, resting, strict=True))
    pores = {bias: pore for bias, (pore, _) in opened.items()}
    fields = options.log.with_suffix(".pickle")
    store(fields, pores)
    write_table(
        RESULTS / "open-pore.csv",
        [
            {
                "bias_mV": bias * 1e3,
                "current_pA": pore.current_A * 1e12,
                "eof_nm3_ns": pore.eof_m3_s * 1e18,
                "lumen_drop_mV": pore.lumen_drop_V() * 1e3,
                "kappa_S_m": pore.conductivity_S_m(),
                "cpu_s": opened[bias][1],
            }
            for bias, pore in pores.items()
        ],
    )
    write_table(
        RESULTS / "lone-spheres.csv",
        [
            {
                "ratio": ratio,
                "radius_nm": sphere.radius_nm,
                "charge_e": charge,
                "ball_radius_nm": sphere.ball_radius_nm,
                "zeta_mV": sphere.zeta_V * 1e3,
                "kappa_a": sphere.kappa_a,
                "henry_f": henry_function(sphere.kappa_a),
                "mobility_m2_V_s": sphere.mobility_m2_V_s,
                "cloud_charge_e": sphere.cloud_charge_e,
                "cpu_s": seconds,
            }
            for (ratio, charge), (sphere, seconds) in alone.items()
        ],
    )
    logger.info("solved the open pore at %d biases and %d lone spheres", len(pores), len(alone))

    poses = [(ratio, z) for ratio in reversed(RATIOS) for z in POSITIONS_NM]
    lone = {key: sphere for key, (sphere, _) in alone.items()}
    with ProcessPoolExecutor(
        max_workers=options.workers, mp_context=context, initializer=_start, initargs=(fields, lone)
    ) as pool:
        rows = [row for found in pool.map(_position, poses) for row in found]
    rows.sort(key=lambda row: (row["ratio"], row["z_nm"]))
    write_table(RESULTS / "routes.csv", rows)
    spent = sum(seconds for _, seconds in [*opened.values(), *alone.values()])
    spent += sum(row.get("cpu_s", 0.0) for row in rows)
    logger.info("wrote %d rows; %.2f core-hours", len(rows), spent / 3600.0)


if __name__ == "__main__":
    main()
