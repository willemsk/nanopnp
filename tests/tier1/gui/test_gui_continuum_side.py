"""Continuum's Python side on the charged tube, no browser: a grip's rebuild, a probe."""

from __future__ import annotations

import math
import time
from collections.abc import Callable, Iterator
from typing import Any

import numpy as np
import pytest
import yaml

from nanopnp.api.project import Project
from nanopnp.gui.web.continuum import ContinuumModel
from nanopnp.gui.web.plane import mesh_quality
from nanopnp.gui.web.states import boot
from nanopnp.gui.workbench.interface import Arrays, Context
from nanopnp.gui.workbench.opened import Opened
from nanopnp.gui.workbench.suites.continuum import ContinuumSide
from nanopnp.mesh.locate import locate_points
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
    text = location.read_text(encoding="utf-8")
    yield held
    location.write_text(text, encoding="utf-8")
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
