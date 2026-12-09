"""The domains a drawing reads from a region record are the region the record measures."""

from __future__ import annotations

import math

import numpy as np
import pytest

from nanopnp.geometry.outlines import Stage5Region
from nanopnp.geometry.region import GRAPH_AREA_RTOL, build_region, derive_idealised_region
from nanopnp.geometry.shapes import EDGE_SAMPLES, edge_points
from nanopnp.gui.web.continuum import ContinuumModel
from nanopnp.gui.web.states import boot
from nanopnp.io.case import Membrane, Pore, Reservoir
from nanopnp.mesh.ingest import FLUID_MATERIALS
from nanopnp.plot.data import region_drawing, region_faces

CHORDS = EDGE_SAMPLES - 1


@pytest.fixture(scope="module")
def tube(tmp_path_factory: pytest.TempPathFactory) -> Stage5Region:
    bench = boot("charged-tube", tmp_path_factory.mktemp("faces"))
    assert bench.project is not None
    model = ContinuumModel(bench.project, bench.project.items("continuum")[0])
    drawing = region_drawing(model.artefacts()["region"])
    assert drawing is not None
    return drawing.record


@pytest.fixture(scope="module")
def idealised() -> Stage5Region:
    return derive_idealised_region(Pore(shape="cylinder", radius_nm=2.0), Membrane(), Reservoir())


def _shape(record: Stage5Region) -> object:
    from nanopnp.geometry.pore import IdealisedRegionRecord

    if isinstance(record, IdealisedRegionRecord):
        return record.shape(name_mouths=True)
    return build_region(record)


def _named(face: str) -> str:
    return "electrolyte" if face in FLUID_MATERIALS else face


def _even_odd_area(rings: list[np.ndarray]) -> float:
    # The area the rings fill even-odd, as the canvas fills them: each ring's polygon taken in
    # turn by symmetric difference, so that a hole is cut out and side-by-side rings add.
    import shapely

    filled = shapely.GeometryCollection()
    for ring in rings:
        filled = filled.symmetric_difference(shapely.Polygon(ring))
    return float(filled.area)


def _expected(record: Stage5Region) -> dict[str, float]:
    # The record's measured areas, less the segment each curved edge's chords cut off: a curve
    # is sampled at EDGE_SAMPLES points, so a circular arc of radius R and angle theta loses
    # R^2/2 (theta - n sin(theta/n)) over its n chords.
    radius = record.outlines_nm().reservoir_radius_nm
    expected: dict[str, float] = {}
    for face in _shape(record).faces:  # type: ignore[attr-defined]
        name = _named(str(face.name))
        deficit = 0.0
        for edge in face.edges:
            if len(edge_points(edge)) > 2:
                theta = float(edge.mass) / radius
                deficit += radius**2 / 2 * (theta - CHORDS * math.sin(theta / CHORDS))
        expected[name] = expected.get(name, 0.0) + record.face_areas_nm2[str(face.name)] - deficit
    return expected


@pytest.mark.parametrize("which", ["tube", "idealised"])
def test_region_faces_are_the_records_faces_closed_with_the_records_areas(
    which: str, request: pytest.FixtureRequest
) -> None:
    record: Stage5Region = request.getfixturevalue(which)
    found = region_faces(record)
    expected = _expected(record)
    assert set(found) == {_named(name) for name in record.face_areas_nm2}
    for name, rings in found.items():
        assert rings, name
        for ring in rings:
            assert ring.shape[1] == 2
            assert np.array_equal(ring[0], ring[-1]), name
        area = _even_odd_area(rings)
        assert abs(area - expected[name]) <= GRAPH_AREA_RTOL * expected[name], name


def test_region_faces_unite_an_idealised_pores_fluid_as_the_electrolyte(
    idealised: Stage5Region,
) -> None:
    assert set(idealised.face_areas_nm2) == {"electrolyte", "membrane", "cis", "trans"}
    assert list(region_faces(idealised)) == ["membrane", "electrolyte"]
