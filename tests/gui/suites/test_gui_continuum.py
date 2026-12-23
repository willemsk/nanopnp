"""VER-105: Continuum builds a region and a mesh through served tools, each value the library's."""

from __future__ import annotations

from collections.abc import Iterator
from typing import TYPE_CHECKING, Any

import pytest
import yaml

from nanopnp.api.project import Project
from nanopnp.gui.web.continuum import ContinuumModel
from nanopnp.plot.data import mesh_of, region_drawing, region_faces
from tests.gui.gui_continuum import (
    BUILD_WAIT_MS,
    TOOLS,
    drawn,
    field,
    form,
    probe,
    root,
    row,
    row_state,
    select_tool,
    served,
    show_continuum,
    state,
    until,
    view_ids,
    write,
)
from tests.gui.gui_physics import WRITTEN_WAIT_MS
from tests.gui.gui_server import quiet, reset
from tests.gui.gui_views import read

if TYPE_CHECKING:
    from playwright.sync_api import Page

    from tests.gui.gui_server import Served, Servers

THICKNESS = "geometry.membrane.thickness_nm"
VIEW_REFUSAL = ".np-ViewRefusal:not([hidden])"


@pytest.fixture(scope="module")
def charged_tube(servers: Servers) -> Served:
    return served(servers, "charged-tube", own="continuum")


@pytest.fixture(scope="module")
def uncharged(servers: Servers) -> Served:
    return served(servers, "uncharged", own="continuum")


@pytest.fixture(scope="module")
def refused(servers: Servers) -> Served:
    return served(servers, "refused", own="continuum")


class Shown:
    def __init__(self, page: Page, errors: list[str], asked: list[str]) -> None:
        self.page = page
        self.errors = errors
        self.asked = asked
        self.item = show_continuum(page)
        self.name = self.item.removeprefix("continuum/")
        self.root = root(page)
        self.file = Project.open(self.root).path("continuum", self.name)

    def view(self, tool: str, k: int = 0) -> str:
        return view_ids(tool, self.item)[k]

    def body(self) -> dict[str, Any]:
        loaded = yaml.safe_load(self.file.read_text(encoding="utf-8"))
        assert isinstance(loaded, dict)
        return loaded

    def value(self, path: str) -> object:
        held: object = self.body()
        for part in path.split("."):
            if not isinstance(held, dict):
                return None
            held = held.get(part)
        return held

    def model(self) -> ContinuumModel:
        return ContinuumModel(Project.open(self.root), self.name)

    def write(self, name: str, **body: object) -> None:
        status = write(self.page, name, {"root": str(self.root), **body})
        assert status == 200, (name, body, status)

    def states(self) -> dict[str, str]:
        found = read(self.page, "continuum/states", {"item": self.item})
        return {tool.removeprefix("continuum:"): each["state"] for tool, each in found.items()}

    def entries(self, stage: str) -> list[dict[str, Any]]:
        label = f"{self.name} to {stage}"
        return [
            each for each in read(self.page, "frame/queue")["entries"] if each["label"] == label
        ]


def _open(page: Page, found: Served) -> tuple[Page, list[str], list[str]]:
    # The module's servers outlive each test: the project's files, its saved layout among them, are
    # put back first, so no view a test before left open, or a tab it brought forward, stands in.
    reset(found)
    errors: list[str] = []
    asked: list[str] = []
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("request", lambda request: asked.append(request.url))
    page.goto(found.url)
    page.wait_for_function(
        "() => ['true', 'failed'].includes(document.body.dataset.ready)", timeout=90_000
    )
    assert page.evaluate("() => document.body.dataset.ready") == "true"
    return page, errors, asked


@pytest.fixture
def shown(charged_tube: Served, page: Page) -> Iterator[Shown]:
    page, errors, asked = _open(page, charged_tube)
    found = Shown(page, errors, asked)
    # Every test leaves the model's file, and what the server shows of it, as it found them.
    text = found.file.read_text(encoding="utf-8")
    try:
        yield found
    finally:
        # The page's writes end first.
        quiet(page)
        found.write("set", item=found.item, tool="continuum:region", action="cancel")
        found.file.write_text(text, encoding="utf-8")
        until(
            lambda: found.states()["region"] == found.states()["mesh"] == "built",
            "the model built again at its restored values",
        )


def _region_faces(shown: Shown) -> set[str]:
    held = shown.model().artefacts()
    assert "region" in held
    drawing = region_drawing(held["region"])
    assert drawing is not None
    return set(region_faces(drawing.record))


def _domains(found: dict[str, Any]) -> set[str]:
    return {
        layer.removeprefix("domain-") for layer in found["layers"] if layer.startswith("domain-")
    }


