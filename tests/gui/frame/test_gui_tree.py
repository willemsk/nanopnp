"""VER-120: the project tree and the project map show the project by study and open its parts."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING, Any, NamedTuple

import pytest
from playwright.sync_api import expect

from nanopnp.gui.web.states import SHARED
from tests.gui.gui_physics import served
from tests.gui.gui_server import post, reset, until
from tests.gui.gui_states import tool_row, unfold
from tests.gui.gui_views import READY, READY_WAIT_MS, execute, opened, read

if TYPE_CHECKING:
    from playwright.sync_api import Page

    from tests.gui.gui_server import Servers

WAIT_MS = 30_000
RAIL = '[data-region="rail"]'
TREE = f"{RAIL} [data-project-tree]"
STUDIES = f"{TREE} .np-StudyRow"
OPEN_STUDIES = f'{TREE} [role="row"][aria-expanded="true"]:has(.np-StudyRow)'
SELECTED = f'{TREE} [role="row"][aria-selected="true"]'
TUBE = "charged-tube"
MODELS = ("molecular", "continuum", "physics")
CHARGE_MAP = "meso:charge"
OVERVIEW = "study:overview"
MAP = "[data-view-id='study:map']"
"""The project map's view, which names no study."""
WALKED = [
    ("charged-tube", 0),
    ("uncharged", 0),
    ("refused", 0),
    (SHARED, 0),
    (SHARED, 1),
    (SHARED, 2),
]
"""Each study of each state the walk unfolds, by its place in the project's order."""


class Place(NamedTuple):
    """Where the tab stands: its suite, its selected item and the tool the row pressed named."""

    suite: str
    item: str | None
    tool: str | None


def _place(page: Page) -> Place:
    found: dict[str, Any] = page.evaluate("() => window.__nanopnp.state()")
    return Place(found["suite"], found["selection"], found["tool"])


def _stands(page: Page, wanted: Place, what: str) -> None:
    until(lambda: _place(page) == wanted, f"{what}: {wanted}, not {_place(page)}")


def _back(page: Page) -> None:
    page.keyboard.press("Alt+ArrowLeft")


def _rows(page: Page) -> list[str]:
    # The rows under the open study in the tree's order: an item, `<item>#<tool>` or `results`.
    found: list[str] = page.locator(f"{TREE} [role=row] .np-Row").evaluate_all(
        "(rows) => rows.map((row) => row.dataset.toolRow ?? row.dataset.item ??"
        " (row.dataset.results === undefined ? null : 'results')).filter((row) => row !== null)"
    )
    return found


def _press(page: Page, row: str) -> None:
    if row == "results":
        page.locator(f"{TREE} [data-results]").click()
    elif "#" in row:
        page.locator(tool_row(row)).click()
        # *Charge map* asks before it pairs the study's two models.
        if row.endswith(f"#{CHARGE_MAP}"):
            asked = page.get_by_role("alertdialog")
            until(
                lambda: asked.count() > 0 or _place(page).tool == CHARGE_MAP, "the charge map shown"
            )
            if asked.count() > 0:
                asked.get_by_role("button", name="Pair the models").click()
    else:
        page.locator(f"{TREE} [data-item='{row}'] .np-RowLabel").click()


