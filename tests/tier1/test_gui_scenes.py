"""The shared views' scenes carry the library's numbers as they are (QR-13's page)."""

from __future__ import annotations

import math

import numpy as np
import pytest
from test_analysis import FIRST, FIRST_FIELDS, _populated

from nanopnp.core.errors import InvalidValueError
from nanopnp.core.quantities import DISPLAY
from nanopnp.gui.geometry import lookup_table
from nanopnp.gui.web.plane import Plane, material_names
from nanopnp.gui.workbench.interface import Look
from nanopnp.gui.workbench.scenes import CONTOUR_LEVELS, Grid, field, from_plane
from nanopnp.mesh.primitives import mesh_cylinder_pore
from nanopnp.plot.data import MeshElements, fluid_outline_nm, map_scale
from nanopnp.post.export import SolutionFields, fields_of
from nanopnp.post.fields import field_values, subdivided

# Each quantity, and the factor from its SI values to the display unit the map draws in.
SHOWN = (
    ("potential", DISPLAY["potential"].per_SI),
    ("c_Na+_mol_m3", DISPLAY["concentration"].per_SI),
)


@pytest.fixture(scope="module")
def fields() -> SolutionFields:
    return fields_of(
        _populated(mesh_cylinder_pore(FIRST, maxh_nm=4.0, wall_h_nm=1.0), FIRST_FIELDS)
    )


def test_scenes_a_field_map_sends_the_solves_own_nodes_cells_and_values_in_display_units(
    fields: SolutionFields,
) -> None:
    # A transposed point, a cell split another way, a unit converted twice or a value resampled
    # onto a grid moves at least one of these arrays.
    for quantity, factor in SHOWN:
        points_m, cells, values = field_values(fields, quantity)
        scene = field(fields, quantity, look=Look())
        arrays, head = scene.arrays, scene.head
        assert arrays["field.points"].dtype == np.float32
        assert np.array_equal(
            arrays["field.points"], (np.asarray(points_m)[:, :2] * 1e9).astype(np.float32)
        )
        assert arrays["field.triangles"].dtype == np.uint32
        assert np.array_equal(arrays["field.triangles"], subdivided(np.asarray(cells)))
        assert np.array_equal(arrays["field.values"], (values * factor).astype(np.float32))
        shown = values * factor
        scale = map_scale(shown, (float(shown.min()), float(shown.max())))
        bar = head["bars"]["field"]
        assert (bar["low"], bar["high"]) == scale.ends, quantity
        levels = head["layers"][0]["contours"]["levels"]
        assert len(levels) == CONTOUR_LEVELS
        assert math.isclose(levels[0], scale.low + 0.5 * (scale.high - scale.low) / CONTOUR_LEVELS)
        assert np.array_equal(
            arrays["outline.points"], fluid_outline_nm(fields).reshape(-1, 2).astype(np.float32)
        )
        assert scene.encode()


def test_scenes_a_signed_fields_tables_follow_the_users_charge_colours(
    fields: SolutionFields,
) -> None:
    # The potential crosses zero: its map is diverging, a positive value in the colour the
    # user's setting gives a positive charge, and the dark table the same map's dark pair.
    for positive, light, dark in (
        ("blue", "diverging_r", "diverging_dark_r"),
        ("red", "diverging", "diverging_dark"),
    ):
        scene = field(fields, "potential", look=Look(positive=positive))  # type: ignore[arg-type]
        bar = scene.head["bars"]["field"]
        assert bar["low"] < 0.0 < bar["high"]
        assert np.array_equal(scene.arrays[bar["light"]], lookup_table(light))
        assert np.array_equal(scene.arrays[bar["dark"]], lookup_table(dark))
    one_signed = field(fields, "c_Na+_mol_m3", look=Look(positive="red"))
    assert np.array_equal(
        one_signed.arrays[one_signed.head["bars"]["field"]["light"]], lookup_table("viridis")
    )


def test_scenes_a_head_that_holds_no_finite_number_is_refused(fields: SolutionFields) -> None:
    # A NaN sent as a bar's end draws a blank bar the user reads as a range.
    with pytest.raises(InvalidValueError, match="finite"):
        field(fields, "potential", look=Look(), typed=(math.nan, 1.0))


