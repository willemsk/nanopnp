"""VER-86, VER-87 (CON-01's NOTE): the electro-osmotic flow solved on tetrahedral meshes."""

from __future__ import annotations

import logging
import math
from functools import partial

import ngsolve as ngs
import numpy as np
import pytest
from netgen import occ

from nanopnp.geometry.pore import CylinderPore
from nanopnp.mesh.primitives import mesh_cylinder_pore, mesh_cylinder_pore_3d
from nanopnp.mesh.quality import check_tetrahedra, mesh_tetrahedra
from nanopnp.mesh.sizing import GRADING, PORE_3D_OPTIMISATION_STEPS
from nanopnp.numerics.iterative import SplitGmres
from nanopnp.numerics.measures import AXISYMMETRIC, PLANAR_3D, Measures
from nanopnp.physics.interface import ModelSolution, PhysicsModel
from nanopnp.physics.registry import create
from nanopnp.post import qoi
from nanopnp.post.indicator import axial_indicator, lumen_band
from tests.tier2.physics.test_electroosmosis import RADIUS_NM, exact_profile, stokes_flow

logger = logging.getLogger(__name__)

# VER-86: the closed form does not depend on z, so a short tube holds the claim.
LENGTH_NM, MAXH_NM = 0.5, 0.2
DIRECTIONS = 8
TUBE_TOLERANCE = 1e-3

# VER-87: a small charged pore, its 2D twin meshed to within 0.02 % of its own limit.
PORE = CylinderPore(pore_radius_nm=2.0, membrane_thickness_nm=6.0, reservoir_radius_nm=10.0)
CONCENTRATION_M = 1.0
BIAS_V = 0.025
SURFACE_CHARGE = -0.5
TWIN_MAXH_NM, TWIN_WALL_NM = 0.3, 0.0625
PORE_MAXH_NM = 2.5


def _tube(debye_length_nm: float) -> ngs.Mesh:
    body = occ.Cylinder(occ.Pnt(0, 0, 0), occ.Z, r=RADIUS_NM, h=LENGTH_NM)
    for face in body.faces:
        height = face.center[2]
        at_end = abs(height) < 1e-9 or abs(height - LENGTH_NM) < 1e-9
        face.name = "end" if at_end else "wall"
        if not at_end:
            face.maxh = min(MAXH_NM, debye_length_nm / 4.0)
    mesh = ngs.Mesh(
        occ.OCCGeometry(body).GenerateMesh(
            maxh=MAXH_NM, grading=GRADING, optsteps3d=PORE_3D_OPTIMISATION_STEPS
        )
    )
    where = f"a {RADIUS_NM:g} nm x {LENGTH_NM:g} nm tube"
    check_tetrahedra(*mesh_tetrahedra(mesh, where=where), where=where)
    mesh.Curve(2)
    return mesh


@pytest.mark.parametrize(
    ("debye_length_nm", "regime"),
    [
        pytest.param(2.0, "thick double layer, kappa a = 1", id="thick"),
        pytest.param(0.2, "thin double layer, kappa a = 10", marks=pytest.mark.ci, id="thin"),
    ],
)
def test_ver86_rice_and_whitehead_profile_on_a_3d_tube(debye_length_nm: float, regime: str) -> None:
    mesh = _tube(debye_length_nm)
    # The ends fix the transverse velocity and leave the axial one natural: the
    # closed form has no axial gradient there.
    velocity_space = ngs.VectorH1(
        mesh, order=2, dirichlet="wall", dirichletx="end", dirichlety="end"
    )
    velocity, pressure = stokes_flow(mesh, PLANAR_3D, debye_length_nm, velocity_space)

    # The wall's own point is dropped: there the closed form and no-slip are both zero.
    radii = np.linspace(0.0, RADIUS_NM, 41)[:-1]
    exact = exact_profile(radii, debye_length_nm)
    midplane = 0.5 * LENGTH_NM
    worst_profile, worst_transverse, worst_pressure = 0.0, 0.0, 0.0
    for k in range(DIRECTIONS):
        angle = 2.0 * math.pi * k / DIRECTIONS
        values = np.array(
            [
                velocity(mesh(float(r * math.cos(angle)), float(r * math.sin(angle)), midplane))
                for r in radii
            ]
        )
        error = np.linalg.norm(values[:, 2] - exact) / np.linalg.norm(exact)
        assert error < TUBE_TOLERANCE, (
            f"{regime}, direction {k} of {DIRECTIONS}: relative profile error {error:.3g} against "
            f"{TUBE_TOLERANCE:g}"
        )
        transverse = np.hypot(values[:, 0], values[:, 1]).max() / np.abs(exact).max()
        assert transverse < TUBE_TOLERANCE, (
            f"{regime}, direction {k} of {DIRECTIONS}: a transverse velocity of "
            f"{transverse:.3g} of the largest axial speed; the exact flow is purely axial"
        )
        half = 0.5 * RADIUS_NM
        x, y = half * math.cos(angle), half * math.sin(angle)
        for height in (0.0, midplane, LENGTH_NM):
            value = abs(pressure(mesh(x, y, height)))
            assert value < TUBE_TOLERANCE, (
                f"{regime}, direction {k} of {DIRECTIONS}, z = {height:g} nm: |p| = {value:.3g}; "
                f"electro-osmosis in a uniform tube develops no pressure"
            )
            worst_pressure = max(worst_pressure, value)
        worst_profile = max(worst_profile, error)
        worst_transverse = max(worst_transverse, transverse)

    logger.info(
        "%s: %d tetrahedra, %d unknowns; worst profile error %.2e, transverse %.2e, |p| %.2e",
        regime,
        mesh.ne,
        velocity.space.ndof + pressure.space.ndof,
        worst_profile,
        worst_transverse,
        worst_pressure,
    )


