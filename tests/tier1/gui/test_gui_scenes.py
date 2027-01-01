"""The shared views' scenes carry the library's numbers as they are."""

from __future__ import annotations

import inspect
import json
import math
import re
import shutil
import struct
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import numpy as np
import pytest

from nanopnp.api.project import Project
from nanopnp.core.errors import InvalidValueError
from nanopnp.core.quantities import DISPLAY, UNITS, ion_label
from nanopnp.core.quantities import quantity as catalogued
from nanopnp.geometry.profile import load_profile, write_profile
from nanopnp.gui.geometry import lookup_table
from nanopnp.gui.web.chart import Axis, Chart, Panel, Series
from nanopnp.gui.web.numbers import Style, science, shown, typeset
from nanopnp.gui.web.plane import Plane
from nanopnp.gui.web.runs import sweep_file
from nanopnp.gui.web.screens import SUITES
from nanopnp.gui.workbench.interface import Arrays, Context, Look
from nanopnp.gui.workbench.opened import Opened
from nanopnp.gui.workbench.scenes import (
    BOUNDARY,
    CONTOUR_LEVELS,
    LINEAR_ONLY,
    BarColours,
    Grid,
    colours_of,
    field,
    from_plane,
    molecule,
    plot,
    revolved,
    table,
)
from nanopnp.gui.workbench.states import SHARED, Workbench
from nanopnp.gui.workbench.suites import SIDES
from nanopnp.io.case import PROFILE_FORMAT
from nanopnp.io.results import MaterialLook
from nanopnp.mesh.adapter import from_ngsolve
from nanopnp.mesh.primitives import mesh_cylinder_pore
from nanopnp.plot.data import (
    MeshElements,
    axial_cutline,
    fluid_outline_nm,
    map_scale,
    mesh_elements,
)
from nanopnp.post.export import SolutionFields, fields_of
from nanopnp.post.fields import field_values, subdivided
from tests import REPOSITORY
from tests.gui.gui_server import fixture_project
from tests.tier1.physics.test_analysis import FIRST, FIRST_FIELDS, _populated

# Each quantity, and the factor from its SI values to the display unit the map draws in.
SHOWN = (
    ("potential", DISPLAY["potential"].per_SI),
    ("c_Na+_mol_m3", DISPLAY["concentration"].per_SI),
)


@pytest.fixture(scope="module")
def pore() -> tuple[SolutionFields, MeshElements]:
    mesh = mesh_cylinder_pore(FIRST, maxh_nm=4.0, wall_h_nm=1.0)
    return fields_of(_populated(mesh, FIRST_FIELDS)), mesh_elements(from_ngsolve(mesh))


@pytest.fixture(scope="module")
def fields(pore: tuple[SolutionFields, MeshElements]) -> SolutionFields:
    return pore[0]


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
        field(
            fields, "potential", look=Look(), colours={"field": BarColours(low=math.nan, high=1.0)}
        )


def _sent(arrays: Arrays, held: frozenset[str] = frozenset()) -> dict[str, dict[str, Any]]:
    # Each array's descriptor, with the bytes at its offset under `bytes`.
    body = arrays.encode(held)
    (length,) = struct.unpack_from("<I", body)
    start = 4 + length + -(4 + length) % 8
    found = {}
    for each in json.loads(body[4 : 4 + length])["arrays"]:
        size = np.dtype(each["dtype"]).itemsize * math.prod(each["shape"])
        at = each["offset"]
        found[each["name"]] = {
            **each,
            "bytes": None if at is None else body[start + at : start + at + size],
        }
    sent = sum(math.ceil(len(each["bytes"]) / 8) * 8 for each in found.values() if each["bytes"])
    assert len(body) == start + sent
    return found


def test_ver124_a_an_arrays_key_is_its_own_and_a_held_array_is_sent_without_its_bytes() -> None:
    values = np.array([[1, 2, 3], [4, 5, 6]], dtype=np.int32)
    other = values.copy()
    other[1, 2] = 7
    given = {
        "held": values,
        "sent": np.array([0.5, 1.5, 2.5], dtype=np.float32),
        "same": values.copy(),
        "shape": values.reshape(3, 2),
        "dtype": values.astype(np.uint32),
        "byte": other,
    }
    whole = _sent(Arrays({}, given))
    keys = {name: each["key"] for name, each in whole.items()}
    assert _sent(Arrays({"title": "again"}, {"held": values}))["held"]["key"] == keys["held"]
    assert keys["same"] == keys["held"]
    assert len({keys[name] for name in ("held", "sent", "shape", "dtype", "byte")}) == 5

    spared = _sent(Arrays({}, given), frozenset({keys["held"], "0123456789abcdef"}))
    for name, each in spared.items():
        left_out = name in ("held", "same")
        assert (each["offset"] is None, each["bytes"] is None) == (left_out, left_out)
        assert (each["dtype"], each["shape"]) == (whole[name]["dtype"], whole[name]["shape"])
        if not left_out:
            assert each["bytes"] == whole[name]["bytes"] == given[name].tobytes()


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
    assert scene.head["layers"][6]["labels"] == [
        {"text": "protein", "at_nm": [1.5, 0.5], "outline": None}
    ]
    assert np.array_equal(arrays["density.values"], np.array([[0.25, 0.75]], dtype=np.float32))
    with pytest.raises(InvalidValueError, match="density"):
        from_plane(plane, look=Look())


