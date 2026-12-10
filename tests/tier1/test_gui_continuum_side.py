"""Continuum's Python side over the charged tube's project, no browser: forms, writes, builds."""

from __future__ import annotations

import math
import re
import time
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

import numpy as np
import pytest
import yaml

import nanopnp
from nanopnp.api.project import Project
from nanopnp.core.errors import NanopnpError
from nanopnp.gui.web import builds
from nanopnp.gui.web.checks import CHECKS
from nanopnp.gui.web.continuum import ContinuumModel
from nanopnp.gui.web.plane import UNBUILT_PREVIEW, mesh_quality
from nanopnp.gui.web.screens import SUITES
from nanopnp.gui.web.states import boot
from nanopnp.gui.workbench.interface import Arrays, Context
from nanopnp.gui.workbench.opened import Opened
from nanopnp.gui.workbench.suites.continuum import TOPIC, ContinuumSide
from nanopnp.io.case_paths import schema_default
from nanopnp.mesh.locate import locate_points
from nanopnp.mesh.quality import in_band, quality_histogram
from nanopnp.plot.data import region_drawing, region_faces

TOOLS = next(suite for suite in SUITES if suite.id == "continuum").tools
THICKNESS = "geometry.membrane.thickness_nm"
RESERVOIR = "geometry.reservoir.radius_nm"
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

    def pane(self, tool: str) -> dict[str, Any]:
        form = self.side.pane(self.context(), self.item, f"continuum:{tool}")
        assert isinstance(form, dict)
        return form

    def set(self, tool: str, **values: Any) -> Context:  # noqa: ANN401 - a form's value
        context = self.context()
        self.side.set(context, self.root, self.item, f"continuum:{tool}", **values)
        return context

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

    def run(self, until: Callable[[], bool], *, due: bool = True) -> None:
        """Move the queue on, and run the calls due, as the server's pump does, until ``until``."""
        stop = time.monotonic() + WAIT_S
        while not until():
            assert time.monotonic() < stop, "the build did not end in time"
            self.opened.bench.queue.tick()
            if due:
                self.opened.run_due()
            time.sleep(0.05)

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
    text = location.read_text(encoding="utf-8")
    yield held
    location.write_text(text, encoding="utf-8")
    held.settle()
    held.model().dismiss()


def _fields(form: dict[str, Any]) -> list[dict[str, Any]]:
    found = []
    for section in form["sections"]:
        found += section["fields"]
        for table in section["tables"]:
            for row in table["rows"]:
                found += row["fields"]
    return found


def _value(body: dict[str, Any], path: str) -> object:
    cursor: object = body
    for part in path.split("."):
        if not isinstance(cursor, dict) or part not in cursor:
            has_default, found = schema_default(path)
            return found if has_default else None
        cursor = cursor[part]
    return cursor


def test_continuum_side_every_tool_path_is_one_field_of_its_form_holding_the_files_value(
    bench: Bench,
) -> None:
    body = bench.body()
    model = bench.model()
    idealised = model.own_outline() == "geometry.pore"
    for tool in TOOLS:
        fields = _fields(bench.pane(tool.id))
        ids = [field["id"] for field in fields]
        by_id = {field["id"]: field for field in fields}
        for path in (*tool.fields, *tool.parts, *tool.conditional):
            if path in tool.conditional and not idealised:
                # An idealised pore's radius is a field beside such a pore alone.
                assert path not in ids, path
                continue
            assert ids.count(path) == 1, (tool.id, path)
            want = _value(body, path)
            if not isinstance(want, int | float | str) or (
                by_id[path]["kind"] == "number" and isinstance(want, str)
            ):
                # The wall's auto is no number: its box is blank.
                want = None
            assert by_id[path]["value"] == want, (tool.id, path)


