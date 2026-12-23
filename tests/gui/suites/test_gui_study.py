"""VER-108: Study shows, sets, sweeps and runs a study by served tools, its values the library's."""

from __future__ import annotations

import contextlib
import itertools
import json
from collections.abc import Iterator
from datetime import datetime
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pytest
import yaml
from playwright.sync_api import expect

from nanopnp.api.project import Project
from nanopnp.core.errors import listed
from nanopnp.core.quantities import unit_of
from nanopnp.gui.web.fields import label_of, output_label
from nanopnp.gui.web.queue import Queue
from nanopnp.gui.web.runs import (
    RUNG_COLUMNS,
    convergence_chart,
    rung_rows,
    sweep_file,
)
from nanopnp.gui.web.settings import SETTINGS
from nanopnp.gui.web.study import (
    STAGE_WORDS,
    StudyModel,
    case_rows,
    physics_rows,
    record_quantities,
    replayed,
    text_of,
)
from nanopnp.gui.workbench.interface import Look
from nanopnp.gui.workbench.suites.study import study_label
from nanopnp.io.manifest import MANIFEST_FILENAME
from nanopnp.io.results import RESULTS_FILENAME, RunNode, read_results
from nanopnp.io.runs import RUN_RECORD_FILENAME
from nanopnp.pipeline.checks import options_at
from nanopnp.sweep.document import load_sweep
from nanopnp.sweep.plan import build_plan
from tests.gui.gui_server import quiet, reset, until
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
    table_groups,
    table_rows,
    views,
    write,
)
from tests.gui.gui_views import execute, read

if TYPE_CHECKING:
    from playwright.sync_api import Locator, Page, Route

    from tests.gui.gui_server import Served, Servers

LOOK = Look(figures=int(str(SETTINGS["significant_figures"].default)))
BIAS = "boundary_conditions.bias_V"
TYPED_BIAS_V = 0.1
"""The bias typed before a run: one the solved state has no record of, so that it solves anew."""
SOLVER = "numerics.linear.solver"
UNKNOWN_UNIT = "furlongs_per_fortnight_squared"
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

    def model(self) -> StudyModel:
        return StudyModel(Project.open(self.root), self.name, Queue())

    def records(self) -> list[Path]:
        # The newest first, as *Runs* lists them.
        folders = Project.open(self.root).runs.of(self.name)
        return sorted(
            folders, key=lambda d: (d / RUN_RECORD_FILENAME).stat().st_mtime, reverse=True
        )

    def view(self, tool: str, index: int = 0) -> str:
        return views(tool, self.item)[index]

    def set(self, tool: str, **values: object) -> None:
        status = write(
            self.page,
            "set",
            {"root": str(self.root), "item": self.item, "tool": f"study:{tool}", **values},
        )
        assert status == 200, status

    def pane_field(self, tool: str, path: str) -> dict[str, Any] | None:
        pane = read(self.page, "study/pane", {"item": self.item, "tool": f"study:{tool}"})
        for section in pane["sections"]:
            for each in section["fields"]:
                if each["id"] == path:
                    found: dict[str, Any] = each
                    return found
            for table in section["tables"]:
                for line in table["rows"]:
                    for each in line["fields"]:
                        if each["id"] == path:
                            found = each
                            return found
        return None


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
    # A run adds to the project's runs and store, and one serves each test after it (`_ran`), so
    # these tests keep a server of the file's own, to which no `reset` is sent: each puts back the
    # study's files it changed.
    found = served(servers, "solved", own="study")
    reset_study(found)
    with _shown(page, found.url, restore=True) as each:
        yield each


def _ran(page: Page, shown: Shown) -> tuple[int, str]:
    # A run of the study that ended through the queue: its entry's number and its record. One run
    # of the module serves each test that needs it: an ended run of the queue where one stands, else
    # the study run at TYPED_BIAS_V through its write.
    entries = read(page, "frame/queue")["entries"]
    ended = [
        each
        for each in entries
        if each["study"] == shown.name and each["tool"] == "study:runs" and each["status"] == "done"
    ]
    if not ended:
        before = {folder.name for folder in shown.records()}
        shown.set("setup", field=BIAS, value=TYPED_BIAS_V)
        shown.set("runs", action="run")
        until(
            lambda: (
                len(shown.records()) > len(before)
                and all(
                    each["status"] != "running" for each in read(page, "frame/queue")["entries"]
                )
            ),
            "a run ended",
            RUN_WAIT_MS / 1000,
        )
        shown.set("setup", field=BIAS, reset=True)
        entries = read(page, "frame/queue")["entries"]
        ended = [
            each
            for each in entries
            if each["study"] == shown.name
            and each["tool"] == "study:runs"
            and each["status"] == "done"
        ]
    entry = ended[-1]
    record = Path(entry["result"]).name if entry["result"] else shown.records()[0].name
    return int(entry["number"]), record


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


# -- (b) ------------------------------------------------------------------------------------------


def test_ver108_b_overview_names_the_models_and_each_physics_value_as_look_text_with_its_owner(
    shown: Shown,
) -> None:
    page = shown.page
    select_tool(page, shown.item, "overview")
    model = shown.model()
    named = {
        kind: page.locator(
            form("overview", f"[data-table='models'] [data-row='{kind}'] .np-TableLine")
        ).text_content()
        for kind in ("molecular", "continuum", "physics")
    }
    rows = physics_rows(model)
    assert rows
    expected = {}
    for path, label, value, owner in rows:
        if isinstance(value, int | float) and not isinstance(value, bool):
            unit = unit_of(path.rpartition(".")[2])
            text = LOOK.text(float(value), "" if unit is None else unit.pint)
        else:
            text = text_of(value)
        expected[path] = (label.partition(",")[0], f"{text}, set by {owner}")
    found = {
        path: (
            page.locator(
                form("overview", f"[data-table='physics'] [data-row='{path}'] .np-TableLabel")
            ).text_content(),
            page.locator(
                form("overview", f"[data-table='physics'] [data-row='{path}'] .np-TableLine")
            ).text_content(),
        )
        for path in expected
    }
    study_models = shown.body()["models"]
    assert named == {kind: Path(str(study_models[kind])).stem for kind in named}
    assert found == expected
    assert found[BIAS][1].startswith("50\N{NARROW NO-BREAK SPACE}mV")


def test_ver108_b_case_lists_the_values_set_and_with_the_whole_case_every_value(
    shown: Shown,
) -> None:
    page = shown.page
    select_tool(page, shown.item, "overview")
    view = shown.view("overview")
    drawn(page, view)
    model = shown.model()
    case = model.case()
    assert case is not None
    set_only = [path for path, _, _ in case_rows(model, case, whole=False)]
    every = [path for path, _, _ in case_rows(model, case, whole=True)]
    until(lambda: [r["head"] for r in table_rows(page, view)] == set_only, "the values set")
    rev = state(page)["revs"][view]
    # Its label toggles it. The click waits for the label to stand still, which a click forced on
    # the hidden box does not while the page's first reads lay the pane out.
    page.locator(f"{field('overview', 'whole')} .np-Label").click()
    drawn(page, view, rev + 1)
    until(lambda: [r["head"] for r in table_rows(page, view)] == every, "the whole case")
    assert len(every) > len(set_only) > 0
    rows = table_rows(page, view)
    tops = [path.partition(".")[0] for path in every if "." in path]
    assert table_groups(page, view) == [top for k, top in enumerate(tops) if top not in tops[:k]]
    for line, path in zip(rows, every, strict=True):
        top, _, rest = path.partition(".")
        assert (line["group"], line["cells"][0]) == ((top, rest) if rest else (None, path))