def test_scenes_a_plane_keeps_a_regions_fill_a_meshs_picked_material_and_band_and_the_key() -> None:
    # A map that drops a domain's fill, the mesh's picked material or its quality band, the
    # names of the lines in their colours, or a boundary's pick, draws less than the view's own
    # drawing of the plane and cannot pick what it draws.
    hole = [1.0, 1.0, 2.0, 1.0, 2.0, 2.0, 1.0, 2.0, 1.0, 1.0]
    outer = [0.0, 0.0, 4.0, 0.0, 4.0, 4.0, 0.0, 4.0, 0.0, 0.0]
    layers = (
        {
            "id": "role-cis",
            "kind": "line",
            "role": "boundary",
            "segments": True,
            "points_nm": [0.0, 4.0, 4.0, 4.0],
            "title": "Cis boundary",
            "colour": "#2a78d6",
            "pick": "cis",
        },
        {"id": "pore", "kind": "polygon", "role": "pore", "points_nm": [0.0, 0.0, 1.0, 0.0]},
        {
            "id": "domain-membrane",
            "kind": "domain",
            "role": "domain",
            "domain": "membrane",
            "title": "Membrane",
            "fill": "#9a9a9a",
            "filled": True,
            "picked": True,
            "rings": [outer, hole],
        },
        {
            "id": "domain-protein",
            "kind": "domain",
            "role": "domain",
            "domain": "protein",
            "fill": "#e0b0a0",
            "filled": False,
            "rings": [hole],
        },
        {
            "id": "mesh",
            "kind": "mesh",
            "vertices_nm": [0.0, 0.0, 1.0, 0.0, 0.0, 1.0, 1.0, 1.0],
            "triangles": [0, 1, 2, 1, 3, 2, 0, 3, 2],
            "material": [0, 1, 1],
            "values": [0.2, 0.5, 0.9],
            "palette": ["#440154", "#fde725"],
            "scale": [0.0, 1.0],
            "colour": "sicn",
            "outlined": [0, 2],
            "focus": 1,
        },
    )
    plane = Plane("model", ("r (nm)", "z (nm)"), (0.0, 4.0, 0.0, 4.0), layers)
    scene = from_plane(plane, look=Look())
    head, arrays = scene.head, scene.arrays
    cis, pore, membrane, protein, mesh = head["layers"]
    assert (cis["colour"], cis["keyed"], cis["title"]) == ("#2a78d6", True, "Cis boundary")
    assert (cis["pick"], pore["pick"]) == ("cis", None)
    assert pore["keyed"] is False
    assert (membrane["fill"], membrane["role"]) == ("#9a9a9a", "picked")
    corners = arrays[membrane["points"]].astype(np.float64)[arrays[membrane["triangles"]]]
    (ar, az), (br, bz), (cr, cz) = corners[:, 0].T, corners[:, 1].T, corners[:, 2].T
    areas = 0.5 * np.abs((br - ar) * (cz - az) - (cr - ar) * (bz - az))
    # Filled even-odd: the outline's 16 nm² less the hole's 1 nm², nothing inside the hole.
    assert math.isclose(float(areas.sum()), 15.0, rel_tol=1e-6)
    centres = corners.mean(axis=1)
    assert not np.any((centres > 1.0).all(axis=1) & (centres < 2.0).all(axis=1))
    assert (protein.get("fill"), protein["role"]) == (None, "domain")
    assert np.array_equal(arrays[mesh["focus"]], np.array([1, 2], dtype=np.uint32))
    assert np.array_equal(arrays[mesh["outlined"]], np.array([0, 2], dtype=np.uint32))
    assert mesh["bar"] == "mesh"
    assert scene.encode()


def test_scenes_a_log_bar_draws_its_values_levels_and_ticks_in_log10_of_the_value(
    fields: SolutionFields,
) -> None:
    # A scale applied twice, the values left linear under a log bar, a low end taken from a
    # value at or below zero, or a tick's text written from its coordinate in place of its value
    # each moves one of these numbers.
    look = Look()
    factor = DISPLAY["concentration"].per_SI
    shown = field_values(fields, "c_Na+_mol_m3")[2] * factor
    scene = field(fields, "c_Na+_mol_m3", look=look, colours=colours_of({"field.scale": "log"}))
    bar = scene.head["bars"]["field"]
    low, high = float(shown[shown > 0.0].min()), float(shown.max())
    assert (bar["scale"], bar["low"], bar["high"]) == ("log", low, high)
    assert bar["span"] == [math.log10(low), math.log10(high)]
    # A log scale clips at its low end alone: its high end is the largest value.
    assert bar["clipped_ends"] == [bool((shown < low).any()), False]
    expected = np.log10(np.maximum(shown, low)).astype(np.float32)
    assert np.array_equal(scene.arrays["field.values"], expected)
    powers = [k for k in range(-30, 30) if low <= 10.0**k <= high]
    assert [tick["at"] for tick in bar["ticks"]] == [float(k) for k in powers]
    unit = bar["unit"]
    assert [tick["text"] for tick in bar["ticks"]] == [
        look.text(10.0**k, unit, exact=True) for k in powers
    ]
    contours = scene.head["layers"][0]["contours"]
    assert contours["texts"] == [look.text(10.0**level, unit) for level in contours["levels"]]


def test_scenes_a_linear_bar_numbers_round_ticks_zero_among_them_and_notes_the_values_ends(
    fields: SolutionFields,
) -> None:
    # A bar centred on zero spans twice the values it holds: with no number between its ends and
    # no note, 0 to 50 mV reads as -50 to 50 mV.
    look = Look()
    shown = field_values(fields, "potential")[2] * DISPLAY["potential"].per_SI
    scene = field(fields, "potential", look=look)
    bar = scene.head["bars"]["field"]
    at = [tick["at"] for tick in bar["ticks"]]
    assert 3 <= len(at) <= 9 and 0.0 in at
    assert all(bar["low"] <= value <= bar["high"] for value in at)
    steps = np.diff(at)
    assert steps == pytest.approx(steps[0], rel=1e-9)
    mantissa = steps[0] / 10.0 ** math.floor(math.log10(steps[0]) + 1e-9)
    assert min(abs(mantissa - k) for k in (1.0, 2.0, 5.0)) < 1e-9
    assert [tick["text"] for tick in bar["ticks"]] == [
        look.text(v, bar["unit"], exact=True) for v in at
    ]
    least, most = (look.text(float(end), bar["unit"]) for end in (shown.min(), shown.max()))
    assert (least, most) != (bar["low_text"], bar["high_text"])
    assert f"Whole field: {least} to {most}." in scene.head["notes"]
    # A log scale whose ends hold no power of ten has no tick of its own to number.
    narrow = colours_of({"field.scale": "log", "field.low": "0.2", "field.high": "0.9"})
    ticks = field(fields, "c_Na+_mol_m3", look=look, colours=narrow).head["bars"]["field"]["ticks"]
    at_log = [math.log10(value) for value in (0.2, 0.4, 0.6, 0.8)]
    assert [tick["at"] for tick in ticks] == pytest.approx(at_log)
    assert ticks[0]["text"] == look.text(0.2, "M", exact=True)