def test_continuum_side_a_set_value_is_in_the_file_unbuilds_both_and_a_reset_removes_it(
    bench: Bench,
) -> None:
    named = bench.set("region", field=THICKNESS, value=3.3)
    assert bench.body()["geometry"]["membrane"]["thickness_nm"] == 3.3
    assert {TOPIC, "frame:changes", "frame:problems"} <= set(named.topics)
    states = bench.states()
    assert (states["region"], states["mesh"]) == ("empty", "empty")
    bench.set("region", field=THICKNESS, reset=True)
    assert "thickness_nm" not in bench.body().get("geometry", {}).get("membrane", {})


def test_continuum_side_a_grip_writes_its_value_to_the_hundredth_and_a_refused_one_nothing(
    bench: Bench,
) -> None:
    assert bench.handle("thickness:trans", -1.6237) == 3.25
    assert bench.body()["geometry"]["membrane"]["thickness_nm"] == 3.25
    assert bench.handle("reservoir", 27.4449) == 27.44
    assert bench.body()["geometry"]["reservoir"]["radius_nm"] == 27.44
    before = bench.project.path("continuum", bench.name).read_text(encoding="utf-8")
    for grip, at_nm in (("reservoir", -5.0), ("thickness:cis", 0.001), ("pore", 4.0)):
        with pytest.raises(NanopnpError):
            bench.handle(grip, at_nm)
    assert bench.project.path("continuum", bench.name).read_text(encoding="utf-8") == before


def test_continuum_side_build_reads_building_then_built(bench: Bench) -> None:
    bench.set("region", field=THICKNESS, value=3.1)
    assert bench.states()["region"] == "empty"
    bench.set("region", action="build")
    assert bench.states()["region"] == "building"
    building = bench.pane("region")
    assert [action["id"] for section in building["sections"] for action in section["actions"]] == [
        "build",
        "cancel",
    ]
    bench.run(lambda: bench.states()["region"] == "built", due=False)


def test_continuum_side_a_region_past_the_reservoir_says_its_number_links_its_field(
    bench: Bench,
) -> None:
    # The check's numbers cross from the build's process to the form, or its words fall back.
    bench.set("region", field=RESERVOIR, value=6)
    bench.set("region", action="build")
    bench.run(lambda: bench.states()["region"] == "blocked", due=False)
    form = bench.pane("region")
    (note,) = [n for s in form["sections"] for n in s["notes"] if n["id"] == "refusal"]
    (field,) = [f for f in _fields(form) if f["id"] == RESERVOIR]
    assert note["title"] == "The pore reaches outside the reservoir"
    assert (
        note["lines"][-1]
        == "Make the reservoir radius larger than 6.71\N{NARROW NO-BREAK SPACE}nm."
    )
    assert [a["field"] for a in note["actions"]] == [RESERVOIR, None]
    assert note["detail"][0].startswith("Stage 5 junction gate, profile inside the reservoir")
    assert field["tone"] == "blocks"


@pytest.mark.parametrize(
    ("kind", "sources", "named"),
    [
        (
            "RegionGateError",
            ("geometry/region.py", "geometry/pore.py", "geometry/shapes.py"),
            r'criterion=f?"([^"]+)"',
        ),
        ("WallSizeGateError", ("mesh/generate.py",), r'criterion=f?"([^"]+)"'),
        # The two qualities' gates are named in the loop over them.
        ("MeshQualityError", ("mesh/quality.py",), r'gate="([^"]+)"|\("(minimum \w+)", report'),
    ],
)
def test_continuum_side_each_region_and_mesh_check_is_worded_and_each_wording_is_raised(
    kind: str, sources: tuple[str, ...], named: str
) -> None:
    # A check renamed or added in the library falls back to its own words unseen.
    root = Path(nanopnp.__file__).parent
    raised = {
        re.sub(r"\{[^}]*\}", "x", found)
        for source in sources
        for groups in re.findall(named, (root / source).read_text())
        for found in ((groups,) if isinstance(groups, str) else groups)
        if found
    }
    patterns = [pattern for owner, pattern, _ in CHECKS if owner == kind]
    assert raised
    assert [c for c in sorted(raised) if not any(re.fullmatch(p, c) for p in patterns)] == []
    assert [p for p in patterns if not any(re.fullmatch(p, c) for c in raised)] == []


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


