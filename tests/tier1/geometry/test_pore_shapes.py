"""FR-09 — a registered pore shape: its keys in the case, its outline and its drawing."""

from __future__ import annotations

import itertools
import json
import math
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

import pytest
import yaml

from nanopnp import Case
from nanopnp.core import extensions
from nanopnp.core.errors import InvalidValueError, UnknownNameError
from nanopnp.core.extensions import ExtensionState
from nanopnp.core.stages import create
from nanopnp.core.typing import Shape
from nanopnp.geometry.gate import RegionGateError
from nanopnp.geometry.region import (
    derive_idealised_region,
    measure,
    read_idealised_region,
    write_region,
)
from nanopnp.geometry.shapes import (
    PORE_SHAPES,
    PoreShape,
    drawn_region,
    edge_points,
    name_outline_region,
    outline_region,
    reservoir_faces,
    wall_of,
)
from nanopnp.gui.web.plane import ROUND_NM, _part_lines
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
from nanopnp.pipeline.registrar import Registrar
from nanopnp.plot.data import RegionDrawing

CYLINDER_CASE_HASH = "69fed077552ed1df54d7b430373d2c90671a028f4f766f615792bc60577dba83"
CYLINDER_REGION_KEY = "15ad2649299a8699a04f49024c899003c26213280a98275c772480da78096f5e"

CONE = ("trans_radius_nm", "cis_radius_nm")