def test_scenes_a_symmetric_log_bar_spreads_both_signs_about_its_linear_width(
    fields: SolutionFields,
) -> None:
    # A width taken from the smaller end, a sign lost, or ticks left past nine would draw the
    # potential's two signs unevenly or crowd the bar.
    look = Look()
    shown = field_values(fields, "potential")[2] * DISPLAY["potential"].per_SI
    linear = map_scale(shown, (float(shown.min()), float(shown.max())))
    scene = field(fields, "potential", look=look, colours=colours_of({"field.scale": "symlog"}))
    bar = scene.head["bars"]["field"]
    assert (bar["low"], bar["high"]) == linear.ends
    width = 1e-3 * max(abs(linear.low), abs(linear.high))
    expected = np.sign(shown) * np.log10(1.0 + np.abs(shown) / width)
    assert np.array_equal(scene.arrays["field.values"], expected.astype(np.float32))
    ticks = bar["ticks"]
    assert 0 < len(ticks) <= 9
    values = [np.sign(t["at"]) * width * (10.0 ** abs(t["at"]) - 1.0) for t in ticks]
    for tick, value in zip(ticks, values, strict=True):
        assert tick["text"] == look.text(float(value), bar["unit"])
    typed = field(
        fields,
        "potential",
        look=look,
        colours=colours_of({"field.scale": "symlog", "field.width": "0.5"}),
    )
    assert typed.head["bars"]["field"]["span"][1] == math.log10(1.0 + linear.high / 0.5)


def test_ver125_d_a_centred_scale_is_symmetric_where_no_value_differs_from_zero() -> None:
    # Two runs that agree in the close-up draw no middle colour, or a bar of no width, where the
    # scale falls back on one that is not centred.
    for values in (np.zeros(4), np.full(4, np.nan), np.array([])):
        scale = map_scale(values, (0.0, 0.0), centred=True)
        assert scale.ends == (-0.5, 0.5) and scale.signed
    # The 99th percentile of a field zero but in one cell is zero: its largest size takes over.
    lone = np.zeros(1000)
    lone[0] = -2.0
    assert map_scale(lone, (0.0, 0.0), centred=True).ends == (-2.0, 2.0)


def test_scenes_a_range_typed_from_its_greater_end_reverses_the_colours_not_one_colour(
    fields: SolutionFields,
) -> None:
    # Ends taken as typed clip every value to one end and draw the map in one colour; ends
    # swapped with the tables left alone drop the reversal the user typed.
    look = Look()
    shown = field_values(fields, "potential")[2] * DISPLAY["potential"].per_SI
    low, high = float(np.percentile(shown, 25)), float(np.percentile(shown, 75))
    ascending = field(
        fields, "potential", look=look, colours=colours_of({"field.low": low, "field.high": high})
    )
    flipped = field(
        fields, "potential", look=look, colours=colours_of({"field.low": high, "field.high": low})
    )
    bar, reversed_bar = ascending.head["bars"]["field"], flipped.head["bars"]["field"]
    assert (bar["reversed"], reversed_bar["reversed"]) == (False, True)
    assert (reversed_bar["low"], reversed_bar["high"]) == (low, high)
    assert reversed_bar["span"] == bar["span"]
    assert np.array_equal(flipped.arrays["field.values"], ascending.arrays["field.values"])
    for theme in ("light", "dark"):
        assert np.array_equal(
            flipped.arrays[reversed_bar[theme]], ascending.arrays[bar[theme]][::-1]
        )
    logged = colours_of({"field.scale": "log", "field.low": "10", "field.high": "1"})["field"]
    assert (logged.typed, logged.reversed) == ((1.0, 10.0), True)


def test_scenes_a_planes_cells_and_grid_bars_take_the_chosen_colours_and_a_log_falls_back() -> None:
    # A cells' or a grid's bar that ignores the chosen scale or colour map, or a log bar over
    # values none of which is above zero drawn with no word of why, misleads the reader.
    plane = _plane()
    layers = [dict(layer) for layer in plane.layers]
    mesh = next(layer for layer in layers if layer["id"] == "mesh")
    mesh.update(categorical=False, values=[-4.0], scale=[-4.0, -1.0])
    # The layer's own range is the log scale's high end; its low end, 0, is not above zero.
    next(layer for layer in layers if layer["id"] == "density")["scale"] = [0.0, 10.0]
    grid = Grid(np.array([0.0, 1.0, 2.0]), np.array([0.0, 1.0]), np.array([[1e-3, 10.0]]))
    chosen = colours_of(
        {"density.scale": "log", "density.palette": "magma", "mesh.scale": "log", "view": "x"}
    )
    scene = from_plane(
        Plane(plane.frame, plane.axes, plane.extent_nm, tuple(layers)),
        look=Look(),
        grids={"density": grid},
        colours=chosen,
    )
    bars = scene.head["bars"]
    assert (bars["density"]["scale"], bars["density"]["span"]) == ("log", [-3.0, 1.0])
    assert np.array_equal(scene.arrays["density.values"], np.array([[-3.0, 1.0]], np.float32))
    assert np.array_equal(scene.arrays[bars["density"]["light"]], lookup_table("magma"))
    assert bars["mesh"]["scale"] == "linear"
    assert LINEAR_ONLY in scene.head["notes"]