def test_continuum_side_region_draws_the_values_lines_unbuilt_then_a_region_per_face(
    bench: Bench,
) -> None:
    bench.set("region", field=THICKNESS, value=3.2)
    unbuilt = bench.side.region(bench.context(), bench.name)
    assert isinstance(unbuilt, Arrays)
    kinds = {layer["id"]: layer["kind"] for layer in unbuilt.head["layers"]}
    assert "regions" not in kinds.values()
    assert {"membrane-cis", "membrane-trans", "reservoir"} <= set(kinds)
    assert UNBUILT_PREVIEW in unbuilt.head["notes"][0]
    bench.set("region", action="build")
    bench.run(lambda: bench.states()["region"] == "built", due=False)
    built = bench.side.region(bench.context(), bench.name)
    assert isinstance(built, Arrays)
    regions = {layer["pick"] for layer in built.head["layers"] if layer["kind"] == "regions"}
    drawing = region_drawing(bench.model().artefacts()["region"])
    assert drawing is not None
    assert regions == set(region_faces(drawing.record))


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


def test_continuum_side_a_band_outlines_its_elements_and_the_plot_holds_the_histogram(
    bench: Bench,
) -> None:
    model = bench.model()
    bench.set("mesh", field="colour", value="sicn")
    bench.set("mesh", action="band:0.9,1.0")
    try:
        drawn = bench.side.mesh(bench.context(), bench.name)
        assert isinstance(drawn, Arrays)
        (cells,) = [layer for layer in drawn.head["layers"] if layer["kind"] == "cells"]
        quality = mesh_quality(model, "sicn")
        assert quality is not None
        outlined = np.asarray(drawn.arrays[cells["outlined"]])
        assert outlined.tolist() == np.flatnonzero(in_band(quality, 0.9, 1.0)).tolist()
        plot = bench.side.quality(bench.context(), bench.name)
        assert isinstance(plot, dict)
        (series,) = plot["series"]
        assert series["steps"] is True
        assert series["y"][:-1] == quality_histogram(quality).counts.tolist()
    finally:
        bench.set("mesh", field="colour", value="material")


def test_continuum_side_each_read_resolves_the_case_once(
    bench: Bench, monkeypatch: pytest.MonkeyPatch
) -> None:
    calls: list[object] = []
    original = builds.resolve

    def counted(*args: Any, **kwargs: Any) -> Any:  # noqa: ANN401 - resolve's own
        calls.append(kwargs.get("base"))
        return original(*args, **kwargs)

    monkeypatch.setattr(builds, "resolve", counted)
    context, name = bench.context(), bench.name
    bench.side.probe(context, bench.root, name, 3.0, 0.4)
    reads: dict[str, Callable[[], object]] = {
        **{f"pane {tool.id}": lambda t=tool.id: bench.pane(t) for tool in TOOLS},
        "states": lambda: bench.side.states(context, bench.item),
        "region": lambda: bench.side.region(context, name),
        "mesh": lambda: bench.side.mesh(context, name),
        "quality": lambda: bench.side.quality(context, name),
        "region marks": lambda: bench.side.marks(context, name, tool="region"),
        "mesh marks": lambda: bench.side.marks(context, name, tool="mesh"),
    }
    try:
        for read, call in reads.items():
            calls.clear()
            call()
            # A read that needs nothing of the walk, as the exposed values' form, resolves none.
            walked = read in ("pane region", "pane mesh", "states", "region", "mesh")
            assert len(calls) == 1 if walked else len(calls) <= 1, read
    finally:
        bench.side.clear(context, bench.root, name)