@pytest.mark.parametrize(("name", "at"), WALKED)
def test_ver120_i_each_row_shows_its_suite_and_tool_and_back_walks_them_all(
    servers: Servers, page: Page, name: str, at: int
) -> None:
    found = served(servers, name)
    reset(found)
    page, errors, _ = opened(page, found)
    expect(page.locator(STUDIES).first).to_be_visible(timeout=WAIT_MS)
    study = read(page, "frame/tree")["studies"][at]
    item = f"study/{study['name']}"
    if page.evaluate("() => window.__nanopnp.state().study") != study["name"]:
        page.locator(f"{TREE} [data-item='{item}'] .np-Chevron").click()
    expect(page.locator(f"{TREE} [data-results='{study['name']}']")).to_be_visible(timeout=WAIT_MS)
    expect(page.locator(OPEN_STUDIES)).to_have_count(1)

    listed = _rows(page)
    others = {f"study/{each['name']}" for each in read(page, "frame/tree")["studies"]} - {item}
    rows = [row for row in listed if row not in others]
    named = [f"{kind}/{study['models'][kind]['name']}" for kind in MODELS]
    assert [row for row in rows if "#" not in row] == [item, *named, "results"]
    # Meso's tools stand before Continuum's under the continuum model, and the study's own last.
    assert [row.split("#")[1].split(":")[0] for row in rows if row.startswith(f"{named[1]}#")] == [
        "meso",
        "meso",
        "continuum",
        "continuum",
        "continuum",
        "meso",
    ]
    assert rows[-5:-1] == [
        f"{named[1]}#{CHARGE_MAP}",
        *(f"{item}#study:{tool}" for tool in ("setup", "sweep", "runs")),
    ]

    # Each model's own row is pressed again last, once another of its tools was shown.
    rows = [row for row in rows if row != "results"]
    shown: dict[str, str] = {}
    walked: list[Place] = []
    for row in [*rows, *named]:
        of, _, tool = row.partition("#")
        first = next(each.split("#")[1] for each in rows if each.startswith(f"{of}#"))
        wanted = tool or (OVERVIEW if of == item else shown.get(of, first))
        _press(page, row)
        place = Place(wanted.split(":")[0], of, wanted)
        _stands(page, place, row)
        expect(
            page.locator(f"[data-region='properties'] [data-tool='{wanted}']").first
        ).to_be_visible(timeout=WAIT_MS)
        if wanted != CHARGE_MAP:
            shown[of] = wanted
        if not walked or walked[-1] != place:
            walked.append(place)
    for place in reversed(walked[:-1]):
        _back(page)
        _stands(page, place, "Back")
    expect(page.locator(OPEN_STUDIES)).to_have_count(1)
    assert errors == []


def test_ver120_i_back_returns_from_the_library_from_analysis_and_after_a_reload(
    servers: Servers, page: Page
) -> None:
    found = served(servers, SHARED)
    reset(found)
    page, errors, _ = opened(page, found)
    page.locator(f"{TREE} [data-item='study/third'] .np-RowLabel").click()
    row = "physics/nacl-fork#physics:conditions"
    page.locator(tool_row(row)).click()
    place = Place("physics", "physics/nacl-fork", "physics:conditions")
    _stands(page, place, "the row pressed")
    for suite, tree in (("library", "library"), ("analysis", "analysis")):
        page.locator(f"[data-region='suites'] [data-suite='{suite}']").click()
        expect(page.locator(f"{RAIL} [data-suite-tree='{tree}']")).to_be_visible(timeout=WAIT_MS)
        page.locator(f"{RAIL} [data-node]").first.click()
        _back(page)
        if _place(page).suite == suite:
            _back(page)
        _stands(page, place, f"Back from {suite}")
    page.locator(f"{TREE} [data-results='third']").click()
    until(lambda: _place(page).suite == "analysis", "Results shows Analysis")
    _back(page)
    _stands(page, place, "Back from Results")
    page.reload()
    page.wait_for_function(READY, timeout=READY_WAIT_MS)
    _stands(page, place, "the reload")
    assert page.evaluate("() => window.__nanopnp.state().study") == "third"
    expect(page.locator(SELECTED).locator("[data-tool-row]")).to_have_attribute(
        "data-tool-row", row
    )
    # The trail is the tab's too: the study's Overview was the place before the row.
    _back(page)
    _stands(page, Place("study", "study/third", OVERVIEW), "Back after the reload")
    assert errors == []