def test_ver108_b_a_models_row_pressed_shows_that_models_suite_with_it_selected(
    shown: Shown,
) -> None:
    page = shown.page
    select_tool(page, shown.item, "overview")
    physics = Path(str(shown.body()["models"]["physics"])).stem
    page.locator(action("overview", "open:physics")).click()
    page.wait_for_function(
        "() => window.__nanopnp.state().suite === 'physics'", timeout=WRITTEN_WAIT_MS
    )
    found = state(page)
    assert (found["suite"], found["selection"]) == ("physics", f"physics/{physics}")


# -- (c) ------------------------------------------------------------------------------------------


def test_ver108_c_each_value_is_a_row_under_its_label_and_name_and_one_with_no_range_says_so(
    shown: Shown,
) -> None:
    page = shown.page
    select_tool(page, shown.item, "setup")
    values = shown.project.studies.values(shown.name)
    shown_rows = {
        value.path: (
            page.locator(
                form("setup", f"[data-table='values'] [data-row='{value.path}'] .np-TableLabel")
            ).text_content(),
            page.locator(
                form("setup", f"[data-table='values'] [data-row='{value.path}'] .np-TableLine")
            ).text_content(),
            page.locator(
                form("setup", f"[data-table='values'] [data-row='{value.path}'] [data-field]")
            ).count(),
        )
        for value in values
    }
    tables = page.locator(form("setup", "[data-table='values']")).count()
    unbounded = [value.path for value in values if value.low is None and value.high is None]
    assert values
    assert tables == 1
    for value in values:
        label, line, boxes = shown_rows[value.path]
        assert label == study_label(value.path)
        assert line is not None and line.startswith(value.name)
        assert boxes == 1
    assert unbounded
    for path in unbounded:
        assert "no limit set" in str(shown_rows[path][1])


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


def test_ver108_c_an_output_ticked_stands_in_the_studys_file_and_unticked_leaves_it(
    shown: Shown,
) -> None:
    page = shown.page
    select_tool(page, shown.item, "setup")
    case = shown.model().case()
    assert case is not None
    word = next(each for each in options_at("outputs") or () if each not in case.outputs)
    box = page.locator(form("setup", f"[data-field='outputs'] input[value='{word}']"))
    # Its box is drawn by the label, over the input a reader and the keys reach.
    label = page.locator(form("setup", "[data-field='outputs'] .np-Checkbox")).filter(
        has=page.locator(f"input[value='{word}']")
    )
    label.click()
    until(lambda: word in (shown.body().get("outputs") or []), "the output switched on")
    expect(box).to_be_checked(timeout=WRITTEN_WAIT_MS)
    assert set(shown.body()["outputs"]) == {*case.outputs, word}
    label.click()
    until(lambda: word not in (shown.body().get("outputs") or []), "the output switched off")
    expect(box).not_to_be_checked(timeout=WRITTEN_WAIT_MS)
    assert shown.body()["outputs"] == list(case.outputs)


def test_ver108_c_an_output_ticked_while_an_earlier_ones_read_is_late_stays_ticked(
    shown: Shown,
) -> None:
    # The late read unticked the box, and the next tick sent the outputs without it, saying nothing.
    page = shown.page
    select_tool(page, shown.item, "setup")
    held = shown.body().get("outputs") or ["current"]
    words = [each for each in options_at("outputs") or () if each not in held][:3]

    def tick(word: str) -> None:
        page.locator(form("setup", "[data-field='outputs'] .np-Checkbox")).filter(
            has=page.locator(f"input[value='{word}']")
        ).click()

    def box(word: str) -> Locator:
        return page.locator(form("setup", f"[data-field='outputs'] input[value='{word}']"))

    def asked(held_back: list[Route]) -> bool:
        # A route reaches the test while a call to the page runs.
        page.evaluate("() => null")
        return bool(held_back)

    reads: list[Route] = []
    writes: list[Route] = []
    # The first tick's read answers while the second tick's write is still out.
    page.route("**/api/read/study/pane?*", lambda route: reads.append(route))
    tick(words[0])
    until(lambda: words[0] in (shown.body().get("outputs") or []), "the first output written")
    until(lambda: asked(reads), "the first tick's read asked")
    page.route("**/api/write/study/set*", lambda route: writes.append(route))
    tick(words[1])
    until(lambda: asked(writes), "the second tick's write asked")
    page.unroute("**/api/read/study/pane?*")
    for route in reads:
        answer = route.fetch()
        route.fulfill(response=answer, body=answer.text().replace("Outputs of a run", "Late read"))
    expect(page.locator(form("setup", "[data-field='outputs']"))).to_contain_text("Late read")
    expect(box(words[1])).to_be_checked()
    for route in writes:
        route.continue_()
    page.unroute("**/api/write/study/set*")
    until(lambda: words[1] in (shown.body().get("outputs") or []), "the second output written")
    tick(words[2])
    until(lambda: words[2] in (shown.body().get("outputs") or []), "the third output written")
    assert set(shown.body()["outputs"]) == {*held, *words}


# -- (d) ------------------------------------------------------------------------------------------


def _open_choice(page: Page, selector: str) -> None:
    # Opened by its key: a long list's popover may cover the button, where a click's release would
    # pick the option under it.
    page.locator(f"{selector} button.np-SelectButton").focus()
    page.keyboard.press("Enter")
    page.wait_for_selector("[role='option']", timeout=WRITTEN_WAIT_MS)


def test_ver108_d_more_values_offers_the_solvers_words_and_the_one_chosen_stands_in_the_file(
    shown: Shown,
) -> None:
    page = shown.page
    select_tool(page, shown.item, "setup")
    _open_choice(page, field("setup", "more"))
    page.locator(f"[role='option'][data-key='{SOLVER}']").click()
    chosen = field("setup", "more-value")
    page.wait_for_selector(chosen, timeout=WRITTEN_WAIT_MS)
    _open_choice(page, chosen)
    offered = page.locator("[role='option']").evaluate_all(
        "(each) => each.map((e) => e.dataset.key)"
    )
    words = list(options_at(SOLVER) or ())
    word = words[0]
    page.locator(f"[role='option'][data-key='{word}']").click()
    until(
        lambda: shown.body().get("numerics", {}).get("linear", {}).get("solver") == word,
        "the solver chosen",
    )
    assert words
    assert offered == words


# -- (e) ------------------------------------------------------------------------------------------


def _typed(shown: Shown, box: str, text: str) -> None:
    locator = shown.page.locator(f"{field('setup', box)} input")
    locator.fill(text)
    locator.press("Enter")
    until(lambda: (shown.pane_field("setup", box) or {}).get("value") == text, f"{box} held")


def test_ver108_e_a_variable_stands_with_its_unit_and_an_unknown_unit_is_refused_at_its_box(
    shown: Shown,
) -> None:
    page = shown.page
    select_tool(page, shown.item, "setup")
    before = shown.file.read_bytes()
    unit = page.locator(f"{field('setup', 'variable-unit')} input")
    unit.fill(UNKNOWN_UNIT)
    unit.press("Enter")
    refusal = page.locator(f"{field('setup', 'variable-unit')} .np-Refusal")
    refusal.wait_for(timeout=WRITTEN_WAIT_MS)
    refused_text = refusal.text_content()
    held_unit = (shown.pane_field("setup", "variable-unit") or {}).get("value")
    after_refusal = shown.file.read_bytes()
    _typed(shown, "variable-name", "gap")
    _typed(shown, "variable-value", "12")
    _typed(shown, "variable-unit", "angstrom")
    page.wait_for_selector(
        f"{action('setup', 'add-variable')}:not([disabled])", timeout=WRITTEN_WAIT_MS
    )
    page.locator(action("setup", "add-variable")).click()
    until(lambda: "gap" in (shown.body().get("variables") or {}), "the variable defined")
    line = form("setup", "[data-table='variables'] [data-row='variables.gap'] .np-TableLine")
    page.wait_for_selector(line, timeout=WRITTEN_WAIT_MS)
    shown_line = page.locator(line).text_content()
    assert refused_text and UNKNOWN_UNIT in refused_text
    assert held_unit is None
    assert after_refusal == before
    assert shown.body()["variables"] == {"gap": {"value": 12.0, "unit": "angstrom"}}
    assert shown_line == "12 Å"
    assert shown.errors == [] or all("status of 422" in error for error in shown.errors)


