"""VER-108: Study shows, sets, sweeps and runs a study by served tools, its values the library's."""

from __future__ import annotations

import contextlib
from collections.abc import Iterator
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pytest
import yaml
from playwright.sync_api import expect

from nanopnp.api.project import Project
from nanopnp.gui.web.runs import sweep_file
from nanopnp.gui.web.settings import SETTINGS
from nanopnp.gui.web.study import record_quantities
from nanopnp.gui.workbench.interface import Look
from nanopnp.gui.workbench.suites.study import study_label
from nanopnp.io.runs import RUN_RECORD_FILENAME
from tests.gui.gui_server import reset, until
from tests.gui.gui_study import (
    TOOLS,
    WRITTEN_WAIT_MS,
    action,
    drawn,
    field,
    form,
    reset_study,
    root,
    row,
    run_rows,
    select_tool,
    served,
    show_study,
    state,
    table_rows,
    views,
)

if TYPE_CHECKING:
    from playwright.sync_api import Page

    from tests.gui.gui_server import Served, Servers

LOOK = Look(figures=int(str(SETTINGS["significant_figures"].default)))
BIAS = "boundary_conditions.bias_V"
TYPED_BIAS_V = 0.1
"""The bias typed before a run: one the solved state has no record of, so that it solves anew."""
QUANTITIES = {"bias_V": 2, "current_A": 3, "conductance_S": 4}
"""The column of *Runs* each recorded quantity stands in."""
RUN_WAIT_MS = 180_000
VIEW_REFUSAL = ".np-ViewRefusal:not([hidden])"


@pytest.fixture
def solved(servers: Servers) -> Served:
    found = served(servers, "solved")
    reset(found)
    reset_study(found)
    return found


def _open(page: Page, url: str) -> tuple[Page, list[str], list[str]]:
    errors: list[str] = []
    asked: list[str] = []
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("request", lambda request: asked.append(request.url))
    page.goto(url)
    page.wait_for_function(
        "() => ['true', 'failed'].includes(document.body.dataset.ready)", timeout=90_000
    )
    assert page.evaluate("() => document.body.dataset.ready") == "true"
    return page, errors, asked


class Shown:
    def __init__(self, page: Page, errors: list[str], asked: list[str]) -> None:
        self.page = page
        self.errors = errors
        self.asked = asked
        self.item = show_study(page)
        self.name = self.item.removeprefix("study/")
        self.root = root(page)
        self.project = Project.open(self.root)
        self.file = self.project.path("study", self.name)
        self.sweep = sweep_file(self.project, self.name)

    def body(self) -> dict[str, Any]:
        loaded = yaml.safe_load(self.file.read_text(encoding="utf-8"))
        assert isinstance(loaded, dict)
        return loaded

    def records(self) -> list[Path]:
        # The newest first, as *Runs* lists them.
        folders = Project.open(self.root).runs.of(self.name)
        return sorted(
            folders, key=lambda d: (d / RUN_RECORD_FILENAME).stat().st_mtime, reverse=True
        )

    def view(self, tool: str, index: int = 0) -> str:
        return views(tool, self.item)[index]


@contextlib.contextmanager
def _shown(page: Page, url: str, *, restore: bool = False) -> Iterator[Shown]:
    page, errors, asked = _open(page, url)
    found = Shown(page, errors, asked)
    texts = (
        {path: path.read_bytes() if path.is_file() else None for path in (found.file, found.sweep)}
        if restore
        else {}
    )
    try:
        yield found
    finally:
        for path, text in texts.items():
            if text is None:
                path.unlink(missing_ok=True)
            else:
                path.write_bytes(text)


@pytest.fixture
def shown(solved: Served, page: Page) -> Iterator[Shown]:
    with _shown(page, solved.url) as found:
        yield found


@pytest.fixture
def alone(servers: Servers, page: Page) -> Iterator[Shown]:
    # A run adds to the project's runs and store, so it takes a server of the file's own, to which
    # no `reset` is sent: the study's files it changed are put back.
    found = served(servers, "solved", own="study")
    reset_study(found)
    with _shown(page, found.url, restore=True) as each:
        yield each


def _outside(asked: list[str], origin: str) -> list[str]:
    return [url for url in asked if not url.startswith((f"{origin}/", f"blob:{origin}/"))]


# -- (a) ------------------------------------------------------------------------------------------


def test_ver108_a_each_tool_shows_its_form_and_views_with_runs_solved_and_its_terms_marked(
    solved: Served, shown: Shown
) -> None:
    page = shown.page
    formed: dict[str, int] = {}
    drawn_views: dict[str, int] = {}
    for tool in TOOLS:
        select_tool(page, shown.item, tool)
        for view in views(tool, shown.item):
            drawn(page, view)
            drawn_views[view] = state(page)["revs"][view]
        formed[tool] = page.locator(
            form(tool, "[data-section], section, [data-field], [data-note]")
        ).count()
    runs_row = page.locator(row(shown.item, "runs"))
    runs_state = runs_row.get_attribute("data-state")
    runs_text = runs_row.text_content()
    select_tool(page, shown.item, "setup")
    # A term that a label names stands over its own meaning, and is no marker there.
    setup_terms = page.locator(form("setup", ":is([data-term], [data-meaning])")).evaluate_all(
        "(each) => each.map((e) => e.dataset.term ?? e.dataset.meaning)"
    )
    select_tool(page, shown.item, "sweep")
    sweep_terms = page.locator(form("sweep", "[data-term]")).evaluate_all(
        "(each) => each.map((e) => e.dataset.term)"
    )
    banners = page.locator(".np-Banner").count()
    refused = page.locator(VIEW_REFUSAL).all_text_contents()
    assert banners == 0
    assert all(count >= 1 for count in formed.values()), formed
    assert len(drawn_views) == 8
    assert all(count >= 1 for count in drawn_views.values()), drawn_views
    assert refused == []
    assert runs_state == "built"
    assert runs_text is not None and "solved" in runs_text
    assert {"continuation", "variable"} <= set(setup_terms)
    assert {"sweep", "wave"} <= set(sweep_terms)
    assert shown.errors == []
    assert _outside(shown.asked, solved.origin) == []