@pytest.mark.parametrize("name", ["refused", SHARED])
def test_ver120_i_models_carry_their_marks_and_the_filter_keeps_what_is_changed(
    servers: Servers, page: Page, name: str
) -> None:
    found = served(servers, name)
    reset(found)
    page, errors, _ = opened(page, found)
    items = read(page, "frame/project")["items"]
    marked = {
        mark: {
            f"{kind}/{each['name']}" for kind, held in items.items() for each in held if each[mark]
        }
        for mark in ("changed", "refused")
    }
    studies = read(page, "frame/tree")["studies"]
    for study in studies:
        item = f"study/{study['name']}"
        if page.evaluate("() => window.__nanopnp.state().study") != study["name"]:
            page.locator(f"{TREE} [data-item='{item}'] .np-Chevron").click()
        named = {f"{kind}/{study['models'][kind]['name']}" for kind in study["models"]}
        for each in (item, *named):
            row = page.locator(f"{TREE} [data-item='{each}']")
            expect(row.locator(".np-Mark")).to_have_count(int(each in marked["changed"]))
            expect(row.locator(".np-Refused")).to_have_count(int(each in marked["refused"]))
    execute(page, "app:changed-only")
    kept = [
        study
        for study in studies
        if f"study/{study['name']}" in marked["changed"]
        or any(model["item"] in marked["changed"] for model in study["models"].values())
    ]
    expect(page.locator(STUDIES)).to_have_count(len(kept))
    for study in kept:
        item = f"study/{study['name']}"
        if page.evaluate("() => window.__nanopnp.state().study") != study["name"]:
            page.locator(f"{TREE} [data-item='{item}'] .np-Chevron").click()
        expect(page.locator(f"{TREE} [data-results='{study['name']}']")).to_be_visible()
        rows = page.locator(f"{TREE} [data-item]:not(.np-StudyRow)").evaluate_all(
            "(rows) => rows.map((row) => row.dataset.item)"
        )
        named = {model["item"] for model in study["models"].values()}
        assert set(rows) == named & marked["changed"], study["name"]
    assert errors == []


def test_ver120_i_a_model_in_no_study_stands_at_the_foot_while_it_is_selected(
    servers: Servers, page: Page
) -> None:
    found = served(servers, SHARED)
    reset(found)
    page, errors, _ = opened(page, found)
    foot = page.locator(f"{TREE} [data-item='physics/spare']")
    expect(page.locator(STUDIES).first).to_be_visible(timeout=WAIT_MS)
    expect(foot).to_have_count(0)
    # The foot's line counts the unused models and shows them in the Library.
    line = page.locator(f"{RAIL} .np-RailFoot button")
    expect(line).to_have_attribute("data-unused", str(read(page, "frame/tree")["unused"]))
    line.click()
    expect(page.locator('tr[data-key="project/physics/spare"]')).to_be_visible(timeout=WAIT_MS)
    page.locator('tr[data-key="project/physics/spare"]').click()
    page.get_by_role("button", name="Open in Physics").click()
    expect(foot).to_be_visible(timeout=WAIT_MS)
    row = "physics/spare#physics:conditions"
    page.locator(tool_row(row)).click()
    _stands(page, Place("physics", "physics/spare", "physics:conditions"), "the foot's row")
    page.locator(f"{TREE} [data-item='study/second'] .np-RowLabel").click()
    expect(foot).to_have_count(0)
    _back(page)
    expect(foot).to_be_visible(timeout=WAIT_MS)
    _stands(page, Place("physics", "physics/spare", "physics:conditions"), "Back to the foot's")
    assert errors == []


# -- (j) the project map ---------------------------------------------------------------------


def _map_in_front(page: Page) -> None:
    until(
        lambda: page.evaluate("() => window.__nanopnp.state().activeView") == "study:map",
        "the project map in front",
    )
    assert _place(page).suite == "study"
    expect(page.locator(f"{MAP} [data-cell]").first).to_be_visible(timeout=WAIT_MS)


def _settled(page: Page) -> None:
    # The layout is saved a moment after it changes, and counts as pending until it is.
    page.wait_for_function("() => window.__nanopnp.state().pending === 0", timeout=WAIT_MS)