# -- (f) ------------------------------------------------------------------------------------------


def test_ver108_f_the_studys_map_is_its_column_with_a_part_for_the_solve_and_each_output(
    shown: Shown,
) -> None:
    page = shown.page
    select_tool(page, shown.item, "setup")
    view = shown.view("setup")
    drawn(page, view)
    cells = page.locator(f"[data-view-id='{view}'] [data-cell]").evaluate_all(
        "(each) => each.map((e) => e.dataset.cell)"
    )
    parts = page.locator(
        f"[data-view-id='{view}'] [data-cell='setup@{shown.name}'] button:not([data-main])"
    ).all_text_contents()
    case = shown.model().case()
    assert case is not None
    stages = ("molecular", "continuum", "charge", "physics", "setup", "runs", "results")
    assert cells == [f"{stage}@{shown.name}" for stage in stages]
    assert parts == ["Sweep", "Solve", *(output_label(word) for word in case.outputs)]
    assert page.locator(f"[data-view-id='{view}'] button[data-main]").count() == len(stages) + 1


def _press_cell(shown: Shown, stage: str, key: str) -> None:
    view = shown.view("setup")
    select_tool(shown.page, shown.item, "setup")
    drawn(shown.page, view)
    grid = shown.page.locator(f"[data-view-id='{view}'] .np-study-grid")
    grid.locator("button[tabindex='0']").focus()
    here = "() => document.activeElement?.closest('[data-cell]')?.dataset?.cell"
    for _ in range(8):
        if shown.page.evaluate(here) == f"{stage}@{shown.name}":
            break
        shown.page.keyboard.press("ArrowDown")
    assert shown.page.evaluate(here) == f"{stage}@{shown.name}"
    shown.page.keyboard.press(key)


def test_ver108_f_by_keys_a_models_cell_shows_its_suite_and_charge_maps_shows_mesos_charge_map(
    shown: Shown,
) -> None:
    page = shown.page
    named = {kind: Path(str(path)).stem for kind, path in shown.body()["models"].items()}
    _press_cell(shown, "continuum", "Enter")
    page.wait_for_function(
        "() => window.__nanopnp.state().suite === 'continuum'", timeout=WRITTEN_WAIT_MS
    )
    model_shown = state(page)
    execute(page, "app:suite-study")
    page.wait_for_function(
        "() => window.__nanopnp.state().suite === 'study'", timeout=WRITTEN_WAIT_MS
    )
    _press_cell(shown, "charge", " ")
    page.wait_for_function(
        "() => window.__nanopnp.state().tool === 'meso:charge'", timeout=WRITTEN_WAIT_MS
    )
    charge_shown = state(page)
    selected = page.evaluate(
        "() => [...document.querySelectorAll('[role=row][aria-selected=true] [data-tool-row]')]"
        ".map((e) => e.dataset.toolRow)"
    )
    continuum = f"continuum/{named['continuum']}"
    assert (model_shown["suite"], model_shown["selection"]) == ("continuum", continuum)
    assert (charge_shown["suite"], charge_shown["selection"]) == ("meso", continuum)
    assert selected == [f"{continuum}#meso:charge"]


# -- (g) ------------------------------------------------------------------------------------------


def test_ver108_g_points_holds_a_row_a_planned_point_with_its_values_wave_and_state(
    shown: Shown,
) -> None:
    page = shown.page
    select_tool(page, shown.item, "sweep")
    view = shown.view("sweep")
    drawn(page, view)
    plan = build_plan(load_sweep(shown.sweep), source=shown.sweep, check_meshes=False)
    scene = read(page, "study/points", {"study": shown.name})
    until(lambda: len(table_rows(page, view)) == len(plan.points), "a row a point")
    rows = table_rows(page, view)
    names = list(plan.points[0].assignments)
    waves = scene["columns"].index("Wave")
    starts = scene["columns"].index("Start")
    states = scene["columns"].index("State")
    assert [r["cells"] for r in rows] == [
        [cell["text"] if isinstance(cell, dict) else cell for cell in line]
        for line in scene["rows"]
    ]
    for point, shown_row in zip(plan.points, rows, strict=True):
        cells = shown_row["cells"]
        assert cells[1 : 1 + len(names)] == [text_of(point.assignments[n]) for n in names]
        assert cells[waves] == str(point.wave + 1)
        parent = point.parent
        assert cells[starts] == ("from scratch" if parent is None else f"from point {parent + 1}")
        assert cells[states]
    assert len(rows) == 2


def test_ver108_g_an_axis_removed_at_once_holds_run_sweep_and_ctrl_z_restores_the_sweep(
    shown: Shown,
) -> None:
    page = shown.page
    select_tool(page, shown.item, "sweep")
    before = shown.sweep.read_bytes()
    axes_before = len(load_sweep(shown.sweep).axes)
    page.locator(action("sweep", "remove-axis:0")).click()

    def removed() -> bool:
        try:
            return len(load_sweep(shown.sweep).axes) < axes_before
        except FileNotFoundError:
            # The last axis takes the file with it, which may go between a look and a read.
            return True

    until(removed, "the axis removed, asking nothing")
    asked = page.get_by_role("alertdialog").count()
    run = page.locator(action("sweep", "sweep"))
    page.wait_for_selector(f"{action('sweep', 'sweep')}[disabled]", timeout=WRITTEN_WAIT_MS)
    held = page.locator(form("sweep", "[data-actions] [data-held]")).all_text_contents()
    disabled = run.is_disabled()
    page.evaluate("() => document.activeElement?.blur()")
    page.keyboard.press("Control+z")
    until(
        lambda: shown.sweep.is_file() and shown.sweep.read_bytes() == before, "the removal undone"
    )
    assert asked == 0
    assert disabled
    assert any(text.strip() for text in held), held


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


# -- (h) ------------------------------------------------------------------------------------------


def _area(page: Page, view: str) -> dict[str, float]:
    box = page.locator(f"[data-view-id='{view}']").bounding_box()
    assert box is not None
    return box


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


def _samples(shown: Shown, record: Path) -> int:
    found = replayed(shown.model(), record)
    assert found is not None
    chart = convergence_chart(found)
    shared = all(each.x == chart.series[0].x for each in chart.series)
    return len(chart.series[0].x) if shared else sum(len(each.x) for each in chart.series)


def _rungs(shown: Shown, record: Path) -> list[list[str]]:
    found = replayed(shown.model(), record)
    assert found is not None
    fields = [column["field"] for column in RUNG_COLUMNS if column["field"] != "note"]
    return [[line[name] for name in fields] for line in rung_rows(found)]