# -- (c) ------------------------------------------------------------------------------------------


def test_ver108_c_a_value_typed_is_the_studys_override_its_reset_removes_it_and_ctrl_z_restores(
    shown: Shown,
) -> None:
    page = shown.page
    select_tool(page, shown.item, "setup")
    before = shown.file.read_bytes()
    box = page.locator(f"{field('setup', BIAS)} input")
    box.fill(str(TYPED_BIAS_V))
    box.press("Enter")
    until(
        lambda: shown.body().get("boundary_conditions", {}).get("bias_V") == TYPED_BIAS_V,
        "the bias typed",
    )
    page.wait_for_selector(
        f"{field('setup', BIAS)} [data-changed='override']", timeout=WRITTEN_WAIT_MS
    )
    overridden = shown.file.read_bytes()
    page.get_by_role("button", name=f"Reset {study_label(BIAS)}", exact=True).click()
    until(lambda: shown.file.read_bytes() == before, "the bias reset, asking nothing")
    asked = page.get_by_role("alertdialog").count()
    page.wait_for_function(
        "() => window.__nanopnp.state().history.undo !== null", timeout=WRITTEN_WAIT_MS
    )
    page.keyboard.press("Control+z")
    until(lambda: shown.file.read_bytes() == overridden, "the reset undone")
    assert BIAS.rpartition(".")[2] not in str(yaml.safe_load(before))
    assert asked == 0


# -- (i) ------------------------------------------------------------------------------------------


def _plot_rows(page: Page, view: str) -> list[list[str]]:
    panel = f"[data-view-id='{view}']"
    table = page.locator(f"{panel} .np-views-plot-table")
    if table.count() == 0 or not table.first.is_visible():
        page.locator(f"{panel} .np-views-strip button[data-tool='table']").click()
    found: list[list[str]] = page.evaluate(
        """(selector) => [...document.querySelectorAll(selector)].map((row) =>
          [...row.querySelectorAll('td, th')].map((cell) => cell.textContent))""",
        f"{panel} .np-views-plot-table tbody tr",
    )
    return found


def test_ver108_i_run_study_is_followed_step_by_step_and_ends_as_its_record_listed_once(
    alone: Shown,
) -> None:
    page = alone.page
    select_tool(page, alone.item, "setup")
    box = page.locator(f"{field('setup', BIAS)} input")
    box.fill(str(TYPED_BIAS_V))
    box.press("Enter")
    until(
        lambda: alone.body().get("boundary_conditions", {}).get("bias_V") == TYPED_BIAS_V,
        "the bias typed",
    )
    before = {record.name for record in alone.records()}
    select_tool(page, alone.item, "runs")
    plot, _, _, runs, _ = views("runs", alone.item)
    drawn(page, plot)
    _plot_rows(page, plot)
    page.evaluate("() => { window.__kept = true; }")
    page.locator(action("runs", "run")).click()
    running = f"{row(alone.item, 'runs')}"
    page.wait_for_function(
        "(selector) => document.querySelector(selector)?.textContent.includes('running')",
        arg=running,
        timeout=RUN_WAIT_MS,
    )
    # The list is read apart from the tree's row, on the same event.
    listed = page.locator(f"[data-view-id='{runs}'] tbody tr[data-key^='entry:']")
    expect(listed).to_have_count(1)
    listed_running = run_rows(page, runs)
    # The plot follows the run: its table gains rows while the tree's row still says running.
    page.wait_for_function(
        """(selector) => document.querySelectorAll(selector).length > 0""",
        arg=f"[data-view-id='{plot}'] .np-views-plot-table tbody tr",
        timeout=RUN_WAIT_MS,
    )
    first = len(_plot_rows(page, plot))
    page.wait_for_function(
        """([rows, row, n]) => document.querySelectorAll(rows).length > n
          && document.querySelector(row)?.textContent.includes('running')""",
        arg=[f"[data-view-id='{plot}'] .np-views-plot-table tbody tr", running, first],
        timeout=RUN_WAIT_MS,
    )
    page.wait_for_selector(f"{running}[data-state='built']", timeout=RUN_WAIT_MS)
    until(lambda: len(alone.records()) == len(before) + 1, "the run's record", RUN_WAIT_MS / 1000)
    (new,) = [record for record in alone.records() if record.name not in before]
    until(
        lambda: (
            [r["key"] for r in table_rows(page, runs)].count(f"record:{new.name}") == 1
            and not any(str(r["key"]).startswith("entry:") for r in table_rows(page, runs))
        ),
        "the run listed as its record",
    )
    ended = run_rows(page, runs)
    kept = page.evaluate("() => window.__kept === true")
    ended_text = page.locator(running).text_content()
    (new_row,) = [r for r in ended if r["key"] == f"record:{new.name}"]
    current = next(
        LOOK.text(value, pint)
        for name, value, pint in record_quantities(new)
        if name == "current_A"
    )
    assert len([r for r in listed_running if str(r["key"]).startswith("entry:")]) == 1
    assert len(listed_running) == len(before) + 1
    assert first > 0
    assert kept is True
    assert ended_text is not None and "solved" in ended_text
    assert len(ended) == len(before) + 1
    assert current
    assert new_row["cells"][QUANTITIES["current_A"]] == current
