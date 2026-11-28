"""VER-83 (CON-01's NOTE): VER-13's closed form on tetrahedral meshes, the planar 3D measure."""

from __future__ import annotations

import math
from itertools import pairwise

import ngsolve as ngs
import pytest
from netgen import occ
from scipy.special import i0

from nanopnp.numerics.measures import PLANAR_3D
from nanopnp.physics.pb import solve_pb_recorded

RADIUS, LENGTH, DEBYE, ZETA = 2.0, 1.0, 0.5, 1.0
SERIES_TERMS = 20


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
