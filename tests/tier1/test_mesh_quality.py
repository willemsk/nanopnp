"""VER-10, QR-12: the element-quality gates, against the values that calibrated them."""

from types import ModuleType
from typing import NoReturn

import numpy as np
import pytest
from scipy.optimize import brentq

from nanopnp.geometry.pore import CylinderPore
from nanopnp.mesh.adapter import MeshData, from_ngsolve
from nanopnp.mesh.primitives import CylinderGeometry, SlabGeometry, mesh_cylinder_pore
from nanopnp.mesh.quality import (
    QUALITY_BINS,
    QUALITY_FLOOR,
    MeshQualityError,
    check_quality,
    check_radii,
    check_tetrahedra,
    element_quality,
    in_band,
    inverted_elements,
    quality_histogram,
    tetrahedron_quality,
)

CHECK_TOL = 1e-12
"""Tolerance on the check values.

They are exact rationals and surds and agreed with gmsh to every digit it
printed, so this is round-off and not a physical tolerance.
"""

ROOT_THREE_HALF = np.sqrt(3.0) / 2.0
"""Height of the unit equilateral triangle."""


def isoceles_sicn(height: float) -> float:
    return 4.0 * np.sqrt(3.0) * height / (3.0 + 4.0 * height**2)


def isoceles_gamma(height: float) -> float:
    leg = np.sqrt(0.25 + height**2)
    return 4.0 * height**2 / ((1.0 + 2.0 * leg) * (0.25 + height**2))


# The unit equilateral base, the apex at ``height`` over its centroid, in NGSolve's order.
def apex_tetrahedron(height: float) -> np.ndarray:
    return np.array(
        [
            (0.0, 0.0, 0.0),
            (0.5, ROOT_THREE_HALF, 0.0),
            (1.0, 0.0, 0.0),
            (0.5, ROOT_THREE_HALF / 3.0, height),
        ]
    )


def apex_sicn(height: float) -> float:
    s = height * np.sqrt(1.5)
    return 3.0 / np.sqrt((2.0 + s**2) * (2.0 + s**-2))


def apex_gamma(height: float) -> float:
    quarter_root_three = np.sqrt(3.0) / 4.0
    inradius = (
        quarter_root_three * height / (quarter_root_three + 1.5 * np.sqrt(height**2 + 1.0 / 12.0))
    )
    circumradius = (height**2 + 1.0 / 3.0) / (2.0 * height)
    return 3.0 * inradius / circumradius


REGULAR_HEIGHT = np.sqrt(2.0 / 3.0)

ONE_TETRAHEDRON = np.array([[0, 1, 2, 3]])

TETRAHEDRA = [
    ("regular", apex_tetrahedron(REGULAR_HEIGHT), 1.0, 1.0),
    (
        "regular x1000, moved",
        1000.0 * apex_tetrahedron(REGULAR_HEIGHT) + np.array([3.0, -7.0, 11.0]),
        1.0,
        1.0,
    ),
    (
        "corner",
        np.array([(0.0, 0.0, 0.0), (0.0, 1.0, 0.0), (1.0, 0.0, 0.0), (0.0, 0.0, 1.0)]),
        np.sqrt(6.0) / 3.0,
        np.sqrt(3.0) - 1.0,
    ),
    *((f"apex t={t}", apex_tetrahedron(t), apex_sicn(t), apex_gamma(t)) for t in (0.3, 0.2, 0.1)),
    ("regular, two vertices exchanged", apex_tetrahedron(REGULAR_HEIGHT)[[1, 0, 2, 3]], -1.0, 1.0),
]


def triangle_mesh(*corners: tuple[float, float]) -> MeshData:
    return MeshData(
        vertices=np.array(corners, dtype=float),
        triangles=np.array([[0, 1, 2]]),
        triangle_material=np.array([0]),
        materials=("electrolyte",),
        edges=np.array([[0, 1]]),
        edge_group=np.array([0]),
        boundaries=("wall",),
    )