def test_ver108_h_runs_stands_right_of_convergence_and_rungs_under_it_each_value_the_records(
    shown: Shown,
) -> None:
    page = shown.page
    select_tool(page, shown.item, "runs")
    plot, _, _, runs, rungs = views("runs", shown.item)
    for view in (plot, runs, rungs):
        drawn(page, view)
    records = shown.records()
    until(lambda: len(run_rows(page, runs)) == len(records), "a row a record")
    listed = run_rows(page, runs)
    every = [r["key"] for r in table_rows(page, runs)]
    newest = records[0]
    until(lambda: len(table_rows(page, rungs)) == len(_rungs(shown, newest)), "the rungs")
    rung_cells = [r["cells"] for r in table_rows(page, rungs)]
    samples = _samples(shown, newest)
    until(lambda: len(_plot_rows(page, plot)) == samples, "the plot's samples")
    boxes = {
        name: _area(page, view) for name, view in (("plot", plot), ("runs", runs), ("rungs", rungs))
    }
    expected = []
    for record in records:
        cells: dict[int, str] = {}
        for name, value, pint in record_quantities(record):
            if name in QUANTITIES:
                cells[QUANTITIES[name]] = LOOK.text(value, pint)
        expected.append(cells)
    assert [r["key"] for r in listed] == [f"record:{record.name}" for record in records]
    # The sweep stands after the runs, shut: one row, however many points it has.
    (sweep,) = shown.project.runs.sweeps(shown.name)
    assert every == [*(r["key"] for r in listed), f"sweep:{sweep.name}"]
    named = []
    for place, record in zip(range(len(records), 0, -1), records, strict=True):
        written = datetime.fromtimestamp((record / RUN_RECORD_FILENAME).stat().st_mtime)
        named.append(f"Run {place}, {written.day} {written:%b %H:%M}")
    assert [r["cells"][0] for r in listed] == named
    for line, cells in zip(listed, expected, strict=True):
        assert set(cells) == set(QUANTITIES.values())
        for column, text in cells.items():
            assert line["cells"][column] == text
    assert rung_cells == _rungs(shown, newest)
    assert boxes["runs"]["x"] >= boxes["plot"]["x"] + boxes["plot"]["width"] - 1
    assert boxes["rungs"]["y"] >= boxes["plot"]["y"] + boxes["plot"]["height"] - 1
    assert abs(boxes["rungs"]["x"] - boxes["plot"]["x"]) <= 1


BAND_LABELS = """(view) => {
  const at = document.querySelector(`[data-view-id="${CSS.escape(view)}"]`);
  const box = (each) => { const b = each.getBoundingClientRect();
    return [b.left, b.top, b.right, b.bottom]; };
  return {plot: box(at.querySelector('.nsewdrag')),
    labels: [...at.querySelectorAll('.annotation-text')].map((e) => [e.textContent, ...box(e)])};
}"""


MINUS = "\N{MINUS SIGN}"
WIDE_FONT = ':root { --font-ui: "DejaVu Sans", Verdana, sans-serif !important; }'
"""A font a tenth wider than the workbench's own, which a machine without that one falls back to."""
WIDEST_RUN = [
    "solved, out of date",
    f"{MINUS}100\u202fmV",
    f"{MINUS}12.34\u202fnA",
    f"{MINUS}123.4\u202fnS",
]
"""An out-of-date run's cells after its name, each as wide as an ordinary run's gets."""
SLACK_PX = 12


def _widest(route: Route) -> None:
    # *Runs*' answer with its runs as wide as ordinary ones get, and no sweep.
    answer = route.fetch()
    body = answer.json()
    scene = body["value"]
    runs = [k for k, key in enumerate(scene["keys"]) if not key.startswith("sweep:")]
    for part in ("rows", "keys", "tips", "values", "outdated", "levels", "opens"):
        scene[part] = [scene[part][k] for k in runs]
    scene["rows"] = [["Run 12, 22 Dec 04:55", *WIDEST_RUN] for _ in runs]
    scene["outdated"] = [scene["columns"].index("State") for _ in runs]
    route.fulfill(response=answer, json=body)


def _widest_and_a_sweep(route: Route) -> None:
    # The same runs, and a sweep whose name and counts are as wide as an ordinary one's get.
    answer = route.fetch()
    body = answer.json()
    scene = body["value"]
    column = scene["columns"].index("State")
    for k, key in enumerate(scene["keys"]):
        if key.startswith("sweep:"):
            scene["rows"][k][:2] = [SWEEP_NAME, "13 solved, 1 failed, 1 waiting"]
        else:
            scene["rows"][k] = ["Run 12, 22 Dec 04:55", *WIDEST_RUN]
            scene["outdated"][k] = column
    route.fulfill(response=answer, json=body)


SWEEP_NAME = "Sweep over bias and concentration, 22 Dec 13:40"


def test_a_shut_sweep_leaves_every_column_of_runs_in_its_area_at_1440_by_900(
    solved: Served, page: Page
) -> None:
    # Its counts in the State column, or its whole name, pushed the conductance out of sight.
    page.set_viewport_size({"width": 1440, "height": 900})
    page.route("**/api/read/study/runs?*", _widest_and_a_sweep)
    with _shown(page, solved.url) as shown:
        page.add_style_tag(content=WIDE_FONT)
        select_tool(page, shown.item, "runs")
        runs = views("runs", shown.item)[3]
        drawn(page, runs)
        sweep = page.locator(f"[data-view-id='{runs}'] tbody tr[data-key^='sweep:']")
        expect(sweep.locator("td")).to_have_text("13 solved, 1 failed, 1 waiting")
        expect(sweep.locator("th")).to_have_attribute("title", SWEEP_NAME)
        page.wait_for_function(
            """(selector) => { const body = document.querySelector(selector);
              const cells = [...body.querySelectorAll('tbody tr[data-key^="record:"] > *')];
              const edge = body.getBoundingClientRect().right + 1;
              return cells.length > 0 && body.scrollWidth <= body.clientWidth
                && cells.every((cell) => cell.scrollWidth <= cell.clientWidth
                  && cell.getBoundingClientRect().right <= edge); }""",
            arg=f"[data-view-id='{runs}'] .np-views-table-body",
        )
        expect(page.locator(f"[data-view-id='{runs}'] .np-views-table-more")).to_be_hidden()


def test_a_run_reads_whole_at_1440_by_900_its_rungs_numbered_over_the_plot_and_columns_reached(
    solved: Served, page: Page
) -> None:
    # A column cut at the area's edge hides the conductance, and a point over a rung's number both.
    page.set_viewport_size({"width": 1440, "height": 900})
    page.route("**/api/read/study/runs?*", _widest)
    with _shown(page, solved.url) as shown:
        page.add_style_tag(content=WIDE_FONT)
        select_tool(page, shown.item, "runs")
        plot, _, _, runs, rungs = views("runs", shown.item)
        for view in (plot, runs, rungs):
            drawn(page, view)
        body = "[data-view-id='{}'] .np-views-table-body"
        fits = """([selector, slack]) => { const e = document.querySelector(selector);
          const wide = e.querySelector('table').getBoundingClientRect().width;
          return wide + slack <= e.clientWidth; }"""
        page.wait_for_function(fits, arg=[body.format(runs), SLACK_PX])
        # The rungs' last update stands whole; the columns past it are named, one press away.
        whole = """([selector, name]) => { const body = document.querySelector(selector);
          const head = [...body.querySelectorAll('thead th')].find((e) => e.textContent === name);
          return head.getBoundingClientRect().right <= body.getBoundingClientRect().right + 1; }"""
        page.wait_for_function(whole, arg=[body.format(rungs), "Last update"])
        more = page.locator(f"[data-view-id='{rungs}'] .np-views-table-more")
        expect(more).to_have_text("More columns: Least damping, Forced")
        expect(page.locator(f"[data-view-id='{runs}'] .np-views-table-more")).to_be_hidden()
        more.focus()
        page.keyboard.press("Enter")
        page.wait_for_function(whole, arg=[body.format(rungs), "Forced"])
        expect(more).to_be_hidden()
        expect(page.locator(body.format(rungs))).to_be_focused()
        placed = page.evaluate(BAND_LABELS, plot)
        # The bottom panel takes its height from both areas by their shares: neither is crushed.
        execute(page, "app:toggle-bottom")
        page.wait_for_function(
            """([rungs, plot]) => { const body = document.querySelector(rungs);
              const foot = body.getBoundingClientRect().bottom + 1;
              const rows = [...body.querySelectorAll('tbody tr')];
              const drawn = document.querySelector(`[data-view-id="${plot}"] .nsewdrag`);
              return rows.filter((row) => row.getBoundingClientRect().bottom <= foot).length >= 4
                && drawn.getBoundingClientRect().height >= 145; }""",
            arg=[body.format(rungs), plot],
        )
        execute(page, "app:toggle-bottom")
        page.wait_for_function(
            """([plot, height]) => { const drawn = document.querySelector(
              `[data-view-id="${plot}"] .nsewdrag`).getBoundingClientRect().height;
              return Math.abs(drawn - height) <= 2; }""",
            arg=[plot, placed["plot"][3] - placed["plot"][1]],
        )
    left, top, right, bottom = placed["plot"]
    assert bottom - top >= 200
    # The numbers' row says what they number, at its left end.
    named = [label for label in placed["labels"] if label[0] == "Rung"]
    assert len(named) == 1 and named[0][3] <= left
    labels = [label for label in placed["labels"] if label[0] != "Rung"]
    assert all(label[0].isdigit() for label in labels) and named[0][3] < labels[0][1]
    assert len(labels) > 5
    assert all(low <= top + 1 for _, _, _, _, low in labels)
    assert all(left - 8 <= start and end <= right + 8 for _, start, _, end, _ in labels)
    assert all(one[3] < two[1] for one, two in itertools.pairwise(labels))


