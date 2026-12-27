"""Continuum's Python side on the charged tube, no browser: grips, the probe, quality and parts."""

from __future__ import annotations

import ast
import importlib.util
import math
import re
import sys
import time
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

import numpy as np
import pytest
import yaml

from nanopnp.api.case import Case
from nanopnp.api.project import Project
from nanopnp.gui.web.builds import record_leaves
from nanopnp.gui.web.checks import CHECKS
from nanopnp.gui.web.continuum import DOMAIN_FIELDS, ContinuumModel
from nanopnp.gui.web.fields import label_of
from nanopnp.gui.web.plane import mesh_quality
from nanopnp.gui.web.states import Workbench, boot, boot_project
from nanopnp.gui.workbench.frame import FrameSide
from nanopnp.gui.workbench.interface import Arrays, Context
from nanopnp.gui.workbench.opened import Opened
from nanopnp.gui.workbench.suites.continuum import (
    GMSH_HELD,
    MARKS_TOPIC,
    MESHER,
    SCENE_TOPICS,
    TOPIC,
    ContinuumSide,
)
from nanopnp.mesh.locate import locate_points
from nanopnp.mesh.quality import in_band, quality_histogram, worst_elements
from nanopnp.plot.data import mesh_of, region_drawing, region_faces
from tests import REPOSITORY
from tests.gui.gui_heard import Call, formed, redrawn
from tests.gui.gui_record import recorded, unrecorded
from tests.gui.gui_server import until

WAIT_S = 90.0
"""How long a build of the charged tube's region or mesh may take before the test fails."""


class Bench:
    def __init__(self, opened: Opened) -> None:
        self.opened = opened
        self.side = ContinuumSide(opened)
        project = opened.project
        assert project is not None
        self.project: Project = project
        self.name = project.items("continuum")[0]
        self.item = f"continuum/{self.name}"
        self.root = str(project.root)

    def context(self) -> Context:
        return Context(project=self.project)

    def handle(self, id: str, at_nm: float) -> object:
        return self.side.handle(self.context(), self.root, self.name, id, at_nm)

    def states(self) -> dict[str, str]:
        found = self.side.states(self.context(), self.item)
        assert isinstance(found, dict)
        return {tool.removeprefix("continuum:"): each["state"] for tool, each in found.items()}

    def body(self) -> dict[str, Any]:
        loaded = yaml.safe_load(
            self.project.path("continuum", self.name).read_text(encoding="utf-8")
        )
        assert isinstance(loaded, dict)
        return loaded

    def model(self) -> ContinuumModel:
        return ContinuumModel(self.project, self.name, self.opened.bench.queue)

    def run(self, done: Callable[[], bool], *, due: bool = True) -> None:
        """Move the queue on, and run the calls due, as the server's pump does, until ``done``."""

        def pumped() -> bool:
            if done():
                return True
            self.opened.bench.queue.tick()
            if due:
                self.opened.run_due()
            return False

        until(pumped, "the build's end", WAIT_S)

    def settle(self) -> None:
        """Run every call held, then wait for the model's build to end."""
        self.opened.run_due(now=math.inf)
        model = self.model()
        self.run(lambda: not model.building)


@pytest.fixture(scope="module")
def booted(tmp_path_factory: pytest.TempPathFactory) -> Opened:
    return Opened(boot("charged-tube", tmp_path_factory.mktemp("side")))


@pytest.fixture
def bench(booted: Opened) -> Iterator[Bench]:
    held = Bench(booted)
    location = held.project.path("continuum", held.name)
    # By its bytes: text written on Windows ends its lines with CRLF, and a save ends them with LF.
    before = location.read_bytes()
    yield held
    location.write_bytes(before)
    held.settle()
    held.model().dismiss()


def test_continuum_side_a_grips_pause_rebuilds_the_region_and_a_second_move_cancels_it(
    bench: Bench,
) -> None:
    queue = bench.opened.bench.queue
    label = f"{bench.name} to region"
    first = len(queue.entries)
    bench.handle("thickness:cis", 1.65)
    # Nothing builds before the pause.
    bench.opened.run_due()
    assert bench.states()["region"] == "empty"
    bench.opened.run_due(now=time.monotonic() + 1.0)
    assert bench.states()["region"] == "building"
    bench.handle("thickness:cis", 1.7)
    bench.opened.run_due(now=time.monotonic() + 1.0)
    model = bench.model()
    # The child stores the region before it posts its end: the entry is done once the queue
    # has read that end, which may come after the stage reads built.
    bench.run(lambda: bench.states()["region"] == "built" and not model.building)
    assert bench.body()["geometry"]["membrane"]["thickness_nm"] == 3.4
    started = [entry for entry in queue.entries[first:] if entry.label == label]
    assert len(started) == 2
    assert started[0].status == "failed"
    assert started[1].status == "done"


def test_continuum_side_a_probe_says_the_qualities_of_the_element_holding_it(
    bench: Bench,
) -> None:
    model = bench.model()
    drawn = bench.side.mesh(bench.context(), bench.name)
    assert isinstance(drawn, Arrays)
    (cells,) = [layer for layer in drawn.head["layers"] if layer["kind"] == "cells"]
    points = np.asarray(drawn.arrays[cells["points"]], dtype=float).reshape(-1, 2)
    triangles = np.asarray(drawn.arrays[cells["triangles"]]).reshape(-1, 3)
    sicn, gamma = mesh_quality(model, "sicn"), mesh_quality(model, "gamma")
    assert sicn is not None
    assert gamma is not None
    at = (3.0, 0.4)
    (element,) = locate_points(points, triangles, np.array([at]), cell_nm=1.0)
    assert element >= 0
    bench.side.probe(bench.context(), bench.root, bench.name, *at)
    marks = bench.side.marks(bench.context(), bench.name, tool="mesh")
    assert isinstance(marks, dict)
    (probe,) = marks["probes"]
    want = f"Element {element}: SICN {sicn[element]:.3f}, gamma {gamma[element]:.3f}"
    assert probe["text"] == want
    bench.side.clear(bench.context(), bench.root, bench.name)