@pytest.mark.parametrize(
    ("label", "corners", "sicn", "gamma"),
    [
        ("equilateral", ((0.0, 0.0), (1.0, 0.0), (0.5, ROOT_THREE_HALF)), 1.0, 1.0),
        (
            "right isoceles",
            ((0.0, 0.0), (1.0, 0.0), (0.0, 1.0)),
            np.sqrt(3.0) / 2.0,
            2 * np.sqrt(2.0) - 2.0,
        ),
        (
            "sliver h=0.2",
            ((0.0, 0.0), (1.0, 0.0), (0.5, 0.2)),
            isoceles_sicn(0.2),
            isoceles_gamma(0.2),
        ),
        (
            "sliver h=0.05",
            ((0.0, 0.0), (1.0, 0.0), (0.5, 0.05)),
            isoceles_sicn(0.05),
            isoceles_gamma(0.05),
        ),
        (
            "equilateral x1000",
            ((0.0, 0.0), (1000.0, 0.0), (500.0, 1000.0 * ROOT_THREE_HALF)),
            1.0,
            1.0,
        ),
        ("clockwise equilateral", ((0.0, 0.0), (0.5, ROOT_THREE_HALF), (1.0, 0.0)), -1.0, 1.0),
    ],
)
def test_ver10_sicn_and_gamma_check_values(label, corners, sicn, gamma) -> None:
    report = element_quality(triangle_mesh(*corners))
    assert report.sicn[0] == pytest.approx(sicn, abs=CHECK_TOL), label
    assert report.gamma[0] == pytest.approx(gamma, abs=CHECK_TOL), label


def test_ver10_gamma_is_blind_to_inversion_and_sicn_is_not() -> None:
    clockwise = triangle_mesh((0.0, 0.0), (0.5, ROOT_THREE_HALF), (1.0, 0.0))
    report = element_quality(clockwise)
    assert report.gamma[0] == pytest.approx(1.0, abs=CHECK_TOL)
    assert report.sicn[0] == pytest.approx(-1.0, abs=CHECK_TOL)
    assert inverted_elements(clockwise) == (0,)


def test_ver10_the_two_measures_are_not_interchangeable() -> None:
    height_at_sicn_floor = brentq(lambda h: isoceles_sicn(h) - QUALITY_FLOOR, 0.01, 0.5)
    height_at_gamma_floor = brentq(lambda h: isoceles_gamma(h) - QUALITY_FLOOR, 0.01, 0.6)
    assert height_at_sicn_floor == pytest.approx(0.1329661, abs=1e-6)
    assert height_at_gamma_floor == pytest.approx(0.2155084, abs=1e-6)

    at_sicn_floor = element_quality(
        triangle_mesh((0.0, 0.0), (1.0, 0.0), (0.5, height_at_sicn_floor))
    )
    at_gamma_floor = element_quality(
        triangle_mesh((0.0, 0.0), (1.0, 0.0), (0.5, height_at_gamma_floor))
    )
    assert at_sicn_floor.sicn[0] == pytest.approx(QUALITY_FLOOR, abs=1e-9)
    assert at_sicn_floor.gamma[0] == pytest.approx(0.1298415, abs=1e-6)
    assert at_gamma_floor.gamma[0] == pytest.approx(QUALITY_FLOOR, abs=1e-9)
    assert at_gamma_floor.sicn[0] == pytest.approx(0.4686726, abs=1e-6)
    assert height_at_gamma_floor / height_at_sicn_floor == pytest.approx(1.6208, abs=1e-4)


@pytest.mark.parametrize(("label", "corners", "sicn", "gamma"), TETRAHEDRA)
def test_ver10_sicn_and_gamma_check_values_on_tetrahedra(label, corners, sicn, gamma) -> None:
    report = tetrahedron_quality(corners, ONE_TETRAHEDRON)
    assert report.sicn[0] == pytest.approx(sicn, abs=CHECK_TOL), label
    assert report.gamma[0] == pytest.approx(gamma, abs=CHECK_TOL), label


