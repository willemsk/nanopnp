"""VER-102: the rebuilt workbench's frame loads, and keeps a state per tab and the workspace.

The frame's robustness is ``test_gui_frame_robust.py``'s and its undo ``test_gui_frame_undo.py``'s;
its forms, tools, dialogs and layout are ``web/tests/frame/``'s.
"""

from __future__ import annotations

import json
from collections.abc import Callable
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pytest
import yaml
from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import expect

from nanopnp.gui.web.settings import SETTINGS_FILENAME
from nanopnp.gui.workbench.states import STATES
from nanopnp.io.project import PROJECT_FILENAME
from tests.gui.gui_frame import (
    OPEN_DIALOG,
    PANES_SITE,
    READY_WAIT_MS,
    charged,
    execute,
    frames,
    project_root,
    ready,
    shared,
    state,
)
from tests.gui.gui_server import (
    Served,
    Servers,
    quiet,
    until,
)

if TYPE_CHECKING:
    from playwright.sync_api import BrowserContext, Page

__all__ = ["charged"]

IDLE_S = 10
VIEWS_DRAWN = (
    "() => [...document.querySelectorAll('[data-view-id]')]"
    ".every((node) => (window.__nanopnp.state().revs[node.dataset.viewId] ?? 0) >= 1)"
)


def _written(page: Page, act: Callable[[], object]) -> None:
    # Once the page is quiet, `act` sends a write; wait for its answer and for every request after.
    quiet(page)
    with page.expect_response(lambda answer: "/api/write/" in answer.url):
        act()
    quiet(page)


def _settled(page: Page) -> None:
    # What a key or a command set is drawn, the reads it started are answered and drawn too.
    frames(page)
    quiet(page)
    frames(page)


@pytest.mark.parametrize("name", STATES)
def test_ver102_a_each_state_loads_the_frame_with_no_error_and_no_request_outside(
    name: str, servers: Servers, page: Page
) -> None:
    errors: list[str] = []
    requests: list[str] = []
    served = shared(servers, name)
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    page.on("request", lambda request: requests.append(request.url))
    page.goto(served.url)
    ready(page)
    regions = page.evaluate(
        "() => [...document.querySelectorAll('[data-region]')].map((e) => e.dataset.region)"
    )
    assert errors == []
    assert {"title", "suites", "views", "properties", "bottom"} <= set(regions)
    # A state that opens in Molecular reads its molecule's files through blobs of the page's own
    # origin, which may start before the page reads as ready.
    own = (f"{served.origin}/", f"blob:{served.origin}/")
    assert [url for url in requests if not url.startswith(own)] == []


def _pause(context: BrowserContext, pages: tuple[Page, ...]) -> None:
    # Each page's clock runs on its own until paused, a second after the latest page's time; where
    # a page has run past that time before the pause, it is asked again.
    def paused() -> bool:
        at = max(page.evaluate("() => Date.now()") for page in pages) / 1000 + 1
        try:
            context.clock.pause_at(at)
        except PlaywrightError as error:
            if "to the past" not in error.message:
                raise
            return False
        return True

    until(paused, "the pages' clocks pausing")


def test_ver102_b_two_tabs_keep_their_selections_over_a_reload_and_idle_send_nothing(
    charged: Served, context: BrowserContext
) -> None:
    # The page's clock runs as the wall's until the idle window, which runs it on at once.
    context.clock.install()
    first, second = context.new_page(), context.new_page()
    for page, item in ((first, "study/charged-tube"), (second, "molecular/charged-tube")):
        page.goto(charged.url)
        ready(page)
        page.locator(f".np-Row[data-item='{item}']").click()
        page.wait_for_function(f"() => window.__nanopnp.state().selection === '{item}'")
    for page in (first, second):
        page.reload()
        ready(page)
    selections = (state(first)["selection"], state(second)["selection"])
    page = first
    page.wait_for_function(VIEWS_DRAWN, timeout=READY_WAIT_MS)
    quiet(page)
    sent: list[str] = []
    page.on("request", lambda request: sent.append(request.url))
    _pause(context, (first, second))
    context.clock.run_for(IDLE_S * 1000)
    quiet(page)
    assert selections == ("study/charged-tube", "molecular/charged-tube")
    assert sent == []