def test_continuum_side_the_value_under_the_pointer_is_the_probes_and_names_the_material(
    bench: Bench,
) -> None:
    # A value read from another element than the probe's, or from a quality the map does not
    # colour by, shows a number the map does not draw.
    context = bench.context()
    drawn = bench.side.mesh(context, bench.name)
    assert isinstance(drawn, Arrays)
    assert drawn.head["values"] == "continuum/value"
    (cells,) = [layer for layer in drawn.head["layers"] if layer["kind"] == "cells"]
    at = ("3.0", "0.4")
    by_material = bench.side.value(context, bench.name, *at)
    assert isinstance(by_material, dict)
    assert by_material["value"] is None
    assert by_material["text"] in cells["legend"]
    key = (bench.root, bench.name)
    bench.side.colour[key] = "gamma"
    try:
        bench.side.probe(context, bench.root, bench.name, 3.0, 0.4)
        marks = bench.side.marks(context, bench.name, tool="mesh")
        assert isinstance(marks, dict)
        (probe,) = marks["probes"]
        hovered = bench.side.value(context, bench.name, *at)
        assert hovered == {
            "value": probe["value"],
            "text": f"Gamma {context.look.text(probe['value'], '')}",
        }
        outside = bench.side.value(context, bench.name, "1000", "1000")
        assert outside == {"value": None, "text": "No element here."}
    finally:
        del bench.side.colour[key]
        bench.side.clear(context, bench.root, bench.name)


def _pane(bench: Bench, tool: str) -> dict[str, Any]:
    found = bench.side.pane(bench.context(), bench.item, f"continuum:{tool}")
    assert isinstance(found, dict)
    return found


def _table(pane: dict[str, Any], ident: str) -> dict[str, Any]:
    (table,) = [t for s in pane["sections"] for t in s["tables"] if t["id"] == ident]
    return table


def _outlined(bench: Bench) -> list[int]:
    drawn = bench.side.mesh(bench.context(), bench.name)
    assert isinstance(drawn, Arrays)
    (cells,) = [layer for layer in drawn.head["layers"] if layer["kind"] == "cells"]
    if cells["outlined"] is None:
        return []
    return np.asarray(drawn.arrays[cells["outlined"]]).tolist()


@pytest.fixture
def looked(bench: Bench) -> Iterator[Bench]:
    yield bench
    key = (bench.root, bench.name)
    for held in (bench.side.colour, bench.side.bands, bench.side.element, bench.side.domain):
        held.pop(key, None)
    bench.side.edgeless.discard(key)


@pytest.mark.parametrize("colour", ["material", "sicn", "gamma"])
def test_ver118_quality_chart_counts_both_measures_whatever_the_colouring(
    looked: Bench, colour: str
) -> None:
    # A chart drawing the colouring's measure alone leaves gamma unseen under SICN, and both
    # under Material.
    bench = looked
    model = bench.model()
    bench.side.colour[(bench.root, bench.name)] = colour
    scene = bench.side.quality(bench.context(), bench.name)
    assert isinstance(scene, dict)
    series = {each["id"]: each for each in scene["series"]}
    for measure in ("sicn", "gamma"):
        quality = mesh_quality(model, measure)
        assert quality is not None
        counts = quality_histogram(quality).counts.tolist()
        assert series[f"counts-{measure}"]["y"][:-1] == counts
        assert series[f"bars-{measure}"]["y"] == counts
        keys = scene["picks"][f"bars-{measure}"]
        assert len(keys) == len(counts)
        assert all(key.startswith(f"{measure}:") for key in keys)
    assert scene["writes"]["pick"] == "continuum/band"


def test_ver118_a_bar_picked_outlines_its_own_measures_elements_under_material(
    looked: Bench,
) -> None:
    # Outlining from the colouring's measure, or from none under Material, outlines the wrong set.
    bench = looked
    gamma = mesh_quality(bench.model(), "gamma")
    assert gamma is not None
    histogram = quality_histogram(gamma)
    k = int(np.argmax(histogram.counts))
    low, high = float(histogram.edges[k]), float(histogram.edges[k + 1])
    bench.side.band(bench.context(), bench.root, bench.name, f"gamma:{low},{high}")
    want = np.flatnonzero(in_band(gamma, low, high)).tolist()
    assert want
    assert _outlined(bench) == want


def test_ver118_worst_elements_rows_and_places_are_the_libraries_with_the_plans_windows(
    looked: Bench,
) -> None:
    bench = looked
    model = bench.model()
    elements = mesh_of(model.artefacts()["mesh"], None)
    assert elements is not None
    worst = worst_elements(elements.sicn, elements.gamma).tolist()
    assert len(worst) == 10
    rows = _table(_pane(bench, "mesh"), "worst")["rows"]
    assert [row["id"] for row in rows] == [f"element-{k}" for k in worst]
    drawn = bench.side.mesh(bench.context(), bench.name)
    assert isinstance(drawn, Arrays)
    places = drawn.head["places"]
    assert [place["id"] for place in places] == [f"worst-{k}" for k in range(1, 11)]
    for place, index in zip(places, worst, strict=True):
        corners = elements.vertices_m[elements.triangles[index]] * 1e9
        r, z = corners.mean(axis=0)
        h = max(3.0 * float(elements.size_m[index]) * 1e9, 0.5)
        want = (max(r - h, 0.0), r + h, z - h, z + h)
        np.testing.assert_allclose(place["window_nm"], want, rtol=1e-12, atol=1e-12)
        assert place["label"] == f"Worst element {places.index(place) + 1}: {index}"