def test_run_study_is_held_while_the_study_is_refused_and_its_link_shows_the_value(
    alone: Shown,
) -> None:
    page = alone.page
    location = root(page) / "models" / "continuum" / f"{alone.item.partition('/')[2]}.yaml"
    before = location.read_bytes()
    body = yaml.safe_load(before)
    body["geometry"]["membrane"] = {"thickness_nm": -5}
    location.write_text(yaml.safe_dump(body), encoding="utf-8")
    try:
        select_tool(page, alone.item, "runs")
        foot = page.locator("[data-region='properties'] .np-Footer")
        expect(foot).to_contain_text("Membrane thickness is")
        expect(page.locator(action("runs", "run"))).to_be_disabled()
        foot.get_by_role("button", name="Go to Membrane thickness").click()
        value = "[data-region='properties'] [data-field='geometry.membrane.thickness_nm']"
        expect(page.locator(f"{value} input")).to_be_focused()
    finally:
        location.write_bytes(before)


def test_a_studys_own_refused_value_is_reached_by_its_link_changed_undone_and_reset(
    alone: Shown,
) -> None:
    # The link led to a table that stayed empty while the study formed no case.
    page = alone.page
    clean = alone.file.read_bytes()
    body = yaml.safe_load(clean)
    body.setdefault("boundary_conditions", {})["bias_V"] = "wide"
    alone.file.write_text(yaml.safe_dump(body, sort_keys=False), encoding="utf-8")
    refused = alone.file.read_bytes()
    select_tool(page, alone.item, "runs")
    foot = page.locator("[data-region='properties'] .np-Footer")
    foot.get_by_role("button", name=f"Go to {label_of(BIAS)}").click()
    box = page.locator(f"{field('setup', BIAS)} input")
    expect(box).to_be_focused()
    expect(box).to_have_value("wide")
    expect(page.locator(f"{field('setup', BIAS)} .np-Refusal")).to_contain_text("wide")
    box.fill(str(TYPED_BIAS_V))
    box.press("Enter")
    until(
        lambda: alone.body()["boundary_conditions"]["bias_V"] == TYPED_BIAS_V, "the value corrected"
    )
    expect(page.locator(action("setup", "to-field"))).to_have_count(0)
    page.wait_for_function(
        "() => window.__nanopnp.state().history.undo !== null", timeout=WRITTEN_WAIT_MS
    )
    page.keyboard.press("Control+z")
    until(lambda: alone.file.read_bytes() == refused, "the correction undone")
    expect(box).to_have_value("wide")
    page.get_by_role("button", name=f"Reset {study_label(BIAS)}", exact=True).click()
    until(lambda: "bias_V" not in alone.body().get("boundary_conditions", {}), "the value reset")
    expect(page.locator(action("setup", "to-field"))).to_have_count(0)


def test_a_run_goes_out_of_date_as_its_model_changes_and_clears_as_it_is_set_back_with_no_reload(
    alone: Shown,
) -> None:
    page = alone.page
    select_tool(page, alone.item, "runs")
    _, _, _, runs, _ = views("runs", alone.item)
    drawn(page, runs)
    told = page.locator(row(alone.item, "runs"))
    solved_cell = page.locator(f"[data-view-id='{runs}'] tbody tr[data-key] td").first
    expect(solved_cell).to_have_text("solved")
    location = root(page) / "models" / "continuum" / f"{alone.item.partition('/')[2]}.yaml"
    before = location.read_bytes()
    body = yaml.safe_load(before)
    body["geometry"]["reservoir"]["radius_nm"] = 32.0
    try:
        location.write_text(yaml.safe_dump(body), encoding="utf-8")
        expect(told).to_contain_text("out of date", timeout=WRITTEN_WAIT_MS)
        expect(page.locator(f"{row(alone.item, 'runs')}[data-state='stale']")).to_have_count(1)
        expect(solved_cell).to_have_text("solved, out of date")
    finally:
        location.write_bytes(before)
    expect(solved_cell).to_have_text("solved", timeout=WRITTEN_WAIT_MS)
    expect(told).not_to_contain_text("out of date")


def test_overviews_case_and_form_follow_a_model_changed_while_they_are_open(alone: Shown) -> None:
    # A case left as it was when its page opened shows a value the study no longer holds.
    page = alone.page
    select_tool(page, alone.item, "overview")
    case = alone.view("overview")
    drawn(page, case)
    name = alone.item.partition("/")[2]
    location = root(page) / "models" / "continuum" / f"{name}.yaml"
    before = location.read_bytes()
    body = yaml.safe_load(before)
    body["geometry"]["reservoir"]["radius_nm"] = 32.0
    cells = page.locator(f"[data-view-id='{case}'] tbody tr", has_text="reservoir.radius_nm")
    foot = page.locator("[data-region='properties'] .np-Footer")
    try:
        location.write_text(yaml.safe_dump(body), encoding="utf-8")
        expect(cells).to_contain_text("32\u202fnm", timeout=WRITTEN_WAIT_MS)
        body["geometry"]["membrane"] = {"thickness_nm": -5}
        location.write_text(yaml.safe_dump(body), encoding="utf-8")
        expect(foot).to_contain_text(f"{MINUS}5\u202fnm", timeout=WRITTEN_WAIT_MS)
        expect(
            page.locator(f"[data-view-id='{case}'] tbody tr", has_text="membrane.thickness_nm")
        ).to_contain_text(f"{MINUS}5\u202fnm")
        marked = page.locator(f"[data-item='{alone.item}'] .np-Refused")
        expect(marked).to_have_count(1)
        expect(page.get_by_role("button", name="1 problem")).to_be_visible()
    finally:
        location.write_bytes(before)
    expect(cells).to_contain_text("30\u202fnm", timeout=WRITTEN_WAIT_MS)


# -- (i) ------------------------------------------------------------------------------------------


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


# -- (j) ------------------------------------------------------------------------------------------


