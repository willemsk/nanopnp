"""VER-112 (i) to (m): Analysis shows the tree of results in a browser, its values the library's."""

from __future__ import annotations

import json
import re
from collections.abc import Iterator
from itertools import pairwise
from pathlib import Path
from typing import TYPE_CHECKING, Any
from urllib.parse import unquote, urlsplit

import numpy as np
import pytest
import yaml
from playwright.sync_api import expect

from nanopnp.api.project import Project
from nanopnp.gui.web.analysis import AnalysisModel, cut_extremes, field_title, probe_quantities
from nanopnp.gui.workbench import scenes
from nanopnp.gui.workbench.suites.analysis import arrow_segments
from nanopnp.io.project import NOTEBOOKS_FOLDER
from nanopnp.io.results import (
    RESULTS_FILENAME,
    Cut,
    Probe,
    RunNode,
    read_results,
    write_results,
)
from nanopnp.io.runs import held_record
from nanopnp.plot.data import qoi_rows
from nanopnp.post.fields import field_values
from tests.gui.gui_analysis import (
    FOCUSED_ROW,
    FORM_WAIT_MS,
    SHOWN,
    TREE_ROWS,
    WRITTEN_WAIT_MS,
    arrays,
    bottom_rows,
    drawn,
    field,
    form,
    opened_views,
    root,
    row,
    select,
    served,
    show_analysis,
    state,
    view_of,
    write,
)
from tests.gui.gui_frame import ready
from tests.gui.gui_server import reset, until
from tests.gui.gui_views import execute, measure, probe, read, stands

if TYPE_CHECKING:
    from playwright.sync_api import Locator, Page

    from nanopnp.post.fields import SolutionFields
    from tests.gui.gui_server import Served, Servers

POTENTIAL = "analysis/groups:map/potential"
FLOW = "analysis/groups:map/u_z"
COMPARED = "analysis/groups:map/tube-bias"
AXIAL = "analysis/groups:line/axial"
AGAINST_BIAS = "analysis/groups:global/current-bias"
BOTTOM_TABS = "[data-region='bottom'] [role='tab']"
SUITE_BUTTONS = (
    "() => [...document.querySelectorAll('[data-region=suites] [data-suite]')].map((e) => "
    "({suite: e.dataset.suite, name: e.getAttribute('aria-label')}))"
)
REGION_WIDTH = (
    "(name) => document.querySelector(`[data-region=${name}]`)?.getBoundingClientRect().width ?? 0"
)
CLIPBOARD = "() => navigator.clipboard.readText()"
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
        self.file = self.root / RESULTS_FILENAME

    def project(self) -> Project:
        return Project.open(self.root)

    def shown_run(self) -> Path:
        return self.project().results.runs_of("shown")[0]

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

    def written_run(self) -> str | None:
        results = read_results(self.root)
        node = None if results is None else next(n for n in results.data if n.id == "shown")
        return node.run if isinstance(node, RunNode) else None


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


def _walk(nodes: list[dict[str, Any]]) -> list[str]:
    return [id for node in nodes for id in (node["id"], *_walk(node.get("nodes", [])))]


# -- (i) ------------------------------------------------------------------------------------------


def test_ver112_i_analysis_shows_the_tree_of_results_in_place_of_the_items_each_row_reached_by_keys(
    shown: Shown,
) -> None:
    page = shown.page
    expected = [
        id
        for branch in shown.tree()["branches"]
        for id in (f"analysis/{branch['id']}", *_walk(branch["nodes"]))
    ]
    rows = page.evaluate(TREE_ROWS)
    items = page.locator("[data-region='rail'] [data-item]").count()
    page.locator("[data-region='rail'] [role='row']").first.focus()
    reached = [page.evaluate(FOCUSED_ROW)]
    while len(reached) <= len(expected):
        page.keyboard.press("ArrowDown")
        at = page.evaluate(FOCUSED_ROW)
        if at == reached[-1]:
            break
        reached.append(at)
    assert items == 0
    assert rows == expected
    assert reached == expected


def test_ver112_i_data_lists_the_shown_run_then_each_study_then_comparisons_and_revolutions(
    shown: Shown,
) -> None:
    # A revolution listed among a study's runs, or Shown run anywhere but first, reads as a run of
    # its own.
    page = shown.page
    status, _ = write(page, "act", {"root": str(shown.root), "node": SHOWN, "action": "revolve"})
    assert status == 200
    until(lambda: any(n["icon"] == "revolution" for n in shown.branch("data")), "a revolution")
    data = shown.branch("data")
    icons = [node["icon"] for node in data]
    page.wait_for_selector(row(data[-1]["id"]), timeout=WRITTEN_WAIT_MS)
    rows = [each for each in page.evaluate(TREE_ROWS) if each.startswith("analysis/data:")]
    (study,) = [node for node in data if node["id"].startswith("analysis/data:study/")]
    under = [node["icon"] for node in study["nodes"]]
    assert data[0]["id"] == SHOWN and data[0]["label"].startswith("Shown: ")
    assert icons == ["run", "data", "comparison", "revolution"]
    assert under == ["run", "sweep"]
    assert [node["icon"] for node in study["nodes"][1]["nodes"]] == ["run", "run"]
    assert rows == _walk(data)