def test_ver118_a_worst_row_outlines_its_element_alone_until_a_bar_is_picked(
    looked: Bench,
) -> None:
    bench = looked
    rows = _table(_pane(bench, "mesh"), "worst")["rows"]
    index = int(rows[0]["id"].removeprefix("element-"))
    bench.side.set(
        bench.context(), bench.root, bench.item, "continuum:mesh", action=f"element:{index}"
    )
    assert _outlined(bench) == [index]
    assert _table(_pane(bench, "mesh"), "worst")["rows"][0]["pressed"] is True
    sicn = mesh_quality(bench.model(), "sicn")
    assert sicn is not None
    bench.side.band(bench.context(), bench.root, bench.name, "sicn:0.9,1.0")
    assert _outlined(bench) == np.flatnonzero(in_band(sicn, 0.9, 1.0)).tolist()
    assert bench.side.look(bench.model())["element"] is None


def test_ver118_edges_check_hides_and_shows_the_cells_edges(looked: Bench) -> None:
    bench = looked

    def edges() -> tuple[bool, list[str]]:
        drawn = bench.side.mesh(bench.context(), bench.name)
        assert isinstance(drawn, Arrays)
        (cells,) = [layer for layer in drawn.head["layers"] if layer["kind"] == "cells"]
        (check,) = drawn.head["choosers"]
        return cells["edges"], check["checked"]

    assert edges() == (True, ["edges"])
    bench.side.edges(bench.context(), bench.root, bench.name, "edges")
    assert edges() == (False, [])
    bench.side.edges(bench.context(), bench.root, bench.name, "edges")
    assert edges() == (True, ["edges"])


def test_ver118_the_centre_grip_writes_the_centre_plus_its_move_and_the_membrane_stays_at_zero(
    bench: Bench,
) -> None:
    # A grip writing its place, not the centre plus its move, moves the membrane off z = 0.
    before = bench.body()["geometry"].get("membrane", {}).get("centre_z_nm", 0.0)
    bench.handle("centre", 0.3456)
    assert bench.body()["geometry"]["membrane"]["centre_z_nm"] == round(before + 0.3456, 2)
    bench.opened.run_due(now=time.monotonic() + 1.0)
    model = bench.model()
    bench.run(lambda: bench.states()["region"] == "built" and not model.building)
    drawing = region_drawing(bench.model().artefacts()["region"])
    assert drawing is not None
    half = drawing.membrane_half_thickness_m
    z = drawing.membrane_m[:, 1]
    assert float(z.max()) == pytest.approx(half, abs=1e-15)
    assert float(z.min()) == pytest.approx(-half, abs=1e-15)


def test_a_word_where_a_number_belongs_is_shown_as_the_file_holds_it_and_a_number_replaces_it(
    bench: Bench,
) -> None:
    # The default in a disabled box says neither what is wrong nor which file to correct.
    location = bench.project.path("continuum", bench.name)
    body = bench.body()
    body["geometry"]["reservoir"]["radius_nm"] = "wide"
    bench.opened.follow.catch_up(bench.opened)
    location.write_text(yaml.safe_dump(body), encoding="utf-8")
    # The topics by which a page already open reads the forms and the problems again.
    assert bench.opened.follow.catch_up(bench.opened) == (
        "continuum:model",
        "frame:project",
        "frame:changes",
        "frame:problems",
    )

    def shown() -> dict[str, dict[str, Any]]:
        return {
            each["id"]: each
            for section in _pane(bench, "region")["sections"]
            for each in section.get("fields", [])
        }

    fields = shown()
    radius = fields["geometry.reservoir.radius_nm"]
    assert radius["value"] == "wide" and radius.get("held") is None
    file = f"models/continuum/{bench.name}.yaml"
    assert file in radius["refusal"] and "a length in nm" in radius["refusal"]
    assert "Change Reservoir radius first" in fields["geometry.membrane.thickness_nm"]["held"]
    (problem,) = (
        each
        for each in FrameSide(bench.opened, stop=lambda: None).problems(bench.context())  # type: ignore[attr-defined]
        if each["path"] == "geometry.reservoir.radius_nm"
    )
    assert (
        problem["message"] == f"The file {file} holds “wide”, and this value takes a length in nm."
    )
    # The walk that opens the project stops at the same value: it is one problem, not two.
    booted = Opened(boot_project(Project.open(bench.project.root)))
    every = FrameSide(booted, stop=lambda: None).problems(Context(project=booted.project))
    assert isinstance(every, list)
    assert [each["path"] for each in every] == ["geometry.reservoir.radius_nm"]
    bench.side.set(
        bench.context(),
        bench.root,
        bench.item,
        "continuum:region",
        field="geometry.reservoir.radius_nm",
        value="28 nm",
    )
    assert bench.body()["geometry"]["reservoir"]["radius_nm"] == 28
    # Corrected, the value the walk stopped at is no problem any more.
    assert FrameSide(booted, stop=lambda: None).problems(Context(project=booted.project)) == []
    assert shown()["geometry.reservoir.radius_nm"].get("refusal") is None
    # A file that is no mapping at all names itself, and where it is corrected.
    location.write_text("- not a model\n", encoding="utf-8")
    held = shown()["geometry.reservoir.radius_nm"]["held"]
    assert file in held and "outside the workbench" in held


def test_ver118_each_grips_text_names_its_place_and_the_value_it_sets(bench: Bench) -> None:
    marks = bench.side.marks(bench.context(), bench.name, tool="region")
    assert isinstance(marks, dict)
    text = {each["id"]: each["text"] for each in marks["handles"]}
    look = bench.context().look
    thickness = float(bench.body()["geometry"].get("membrane", {}).get("thickness_nm", 2.8))
    half = thickness / 2
    assert text["thickness:cis"] == (
        f"Cis face at z = {look.text(half, 'nm')}: thickness {look.text(thickness, 'nm')}"
    )
    assert text["thickness:trans"] == (
        f"Trans face at z = {look.text(-half, 'nm')}: thickness {look.text(thickness, 'nm')}"
    )
    assert text["centre"].startswith(f"Membrane centre at z = {look.text(0.0, 'nm')}: centre ")
    assert text["reservoir"] == (
        f"Reservoir edge at r = {look.text(30.0, 'nm')}: radius {look.text(30.0, 'nm')}"
    )