def test_scenes_a_grids_value_at_a_point_is_its_quads_and_none_outside_or_clear() -> None:
    # An index off by one, the axes swapped, or a quad's far edge left out reads the wrong value
    # under the pointer.
    grid = Grid(
        np.array([0.0, 1.0, 3.0]),
        np.array([-1.0, 0.0, 2.0]),
        np.array([[1.0, 2.0], [3.0, math.nan]]),
    )
    assert grid.at(0.5, -0.5) == 1.0
    assert grid.at(2.0, -0.5) == 2.0
    assert grid.at(0.5, 1.0) == 3.0
    assert grid.at(0.0, 2.0) == 3.0
    assert grid.at(2.5, 1.5) is None
    assert grid.at(3.5, 0.0) is None
    assert grid.at(0.5, -1.5) is None


def test_ver125_b_a_molecules_switch_carries_the_icon_its_scene_names_and_none_where_none() -> None:
    # Dropped by the scene, an icon would leave the switch as words with nothing to say why.
    switches = [
        {"id": "cut", "label": "Cut", "on": True, "icon": "clip"},
        {"id": "own", "label": "A plugin's own", "on": False},
    ]
    scene = molecule({}, {}, background="theme", switches=switches)
    assert [each["icon"] for each in scene["switches"]] == ["clip", None]


def test_scenes_a_plots_picks_keep_a_key_per_point_and_refuse_a_series_it_lacks() -> None:
    # A key shifted by one point would show another run than the one clicked, with no error.
    series = (
        Series("sweep", "Sweep", (-0.1, 0.0, 0.1), (1.0, 2.0, 3.0), "#000000"),
        Series("runs", "Runs", (0.05,), (2.5,), "#ff0000", marks=True),
    )
    chart = Chart((Panel(Axis("bias (mV)"), Axis("current (nA)")),), series)
    keys = {"sweep": ["a", None, "c"], "runs": ["r"]}
    scene = plot(chart, look=Look(), picks=keys, pick="analysis/show", context={"root": "/p"})
    assert scene["picks"] == keys
    assert scene["writes"] == {"pick": "analysis/show"}
    assert scene["context"] == {"root": "/p"}
    plain = plot(chart, look=Look())
    assert plain["picks"] is None and plain["writes"] == {"pick": None}
    with pytest.raises(InvalidValueError, match="no series"):
        plot(chart, look=Look(), picks={"lost": ["a"]}, pick="analysis/show")
    with pytest.raises(InvalidValueError, match="3 points and 2 keys"):
        plot(chart, look=Look(), picks={"sweep": ["a", "b"]}, pick="analysis/show")


def test_ver103_f_a_plot_of_the_cutline_holds_each_value_whole_and_its_table_the_same(
    fields: SolutionFields,
) -> None:
    # A value rounded for its text, or a gap closed up, draws another curve than the library's.
    _, factor = SHOWN[0]
    z_nm, values = axial_cutline(fields, "potential", r_nm=0.0)
    samples = [float(value) * factor if math.isfinite(value) else None for value in values]
    line = Series("cut", "r = 0 nm", tuple(float(z) for z in z_nm), tuple(samples), "#000000")
    chart = Chart((Panel(Axis("z (nm)"), Axis("potential (mV)")),), (line,))
    scene = plot(chart, look=Look())
    (series,) = scene["series"]
    assert series["x"] == list(z_nm)
    assert series["y"] == samples
    assert any(value is not None for value in samples)
    cells = scene["table"]["rows"]
    assert [[cell["value"] for cell in row] for row in cells] == [
        [z, value] for z, value in zip(series["x"], samples, strict=True)
    ]


def test_ver103_z_a_tables_rows_under_rows_are_refused_where_no_page_could_draw_them() -> None:
    # A row under none, or a button that writes nowhere, is drawn as an ordinary row with no word.
    rows = [["Sweep"], ["Point 1"], ["Run"]]
    parts = {"keys": ["s", "s:1", "r"], "levels": [0, 1, 0], "opens": [True, None, None]}

    def drawn(**changed: object) -> dict[str, object]:
        held = {**parts, "fold": "study/fold", **changed}
        return table("Runs", ["Run"], rows, **held)  # type: ignore[arg-type]

    scene = drawn(pace_ms=500)
    assert (scene["levels"], scene["opens"]) == (parts["levels"], parts["opens"])
    assert scene["writes"]["fold"] == "study/fold"  # type: ignore[index]
    assert scene["pace_ms"] == 500
    for changed, said in (
        ({"levels": [0, 1]}, "3 rows and 2 levels"),
        ({"opens": [True]}, "3 rows and 1 opens"),
        ({"levels": [0, 2, 0]}, "row 1 has the level 2"),
        ({"levels": [1, 0, 0]}, "first row is of level 1"),
        ({"groups": ["a", "b", "b"]}, "row 1 is of level 1 and not in the group"),
        ({"keys": [None, "s:1", "r"]}, "row 0 opens and has no key"),
        ({"keys": None}, "row 0 opens and has no key"),
        ({"opens": [None, True, None]}, "row 1 opens and stands under another"),
        ({"fold": None}, "names the write"),
        ({"pace_ms": 0}, "pace_ms"),
    ):
        with pytest.raises(InvalidValueError, match=said):
            drawn(**changed)


def _inside(points: np.ndarray, corners: np.ndarray) -> np.ndarray:
    # Whether each point lies in any of the triangles, by its barycentric coordinates.
    a, b, c = corners[:, 0], corners[:, 1], corners[:, 2]
    v0, v1 = b - a, c - a
    v2 = points[:, None, :] - a[None]
    det = v0[:, 0] * v1[:, 1] - v0[:, 1] * v1[:, 0]
    s = (v2[..., 0] * v1[:, 1] - v2[..., 1] * v1[:, 0]) / det
    t = (v0[:, 0] * v2[..., 1] - v0[:, 1] * v2[..., 0]) / det
    tolerance = 1e-9
    return np.any((s >= -tolerance) & (t >= -tolerance) & (s + t <= 1 + tolerance), axis=1)