def test_ver108_j_a_runs_line_in_the_queue_shows_study_selects_runs_and_marks_its_row(
    alone: Shown,
) -> None:
    page = alone.page
    number, record = _ran(page, alone)
    execute(page, "app:suite-physics")
    page.wait_for_function(
        "() => window.__nanopnp.state().suite === 'physics'", timeout=WRITTEN_WAIT_MS
    )
    execute(page, "app:show-queue")
    link = page.locator(f"[data-entry='{number}'] .np-Link")
    link.wait_for(timeout=WRITTEN_WAIT_MS)
    line = link.text_content()
    link.click()
    page.wait_for_function(
        "() => window.__nanopnp.state().tool === 'study:runs'", timeout=WRITTEN_WAIT_MS
    )
    found = state(page)
    selected = page.evaluate(
        "() => [...document.querySelectorAll('[role=row][aria-selected=true] [data-tool-row]')]"
        ".map((e) => e.dataset.toolRow)"
    )
    runs = views("runs", alone.item)[3]
    drawn(page, runs)
    until(
        lambda: [r["key"] for r in table_rows(page, runs) if r["picked"]] == [f"record:{record}"],
        "the run's row marked",
    )
    (marked,) = [r for r in table_rows(page, runs) if r["picked"]]
    assert (found["suite"], found["selection"]) == ("study", alone.item)
    assert selected == [f"{alone.item}#study:runs"]
    assert line == f"{str(marked['cells'][0]).split(',')[0]} of {alone.name}"


def _shown_run(shown: Shown) -> str | None:
    results = read_results(shown.root)
    node = None if results is None else next(n for n in results.data if n.id == "shown")
    return node.run if isinstance(node, RunNode) else None


def test_ver112_l_result_on_a_queue_line_and_show_result_in_runs_show_that_run_in_analysis(
    alone: Shown,
) -> None:
    # A button that showed Analysis alone would leave the shown run following the newest, which
    # the run just solved is: the second run shown is the older one, so that only its folder
    # passes.
    page = alone.page
    number, record = _ran(page, alone)
    results = alone.root / RESULTS_FILENAME
    before = results.read_bytes() if results.is_file() else None
    try:
        execute(page, "app:show-queue")
        button = page.locator(f"[data-entry='{number}'] button[data-result='{number}']")
        button.wait_for(timeout=WRITTEN_WAIT_MS)
        button.click()
        page.wait_for_function(
            "() => window.__nanopnp.state().selection === 'analysis/data:shown'",
            timeout=WRITTEN_WAIT_MS,
        )
        from_queue = (state(page)["suite"], _shown_run(alone))
        older = alone.records()[-1]
        assert older.name != record
        execute(page, "app:suite-study")
        select_tool(page, alone.item, "runs")
        write(
            page,
            "pick",
            {"root": str(alone.root), "study": alone.name, "key": f"record:{older.name}"},
        )
        page.locator(
            form("runs", f"[data-note]:has-text('Identifier: {older.name[:12]}.')")
        ).wait_for(timeout=WRITTEN_WAIT_MS)
        page.locator(action("runs", "show-result")).click()
        older_run = older.relative_to(alone.root).as_posix()
        until(lambda: _shown_run(alone) == older_run, "the older run shown")
        page.wait_for_function(
            "() => window.__nanopnp.state().suite === 'analysis'", timeout=WRITTEN_WAIT_MS
        )
    finally:
        if before is None:
            results.unlink(missing_ok=True)
        else:
            results.write_bytes(before)
    assert from_queue == ("analysis", f"runs/{alone.name}/{record}")


# -- (k) ------------------------------------------------------------------------------------------


def test_ver108_k_the_older_record_picked_by_enter_draws_its_convergence_and_rungs(
    alone: Shown,
) -> None:
    page = alone.page
    _ran(page, alone)
    records = alone.records()
    assert len(records) >= 2
    older = records[-1]
    select_tool(page, alone.item, "runs")
    plot, _, _, runs, rungs = views("runs", alone.item)
    drawn(page, runs)
    until(lambda: len(run_rows(page, runs)) == len(records), "a row a record")
    page.locator(f"[data-view-id='{runs}'] tbody tr[data-key='record:{older.name}']").focus()
    page.keyboard.press("Enter")
    until(
        lambda: (
            [r["key"] for r in table_rows(page, runs) if r["picked"]] == [f"record:{older.name}"]
        ),
        "the older record picked",
    )
    expected_rungs = _rungs(alone, older)
    until(lambda: [r["cells"] for r in table_rows(page, rungs)] == expected_rungs, "its rungs")
    samples = _samples(alone, older)
    until(lambda: len(_plot_rows(page, plot)) == samples, "its samples")
    assert expected_rungs
    assert samples > 0
    # The newest run's rungs differ, so that a plot left on it cannot pass for the older one's.
    assert expected_rungs != _rungs(alone, records[0])


# -- the sweeps, the manifest and the differences ---------------------------------------------


def _row(view: str, key: str) -> str:
    return f"[data-view-id='{view}'] tbody tr[data-key='{key}']"


def _picked(page: Page, view: str) -> list[str]:
    return [r["key"] for r in table_rows(page, view) if r["picked"]]


def test_ver121_i_a_sweeps_row_opens_by_keys_a_point_draws_its_convergence_and_the_filter_keeps_it(
    solved: Served, shown: Shown
) -> None:
    # A sweep's points listed with no way to them by the keys, or a point that drew the newest
    # run's convergence, would show another solve as this one's.
    page = shown.page
    select_tool(page, shown.item, "runs")
    plot, _, _, runs, rungs = views("runs", shown.item)
    for view in (plot, runs, rungs):
        drawn(page, view)
    (sweep,) = shown.project.runs.sweeps(shown.name)
    points = shown.project.runs.sweep_points(sweep)
    (newest,) = shown.records()
    folded = page.locator(_row(runs, f"sweep:{sweep.name}"))
    expect(folded.locator("td")).to_have_text("2 solved")
    page.locator(_row(runs, f"record:{newest.name}")).focus()
    page.keyboard.press("ArrowDown")
    expect(folded).to_be_focused()
    page.keyboard.press("ArrowRight")
    expect(folded.locator("button")).to_have_attribute("aria-expanded", "true")
    keys = [f"point:{sweep.name}:{point.index}" for point in points]
    until(lambda: [r["key"] for r in table_rows(page, runs)][2:] == keys, "the points under it")
    for key, point in zip(keys, points, strict=True):
        assert point.quantities is not None
        cells = next(r["cells"] for r in table_rows(page, runs) if r["key"] == key)
        bias = float(str(point.quantities["bias_V"]))
        assert (cells[1], cells[2]) == ("solved", LOOK.text(bias, "volt"))
    page.keyboard.press("ArrowDown")
    expect(page.locator(_row(runs, keys[0]))).to_be_focused()
    page.keyboard.press("Enter")
    until(lambda: _picked(page, runs) == [keys[0]], "the point picked")
    record = points[0].run
    assert record is not None
    expected = _rungs(shown, record)
    until(lambda: [r["cells"] for r in table_rows(page, rungs)] == expected, "the point's rungs")
    samples = _samples(shown, record)
    until(lambda: len(_plot_rows(page, plot)) == samples, "the point's samples")
    assert expected != _rungs(shown, newest)
    # The filter keeps the rows that hold its word, and the sweep's row over them.
    assert points[0].quantities is not None
    word = LOOK.text(float(str(points[0].quantities["bias_V"])), "volt").split("\u202f")[0]
    page.locator(f"[data-view-id='{runs}'] [data-filter]").fill(word)
    expect(page.locator(_row(runs, keys[1]))).to_be_hidden()
    expect(page.locator(_row(runs, f"record:{newest.name}"))).to_be_hidden()
    expect(page.locator(_row(runs, keys[0]))).to_be_visible()
    expect(folded).to_be_visible()
    assert shown.errors == []
    assert _outside(shown.asked, solved.origin) == []