def test_ver118_the_centre_grip_alone_steps_from_its_drawn_place(bench: Bench) -> None:
    # The centre stands at z = 0 whatever its value: a map stepping it from its last step's place
    # would add each step again to a centre that already holds it.
    marks = bench.side.marks(bench.context(), bench.name, tool="region")
    assert isinstance(marks, dict)
    relative = {each["id"]: each["relative"] for each in marks["handles"]}
    assert relative.pop("centre") is True
    assert relative
    assert not any(relative.values())


def test_ver118_regions_places_hold_the_whole_region_and_the_pore(bench: Bench) -> None:
    drawn = bench.side.region(bench.context(), bench.name)
    assert isinstance(drawn, Arrays)
    places = {place["id"]: place for place in drawn.head["places"]}
    assert places["whole"]["label"] == "Whole region"
    assert places["whole"]["window_nm"] == [0.0, 30.0, -30.0, 30.0]
    assert places["pore"]["window_nm"] == drawn.head["window_nm"]


def test_ver118_an_idealised_pores_reservoir_line_is_its_regions_outer_edge(tmp_path: Path) -> None:
    # Its reservoirs are quarter discs about each mouth: one circle about z = 0 runs through the
    # electrolyte and the membrane, and passes for the edge of the domains.
    project = Project.create(tmp_path / "project", name="idealised")
    project.import_case(Case.load(REPOSITORY / "examples/01-quickstart/quickstart.case.yaml"))
    name = project.items("continuum")[0]

    def line(drawn: object, layer: str) -> np.ndarray:
        assert isinstance(drawn, Arrays)
        found = next(each for each in drawn.head["layers"] if each["id"] == layer)
        return np.asarray(drawn.arrays[found["points"]], dtype=np.float64).reshape(-1, 2)

    unbuilt = Opened(Workbench(project.name, project=project))
    context = Context(project=project)
    lines = [line(ContinuumSide(unbuilt).region(context, name), "reservoir")]
    opened = Opened(boot_project(project))
    side = ContinuumSide(opened)
    region = side.region(context, name)
    lines.append(line(region, "reservoir"))
    side.pick(context, str(project.root), name, "mesh", "arc")
    lines.append(line(side.mesh(context, name), "part"))
    drawing = region_drawing(ContinuumModel(project, name).artefacts()["region"])
    assert drawing is not None
    faces = drawing.record.face_areas_nm2
    for r, z in (each.T for each in lines):
        # The line and the axis close on the whole region, and it holds the membrane's corners.
        area = 0.5 * abs(float(np.dot(r, np.roll(z, -1)) - np.dot(z, np.roll(r, -1))))
        assert area == pytest.approx(sum(faces.values()), rel=1e-3)
        assert (z.min(), z.max()) == pytest.approx((-13.0, 13.0))
        assert {(10.0, -3.0), (10.0, 3.0)} <= set(zip(r.tolist(), z.tolist(), strict=True))
    assert isinstance(region, Arrays)
    whole = next(each for each in region.head["places"] if each["id"] == "whole")
    assert whole["window_nm"] == [0.0, 10.0, -13.0, 13.0]


def test_ver118_an_idealised_regions_names_are_its_meshs_the_reservoirs_among_them(
    tmp_path: Path,
) -> None:
    # The region's drawing fills the fluid as one: named by its fill, neither reservoir is named,
    # though the region's record holds an area for each.
    project = Project.create(tmp_path / "project", name="idealised")
    project.import_case(Case.load(REPOSITORY / "examples/01-quickstart/quickstart.case.yaml"))
    name = project.items("continuum")[0]
    side = ContinuumSide(Opened(boot_project(project)))
    context = Context(project=project)

    def named(drawn: object) -> dict[str, tuple[float, np.ndarray]]:
        assert isinstance(drawn, Arrays)
        layer = next(each for each in drawn.head["layers"] if each["id"] == "names")
        return {
            label["text"]: (
                label["at_nm"][1],
                np.asarray(drawn.arrays[label["outline"]], dtype=np.float64).reshape(-1, 2, 2),
            )
            for label in layer["labels"]
        }

    drawn = side.region(context, name)
    assert isinstance(drawn, Arrays)
    fluid = next(each for each in drawn.head["layers"] if each["title"] == "Electrolyte")
    assert fluid["fill"] and fluid["also"] == ["Cis", "Trans"]
    region, mesh = named(drawn), named(side.mesh(context, name))
    assert set(region) == set(mesh) == {"Cis", "Trans", "Electrolyte", "Membrane"}
    drawing = region_drawing(ContinuumModel(project, name).artefacts()["region"])
    assert drawing is not None
    for found in (region, mesh):
        assert found["Cis"][0] > 3.0 and found["Trans"][0] < -3.0
        for text, (_, segments) in found.items():
            # The area the segments fill even-odd, between each two heights they turn at.
            (r0, z0), (r1, z1) = segments[:, 0].T, segments[:, 1].T
            heights = np.unique(np.concatenate([z0, z1]))
            middles = 0.5 * (heights[1:] + heights[:-1])
            area = 0.0
            for low, high, z in zip(heights[:-1], heights[1:], middles, strict=True):
                crossed = (np.minimum(z0, z1) < z) & (z < np.maximum(z0, z1))
                share = (z - z0[crossed]) / (z1 - z0)[crossed]
                r = np.sort(r0[crossed] + share * (r1 - r0)[crossed])
                area += (high - low) * float(np.sum(r[1::2] - r[0::2]))
            expected = drawing.record.face_areas_nm2[text.lower()]
            # The mesh's chords stand inside the reservoirs' arcs.
            assert area == pytest.approx(expected, rel=2e-2), text
    # The regions the map picks are the four domains' as they were.
    picked = [
        each.get("pick")
        for each in side.region(context, name).head["layers"]  # type: ignore[attr-defined]
        if each["kind"] == "regions"
    ]
    assert picked == ["membrane", "electrolyte"]