def test_ver118_l_a_copied_tab_keeps_its_own_show_mesh_and_a_reloaded_one_its_own(
    charged: Served, context: BrowserContext
) -> None:
    # A browser copies a tab's session storage into its duplicate, as into a page that the tab
    # opens: under one id, the server drew each tab's choice in the other.
    tool = {"item": "physics/charged-tube", "tool": "physics:conditions"}
    mesh = "[data-tool='physics:conditions'] [data-field='mesh'] input"

    def shows(page: Page) -> bool:
        ready(page)
        execute(page, "app:show-tool", tool)
        page.locator(mesh).wait_for(state="attached")
        quiet(page)
        return page.locator(mesh).is_checked()

    def tab(page: Page) -> str:
        return str(page.evaluate("() => sessionStorage.getItem('nanopnp/workbench/tab')"))

    def copied(page: Page) -> Page:
        with page.expect_popup() as opened:
            page.evaluate("(url) => void window.open(url)", charged.url)
        return opened.value

    first = context.new_page()
    first.goto(charged.url)
    assert not shows(first)
    _written(first, lambda: first.locator(mesh).focus() or first.keyboard.press("Space"))
    expect(first.locator(mesh)).to_be_checked()
    front = copied(first)
    in_front = shows(front)
    # The first tab now stands behind the one it opened.
    behind = copied(first)
    in_the_background = shows(behind)
    ids = {tab(page) for page in (first, front, behind)}
    first.reload()
    kept = shows(first)
    assert (in_front, in_the_background, kept) == (False, False, True)
    assert len(ids) == 3
    assert tab(first) in ids


def test_ver102_c_splits_a_moved_tab_and_a_moved_separator_come_back_and_stand_in_the_file(
    charged: Served, page: Page
) -> None:
    page.goto(charged.url)
    ready(page)
    for n in (1, 2, 3, 4):
        execute(page, "panes:open", {"n": n})
    execute(page, "workspace:split-right")
    execute(page, "panes:open", {"n": 2})
    execute(page, "workspace:split-down")
    execute(page, "panes:open", {"n": 1})
    execute(page, "workspace:move-to-next")
    separator = page.locator("#workspace > .lm-DockPanel-handle[role='separator']:visible").first
    separator.focus()

    def moved() -> None:
        separator.press("ArrowRight")
        separator.press("ArrowRight")

    _written(page, moved)
    before = state(page)
    root = project_root(page)
    page.reload()
    ready(page)
    after = state(page)
    saved = yaml.safe_load((root / PROJECT_FILENAME).read_text(encoding="utf-8"))

    def areas(state: dict[str, Any]) -> list[tuple[tuple[str, ...], float, float, float, float]]:
        return sorted(
            (tuple(b["views"]), b["left"], b["top"], b["width"], b["height"])
            for b in state["boxes"]
        )

    assert len(before["groups"]) == 3
    assert any(len(group["views"]) >= 2 for group in before["groups"])
    assert areas(after) == areas(before)
    assert after["groups"] == before["groups"]
    shown = json.loads(json.dumps(before["shownDock"]))
    assert saved["workspace"]["dock"][before["suite"]] == shown


def _open_settings_section(page: Page, title: str) -> None:
    execute(page, "app:settings")
    page.get_by_role("button", name=title, exact=True).click()


def _theme(page: Page) -> str | None:
    found: str | None = page.evaluate("() => document.documentElement.dataset.theme ?? null")
    return found


def test_ver102_e_a_theme_chosen_in_the_settings_holds_after_a_reload_and_is_written(
    servers: Servers, page: Page
) -> None:
    served = shared(servers, "empty")
    page.goto(served.url)
    ready(page)
    _open_settings_section(page, "Appearance and accessibility")
    page.locator("[data-field='theme'] .np-SelectButton").first.click()
    _written(page, page.get_by_role("option", name="Dark", exact=True).click)
    page.wait_for_function("() => document.documentElement.dataset.theme === 'dark'")
    chosen = _theme(page)
    page.reload()
    ready(page)
    kept = _theme(page)
    written = yaml.safe_load((served.config / SETTINGS_FILENAME).read_text(encoding="utf-8"))
    assert chosen == "dark"
    assert kept == "dark"
    assert written["theme"] == "dark"


ACCENT = "() => getComputedStyle(document.documentElement).getPropertyValue('--accent').trim()"