def _plane() -> Plane:
    layers = (
        {"id": "wall", "kind": "line", "role": "wall", "points_nm": [0.0, 1.0, 2.0, 3.0]},
        {
            "id": "pore",
            "kind": "polygon",
            "role": "pore",
            "points_nm": [0.0, 0.0, 1.0, 0.0, 1.0, 1.0],
        },
        {
            "id": "domain-protein",
            "kind": "domain",
            "role": "domain",
            "domain": "protein",
            "rings": [[0.0, 0.0, 2.0, 0.0, 2.0, 2.0, 0.0, 0.0]],
        },
        {
            "id": "mesh",
            "kind": "mesh",
            "vertices_nm": [0.0, 0.0, 1.0, 0.0, 0.0, 1.0],
            "triangles": [0, 1, 2],
            "values": [0],
            "palette": ["#a8cfe6"],
            "legend": ["electrolyte"],
            "categorical": True,
            "scale": [0.0, 1.0],
        },
        {
            "id": "residue",
            "kind": "points",
            "points_nm": [0.5, 0.5, 1.5, 1.5],
            "colours": ["#000000"] * 2,
        },
        {
            "id": "label-x",
            "kind": "label",
            "name": "Thickness",
            "value": 2.0,
            "unit": "nm",
            "anchor_nm": [3.0, 0.0],
        },
        {
            "id": "names",
            "kind": "names",
            "title": "Material names",
            "names": [{"text": "protein", "at_nm": [1.5, 0.5]}],
        },
        {
            "id": "density",
            "kind": "image",
            "scale": [0.0, 1.0],
            "bar": {"quantity": "Density", "unit": ""},
        },
    )
    return Plane("model", ("r (nm)", "z (nm)"), (0.0, 3.0, -1.0, 3.0), layers)


def test_scenes_a_plane_keeps_each_layers_points_and_refuses_a_picture_without_its_grid() -> None:
    # A layer dropped, a ring left open where a polygon closes, or a picture sent as an image
    # in place of its values would each draw a map that differs from the view's.
    plane = _plane()
    grid = Grid(np.array([0.0, 1.0, 2.0]), np.array([0.0, 1.0]), np.array([[0.25, 0.75]]))
    scene = from_plane(plane, look=Look(), grids={"density": grid})
    kinds = [layer["kind"] for layer in scene.head["layers"]]
    assert kinds == ["lines", "lines", "regions", "cells", "points", "labels", "labels", "grid"]
    arrays = scene.arrays
    assert np.array_equal(arrays["wall.points"], np.array([[0, 1], [2, 3]], dtype=np.float32))
    assert np.array_equal(
        arrays["pore.points"], np.array([[0, 0], [1, 0], [1, 1], [0, 0]], dtype=np.float32)
    )
    assert arrays["domain-protein.ring.0"].shape == (4, 2)
    assert np.array_equal(arrays["mesh.triangles"], np.array([[0, 1, 2]], dtype=np.uint32))
    assert np.array_equal(
        arrays["residue.points"], np.array([[0.5, 0.5], [1.5, 1.5]], dtype=np.float32)
    )
    assert scene.head["layers"][5]["labels"][0]["at_nm"] == [3.0, 0.0]
    assert scene.head["layers"][6]["labels"] == [{"text": "protein", "at_nm": [1.5, 0.5]}]
    assert np.array_equal(arrays["density.values"], np.array([[0.25, 0.75]], dtype=np.float32))
    with pytest.raises(InvalidValueError, match="density"):
        from_plane(plane, look=Look())


def _two_materials() -> MeshElements:
    # A 6 nm by 4 nm grid of 1 nm squares, each cut in two: membrane for r < 2 nm, protein beyond.
    vertices = np.array([(r, z) for z in range(5) for r in range(7)], dtype=float) * 1e-9
    triangles = []
    for z in range(4):
        for r in range(6):
            a = 7 * z + r
            triangles += [(a, a + 1, a + 8), (a, a + 8, a + 7)]
    triangle = np.array(triangles)
    centres_r = vertices[triangle].mean(axis=1)[:, 0] * 1e9
    material = (centres_r > 2.0).astype(int)
    ones = np.ones(len(triangle))
    return MeshElements(vertices, triangle, ones, ones, ones, material, ("membrane", "protein"))


def test_scenes_each_material_is_named_inside_its_own_elements_away_from_the_others() -> None:
    # A name written over the wrong material, or at its edge with another, misleads the reader
    # who cannot tell the two fills apart (WCAG 2.2 1.4.1); one outside the extent is not seen.
    elements = _two_materials()
    centres = (elements.vertices_m * 1e9)[elements.triangles].mean(axis=1)
    names = material_names(elements, (0.0, 6.0, 0.0, 4.0))
    assert [name["text"] for name in names] == ["membrane", "protein"]
    for index, name in enumerate(names):
        at = np.array(name["at_nm"])
        held = np.flatnonzero(np.all(np.isclose(centres, at), axis=1))
        assert held.size == 1
        assert elements.material[held[0]] == index
    # The protein's widest room is r from 3 to 5 nm, two edges from the membrane and the extent.
    assert 3.0 <= names[1]["at_nm"][0] <= 5.0
    assert 1.0 <= names[1]["at_nm"][1] <= 3.0
    assert [name["text"] for name in material_names(elements, (0.0, 2.0, 0.0, 4.0))] == ["membrane"]