def test_ver112_i_analysis_opens_in_layout_b_tiles_lays_out_four_and_reset_gives_b_again(
    shown: Shown,
) -> None:
    page = shown.page
    opened = state(page)
    execute(page, "analysis:lay-out-tiles", {"asked": True})
    page.wait_for_function(
        "() => window.__nanopnp.state().boxes.length === 4", timeout=FORM_WAIT_MS
    )
    for view in opened_views(page):
        drawn(page, view)
    tiled = state(page)
    execute(page, "workspace:reset-layout", {"asked": True})
    page.wait_for_function(
        "() => window.__nanopnp.state().groups.length === 0", timeout=FORM_WAIT_MS
    )
    again = state(page)
    boxes = {
        box["views"][0].partition("?")[0]
        + " "
        + box["views"][0].split("source=")[1].split("&")[0]: (
            box["left"],
            box["top"],
        )
        for box in tiled["boxes"]
    }
    (map_at,) = [at for key, at in boxes.items() if key == "views:map analysis%2Fmap"]
    (line_at,) = [at for key, at in boxes.items() if key == "views:plot analysis%2Fline"]
    (table_at,) = [at for key, at in boxes.items() if key == "views:table analysis%2Fquantities"]
    (global_at,) = [at for key, at in boxes.items() if key == "views:plot analysis%2Fglobal"]
    assert opened["groups"] == []
    assert not opened["workspace"]["frame"]["rail_folded"]
    assert not opened["workspace"]["frame"]["properties_folded"]
    assert map_at[1] == line_at[1] < table_at[1] == global_at[1]
    assert map_at[0] == table_at[0] < line_at[0] == global_at[0]
    assert tiled["workspace"]["frame"]["properties_folded"]
    assert tiled["workspace"]["frame"]["rail_px"] < opened["workspace"]["frame"]["rail_px"]
    assert again["groups"] == []
    assert again["workspace"]["frame"] == opened["workspace"]["frame"]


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


def test_ver112_i_with_the_tree_folded_no_strip_stands_and_analysis_carries_no_count(
    shown: Shown,
) -> None:
    page = shown.page
    execute(page, "app:toggle-rail")
    page.wait_for_function(
        "() => window.__nanopnp.state().workspace.frame.rail_folded", timeout=FORM_WAIT_MS
    )
    width = page.evaluate(REGION_WIDTH, "rail")
    buttons = page.evaluate(SUITE_BUTTONS)
    execute(page, "app:toggle-rail")
    page.wait_for_function(
        "() => !window.__nanopnp.state().workspace.frame.rail_folded", timeout=FORM_WAIT_MS
    )
    # The project's saved frame unfolded again: a fold saved last folds the next page's rail.
    until(
        lambda: not read(page, "frame/workspace")["frame"]["rail_folded"], "the unfolded rail saved"
    )
    (analysis,) = [each["name"] for each in buttons if each["suite"] == "analysis"]
    assert width == 0
    assert analysis == "Analysis"


# -- (j) ------------------------------------------------------------------------------------------


def test_ver112_j_a_map_draws_its_surface_and_with_arrows_on_their_segments(
    shown: Shown,
) -> None:
    # Arrows drawn as one polyline would join each arrow's head to the next arrow's tail.
    page = shown.page
    select(page, POTENTIAL, "group")
    potential = view_of(page, POTENTIAL, "views:map")
    head, served_arrays = arrays(page, "analysis/map", {"group": "potential"})
    coloured = measure(page, potential, "values")
    drawn_potential = probe(page, potential)
    select(page, FLOW, "group")
    flow = view_of(page, FLOW, "views:map")
    flow_head, flow_arrays = arrays(page, "analysis/map", {"group": "u_z"})
    drawn_flow = probe(page, flow)
    window = tuple(flow_head["window_nm"])
    expected = np.asarray(arrow_segments(shown.fields(), "u_m_s", window), dtype=np.float32)
    (arrows,) = [layer for layer in flow_head["layers"] if layer["id"] == "arrows"]
    assert drawn_potential["coloured"] == ["field"]
    assert drawn_potential["triangles"] == len(served_arrays["field.triangles"])
    assert np.array_equal(
        np.asarray(coloured["field"]["values"], dtype=np.float32),
        served_arrays["field.values"],
        equal_nan=True,
    )
    assert head["title"] == field_title("potential")
    assert "arrows" in drawn_flow["shown"]
    assert arrows["kind"] == "lines" and arrows["segments"] is True
    assert np.array_equal(flow_arrays["arrows.points"].reshape(-1), expected.reshape(-1))
    assert len(expected) > 0


def test_a_maps_streamlines_and_a_cut_between_two_points_show_and_its_dragged_end_is_written(
    shown: Shown,
) -> None:
    # A thin smoke test of WP8.24's maps: their values are the side test's (VER-114 (k)).
    page = shown.page
    select(page, FLOW, "group")
    flow = view_of(page, FLOW, "views:map")
    revision = state(page)["revs"][flow]
    status, _ = write(
        page,
        "set",
        {
            "root": str(shown.root),
            "item": FLOW,
            "tool": "analysis:group",
            "field": "layers.streamlines",
            "value": "u_m_s",
        },
    )
    assert status == 200
    drawn(page, flow, revision + 1)
    _, served_arrays = arrays(page, "analysis/map", {"group": "u_z"})
    assert "streamlines" in probe(page, flow)["shown"]
    assert len(served_arrays["streamlines.points"]) > 0
    status, _ = write(
        page,
        "set",
        {
            "root": str(shown.root),
            "item": "analysis/marks:cut/axis",
            "tool": "analysis:marks",
            "field": "axis",
            "value": "points",
        },
    )
    assert status == 200
    select(page, POTENTIAL, "group")
    view = view_of(page, POTENTIAL, "views:map")
    page.wait_for_function(
        "(id) => (window.__nanopnp.probe(id)?.vertices ?? []).length === 2",
        arg=view,
        timeout=WRITTEN_WAIT_MS,
    )
    assert "cut/axis" in probe(page, view)["shown"]
    before = read_results(shown.root)
    assert before is not None
    held = next(c for c in before.cuts if c.id == "axis").ends_nm
    grip = page.locator(f"[data-view-id='{view}'] [data-vertex='1']").bounding_box()
    assert grip is not None and held is not None
    start = (grip["x"] + grip["width"] / 2, grip["y"] + grip["height"] / 2)
    page.mouse.move(*start)
    page.mouse.down()
    for k in range(1, 11):
        page.mouse.move(start[0] + 4 * k, start[1] + 6 * k)
    page.mouse.up()

    def moved() -> bool:
        found = read_results(shown.root)
        ends = None if found is None else next(c for c in found.cuts if c.id == "axis").ends_nm
        return ends is not None and ends[1] != held[1]

    until(moved, "the cut's dragged end written")
    marks = read(page, "analysis/marks", {"group": "potential"})
    page.wait_for_function(
        "([id, points]) => JSON.stringify(window.__nanopnp.probe(id)?.vertices) === points",
        arg=[view, json.dumps(marks["vertices"]["points"], separators=(",", ":"))],
        timeout=WRITTEN_WAIT_MS,
    )
    assert marks["vertices"]["points"][0] == list(held[0])
    assert not shown.errors


