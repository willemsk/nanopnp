"""The cylinder's edge names: each label on its own edges, whatever the last digit rounds to."""

from __future__ import annotations

import math

import netgen.occ as occ
import pytest

from nanopnp.geometry.analyte import PoreWithAnalyte, SphereBody
from nanopnp.geometry.gate import RegionGateError
from nanopnp.geometry.pore import CylinderPore

# (pore radius, membrane thickness, reservoir radius) in nm. The first seven are those whose cis
# mouth seam OCC centres one rounding step above half the thickness, the next that of the trans
# mouth alone, and the next those of both; the rest bracket them, and reach a wide reservoir and a
# thin membrane.
GEOMETRIES = [
    (1.95, 6.0, 20.0),
    (2.02, 6.0, 20.0),
    (2.1, 6.0, 20.0),
    (2.0, 5.8, 20.0),
    (2.0, 5.96, 20.0),
    (2.0, 6.04, 20.0),
    (2.0, 6.2, 20.0),
    (0.65, 15.5, 20.0),
    (1.4, 15.0, 20.0),
    (1.96, 6.0, 20.0),
    (2.0, 6.0, 20.0),
    (2.0, 13.0, 50.0),
    (2.0, 2.8, 5000.0),
    (0.5, 0.3, 20.0),
]


def _lengths(shape: object) -> dict[str, list[float]]:
    lengths: dict[str, list[float]] = {}
    for edge in set(shape.edges):  # type: ignore[attr-defined]
        lengths.setdefault(str(edge.name), []).append(float(edge.mass))
    return {name: sorted(found) for name, found in lengths.items()}


def _expected(pore: CylinderPore) -> dict[str, list[float]]:
    radius, thickness = pore.pore_radius_nm, pore.membrane_thickness_nm
    reservoir = pore.reservoir_radius_nm
    arc = 0.5 * math.pi * reservoir
    return {
        "axis": sorted([thickness, reservoir, reservoir]),
        "wall": [thickness],
        "membrane": [reservoir - radius] * 2,
        "membrane_outer": [thickness],
        "cis": [arc],
        "trans": [arc],
        "interface": [radius] * 2,
    }


@pytest.mark.parametrize("geometry", GEOMETRIES)
def test_fr09_a_mouth_seam_is_never_named_an_electrode(
    geometry: tuple[float, float, float],
) -> None:
    # Catches an electrode laid across the pore's mouth: every gate passes and the current is wrong.
    pore = CylinderPore(*geometry)
    lengths, expected = _lengths(pore.shape()), _expected(pore)
    assert set(lengths) == set(expected)
    for name, found in expected.items():
        assert lengths[name] == pytest.approx(found, rel=1e-9), name

    unnamed = _lengths(pore.shape(name_mouths=False))
    assert unnamed.pop("None") == pytest.approx(expected.pop("interface"), rel=1e-9)
    assert set(unnamed) == set(expected)


def test_fr09_an_analyte_in_the_lumen_leaves_the_mouths_unnamed() -> None:
    # Catches the same electrode in the force benchmarks' geometry, which names its edges alone.
    pore = CylinderPore(2.1, 6.0, 20.0)
    lengths = _lengths(PoreWithAnalyte(pore=pore, body=SphereBody(1.0)).shape())
    assert lengths["cis"] == lengths["trans"] == pytest.approx([0.5 * math.pi * 20.0], rel=1e-9)
    assert lengths["None"] == pytest.approx([2.1, 2.1], rel=1e-9)


def test_fr09_a_label_its_faces_do_not_admit_is_refused() -> None:
    # Catches a label that the position rules misplace: unglued faces leave a mouth open, which
    # those rules alone would pass as a seam.
    pore = CylinderPore(2.0, 6.0, 20.0)
    with pytest.raises(RegionGateError, match="pore shape 'cylinder' edge naming"):
        pore.name_edges(occ.Compound(list(pore.faces())))