@pytest.mark.parametrize("thickness_nm", [2.8, 4.0, 10.0])
def test_ver118_an_idealised_region_draws_where_its_membrane_meets_the_reservoirs_flat_edge(
    tmp_path: Path, thickness_nm: float
) -> None:
    # Cut along that edge, the fluid gave lines beside its area, and the whole map did not draw.
    project = Project.create(tmp_path / "project", name="idealised")
    project.import_case(Case.load(REPOSITORY / "examples/01-quickstart/quickstart.case.yaml"))
    name = project.items("continuum")[0]
    project.models.set_value("continuum", name, "geometry.membrane.thickness_nm", thickness_nm)
    region = ContinuumSide(Opened(boot_project(project))).region(Context(project=project), name)
    assert isinstance(region, Arrays)
    layer = next(each for each in region.head["layers"] if each["id"] == "names")
    labels = {each["text"]: each for each in layer["labels"]}
    assert set(labels) == {"Cis", "Trans", "Electrolyte", "Membrane"}
    # The part named after the pore ends at the membrane's two faces.
    ends = np.asarray(region.arrays[labels["Electrolyte"]["outline"]]).reshape(-1, 2)
    assert (ends[:, 1].min(), ends[:, 1].max()) == pytest.approx(
        (-0.5 * thickness_nm, 0.5 * thickness_nm), abs=1e-3
    )


def test_ver105_a_picked_domains_values_stand_in_a_section_titled_with_its_name(
    looked: Bench,
) -> None:
    bench = looked
    bench.side.pick(bench.context(), bench.root, bench.name, "region", "membrane")
    sections = _pane(bench, "region")["sections"]
    titled = {s["title"]: [f["id"] for f in s["fields"]] for s in sections if s["title"]}
    assert titled["Membrane"] == [
        "geometry.membrane.thickness_nm",
        "geometry.membrane.centre_z_nm",
    ]
    assert "geometry.reservoir.radius_nm" in titled["Other values"]
    assert "geometry.membrane.thickness_nm" not in titled["Other values"]


def test_ver105_a_head_stands_over_the_names_of_the_region_built(bench: Bench) -> None:
    # Each row's value stands under its name, so a column's head would name the names.
    table = _table(_pane(bench, "region"), "built")
    assert table["rows"] and all(row["lines"] and not row["fields"] for row in table["rows"])
    assert (table["title"], table["columns"]) == ("Built", [])


def test_ver118_mesh_parts_is_one_table_whose_rows_carry_the_three_groups(bench: Bench) -> None:
    pane = _pane(bench, "mesh")
    (section,) = [s for s in pane["sections"] if s["title"] == "Mesh parts"]
    (table,) = section["tables"]
    assert table["id"] == "parts"
    groups = [row["group"] for row in table["rows"]]
    assert list(dict.fromkeys(groups)) == ["Domains", "Boundaries", "Global"]
    assert groups == sorted(groups, key=["Domains", "Boundaries", "Global"].index)


def test_ver118_gmsh_is_held_where_its_module_is_not_found_and_the_form_imports_none(
    bench: Bench, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A test the worker ran before may have imported gmsh: drop it, so its absence after the
    # read is this read's.
    monkeypatch.delitem(sys.modules, "gmsh", raising=False)
    found = importlib.util.find_spec

    def missing(name: str, *args: Any) -> Any:  # noqa: ANN401 - find_spec's own return
        return None if name == "gmsh" else found(name, *args)

    monkeypatch.setattr(importlib.util, "find_spec", missing)
    pane = _pane(bench, "mesh")
    (mesher,) = [f for s in pane["sections"] for f in s["fields"] if f["id"] == MESHER]
    held = {choice["value"]: choice.get("held") for choice in mesher["choices"]}
    assert held == {"gmsh": GMSH_HELD, "netgen": None}
    assert "gmsh" not in sys.modules


def _criteria() -> tuple[list[tuple[str, str]], list[str]]:
    # Each criterion stages 5 and 6 raise, read from their modules; an f-string's placeholders
    # stand as x. A criterion held in a name is listed apart.
    found: list[tuple[str, str]] = []
    named: list[str] = []
    source = REPOSITORY / "src" / "nanopnp"
    for path in sorted([*source.glob("geometry/*.py"), *source.glob("mesh/*.py")]):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if not (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Name)
                and node.func.id in GATES
            ):
                continue
            keyword = "gate" if node.func.id == "MeshQualityError" else "criterion"
            (value,) = [each.value for each in node.keywords if each.arg == keyword]
            if isinstance(value, ast.Constant):
                found.append((node.func.id, str(value.value)))
            elif isinstance(value, ast.JoinedStr):
                text = "".join(
                    str(part.value) if isinstance(part, ast.Constant) else "x"
                    for part in value.values
                )
                found.append((node.func.id, text))
            else:
                named.append(f"{path.name}:{ast.unparse(value)}")
    return found, named


GATES = ("RegionGateError", "WallSizeGateError", "MeshQualityError")


def test_ver118_each_stage_five_and_six_criterion_is_worded_and_each_entry_names_one() -> None:
    # A gate renamed in the library falls through to its raw message; an entry no gate raises
    # words nothing.
    found, named = _criteria()
    assert named == ["quality.py:name"]
    found += [("MeshQualityError", "minimum SICN"), ("MeshQualityError", "minimum gamma")]
    assert {kind for kind, _ in found} == set(GATES)
    entries = [(kind, pattern) for kind, pattern, _ in CHECKS if kind in GATES]
    for kind, criterion in found:
        assert any(re.fullmatch(pattern, criterion) for each, pattern in entries if each == kind), (
            kind,
            criterion,
        )
    for kind, pattern in entries:
        assert any(re.fullmatch(pattern, criterion) for each, criterion in found if each == kind), (
            kind,
            pattern,
        )