def test_ver120_j_a_new_tab_and_the_root_row_show_the_map_and_a_reload_keeps_what_was_shown(
    servers: Servers, page: Page
) -> None:
    found = served(servers, SHARED)
    reset(found)
    page, errors, _ = opened(page, found)
    _map_in_front(page)
    row = "physics/nacl-fork#physics:conditions"
    page.locator(f"{TREE} [data-item='study/third'] .np-Chevron").click()
    page.locator(tool_row(row)).click()
    place = Place("physics", "physics/nacl-fork", "physics:conditions")
    _stands(page, place, "the row pressed")
    _settled(page)
    page.reload()
    page.wait_for_function(READY, timeout=READY_WAIT_MS)
    _stands(page, place, "the reload")

    # The project's file holds Physics as the suite shown; a new tab opens on the map all the same.
    assert read(page, "frame/workspace")["suite"] == "physics"
    other, more, _ = opened(page.context.new_page(), found)
    _map_in_front(other)
    unfolded = other.evaluate("() => window.__nanopnp.state().study")
    assert _place(other).item == f"study/{unfolded}", "the study unfolded is the one selected"
    other.close()

    page.locator(f"{TREE} [data-root] .np-RowLabel").click()
    _map_in_front(page)
    # Closed, it is opened again.
    execute(page, "workspace:close-view")
    expect(page.locator(MAP)).to_have_count(0)
    page.locator(f"{TREE} [data-root] .np-RowLabel").click()
    _map_in_front(page)
    assert errors + more == []


def _drawn_cells(page: Page, view: str = MAP) -> dict[str, dict[str, Any]]:
    found: list[dict[str, Any]] = page.locator(f"{view} [data-cell]").evaluate_all(
        """(cells) => cells.map((cell) => ({
          id: cell.dataset.cell,
          title: cell.querySelector(".np-study-celltitle").textContent,
          line: cell.querySelector(".np-study-line")?.textContent ?? "",
          link: cell.dataset.link === "" ? null : Number(cell.dataset.link),
          state: cell.querySelector("[data-main] .np-study-state")?.dataset.state ?? "none",
          tools: [...cell.querySelectorAll("[data-tool]")].map((tool) => [
            tool.dataset.tool,
            tool.querySelector(".np-study-state")?.dataset.state ?? "none",
          ]),
          left: Math.round(cell.getBoundingClientRect().left),
          right: Math.round(cell.getBoundingClientRect().right),
        }))"""
    )
    return {each["id"]: each for each in found}


def test_ver120_j_each_cell_shows_its_read_and_lights_what_a_change_of_it_reaches(
    servers: Servers, page: Page
) -> None:
    found = served(servers, SHARED)
    reset(found)
    page, errors, _ = opened(page, found)
    _map_in_front(page)
    scene = read(page, "study/map")
    cells = _drawn_cells(page)
    assert set(cells) == {cell["id"] for cell in scene["cells"]}
    for cell in scene["cells"]:
        drawn = cells[cell["id"]]
        assert [drawn[key] for key in ("title", "line", "link", "state")] == [
            cell[key] for key in ("title", "line", "link", "state")
        ], cell["id"]
        # A study's own cell opens its first tool by its title.
        tools = cell["tools"] if cell["change"] else cell["tools"][1:]
        assert drawn["tools"] == [[t["tool"], t["state"]] for t in tools if t["tool"]]
    heads = page.locator(f"{MAP} .np-study-colhead").evaluate_all(
        "(heads) => heads.map((e) => [e.dataset.study, e.querySelector('.np-study-headline')"
        ".textContent])"
    )
    assert heads == [[c["study"], c["headline"] or ""] for c in scene["columns"]]
    marks = read(page, "frame/marks")["studies"]
    assert {study: text or None for study, text in heads} == {
        study: mark["headline"] for study, mark in marks.items()
    }
    # The model neighbours share stands over both their columns.
    span, first, last = (
        cells[id_] for id_ in ("physics@charged-tube", "runs@charged-tube", "runs@second")
    )
    assert (span["left"], span["right"]) == (first["left"], last["right"])

    lit = page.locator(f"{MAP} [data-lit]")
    for cell in scene["cells"]:
        main = page.locator(f"{MAP} [data-cell='{cell['id']}'] [data-main]")
        for point in (main.hover, main.focus):
            point()
            assert set(lit.evaluate_all("(all) => all.map((e) => e.dataset.cell)")) == set(
                cell["downstream"]
            ), cell["id"]
        page.mouse.move(0, 0)

    page.locator(f"{MAP} [data-cell='physics@third'] [data-tool='physics:conditions']").click()
    _stands(page, Place("physics", "physics/nacl-fork", "physics:conditions"), "the cell's tool")
    page.locator(f"{TREE} [data-root] .np-RowLabel").click()
    page.locator(f"{MAP} [data-cell='charge@{TUBE}'] [data-main]").click()
    _stands(page, Place("meso", f"continuum/{TUBE}", CHARGE_MAP), "the charge map's cell")
    page.locator(f"{TREE} [data-root] .np-RowLabel").click()
    page.locator(f"{MAP} [data-cell='setup@second'] [data-tool='study:sweep']").click()
    _stands(page, Place("study", "study/second", "study:sweep"), "a study's tool")
    assert errors == []


