"""The readings of Spike 3 made after its independent check, and the pipeline's mesh gates."""

from __future__ import annotations

import json
import logging
import math
import multiprocessing
from collections.abc import Sequence
from concurrent.futures import ProcessPoolExecutor
from typing import Any

import ngsolve as ngs
import numpy as np
from blocked_pore import (
    BASE_MESH,
    CONCENTRATION_M,
    PORE_RADIUS_NM,
    POSITIONS_NM,
    RATIOS,
    RESULTS,
    Condition,
    conditions_at,
    library_commit,
    read_table,
    sphere_mesh,
    start_logging,
    write_table,
)
from compare import FORCE_ROUTES, UNCHARGED, Tables
from marks import KT_PN_NM, landscape
from open_pore_routes import FLUID, bulk_debye_length_nm, electrolyte, henry_function, lone_sphere
from scipy.interpolate import CubicSpline

from nanopnp.core.errors import NanopnpError
from nanopnp.geometry.analyte import SphereBody
from nanopnp.mesh.adapter import from_ngsolve
from nanopnp.mesh.generate import check_wall_size, wall_statistics
from nanopnp.mesh.quality import check_radii
from nanopnp.numerics.gates import FieldSampler, WallDistanceGate
from nanopnp.numerics.measures import AXISYMMETRIC
from nanopnp.physics.distance import wall_distance

logger = logging.getLogger(__name__)

WORKERS = 4

# The distance from the lone sphere's surface over which its cloud's decay is read, in nm.
DECAY_NM = (1.5, 5.0)


def gate(pose: tuple[float, float]) -> dict[str, Any]:
    """Run the wall-distance, wall-size and radius gates on one of the reference's meshes."""
    ngs.SetNumThreads(1)
    ratio, z_nm = pose
    body = SphereBody(ratio * PORE_RADIUS_NM, z_nm) if ratio else None
    mesh = sphere_mesh(BASE_MESH, body=body)
    data = from_ngsolve(mesh)
    walls = wall_statistics(data, BASE_MESH.wall_h_nm)
    distance = wall_distance(mesh, "wall", order=AXISYMMETRIC.element_order)
    sampler = FieldSampler.shared(mesh, materials=FLUID)
    found = WallDistanceGate(sampler, distance, "Refine the mesh at the wall.")
    measured = found.measure()
    status = "pass"
    try:
        found.check()
        check_wall_size(walls)
        check_radii(data)
    except NanopnpError as error:
        status = f"{type(error).__name__}: {' '.join(str(error).split())[:200]}"
    return {
        "ratio": ratio,
        "z_nm": z_nm,
        "gates": status,
        "smallest_distance_nm": measured.minimum_nm,
        "negative_fraction": measured.negative_fraction,
        "distance_samples": measured.samples,
        "wall_mean_over_target": walls.mean_ratio,
        "wall_longest_over_target": walls.max_ratio,
        "smallest_vertex_radius_nm": float(data.vertices[:, 0].min()),
    }


def _pointwise(tables: Tables, ratio: float) -> dict[str, Any]:
    """Return the relative error of the charge's part at each position, and its extremes."""
    flow = np.array(tables.curve(ratio, UNCHARGED, "F"))
    errors = {}
    for each in conditions_at(ratio):
        if each.bias_V != UNCHARGED.bias_V or each == UNCHARGED:
            continue
        true = np.array(tables.curve(ratio, each, "F")) - flow
        found = np.array(tables.curve(ratio, each, "charge"))
        errors[each] = found / true - 1.0
    pooled = [
        (float(value), z, each.label)
        for each, values in errors.items()
        for value, z in zip(values, POSITIONS_NM, strict=True)
    ]
    return {
        "least": min(pooled),
        "largest": max(pooled),
        "by_condition": {each.label: values.tolist() for each, values in errors.items()},
    }


def _blockades(tables: Tables, ratio: float, condition: Condition) -> np.ndarray:
    return np.array(
        [float(tables.reference(ratio, condition, z)["blockade"]) for z in POSITIONS_NM]
    )


