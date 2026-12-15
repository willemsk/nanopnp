"""VER-104: Physics edits a physics model through a served tool, every value shown the library's."""

from __future__ import annotations

import math
import shutil
import time
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pytest
import yaml
from gui_physics import (
    FOCUSED,
    SELECTED_ROWS,
    WRITTEN_WAIT_MS,
    choose,
    drawn,
    field,
    form,
    root,
    select_tool,
    served,
    show_physics,
    state,
    view_id,
)
from gui_views import Served, browser, execute, read

from nanopnp.api.project import Project
from nanopnp.gui.web.fields import FIELDS, label_of
from nanopnp.gui.web.physics import PhysicsModel
from nanopnp.gui.web.plane import electrolyte_chart
from nanopnp.plot.data import mesh_of

if TYPE_CHECKING:
    from playwright.sync_api import Browser, Page

__all__ = ["browser"]

TOOLS = {
    "equations": ("views:equations", "equations", "Equations"),
    "electrolyte": ("views:plot", "electrolyte", "Electrolyte"),
    "conditions": ("views:map", "conditions", "Conditions"),
    "names": ("views:table", "names", "Variable names"),
    "exposed": ("views:table", "exposed", "Exposed values"),
}
"""Each tool, by its noun: the kind of its view, the read that gives the scene, and its title."""
TEMPERATURE = "electrolyte.temperature_K"
DIFFUSIVITY = "electrolyte.corrections.diffusivity.model"
PROTEIN = "physics.solid_permittivities.protein"
"""A value the model's file refuses below zero: a write of it leaves the file as it was."""
REFUSED_PAIR = (("numerics.log_variables", True), ("physics.dielectric_gradient_forces", True))
"""Two switches the model's own records refuse together. The form holds the second once the first
is on, so they are written as a file edited elsewhere would hold them, through the served write."""
VIEW_REFUSAL = ".np-ViewRefusal:not([hidden])"


@pytest.fixture(scope="module")
def charged(tmp_path_factory: pytest.TempPathFactory) -> Iterator[Served]:
    with served(tmp_path_factory, "charged-tube") as found:
        yield found


class Shown:
    def __init__(self, page: Page, errors: list[str], asked: list[str]) -> None:
        self.page = page
        self.errors = errors
        self.asked = asked
        self.item = show_physics(page)
        self.name = self.item.removeprefix("physics/")
        self.root = root(page)
        self.file = Project.open(self.root).path("physics", self.name)

    def view(self, tool: str) -> str:
        kind, source, title = TOOLS[tool]
        return view_id(kind, source, self.item, title)

    def body(self) -> dict[str, Any]:
        loaded = yaml.safe_load(self.file.read_text(encoding="utf-8"))
        assert isinstance(loaded, dict)
        return loaded

    def until(self, test: Callable[[], bool], what: str) -> None:
        deadline = time.monotonic() + WRITTEN_WAIT_MS / 1000
        while not test():
            if time.monotonic() > deadline:
                pytest.fail(f"not within {WRITTEN_WAIT_MS} ms: {what}")
            time.sleep(0.1)

    def model(self) -> PhysicsModel:
        return PhysicsModel(Project.open(self.root), self.name)


def _open(browser: Browser, url: str) -> tuple[Page, list[str], list[str]]:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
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


@pytest.fixture
def shown(charged: Served, browser: Browser) -> Iterator[Shown]:
    page, errors, asked = _open(browser, charged.url)
    found = Shown(page, errors, asked)
    # Every test leaves the model's file as it found it, whatever it wrote.
    text = found.file.read_text(encoding="utf-8")
    try:
        yield found
    finally:
        # A change of model is kept for its Undo, in the server: forgotten with the file restored.
        _write(page, found, "equations", action="dismiss")
        page.close()
        found.file.write_text(text, encoding="utf-8")


@pytest.mark.parametrize("state_name", ["charged-tube", "uncharged", "refused"])
def test_ver104_a_each_state_shows_each_tools_form_and_view_with_no_error_or_outside_request(
    state_name: str, tmp_path_factory: pytest.TempPathFactory, browser: Browser
) -> None:
    with served(tmp_path_factory, state_name) as found:
        page, errors, asked = _open(browser, found.url)
        try:
            shown = Shown(page, errors, asked)
            drawn_views: dict[str, int] = {}
            formed: dict[str, int] = {}
            for tool in TOOLS:
                select_tool(page, shown.item, tool)
                drawn(page, shown.view(tool))
                drawn_views[tool] = state(page)["revs"][shown.view(tool)]
                formed[tool] = page.locator(form(tool, "[data-field]")).count()
            banners = page.locator(".np-Banner").count()
            refused = page.locator(VIEW_REFUSAL).all_text_contents()
        finally:
            page.close()
        # A blob of the page's own origin is a file the molecule read, swapped in memory.
        outside = [
            url
            for url in asked
            if not url.startswith((f"{found.origin}/", f"blob:{found.origin}/"))
        ]
        assert banners == 0
        assert all(count >= 1 for count in drawn_views.values()), drawn_views
        assert all(count >= 1 for count in formed.values()), formed
        assert refused == []
        assert errors == []
        assert outside == []