THICKNESS = "geometry.membrane.thickness_nm"
RESERVOIR = "geometry.reservoir.radius_nm"
ARC = "numerics.mesh.sizes.arc_nm"
QUALITY_RTOL = 1e-12
"""VER-105 (g): a probe's qualities against the stored mesh's, relative."""


def _set(bench: Bench, tool: str, **values: Any) -> object:  # noqa: ANN401 - a form's own values
    return bench.side.set(bench.context(), bench.root, bench.item, f"continuum:{tool}", **values)


def _value(bench: Bench, path: str) -> object:
    held: object = bench.body()
    for part in path.split("."):
        assert isinstance(held, dict)
        held = held.get(part)
    return held


def _fields(bench: Bench, tool: str) -> dict[str, dict[str, Any]]:
    pane = _pane(bench, tool)
    return {each["id"]: each for section in pane["sections"] for each in section["fields"]}


def _notes(bench: Bench, tool: str) -> dict[str, dict[str, Any]]:
    pane = _pane(bench, tool)
    return {each["id"]: each for section in pane["sections"] for each in section["notes"]}


def _region_layers(bench: Bench) -> list[dict[str, Any]]:
    drawn = bench.side.region(bench.context(), bench.name)
    assert isinstance(drawn, Arrays)
    layers: list[dict[str, Any]] = drawn.head["layers"]
    return layers


def _domains(bench: Bench) -> set[str]:
    return {
        each["id"].removeprefix("domain-")
        for each in _region_layers(bench)
        if each["id"].startswith("domain-")
    }


def test_ver105_d_a_grips_place_is_its_value_in_the_file_and_the_region_rebuilt_draws_every_face(
    bench: Bench,
) -> None:
    # A face's place is half the thickness, the reservoir's edge the radius itself, each to 0.01 nm.
    moves = (("thickness:cis", 1.51, THICKNESS, 3.02), ("reservoir", 27.504, RESERVOIR, 27.5))
    for grip, at_nm, path, want in moves:
        assert bench.handle(grip, at_nm) == want
        assert _value(bench, path) == want
        assert _fields(bench, "region")[path]["value"] == want
        assert bench.states()["region"] == bench.states()["mesh"] == "empty"
        assert _domains(bench) == set()
        bench.settle()
        assert bench.states()["region"] == "built"
        drawing = region_drawing(bench.model().artefacts()["region"])
        assert drawing is not None
        assert _domains(bench) == set(region_faces(drawing.record))


def test_ver105_e_each_domain_picked_is_drawn_picked_and_its_values_are_the_forms_first(
    looked: Bench,
) -> None:
    bench = looked
    whole = _fields(bench, "region")
    for domain in ("protein", "membrane", "electrolyte"):
        bench.side.pick(bench.context(), bench.root, bench.name, "region", domain)
        picked = [each["id"] for each in _region_layers(bench) if each.get("role") == "picked"]
        assert picked == [f"domain-{domain}"]
        fields = _fields(bench, "region")
        paths = [path for path in fields if path not in ("built-over", "domain")]
        first = [path for path in DOMAIN_FIELDS[domain] if path in whole]
        assert first and paths[: len(first)] == first
        # The rest stand after them, none lost.
        assert set(fields) == set(whole)
        assert fields["domain"]["value"] == domain
    # The domain picked again is let go.
    bench.side.pick(bench.context(), bench.root, bench.name, "region", "electrolyte")
    assert [each["id"] for each in _region_layers(bench) if each.get("role") == "picked"] == []
    assert _fields(bench, "region")["domain"]["value"] == "all"


def test_ver105_f_a_part_is_drawn_and_its_size_written_and_a_bands_row_counts_what_it_outlines(
    looked: Bench,
) -> None:
    bench = looked
    elements = mesh_of(bench.model().artefacts()["mesh"], None)
    assert elements is not None
    _set(bench, "mesh", action="pick:arc")
    try:
        drawn = bench.side.mesh(bench.context(), bench.name)
        assert isinstance(drawn, Arrays)
        picked = [each["id"] for each in drawn.head["layers"] if each.get("role") == "picked"]
        assert picked and all(each.startswith("part") for each in picked)
        pressed = [r["id"] for r in _table(_pane(bench, "mesh"), "parts")["rows"] if r["pressed"]]
        assert pressed == ["arc"]
    finally:
        _set(bench, "mesh", action="pick:arc")
    _set(bench, "mesh", field="colour", value="sicn")
    rows = _table(_pane(bench, "mesh"), "bands")["rows"]
    counted = [int(row["lines"][0].split()[0]) for row in rows]
    assert counted == quality_histogram(elements.sicn).counts.tolist()
    band = rows[int(np.argmax(counted))]["id"]
    _set(bench, "mesh", action=f"band:{band}")
    assert len(_outlined(bench)) == max(counted)
    # SICN's bars hold the counts in the chart's own table, a row for each point.
    scene = bench.side.quality(bench.context(), bench.name)
    assert isinstance(scene, dict)
    (bars,) = [each["label"] for each in scene["series"] if each["id"] == "bars-sicn"]
    tabled = [y["value"] for series, _, y in scene["table"]["rows"] if series["text"] == bars]
    assert tabled == counted
    # The size unbuilds the mesh alone; reset, the mesh stored for the values before is built again.
    _set(bench, "mesh", field=ARC, value="20")
    assert _value(bench, ARC) == 20
    assert bench.states() == {**bench.states(), "region": "built", "mesh": "empty"}
    _set(bench, "mesh", field=ARC, reset=True)
    assert bench.states()["mesh"] == "built"