def test_qr12_a_bad_tetrahedron_aborts_naming_its_gate_element_and_centroid() -> None:
    with pytest.raises(MeshQualityError) as raised:
        check_tetrahedra(apex_tetrahedron(0.2), ONE_TETRAHEDRON)
    assert raised.value.gate == "minimum gamma"
    assert "0.290026" in raised.value.quantity
    assert tetrahedron_quality(apex_tetrahedron(0.2), ONE_TETRAHEDRON).sicn[0] == pytest.approx(
        0.483787, abs=1e-6
    )

    with pytest.raises(MeshQualityError) as raised:
        check_tetrahedra(apex_tetrahedron(0.1), ONE_TETRAHEDRON)
    assert raised.value.gate == "minimum SICN"
    assert "0.255041" in raised.value.quantity

    with pytest.raises(MeshQualityError) as raised:
        check_tetrahedra(apex_tetrahedron(REGULAR_HEIGHT)[[1, 0, 2, 3]], ONE_TETRAHEDRON)
    assert raised.value.gate == "inverted element"
    assert "r weight" not in raised.value.detail

    shifted = apex_tetrahedron(0.1) + np.array([10.0, 0.0, 0.0])
    vertices = np.vstack([apex_tetrahedron(REGULAR_HEIGHT), shifted])
    with pytest.raises(MeshQualityError) as raised:
        check_tetrahedra(vertices, np.array([[0, 1, 2, 3], [4, 5, 6, 7]]), where="two elements")
    centroid = shifted.mean(axis=0)
    assert "element 1 of two elements" in raised.value.location
    assert f"centroid (x, y, z) = ({centroid[0]:.6g}, {centroid[1]:.6g}, {centroid[2]:.6g})" in (
        raised.value.location
    )


def test_qr12_a_sliver_aborts_naming_the_element_and_its_centroid() -> None:
    sliver = triangle_mesh((1.0, 0.0), (2.0, 0.0), (1.5, 0.05))
    with pytest.raises(MeshQualityError) as raised:
        check_quality(sliver, where="the sliver fixture")
    error = raised.value
    assert error.gate == "minimum SICN"
    assert "0.115086" in error.quantity
    assert "element 0" in error.location
    assert "1.5" in error.location and "0.0166" in error.location
    assert "the sliver fixture" in str(error)


def test_qr12_an_inverted_element_aborts_under_its_own_name() -> None:
    with pytest.raises(MeshQualityError) as raised:
        check_quality(triangle_mesh((0.0, 0.0), (0.5, ROOT_THREE_HALF), (1.0, 0.0)))
    assert raised.value.gate == "inverted element"
    assert "SICN <= 0" in raised.value.quantity


# CON-01
def test_qr12_a_negative_radius_aborts_naming_the_vertex() -> None:
    with pytest.raises(MeshQualityError) as raised:
        check_radii(triangle_mesh((-0.5, 0.0), (1.0, 0.0), (0.5, 1.0)))
    assert raised.value.gate == "negative radius"
    assert "-0.5" in raised.value.quantity
    assert "vertex 0" in raised.value.location


@pytest.mark.parametrize(
    ("geometry", "options", "elements", "min_sicn", "min_gamma"),
    [
        (SlabGeometry(3.0), {"maxh_nm": 0.5, "wall_h_nm": 0.05}, 192, 0.7860, 0.7489),
        (CylinderGeometry(2.0, 4.0), {"maxh_nm": 0.5, "wall_h_nm": 0.05}, 811, 0.6473, 0.5510),
        (
            CylinderPore(2.0, 6.0, 10.0),
            {"maxh_nm": 4.0, "wall_h_nm": 1.0},
            124,
            0.7138,
            0.6860,
        ),
        (
            CylinderPore(2.0, 13.0, 50.0),
            {"maxh_nm": 2.0, "wall_h_nm": 0.05},
            8141,
            0.7008,
            0.6384,
        ),
    ],
)
def test_ver10_phase_zero_geometries_clear_the_gate(
    geometry, options, elements, min_sicn, min_gamma
) -> None:
    built = (
        mesh_cylinder_pore(geometry, **options)
        if isinstance(geometry, CylinderPore)
        else geometry.generate(**options)
    )
    data = from_ngsolve(built)
    report = check_quality(data)
    assert report.element_count == pytest.approx(elements, rel=0.01)
    assert report.min_sicn > QUALITY_FLOOR
    assert report.min_gamma > QUALITY_FLOOR
    assert report.min_sicn > min_sicn - 0.05
    assert report.min_gamma > min_gamma - 0.05
    assert not report.inverted