@pytest.mark.parametrize("state_name", ["charged_tube", "uncharged", "refused"])
def test_ver105_a_each_state_shows_each_tools_form_and_views_with_no_error_or_outside_request(
    state_name: str, request: pytest.FixtureRequest, page: Page
) -> None:
    found: Served = request.getfixturevalue(state_name)
    page, errors, asked = _open(page, found)
    try:
        shown = Shown(page, errors, asked)
        drawn_views: dict[str, int] = {}
        formed: dict[str, int] = {}
        for tool in TOOLS:
            select_tool(page, shown.item, tool)
            for view in view_ids(tool, shown.item):
                drawn(page, view)
                drawn_views[view] = state(page)["revs"][view]
            formed[tool] = page.locator(form(tool, "[data-field]")).count()
        banners = page.locator(".np-Banner").count()
        refusals = page.locator(VIEW_REFUSAL).all_text_contents()
    finally:
        page.close()
    # A blob of the page's own origin is a file the molecule read, swapped in memory.
    outside = [
        url for url in asked if not url.startswith((f"{found.origin}/", f"blob:{found.origin}/"))
    ]
    assert banners == 0
    assert len(drawn_views) == 4
    assert all(count >= 1 for count in drawn_views.values()), drawn_views
    assert all(count >= 1 for count in formed.values()), formed
    assert refusals == []
    assert errors == []
    assert outside == []


def test_ver105_b_a_typed_value_stands_in_the_file_unbuilds_both_rows_and_region_draws_its_lines(
    shown: Shown,
) -> None:
    page = shown.page
    view = shown.view("region")
    select_tool(page, shown.item, "region")
    drawn(page, view)
    entered = len(shown.entries("region"))
    box = page.locator(f"{field('region', THICKNESS)} input")
    box.fill("3.3")
    box.press("Enter")
    until(lambda: shown.value(THICKNESS) == 3.3, "typed")
    row_state(page, shown.item, "region", "empty")
    row_state(page, shown.item, "mesh", "empty")
    titles = [page.locator(row(shown.item, tool)).get_attribute("title") for tool in TOOLS]
    page.wait_for_function(
        "(id) => { const p = window.__nanopnp.probe(id); return p !== undefined"
        " && p.handles.some((h) => h.id === 'thickness:cis' && h.at_nm === 1.65)"
        " && !p.layers.some((l) => l.startsWith('domain-')); }",
        arg=view,
        timeout=WRITTEN_WAIT_MS,
    )
    found = probe(page, view)
    # A value typed starts no build: only a grip's move does (RUL-8.07-1).
    queued = len(shown.entries("region"))
    assert titles[:2] == ["Region: not built", "Mesh: not built"]
    assert {"membrane-cis", "membrane-trans", "reservoir"} <= set(found["layers"])
    assert _domains(found) == set()
    assert queued == entered
    assert shown.errors == []


def _build(shown: Shown, tool: str) -> None:
    page = shown.page
    select_tool(page, shown.item, tool)
    button = page.locator(form(tool, "button[data-action='build']"))
    button.wait_for(timeout=WRITTEN_WAIT_MS)
    button.click()


def test_ver105_c_build_region_then_build_mesh_run_through_the_queue_and_each_map_draws_the_store(
    shown: Shown,
) -> None:
    page = shown.page
    region_view, mesh_view = shown.view("region"), shown.view("mesh")
    select_tool(page, shown.item, "region")
    box = page.locator(f"{field('region', THICKNESS)} input")
    box.fill("3.1")
    box.press("Enter")
    until(lambda: shown.value(THICKNESS) == 3.1, "typed")
    row_state(page, shown.item, "region", "empty")
    _build(shown, "region")
    row_state(page, shown.item, "region", "built", BUILD_WAIT_MS)
    faces = _region_faces(shown)
    page.wait_for_function(
        "([id, n]) => (window.__nanopnp.probe(id)?.layers ?? [])"
        ".filter((l) => l.startsWith('domain-')).length === n",
        arg=[region_view, len(faces)],
        timeout=WRITTEN_WAIT_MS,
    )
    domains = _domains(probe(page, region_view))
    _build(shown, "mesh")
    row_state(page, shown.item, "mesh", "built", BUILD_WAIT_MS)
    stored = shown.model().artefacts()
    assert "mesh" in stored
    elements = mesh_of(stored["mesh"], None)
    assert elements is not None
    page.wait_for_function(
        "([id, n]) => window.__nanopnp.probe(id)?.triangles === n",
        arg=[mesh_view, len(elements.triangles)],
        timeout=WRITTEN_WAIT_MS,
    )
    statuses = [[each["status"] for each in shown.entries(stage)] for stage in ("region", "mesh")]
    assert domains == faces
    assert statuses == [["done"], ["done"]]
    assert shown.errors == []