def test_ver102_e_an_accent_chosen_holds_after_a_reload_and_is_written(
    servers: Servers, page: Page
) -> None:
    served = shared(servers, "empty")
    page.goto(served.url)
    ready(page)
    _open_settings_section(page, "Appearance and accessibility")
    page.locator("[data-field='accent'] .np-SelectButton").first.click()
    _written(page, page.get_by_role("option", name="Amber", exact=True).click)
    page.wait_for_function("() => document.documentElement.dataset.accent === 'amber'")
    chosen = page.evaluate(ACCENT)
    page.reload()
    ready(page)
    page.wait_for_function("() => document.documentElement.dataset.accent === 'amber'")
    kept = page.evaluate(ACCENT)
    written = yaml.safe_load((served.config / SETTINGS_FILENAME).read_text(encoding="utf-8"))
    assert (chosen, kept, written["accent"]) == ("#9e4808", "#9e4808", "amber")


def test_ver102_x_a_duplicated_themes_colour_typed_colours_the_root_after_a_reload(
    servers: Servers, page: Page
) -> None:
    served = shared(servers, "empty")
    page.goto(served.url)
    ready(page)
    _open_settings_section(page, "Appearance and accessibility")
    page.locator("[data-field='theme'] .np-SelectButton").first.click()
    page.get_by_role("option", name="Light", exact=True).click()
    page.get_by_role("button", name="Colours", exact=True).click()
    page.get_by_role("button", name="Duplicate this theme", exact=True).click()
    page.wait_for_function("() => document.documentElement.dataset.userTheme === 'light-copy'")
    before = page.evaluate(ACCENT)
    box = page.get_by_role("textbox", name="Accent", exact=True)
    box.fill("#123456")
    _written(page, lambda: box.press("Enter"))
    page.wait_for_function(f"() => ({ACCENT})() === '#123456'")
    page.reload()
    ready(page)
    page.wait_for_function("() => document.documentElement.dataset.userTheme === 'light-copy'")
    kept = page.evaluate(ACCENT)
    based = _theme(page)
    written = yaml.safe_load((served.config / SETTINGS_FILENAME).read_text(encoding="utf-8"))
    assert before != "#123456"
    assert kept == "#123456"
    assert based == "light"
    assert written["theme"] == "light-copy"


def _opens(page: Page, chord: str) -> int:
    page.locator("body").click(position={"x": 1, "y": 1})
    page.keyboard.press(chord)
    _settled(page)
    count: int = page.evaluate(OPEN_DIALOG)
    page.keyboard.press("Escape")
    expect(page.locator("[role=dialog]")).to_have_count(0)
    return count


def test_ver102_f_a_rebound_chord_runs_after_a_reload_and_the_old_and_an_unbound_run_nothing(
    servers: Servers, page: Page
) -> None:
    served = shared(servers, "empty")
    page.goto(served.url)
    ready(page)
    _open_settings_section(page, "Keyboard and confirmations")
    page.get_by_role("button", name="Change the keys of Help", exact=True).click()
    _written(page, lambda: page.keyboard.press("Control+Alt+Y"))
    _written(page, page.get_by_role("button", name="Unbind Command palette", exact=True).click)
    page.reload()
    ready(page)
    rebound = _opens(page, "Control+Alt+Y")
    old = _opens(page, "F1")
    unbound = _opens(page, "Control+K")
    written = yaml.safe_load((served.config / SETTINGS_FILENAME).read_text(encoding="utf-8"))
    assert written["keys"] == {"app:help": "Accel Alt Y", "app:palette": ""}
    assert rebound == 1
    assert old == 0
    assert unbound == 0


STALE = "This tab shows another project. Reload it."
NOTICES = "() => [...document.querySelectorAll('.np-Notice')].map((e) => e.textContent ?? '')"


def _listed(changes: list[dict[str, Any]], item: str, change: dict[str, Any]) -> bool:
    return any(each["item"] == item and change in (each["changes"] or []) for each in changes)


