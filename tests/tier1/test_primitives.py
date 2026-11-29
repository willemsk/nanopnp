"""The pore geometry's shape/mesh split, the edge-naming guard it exists for, and its 3D fluid."""

import math

import netgen.occ as occ
import ngsolve as ngs
import pytest

from nanopnp.geometry.pore import CylinderPore
from nanopnp.mesh.primitives import mesh_cylinder_pore, mesh_cylinder_pore_3d
from nanopnp.mesh.quality import (
    QUALITY_FLOOR,
    MeshQualityError,
    check_tetrahedra,
    mesh_tetrahedra,
)
from nanopnp.numerics.measures import PLANAR_3D

PORE = CylinderPore(pore_radius_nm=2.0, membrane_thickness_nm=6.0, reservoir_radius_nm=12.0)


def test_the_shape_split_leaves_the_boundary_vocabulary_unchanged() -> None:
    mesh = mesh_cylinder_pore(PORE, maxh_nm=2.0)
    assert set(mesh.GetMaterials()) == {"electrolyte", "membrane", "cis", "trans"}
    assert set(mesh.GetBoundaries()) == {
        "axis",
        "wall",
        "membrane",
        "membrane_outer",
        "cis",
        "trans",
        "default",
    }


def test_faces_returns_the_lumen_first_and_names_every_domain() -> None:
    # A boolean result is an OCC compound and refuses a ``name`` query, so the
    # name is read off its one face rather than off the shape.
    parts = PORE.faces()
    assert [shape.faces[0].name for shape in parts] == [
        "electrolyte",
        "membrane",
        "cis",
        "trans",
    ]


def test_name_edges_leaves_an_already_named_edge_alone() -> None:
    shape = occ.Glue(list(PORE.faces()))
    on_the_wall = [
        edge
        for edge in shape.edges
        if abs(edge.center[0] - PORE.pore_radius_nm) < 1e-9
        and abs(edge.center[1]) < PORE.half_thickness_nm
    ]
    assert on_the_wall, "the pore has no wall edge; the geometry has changed"
    on_the_wall[0].name = "analyte"

    PORE.name_edges(shape)

    assert on_the_wall[0].name == "analyte"
    assert {edge.name for edge in shape.edges} >= {"axis", "analyte", "cis", "trans"}


SMALL_PORE = CylinderPore(pore_radius_nm=2.0, membrane_thickness_nm=6.0, reservoir_radius_nm=10.0)

CURVED_TOL = 5e-3
"""Relative tolerance on the curved 3D pore's volume and areas.

Measured: curved, every one within 5.0e-4; the lumen straight-sided misses by 3.5e-2.
"""


def test_ver10_the_3d_pore_mesh_is_named_and_curved() -> None:
    mesh = mesh_cylinder_pore_3d(SMALL_PORE, maxh_nm=2.5, wall_h_nm=1.0)
    assert mesh.dim == 3
    assert set(mesh.GetMaterials()) == {"electrolyte", "cis", "trans"}
    assert set(mesh.GetBoundaries()) == {"wall", "interface", "membrane", "cis", "trans"}

    a = SMALL_PORE.pore_radius_nm
    length = SMALL_PORE.membrane_thickness_nm
    big = SMALL_PORE.reservoir_radius_nm
    lumen = PLANAR_3D.integrate(ngs.CF(1.0), mesh, definedon=mesh.Materials("electrolyte"))
    assert lumen == pytest.approx(math.pi * a**2 * length, rel=CURVED_TOL)
    areas = {
        "wall": 2.0 * math.pi * a * length,
        "interface": 2.0 * math.pi * a**2,
        "membrane": 2.0 * math.pi * (big**2 - a**2),
        "cis": 2.0 * math.pi * big**2,
        "trans": 2.0 * math.pi * big**2,
    }
    for name, area in areas.items():
        integrated = PLANAR_3D.integrate(
            ngs.CF(1.0), mesh, VOL_or_BND=ngs.BND, definedon=mesh.Boundaries(name)
        )
        assert integrated == pytest.approx(area, rel=CURVED_TOL), name


def test_ver10_the_3d_mesher_gates_what_it_generates(monkeypatch) -> None:
    mesh = mesh_cylinder_pore_3d(SMALL_PORE, maxh_nm=2.5, wall_h_nm=1.0)
    report = check_tetrahedra(*mesh_tetrahedra(mesh))
    assert report.min_sicn > QUALITY_FLOOR
    assert report.min_gamma > QUALITY_FLOOR
    assert not report.inverted

    monkeypatch.setattr("nanopnp.mesh.primitives.PORE_3D_OPTIMISATION_STEPS", 0)
    with pytest.raises(MeshQualityError) as raised:
        mesh_cylinder_pore_3d(SMALL_PORE, maxh_nm=2.5, wall_h_nm=1.0)
    assert raised.value.gate == "minimum SICN"