def _third_route(elements: Any, k: int) -> tuple[float, float]:  # noqa: ANN401 - MeshElements
    # SICN = 4√3·A / Σ ℓ², gamma = 2·r_in / R_circ, from the element's corners alone.
    a, b, c = (np.asarray(elements.vertices_m[i], dtype=float) for i in elements.triangles[k])
    ab, bc, ca = b - a, c - b, a - c
    area = 0.5 * float(ab[0] * (c - a)[1] - ab[1] * (c - a)[0])
    lengths = [float(np.hypot(*edge)) for edge in (ab, bc, ca)]
    sicn = 4 * math.sqrt(3) * area / sum(each**2 for each in lengths)
    inradius = abs(area) / (sum(lengths) / 2)
    circumradius = math.prod(lengths) / (4 * abs(area))
    return sicn, 2 * inradius / circumradius


def _holding(elements: Any, r_nm: float, z_nm: float) -> set[int]:  # noqa: ANN401 - MeshElements
    corners = np.asarray(elements.vertices_m)[np.asarray(elements.triangles)] * 1e9
    a, b, c = corners[:, 0], corners[:, 1], corners[:, 2]

    def side(p: np.ndarray, q: np.ndarray) -> np.ndarray:
        return (q[:, 0] - p[:, 0]) * (z_nm - p[:, 1]) - (q[:, 1] - p[:, 1]) * (r_nm - p[:, 0])

    signs = np.stack([side(a, b), side(b, c), side(c, a)])
    inside = np.all(signs >= -1e-12, axis=0) | np.all(signs <= 1e-12, axis=0)
    return {int(k) for k in np.flatnonzero(inside)}


def test_ver105_g_a_probe_placed_by_keys_says_its_elements_sicn_and_gamma_as_the_stored_mesh(
    looked: Bench,
) -> None:
    bench = looked
    elements = mesh_of(bench.model().artefacts()["mesh"], None)
    assert elements is not None

    def placed() -> dict[str, Any]:
        marks = bench.side.marks(bench.context(), bench.name, tool="mesh")
        assert isinstance(marks, dict)
        (probe,) = marks["probes"]
        found: dict[str, Any] = probe
        return found

    try:
        for at in ((15.46, 0.01), (3.54, 0.01), (6.2, -1.3)):
            _set(bench, "mesh", field="colour", value="sicn")
            bench.side.probe(bench.context(), bench.root, bench.name, *at)
            by_sicn = placed()
            words = by_sicn["text"].replace(",", "").replace(":", "").split()
            assert words[0] == "Element", by_sicn["text"]
            k = int(words[1])
            sicn, gamma = _third_route(elements, k)
            assert k in _holding(elements, *at)
            assert (by_sicn["r_nm"], by_sicn["z_nm"]) == at
            assert by_sicn["text"] == f"Element {k}: SICN {sicn:.3f}, gamma {gamma:.3f}"
            assert by_sicn["value"] == pytest.approx(sicn, rel=QUALITY_RTOL, abs=0.0)
            _set(bench, "mesh", field="colour", value="gamma")
            by_gamma = placed()
            assert by_gamma["text"] == by_sicn["text"]
            assert by_gamma["value"] == pytest.approx(gamma, rel=QUALITY_RTOL, abs=0.0)
    finally:
        bench.side.clear(bench.context(), bench.root, bench.name)


def test_ver105_h_a_value_exposed_is_written_under_its_leaf_and_listed_under_its_label(
    bench: Bench,
) -> None:
    _set(bench, "exposed", field="expose", value=THICKNESS)
    (entry,) = [each for each in bench.body()["exposes"] if each["path"] == THICKNESS]
    assert entry["name"] == "thickness_nm"
    (row,) = [
        each
        for each in _table(_pane(bench, "exposed"), "exposed")["rows"]
        if each["id"] == THICKNESS
    ]
    assert row["label"] == label_of(THICKNESS)
    fields = {each["id"]: each for each in row["fields"]}
    assert fields[f"exposed:{THICKNESS}:name"]["value"] == "thickness_nm"
    table = bench.side.exposed(bench.context(), bench.name)
    assert isinstance(table, dict)
    (listed,) = [each for each in table["rows"] if each[0] == label_of(THICKNESS)]
    assert listed[1] == "thickness_nm"
    # A length's unit was once its library's word, "nanometer", at the box a bound is typed in.
    assert fields[f"exposed:{THICKNESS}:high"]["unit"] == listed[3] == "nm"


def test_ver105_i_a_refused_models_rows_are_blocked_and_its_one_problem_names_its_field(
    tmp_path: Path,
) -> None:
    bench = Bench(Opened(boot("refused", tmp_path)))
    states = bench.states()
    assert states["region"] == states["mesh"] == "blocked"
    problems = FrameSide(bench.opened, stop=lambda: None).problems(bench.context())
    assert isinstance(problems, list)
    assert [(each["item"], each["path"]) for each in problems] == [(bench.item, RESERVOIR)]
    # The page finds the tool that holds the path in the list of them.
    tools = bench.side.tools(bench.context())
    assert isinstance(tools, list)
    (holding,) = [each["id"] for each in tools if RESERVOIR in each["paths"]]
    assert holding == "continuum:region"


def test_ver105_j_a_blocked_builds_note_links_its_field_and_goes_once_dismissed(
    bench: Bench,
) -> None:
    # The pore's corner lies past a reservoir of 6 nm: the region's gate refuses it.
    _set(bench, "region", field=RESERVOIR, value="6")
    _set(bench, "region", action="build")
    bench.settle()
    assert bench.states()["region"] == "blocked"
    for tool in ("region", "mesh"):
        note = _notes(bench, tool)["refusal"]
        assert note["title"] == "The pore reaches outside the reservoir"
        assert note["verdict"] is True
        links = [each["field"] for each in note["actions"] if each["field"] is not None]
        assert links == [RESERVOIR]
        (full,) = note["detail"]
        assert full.startswith("Stage 5 junction gate, profile inside the reservoir")
    _set(bench, "region", action="dismiss")
    assert "refusal" not in _notes(bench, "region") and "refusal" not in _notes(bench, "mesh")


