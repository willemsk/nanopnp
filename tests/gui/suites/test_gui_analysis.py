"""VER-112 (i) to (m): Analysis shows the tree of results in a browser, its values the library's."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from typing import TYPE_CHECKING, Any

import numpy as np
import pytest

from nanopnp.api.project import Project
from nanopnp.gui.web.analysis import probe_quantities
from nanopnp.gui.workbench import scenes
from nanopnp.gui.workbench.interface import Look
from nanopnp.io.results import (
    read_results,
)
from tests.gui.gui_analysis import (
    FORM_WAIT_MS,
    SHOWN,
    WRITTEN_WAIT_MS,
    bottom_rows,
    field,
    form,
    opened_views,
    root,
    select,
    served,
    show_analysis,
    state,
    view_of,
)
from tests.gui.gui_server import reset, until
from tests.gui.gui_views import execute, read, stands

if TYPE_CHECKING:
    from playwright.sync_api import Page

    from nanopnp.post.fields import SolutionFields
    from tests.gui.gui_server import Served, Servers

POTENTIAL = "analysis/groups:map/potential"
AXIAL = "analysis/groups:line/axial"
BOTTOM_TABS = "[data-region='bottom'] [role='tab']"
# The relative tolerance of a value served against the library's read of it (VER-112, C3's).
RELATIVE = 1e-12


@pytest.fixture
def solved(servers: Servers) -> Served:
    # Analysis holds nothing a test changes but the project's files, which the reset puts back.
    found = served(servers, "solved")
    reset(found)
    return found


class Shown:
    def __init__(self, page: Page, errors: list[str], asked: list[str]) -> None:
        self.page = page
        self.errors = errors
        self.asked = asked
        show_analysis(page)
        self.root = root(page)

    def project(self) -> Project:
        return Project.open(self.root)

    def fields(self, run: Path | None = None) -> SolutionFields:
        project = self.project()
        return project.results.fields(run or project.results.runs_of("shown")[0])

    def tree(self) -> dict[str, Any]:
        found: dict[str, Any] = read(self.page, "analysis/tree")
        return found

    def branch(self, name: str) -> list[dict[str, Any]]:
        nodes: list[dict[str, Any]] = next(
            b["nodes"] for b in self.tree()["branches"] if b["id"] == name
        )
        return nodes


@pytest.fixture
def shown(solved: Served, page: Page) -> Iterator[Shown]:
    errors: list[str] = []
    asked: list[str] = []
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("request", lambda request: asked.append(request.url))
    page.goto(solved.url)
    page.wait_for_function(
        "() => ['true', 'failed'].includes(document.body.dataset.ready)", timeout=90_000
    )
    assert page.evaluate("() => document.body.dataset.ready") == "true"
    yield Shown(page, errors, asked)


MAP_BOX = (
    "(id) => [...document.querySelectorAll('[data-view-id]')].find((n) => n.dataset.viewId === id)"
    "?.querySelector('.np-map')?.getBoundingClientRect()"
)
"""The box of a map view's drawing, which the bottom panel's opening shrinks."""


def _outside(asked: list[str], origin: str) -> list[str]:
    return [url for url in asked if not url.startswith((f"{origin}/", f"blob:{origin}/"))]


# -- (i) ------------------------------------------------------------------------------------------


def test_ver112_i_each_node_selected_shows_its_form_and_opens_its_views_with_no_error(
    solved: Served, shown: Shown
) -> None:
    page = shown.page
    groups = [node["id"] for node in shown.branch("groups")]
    others = [SHOWN, "analysis/marks:cut/axis", "analysis/quantities:current_A"]
    formed: dict[str, int] = {}
    for node in [*others, *groups]:
        tool = node.partition("/")[2].partition(":")[0]
        noun = {"data": "data", "marks": "marks", "quantities": "quantities"}.get(tool, "group")
        select(page, node, noun)
        formed[node] = page.locator(form(noun, "[data-field], [data-note], [data-table]")).count()
        if node in groups:
            view_of(page, node)
    selected = state(page)["selection"]
    refused = page.locator(".np-ViewRefusal:not([hidden])").all_text_contents()
    assert all(count >= 1 for count in formed.values()), formed
    assert selected == groups[-1]
    assert len(opened_views(page)) >= len(groups)
    assert refused == []
    assert shown.errors == []
    assert _outside(shown.asked, solved.origin) == []


# -- (k) ------------------------------------------------------------------------------------------


def _tab(page: Page, name: str) -> None:
    page.locator(BOTTOM_TABS, has_text=name).click()
    page.wait_for_selector(
        "[data-region='bottom'] .np-PanelView .np-ViewContent :is(table, p)",
        timeout=FORM_WAIT_MS,
    )


def _probes_read(page: Page) -> dict[str, Any]:
    found: dict[str, Any] = read(page, "analysis/probes")
    return found


def test_ver112_k_a_probe_placed_on_the_map_and_moved_moves_its_row_each_value_the_librarys(
    shown: Shown,
) -> None:
    page = shown.page
    select(page, POTENTIAL, "group")
    view = view_of(page, POTENTIAL, "views:map")
    execute(page, "app:show-queue")
    _tab(page, "Probes")
    stands(page, MAP_BOX, view, WRITTEN_WAIT_MS)
    page.locator(f"[data-view-id='{view}'] .np-map").focus()
    page.keyboard.press("p")
    page.keyboard.press("Shift+ArrowRight")
    page.keyboard.press("Enter")
    page.wait_for_function(
        "(id) => (window.__nanopnp.probe(id)?.probes ?? []).length === 1",
        arg=view,
        timeout=WRITTEN_WAIT_MS,
    )
    results = read_results(shown.root)
    assert results is not None
    (placed,) = results.probes
    until(lambda: len(bottom_rows(page)) == 1, "the probe's row")
    placed_row = bottom_rows(page)[0]
    select(page, f"analysis/marks:probe/{placed.id}", "marks")
    # The keys place it at the plot's middle, which over a low, wide map lies outside the reservoir.
    for name, value in (("r_nm", 10), ("z_nm", -2)):
        box = page.locator(f"{field('marks', name)} input")
        box.fill(str(value))
        box.press("Enter")
        page.wait_for_function(
            "([id, name, to]) => (window.__nanopnp.probe(id)?.probes ?? [])[0]?.[name] === to",
            arg=[view, name, value],
            timeout=WRITTEN_WAIT_MS,
        )
    table = _probes_read(page)
    until(lambda: bottom_rows(page) == [table["rows"][0]], "the moved probe's row")
    fields = shown.fields()
    held = probe_quantities(fields)
    (values,) = table["values"]
    located = fields.locate(np.array([10.0]), np.array([-2.0]))
    assert values[1:3] == [10.0, -2.0]
    assert placed_row != bottom_rows(page)[0]
    for at, key in enumerate(held, start=3):
        expected = float(located.read(key)[0]) * scenes.display_of(key, Look())[1]
        assert values[at] == pytest.approx(expected, rel=RELATIVE), key


# -- (l) ------------------------------------------------------------------------------------------


def test_a_groups_save_the_figure_downloads_the_figure_its_export_draws(shown: Shown) -> None:
    # A thin smoke test of WP8.24's saves: the file's numbers are the side test's (VER-114 (k)).
    page = shown.page
    select(page, AXIAL, "group")
    button = page.locator(form("group", "button"), has_text="Save figure")
    with page.expect_download(timeout=WRITTEN_WAIT_MS) as waited:
        button.click()
    download = waited.value
    assert download.suggested_filename == "axial.pdf"
    assert Path(download.path()).read_bytes()[:5] == b"%PDF-"
    assert not shown.errors
