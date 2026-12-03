"""FR-09 — a registered pore shape: its keys in the case, its outline and its drawing."""

from __future__ import annotations

import itertools
import json
import math
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
import yaml

from nanopnp import Case
from nanopnp.core.errors import InvalidValueError
from nanopnp.core.stages import create
from nanopnp.core.typing import Shape
from nanopnp.geometry.gate import RegionGateError
from nanopnp.geometry.region import (
    derive_idealised_region,
    measure,
    read_idealised_region,
    write_region,
)
from nanopnp.geometry.shapes import PORE_SHAPES, PoreShape, outline_region, wall_of
from nanopnp.io.artefact import CaseArtefact, StageInputs
from nanopnp.io.case import (
    CaseValidationError,
    Membrane,
    Pore,
    Reservoir,
    dumps_case,
)
from nanopnp.io.case_paths import substitute
from nanopnp.mesh.idealised import generate_idealised
from nanopnp.pipeline.case import loads_case, resolve

CYLINDER_CASE_HASH = "951c358f1d8fa7382a41e35de775f12181dd15d6e2f64454841d0ed0bdcfd382"
CYLINDER_REGION_KEY = "05dc7d9cafbdbcdc6b25172768407964ac522c69a0d24bc974e29e49fa6adbf3"

CONE = ("trans_radius_nm", "cis_radius_nm")

CASE: dict[str, Any] = {
    "schema": "nanopnp/case/v0.8",
    "name": "cone",
    "geometry": {
        "pore": {"shape": "cone", "trans_radius_nm": 2.0, "cis_radius_nm": 3.0},
        "membrane": {"thickness_nm": 13.0},
        "reservoir": {"radius_nm": 50.0},
    },
    "electrolyte": {
        "species": [{"name": "Na+", "z": 1}, {"name": "Cl-", "z": -1}],
        "concentration_M": 1.0,
        "parameters": "willems2020_nacl",
    },
    "boundary_conditions": {"bias_V": 0.025},
    "physics": {"solid_permittivities": {"membrane": 2.0}},
    "numerics": {"mesh": {"maxh_nm": 4.0, "wall_h_nm": 0.5}},
}


def _cone_wall(parameters: dict[str, float], thickness_nm: float) -> list[tuple[float, float]]:
    half = 0.5 * thickness_nm
    return [(parameters["trans_radius_nm"], -half), (parameters["cis_radius_nm"], half)]


@pytest.fixture
def cone() -> Iterator[None]:
    with PORE_SHAPES.scoped():
        PORE_SHAPES.register("cone", PoreShape(CONE, outline=_cone_wall))
        yield


def _text(**pore: object) -> str:
    document = json.loads(json.dumps(CASE))
    document["geometry"]["pore"] = pore
    return yaml.safe_dump(document)


def _region_key(text: str) -> str:
    return create("region").key(StageInputs(resolved=resolve(loads_case(text)))).hash


def test_ver36_a_cylinders_case_hash_and_region_key_stay_as_recorded() -> None:
    # The cylinder's keys widen to a shape's: a moved hash would orphan every stored cylinder.
    case = Case.cylinder(concentration_M=1.0, bias_V=0.05)
    assert CaseArtefact(case).hash == CYLINDER_CASE_HASH
    assert _region_key(case.dumps()) == CYLINDER_REGION_KEY


@pytest.mark.usefixtures("cone")
def test_ver71_a_shapes_keys_read_back_from_a_dump() -> None:
    document = loads_case(_text(shape="cone", trans_radius_nm=2.0, cis_radius_nm=3.0))
    assert document.geometry is not None and document.geometry.pore is not None
    assert document.geometry.pore.numbers == {"trans_radius_nm": 2.0, "cis_radius_nm": 3.0}
    again = loads_case(dumps_case(document))
    assert again == document
    assert "radius_nm" not in yaml.safe_load(dumps_case(document))["geometry"]["pore"]


@pytest.mark.usefixtures("cone")
def test_ver71_a_key_the_shape_does_not_read_or_lacks_is_refused_at_resolution() -> None:
    # A mistyped key would otherwise leave the shape's own number at nothing, or be ignored.
    refused = {
        "geometry.pore.cis_radius": {"shape": "cone", "trans_radius_nm": 2.0, "cis_radius": 3.0},
        "geometry.pore.cis_radius_nm": {"shape": "cone", "trans_radius_nm": 2.0},
        "geometry.pore.radius_nm": {"shape": "cylinder"},
        "geometry.pore.length_nm": {"shape": "cylinder", "radius_nm": 2.0, "length_nm": 3.0},
    }
    for path, pore in refused.items():
        with pytest.raises(CaseValidationError) as raised:
            resolve(loads_case(_text(**pore)))
        assert raised.value.case_paths == (path,), path


@pytest.mark.usefixtures("cone")
def test_ver71_a_substitution_at_a_shapes_key_moves_the_region_key() -> None:
    text = _text(shape="cone", trans_radius_nm=2.0, cis_radius_nm=3.0)
    document = loads_case(text)
    moved = substitute(document, {"geometry.pore.cis_radius_nm": 3.5})
    assert _region_key(dumps_case(moved)) != _region_key(text)
    with pytest.raises(CaseValidationError, match=r"geometry\.pore\.cis_radius_nm"):
        substitute(document, {"geometry.pore.cis_radius_nm": [3.0, 3.5]})


