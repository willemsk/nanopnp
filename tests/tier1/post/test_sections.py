"""VER-114 (b), (c) — a two-point cut and a section's integral read a cubic exactly, no mesh."""

from __future__ import annotations

import numpy as np
import pytest

from nanopnp.io.results import Cut
from nanopnp.plot.data import axial_cutline, cut_samples, segment_cutline
from nanopnp.post.fields import FieldInfo, SolutionFields
from nanopnp.post.sections import section_values

NM = 1e-9

# f(r, z) = Σ c_jk r^j z^k, of total degree 3, r and z in nm.
COEFFICIENTS = {
    (0, 0): 1.0,
    (1, 0): 2.0,
    (0, 1): -0.5,
    (2, 0): 0.3,
    (1, 1): 0.2,
    (0, 2): -0.1,
    (3, 0): 0.05,
    (2, 1): -0.02,
    (1, 2): 0.03,
    (0, 3): 0.01,
}

BOX_NM = (0.0, 3.0, -4.0, 4.0)
FLUID_NM = (1.0, 2.5, -2.0, 3.0)


def _cubic(r_nm: np.ndarray, z_nm: np.ndarray) -> np.ndarray:
    return sum(c * r_nm**j * z_nm**k for (j, k), c in COEFFICIENTS.items())


def _in_r(z_nm: float) -> dict[int, float]:
    # f(r, z₀) as a polynomial in r: its coefficient of r^j.
    found: dict[int, float] = {}
    for (j, k), c in COEFFICIENTS.items():
        found[j] = found.get(j, 0.0) + c * z_nm**k
    return found


def _ten_node_cells(
    box_nm: tuple[float, float, float, float], across: int, up: int
) -> tuple[np.ndarray, np.ndarray]:
    # Rectangles each cut along a diagonal into two ten-node cells, in SolutionFields' node
    # order: corners, the third-points of edges (0, 1), (1, 2), (2, 0), the one nearer the
    # edge's first corner first, then the centroid. Shared nodes are merged.
    r0, r1, z0, z1 = box_nm
    rs, zs = np.linspace(r0, r1, across + 1), np.linspace(z0, z1, up + 1)
    triangles = []
    for i in range(across):
        for k in range(up):
            a, b = np.array([rs[i], zs[k]]), np.array([rs[i + 1], zs[k]])
            c, d = np.array([rs[i + 1], zs[k + 1]]), np.array([rs[i], zs[k + 1]])
            triangles += [(a, b, c), (a, c, d)]
    nodes = []
    for p0, p1, p2 in triangles:
        thirds = []
        for first, second in ((p0, p1), (p1, p2), (p2, p0)):
            thirds += [(2 * first + second) / 3, (first + 2 * second) / 3]
        nodes.append([p0, p1, p2, *thirds, (p0 + p1 + p2) / 3])
    flat = np.array(nodes).reshape(-1, 2)
    # Merged by rounded keys, each node kept where it was placed: a rounded node would move
    # off the cubic its basis assumes.
    _, first, inverse = np.unique(np.round(flat, 9), axis=0, return_index=True, return_inverse=True)
    return flat[first] * NM, inverse.reshape(-1, 10)


def _fields() -> SolutionFields:
    whole_points, whole_cells = _ten_node_cells(BOX_NM, 3, 4)
    fluid_points, fluid_cells = _ten_node_cells(FLUID_NM, 2, 3)
    whole_values = _cubic(whole_points[:, 0] / NM, whole_points[:, 1] / NM)
    fluid_values = _cubic(fluid_points[:, 0] / NM, fluid_points[:, 1] / NM)
    return SolutionFields(
        "hand",
        (whole_points, whole_cells, {"phi_V": whole_values}),
        (fluid_points, fluid_cells, {"c_Na_mol_m3": fluid_values}),
        bulk_mol_m3={"c_Na_mol_m3": 1.0},
        info={"phi_V": FieldInfo(3), "c_Na_mol_m3": FieldInfo(3)},
    )