def _framed(page: Page, view: str) -> dict[str, Any]:
    # A view's revision counts its draw before its mount returns the handle its probe reads.
    page.wait_for_function(
        "(id) => (window.__nanopnp.probe(id)?.frames ?? 0) > 0", arg=view, timeout=FORM_WAIT_MS
    )
    found: dict[str, Any] = probe(page, view)
    return found


def _chosen_view(page: Page, view: str, value: str) -> None:
    page.locator(f"[data-view-id='{view}'] select[data-chooser='view']").select_option(value)


def _compared_views(page: Page) -> list[str]:
    return [view for view in opened_views(page, "views:map") if f"item={COMPARED}" in unquote(view)]


def _redrawn(page: Page, source: str, sides: int) -> bool:
    # The open views are the new drawing's alone, with no reset: its views opened, the last
    # drawing's closed (WB-117). Side by side's two views name their side; mirrored's one none.
    opened = _compared_views(page)
    return (
        len(opened) == max(sides, 1)
        and all(f"source={source}" in unquote(view) for view in opened)
        and all(("side=" in view) == (sides > 0) for view in opened)
    )


def test_ver112_j_the_comparison_draws_mirrored_side_by_side_and_as_a_difference_outlined(
    shown: Shown,
) -> None:
    page = shown.page
    status, _ = write(page, "probe", {"root": str(shown.root), "r_nm": 2.0, "z_nm": 0.0})
    assert status == 200
    select(page, COMPARED, "group")
    first = view_of(page, COMPARED, "views:map")
    drawn_as: dict[str, list[dict[str, Any]]] = {}
    for how, source, sides in (
        ("mirrored", "analysis/pair", 0),
        ("side_by_side", "analysis/pair", 2),
        ("difference", "analysis/difference", 0),
    ):
        _chosen_view(page, _compared_views(page)[-1], how)
        until(
            lambda how=how: (
                next(n for n in shown.branch("groups") if n["id"] == COMPARED).get("draws") == how
            ),
            f"drawn {how}",
        )
        until(
            lambda source=source, sides=sides: _redrawn(page, source, sides),
            f"redrawn {how} with no reset",
        )
        drawn_as[how] = [_framed(page, view) for view in _compared_views(page)]
        if how == "mirrored":
            mirrored_head, mirrored = arrays(page, "analysis/pair", {"group": "tube-bias"})
            # Each run's value stands on that run's half: opened over the axis, the two labels
            # cross, and each reads as the other run's.
            halves = page.locator(".np-map-probe text")
            expect(halves).to_have_count(2)
            on_left, on_right = (halves.nth(k).bounding_box() for k in range(2))
    (pair,) = drawn_as["mirrored"]
    assert on_left is not None and on_right is not None
    assert on_left["x"] + on_left["width"] < on_right["x"]
    assert first
    assert pair["triangles"] == len(mirrored["field.triangles"])
    assert mirrored["field.points"][:, 0].min() < 0 < mirrored["field.points"][:, 0].max()
    assert len(drawn_as["side_by_side"]) == 2
    assert all(
        each["linked"] and each["coloured"] == ["field"] for each in drawn_as["side_by_side"]
    )
    (difference,) = drawn_as["difference"]
    assert {"field", "outline"} <= set(difference["shown"])
    assert difference["coloured"] == ["field"]
    assert len(mirrored_head["bars"]) == 1


def test_before_any_run_the_view_area_says_so_and_opens_the_studys_runs(
    servers: Servers, page: Page
) -> None:
    # A blank area says nothing of what is missing or where to start.
    unsolved = served(servers, "charged-tube")
    reset(unsolved)
    page.goto(unsolved.url)
    ready(page)
    execute(page, "app:suite-analysis")
    execute(page, "workspace:reset-layout", {"asked": True})
    note = page.locator("[data-region='view-area'] [data-note='no-run']")
    expect(note).to_contain_text("No results yet")
    # Said once: the tree gives the word, and the properties pane asks for no entry of it.
    expect(page.locator("[data-note='no-run']")).to_have_count(1)
    expect(page.locator("[data-region='rail']")).to_contain_text("No results yet")
    expect(page.locator("[data-region='properties']")).not_to_contain_text("Select an entry")
    note.get_by_role("button", name="Open Runs").click()
    expect(
        page.locator("[data-region='properties'] section[data-tool='study:runs']")
    ).to_be_visible()
    expect(note).to_have_count(0)


BAR_TEXTS = """(id) => [...[...document.querySelectorAll('[data-view-id]')]
  .find((n) => n.dataset.viewId === id)
  .querySelectorAll('.np-map-bar-end, .np-map-bar-tick-text')]
  .filter((text) => getComputedStyle(text).visibility !== 'hidden')
  .map((text) => ({ words: text.textContent, top: text.getBoundingClientRect().top,
    bottom: text.getBoundingClientRect().bottom }))"""


