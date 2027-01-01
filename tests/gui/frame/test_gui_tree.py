"""VER-120: the project tree and the project map show the project by study and open its parts."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING, Any, NamedTuple

from playwright.sync_api import expect

from nanopnp.gui.workbench.states import SHARED
from tests.gui.gui_physics import served
from tests.gui.gui_server import reset, until
from tests.gui.gui_states import tool_row, unfold
from tests.gui.gui_views import READY, READY_WAIT_MS, execute, opened, read

if TYPE_CHECKING:
    from playwright.sync_api import Page

    from tests.gui.gui_server import Servers

WAIT_MS = 30_000
RAIL = '[data-region="rail"]'
TREE = f"{RAIL} [data-project-tree]"
STUDIES = f"{TREE} .np-StudyRow"
SELECTED = f'{TREE} [role="row"][aria-selected="true"]'
TUBE = "charged-tube"
OVERVIEW = "study:overview"
MAP = "[data-view-id='study:map']"
"""The project map's view, which names no study."""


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


# -- (m) a shared model and a run out of date ---------------------------------------------------

SALT = "electrolyte.concentration_M"
SHARED_NOTE = '[data-region="properties"] [data-note="shared"]'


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
    expect(page.locator(SHARED_NOTE)).not_to_contain_text("finished run")

    execute(page, "app:undo")
    expect(state).to_have_attribute("data-state", "built", timeout=WAIT_MS)
    assert page.evaluate("() => window.__kept === true"), "no reload"
    assert errors == []


# -- a study deleted and brought back -----------------------------------------------------------


def test_ver126_g_a_study_deleted_from_its_menu_leaves_the_tree_and_undo_brings_it_back(
    servers: Servers, page: Page
) -> None:
    found = served(servers, SHARED)
    reset(found)
    page, errors, _ = opened(page, found)
    row = page.locator(f"{TREE} [data-item='study/{TUBE}']")
    expect(row).to_be_visible(timeout=WAIT_MS)
    row.locator(".np-StudyName").click(button="right")
    page.get_by_role("menuitem", name="Delete…").click()
    dialog = page.get_by_role("alertdialog")
    expect(dialog).to_contain_text(f"Delete the study “{TUBE}”?")
    expect(dialog).to_contain_text(re.compile(r"Its (\d+ runs are|run is) kept\. You can delete"))
    dialog.get_by_role("button", name="Delete").click()
    expect(row).to_have_count(0, timeout=WAIT_MS)
    [data] = [each for each in read(page, "analysis/tree")["branches"] if each["id"] == "data"]
    assert f"Study {TUBE}, deleted" in [node["label"] for node in data["nodes"]]
    execute(page, "app:undo")
    expect(row).to_be_visible(timeout=WAIT_MS)
    [data] = [each for each in read(page, "analysis/tree")["branches"] if each["id"] == "data"]
    assert f"Study {TUBE}" in [node["label"] for node in data["nodes"]]
    # The page hears that the study went before it closes its view, which reads it once more.
    assert [error for error in errors if "status of 422" not in error] == []