def _changed_count(page: Page) -> int:
    return int(page.locator("[data-changed-count]").get_attribute("data-changed-count") or "-1")


def test_ver104_b_a_typed_value_stands_in_the_file_with_its_marks_and_a_refused_one_at_its_field(
    shown: Shown,
) -> None:
    page = shown.page
    select_tool(page, shown.item, "electrolyte")
    box = page.locator(f"{field('electrolyte', TEMPERATURE)} input")
    marked_before = page.locator(f"{field('electrolyte', TEMPERATURE)} [data-changed]").count()
    count_before = _changed_count(page)
    box.fill("301.5")
    box.press("Enter")
    shown.until(lambda: shown.body().get("electrolyte", {}).get("temperature_K") == 301.5, "set")
    page.wait_for_selector(
        f"{field('electrolyte', TEMPERATURE)} [data-changed='value']", timeout=WRITTEN_WAIT_MS
    )
    page.wait_for_function(
        "(n) => Number(document.querySelector('[data-changed-count]')?.dataset.changedCount) === n",
        arg=count_before + 1,
        timeout=WRITTEN_WAIT_MS,
    )
    written = shown.file.read_bytes()
    select_tool(page, shown.item, "conditions")
    solid = page.locator(f"{field('conditions', PROTEIN)} input")
    solid.fill("-2")
    solid.press("Enter")
    refusal = page.locator(f"{field('conditions', PROTEIN)} .np-Refusal")
    refusal.wait_for(timeout=WRITTEN_WAIT_MS)
    refused = refusal.text_content()
    assert marked_before == 0
    assert refused
    assert shown.file.read_bytes() == written
    assert shown.errors == [] or all("status of 422" in error for error in shown.errors)


def test_ver104_c_another_model_changes_the_file_as_choose_physics_and_undo_restores_it(
    shown: Shown, tmp_path: Path
) -> None:
    page = shown.page
    before = shown.file.read_bytes()
    # The library's own route, on a copy of the project made before the page writes.
    copy = tmp_path / "copy"
    shutil.copytree(shown.root, copy, ignore=shutil.ignore_patterns("store", "runs"))
    project = Project.open(copy)
    earlier = project.models.choose_physics(shown.name, "pnp")
    expected = yaml.safe_load(project.path("physics", shown.name).read_text(encoding="utf-8"))
    select_tool(page, shown.item, "equations")
    choose(page, field("equations", "physics.model"), "pnp")
    shown.until(lambda: shown.body().get("physics", {}).get("model") == "pnp", "chosen")
    after = shown.body()
    undo = page.locator(form("equations", "[data-note='chosen'] [data-action='undo']"))
    undo.wait_for(timeout=WRITTEN_WAIT_MS)
    undo.click()
    shown.until(lambda: shown.file.read_bytes() == before, "undone")
    page.wait_for_selector(
        form("equations", "[data-note='chosen']"), state="detached", timeout=WRITTEN_WAIT_MS
    )
    assert "physics.model" in earlier
    assert after == expected
    assert shown.file.read_bytes() == before
    assert shown.errors == []


def test_ver104_d_a_refused_pair_of_switches_is_a_problem_whose_link_focuses_its_field(
    shown: Shown,
) -> None:
    page = shown.page
    select_tool(page, shown.item, "equations")
    for path, value in REFUSED_PAIR:
        _write(page, shown, "equations", field=path, value=value)
    shown.until(
        lambda: [_leaf(shown.body(), path) for path, _ in REFUSED_PAIR] == [True, True], "written"
    )
    execute(page, "app:suite-study")
    execute(page, "app:show-problems")
    link = page.locator(".np-Problems li .np-Link")
    link.first.wait_for(timeout=WRITTEN_WAIT_MS)
    # The list is drawn again as the checks of the written pair arrive: its first link is read once
    # it names a field of the pair.
    wanted = [FIELDS[path].label for path, _ in REFUSED_PAIR]
    page.wait_for_function(
        """(wanted) => wanted.includes(
          document.querySelector(".np-Problems li .np-Link")?.textContent)""",
        arg=wanted,
        timeout=WRITTEN_WAIT_MS,
    )
    labels = link.all_text_contents()
    link.first.click()
    page.wait_for_function(
        f"() => ({FOCUSED})() !== null && window.__nanopnp.state().suite === 'physics'",
        timeout=WRITTEN_WAIT_MS,
    )
    focused = page.evaluate(FOCUSED)
    selected = page.evaluate(SELECTED_ROWS)
    suite = state(page)["suite"]
    body = shown.body()
    assert [_leaf(body, path) for path, _ in REFUSED_PAIR] == [v for _, v in REFUSED_PAIR]
    assert focused in dict(REFUSED_PAIR)
    assert labels[0] == FIELDS[focused].label
    assert suite == "physics"
    assert selected == [f"{shown.item}#physics:equations"]