def test_scenes_a_revolutions_faces_are_parted_once_each_by_the_material_whose_element_holds_them(
    pore: tuple[SolutionFields, MeshElements],
) -> None:
    # A triangle given to the wrong material, given twice or dropped, or a material the field
    # does not map drawn with values, moves the parts away from the mesh's own elements.
    fields, mesh = pore
    vertices = np.asarray(mesh.vertices_m)[:, :2] * 1e9
    looks = {
        "membrane": MaterialLook(opacity=0.3, colour="#ff0000"),
        BOUNDARY: MaterialLook(opacity=0.7),
    }
    for quantity, unmapped in (("potential", set()), ("c_Na+_mol_m3", {"membrane"})):
        scene = revolved(fields, quantity, look=Look(), mesh=mesh, looks=looks)
        head, arrays = scene.head, scene.arrays
        parts = {part["id"]: part for part in head["parts"]}
        assert list(parts) == [*mesh.materials, BOUNDARY]
        faces = np.asarray(arrays["faces.points"], dtype=np.float64)
        given: list[np.ndarray] = []
        for index, material in enumerate(mesh.materials):
            part = parts[material]
            own = vertices[np.asarray(mesh.triangles)[np.asarray(mesh.material) == index]]
            if material in unmapped:
                assert part["values"] is None
                assert (part["colour"], part["opacity"]) == ("#ff0000", 0.3)
                points = np.asarray(arrays[part["points"]], dtype=np.float64)
                triangles = np.asarray(arrays[part["triangles"]])
                assert len(triangles) == 2 * len(own)
                count = len(vertices)
                assert np.allclose(points[:count, [0, 2]], vertices, atol=1e-5)
                assert np.allclose(points[:count, 1], 0.0, atol=1e-5)
                continue
            assert part["values"] == "faces.values"
            triangles = np.asarray(arrays[part["triangles"]], dtype=np.int64)
            given.append(triangles)
            # Each triangle's centroid at 0° (y = 0) or at 270° (x = 0) lies in this material.
            centres = faces[triangles].mean(axis=1)
            at_zero = np.abs(centres[:, 1]) < 1e-6
            r = np.where(at_zero, centres[:, 0], -centres[:, 1])
            assert _inside(np.stack([r, centres[:, 2]], axis=1), own).all(), material
        every = np.sort(np.concatenate(given), axis=None)
        assert np.array_equal(every, np.sort(np.asarray(arrays["faces.triangles"]), axis=None))
        assert sum(len(t) for t in given) == len(arrays["faces.triangles"])
        boundary = parts[BOUNDARY]
        assert (boundary["values"], boundary["opacity"]) == (None, 0.7)
        assert boundary["triangles"] == "shell.triangles"


_THIN, _GAP = "\N{THIN SPACE}", "\N{NARROW NO-BREAK SPACE}"
_TIMES = f"{_THIN}\N{MULTIPLICATION SIGN}{_THIN}"


def test_a_catalogue_unit_that_is_written_by_its_name_reads_as_words() -> None:
    names = {unit.pint for unit in UNITS.values()}
    written = {name: shown(2.0, name, figures=3, style="prefixes") for name in names}
    assert [name for name, text in written.items() if name in text] == []


@pytest.mark.parametrize(
    ("value", "unit", "style", "expected"),
    [
        (-0.02, "volt", "prefixes", f"\N{MINUS SIGN}20.0{_GAP}mV"),
        (-0.02, "volt", "powers", f"\N{MINUS SIGN}2.00{_TIMES}10⁻²{_GAP}V"),
        (1.024e-16, "dimensionless", "prefixes", f"1.02{_TIMES}10⁻¹⁶"),
        (1.024e-16, "dimensionless", "powers", f"1.02{_TIMES}10⁻¹⁶"),
        (-4.2e-5, "dimensionless", "prefixes", f"\N{MINUS SIGN}4.20{_TIMES}10⁻⁵"),
        (1e9, "dimensionless", "prefixes", "10⁹"),
        (-3, "dimensionless", "prefixes", "\N{MINUS SIGN}3"),
        (-0.5, "dimensionless", "prefixes", "\N{MINUS SIGN}0.500"),
        # Under 1 fm no prefix fits a length: a and z are a charge's alone.
        (2.42e-6, "nanometer", "prefixes", f"2.42{_GAP}fm"),
        (8.11e-7, "nanometer", "prefixes", f"8.11{_TIMES}10⁻¹⁶{_GAP}m"),
        # A length of zero read *0 m* beside a limit in nm.
        (0.0, "nanometer", "prefixes", f"0{_GAP}nm"),
        (0.0, "volt", "prefixes", f"0{_GAP}V"),
        (-2.2e-9, "nanometer", "prefixes", f"\N{MINUS SIGN}2.20{_TIMES}10⁻¹⁸{_GAP}m"),
        # A name such as *newton* or *meter ** 3 / second* is the units library's, not a reader's.
        (412.7, "second", "prefixes", f"413{_GAP}s"),
        (-1.2e-11, "newton", "prefixes", f"\N{MINUS SIGN}1.20{_TIMES}10⁻¹¹{_GAP}N"),
        (3.4e-17, "meter ** 3 / second", "powers", f"3.40{_TIMES}10⁻¹⁷{_GAP}m³/s"),
    ],
)
def test_a_number_is_written_with_the_true_minus_and_its_power_of_ten_raised(
    value: float, unit: str, style: Style, expected: str
) -> None:
    # A hyphen-minus reads as a dash in the workbench's type, and 1.02e-16 as code: each says
    # the number wrongly to the eye, in either style.
    assert shown(value, unit, figures=3, style=style) == expected