def test_ver120_j_eight_studies_scroll_sideways_with_the_stages_pinned_and_the_open_one_in_view(
    servers: Servers, page: Page
) -> None:
    found = served(servers, SHARED)
    reset(found)
    for count in range(5):
        post(
            found,
            "frame",
            "clone-study",
            {"study": "third", "name": f"study-{count}", "root": str(found.root)},
        )
    page.set_viewport_size({"width": 1280, "height": 800})
    page, errors, _ = opened(page, found)
    _map_in_front(page)
    studies = [each["name"] for each in read(page, "frame/tree")["studies"]]
    assert len(studies) == 8
    expect(page.locator(f"{MAP} .np-study-colhead")).to_have_count(8)

    def placed() -> dict[str, Any]:
        value: dict[str, Any] = page.locator(f"{MAP} .np-study-map").evaluate(
            """(map) => {
              const box = (each) => each.getBoundingClientRect();
              const names = [...map.querySelectorAll(".np-study-stage")].map(box);
              const open = map.querySelector(".np-study-colhead[data-open]");
              return {
                scrolls: map.scrollWidth > map.clientWidth,
                scrolled: map.scrollLeft,
                edge: Math.max(...names.map((each) => Math.abs(each.left - box(map).left))),
                open: open?.dataset.study ?? null,
                inView: open !== null
                  && box(open).left >= Math.max(...names.map((each) => each.right)) - 1
                  && box(open).right <= box(map).left + map.clientWidth + 1,
              };
            }"""
        )
        return value

    start = placed()
    assert (start["scrolls"], start["scrolled"], start["edge"]) == (True, 0, 0)
    for study in (studies[-1], studies[0], studies[4]):
        page.locator(f"{TREE} [data-item='study/{study}'] .np-Chevron").click()
        until(
            lambda study=study: (placed()["open"], placed()["inView"]) == (study, True),  # type: ignore[misc]
            f"{study}'s column in view",
        )
        assert placed()["edge"] <= 1, "the stages' names at the left edge"
    assert placed()["scrolled"] > 0
    assert errors == []


def test_ver120_j_the_arrows_walk_the_map_and_one_button_takes_the_tab_key(
    servers: Servers, page: Page
) -> None:
    found = served(servers, SHARED)
    reset(found)
    page, errors, _ = opened(page, found)
    _map_in_front(page)
    grid = page.locator(f"{MAP} .np-study-grid")
    expect(grid.locator("button[tabindex='0']")).to_have_count(1)

    def at() -> str:
        cell: str = page.evaluate(
            "() => { const e = document.activeElement.closest('[data-cell], .np-study-colhead');"
            " return e === null ? '' : (e.dataset.cell ?? e.dataset.study); }"
        )
        return cell

    page.locator(f"{MAP} [data-cell='molecular@second'] [data-main]").focus()
    walked = []
    for _ in range(4):
        page.keyboard.press("ArrowDown")
        walked.append(at())
    # The column walked is kept through the cell that spans two.
    assert walked == ["continuum@second", "charge@second", "physics@charged-tube", "setup@second"]
    page.keyboard.press("Home")
    assert at() == f"setup@{TUBE}"
    page.keyboard.press("End")
    assert at() == "setup@third"
    expect(grid.locator("button[tabindex='0']")).to_have_count(1)
    assert errors == []


# -- (m) a shared model and a run out of date ---------------------------------------------------

SALT = "electrolyte.concentration_M"
SHARED_NOTE = '[data-region="properties"] [data-note="shared"]'