CASE: dict[str, Any] = {
    "schema": "nanopnp/case/v0.10",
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
    # The cylinder's keys widen to a shape's: a moved hash would orphan every stored cylinder,
    # which only a raised CYLINDER_REVISION may do.
    case = Case.cylinder(concentration_M=1.0, bias_V=0.05)
    assert CaseArtefact(case).hash == CYLINDER_CASE_HASH
    assert _region_key(case.dumps()) == CYLINDER_REGION_KEY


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
    # Run back along itself, the wall glues into four faces and names a slit membrane_outer.
    refused([(2.0, -HALF), (3.0, 0.0), (2.5, -HALF / 2), (2.0, HALF)], "runs back along itself")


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


@pytest.mark.parametrize(
    ("key", "value"),
    [
        ("reservoir_radius_nm", 1.0),
        ("membrane_thickness_nm", math.nan),
        ("reservoir_radius_nm", 0),
        ("wall_nm", [[2.0, -HALF], [math.nan, 0.0], [2.0, HALF]]),
    ],
)
def test_fr09_a_geometry_file_whose_sizes_fit_no_pore_is_refused_and_not_meshed(
    tmp_path: Path, key: str, value: object
) -> None:
    # A reservoir inside the pore meshed with no membrane, and a NaN ended the process.
    record = derive_idealised_region(
        Pore.model_validate({"shape": "cylinder", "radius_nm": 2.0}),
        Membrane(thickness_nm=2 * HALF),
        Reservoir(radius_nm=RESERVOIR),
    )
    path = write_region(record, tmp_path / "region.yaml")
    body = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert key in type(record).model_fields
    path.write_text(yaml.safe_dump({**body, key: value}), encoding="utf-8")
    with pytest.raises(ValueError, match=key):
        read_idealised_region(path)


def _drawing(
    lumen: Shape, mouths_nm: tuple[float, float], rename: dict[str, str | None] | None = None
) -> Shape:
    # Named by each edge's midpoint, as a package would, never by the faces it bounds.
    import netgen.occ as occ

    lumen.name = "electrolyte"
    membrane = occ.MoveTo(0.0, -HALF).Rectangle(RESERVOIR, 2 * HALF).Face() - lumen
    membrane.name = "membrane"
    glued = occ.Glue([lumen, membrane, *reservoir_faces(2 * HALF, RESERVOIR)])
    for edge in glued.edges:
        low, high = edge.parameter_interval
        point = edge.Value(0.5 * (low + high))
        r, z = float(point[0]), float(point[1])
        if abs(r) < 1e-9:
            name = "axis"
        elif abs(z) < HALF - 1e-9:
            name = "wall" if r < RESERVOIR - 1e-9 else "membrane_outer"
        elif abs(abs(z) - HALF) < 1e-9:
            name = "interface" if r < mouths_nm[z > 0] else "membrane"
        else:
            name = "cis" if z > 0 else "trans"
        given = (rename or {}).get(name, name)
        if given is not None:
            edge.name = given
    return glued


def _cone_lumen(trans_nm: float, cis_nm: float) -> Shape:
    import netgen.occ as occ

    return (
        occ.WorkPlane()
        .MoveTo(0.0, -HALF)
        .LineTo(trans_nm, -HALF)
        .LineTo(cis_nm, HALF)
        .LineTo(0.0, HALF)
        .Close()
        .Face()
    )


def _draw_cone(
    parameters: dict[str, float], thickness_nm: float, reservoir_radius_nm: float
) -> Shape:
    a, b = parameters["trans_radius_nm"], parameters["cis_radius_nm"]
    return _drawing(_cone_lumen(a, b), (a, b))


def _register_drawing(name: str, draw: Callable[..., Shape]) -> None:
    PORE_SHAPES.register(name, PoreShape(CONE, draw=draw))


def test_fr09_a_drawn_cone_measures_as_the_outline_cone_and_an_arc_as_its_arc() -> None:
    import netgen.occ as occ

    with PORE_SHAPES.scoped():
        _register_drawing("cone", _draw_cone)
        drawn = measure(drawn_region(_cone_pore(), 2 * HALF, RESERVOIR))
    outlined = measure(outline_region([(2.0, -HALF), (3.0, HALF)], 2 * HALF, RESERVOIR))
    assert drawn[1] == outlined[1]
    assert drawn[0] == pytest.approx(outlined[0], rel=1e-9)

    def draw_arc(**_: float) -> Shape:
        pieces = [
            occ.Segment(occ.Pnt(0, -HALF, 0), occ.Pnt(2, -HALF, 0)),
            occ.ArcOfCircle(occ.Pnt(2, -HALF, 0), occ.Pnt(3, 0, 0), occ.Pnt(2, HALF, 0)),
            occ.Segment(occ.Pnt(2, HALF, 0), occ.Pnt(0, HALF, 0)),
            occ.Segment(occ.Pnt(0, HALF, 0), occ.Pnt(0, -HALF, 0)),
        ]
        return _drawing(occ.Face(occ.Wire(pieces)), (2.0, 2.0))

    radius = (1.0 + HALF**2) / 2.0  # the circle through the chord's ends and the bulge of 1 nm
    angle = 2.0 * math.asin(HALF / radius)
    arc_area = 2.0 * 2 * HALF + 0.5 * radius**2 * (angle - math.sin(angle))
    with PORE_SHAPES.scoped():
        _register_drawing("cone", draw_arc)
        areas, counts = measure(drawn_region(_cone_pore(), 2 * HALF, RESERVOIR))
    assert areas["electrolyte"] == pytest.approx(arc_area, rel=1e-9)
    assert counts["wall"] == 1


def test_fr09_a_drawing_whose_names_its_faces_do_not_admit_is_refused() -> None:
    import netgen.occ as occ

    def without_trans(**_: float) -> Shape:
        shape = _drawing(_cone_lumen(2.0, 3.0), (2.0, 3.0))
        return occ.Glue([face for face in shape.faces if face.name != "trans"])

    def membrane_as_lumen(**_: float) -> Shape:
        shape = _drawing(_cone_lumen(2.0, 3.0), (2.0, 3.0))
        for face in shape.faces:
            if face.name == "membrane":
                face.name = "electrolyte"
        return shape

    def renamed(rename: dict[str, str | None]) -> Callable[..., Shape]:
        return lambda **_: _drawing(_cone_lumen(2.0, 3.0), (2.0, 3.0), rename)

    refused = {
        "faces": without_trans,
        "faces ": membrane_as_lumen,
        "unnamed": renamed({"wall": None}),
        "named 'cis'": renamed({"wall": "cis"}),
        "named 'wall'": renamed({"interface": "wall"}),
        "no edge named 'wall'": renamed({"wall": "membrane"}),
    }
    for match, draw in refused.items():
        with PORE_SHAPES.scoped():
            _register_drawing("cone", draw)
            with pytest.raises(RegionGateError, match=match.strip()):
                drawn_region(_cone_pore(), 2 * HALF, RESERVOIR)


def test_fr09_a_record_whose_drawing_changed_or_left_is_refused() -> None:
    # A stored region drawn again by edited code would mesh another geometry under its key.
    with PORE_SHAPES.scoped():
        _register_drawing("cone", _draw_cone)
        record = derive_idealised_region(
            _cone_pore(), Membrane(thickness_nm=2 * HALF), Reservoir(radius_nm=RESERVOIR)
        )
        assert record.wall_nm is None
        assert measure(record.shape()) == (record.face_areas_nm2, record.edge_counts)
        outlines = record.outlines_nm()
        assert outlines.pore_nm.tolist() == [[0, -HALF], [2, -HALF], [3, HALF], [0, HALF]]
        assert outlines.membrane_nm.tolist() == [
            [2, -HALF],
            [RESERVOIR, -HALF],
            [RESERVOIR, HALF],
            [3, HALF],
        ]
        PORE_SHAPES.remove("cone")
        _register_drawing("cone", lambda **_: _drawing(_cone_lumen(2.0, 3.5), (2.0, 3.5)))
        with pytest.raises(RegionGateError, match="has changed"):
            record.shape()
        PORE_SHAPES.remove("cone")
        with pytest.raises(UnknownNameError, match="'cone'"):
            record.shape()


def test_fr09_a_drawn_pores_curved_mouth_is_not_drawn_as_its_wall() -> None:
    # The workbench's picked `wall` once took the lumen's loop, the mouth's samples with it.
    import netgen.occ as occ

    def draw(**_: float) -> Shape:
        mouth = occ.ArcOfCircle(
            occ.Pnt(0, -HALF, 0), occ.Pnt(1, -HALF - 0.5, 0), occ.Pnt(2, -HALF, 0)
        )
        lumen = occ.Face(
            occ.Wire(
                [
                    mouth,
                    occ.Segment(occ.Pnt(2, -HALF, 0), occ.Pnt(3, HALF, 0)),
                    occ.Segment(occ.Pnt(3, HALF, 0), occ.Pnt(0, HALF, 0)),
                    occ.Segment(occ.Pnt(0, HALF, 0), occ.Pnt(0, -HALF, 0)),
                ]
            )
        )
        membrane = occ.MoveTo(0.0, -HALF).Rectangle(RESERVOIR, 2 * HALF).Face() - lumen
        cis, trans = reservoir_faces(2 * HALF, RESERVOIR)
        trans = trans - lumen
        for face, name in ((lumen, "electrolyte"), (membrane, "membrane"), (trans, "trans")):
            face.name = name
        glued = occ.Glue([lumen, membrane, trans, cis])
        name_outline_region(glued)
        return glued

    with PORE_SHAPES.scoped():
        _register_drawing("cone", draw)
        record = derive_idealised_region(
            _cone_pore(), Membrane(thickness_nm=2 * HALF), Reservoir(radius_nm=RESERVOIR)
        )
        shape = record.shape()
        outlines = record.outlines_nm()
        drawing = RegionDrawing(
            pore_m=outlines.pore_nm * 1e-9,
            membrane_m=outlines.membrane_nm * 1e-9,
            exclusion_m=None,
            membrane_half_thickness_m=HALF * 1e-9,
            reservoir_radius_m=RESERVOIR * 1e-9,
            z_extent_m=(-HALF * 1e-9, HALF * 1e-9),
            record=record,
        )
        (line,) = _part_lines(drawing, "wall")

    def rounded(points: list[tuple[float, float]]) -> set[tuple[float, float]]:
        return {(round(r, ROUND_NM), round(z, ROUND_NM)) for r, z in points}

    drawn = line["points_nm"]
    points = set(zip(drawn[::2], drawn[1::2], strict=True))
    walls = [edge_points(edge) for edge in set(shape.edges) if edge.name == "wall"]
    mouths = [edge_points(edge) for edge in set(shape.edges) if edge.name == "interface"]
    assert max(len(mouth) for mouth in mouths) > 2  # the mouth is sampled as a curve
    assert points == rounded([point for wall in walls for point in wall])
    assert not points & rounded([point for mouth in mouths for point in mouth[1:-1]])


def test_fr25_an_edited_drawing_moves_the_region_key(monkeypatch: pytest.MonkeyPatch) -> None:
    text = _text(shape="drawn", trans_radius_nm=2.0, cis_radius_nm=3.0)

    def draw_again(
        parameters: dict[str, float], thickness_nm: float, reservoir_radius_nm: float
    ) -> Shape:
        a, b = parameters["trans_radius_nm"], parameters["cis_radius_nm"]
        return _drawing(_cone_lumen(a, b), (a, b), rename={})

    keys = []
    for draw in (_draw_cone, draw_again):
        monkeypatch.setattr(extensions, "_STATE", ExtensionState(list))
        with PORE_SHAPES.scoped():
            registrar = Registrar("nanopnp-test-drawing", "1.0", "e = drawing:register")
            registrar.written_for(Registrar.API_VERSION)
            registrar.pore_drawing("drawn", draw, parameters=CONE)
            keys.append(_region_key(text))
    assert keys[0] != keys[1]