@pytest.mark.parametrize(
    ("value", "unit", "style", "computed", "typed"),
    [
        (48.0e-12, "ampere", "prefixes", f"48.00{_GAP}pA", f"48{_GAP}pA"),
        (47.99e-12, "ampere", "prefixes", f"47.99{_GAP}pA", f"47.99{_GAP}pA"),
        (48.0e-12, "ampere", "powers", f"4.800{_TIMES}10⁻¹¹{_GAP}A", f"4.8{_TIMES}10⁻¹¹{_GAP}A"),
        (0.15, "M", "prefixes", f"0.1500{_GAP}M", f"0.15{_GAP}M"),
        (0.15, "molar", "prefixes", f"150.0{_GAP}mM", f"150{_GAP}mM"),
        (0.0, "ampere", "prefixes", f"0{_GAP}A", f"0{_GAP}A"),
        (12345.0, "", "prefixes", "12340", "12340"),
        # Rounding that carries adds no figure, at a decade and at a prefix.
        (9.99996, "nm", "prefixes", f"10.00{_GAP}nm", f"10{_GAP}nm"),
        (999.96, "nanometer", "prefixes", f"1.000{_GAP}µm", f"1{_GAP}µm"),
        (
            [0.15, None, 2.0],
            "M",
            "prefixes",
            f"0.1500{_GAP}M, not set, 2.000{_GAP}M",
            f"0.15{_GAP}M, not set, 2{_GAP}M",
        ),
    ],
)
def test_a_computed_number_keeps_its_zeros_and_one_that_was_typed_gains_none(
    value: object, unit: str, style: Style, computed: str, typed: str
) -> None:
    # 48 pA beside 47.99 pA reads as a number of less precision, and 0.1500 M as one that the user
    # did not type.
    look = Look(figures=4, style=style)
    assert look.words(value, unit) == computed
    assert look.words(value, unit, exact=True) == typed


@pytest.mark.parametrize(
    ("value", "unit", "style", "expected"),
    [
        (0.15, "molar", "prefixes", f"150{_GAP}mol m⁻³"),
        (0.07, "M", "prefixes", f"70.0{_GAP}mol m⁻³"),
        (-12, "elementary_charge", "prefixes", f"\N{MINUS SIGN}1.92{_GAP}aC"),
        (-12.0, "e", "powers", f"\N{MINUS SIGN}1.92{_TIMES}10⁻¹⁸{_GAP}C"),
        (1.0, "e", "prefixes", f"160{_GAP}zC"),
        (0.0, "e", "prefixes", f"0{_GAP}C"),
        (0.001, "e", "prefixes", f"1.60{_TIMES}10⁻²²{_GAP}C"),
        (8.11e-7, "nanometer", "prefixes", f"8.11{_TIMES}10⁻¹⁶{_GAP}m"),
        (0.5, "e nm⁻³", "prefixes", f"8.01{_TIMES}10⁷{_GAP}C m⁻³"),
        (2.8, "nanometer", "prefixes", f"2.80{_GAP}nm"),
        (0.02, "coulomb / meter ** 2", "prefixes", f"0.0200{_GAP}C m⁻²"),
    ],
)
def test_ver125_f_under_si_a_concentration_or_a_charge_off_by_its_factor_reads_plausibly(
    value: float, unit: str, style: Style, expected: str
) -> None:
    assert shown(value, unit, figures=3, style=style, units="si") == expected
    assert Look(units="si", style=style).words(value, unit) == expected
    # A user who never sets *Units* sees no text change, the least prefix among them.
    for number in (value, 1e-19 * (value or 1.0)):
        natural = shown(number, unit, figures=3, style=style, units="natural")
        assert natural == shown(number, unit, figures=3, style=style)
        assert "mol" not in natural and "aC" not in natural


@pytest.mark.parametrize(
    ("said", "read"),
    [
        ("(r, z) = (1.94, -7.44) nm", "(r, z) = (1.94, \u22127.44) nm"),
        ("at 2.28e-07.", "at 2.28\u2009\u00d7\u200910\u207b\u2077."),
        ("GLU 60-64, 2026-12-24, pore-2", "GLU 60-64, 2026-12-24, pore-2"),
        ("hash 12e4567890ab, folder a/-1", "hash 12e4567890ab, folder a/-1"),
    ],
)
def test_a_messages_numbers_are_typeset_and_its_ranges_dates_and_hashes_kept(
    said: str, read: str
) -> None:
    assert typeset(said) == read


def test_a_conservation_leg_keeps_its_mantissas_figures() -> None:
    # The legs of the charge's conservation read as they did before the number style moved.
    assert science(1.2e-3) == f"1.20{_TIMES}10⁻³"
    assert science(-2.5e-7, 1) == f"\N{MINUS SIGN}2{_TIMES}10⁻⁷"
    assert science(0.0) == "0"


@pytest.mark.parametrize(
    ("species", "label"),
    [("Na+", "Na⁺"), ("Cl-", "Cl⁻"), ("Ca2+", "Ca²⁺"), ("SO42-", "SO4²⁻"), ("H2O", "H2O")],
)
def test_a_concentration_is_labelled_with_its_ions_charge_raised(species: str, label: str) -> None:
    # A charge written inline, Na+, reads as a sum; a digit of the formula raised would change
    # the ion named.
    assert ion_label(species) == label
    assert catalogued(f"c_{species}_mol_m3").label == f"{label} concentration"


@pytest.mark.parametrize("scale", ["linear", "log"])
def test_ver125_g_a_concentration_map_under_si_is_the_natural_one_times_a_thousand(
    fields: SolutionFields, scale: str
) -> None:
    # A map whose bar alone, or whose values alone, were converted would read 1000 times off.
    colours = colours_of({"field.scale": scale})
    natural, si = (
        field(fields, "c_Na+_mol_m3", look=Look(units=units), colours=colours)
        for units in ("natural", "si")
    )
    told, read = (scene.head["bars"]["field"] for scene in (natural, si))
    assert (told["unit"], read["unit"]) == ("M", "mol m\u207b\u00b3")
    for end in ("low", "high"):
        assert read[end] == pytest.approx(1000.0 * told[end], rel=1e-12, abs=0.0)
    values, expected = (np.asarray(scene.arrays["field.values"]) for scene in (si, natural))
    shift = expected + 3.0 if scale == "log" else expected * 1000.0
    assert np.allclose(values, shift, rtol=1e-6, atol=0.0, equal_nan=True)