def test_a_map_of_a_run_out_of_date_says_so_over_it_and_the_line_leaves_with_the_change(
    shown: Shown,
) -> None:
    page = shown.page
    project = shown.project()
    group = next(each for each in shown.branch("groups") if each["icon"] == "map")
    page.locator(row(group["id"])).click()
    line = page.locator(".np-views-map .np-views-stale")
    page.wait_for_selector(".np-views-map canvas", timeout=FORM_WAIT_MS)
    expect(line).to_have_count(0)
    location = project.path("continuum", project.items("continuum")[0])
    before = location.read_bytes()
    body = yaml.safe_load(before)
    body["geometry"]["reservoir"]["radius_nm"] = 32.0
    try:
        location.write_text(yaml.safe_dump(body), encoding="utf-8")
        expect(line).to_contain_text("Reservoir radius was 30", timeout=FORM_WAIT_MS)
        marked = page.locator(f"{row(SHOWN)} [data-stale]")
        expect(marked).to_have_attribute("title", re.compile("^Out of date"))
    finally:
        location.write_bytes(before)
    expect(line).to_have_count(0, timeout=FORM_WAIT_MS)
    expect(marked).to_have_count(0)


@pytest.mark.parametrize("height", [900, 420])
def test_a_maps_bar_numbers_zero_and_no_number_crosses_another(shown: Shown, height: int) -> None:
    # In a low window the numbers come to stand over one another, or zero is the one dropped.
    page = shown.page
    page.set_viewport_size({"width": 1440, "height": height})
    select(page, POTENTIAL, "group")
    view = view_of(page, POTENTIAL, "views:map")
    expect(page.locator(f"[data-view-id='{view}'] [data-zero]")).to_be_visible()
    texts = sorted(page.evaluate(BAR_TEXTS, view), key=lambda each: each["top"])
    assert len(texts) > 2
    for one, other in pairwise(texts):
        assert one["bottom"] <= other["top"] + 0.5, (one, other)


MARK_LABELS = """(id) => [...[...document.querySelectorAll('[data-view-id]')]
  .find((n) => n.dataset.viewId === id)
  .querySelectorAll('.np-map-cut-label text, .np-map-probe text')].map((text) => {
    const { left, right, top, bottom } = text.getBoundingClientRect();
    return { words: text.textContent, left, right, top, bottom };
  })"""


def test_a_mirrored_maps_cut_stands_on_both_halves_and_no_label_covers_another(
    shown: Shown,
) -> None:
    # Two cuts 0.2 nm apart and a probe between them: drawn at one place, no label could be read.
    page = shown.page
    held = read_results(shown.root)
    assert held is not None
    cuts = [*held.cuts, Cut(id="c1", axis="r", at_nm=0.4), Cut(id="c2", axis="r", at_nm=0.6)]
    groups = [
        each.model_copy(update={"view": "mirrored"}) if each.id == "tube-bias" else each
        for each in held.plot_groups
    ]
    probes = [Probe(id="p1", r_nm=0.5, z_nm=9.5)]
    write_results(
        shown.root,
        held.model_copy(update={"cuts": cuts, "probes": probes, "plot_groups": groups}),
    )
    page.locator(row("analysis/marks:cut/c2")).wait_for()
    select(page, COMPARED, "group")
    view = view_of(page, COMPARED, "views:map")
    lines = page.locator(f"[data-view-id='{view}'] [data-cut='c2'] line.np-map-mark")
    expect(lines).to_have_count(2)
    centre = page.locator(f"[data-view-id='{view}'] [data-cut='axis'] line.np-map-mark")
    expect(centre).to_have_count(1)
    left, right = (
        float(lines.nth(k).get_attribute("x1") or "nan")
        - float(centre.get_attribute("x1") or "nan")
        for k in (1, 0)
    )
    assert left < 0 < right and left + right == pytest.approx(0.0, abs=0.01)
    labels = page.evaluate(MARK_LABELS, view)
    assert sum(each["words"].startswith("Probe p1") for each in labels) == 2
    assert sum(each["words"].startswith("Cut c2") for each in labels) == 2
    for k, one in enumerate(labels):
        for other in labels[:k]:
            assert (
                one["right"] <= other["left"]
                or other["right"] <= one["left"]
                or one["bottom"] <= other["top"]
                or other["bottom"] <= one["top"]
            ), (one, other)


def _revolved(shown: Shown) -> tuple[str, str]:
    # A run turned in 3D from its node's menu: its revolution's map group, selected, and its view.
    page = shown.page
    page.locator(f"[data-node-menu='{SHOWN}']").click()
    page.get_by_role("menuitem", name="Turn in 3D").click()
    page.wait_for_function(
        "() => (window.__nanopnp.state().selection ?? '').includes('-3d-')",
        timeout=WRITTEN_WAIT_MS,
    )
    node: str = state(page)["selection"]
    page.wait_for_selector(form("group", "[data-field='quantity']"), timeout=FORM_WAIT_MS)
    page.wait_for_function(
        "(node) => window.__nanopnp.state().groups.some((g) => g.views.some("
        "(v) => v.startsWith('views:revolved') && decodeURIComponent(v).includes(node)))",
        arg=node,
        timeout=FORM_WAIT_MS,
    )
    (view,) = opened_views(page, "views:revolved")
    page.wait_for_function(
        "(id) => (window.__nanopnp.probe(id)?.frames ?? 0) > 0", arg=view, timeout=60_000
    )
    return node, view


def _frames(page: Page, view: str, after: int) -> None:
    page.wait_for_function(
        "([id, n]) => (window.__nanopnp.probe(id)?.frames ?? 0) > n",
        arg=[view, after],
        timeout=WRITTEN_WAIT_MS,
    )


def test_ver112_j_a_revolution_draws_its_parts_turns_by_the_keys_and_is_built_once_through_a_move(
    shown: Shown,
) -> None:
    page = shown.page
    # A second view in the area, so that the revolution can be split off from it and moved.
    select(page, POTENTIAL, "group")
    view_of(page, POTENTIAL, "views:map")
    node, view = _revolved(shown)
    group = node.rpartition("/")[2]
    head, _ = arrays(page, "analysis/revolved", {"group": group})
    before = probe(page, view)
    holder = page.locator(f"[data-view-id='{view}'] .np-revolved")
    holder.press("ArrowRight")
    _frames(page, view, before["frames"])
    turned = probe(page, view)
    execute(page, "workspace:split-right")
    split = len(state(page)["groups"])
    execute(page, "workspace:move-to-next")
    page.wait_for_function(
        "(id) => window.__nanopnp.state().activeView === id", arg=view, timeout=FORM_WAIT_MS
    )
    moved = state(page)
    assert [part["id"] for part in before["parts"]] == [part["id"] for part in head["parts"]]
    assert not np.allclose(turned["camera"]["position"], before["camera"]["position"])
    assert np.allclose(turned["camera"]["focal"], before["camera"]["focal"])
    assert split == 2
    assert moved["mounts"][view] == 1
    assert moved["probes"][view]["contextLost"] == 0
    assert shown.errors == []


