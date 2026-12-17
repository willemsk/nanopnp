"""CON-01, NUM-27: a measure's dimension, its exact rule on tetrahedra, its restored factor."""

from __future__ import annotations

import math

import ngsolve as ngs
import pytest
from netgen import occ

from nanopnp.core.errors import InvalidValueError
from nanopnp.mesh.primitives import CylinderGeometry
from nanopnp.numerics.measures import AXISYMMETRIC, PLANAR, PLANAR_3D
from nanopnp.physics.backend import geometry_of
from nanopnp.physics.pb import solve_pb_recorded


def _cube() -> ngs.Mesh:
    box = occ.Box(occ.Pnt(0, 0, 0), occ.Pnt(1, 1, 1))
    box.faces.name = "wall"
    return ngs.Mesh(occ.OCCGeometry(box).GenerateMesh(maxh=0.5))


def _flat() -> ngs.Mesh:
    return CylinderGeometry(radius_nm=2.0, length_nm=4.0).generate(maxh_nm=0.4)


def test_con01_a_measure_refuses_a_mesh_of_another_dimension() -> None:
    cube, flat = _cube(), _flat()
    refused = [
        lambda: AXISYMMETRIC.integrate(ngs.CF(1.0), cube),
        lambda: geometry_of(cube, AXISYMMETRIC),
        lambda: solve_pb_recorded(
            cube,
            AXISYMMETRIC,
            debye_length_nm=0.5,
            dirichlet="wall",
            boundary_values=ngs.CF(1.0),
            nonlinear=False,
        ),
        lambda: PLANAR.integrate(ngs.CF(1.0), cube),
        lambda: geometry_of(cube, PLANAR),
        lambda: PLANAR_3D.integrate(ngs.CF(1.0), flat),
        lambda: geometry_of(flat, PLANAR_3D),
    ]
    for call in refused:
        with pytest.raises(InvalidValueError, match=r"D mesh"):
            call()

    assert PLANAR_3D.coordinate_names == ("x", "y", "z")

    assert PLANAR_3D.integrate(ngs.CF(1.0), cube) == pytest.approx(1.0, rel=1e-12)
    geometry = geometry_of(cube, PLANAR_3D)
    assert (geometry.dimension, geometry.axial, geometry.radial) == (3, 2, None)


def test_con01_a_stated_rule_is_exact_on_tetrahedra() -> None:
    cube = _cube()
    monomial = ngs.x**8 * ngs.y**6 * ngs.z**4
    exact = 1.0 / 315.0  # (1/9)(1/7)(1/5)
    space = ngs.H1(cube, order=1)
    form = ngs.LinearForm(space)
    form += PLANAR_3D.volume(monomial * space.TestFunction(), rule_order=20)
    form.Assemble()
    assembled = sum(form.vec.FV().NumPy())
    integrated = PLANAR_3D.integrate(monomial, cube, rule_order=20)
    assert assembled == pytest.approx(exact, rel=1e-12)
    assert integrated == pytest.approx(exact, rel=1e-12)


def test_num27_the_restored_factor_is_the_measures() -> None:
    assert AXISYMMETRIC.azimuthal_factor == 2.0 * math.pi
    assert PLANAR_3D.azimuthal_factor == 1.0
    with pytest.raises(InvalidValueError, match=r"per unit depth"):
        _ = PLANAR.azimuthal_factor