def test_ver125_g_a_range_typed_in_another_unit_than_the_bars_is_not_applied(
    fields: SolutionFields,
) -> None:
    # 0.1 to 0.5 typed in M, read as mol m\u207b\u00b3, would draw the whole field in one colour.
    look = Look(units="si")

    def bar(**parts: str) -> dict[str, Any]:
        colours = colours_of({f"field.{part}": value for part, value in parts.items()})
        scene = field(fields, "c_Na+_mol_m3", look=look, colours=colours)
        found: dict[str, Any] = scene.head["bars"]["field"]
        return found

    typed = {"palette": "viridis", "low": "0.1", "high": "0.5"}
    own = bar(palette="viridis")
    assert bar(**typed, unit="M") == own
    # Typed while the bar had no unit, before its map drew a concentration.
    assert bar(**typed, unit="") == own
    kept = bar(**typed, unit=own["unit"])
    assert (kept["low"], kept["high"]) == (0.1, 0.5)
    wide = {"scale": "symlog", "width": "0.5"}
    assert bar(**wide, unit="M") == bar(scale="symlog")
    assert bar(**wide, unit=own["unit"]) != bar(scale="symlog")


def test_ver125_h_a_bars_end_typed_with_a_unit_is_refused() -> None:
    with pytest.raises(InvalidValueError, match="is a finite number, not 150 mol/m"):
        colours_of({"field.low": "150 mol/m^3", "field.high": "300"})


KINDS_OF = {
    "molecular": "molecular",
    "meso": "continuum",
    "continuum": "continuum",
    "physics": "physics",
    "study": "study",
}
"""The kind of item each suite's tools show."""

EXAMPLE = REPOSITORY / "data" / "structures" / "clya-2wcd.pdb.gz"
"""The structure file the install ships."""

SHOWN_PATHS = {
    path
    for suite in SUITES
    for tool in suite.tools
    for path in (*tool.fields, *tool.parts, *tool.conditional)
}
"""The case paths a tool's form holds."""

LEADS = {"app:show-tool", "app:show-field", "app:new-study", "app:first-study"}
"""The commands that lead to a control."""

NOT_SCENES = {
    "tools",
    "pane",
    "states",
    "tree",
    "form",
    "file",
    "value",
    "marks",
    "choices",
    "export",
    "python",
    "notebook_address",
    "pair_marks",
    "difference_marks",
    "pair_value",
    "difference_value",
}
"""The reads that answer no view's scene. A read named here in error would go unwalked."""

UNBUILT = re.compile("not built|nothing is built", re.IGNORECASE)
"""What a map says over the lines it draws before its stage is built."""

NOTHING_MISSING = {
    "None.": "the protonation is built, or a PQR file is read, and there is nothing to list",
    "Nothing to build.": "a PQR file is read as it is",
    "All chains of a PQR file are used.": "a PQR file is read as it is",
    "No titratable groups.": "a PQR file sets every charge",
    "The net charge does not depend on the pH, because the PQR file sets every charge.": "as above",
    "A PQR file has one frame, so there is no RMSD to show.": "a PQR file is read as it is",
    "The model draws its own pore, so there is no molecule to draw.": "no structure is read",
    "The pore has no solid.": "no solid takes a permittivity",
    "This model has no density map, so atoms near a point cannot be listed.": "it is given",
    "No probe yet. Place one on a map, or add one under Probes and cuts.": "the tree's + adds one",
    "No cut yet. Place one on a map.": "the map's own tool places one",
    "No comparison yet. Choose Compare with shown in a run's menu.": "as it says",
    "Edit the outline to list the residues that it moves in or out of the protein.": "as it says",
    "Press Edit outline to list the vertices of the outline.": "as above",
    "Every model of this project is in use.": "there is no model to tidy",
    "No model has an update to take.": "there is no update to take",
    "My library has no models yet. Save a model of a project to it.": "a model's form saves it",
}
"""What each empty state with no button says, and why it holds none."""


def _said(form: Any, where: str) -> Iterator[tuple[str, str, object]]:  # noqa: ANN401 - a read's JSON
    # Each empty table of a form: its place, its words and its button.
    built = any(
        action["primary"] and action["id"] == "build" and action["held"] is None
        for section in form["sections"]
        for action in section["actions"]
    )
    for section in form["sections"]:
        for held in section["tables"]:
            # The form of the tool that builds a stage holds the button itself, under its tables.
            if not held["rows"] and not (built and "not built" in str(held["empty"]).lower()):
                yield f"{where} {held['id']}", str(held["empty"]), held["next"]


def _empty(scene: object, where: str) -> Iterator[tuple[str, str, object]]:
    # A scene that draws nothing: its place, its words and its button.
    head = scene.head if isinstance(scene, Arrays) else scene
    assert isinstance(head, dict), where
    drawn, words = True, " ".join(head.get("notes") or ())
    if "layers" in head:
        # A stage not built is drawn by its values alone, or by the stages before it.
        drawn = bool(head["layers"]) and not UNBUILT.search(words)
    elif "document" in head:
        drawn, words = head["empty"] is None, str(head["empty"])
    elif "series" in head:
        drawn = bool(head["series"])
    elif "rows" in head:
        drawn = bool(head["rows"])
    elif "studies" in head or "stages" in head:
        drawn = bool(head.get("studies") or head.get("columns"))
    else:
        assert "blocks" in head, f"{where} answers a scene the walk does not know"
    if not drawn:
        yield where, words, head["next"]