def _typed(page: Page, path: str, text: str) -> None:
    box = page.locator(f"{field('group', path)} input")
    box.fill(text)
    box.press("Enter")


def test_ver112_j_a_materials_opacity_is_the_forms_and_an_unmapped_one_grey_unless_coloured(
    shown: Shown,
) -> None:
    # The sodium's concentration maps the fluid alone: the protein is drawn from its own elements.
    page = shown.page
    node, view = _revolved(shown)
    status, _ = write(
        page,
        "set",
        {
            "root": str(shown.root),
            "item": node,
            "tool": "analysis:group",
            "field": "quantity",
            "value": "c_Na+_mol_m3",
        },
    )
    assert status == 200
    page.wait_for_selector(field("group", "materials.protein.colour"), timeout=FORM_WAIT_MS)

    def part(name: str) -> dict[str, Any]:
        found: dict[str, Any] = next(p for p in probe(page, view)["parts"] if p["id"] == name)
        return found

    until(lambda: part("protein")["mapped"] is False, "the protein unmapped")
    grey = part("protein")["colours"]
    _typed(page, "materials.electrolyte.opacity", "0.4")
    until(lambda: part("electrolyte")["opacity"] == pytest.approx(0.4), "the opacity drawn")
    _typed(page, "materials.protein.colour", "#ff0000")
    until(lambda: part("protein")["colours"] == [1, 0, 0], "the colour drawn")
    assert grey == pytest.approx([0xB4 / 255] * 3)
    assert part("electrolyte")["mapped"] is True
    assert part("membrane")["colours"] == pytest.approx([0xB4 / 255] * 3)


# -- (k) ------------------------------------------------------------------------------------------


def _bottom_tabs(page: Page) -> tuple[list[str], str]:
    names = page.locator(BOTTOM_TABS).all_inner_texts()
    chosen = page.locator(f"{BOTTOM_TABS}[aria-selected='true']").inner_text()
    return [name.strip() for name in names], chosen.strip()


def _tab(page: Page, name: str) -> None:
    page.locator(BOTTOM_TABS, has_text=name).click()
    page.wait_for_selector(
        "[data-region='bottom'] .np-PanelView .np-ViewContent :is(table, p)",
        timeout=FORM_WAIT_MS,
    )


def _settled(page: Page, count: int, chosen: str) -> tuple[list[str], str]:
    # The tabs are read once the panel holds ``count`` and has chosen ``chosen``: the choice
    # follows the tabs' list by a render, and the panel's content may be the last tab's.
    page.wait_for_function(
        """([tabs, count, chosen]) => document.querySelectorAll(tabs).length === count
        && document.querySelector(`${tabs}[aria-selected='true']`)?.innerText.trim() === chosen""",
        arg=[BOTTOM_TABS, count, chosen],
        timeout=FORM_WAIT_MS,
    )
    return _bottom_tabs(page)


def test_ver112_k_the_tables_are_bottom_tabs_in_analysis_alone_and_another_suite_opens_queue(
    shown: Shown,
) -> None:
    page = shown.page
    execute(page, "app:show-queue")
    _tab(page, "Cut values")
    analysis = _settled(page, 8, "Cut values")
    execute(page, "app:suite-study")
    study = _settled(page, 5, "Queue")
    execute(page, "app:suite-analysis")
    again = _settled(page, 8, "Cut values")
    assert analysis == (
        [
            "Queue",
            "Log",
            "Problems",
            "Changed values",
            "Probes",
            "Quantities",
            "Cut values",
            "Console",
        ],
        "Cut values",
    )
    assert study == (["Queue", "Log", "Problems", "Changed values", "Console"], "Queue")
    assert again[1] == "Cut values"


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
    box = page.locator(f"{field('marks', 'z_nm')} input")
    box.fill("-2")
    box.press("Enter")
    page.wait_for_function(
        "(id) => (window.__nanopnp.probe(id)?.probes ?? [])[0]?.z_nm === -2",
        arg=view,
        timeout=WRITTEN_WAIT_MS,
    )
    table = _probes_read(page)
    until(lambda: bottom_rows(page) == [table["rows"][0]], "the moved probe's row")
    fields = shown.fields()
    held = probe_quantities(fields)
    (values,) = table["values"]
    located = fields.locate(np.array([placed.r_nm]), np.array([-2.0]))
    assert values[1:3] == [placed.r_nm, -2.0]
    assert placed_row != bottom_rows(page)[0]
    for at, key in enumerate(held, start=3):
        expected = float(located.read(key)[0]) * scenes.display_of(key)[1]
        assert values[at] == pytest.approx(expected, rel=RELATIVE), key


PROBE_ROW = "[data-region='bottom'] .np-PanelView tr[data-key='probe/p1']"


def _probe_box(page: Page, path: str) -> Locator:
    return page.locator(f"{PROBE_ROW} input[data-field='{path}']")


def _probe_in_file(shown: Shown) -> tuple[float, float] | None:
    results = read_results(shown.root)
    return None if results is None else (results.probes[0].r_nm, results.probes[0].z_nm)


def _probes_tab_with_one(shown: Shown) -> None:
    page = shown.page
    status, _ = write(page, "probe", {"root": str(shown.root), "r_nm": 0.5, "z_nm": 1.0})
    assert status == 200
    execute(page, "app:show-queue")
    _tab(page, "Probes")
    _probe_box(page, "r_nm").wait_for(timeout=FORM_WAIT_MS)


