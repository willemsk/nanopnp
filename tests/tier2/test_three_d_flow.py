"""VER-86, VER-87 (CON-01's NOTE): the electro-osmotic flow solved on tetrahedral meshes."""

from __future__ import annotations

import logging
import math

import ngsolve as ngs
import numpy as np
import pytest
from netgen import occ
from test_electroosmosis import RADIUS_NM, exact_profile, stokes_flow

from nanopnp.mesh.quality import check_tetrahedra, mesh_tetrahedra
from nanopnp.mesh.sizing import GRADING, PORE_3D_OPTIMISATION_STEPS
from nanopnp.numerics.measures import PLANAR_3D

logger = logging.getLogger(__name__)

# VER-86: the closed form does not depend on z, so a short tube holds the claim.
LENGTH_NM, MAXH_NM = 0.5, 0.2
DIRECTIONS = 8
TUBE_TOLERANCE = 1e-3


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
        pytest.param(0.2, "thin double layer, kappa a = 10", id="thin"),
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
        angle = k * math.pi / 4.0
        values = np.array(
            [
                velocity(mesh(float(r * math.cos(angle)), float(r * math.sin(angle)), midplane))
                for r in radii
            ]
        )
        error = np.linalg.norm(values[:, 2] - exact) / np.linalg.norm(exact)
        assert error < TUBE_TOLERANCE, (
            f"{regime}, direction {k} pi/4: relative profile error {error:.3g} against "
            f"{TUBE_TOLERANCE:g}"
        )
        transverse = np.hypot(values[:, 0], values[:, 1]).max() / np.abs(exact).max()
        assert transverse < TUBE_TOLERANCE, (
            f"{regime}, direction {k} pi/4: a transverse velocity of {transverse:.3g} of the "
            f"largest axial speed; the exact flow is purely axial"
        )
        half = 0.5 * RADIUS_NM
        x, y = half * math.cos(angle), half * math.sin(angle)
        for height in (0.0, midplane, LENGTH_NM):
            value = abs(pressure(mesh(x, y, height)))
            assert value < TUBE_TOLERANCE, (
                f"{regime}, direction {k} pi/4, z = {height:g} nm: |p| = {value:.3g}; "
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