def _write(page: Page, shown: Shown, tool: str, **values: object) -> None:
    status = page.evaluate(
        """async (body) => (await fetch('api/write/physics/set', {
          method: 'POST', headers: {'content-type': 'application/json'},
          body: JSON.stringify(body)})).status""",
        {"root": str(shown.root), "item": shown.item, "tool": f"physics:{tool}", **values},
    )
    assert status == 200, status


def _leaf(body: dict[str, Any], path: str) -> object:
    held: object = body
    for part in path.split("."):
        if not isinstance(held, dict):
            return None
        held = held.get(part)
    return held


def test_ver104_e_the_electrolyte_plots_table_holds_the_librarys_chart_in_the_servers_text(
    shown: Shown,
) -> None:
    page = shown.page
    view = shown.view("electrolyte")
    # The charged tube's PNP-NS reads no correction, so the plot draws nothing: one is chosen.
    select_tool(page, shown.item, "equations")
    choose(page, field("equations", "physics.model"), "epnp-ns")
    shown.until(lambda: _leaf(shown.body(), "physics.model") == "epnp-ns", "chosen")
    select_tool(page, shown.item, "electrolyte")
    correction = field("electrolyte", DIFFUSIVITY)
    page.wait_for_selector(f"{correction}:not([data-held])", timeout=WRITTEN_WAIT_MS)
    choose(page, correction, "willems2020_nacl")
    shown.until(lambda: _leaf(shown.body(), DIFFUSIVITY) == "willems2020_nacl", "corrected")
    panel = f"[data-view-id='{view}']"
    page.locator(f"{panel} .np-views-strip button[data-tool='table']").click()
    page.wait_for_selector(f"{panel} .np-views-plot-table tbody tr", timeout=WRITTEN_WAIT_MS)
    cells = page.evaluate(
        """(selector) => [...document.querySelectorAll(selector)].map((row) =>
          [...row.querySelectorAll('td')].map((cell) => ({
            value: cell.dataset.value === undefined ? null : Number(cell.dataset.value),
            text: cell.textContent,
          })))""",
        f"{panel} .np-views-plot-table tbody tr",
    )
    scene = read(page, "physics/electrolyte", {"model": shown.name})
    resolved = shown.model().resolved()
    assert resolved is not None
    chart = electrolyte_chart(resolved.electrolyte, resolved.concentration_M)
    shared = all(each.x == chart.series[0].x for each in chart.series)
    if shared:
        expected = [
            [x, *(each.y[k] for each in chart.series)] for k, x in enumerate(chart.series[0].x)
        ]
    else:
        expected = [
            [None, x, y] for each in chart.series for x, y in zip(each.x, each.y, strict=True)
        ]
    assert [[cell["text"] for cell in row] for row in cells] == [
        [cell["text"] for cell in row] for row in scene["table"]["rows"]
    ]
    assert len(cells) == len(expected)
    for row, want in zip(cells, expected, strict=True):
        for cell, value in zip(row, want, strict=True):
            if value is None or not math.isfinite(value):
                assert cell["value"] is None
            else:
                assert cell["value"] == pytest.approx(value, rel=1e-12, abs=0.0)


def _probe(page: Page, view: str) -> dict[str, Any]:
    found: dict[str, Any] = page.evaluate("(id) => window.__nanopnp.probe(id)", view)
    return found


def _pixel(probe: dict[str, Any], r: float, z: float) -> tuple[float, float]:
    camera, plot = probe["camera"], probe["plot"]
    (centre_r, centre_z), scale = camera["centre"], camera["scale"]
    return (
        plot["left"] + plot["width"] / 2 + (r - centre_r) * scale,
        plot["top"] + plot["height"] / 2 - (z - centre_z) * scale,
    )