def test_ver112_k_a_probes_r_and_z_typed_in_its_row_are_its_marks_and_its_forms(
    shown: Shown,
) -> None:
    # A box that writes nothing, or writes its text to the other field, leaves the probe where the
    # map and its form still show it.
    page = shown.page
    _probes_tab_with_one(shown)
    r = _probe_box(page, "r_nm")
    r.fill("0.25")
    r.press("Enter")
    until(lambda: _probe_in_file(shown) == (0.25, 1.0), "the r typed and entered")
    z = _probe_box(page, "z_nm")
    z.fill("-2")
    z.press("Tab")
    until(lambda: _probe_in_file(shown) == (0.25, -2.0), "the z typed and left")
    marks = read(page, "analysis/marks", {"group": "potential"})
    select(page, "analysis/marks:probe/p1", "marks")
    texts = [
        page.locator(f"{field('marks', path)} input").input_value() for path in ("r_nm", "z_nm")
    ]
    assert [(each["r_nm"], each["z_nm"]) for each in marks["probes"]] == [(0.25, -2.0)]
    assert [float(text.replace("\N{MINUS SIGN}", "-")) for text in texts] == [0.25, -2.0]


def test_ver112_k_a_probes_text_refused_is_said_by_its_box_and_escape_gives_back_the_read(
    shown: Shown,
) -> None:
    page = shown.page
    _probes_tab_with_one(shown)
    before = shown.file.read_bytes()
    r = _probe_box(page, "r_nm")
    read_text = r.input_value()
    r.fill("abc")
    r.press("Enter")
    page.wait_for_selector(f"{PROBE_ROW} input[data-field='r_nm'][aria-invalid='true']")
    described = page.evaluate(
        """(selector) => (document.querySelector(selector).getAttribute('aria-describedby') ?? '')
          .split(' ').map((id) => document.getElementById(id)?.textContent ?? '').join(' ')""",
        f"{PROBE_ROW} input[data-field='r_nm']",
    )
    readout = page.locator("[data-region='bottom'] .np-PanelView .np-views-readout").inner_text()
    r.press("Escape")
    after = (r.input_value(), r.get_attribute("aria-invalid"))
    assert "A probe's r is a finite number in nm, not abc." in described
    assert "A probe's r is a finite number in nm, not abc." in readout
    assert after == (read_text, None)
    assert shown.file.read_bytes() == before


def test_ver112_k_quantities_and_cut_values_show_the_shown_runs_numbers_as_the_library_reads_them(
    shown: Shown,
) -> None:
    page = shown.page
    execute(page, "app:show-queue")
    _tab(page, "Quantities")
    quantities = read(page, "analysis/quantities")
    until(lambda: bottom_rows(page) == quantities["rows"], "the quantities' rows")
    _tab(page, "Cut values")
    cuts = read(page, "analysis/cuts")
    until(lambda: len(bottom_rows(page)) == len(cuts["rows"]), "the cut values' rows")
    shown_cuts = bottom_rows(page)
    run = shown.shown_run()
    record = held_record(run)
    assert record is not None
    order = read_results(shown.root).quantities  # type: ignore[union-attr]
    expected = [
        [each["quantity"], each["value"], each["unit"]]
        for key in order
        if key in record.quantities
        for each in qoi_rows({key: record.quantities[key]})
    ]
    fields = shown.fields(run)
    held = probe_quantities(fields)
    marks = read_results(shown.root).cuts  # type: ignore[union-attr]
    assert quantities["rows"] == expected
    assert shown_cuts == cuts["rows"]
    for k, (cut, key) in enumerate((cut, key) for cut in marks for key in held):
        low, high = cut_extremes(fields, key, cut.axis, cut.at_nm)
        assert low is not None and high is not None
        factor = scenes.display_of(key)[1]
        assert cuts["values"][k][1:5] == pytest.approx(
            [low[1] * factor, low[0], high[1] * factor, high[0]], rel=RELATIVE
        )


# -- (l) ------------------------------------------------------------------------------------------


GRAPH_POINTS = """(id) => {
  const panel = [...document.querySelectorAll('[data-view-id]')]
    .find((node) => node.dataset.viewId === id);
  const graph = panel?.querySelector('.js-plotly-plot');
  const layout = graph?._fullLayout;
  if (!layout || !graph.data) return undefined;
  const box = graph.getBoundingClientRect();
  return graph.data.map((trace) => trace.x.map((x, k) => {
    const xa = layout[(trace.xaxis || 'x').replace('x', 'xaxis')];
    const ya = layout[(trace.yaxis || 'y').replace('y', 'yaxis')];
    return [box.left + xa._offset + xa.d2p(x), box.top + ya._offset + ya.d2p(trace.y[k])];
  }));
}"""
"""Each trace's points of a plot view, in the page's pixels, as Plotly has laid them out."""


MEASURED_TRACE = """(id) => {
  const panel = [...document.querySelectorAll('[data-view-id]')]
    .find((node) => node.dataset.viewId === id);
  const graph = panel?.querySelector('.js-plotly-plot');
  return (graph?.data ?? []).some((trace) => trace.mode === 'markers' && trace.error_y?.visible);
}"""