def test_ver102_i_a_reset_from_a_tab_that_still_shows_the_first_project_leaves_the_second_untouched(
    servers: Servers, tmp_path_factory: pytest.TempPathFactory, context: BrowserContext
) -> None:
    errors: list[str] = []
    # The server opens another project, which a shared server's reset would only open back.
    with servers.private("charged-tube", PANES_SITE) as served:
        api = context.request
        first, stale = context.new_page(), context.new_page()
        # Neither tab hears an event, so neither reloads, nor saves its workspace into the copy,
        # when the first opens the copy.
        for page in (first, stale):
            page.route("**/api/events*", lambda route: None)
        stale.on("pageerror", lambda error: errors.append(str(error)))
        stale.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        stale.goto(served.url)
        ready(stale)
        first.goto(served.url)
        ready(first)
        read = f"{served.origin}/api/read/frame"
        write = f"{served.origin}/api/write/frame"
        root = api.get(f"{read}/project").json()["value"]["root"]
        item, change = next(
            (group["item"], group["changes"][0])
            for group in api.get(f"{read}/changes").json()["value"]
            if group["changes"]
        )
        copy = tmp_path_factory.mktemp("copy") / "b"
        exported = api.post(f"{write}/export", data={"path": str(copy), "root": root})
        # Each tab's own saves of the first project end before the first tab opens the copy.
        quiet(stale)
        quiet(first)
        # The first tab opens the copy and is closed once the server has answered, so that each
        # write of the open has ended before the copy's file is read.
        first.evaluate(
            "async (path) => { await fetch('api/write/frame/open-project', {method: 'POST', "
            "headers: {'Content-Type': 'application/json'}, body: JSON.stringify({path})}); }",
            str(copy),
        )
        first.close()
        held = api.get(f"{read}/project").json()["value"]["root"]
        before = (copy / PROJECT_FILENAME).read_bytes()
        execute(stale, "app:show-changes")
        stale.locator(f"[data-path='{change['path']}'] button", has_text="Reset").first.click()
        stale.wait_for_selector(f".np-Notice:has-text('{STALE}')", timeout=5000)
        shown = stale.evaluate(NOTICES)
        listed = state(stale)["notices"]
        kept = [notice["text"] for notice in listed]
        commands = [(notice.get("link") or {}).get("command") for notice in listed]
        link = stale.locator(".np-Notice .np-Link").first.text_content()
        after = (copy / PROJECT_FILENAME).read_bytes()
        untouched = _listed(api.get(f"{read}/changes").json()["value"], item, change)
        # The same reset, naming the project held, acts: the refusal was the root's alone.
        acted = api.post(
            f"{write}/reset", data={"item": item, "path": change["path"], "root": held}
        )
        reset = not _listed(api.get(f"{read}/changes").json()["value"], item, change)
        context.close()
    assert exported.ok
    assert held == str(copy)
    assert any(STALE in text for text in shown)
    assert kept
    assert set(kept) == {STALE}
    assert link == "Reload"
    assert set(commands) == {"app:reload"}
    assert after == before
    assert untouched
    assert acted.ok
    assert reset
    # The browser logs each refused request, the reset's and a workspace's, and nothing else.
    assert errors
    assert [error for error in errors if "status of 422" not in error] == []


NEW_STUDY = "[role='dialog']"


def _new_study_dialog(page: Page, url: str) -> None:
    page.goto(url)
    ready(page)
    rail = page.locator("[data-region='rail']")
    rail.get_by_role("button", name="New study", exact=True).click()
    page.locator(NEW_STUDY).get_by_role("heading", name="New study").wait_for(timeout=10_000)


def test_ver102_p_create_study_makes_its_file_over_the_models_and_the_tree_selects_it(
    servers: Servers, page: Page
) -> None:
    # A study is made, which a shared server's reset would leave among the project's items.
    with servers.private("charged-tube", PANES_SITE) as served:
        _new_study_dialog(page, served.url)
        page.locator(NEW_STUDY).get_by_role("textbox", name="Name").fill("second")
        page.locator(NEW_STUDY).get_by_role("button", name="Create study").click()
        page.wait_for_function(
            "() => window.__nanopnp.state().selection === 'study/second'", timeout=10_000
        )
        root: str = page.evaluate(
            "async () => (await (await fetch('api/read/frame/project')).json()).value.root"
        )
        written = yaml.safe_load(Path(root, "studies", "second.yaml").read_text(encoding="utf-8"))
    assert {kind: Path(path).stem for kind, path in written["models"].items()} == {
        "molecular": "charged-tube",
        "continuum": "charged-tube",
        "physics": "charged-tube",
    }