def _walked(project: Project) -> Iterator[tuple[str, str, object]]:
    # Every empty state of the seven suites' forms and scenes, by the tools' list.
    opened = Opened(Workbench(project.name, project=project))
    context = Context(project=project)
    root = str(project.root)
    for suite, kind in KINDS_OF.items():
        side = SIDES[suite](opened)
        reads, writes = side.reads(), side.writes()
        tools = [each["id"] for each in reads["tools"](context)]
        scenes = {name: read for name, read in reads.items() if name not in NOT_SCENES}
        for name in project.items(kind):
            item = f"{kind}/{name}"
            for tool in tools:
                yield from _said(reads["pane"](context, item, tool), f"pane {tool}")
                # Meso's views follow the tool shown.
                if suite == "meso":
                    writes["shown"](context, root, item, tool)
                    for read, scene in scenes.items():
                        yield from _empty(scene(context, model=name), f"{tool} {read}")
            if suite != "meso":
                for read, scene in scenes.items():
                    key = "study" if suite == "study" else "model"
                    yield from _empty(scene(context, **{key: name}), f"{suite} {read}")
    study = SIDES["study"](opened).reads()
    yield from _empty(study["map"](context), "study map")
    results = SIDES["analysis"](opened).reads()
    tree = results["tree"](context)
    nodes = [node for branch in tree["branches"] for node in _nodes(branch["nodes"])]
    for node in (each for each in nodes if "tool" in each):
        found = _said(results["pane"](context, node["id"], node["tool"]), f"pane {node['tool']}")
        yield from found
    for read, scene in results.items():
        if read not in NOT_SCENES and "group" not in _asked(scene):
            yield from _empty(scene(context), f"analysis {read}")
    library = SIDES["library"](opened).reads()
    for branch in library["tree"](context)["branches"]:
        for node in _nodes(branch["nodes"]):
            yield from _said(library["form"](context, node["id"]), f"form {node['id']}")
            yield from _empty(library["models"](context, node["id"]), f"library {node['id']}")
    yield from _empty(library["matrix"](context), "library matrix")


def _nodes(held: list[dict[str, Any]]) -> Iterator[dict[str, Any]]:
    for node in held:
        yield node
        yield from _nodes(node.get("nodes") or [])


def _asked(read: Any) -> set[str]:  # noqa: ANN401 - any read
    return {
        each.name
        for each in inspect.signature(read).parameters.values()
        if each.default is inspect.Parameter.empty and each.kind is not each.VAR_KEYWORD
    }


@pytest.mark.parametrize("state", ["empty", "first", SHARED])
def test_ver126_j_an_empty_state_leaves_the_user_no_way_on(
    state: str, tmp_path_factory: pytest.TempPathFactory
) -> None:
    root = tmp_path_factory.mktemp("held") / "project"
    if state == SHARED:
        # Its first study ran, and its second and third have no run.
        shutil.copytree(fixture_project(tmp_path_factory, SHARED), root)
        project = Project.open(root)
    else:
        project = Project.create(root, name=state)
    if state == "first":
        project.first_study(EXAMPLE)
    walked = list(_walked(project))
    assert walked, "nothing is empty, so the walk tests nothing"
    lost = [(where, words) for where, words, step in walked if step is None]
    assert [each for each in lost if each[1] not in NOTHING_MISSING] == []
    kinds = {"molecular", "continuum", "physics", "study"}
    items = {f"{kind}/{name}" for kind in kinds for name in project.items(kind)}  # type: ignore[arg-type]
    tools = {f"{suite.id}:{tool.id}" for suite in SUITES for tool in suite.tools}
    for where, _, step in walked:
        if step is None:
            continue
        assert isinstance(step, dict), where
        assert step["command"] in LEADS, where
        assert step["label"], where
        if step["command"].startswith("app:show"):
            assert step["args"]["item"] in items, where
            # A field with no tool named is found by the paths of the item's own tools.
            path = step["args"].get("path")
            assert step["args"].get("tool") in tools or path in SHOWN_PATHS, where
    if state == SHARED:
        # The one run of a study has none to be compared with, so its button leads to another run.
        study = next(each for each in project.items("study") if len(project.runs.of(each)) == 1)
        for sweep in project.runs.sweeps(study):
            shutil.rmtree(sweep)
        reads = SIDES["study"](Opened(Workbench("", project=project))).reads()
        alone = reads["differences"](Context(project=project), study)["next"]["args"]
        assert alone["tool"] == "study:runs" and "path" not in alone


def _tables(form: Any) -> dict[str, Any]:  # noqa: ANN401 - a read's JSON
    return {held["id"]: held for section in form["sections"] for held in section["tables"]}


def test_ver126_j_an_empty_states_button_leads_to_a_control_that_is_held(tmp_path: Path) -> None:
    project = Project.create(tmp_path / "project")
    name = project.first_study(EXAMPLE)
    opened, context = Opened(Workbench("", project=project)), Context(project=project)
    # A residue is chosen of the ensemble's, which is not built.
    edits = _tables(
        SIDES["molecular"](opened).reads()["pane"](context, f"molecular/{name}", "edit")
    )
    assert edits["edits"]["next"]["args"]["tool"] == "molecular:prepare"

    # Where a file gives the outline, Meso's tool builds none, and the molecule waits for its own.
    outline = project.root / "inputs" / "drawn.yaml"
    write_profile(load_profile("clya_reference_profile"), outline)
    path = project.inputs.path_for("continuum", outline)
    given = {"inputs.profile": {"path": path, "format": PROFILE_FORMAT}}
    project.models.set_values("continuum", name, given)
    meso = SIDES["meso"](opened)
    root = str(project.root)
    for tool in ("density", "outline"):
        meso.writes()["shown"](context, root, f"continuum/{name}", f"meso:{tool}")
        drawn = meso.reads()["scene"](context, model=name)
        assert "Build the molecular model" in drawn["empty"]
        assert drawn["next"]["args"]["item"] == f"molecular/{name}"
        assert drawn["next"]["args"]["tool"] == "molecular:protonation"

    # A sweep that is refused takes no axis: its form says why.
    study = SIDES["study"](opened).reads()
    assert study["points"](context, name)["next"]["args"]["path"] == "sweep-add"
    sweep_file(project, name).parent.mkdir(exist_ok=True)
    sweep_file(project, name).write_text("not: a sweep\n", encoding="utf-8")
    points = study["points"](context, name)
    assert points["rows"] == []
    assert points["next"]["args"]["tool"] == "study:sweep" and "path" not in points["next"]["args"]