def test_a_section_plot_and_a_measured_file_sent_from_this_computer_show_with_error_bars(
    shown: Shown,
) -> None:
    # A thin smoke test of WP8.24's plots: their values are the side test's (VER-114 (k)).
    page = shown.page
    status, answer = write(
        page, "act", {"root": str(shown.root), "node": "analysis/data:shown", "action": "section"}
    )
    assert status == 200 and isinstance(answer, dict)
    item = str(answer["select"])
    # The current through the sections is the side test's: drawn here, it left the shared server
    # a problem that the next test counted, for a cause not yet found.
    select(page, item, "group")
    sections = view_of(page, item, "views:plot")
    page.wait_for_function(
        "(id) => window.__nanopnp.probe(id)?.series === 1", arg=sections, timeout=WRITTEN_WAIT_MS
    )
    status, _ = write(
        page,
        "set",
        {
            "root": str(shown.root),
            "item": AGAINST_BIAS,
            "tool": "analysis:group",
            "field": "measured.error_column",
            "value": "err",
        },
    )
    assert status == 200
    select(page, AGAINST_BIAS, "group")
    plot = view_of(page, AGAINST_BIAS, "views:plot")
    sent = b"bias,current,err\n-50,-30,3\n0,1,1\n50,35,2\n"
    page.locator(field("group", "measured.file") + " [data-file-input]").set_input_files(
        files=[{"name": "measured.csv", "mimeType": "text/csv", "buffer": sent}]
    )

    def added() -> bool:
        found = read_results(shown.root)
        return found is not None and any(n.kind == "dataset" for n in found.data)

    until(added, "the measured file added", WRITTEN_WAIT_MS)
    assert (shown.root / "inputs" / "measured.csv").read_bytes() == sent
    page.wait_for_function(MEASURED_TRACE, arg=plot, timeout=WRITTEN_WAIT_MS)
    page.locator(f"[data-view-id='{plot}']", has_text="RMSE").wait_for(timeout=WRITTEN_WAIT_MS)
    assert not shown.errors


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


def test_ver115_m_copy_python_copies_the_reads_script_and_open_in_marimo_opens_its_address(
    shown: Shown,
) -> None:
    page = shown.page
    page.context.grant_permissions(["clipboard-read", "clipboard-write"])
    page.evaluate("() => navigator.clipboard.writeText('')")
    select(page, AXIAL, "group")
    page.locator(form("group", "button"), has_text="Copy Python").click()
    # A function waited for that returns a promise is met at once: the clipboard is polled.
    clipboard = "() => navigator.clipboard.readText()"
    until(lambda: page.evaluate(clipboard) != "", "the script on the clipboard")
    copied: str = page.evaluate(clipboard)
    assert copied == read(page, "analysis/python", {"group": "axial"})["script"]

    with page.context.expect_page(timeout=WRITTEN_WAIT_MS) as opened:
        page.locator(form("group", "button"), has_text="Open in Marimo").click()
    tab = opened.value
    # The notebook's own server, on the loopback beside the workbench, at the named file.
    tab.wait_for_url(re.compile(r"^http://127\.0\.0\.1:\d+/\?file=axial\.py"), timeout=60_000)
    assert urlsplit(tab.url).port != urlsplit(shown.page.url).port
    assert (shown.root / NOTEBOOKS_FOLDER / "axial.py").is_file()
    tab.close()
    assert not shown.errors


def test_ver115_m_a_plots_strip_offers_its_python_as_icons_and_its_form_with_their_words(
    shown: Shown,
) -> None:
    # The author's answer on the digest's card copy-python (WB-122): icons alone in the plot's
    # own strip, a map's and a line's, and the form's buttons keep their words beside the icons.
    page = shown.page
    page.context.grant_permissions(["clipboard-read", "clipboard-write"])
    for node, group, kind in (
        (POTENTIAL, "potential", "views:map"),
        (AXIAL, "axial", "views:plot"),
    ):
        select(page, node, "group")
        for action, symbol, word in (
            ("copy-python", "python", "Copy Python"),
            ("open-notebook", "notebook", "Open in Marimo"),
        ):
            button = page.locator(form("group", f"button[data-action='{action}']"))
            expect(button).to_contain_text(word)
            expect(button.locator(f"[data-icon='{symbol}'] svg")).to_have_count(1)
        strip = page.locator(f"[data-view-id='{view_of(page, node, kind)}'] [role='toolbar']")
        copy = strip.get_by_role("button", name="Copy Python", exact=True)
        expect(copy).to_have_attribute("data-tool", "copy-python", timeout=WRITTEN_WAIT_MS)
        expect(copy.locator("svg")).to_have_count(1)
        expect(copy).to_have_text("")
        expect(strip.get_by_role("button", name="Open in Marimo", exact=True)).to_have_count(1)
        page.evaluate("() => navigator.clipboard.writeText('')")
        copy.click()
        until(lambda: page.evaluate(CLIPBOARD) != "", "the script on the clipboard")
        assert page.evaluate(CLIPBOARD) == read(page, "analysis/python", {"group": group})["script"]
    assert not shown.errors


def _graph_points(page: Page, view: str) -> list[list[tuple[float, float]]]:
    found: list[list[tuple[float, float]]] = page.evaluate(GRAPH_POINTS, view)
    return found


def test_ver112_l_a_point_clicked_against_the_bias_shows_its_run_and_follow_newest_sets_it_back(
    shown: Shown,
) -> None:
    # The sweep's first point is the run at -50 mV, not the newest: only a click that reached the
    # server shows it.
    page = shown.page
    select(page, POTENTIAL, "group")
    potential = view_of(page, POTENTIAL, "views:map")
    select(page, AGAINST_BIAS, "group")
    plot = view_of(page, AGAINST_BIAS, "views:plot")
    scene = read(page, "analysis/global", {"group": "current-bias"})
    series = scene["series"]
    picks = scene["picks"]
    joined = next(k for k, each in enumerate(series) if each["id"] in picks)
    run = picks[series[joined]["id"]][0]
    newest = shown.written_run()
    revision = state(page)["revs"][potential]
    stands(page, GRAPH_POINTS, plot, WRITTEN_WAIT_MS)
    x, y = _graph_points(page, plot)[joined][0]
    page.mouse.click(x, y)
    until(lambda: shown.written_run() == run, "the point's run shown")
    drawn(page, potential, revision + 1)
    suite = state(page)["suite"]
    page.locator(row(SHOWN), has_text="\N{MINUS SIGN}50 mV").wait_for(timeout=WRITTEN_WAIT_MS)
    page.locator(f"[data-node-menu='{SHOWN}']").click()
    page.get_by_role("menuitem", name="Follow newest").click()
    until(lambda: shown.written_run() is None, "the newest followed")
    assert newest is None
    assert run != shown.project().results.runs_of("shown")[0].relative_to(shown.root).as_posix()
    assert suite == "analysis"