def _tabs_beside(page: Page, title: str) -> tuple[list[str], str]:
    # The titles of the tabs of the area that holds the tab `title`, and the one in front.
    found = page.evaluate(
        """(title) => { const named = (tab) => tab.querySelector('.lm-TabBar-tabLabel').textContent;
          const bar = [...document.querySelectorAll('.lm-DockPanel-tabBar')].find((each) =>
            [...each.querySelectorAll('.lm-TabBar-tab')].some((tab) => named(tab) === title));
          const tabs = [...bar.querySelectorAll('.lm-TabBar-tab')];
          return [tabs.map(named), named(tabs.find((t) => t.classList.contains('lm-mod-current')))];
        }""",
        title,
    )
    return found[0], found[1]


def test_ver121_j_manifest_and_differences_stand_behind_convergence_and_diff_two_runs_shows_them(
    solved: Served, shown: Shown
) -> None:
    # A tab opened in front of the plot, or a command that opened a second view, hides the solve.
    page = shown.page
    execute(page, "workspace:reset-layout", {"asked": True})
    select_tool(page, shown.item, "runs")
    plot, manifest, differences, runs, _ = views("runs", shown.item)
    drawn(page, plot)
    drawn(page, runs)
    tabs, front = _tabs_beside(page, "Convergence")
    start = tabs.index("Convergence")
    assert tabs[start : start + 3] == ["Convergence", "Manifest", "Differences"]
    assert front == "Convergence"
    page.locator(".lm-TabBar-tab", has_text="Manifest").click()
    drawn(page, manifest)
    (record,) = shown.records()
    written = json.loads((record / MANIFEST_FILENAME).read_text(encoding="utf-8"))["solver"]
    page.locator(f"[data-view-id='{manifest}'] [data-filter]").fill("Solver linear.solver")
    table = page.locator(f"[data-view-id='{manifest}'] tbody")
    expect(table.get_by_role("row", name="linear.solver")).to_contain_text(
        written["linear"]["solver"]
    )
    diff = page.locator(action("runs", "diff"))
    expect(diff).to_be_disabled()
    (sweep,) = shown.project.runs.sweeps(shown.name)
    page.locator(f"{field('runs', 'diff-with')} input").fill("point 1 of 2")
    page.locator(f"[role='option'][data-key='point:{sweep.name}:0']").click()
    expect(diff).to_be_enabled()
    diff.click()
    until(lambda: _tabs_beside(page, "Convergence")[1] == "Differences", "Differences in front")
    drawn(page, differences)
    (bias,) = [r for r in table_rows(page, differences) if r["head"] == BIAS]
    assert bias["group"] == "Case"
    assert bias["cells"][1:] == [LOOK.text(0.05, "volt"), LOOK.text(-0.05, "volt")]
    # Both runs stand in sight, the longest path cut, at the author's usual 1440 px.
    inside = page.locator(f"[data-view-id='{differences}'] .np-views-table-body").evaluate(
        """(body) => {
          const edge = body.getBoundingClientRect().left + body.clientWidth;
          return [...body.querySelectorAll("thead th")].map((head) =>
            head.getBoundingClientRect().right <= edge);
        }"""
    )
    assert inside == [True, True, True]
    # The tab was there, so none was added.
    assert _tabs_beside(page, "Convergence")[0] == tabs
    assert shown.errors == []
    assert _outside(shown.asked, solved.origin) == []


CURRENT_TAB = """() => {
  const tab = document.querySelector(".lm-DockPanel-tabBar .lm-TabBar-tab.lm-mod-current");
  const at = tab.getBoundingClientRect();
  const bar = tab.parentElement.getBoundingClientRect();
  return {title: tab.querySelector(".lm-TabBar-tabLabel").textContent,
    scrolls: tab.parentElement.scrollWidth > tab.parentElement.clientWidth,
    whole: at.left >= bar.left - 1 && at.right <= Math.min(bar.right, innerWidth) + 1};
}"""


def test_ver121_j_differences_brought_forward_at_320_px_stands_whole_in_its_tab_bar(
    shown: Shown,
) -> None:
    # Four tools' tabs do not fit in 320 px, and one past the edge was neither seen nor pressed.
    page = shown.page
    page.set_viewport_size({"width": 320, "height": 900})
    execute(page, "workspace:reset-layout", {"asked": True})
    for tool in ("overview", "setup", "sweep", "runs"):
        select_tool(page, shown.item, tool)
        drawn(page, views(tool, shown.item)[0])
    execute(page, "study:show-differences", {"study": shown.name})
    expected = {"title": "Differences", "scrolls": True, "whole": True}
    until(lambda: page.evaluate(CURRENT_TAB) == expected, "Differences whole in the tab bar")
    assert shown.errors == []


TABS = """() => {
  const bar = document.querySelector(".lm-DockPanel-tabBar > .lm-TabBar-content");
  bar.scrollLeft = bar.scrollWidth;
  const at = [...bar.children].map((tab) => tab.getBoundingClientRect());
  return {titles: [...bar.children].map((tab) => tab.textContent), scrolled: bar.scrollLeft,
    lefts: at.map((each) => each.left), widths: at.map((each) => each.width),
    y: at[0].top + at[0].height / 2};
}"""


def test_ver121_j_a_tab_dragged_in_a_bar_scrolled_sideways_lands_where_it_is_let_go(
    shown: Shown,
) -> None:
    # Measured as if the bar stood unscrolled, a tab let go a few px on jumps over its neighbours.
    page = shown.page
    # As tall as the page, which would scroll under the pointer.
    page.set_viewport_size({"width": 320, "height": 2400})
    execute(page, "workspace:reset-layout", {"asked": True})
    for tool in ("overview", "setup", "sweep", "runs"):
        select_tool(page, shown.item, tool)
        drawn(page, views(tool, shown.item)[0])
    # The first press in the views adds the active view's part to the form over the bar.
    page.locator(".lm-DockPanel-tabBar .lm-TabBar-tab.lm-mod-current").click()
    expect(page.locator("[data-region='properties']")).to_contain_text("Active view")
    quiet(page)
    before = page.evaluate(TABS)["titles"]

    def drag(share: float) -> None:
        # The last tab by a share of its neighbour's width; the tab shown first moves the bar.
        quiet(page)
        now = page.evaluate(TABS)
        assert now["scrolled"] > 0
        x = now["lefts"][-1] + now["widths"][-1] / 2
        page.mouse.move(x, now["y"])
        page.mouse.down()
        page.mouse.move(x - share * now["widths"][-2], now["y"])
        page.mouse.up()
        # Lumino sets the tabs down once its transition ends.
        expect(page.locator(".lm-TabBar.lm-mod-dragging")).to_have_count(0)

    # Let go a few px on, the last tab stays the last; over its neighbour, the two change places.
    drag(0.15)
    drag(1.0)
    *others, neighbour, last = before
    wanted = [*others, last, neighbour]
    until(lambda: page.evaluate(TABS)["titles"] == wanted, "the last tab one place on alone")
    assert shown.errors == []


HEARD = """() => {
  window.__heard = {pane: [], queue: []};
  const hear = (into, line) => new MutationObserver(() => into.push(line.textContent))
    .observe(line, {childList: true, characterData: true, subtree: true});
  hear(window.__heard.pane, document.querySelector("[data-region='properties'] [data-said]"));
  hear(window.__heard.queue, document.querySelector("[data-region='bottom'] > [role='status']"));
}"""