def _parity(tables: Tables, ratio: float) -> dict[str, Any]:
    """Return the even and odd parts of the blockade the charge adds at +50 mV, by position."""
    bare = _blockades(tables, ratio, UNCHARGED)
    parts = {}
    for each in conditions_at(ratio):
        if each.bias_V != UNCHARGED.bias_V or each == UNCHARGED:
            continue
        added = _blockades(tables, ratio, each) - bare
        mirrored = added[::-1]
        half = slice(POSITIONS_NM.index(0.0), None)
        parts[each.label] = {
            "z_nm": list(POSITIONS_NM[half]),
            "even": (0.5 * (added + mirrored))[half].tolist(),
            "odd": (0.5 * (added - mirrored))[half].tolist(),
        }
    return parts


def _spline_landscape(forces_pN: Sequence[float], ends: str) -> np.ndarray:
    curve = CubicSpline(POSITIONS_NM, forces_pN, bc_type=ends).antiderivative()(POSITIONS_NM)
    return np.asarray(-(curve - curve[0]) / KT_PN_NM)


def _quadrature(tables: Tables, ratio: float, condition: Condition) -> dict[str, Any]:
    """Return the largest landscape difference by the brief's rule and by a cubic spline."""
    reference = tables.curve(ratio, condition, "F")
    found = {}
    for route in FORCE_ROUTES:
        other = tables.curve(ratio, condition, route)
        plain = np.subtract(landscape(POSITIONS_NM, other), landscape(POSITIONS_NM, reference))
        found[route] = {"trapezoidal_kT": float(np.abs(plain).max())}
        for ends in ("not-a-knot", "natural"):
            smooth = _spline_landscape(other, ends) - _spline_landscape(reference, ends)
            found[route][f"spline_{ends}_kT"] = float(np.abs(smooth).max())
    return found


def _screening() -> dict[str, Any]:
    """Return the classical Debye length, the model's own, and Henry's function with each.

    The corrections scale the mobility and the diffusivity apart, so a small potential moves the
    ions by ``mu V_T / D`` of the ideal response, and the length grows by the root of its inverse.
    """
    fluid = electrolyte()
    response = [
        float(
            fluid.mobility(ion.name, CONCENTRATION_M, math.inf)
            / ion.mobility_0
            / (fluid.diffusivity(ion.name, CONCENTRATION_M, math.inf) / ion.diffusivity_0)
        )
        for ion in fluid.species
    ]
    classical = bulk_debye_length_nm()
    own = classical / math.sqrt(sum(response) / len(response))
    sphere = lone_sphere(0.3 * PORE_RADIUS_NM, -4.0)
    away = sphere.shell_nm - sphere.radius_nm
    inside = (away >= DECAY_NM[0]) & (away <= DECAY_NM[1])
    decay = np.log(sphere.shell_nm[inside] * np.abs(sphere.cloud_C_m3[inside]))
    slope = float(np.polyfit(sphere.shell_nm[inside], decay, 1)[0])
    return {
        "classical_nm": classical,
        "model_nm": own,
        "read_from_the_cloud_at_0.3_nm": -1.0 / slope,
        "henry_f_model_over_classical": {
            f"{ratio:g}": henry_function(ratio * PORE_RADIUS_NM / own)
            / henry_function(ratio * PORE_RADIUS_NM / classical)
            for ratio in RATIOS
        },
    }


def main() -> None:
    """Write the readings and the gates' table; no mark and no earlier result is touched."""
    start_logging()
    poses = [(0.0, 0.0)] + [(ratio, z) for ratio in RATIOS for z in POSITIONS_NM]
    context = multiprocessing.get_context("spawn")
    with ProcessPoolExecutor(max_workers=WORKERS, mp_context=context) as pool:
        gated = list(pool.map(gate, poses))
    write_table(RESULTS / "gates.csv", gated)
    logger.info("%d meshes, %d pass", len(gated), sum(row["gates"] == "pass" for row in gated))

    ngs.SetNumThreads(1)
    tables = Tables(read_table(RESULTS / "reference.csv"), read_table(RESULTS / "routes.csv"))
    readings = {
        "nanopnp_commit": library_commit(),
        "charge_part_error_by_position": {f"{r:g}": _pointwise(tables, r) for r in RATIOS},
        "blockade_added_by_the_charge": {f"{r:g}": _parity(tables, r) for r in RATIOS},
        "landscape_at_0.3_100mV_-4e": _quadrature(tables, 0.3, Condition(0.1, -4.0)),
        "screening": _screening(),
    }
    (RESULTS / "after-check.json").write_text(json.dumps(readings, indent=2) + "\n")


if __name__ == "__main__":
    main()