def _picked(page: Page, view: str, role: str) -> None:
    page.wait_for_function(
        "([id, role]) => JSON.stringify(window.__nanopnp.probe(id)?.picked) "
        "=== JSON.stringify([`role-${role}`])",
        arg=[view, role],
        timeout=WRITTEN_WAIT_MS,
    )
    page.wait_for_selector(
        form("conditions", f"[data-table='roles'] [data-row='{role}'] [aria-pressed='true']"),
        timeout=WRITTEN_WAIT_MS,
    )


def _longest_segment_middle(points: list[float]) -> tuple[float, float]:
    segments = [points[k : k + 4] for k in range(0, len(points) - 3, 4)]
    r0, z0, r1, z1 = max(segments, key=lambda s: math.hypot(s[2] - s[0], s[3] - s[1]))
    return (r0 + r1) / 2, (z0 + z1) / 2


def test_ver104_f_a_boundary_picked_by_keys_and_by_a_click_is_drawn_picked_and_the_mesh_whole(
    shown: Shown,
) -> None:
    page = shown.page
    view = shown.view("conditions")
    select_tool(page, shown.item, "conditions")
    drawn(page, view)
    model = shown.model()
    plane = model.plane(pick=None, mesh=False)
    lines = {layer["id"]: layer for layer in plane.layers if layer["id"].startswith("role-")}
    try:
        page.locator(f"[data-view-id='{view}'] .np-map").focus()
        page.keyboard.press("]")
        chosen = _probe(page, view)["chosen"]
        assert chosen is not None and chosen["kind"] == "pick"
        page.keyboard.press("Enter")
        by_keys = chosen["id"]
        _picked(page, view, by_keys)
        pressed_keys = page.locator(form("conditions", "[aria-pressed='true']")).count()

        other = next(name.removeprefix("role-") for name in lines if name != f"role-{by_keys}")
        r, z = _longest_segment_middle(lines[f"role-{other}"]["points_nm"])
        page.mouse.click(*_pixel(_probe(page, view), r, z))
        _picked(page, view, other)
        pressed_click = page.locator(form("conditions", "[aria-pressed='true']")).count()

        page.locator(f"{field('conditions', 'mesh')} input[role='switch']").click(force=True)
        page.wait_for_function(
            "(id) => (window.__nanopnp.probe(id)?.triangles ?? 0) > 0",
            arg=view,
            timeout=WRITTEN_WAIT_MS,
        )
        triangles = _probe(page, view)["triangles"]
    finally:
        # What is shown is the server's, shared by every page: leave none picked and no mesh.
        page.evaluate(
            """async ([root, model]) => {
              const post = (name, body) => fetch(`api/write/physics/${name}`, {
                method: 'POST', headers: {'content-type': 'application/json'},
                body: JSON.stringify(body)});
              await post('pick', {root, model, id: null});
              await post('set', {root, item: `physics/${model}`, tool: 'physics:conditions',
                                 field: 'mesh', value: false});
            }""",
            [str(shown.root), shown.name],
        )
    stored = model.stored()
    assert stored is not None
    elements = mesh_of(stored.artefacts["mesh"], None)
    assert elements is not None
    assert pressed_keys == 1
    assert pressed_click == 1
    assert triangles == len(elements.triangles)