def test_ver71_an_unregistered_shape_is_refused_and_a_case_with_no_pore_is_checked() -> None:
    with pytest.raises(CaseValidationError, match="not a registered pore shape"):
        loads_case(_text(shape="cone", trans_radius_nm=2.0, cis_radius_nm=3.0))
    document = json.loads(json.dumps(CASE))
    del document["geometry"], document["numerics"]
    document["inputs"] = {"mesh": {"path": "mesh.vol"}}
    assert loads_case(yaml.safe_dump(document)).geometry is None


HALF = 6.5
RESERVOIR = 50.0
HOURGLASS = [(3.0, -HALF), (1.5, 0.0), (3.0, HALF)]


def _area(polygon: list[tuple[float, float]]) -> float:
    closed = [*polygon, polygon[0]]
    return 0.5 * abs(sum(r0 * z1 - r1 * z0 for (r0, z0), (r1, z1) in itertools.pairwise(closed)))


def _ends(edge: Shape) -> frozenset[tuple[float, float]]:
    return frozenset((round(p[0], 9), round(p[1], 9)) for p in (edge.start, edge.end))


@pytest.mark.parametrize("wall", [[(2.0, -HALF), (3.0, HALF)], HOURGLASS])
def test_fr09_an_outlines_region_is_its_polygons_with_its_segments_named_wall(
    wall: list[tuple[float, float]],
) -> None:
    # A wall named by face membership could name the lumen's mouth or a reservoir seam wall.
    shape = outline_region(wall, 2 * HALF, RESERVOIR)
    areas, counts = measure(shape)
    lumen = [(0.0, -HALF), *wall, (0.0, HALF)]
    membrane = [*wall, (RESERVOIR, HALF), (RESERVOIR, -HALF)]
    assert areas["electrolyte"] == pytest.approx(_area(lumen), rel=1e-9)
    assert areas["membrane"] == pytest.approx(_area(membrane), rel=1e-9)
    walls = {_ends(edge) for edge in shape.edges if edge.name == "wall"}
    assert walls == {frozenset(pair) for pair in itertools.pairwise(wall)}
    mouths = {_ends(edge) for edge in shape.edges if edge.name == "interface"}
    assert mouths == {frozenset({(0.0, -HALF), wall[0]}), frozenset({(0.0, HALF), wall[-1]})}
    assert counts["membrane"] == 2 and counts["membrane_outer"] == 1


@pytest.mark.usefixtures("cone")
def test_fr09_an_outline_that_is_no_wall_is_refused() -> None:
    def refused(wall: list[tuple[float, float]], match: str) -> None:
        with PORE_SHAPES.scoped():
            PORE_SHAPES.remove("cone")
            PORE_SHAPES.register("cone", PoreShape(CONE, outline=lambda **_: wall))
            with pytest.raises(InvalidValueError, match=match) as raised:
                wall_of(_cone_pore(), 2 * HALF, RESERVOIR)
        assert raised.value.case_paths == ("geometry.pore.shape",)

    refused([(2.0, -HALF)], "1 points")
    refused([(2.0, -HALF), (math.nan, 0.0), (3.0, HALF)], "not finite")
    refused([(2.0, -HALF + 0.1), (3.0, HALF)], "first point")
    refused([(2.0, -HALF), (3.0, HALF - 0.1)], "last point")
    refused([(2.0, -HALF), (0.0, 0.0), (3.0, HALF)], "off the axis")
    refused([(2.0, -HALF), (RESERVOIR, 0.0), (3.0, HALF)], "reservoir radius")
    refused([(2.0, -HALF), (3.0, HALF + 1.0), (3.0, HALF)], "membrane's span")


def test_fr09_a_wall_that_crosses_itself_is_a_region_gate_error() -> None:
    with pytest.raises(RegionGateError, match="pore shape"):
        outline_region([(2.0, -HALF), (6.0, 2.0), (6.0, -2.0), (2.0, HALF)], 2 * HALF, RESERVOIR)


def _cone_pore() -> Pore:
    return Pore.model_validate({"shape": "cone", "trans_radius_nm": 2.0, "cis_radius_nm": 3.0})


@pytest.mark.usefixtures("cone")
def test_ver27_an_outlines_written_record_meshes_with_no_extension(tmp_path: Path) -> None:
    # FR-27: stage 6 and `nanopnp mesh` read the record alone, with the package gone.
    record = derive_idealised_region(
        _cone_pore(), Membrane(thickness_nm=2 * HALF), Reservoir(radius_nm=RESERVOIR)
    )
    assert record.wall_nm == [(2.0, -HALF), (3.0, HALF)]
    path = write_region(record, tmp_path / "region.yaml")
    with PORE_SHAPES.scoped():
        PORE_SHAPES.remove("cone")
        again = read_idealised_region(path)
        mesh = generate_idealised(again, maxh_nm=4.0, wall_h_nm=0.5)
        assert measure(again.shape()) == (record.face_areas_nm2, record.edge_counts)
    assert set(mesh.GetMaterials()) == {"electrolyte", "membrane", "cis", "trans"}
    assert "wall" in mesh.GetBoundaries()


def test_ver62_a_cylinders_region_record_holds_no_wall(tmp_path: Path) -> None:
    record = derive_idealised_region(
        Pore(shape="cylinder", radius_nm=2.0), Membrane(thickness_nm=13.0), Reservoir()
    )
    written = yaml.safe_load(write_region(record, tmp_path / "region.yaml").read_text("utf-8"))
    assert "wall_nm" not in written and "wall_nm" not in record.summary()