# CON-10
def test_ver10_gmsh_agrees_on_the_magnitude_of_both_measures(gmsh_module: ModuleType) -> None:
    gmsh = gmsh_module
    corners = [
        ((0.0, 0.0), (1.0, 0.0), (0.5, ROOT_THREE_HALF)),
        ((0.0, 0.0), (1.0, 0.0), (0.0, 1.0)),
        ((0.0, 0.0), (1.0, 0.0), (0.5, 0.2)),
        ((0.0, 0.0), (1.0, 0.0), (0.5, 0.05)),
        ((0.0, 0.0), (0.5, ROOT_THREE_HALF), (1.0, 0.0)),
    ]
    gmsh.initialize()
    try:
        for index, triangle in enumerate(corners):
            gmsh.model.add(f"triangle-{index}")
            surface = gmsh.model.addDiscreteEntity(2)
            tags = [
                gmsh.model.mesh.addNodes(
                    2, surface, [1, 2, 3], [c for p in triangle for c in (*p, 0.0)]
                )
            ]
            del tags
            gmsh.model.mesh.addElementsByType(surface, 2, [1], [1, 2, 3])
            elements = gmsh.model.mesh.getElementsByType(2)[0]
            ours = element_quality(triangle_mesh(*triangle))
            for name, mine in (("minSICN", ours.sicn[0]), ("gamma", ours.gamma[0])):
                theirs = gmsh.model.mesh.getElementQualities(elements, name)[0]
                assert abs(mine) == pytest.approx(theirs, abs=1e-9)
            gmsh.model.remove()
    finally:
        gmsh.finalize()


# CON-10
def test_ver10_gmsh_agrees_on_tetrahedra(gmsh_module: ModuleType) -> None:
    gmsh = gmsh_module
    gmsh.initialize()
    try:
        for index, (label, corners, _, _) in enumerate(TETRAHEDRA):
            gmsh.model.add(f"tetrahedron-{index}")
            volume = gmsh.model.addDiscreteEntity(3)
            gmsh.model.mesh.addNodes(3, volume, [1, 2, 3, 4], corners.ravel().tolist())
            gmsh.model.mesh.addElementsByType(volume, 4, [1], [1, 2, 3, 4])
            elements = gmsh.model.mesh.getElementsByType(4)[0]
            ours = tetrahedron_quality(corners, ONE_TETRAHEDRON)
            # Gmsh signs SICN by det[p1 - p0, p2 - p0, p3 - p0], the negative of NGSolve's.
            for name, mine in (("minSICN", -ours.sicn[0]), ("gamma", ours.gamma[0])):
                theirs = gmsh.model.mesh.getElementQualities(elements, name)[0]
                assert mine == pytest.approx(theirs, abs=1e-9), (label, name)
            gmsh.model.remove()
    finally:
        gmsh.finalize()


def test_ver10_generate_routes_every_built_mesh_through_the_gate(monkeypatch) -> None:
    calls: list[str] = []

    def refuse(data, *, floor=0.3, where="this mesh") -> NoReturn:
        calls.append(where)
        raise MeshQualityError(gate="minimum SICN", quantity="0", location=where, detail="stubbed")

    monkeypatch.setattr("nanopnp.mesh.primitives._check_quality", refuse)
    geometry = CylinderGeometry(2.0, 4.0)
    with pytest.raises(MeshQualityError):
        geometry.generate(maxh_nm=1.0)
    assert calls == ["a 2 nm cylinder"]

    geometry.generate(maxh_nm=1.0, check_quality=False)
    assert calls == ["a 2 nm cylinder"], "check_quality=False must not reach the gate"


def test_quality_bar_counts_exactly_the_elements_its_click_fills() -> None:
    edges = np.arange(QUALITY_BINS + 1) / QUALITY_BINS
    middles = (np.arange(QUALITY_BINS) + 0.5) / QUALITY_BINS
    # Each edge typed as its decimal, which np.histogram's 0.3, 0.6 and 0.7 miss by an ulp.
    typed = np.array([0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0])
    values = np.concatenate([edges, middles, typed, [-0.1, 1.1]])
    histogram = quality_histogram(values)

    np.testing.assert_array_equal(histogram.edges, typed)
    # A bar holds its lower edge twice and its middle; the last bar holds 1.0 twice as well.
    np.testing.assert_array_equal(histogram.counts, [3] * (QUALITY_BINS - 1) + [5])
    for i, count in enumerate(histogram.counts):
        assert count == in_band(values, histogram.edges[i], histogram.edges[i + 1]).sum()
    assert histogram.counts.sum() == np.count_nonzero((values >= 0.0) & (values <= 1.0))
    # The floor counts 0.0 to 0.3 twice, the middles under it and the value below zero.
    assert histogram.at_or_under_floor == 2 * 4 + 3 + 1
    assert typed[3] == QUALITY_FLOOR