def _potential(mesh: ngs.Mesh, model: PhysicsModel) -> ngs.CoefficientFunction:
    return mesh.BoundaryCF({"cis": 0.0, "trans": BIAS_V / model.scales.potential_V})


def _quantities(solution: ModelSolution, measures: Measures) -> qoi.QuantitiesOfInterest:
    lower, upper = lumen_band(PORE)
    indicator = axial_indicator(solution.space.mesh, lower_nm=lower, upper_nm=upper)
    return qoi.extract(solution, measures, indicator, bias_V=BIAS_V)


@pytest.fixture(scope="module")
def twin() -> qoi.QuantitiesOfInterest:
    mesh = mesh_cylinder_pore(PORE, maxh_nm=TWIN_MAXH_NM, wall_h_nm=TWIN_WALL_NM)
    model = create(
        "pnp-ns", concentration_M=CONCENTRATION_M, solid_permittivities={"membrane": 1.0e-6}
    )
    solution = model.solve(
        mesh,
        AXISYMMETRIC,
        potential_values=_potential(mesh, model),
        surface_charge=ngs.CF(SURFACE_CHARGE),
    )
    return _quantities(solution, AXISYMMETRIC)


@pytest.mark.parametrize(
    ("wall_h_nm", "current_tolerance", "flow_tolerance"),
    [
        pytest.param(0.5, 1.0e-2, 2.0e-2, marks=pytest.mark.ci, id="coarse"),
        pytest.param(0.25, 5.0e-3, 1.0e-2, marks=pytest.mark.slow, id="fine"),
    ],
)
def test_ver87_a_charged_pores_flow_in_3d_matches_its_axisymmetric_twin(
    twin: qoi.QuantitiesOfInterest,
    wall_h_nm: float,
    current_tolerance: float,
    flow_tolerance: float,
) -> None:
    mesh = mesh_cylinder_pore_3d(PORE, maxh_nm=PORE_MAXH_NM, wall_h_nm=wall_h_nm)
    model = create("pnp-ns", concentration_M=CONCENTRATION_M)
    solution = model.solve(
        mesh,
        PLANAR_3D,
        potential_values=_potential(mesh, model),
        surface_charge=ngs.CF(SURFACE_CHARGE),
        solver=partial(SplitGmres, measures=PLANAR_3D, osmotic=model.osmotic_screening),
    )
    quantities = _quantities(solution, PLANAR_3D)
    assert quantities.agreement is not None, "the two current routes must be cross-checked"
    assert quantities.eof_m3_s is not None, "a flow model reports its flow rate"
    assert twin.eof_m3_s is not None
    assert set(quantities.currents_A) == set(twin.currents_A) == {"Na+", "Cl-"}

    # Each ion's current is held as well as the total: the flow moves the ions'
    # currents by 2 to 3 % and the total by 0.05 %.
    pairs = {
        "the total current": (quantities.current_A, twin.current_A, current_tolerance),
        **{
            f"the {ion} current": (
                quantities.currents_A[ion],
                twin.currents_A[ion],
                current_tolerance,
            )
            for ion in twin.currents_A
        },
        "the flow rate": (quantities.eof_m3_s, twin.eof_m3_s, flow_tolerance),
    }
    differences = {
        name: measured / expected - 1.0 for name, (measured, expected, _) in pairs.items()
    }
    newton = solution.newton
    logger.info(
        "wall %.3g nm: %d unknowns, %d Newton iterations, routes agree to %.2e; %s",
        wall_h_nm,
        solution.space.ndof,
        newton.iterations if newton else -1,
        quantities.agreement.relative_difference,
        ", ".join(f"{name} {100.0 * value:+.3f} %" for name, value in differences.items()),
    )
    for name, (measured, expected, tolerance) in pairs.items():
        assert abs(differences[name]) < tolerance, (
            f"{name}: {measured:.6e} in 3D against the twin's {expected:.6e}, "
            f"{100.0 * differences[name]:+.3f} % against a tolerance of {100.0 * tolerance:g} %"
        )