def _span() -> float:
    r, z = np.meshgrid(np.linspace(*BOX_NM[:2], 61), np.linspace(*BOX_NM[2:], 61))
    values = _cubic(r, z)
    return float(values.max() - values.min())


def test_ver114_b_a_cut_between_two_points_reads_the_cubic_at_each_sample() -> None:
    # A sample placed by the wrong share of the segment, or read off the wrong cell, is off by
    # the cubic's slope times the slip.
    fields = _fields()
    ends = ((0.3, -3.7), (2.9, 3.1))
    s, r, z, values = segment_cutline(fields, "phi_V", ends)
    length = np.hypot(2.6, 6.8)
    assert s[0] == 0.0 and abs(s[-1] - length) < 1e-12 * length
    assert np.max(np.abs(r - (0.3 + s / length * 2.6))) < 1e-12
    assert np.max(np.abs(values - _cubic(r, z))) < 1e-12 * _span()


def test_ver114_b_a_two_point_cut_along_constant_r_equals_the_axial_cut() -> None:
    fields = _fields()
    cut = Cut(id="up", axis="points", ends_nm=((1.25, -4.0), (1.25, 4.0)))
    along, (values,) = cut_samples((fields,), "phi_V", cut)
    z, axial = axial_cutline(fields, "phi_V", r_nm=1.25, z_nm=along - 4.0)
    assert np.max(np.abs(values - axial)) < 1e-12 * _span()
    assert np.max(np.abs(values - _cubic(np.full_like(z, 1.25), z))) < 1e-12 * _span()


@pytest.mark.parametrize("z_nm", [-1.3, 0.0, 0.4, 2.2])
def test_ver114_c_a_sections_integral_and_average_over_an_annulus_equal_their_closed_forms(
    z_nm: float,
) -> None:
    # A dropped 2π, a dropped r, or a stretch read through the solid (r < r₁) each move the
    # integral by order one.
    fields = _fields()
    r1, r2 = FLUID_NM[0], FLUID_NM[1]
    terms = _in_r(z_nm)
    integral_nm = (
        2 * np.pi * sum(c * (r2 ** (j + 2) - r1 ** (j + 2)) / (j + 2) for j, c in terms.items())
    )
    area_nm2 = np.pi * (r2**2 - r1**2)
    found = section_values(fields, "c_Na_mol_m3", [z_nm])
    scale = abs(integral_nm) * NM**2
    assert abs(found.area_m2[0] - area_nm2 * NM**2) < 1e-12 * area_nm2 * NM**2
    assert abs(found.integral[0] - integral_nm * NM**2) < 1e-12 * scale
    assert abs(found.average[0] - integral_nm / area_nm2) < 1e-12 * _span()


def test_ver114_c_a_section_of_the_whole_box_covers_the_disc_and_one_beyond_the_fluid_none() -> (
    None
):
    fields = _fields()
    radius = BOX_NM[1]
    found = section_values(fields, "phi_V", [-3.5, 1.0])
    for index, z_nm in enumerate((-3.5, 1.0)):
        terms = _in_r(z_nm)
        integral_nm = 2 * np.pi * sum(c * radius ** (j + 2) / (j + 2) for j, c in terms.items())
        assert abs(found.area_m2[index] / NM**2 - np.pi * radius**2) < 1e-12 * radius**2
        assert abs(found.integral[index] / NM**2 - integral_nm) < 1e-12 * abs(integral_nm)
    # Of the box's two sections one crosses the fluid at r in [1, 2.5] alone, one misses it.
    assert found.solids.tolist() == [True, True]
    assert section_values(fields, "c_Na_mol_m3", [1.0]).solids.tolist() == [False]
    beyond = section_values(fields, "c_Na_mol_m3", [3.5])
    assert beyond.area_m2[0] == 0.0 and beyond.integral[0] == 0.0
    assert np.isnan(beyond.average[0])
