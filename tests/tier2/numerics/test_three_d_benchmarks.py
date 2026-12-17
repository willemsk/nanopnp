"""VER-83, VER-84 (CON-01's NOTE): VER-13's and VER-17's closed forms on tetrahedral meshes."""

from __future__ import annotations

import logging
import math
from itertools import pairwise

import ngsolve as ngs
import pytest
from netgen import occ
from scipy.special import i0

from nanopnp.geometry.pore import CylinderPore
from nanopnp.mesh.primitives import mesh_cylinder_pore_3d
from nanopnp.numerics.iterative import SplitGmres
from nanopnp.numerics.measures import PLANAR_3D
from nanopnp.physics.pb import solve_pb_recorded
from nanopnp.physics.registry import create
from nanopnp.post import qoi
from nanopnp.post.indicator import axial_indicator, lumen_band
from tests.tier2.post.test_access_conductance import (
    BIAS_V,
    CONCENTRATION_M,
    MEMBRANE_THICKNESS_NM,
    PORE_RADIUS_NM,
    TOLERANCE,
    bulk_conductivity_S_m,
    maxwell_hall_conductance_S,
)

logger = logging.getLogger(__name__)

RADIUS, LENGTH, DEBYE, ZETA = 2.0, 1.0, 0.5, 1.0
SERIES_TERMS = 20

# VER-84: one reservoir, VER-17 holding the reservoir's claim in 2D.
RESERVOIR_RADIUS_NM = 50.0


def _cylinder(maxh: float) -> ngs.Mesh:
    body = occ.Cylinder(occ.Pnt(0, 0, 0), occ.Z, r=RADIUS, h=LENGTH)
    for face in body.faces:
        height = face.center[2]
        at_end = abs(height) < 1e-9 or abs(height - LENGTH) < 1e-9
        face.name = "end" if at_end else "wall"
    mesh = ngs.Mesh(occ.OCCGeometry(body).GenerateMesh(maxh=maxh))
    mesh.Curve(2)
    return mesh


def _closed_form() -> ngs.CoefficientFunction:
    # I0(x) = sum_k (x^2/4)^k / (k!)^2, by Horner in s = r^2 / (4 lambda_D^2).
    s = (ngs.x**2 + ngs.y**2) / (4 * DEBYE**2)
    total = ngs.CF(1.0)
    for k in range(SERIES_TERMS, 0, -1):
        total = 1.0 + s / (k * k) * total
    return ZETA * total / i0(RADIUS / DEBYE)


@pytest.mark.ci
def test_ver83_debye_huckel_on_a_3d_mesh_converges_at_order_three() -> None:
    exact = _closed_form()
    errors, sizes = [], []
    for maxh in (0.4, 0.2, 0.1):
        mesh = _cylinder(maxh)
        if not errors:
            expected = ZETA * i0(1.9 / DEBYE) / i0(RADIUS / DEBYE)
            assert exact(mesh(1.9, 0.0, 0.5)) == pytest.approx(expected, rel=1e-13)
        solution = solve_pb_recorded(
            mesh,
            PLANAR_3D,
            debye_length_nm=DEBYE,
            dirichlet="wall",
            boundary_values=ngs.CF(ZETA),
            nonlinear=False,
        )[0]
        error = PLANAR_3D.integrate((solution - exact) ** 2, mesh, extra_order=3)
        scale = PLANAR_3D.integrate(exact**2, mesh, extra_order=3)
        errors.append(math.sqrt(error / scale))
        sizes.append((PLANAR_3D.integrate(ngs.CF(1.0), mesh) / mesh.ne) ** (1.0 / 3.0))

    orders = [
        math.log(e_coarse / e_fine) / math.log(h_coarse / h_fine)
        for (e_coarse, e_fine), (h_coarse, h_fine) in zip(
            pairwise(errors), pairwise(sizes), strict=True
        )
    ]
    assert min(orders) > 2.5, f"errors {errors}, sizes {sizes}, orders {orders}"


@pytest.mark.parametrize(
    "maxh_nm",
    [
        pytest.param(RESERVOIR_RADIUS_NM / 6.0, marks=pytest.mark.ci, id="coarse"),
        pytest.param(RESERVOIR_RADIUS_NM / 12.0, marks=pytest.mark.slow, id="planned"),
    ],
)
def test_ver84_access_conductance_on_a_3d_mesh_matches_maxwell_hall(maxh_nm: float) -> None:
    pore = CylinderPore(
        pore_radius_nm=PORE_RADIUS_NM,
        membrane_thickness_nm=MEMBRANE_THICKNESS_NM,
        reservoir_radius_nm=RESERVOIR_RADIUS_NM,
    )
    model = create("pnp", classical=True, concentration_M=CONCENTRATION_M)
    mesh = mesh_cylinder_pore_3d(pore, maxh_nm=maxh_nm, wall_h_nm=0.5)
    bias_tilde = BIAS_V / model.scales.potential_V
    solution = model.solve(
        mesh,
        PLANAR_3D,
        potential_values=mesh.BoundaryCF({"cis": 0.0, "trans": bias_tilde}),
        solver=SplitGmres,
    )
    lower, upper = lumen_band(pore)
    indicator = axial_indicator(mesh, lower_nm=lower, upper_nm=upper)
    quantities = qoi.extract(solution, PLANAR_3D, indicator, bias_V=BIAS_V)

    measured = quantities.conductance_S
    assert measured is not None
    analytic = maxwell_hall_conductance_S(
        bulk_conductivity_S_m(model.electrolyte, CONCENTRATION_M),
        radius_nm=PORE_RADIUS_NM,
        length_nm=MEMBRANE_THICKNESS_NM,
    )
    error = abs(measured - analytic) / analytic
    logger.info(
        "maxh = %.3f nm: %d dof, %d Newton iterations, G = %.6e S against %.6e S, %.3f %%, "
        "t+ = %.4f, routes agree to %.2e",
        maxh_nm,
        solution.space.ndof,
        solution.newton.iterations if solution.newton else -1,
        measured,
        analytic,
        100.0 * error,
        quantities.transport_number,
        quantities.agreement.relative_difference if quantities.agreement else float("nan"),
    )
    assert measured > 0.0, (
        "an ohmic pore has a positive conductance; a negative one means the current "
        "is referenced to the wrong electrode or psi runs the wrong way"
    )
    assert error < TOLERANCE, (
        f"G = {measured:.6e} S against the Maxwell-Hall {analytic:.6e} S, an error of "
        f"{100.0 * error:.2f} % against a tolerance of {100.0 * TOLERANCE:.0f} %"
    )