def test_ver112_l_a_point_entered_says_the_run_it_shows_and_the_chart_says_enter_picks(
    shown: Shown,
) -> None:
    # A pick that changes the shown run unsaid leaves a keyboard user unaware the click did
    # anything; a chart whose description leaves out Enter hides that the keys pick at all.
    page = shown.page
    select(page, AGAINST_BIAS, "group")
    plot = view_of(page, AGAINST_BIAS, "views:plot")
    scene = read(page, "analysis/global", {"group": "current-bias"})
    picks = scene["picks"]
    joined = next(k for k, each in enumerate(scene["series"]) if each["id"] in picks)
    run = picks[scene["series"][joined]["id"]][0]
    chart = page.locator(f"[data-view-id='{plot}'] .np-views-chart")
    chart.focus()
    page.keyboard.press("ArrowRight")
    for _ in range(joined):
        page.keyboard.press("ArrowDown")
    page.keyboard.press("Enter")
    until(lambda: shown.written_run() == run, "the entered point's run shown")
    readout = f"[data-view-id='{plot}'] .np-views-readout"
    page.wait_for_function(
        "(selector) => document.querySelector(selector)?.textContent.startsWith('Shown run: ')",
        arg=readout,
        timeout=WRITTEN_WAIT_MS,
    )
    said = page.locator(readout).inner_text()
    described = page.evaluate(
        """(id) => document.getElementById(id)?.textContent ?? ''""",
        chart.get_attribute("aria-describedby") or "",
    )
    title = chart.get_attribute("title") or ""
    assert said.startswith("Shown run: ") and "\N{MINUS SIGN}50 mV" in said
    assert described == "Enter picks the point chosen, as a click does."
    assert title.endswith("Enter picks the point chosen, as a click does.")


def test_ver112_l_a_run_chosen_in_a_maps_strip_draws_that_run_and_the_form_names_it(
    shown: Shown,
) -> None:
    page = shown.page
    select(page, POTENTIAL, "group")
    view = view_of(page, POTENTIAL, "views:map")
    chooser = page.locator(f"[data-view-id='{view}'] select[data-chooser='data']")
    expect(page.locator(f"[data-view-id='{view}'] select[data-places]")).to_be_visible()
    lefts = page.locator(f"[data-view-id='{view}'] .np-views-chooser").evaluate_all(
        "(rows) => rows.map((row) => Math.round(row.getBoundingClientRect().left))"
    )
    assert len(lefts) == 2 and lefts[0] == lefts[1]  # *Data* and, on its own row, *Zoom to*
    choices = chooser.evaluate("(e) => [...e.options].map((o) => o.value)")
    chosen = next(value for value in choices if value.startswith("run/") and "-" in value[4:])
    folder = shown.root / chosen.removeprefix("run/")
    revision = state(page)["revs"][view]
    chooser.select_option(chosen)
    drawn(page, view, revision + 1)
    results = read_results(shown.root)
    assert results is not None
    (group,) = [g for g in results.plot_groups if g.id == "potential"]
    entry = next(node for node in results.data if node.id == group.data)
    pane = read(page, "analysis/pane", {"item": POTENTIAL, "tool": "analysis:group"})
    data = next(f for each in pane["sections"] for f in each["fields"] if f["id"] == "data")
    label = next(c["label"] for c in data["choices"] if c["value"] == data["value"])
    page.wait_for_function(
        "([selector, label]) => document.querySelector(selector)?.textContent === `${label}\u25be`",
        arg=[f"{field('group', 'data')} button.np-SelectButton", label],
        timeout=FORM_WAIT_MS,
    )
    # The strip is drawn by a read of its own, which may end after the form's.
    expect(chooser.locator("option:checked")).to_have_text(label)
    _, served_arrays = arrays(page, "analysis/map", {"group": "potential"})
    coloured = measure(page, view, "values")["field"]["values"]
    factor = scenes.display_of("potential")[1]
    expected = (
        np.asarray(field_values(shown.fields(folder), "potential")[2], dtype=np.float64) * factor
    )
    assert isinstance(entry, RunNode) and entry.run == chosen.removeprefix("run/")
    assert data["value"] == group.data
    assert np.array_equal(np.asarray(coloured, dtype=np.float32), served_arrays["field.values"])
    assert np.array_equal(
        served_arrays["field.values"], expected.astype(np.float32), equal_nan=True
    )


# -- (m) ------------------------------------------------------------------------------------------


def test_ver112_m_the_runs_node_carries_its_deviations_and_its_form_heads_with_one_line_of_them(
    shown: Shown,
) -> None:
    page = shown.page
    listed = AnalysisModel(shown.project()).deviations(shown.shown_run())
    count = len(listed)
    mark = page.locator(f"{row(SHOWN)} [data-mark='warning']")
    word = mark.get_attribute("title")
    marked = mark.inner_text()
    select(page, SHOWN, "data")
    note = page.locator(form("data", "[data-note]")).first
    head = note.get_attribute("data-note")
    title = note.locator(".np-FormNoteTitle").inner_text()
    folded = note.locator("li").count()
    note.get_by_role("button", name="Show list").click()
    page.wait_for_selector(form("data", "[data-note='deviations'] li"), timeout=WRITTEN_WAIT_MS)
    items = page.locator(form("data", "[data-note='deviations'] li")).all_inner_texts()
    page.locator(form("data", "[data-note='deviations']")).get_by_role(
        "button", name="Hide list"
    ).click()
    page.wait_for_selector(
        form("data", "[data-note='deviations'] li"), state="detached", timeout=WRITTEN_WAIT_MS
    )
    assert count > 1
    assert word == f"{count} deviations from the validated model"
    assert str(count) in marked
    assert head == "deviations"
    assert title.endswith(f"{count} changed settings")
    assert folded == 0
    assert len(items) == count