def test_ver105_each_write_names_the_topics_of_every_view_it_changes(looked: Bench) -> None:
    # A write that names too few leaves the map or the chart on the pick, the colour or the size
    # before, until the page is loaded again.
    bench, side = looked, looked.side
    root, name, item = bench.root, bench.name, bench.item
    views: dict[str, Call] = {
        "region": lambda c: side.region(c, name),
        "mesh": lambda c: side.mesh(c, name),
        "marks": lambda c: side.marks(c, name, tool="mesh"),
        "quality": lambda c: side.quality(c, name),
        "exposed": lambda c: side.exposed(c, name),
    }

    def setting(tool: str, **values: Any) -> Call:  # noqa: ANN401 - a form's own values
        return lambda c: side.set(c, root, item, f"continuum:{tool}", **values)

    bar = "sicn:0.9,1.0"
    writes: tuple[tuple[str, str, Call, set[str]], ...] = (
        ("domain", "region", lambda c: side.pick(c, root, name, "region", "membrane"), {"region"}),
        ("part", "mesh", setting("mesh", action="pick:arc"), {"mesh"}),
        ("bar", "mesh", lambda c: side.band(c, root, name, bar), {"mesh"}),
        ("edges", "mesh", lambda c: side.edges(c, root, name), {"mesh"}),
        ("probe", "mesh", lambda c: side.probe(c, root, name, 15.46, 0.01), {"marks"}),
        ("colour", "mesh", setting("mesh", field="colour", value="gamma"), {"mesh", "marks"}),
        ("clear", "mesh", lambda c: side.clear(c, root, name), {"marks"}),
        ("element", "mesh", setting("mesh", action="element:3"), {"mesh"}),
        ("exposed", "exposed", setting("exposed", field="expose", value=THICKNESS), {"exposed"}),
        ("size", "mesh", setting("mesh", field=ARC, value="20"), {"form", "mesh"}),
        ("grip", "region", lambda c: side.handle(c, root, name, "reservoir", 27.5), {"region"}),
    )
    unmoved = {"clear", "probe", "edges", "element"}
    for write, tool, call, changed in writes:
        reads = {"form": formed(side, item, f"continuum:{tool}"), **views}
        found = redrawn(bench.context, reads, call)
        assert found >= (changed if write in unmoved else {"form", *changed}), write

    # A probe moved sends no scene again: its topic is the marks' alone, and no form's or view's.
    listening = {each: _topics(read(bench.context())) for each, read in views.items()}
    assert {each for each, topics in listening.items() if MARKS_TOPIC in topics} == {"marks"}
    assert all(MARKS_TOPIC not in each["topics"] for each in side.tools(bench.context()))
    named = {}
    for write, _, call, _ in writes[:8]:
        context = bench.context()
        call(context)
        named[write] = set(context.topics)
    assert named.pop("probe") == named.pop("clear") == {MARKS_TOPIC}
    assert MARKS_TOPIC not in SCENE_TOPICS
    assert all(TOPIC in topics for topics in named.values()), named


def _topics(value: object) -> set[str]:
    held = value.head if isinstance(value, Arrays) else value
    assert isinstance(held, dict)
    return set(held["topics"])


# -- VER-125 (c): what a stage recorded ----------------------------------------------------------


def test_ver125_c_continuums_record_stands_once_the_stage_is_built_with_every_figure(
    bench: Bench,
) -> None:
    gap = "\N{NARROW NO-BREAK SPACE}"

    def pane(tool: str) -> object:
        return bench.side.pane(bench.context(), bench.item, f"continuum:{tool}")

    def tip(tool: str) -> str | None:
        states: Any = bench.side.states(bench.context(), bench.item)
        found: str | None = states[f"continuum:{tool}"].get("tip")
        return found

    model = bench.model()
    # A thickness no other test builds, so that neither stage is stored yet.
    bench.handle("thickness:cis", 1.55)
    bench.opened.run_due(now=math.inf)
    model.cancel()
    bench.settle()
    assert tip("mesh") is None
    assert unrecorded(pane("mesh"))
    model.build("mesh")
    bench.settle()
    stored = bench.model().artefacts()
    region = recorded(pane("region"), {"region": stored["region"]})["region"]
    mesh = recorded(pane("mesh"), {"mesh": stored["mesh"]})["mesh"]
    assert tip("mesh") == f"built, {stored['mesh'].short_hash}"
    assert region["face areas, protein"].endswith(f"{gap}nm²")
    assert mesh["elements"] == str(stored["mesh"].summary["elements"])
    assert mesh["groups"] == "none"


def test_ver125_c_a_key_that_is_no_name_stays_as_written_and_a_leaf_takes_the_unit_above_it() -> (
    None
):
    summary = {
        "material_charge_e": {"protein": -3, "outer_nm": 2.0},
        "warnings": {"no chain_A": 2},
        "worst_A": [1.5, None],
        "payload_digest": "ab",
        "steps": [{"tilt_deg": 1}, {"tilt_deg": 2}],
    }
    rows = [
        (name, value, None if unit is None else unit.symbol)
        for name, value, unit in record_leaves(summary)
    ]
    assert rows == [
        ("material charge, protein", -3, "e"),
        ("material charge, outer", 2.0, "nm"),
        ("warnings, no chain_A", 2, None),
        ("worst", [pytest.approx(0.15), None], "nm"),
        ("steps, 1, tilt", 1, "°"),
        ("steps, 2, tilt", 2, "°"),
    ]