def test_ver104_g_each_written_block_and_each_boundary_condition_is_drawn_with_mathml(
    shown: Shown,
) -> None:
    page = shown.page
    view = shown.view("equations")
    select_tool(page, shown.item, "equations")
    drawn(page, view)
    scene = read(page, "physics/equations", {"model": shown.name})
    blocks = page.evaluate(
        """(selector) => [...document.querySelectorAll(selector)].map((block) => ({
          id: block.dataset.block,
          mathml: block.querySelectorAll(":scope > .np-views-equation-math math").length,
          errors: block.querySelectorAll(".katex-error, [data-error]").length,
        }))""",
        f"[data-view-id='{view}'] .np-views-equation",
    )
    select_tool(page, shown.item, "conditions")
    pane = read(page, "physics/pane", {"item": shown.item, "tool": "physics:conditions"})
    (roles,) = [
        table
        for section in pane["sections"]
        for table in section["tables"]
        if table["id"] == "roles"
    ]
    formulas = sum(line.count("$") // 2 for row in roles["rows"] for line in row["lines"])
    selector = form("conditions", "[data-table='roles'] .np-Formula")
    page.wait_for_function(
        "([selector, n]) => [...document.querySelectorAll(selector)]"
        ".filter((each) => each.querySelector('math')).length === n",
        arg=[selector, formulas],
        timeout=WRITTEN_WAIT_MS,
    )
    conditions = page.locator(selector).evaluate_all(
        "(each) => each.map((e) => e.querySelectorAll('math').length)"
    )
    assert scene["blocks"]
    assert [each["id"] for each in blocks] == [each["id"] for each in scene["blocks"]]
    assert all(each["mathml"] == 1 and each["errors"] == 0 for each in blocks), blocks
    assert formulas > 0
    assert conditions == [1] * formulas


def test_ver104_i_a_value_exposed_stands_under_its_leaf_and_is_listed_under_its_label(
    shown: Shown,
) -> None:
    page = shown.page
    view = shown.view("exposed")
    select_tool(page, shown.item, "exposed")
    drawn(page, view)
    choose(page, field("exposed", "expose"), TEMPERATURE)
    leaf = TEMPERATURE.rpartition(".")[2]
    shown.until(
        lambda: any(each.get("path") == TEMPERATURE for each in shown.body().get("exposes", [])),
        "exposed",
    )
    row = form("exposed", f"[data-table='exposed'] [data-row='{TEMPERATURE}']")
    page.wait_for_selector(row, timeout=WRITTEN_WAIT_MS)
    label = page.locator(f"{row} .np-TableLabel").text_content()
    named = page.locator(f"{row} [data-field='exposed:{TEMPERATURE}:name'] input").input_value()
    table = f"[data-view-id='{view}'] tbody tr"
    page.wait_for_function(
        "([selector, label]) => [...document.querySelectorAll(selector)]"
        ".some((row) => row.firstElementChild?.textContent === label)",
        arg=[table, label_of(TEMPERATURE)],
        timeout=WRITTEN_WAIT_MS,
    )
    listed = page.locator(table).evaluate_all(
        "(rows) => rows.map((row) => [...row.children].map((cell) => cell.textContent))"
    )
    (entry,) = [each for each in shown.body()["exposes"] if each["path"] == TEMPERATURE]
    (shown_row,) = [each for each in listed if each[0] == label_of(TEMPERATURE)]
    assert entry["name"] == leaf
    assert label is not None
    assert label.startswith(label_of(TEMPERATURE))
    assert named == leaf
    assert shown_row[1] == leaf


def test_ver104_h_another_study_shown_in_changes_the_note_and_each_open_view_reads_again(
    shown: Shown,
) -> None:
    # Last: the study it adds stays in the project, which no call removes.
    page = shown.page
    project = Project.open(shown.root)
    project.models.new("physics", "other")
    # The other model holds the charged tube's values, so the other study forms a case.
    for path in (
        "electrolyte.species",
        "electrolyte.concentration_M",
        "boundary_conditions.bias_V",
    ):
        project.models.set_value("physics", "other", path, _leaf(shown.body(), path))
    molecular, continuum = project.items("molecular")[0], project.items("continuum")[0]
    project.studies.new("other", molecular, continuum, "other")
    # The server holds the project's index as it opened it: opened again, it lists the study.
    status = page.evaluate(
        """async (path) => (await fetch('api/write/frame/open-project', {
          method: 'POST', headers: {'content-type': 'application/json'},
          body: JSON.stringify({path})})).status""",
        str(shown.root),
    )
    assert status == 200, status
    page.reload()
    page.wait_for_function("() => document.body.dataset.ready === 'true'", timeout=90_000)
    show_physics(page)
    for tool in TOOLS:
        select_tool(page, shown.item, tool)
        drawn(page, shown.view(tool))
    select_tool(page, shown.item, "equations")
    note = form("equations", "[data-note='status']")
    before_note = page.locator(note).text_content()
    revs = {tool: state(page)["revs"][shown.view(tool)] for tool in TOOLS}
    try:
        choose(page, field("equations", "shown-in"), "other")
        page.wait_for_function(
            "([selector, before]) => document.querySelector(selector)?.textContent !== before",
            arg=[note, before_note],
            timeout=WRITTEN_WAIT_MS,
        )
        after_note = page.locator(note).text_content()
        for tool, rev in revs.items():
            drawn(page, shown.view(tool), rev + 1)
    finally:
        page.evaluate(
            """async ([root, model, study]) => fetch('api/write/physics/set', {
              method: 'POST', headers: {'content-type': 'application/json'},
              body: JSON.stringify({root, item: `physics/${model}`, tool: 'physics:equations',
                                    field: 'shown-in', value: study})})""",
            [str(shown.root), shown.name, project.items("study")[0]],
        )
    assert before_note is not None and "uses this model" in before_note
    assert after_note is not None and "preview" in after_note
