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
from nanopnp.sweep.document import load_sweep
from nanopnp.sweep.plan import build_plan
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
HOVER_MS = 200
"""How long an explanation's box waits before it shuts behind a pointer, as `Info.tsx` sets it."""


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
    setup_terms = page.locator(form("setup", "[data-term]")).evaluate_all(
        "(each) => each.map((e) => e.dataset.term)"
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


def _open_choice(page: Page, selector: str) -> None:
    # Opened by its key: a long list's popover may cover the button, where a click's release would
    # pick the option under it.
    page.locator(f"{selector} button.np-SelectButton").focus()
    page.keyboard.press("Enter")
    page.wait_for_selector("[role='option']", timeout=WRITTEN_WAIT_MS)


def _chosen(page: Page, name: str, value: str) -> None:
    # Choose ``value`` in a choice of Sweep's form.
    _open_choice(page, field("sweep", name))
    page.locator(f"[role='option'][data-key='{value}']").click()


def _points_drawn(shown: Shown) -> int:
    # Wait until *Points* holds a row a point of the plan of the sweep's file; return their count.
    plan = build_plan(load_sweep(shown.sweep), source=shown.sweep, check_meshes=False)
    view = shown.view("sweep")
    until(lambda: len(table_rows(shown.page, view)) == len(plan.points), "a row a point")
    return len(plan.points)


@pytest.mark.parametrize("mode", ["every", "stepped", "sampled"])
def test_ver123_m_each_way_of_combining_rows_shows_them_and_draws_points(
    shown: Shown, mode: str
) -> None:
    page = shown.page
    select_tool(page, shown.item, "sweep")
    drawn(page, shown.view("sweep"))
    if mode != "stepped":
        _chosen(page, "sweep-mode", mode)
    box = {"every": "axis-form:0", "stepped": "axis:0", "sampled": "range-min:0"}[mode]
    expect(page.locator(field("sweep", box))).to_be_visible(timeout=WRITTEN_WAIT_MS)
    if mode == "sampled":
        expect(page.locator(action("sweep", "new-seed"))).to_be_enabled()
    (axis,) = load_sweep(shown.sweep).axes
    form_written = {
        "every": axis.values,
        "stepped": axis.assignments,
        "sampled": axis.sample,
    }[mode]
    assert form_written is not None
    assert _points_drawn(shown) == len(axis.points())
    assert page.locator(VIEW_REFUSAL).count() == 0
    assert shown.errors == []
    assert _outside(shown.asked, page.evaluate("() => location.origin")) == []


def test_ver123_m_symmetric_steps_set_by_their_boxes_list_their_values_and_ctrl_z_undoes_them(
    shown: Shown,
) -> None:
    page = shown.page
    select_tool(page, shown.item, "sweep")
    _chosen(page, "sweep-mode", "every")
    expect(page.locator(field("sweep", "axis-form:0"))).to_be_visible(timeout=WRITTEN_WAIT_MS)
    before = shown.sweep.read_bytes()

    def recipe() -> dict[str, Any]:
        (axis,) = yaml.safe_load(shown.sweep.read_text(encoding="utf-8"))["axes"]
        found: dict[str, Any] = axis.get("generate", {})
        return found

    _chosen(page, "axis-form:0", "symmetric")
    for name, text, value in (("max", "0.15", 0.15), ("count", "3", 3)):
        typed = page.locator(f"{field('sweep', f'axis-{name}:0')} input")
        expect(typed).to_be_visible(timeout=WRITTEN_WAIT_MS)
        typed.fill(text)
        typed.press("Enter")
        until(lambda n=name, v=value: recipe().get(n) == v, f"{name} written")
    said = page.locator(form("sweep", "[data-row='axis-0'] .np-TableLine")).first
    expect(said).to_have_text("Values: -0.15, -0.1, -0.05, 0.05, 0.1, 0.15")
    assert _points_drawn(shown) == 6
    page.evaluate("() => document.activeElement?.blur()")
    # The state sweeps -0.05 V and 0.05 V, which the steps started from.
    for largest, count in ((0.15, 1), (0.05, 1), (None, None)):
        page.keyboard.press("Control+z")
        until(
            lambda m=largest, n=count: (recipe().get("max"), recipe().get("count")) == (m, n),
            "one write undone",
        )
    until(lambda: shown.sweep.read_bytes() == before, "the sweep's file as it was")
    assert _points_drawn(shown) == 2


def test_ver123_m_sweeps_names_stand_above_their_boxes_until_the_pane_is_dragged_wide(
    shown: Shown,
) -> None:
    # Beside its box a long name broke inside a word at the usual window's pane (WB-82).
    page = shown.page
    select_tool(page, shown.item, "sweep")
    _chosen(page, "sweep-mode", "every")
    expect(page.locator(field("sweep", "axis-form:0"))).to_be_visible(timeout=WRITTEN_WAIT_MS)
    pane = page.locator(form("sweep", ".np-Form"))
    above = """(form) => {
      const over = (name, box) =>
        name.getBoundingClientRect().bottom <= box.getBoundingClientRect().top + 1;
      const head = form.querySelector("[data-field='sweep-mode'] .np-FieldHead");
      const row = form.querySelector("[data-row='axis-0']");
      const part = row.querySelector(".np-TablePart");
      return [
        over(head.querySelector(".np-Label"), head.querySelector(".np-SelectButton")),
        over(row.querySelector(".np-TableLabel"), row.querySelector(".np-SelectButton")),
        over(part.querySelector(".np-TableKey"), part.querySelector(".np-FieldControl")),
      ];
    }"""
    narrow = pane.evaluate(above)
    fits = pane.evaluate("(form) => form.scrollWidth <= form.clientWidth")
    pane.evaluate("(form) => { form.style.width = '480px'; }")
    wide = pane.evaluate(above)
    pane.evaluate("(form) => { form.style.width = ''; }")
    assert narrow == [True, True, True]
    assert fits
    assert wide == [False, False, False]


def test_ver123_m_an_explanation_opens_by_its_symbol_describes_its_control_and_shuts_on_escape(
    solved: Served, page: Page
) -> None:
    # The page's clock runs as the wall's until the box's delay, which it runs past at once.
    page.context.clock.install()
    with _shown(page, solved.url) as shown:
        select_tool(page, shown.item, "sweep")
        mode = page.locator(field("sweep", "sweep-mode"))
        symbol, box = mode.locator("[data-info] > button"), mode.locator(".np-InfoBox")
        said = box.text_content() or ""
        expect(box).to_be_hidden()
        expect(symbol).to_have_accessible_name("About Combine rows as")
        expect(mode.locator("button.np-SelectButton")).to_have_accessible_description(said)
        symbol.focus()
        expect(box).to_be_visible()
        page.keyboard.press("Tab")
        # The first of its glossary's terms is the next stop, and leaves the box open.
        expect(box.locator("[data-term]").first).to_be_focused()
        page.keyboard.press("Escape")
        expect(box).to_be_hidden()
        expect(symbol).to_be_focused()
        page.evaluate("() => document.activeElement?.blur()")
        symbol.hover()
        expect(box).to_be_visible()
        box.hover()
        page.context.clock.run_for(2 * HOVER_MS)
        expect(box).to_be_visible()
        # A press on its text takes the focus from the symbol, and the box stays to be read.
        symbol.click()
        box.click(position={"x": 4, "y": 4})
        expect(symbol).not_to_be_focused()
        page.context.clock.run_for(2 * HOVER_MS)
        expect(box).to_be_visible()
        page.keyboard.press("Escape")
        page.evaluate("() => document.activeElement?.blur()")
        page.mouse.move(2, 2)
        page.context.clock.run_for(2 * HOVER_MS)
        expect(box).to_be_hidden()
        # The glossary opened from its term gives the focus back to the symbol, not to the page.
        symbol.focus()
        page.keyboard.press("Tab")
        page.keyboard.press("Enter")
        glossary = page.get_by_role("dialog")
        expect(glossary).to_be_visible()
        expect(box).to_be_hidden()
        page.keyboard.press("Escape")
        expect(glossary).to_be_hidden()
        expect(symbol).to_be_focused()
        assert said
        assert page.locator(form("sweep", ".np-Help")).count() == 0
        assert shown.errors == []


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