def test_ver120_m_the_note_over_a_shared_model_names_its_studies_and_a_fork_ends_it(
    servers: Servers, page: Page
) -> None:
    found = served(servers, SHARED)
    reset(found)
    page, errors, _ = opened(page, found)
    item, tool = f"physics/{TUBE}", "physics:electrolyte"
    expect(page.locator(STUDIES).first).to_be_visible(timeout=WAIT_MS)
    before = read(page, "frame/tree")["studies"]
    mark = read(page, "frame/marks")["models"][item]
    assert mark["studies"] == [TUBE, "second", "third"], "the fork's study is reached too"
    assert mark["runs"] == 3

    note = page.locator(SHARED_NOTE)
    for each in ("physics:equations", tool):
        execute(page, "app:show-tool", {"item": item, "tool": each})
        expect(note).to_contain_text("Shared by 3 studies", timeout=WAIT_MS)
        for study in mark["studies"]:
            expect(note).to_contain_text(study)
        expect(note).to_contain_text(f"leaves {mark['runs']} finished runs out of date")
    # A model one study uses has no note.
    execute(page, "app:show-item", {"item": "molecular/blank"})
    _stands_at(page, "molecular/blank")
    expect(note).to_have_count(0)

    unfold(page, f"study/{TUBE}")
    execute(page, "app:show-tool", {"item": item, "tool": tool})
    note.get_by_role("button", name="Fork for this study").click()
    until(lambda: _place(page).item not in (item, "molecular/blank"), "the fork selected")
    fork = _place(page).item
    assert fork is not None
    _stands(page, Place("physics", fork, tool), "the fork at the tool it was made from")
    expect(note).to_have_count(0)
    expect(page.locator('[data-region="properties"] [data-note="fork"]')).to_contain_text(TUBE)
    after = read(page, "frame/tree")["studies"]
    named = {study["name"]: study["models"] for study in after}
    assert named[TUBE]["physics"]["item"] == fork
    for was in before:
        for kind in MODELS:
            if (was["name"], kind) != (TUBE, "physics"):
                assert named[was["name"]][kind]["item"] == was["models"][kind]["item"]
    assert errors == []


def _stands_at(page: Page, item: str) -> None:
    until(lambda: _place(page).item == item, f"{item} selected")


def test_ver120_m_an_edit_marks_the_finished_runs_out_of_date_with_no_reload(
    servers: Servers, page: Page
) -> None:
    found = served(servers, SHARED)
    reset(found)
    page, errors, _ = opened(page, found)
    item, runs = f"physics/{TUBE}", f"study/{TUBE}#study:runs"
    expect(page.locator(STUDIES).first).to_be_visible(timeout=WAIT_MS)
    page.evaluate("() => { window.__kept = true; }")
    unfold(page, f"study/{TUBE}")
    state = page.locator(f"{tool_row(runs)} .np-ToolState")
    expect(state).to_have_attribute("data-state", "built", timeout=WAIT_MS)
    page.locator(tool_row(runs)).click()
    cell = page.locator('[data-view-id^="views:table"] tbody tr[data-key] td').first
    expect(cell).to_have_text("solved", timeout=WAIT_MS)

    execute(page, "app:show-tool", {"item": item, "tool": "physics:electrolyte"})
    box = page.locator(f'[data-region="properties"] [data-field="{SALT}"] input')
    box.fill("2")
    box.press("Enter")
    expect(state).to_have_attribute("data-state", "stale", timeout=WAIT_MS)
    expect(state).to_have_text("\u21bb")
    expect(state).to_have_attribute("title", re.compile(f"Physics model {TUBE}: Concentration was"))
    # No other study of the model has a run.
    page.locator(tool_row(runs)).click()
    expect(cell).to_have_text("solved, out of date", timeout=WAIT_MS)
    execute(page, "app:show-item", {"item": item})
    # An edit leaves out of date no run that is so already.
    expect(page.locator(SHARED_NOTE)).to_contain_text("Shared by 3 studies", timeout=WAIT_MS)
    expect(page.locator(SHARED_NOTE)).not_to_contain_text("out of date")

    execute(page, "app:undo")
    expect(state).to_have_attribute("data-state", "built", timeout=WAIT_MS)
    assert page.evaluate("() => window.__kept === true"), "no reload"
    assert errors == []