def test_ver121_k_a_pick_is_said_by_name_and_state_and_a_solve_leaves_the_status_lines_quiet(
    alone: Shown,
) -> None:
    # A screen reader that hears each Newton step, or each point's start and end, hears no more.
    page = alone.page
    _ran(page, alone)
    select_tool(page, alone.item, "runs")
    *_, runs, _ = views("runs", alone.item)
    drawn(page, runs)
    page.evaluate(HEARD)

    def heard(where: str) -> list[str]:
        said: list[str] = page.evaluate("(where) => window.__heard[where]", where)
        return said

    older = alone.records()[-1]
    page.locator(_row(runs, f"record:{older.name}")).focus()
    page.keyboard.press("Enter")
    until(lambda: any("State: solved." in each for each in heard("pane")), "the run said")
    run_said = heard("pane")
    (sweep,) = alone.project.runs.sweeps(alone.name)
    page.locator(_row(runs, f"sweep:{sweep.name}")).focus()
    page.keyboard.press("Enter")
    until(lambda: any("Sweep over bias" in each for each in heard("pane")), "the sweep said")
    expect(page.locator(form("runs", "[data-note='progress']"))).to_contain_text("2 solved")
    sweep_said = heard("pane")[len(run_said) :]
    alone.set("setup", field=BIAS, value=0.08)
    before = len(alone.records())
    alone.set("runs", action="run")
    until(lambda: any("Queue running" in each for each in heard("queue")), "the queue said")
    progress = page.locator(form("runs", "[data-note='progress']"))
    expect(progress).to_contain_text("Newton", timeout=RUN_WAIT_MS)
    until(lambda: len(alone.records()) == before + 1, "the run's record", RUN_WAIT_MS / 1000)
    until(lambda: "Queue running" not in heard("queue")[-1], "the queue's counts said")
    alone.set("setup", field=BIAS, reset=True)
    assert any(each.startswith("Note: Run 1, ") for each in run_said)
    assert not any("2 points" in each or "2 solved" in each for each in sweep_said)
    assert not any("Newton" in each or "rung" in each for each in heard("pane"))
    queue_said = heard("queue")
    assert "done" in queue_said[-1]
    # The queue's words changed twice at most: it ran, and it had ended.
    assert sum("Queue running" in each for each in queue_said) <= 2
    assert alone.errors == []


BEFORE = "[data-view-kind='study:map'] .np-study-before"


def _lines(page: Page) -> dict[str, str]:
    # The summary's names, each with the words beside it.
    found: dict[str, str] = page.evaluate(
        """(at) => Object.fromEntries([...document.querySelectorAll(`${at} dt`)].map(
             (name) => [name.textContent, name.nextElementSibling.textContent]))""",
        BEFORE,
    )
    return found


def test_ver121_l_outputs_stand_in_two_columns_and_before_the_run_links_each_own_value(
    solved: Served, shown: Shown
) -> None:
    # A summary kept from before a value's change would promise a run that builds nothing.
    page = shown.page
    # As wide as the author's second screen, where the pane is wide enough for two columns.
    page.set_viewport_size({"width": 2560, "height": 1440})
    select_tool(page, shown.item, "setup")
    drawn(page, shown.view("setup"))
    boxes = page.locator(form("setup", "[data-field='outputs'] .np-Checkbox"))
    words = list(options_at("outputs") or ())
    expect(boxes).to_have_text([output_label(word) for word in words])
    lefts = [(box.bounding_box() or {})["x"] for box in boxes.all()]
    assert lefts == [lefts[0], lefts[1]] * (len(words) // 2)
    assert lefts[0] < lefts[1]
    expect(page.locator(f"{BEFORE} .np-study-verdict")).to_contain_text("Ready to run")
    first = shown.project.studies.preflight(shown.name)

    shown.set("setup", field=BIAS, value=TYPED_BIAS_V)
    wanted = shown.project.studies.preflight(shown.name)
    assert set(wanted.builds) > set(first.builds)
    for name, stages in (("Builds", wanted.builds), ("Reuses", wanted.reuses)):
        said = listed(STAGE_WORDS[stage] for stage in stages)
        until(lambda name=name, said=said: _lines(page)[name] == said, f"{name}: {said}")
    links = page.locator(f"{BEFORE} dd button")
    assert [link.get_attribute("data-field") for link in links.all()] == list(wanted.own)
    # From the map's one stop, Tab walks the links in their order.
    page.locator(f"[data-view-id='{shown.view('setup')}'] .np-study-grid [tabindex='0']").focus()
    for path in wanted.own[: wanted.own.index(BIAS) + 1]:
        page.keyboard.press("Tab")
        expect(page.locator(f"{BEFORE} button[data-field='{path}']")).to_be_focused()
    page.keyboard.press("Enter")
    expect(page.locator(f"{field('setup', BIAS)} input")).to_be_focused()
    assert shown.errors == []
    assert _outside(shown.asked, solved.origin) == []


SHOWN_BEFORE = f"{BEFORE}:not([hidden])"
SIDES = """(before) => {
  const grid = before.parentElement.querySelector(".np-study-grid").getBoundingClientRect();
  const at = before.getBoundingClientRect();
  return {right: at.left >= grid.right, under: at.top >= grid.bottom, top: at.top - grid.top};
}"""


def test_ver121_l_before_the_run_stands_right_of_the_column_where_there_is_room(
    shown: Shown,
) -> None:
    # Under a column taller than the view, its verdict is out of sight until the map is scrolled.
    page = shown.page
    select_tool(page, shown.item, "setup")
    drawn(page, shown.view("setup"))
    before = page.locator(SHOWN_BEFORE)
    expect(before).to_be_visible()
    wide = before.evaluate(SIDES)
    page.set_viewport_size({"width": 600, "height": 900})
    until(lambda: before.evaluate(SIDES)["under"], "Before the run under the column")
    assert (wide["right"], wide["under"]) == (True, False)
    assert abs(wide["top"]) < 1.0
    assert before.evaluate(SIDES)["right"] is False


def test_ver121_l_a_value_the_study_sets_stands_whole_under_its_label_in_a_narrow_pane(
    shown: Shown,
) -> None:
    # Beside its label, its mark, box, unit and reset ran past the pane and every row's box with it.
    page = shown.page
    select_tool(page, shown.item, "setup")
    shown.set("setup", field=BIAS, value=TYPED_BIAS_V)
    row = page.locator(form("setup", f".np-TableRow:has([data-field='{BIAS}'])"))
    expect(row.locator("button.np-Quiet")).to_be_visible()
    fits, above = row.evaluate(
        """(row) => {
          const table = row.closest(".np-TableBox");
          const label = row.querySelector(".np-TableFirst").getBoundingClientRect();
          const input = row.querySelector("input").getBoundingClientRect();
          return [table.scrollWidth <= table.clientWidth, label.bottom <= input.top];
        }"""
    )
    assert fits
    assert above


def test_ver121_m_run_all_not_run_is_held_with_its_reason_where_every_study_has_a_run(
    solved: Served, shown: Shown
) -> None:
    page = shown.page
    execute(page, "study:project-map")
    drawn(page, "study:map")
    head = page.locator("[data-view-id='study:map'] .np-study-actions button")
    expect(head).to_have_text(["New study", "Run all not run"])
    button = page.locator("[data-view-id='study:map'] button[data-action='run-unrun']")
    expect(button).to_have_attribute("aria-disabled", "true")
    expect(button).to_have_attribute("aria-description", "Every study has a run.")
    expect(button).to_have_attribute("title", "Every study has a run.")
    entries = read(page, "frame/queue")["entries"]
    button.focus()
    page.keyboard.press("Enter")
    quiet(page)
    assert read(page, "frame/queue")["entries"] == entries
    # What the run will do is one study's, and the map of every study says none of it.
    expect(page.locator("[data-view-id='study:map'] .np-study-before")).to_be_hidden()
    assert shown.errors == []
    assert _outside(shown.asked, solved.origin) == []
