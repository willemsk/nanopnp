"""VER-102: the rebuilt workbench's frame loads, and keeps a state per tab and the workspace.

The frame's layout at each width is ``test_gui_frame_layout.py``'s, its robustness
``test_gui_frame_robust.py``'s and its undo ``test_gui_frame_undo.py``'s.
"""

from __future__ import annotations

import base64
import json
import time
from collections.abc import Callable
from pathlib import Path
from typing import TYPE_CHECKING, Any
from urllib.parse import unquote

import pytest
import yaml
from gui_frame import (
    FOCUSED,
    OPEN_DIALOG,
    PANES_SITE,
    READY_WAIT_MS,
    SERVED,
    STUDY,
    charged,
    execute,
    field,
    frames,
    project_root,
    ready,
    served_form,
    shared,
    shown_rows,
    state,
    writes,
)
from gui_server import (
    CLI,
    STOP_WITHIN_S,
    Served,
    Servers,
    _start,
    _status,
    quiet,
    require_front_end,
    until,
)
from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import expect

from nanopnp.gui.web.glossary import GLOSSARY
from nanopnp.gui.web.settings import SETTINGS_FILENAME
from nanopnp.gui.web.states import STATES
from nanopnp.io.project import PROJECT_FILENAME

if TYPE_CHECKING:
    from playwright.sync_api import Browser, BrowserContext, Page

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
    name: str, servers: Servers, browser: Browser
) -> None:
    errors: list[str] = []
    requests: list[str] = []
    served = shared(servers, name)
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    page.on("request", lambda request: requests.append(request.url))
    page.goto(served.url)
    ready(page)
    regions = page.evaluate(
        "() => [...document.querySelectorAll('[data-region]')].map((e) => e.dataset.region)"
    )
    page.close()
    assert errors == []
    assert {"title", "suites", "views", "properties", "bottom"} <= set(regions)
    assert [url for url in requests if not url.startswith(f"{served.origin}/")] == []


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
    charged: Served, browser: Browser
) -> None:
    context = browser.new_context(viewport={"width": 1440, "height": 900})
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
    context.close()
    assert selections == ("study/charged-tube", "molecular/charged-tube")
    assert sent == []


def test_ver102_c_splits_a_moved_tab_and_a_moved_separator_come_back_and_stand_in_the_file(
    charged: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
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
    page.close()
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


def test_ver102_d_the_refused_state_lists_its_refusal_among_the_problems(
    servers: Servers, browser: Browser
) -> None:
    # The boot's refusal is read: a shared server's reset opens the project again, which drops it.
    with servers.private("refused", PANES_SITE) as served:
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        page.goto(served.url)
        ready(page)
        listed = page.evaluate(
            "async () => (await (await fetch('api/read/frame/problems')).json()).value"
        )
        execute(page, "app:show-problems")
        page.wait_for_selector("[data-problems]", timeout=5000)
        shown = page.locator("[data-problems] > li").count()
        page.close()
    assert len(listed) >= 1
    assert shown == len(listed)


def _open_settings_section(page: Page, title: str) -> None:
    execute(page, "app:settings")
    page.get_by_role("button", name=title, exact=True).click()


def _theme(page: Page) -> str | None:
    found: str | None = page.evaluate("() => document.documentElement.dataset.theme ?? null")
    return found


def test_ver102_e_a_theme_chosen_in_the_settings_holds_after_a_reload_and_is_written(
    servers: Servers, browser: Browser
) -> None:
    served = shared(servers, "empty")
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    page.goto(served.url)
    ready(page)
    _open_settings_section(page, "Appearance and accessibility")
    page.locator("[data-field='theme'] button").first.click()
    _written(page, page.get_by_role("option", name="Dark", exact=True).click)
    page.wait_for_function("() => document.documentElement.dataset.theme === 'dark'")
    chosen = _theme(page)
    page.reload()
    ready(page)
    kept = _theme(page)
    page.close()
    written = yaml.safe_load((served.config / SETTINGS_FILENAME).read_text(encoding="utf-8"))
    assert chosen == "dark"
    assert kept == "dark"
    assert written["theme"] == "dark"


ACCENT = "() => getComputedStyle(document.documentElement).getPropertyValue('--accent').trim()"


def test_ver102_x_a_duplicated_themes_colour_typed_colours_the_root_after_a_reload(
    servers: Servers, browser: Browser
) -> None:
    served = shared(servers, "empty")
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    page.goto(served.url)
    ready(page)
    _open_settings_section(page, "Appearance and accessibility")
    page.locator("[data-field='theme'] button").first.click()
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
    page.close()
    written = yaml.safe_load((served.config / SETTINGS_FILENAME).read_text(encoding="utf-8"))
    assert before != "#123456"
    assert kept == "#123456"
    assert based == "light"
    assert written["theme"] == "light-copy"


STORE_LINE = "() => document.querySelector('[data-store-usage]')?.textContent ?? null"


def _clean(page: Page, button: str) -> int:
    _open_settings_section(page, "Runs and storage")
    page.get_by_role("button", name=button, exact=True).click()
    asked = page.get_by_role("alertdialog").count()
    page.get_by_role("alertdialog").get_by_role("button", name="Remove", exact=True).click()
    return asked


def test_ver102_y_the_stores_clean_ups_ask_with_the_confirmations_off_and_write_once(
    servers: Servers, browser: Browser
) -> None:
    # The store is emptied, which a shared server's reset does not put back.
    with servers.private("charged-tube", PANES_SITE) as served:
        (served.config / SETTINGS_FILENAME).write_text("confirm: false\n", encoding="utf-8")
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        writes: list[str] = []
        page.on(
            "request",
            lambda request: (
                writes.append(request.url)
                if "/api/write/frame/store-clean" in request.url
                else None
            ),
        )
        page.goto(served.url)
        ready(page)
        _open_settings_section(page, "Runs and storage")
        page.wait_for_function(f"() => ({STORE_LINE})() !== null")
        before = page.evaluate(STORE_LINE)
        page.keyboard.press("Escape")
        unused = _clean(page, "Remove the unused results…")
        page.wait_for_function("() => window.__nanopnp.state().dialog === 'settings'")
        every = _clean(page, "Remove every result…")
        page.wait_for_function(f"() => ({STORE_LINE})()?.startsWith('0 B in 0 ')")
        after = page.evaluate(STORE_LINE)
        page.close()
    assert before is not None and " 0 results" not in before
    assert (unused, every) == (1, 1)
    assert len(writes) == 2
    assert after.startswith("0 B in 0 results")


LISTED_SETTINGS = (
    "() => [...document.querySelectorAll('.np-SettingRow [data-field]')]"
    ".map((e) => e.dataset.field)"
)


def test_ver102_w_about_says_the_licence(charged: Served, browser: Browser) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    page.goto(charged.url)
    ready(page)
    execute(page, "app:help")
    page.get_by_role("button", name="About", exact=True).click()
    said = page.get_by_text("Open source under the BSD 3-Clause licence.", exact=True).count()
    page.close()
    assert said == 1


def test_ver102_w_modified_only_lists_the_setting_set_away_from_its_default_alone(
    servers: Servers, browser: Browser
) -> None:
    served = shared(servers, "empty")
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    page.goto(served.url)
    ready(page)
    _open_settings_section(page, "Appearance and accessibility")
    page.locator("[data-field='density'] button").first.click()
    page.get_by_role("option", name="Compact", exact=True).click()
    page.wait_for_function(
        "() => document.querySelector('[data-field=density] [data-changed]') !== null"
    )
    every = page.evaluate(LISTED_SETTINGS)
    page.get_by_role("button", name="Modified only", exact=True).click()
    modified = page.evaluate(LISTED_SETTINGS)
    keys_shown = page.get_by_role("heading", name="Keyboard shortcuts").count()
    page.close()
    assert len(every) > 1
    assert modified == ["density"]
    assert keys_shown == 0


def test_ver102_w_a_suite_whose_plugin_did_not_load_says_so_and_shows_the_plugins(
    charged: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    page.route("**/plugins/meso/index.js", lambda route: route.abort())
    page.goto(charged.url)
    ready(page)
    execute(page, "app:suite-meso")
    banner = page.locator("[data-no-tools]")
    banner.wait_for()
    said = banner.inner_text()
    banner.get_by_role("button", name="Show the plugins", exact=True).click()
    page.wait_for_function("() => document.querySelector('[data-view-id]') !== null")
    listed = page.evaluate(
        "() => [...document.querySelectorAll('[data-view-id]')].map((e) => e.textContent ?? '')"
    )
    page.close()
    assert "Meso has no tool: its plugin did not load." in said
    assert any("meso" in text for text in listed)


def _opens(page: Page, chord: str) -> int:
    page.locator("body").click(position={"x": 1, "y": 1})
    page.keyboard.press(chord)
    _settled(page)
    count: int = page.evaluate(OPEN_DIALOG)
    page.keyboard.press("Escape")
    expect(page.locator("[role=dialog]")).to_have_count(0)
    return count


def test_ver102_f_a_rebound_chord_runs_after_a_reload_and_the_old_and_an_unbound_run_nothing(
    servers: Servers, browser: Browser
) -> None:
    served = shared(servers, "empty")
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    page.goto(served.url)
    ready(page)
    _open_settings_section(page, "Keyboard and editing guards")
    page.get_by_role("button", name="Change the keys of Help", exact=True).click()
    _written(page, lambda: page.keyboard.press("Control+Alt+Y"))
    _written(page, page.get_by_role("button", name="Unbind Command palette", exact=True).click)
    page.reload()
    ready(page)
    rebound = _opens(page, "Control+Alt+Y")
    old = _opens(page, "F1")
    unbound = _opens(page, "Control+K")
    page.close()
    written = yaml.safe_load((served.config / SETTINGS_FILENAME).read_text(encoding="utf-8"))
    assert written["keys"] == {"app:help": "Accel Alt Y", "app:palette": ""}
    assert rebound == 1
    assert old == 0
    assert unbound == 0


def test_ver102_g_the_server_says_ready_first_refuses_a_foreign_host_or_token_and_stops(
    tmp_path: Path,
) -> None:
    require_front_end()
    process, found = _start(entry=CLI, config=tmp_path)
    url = found.group(1)
    token = url.split("token=")[1]
    try:
        foreign = _status(url, f"/?token={token}", host="evil.example")[0]
        none = _status(url, "/api/health")[0]
        wrong = _status(url, "/api/health?token=wrong")[0]
        right = _status(url, f"/api/health?token={token}")[0]
        assert process.stdin is not None
        started = time.monotonic()
        process.stdin.close()
        code = process.wait(STOP_WITHIN_S)
        took = time.monotonic() - started
    finally:
        process.kill()
    assert found.string == f"nanopnp-gui ready {url}"
    assert (foreign, none, wrong, right) == (403, 403, 403, 200)
    assert code == 0
    assert took < IDLE_S


TERMS = "() => [...document.querySelectorAll('[data-term]')].map((e) => e.dataset.term)"
MARKED_SCREENS = (
    ("empty", None),
    ("charged-tube", "app:help"),
    ("charged-tube", "app:settings"),
    ("charged-tube", "app:import-case"),
    ("charged-tube", "app:export"),
    ("charged-tube", "app:show-problems"),
)


def test_ver102_h_each_glossary_marker_names_a_listed_term_and_opens_its_entry(
    servers: Servers, browser: Browser
) -> None:
    listed = {term.id for term in GLOSSARY}
    found: dict[tuple[str, str | None], list[str]] = {}
    pressed: dict[str, str | None] = {}
    opened: dict[str, str | None] = {}
    for name in ("empty", "charged-tube"):
        served = shared(servers, name)
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        page.goto(served.url)
        ready(page)
        for shown, command in MARKED_SCREENS:
            if shown != name:
                continue
            if command is not None:
                page.keyboard.press("Escape")
                execute(page, command)
                _settled(page)
            found[(name, command)] = page.evaluate(TERMS)
        page.keyboard.press("Escape")
        _settled(page)
        marker = page.locator("[data-term]:visible").first
        pressed[name] = marker.get_attribute("data-term")
        marker.click()
        page.wait_for_selector("[data-glossary].np-At", timeout=5000)
        opened[name] = page.locator("[data-glossary].np-At").get_attribute("data-glossary")
        page.close()
    assert {term for terms in found.values() for term in terms} <= listed
    assert [screen for screen, terms in found.items() if not terms] == []
    assert opened == pressed
    assert None not in pressed.values()


STALE = "This tab shows another project; reload it."
NOTICES = "() => [...document.querySelectorAll('.np-Notice')].map((e) => e.textContent ?? '')"


def _listed(changes: list[dict[str, Any]], item: str, change: dict[str, Any]) -> bool:
    return any(each["item"] == item and change in (each["changes"] or []) for each in changes)


def test_ver102_i_a_reset_from_a_tab_that_still_shows_the_first_project_leaves_the_second_untouched(
    servers: Servers, tmp_path_factory: pytest.TempPathFactory, browser: Browser
) -> None:
    errors: list[str] = []
    # The server opens another project, which a shared server's reset would only open back.
    with servers.private("charged-tube", PANES_SITE) as served:
        context = browser.new_context(viewport={"width": 1440, "height": 900})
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


def test_ver102_j_a_served_form_draws_each_of_its_parts(charged: Served, browser: Browser) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    served_form(page, charged.url)
    unset = page.locator(f"{field('panes.count')} input").input_value()
    hint = page.locator(f"{field('panes.count')} [data-hint]").text_content()
    page.wait_for_selector(f"{field('panes.count')} [data-hint] math", timeout=10_000)
    mathml = page.locator(f"{field('panes.count')} [data-hint] math").count()
    held = page.locator(f"{field('panes.held')} [data-held]").text_content()
    held_disabled = page.locator(f"{field('panes.held')} input").is_disabled()
    aside = page.locator(f"{field('panes.aside')} [data-aside]").text_content()
    blocks = page.locator(f"{field('panes.blocks')} .np-Refusal").get_attribute("data-tone")
    preview = page.locator(f"{field('panes.preview')} .np-Refusal")
    preview_tone, preview_text = preview.get_attribute("data-tone"), preview.text_content()
    rows = page.locator(f"{SERVED} [data-table='rows'] [data-row]").count()
    pressed = page.locator(f"{SERVED} [data-table='rows'] [aria-pressed='true']")
    pressed_rows = pressed.all_text_contents()
    actions = page.locator(f"{SERVED} [data-note='status'] [data-action]").evaluate_all(
        "(each) => each.map((e) => e.dataset.action)"
    )
    page.locator(f"{field('panes.mode')} button").first.click()
    option = page.locator("[role='option'][data-key='b']")
    option_disabled = option.get_attribute("aria-disabled")
    option_text = option.text_content()
    page.keyboard.press("Escape")
    page.close()
    assert unset == ""
    assert hint is not None
    assert hint.startswith("Empty: as")
    assert mathml == 1
    assert held == "The model holds it."
    assert held_disabled
    assert aside is not None
    assert "Not applied here." in aside
    assert blocks == "blocks"
    assert preview_tone == "preview"
    assert preview_text is not None
    assert "●" in preview_text
    assert "It warns." in preview_text
    assert rows == 2
    assert pressed_rows == ["One"]
    assert actions == ["undo", "dismiss"]
    assert option_disabled == "true"
    assert option_text is not None
    assert "B needs flow." in option_text


def test_ver102_j_a_served_forms_value_reset_and_action_reach_its_write_naming_the_project(
    charged: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    served_form(page, charged.url)
    root = page.evaluate(
        "async () => (await (await fetch('api/read/frame/project')).json()).value.root"
    )
    before = len(writes(page, 0))
    count = page.locator(f"{field('panes.count')} input")
    count.fill("3")
    count.press("Enter")
    reset = page.locator(f"{field('panes.count')} button", has_text="Reset")
    reset.wait_for(timeout=10_000)
    reset.click()
    writes(page, before + 2)
    page.locator(f"{SERVED} [data-note='status'] [data-action='undo']").click()
    writes(page, before + 3)
    count.fill("-5")
    count.press("Enter")
    refusal = page.locator(f"{field('panes.count')} .np-Refusal")
    refusal.wait_for(timeout=10_000)
    refused = refusal.text_content()
    written = writes(page, before + 4)[before:]
    page.close()
    sent = [{k: v for k, v in each.items() if v not in (None, False)} for each in written]
    common = {"root": root, "item": STUDY, "tool": "panes:served"}
    assert len(sent) == 4
    assert sent[0] == {**common, "field": "panes.count", "value": "3"}
    assert sent[1] == {**common, "field": "panes.count", "reset": True}
    assert sent[2] == {**common, "action": "undo"}
    assert sent[3] == {**common, "field": "panes.count", "value": "-5"}
    assert refused == "A count is not negative."


PARTS = f"{SERVED} [data-table='parts']"
GROUPS = (
    "(table) => [...table.querySelectorAll('[data-group]')].map((group) => ({"
    "group: group.dataset.group, folded: group.dataset.folded !== undefined,"
    "expanded: group.querySelector('[data-fold]').getAttribute('aria-expanded'),"
    "rows: [...group.querySelectorAll('[data-row]')]"
    ".filter((row) => row.offsetParent !== null).map((row) => row.dataset.row)}))"
)


def _groups(page: Page) -> list[dict[str, Any]]:
    found: list[dict[str, Any]] = page.locator(PARTS).evaluate(GROUPS)
    return found


def _fold(page: Page, group: str, expanded: str) -> None:
    page.locator(f"{PARTS} [data-group='{group}'] [data-fold]").click()
    page.wait_for_selector(
        f"{PARTS} [data-group='{group}'] [data-fold][aria-expanded='{expanded}']", timeout=10_000
    )


def test_ver102_s_a_forms_table_draws_one_header_over_each_groups_rows(
    charged: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    served_form(page, charged.url)
    groups = _groups(page)
    page.close()
    assert groups == [
        {"group": "Domains", "folded": False, "expanded": "true", "rows": ["alpha", "beta"]},
        {"group": "Boundaries", "folded": False, "expanded": "true", "rows": ["gamma"]},
    ]


def test_ver102_s_a_groups_header_pressed_folds_its_rows_and_shows_them_again(
    charged: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    served_form(page, charged.url)
    _fold(page, "Domains", "false")
    folded = _groups(page)
    _fold(page, "Domains", "true")
    shown = _groups(page)
    page.close()
    assert folded[0] == {"group": "Domains", "folded": True, "expanded": "false", "rows": []}
    assert folded[1]["rows"] == ["gamma"]
    assert shown[0]["rows"] == ["alpha", "beta"]


def test_ver102_s_a_link_to_a_field_in_a_folded_group_unfolds_it(
    charged: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    served_form(page, charged.url)
    _fold(page, "Boundaries", "false")
    execute(page, "app:show-field", {"item": STUDY, "path": "panes.parts.gamma"})
    page.wait_for_function(f"() => ({FOCUSED})() === 'panes.parts.gamma'", timeout=10_000)
    groups = _groups(page)
    page.close()
    assert groups[1] == {
        "group": "Boundaries",
        "folded": False,
        "expanded": "true",
        "rows": ["gamma"],
    }


SELECTED_ROWS = (
    "() => [...document.querySelectorAll('[role=row][aria-selected=true] [data-tool-row]')]"
    ".map((e) => e.dataset.toolRow)"
)


def test_ver102_k_show_field_selects_the_row_of_the_tool_that_holds_the_path_and_focuses_it(
    charged: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    page.goto(charged.url)
    ready(page)
    execute(page, "app:show-field", {"item": STUDY, "path": "panes.label"})
    page.wait_for_function(f"() => ({FOCUSED})() === 'panes.label'", timeout=10_000)
    suite = state(page)["suite"]
    selected = page.evaluate(SELECTED_ROWS)
    shown = page.locator("[data-region='properties'] [data-tool]").evaluate_all(
        "(each) => each.map((e) => e.dataset.tool)"
    )
    focused = page.evaluate(FOCUSED)
    page.close()
    assert suite == "study"
    assert selected == [f"{STUDY}#panes:other"]
    # The tool's section and its footer each name the tool.
    assert set(shown) == {"panes:other"}
    assert focused == "panes.label"


GLYPHS = {"empty": "○", "building": "●", "built": "✓", "blocked": "✕", "none": "\u2013"}
SERVED_ROW = f"[data-tool-row='{STUDY}#panes:served']"


def test_ver102_l_a_tool_row_shows_its_states_glyph_and_word_and_a_bar_while_it_builds(
    charged: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    page.goto(charged.url)
    ready(page)
    # The study's tools stand under its row once Study's suite shows.
    execute(page, "app:show-field", {"item": STUDY, "path": "panes.count"})
    page.wait_for_selector(SERVED_ROW, timeout=10_000)
    shown = {}
    for held in ("empty", "building", "built", "blocked"):
        page.evaluate(
            "async (state) => await fetch('api/write/panes/state', {method: 'POST', headers: "
            "{'content-type': 'application/json'}, body: JSON.stringify({value: state})})",
            held,
        )
        page.wait_for_selector(f"{SERVED_ROW}[data-state='{held}']", timeout=10_000)
        row = page.locator(SERVED_ROW)
        shown[held] = (
            row.locator(".np-ToolState").text_content(),
            row.get_attribute("title"),
            row.locator(".sr-only").all_text_contents(),
            row.locator(".np-ToolBar").count(),
        )
    other = page.locator(f"[data-tool-row='{STUDY}#panes:other'] .np-ToolState").text_content()
    page.close()
    for held in ("empty", "building", "built", "blocked"):
        glyph, title, said, bars = shown[held]
        assert glyph == GLYPHS[held], held
        assert title == f"Served: word {held}", held
        assert f", word {held}" in said, held
        assert bars == (1 if held == "building" else 0), held
    assert other == GLYPHS["none"]


def test_ver102_l_a_held_action_is_disabled_with_its_reason_and_a_primary_one_is_the_main(
    charged: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    served_form(page, charged.url)
    build = page.locator(f"{SERVED} [data-action='build']")
    cancel = page.locator(f"{SERVED} [data-action='cancel']")
    primary = build.get_attribute("data-primary")
    build_class = build.get_attribute("class") or ""
    cancel_disabled = cancel.is_disabled()
    cancel_class = cancel.get_attribute("class") or ""
    # The reason's id is the form's own, so that two forms showing one action repeat no id.
    described = cancel.get_attribute("aria-describedby") or ""
    reason = page.locator(f"{SERVED} [id='{described}']").text_content()
    accent, plain = page.evaluate(
        "() => ['build', 'cancel'].map((id) => getComputedStyle("
        "document.querySelector(`[data-action='${id}']`)).backgroundColor)"
    )
    page.close()
    assert primary == "true"
    assert "np-Primary" in build_class
    assert "np-Primary" not in cancel_class
    assert cancel_disabled
    assert described.endswith("-cancel-held")
    assert reason == "Nothing is building."
    assert accent != plain


FILE_TOOL = "[data-tool='panes:file']"
FILE_FIELD = f"{FILE_TOOL} [data-field='panes.file']"


def _file_tool(page: Page, url: str) -> str:
    page.goto(url)
    ready(page)
    execute(page, "app:show-field", {"item": STUDY, "path": "panes.file"})
    page.wait_for_selector(FILE_FIELD, timeout=10_000)
    root: str = page.evaluate(
        "async () => (await (await fetch('api/read/frame/project')).json()).value.root"
    )
    return root


def test_ver102_m_a_file_field_lists_its_suffixes_files_alone_and_writes_the_path_chosen(
    charged: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    root = Path(_file_tool(page, charged.url)).resolve()
    (root / "a.pdb").write_text("ATOM\n", encoding="utf-8")
    (root / "b.txt").write_text("text\n", encoding="utf-8")
    before = len(writes(page, 0))
    page.locator(f"{FILE_FIELD} [data-browse]").click()
    dialog = page.get_by_role("dialog")
    dialog.get_by_role("button", name="a.pdb").wait_for(timeout=10_000)
    listed = dialog.locator(".np-Folders button").all_text_contents()
    dialog.get_by_role("button", name="a.pdb").click()
    dialog.get_by_role("button", name="Choose", exact=True).click()
    page.wait_for_function(
        f"() => document.querySelector(\"{FILE_FIELD} [data-file-name]\")?.textContent === 'a.pdb'",
        timeout=10_000,
    )
    written = writes(page, before + 1)[before:]
    page.close()
    assert any("a.pdb" in each for each in listed)
    assert not any("b.txt" in each for each in listed)
    assert written[-1]["field"] == "panes.file"
    assert written[-1]["value"] == str(root / "a.pdb")


def test_ver102_m_a_file_from_this_computer_reaches_the_write_with_its_bytes(
    charged: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    _file_tool(page, charged.url)
    before = len(writes(page, 0))
    data = b"ATOM      1  N   GLU A  57\n\x00\xff"
    page.locator(f"{FILE_FIELD} [data-file-input]").set_input_files(
        files=[{"name": "c.pdb", "mimeType": "chemical/x-pdb", "buffer": data}]
    )
    written = writes(page, before + 1)[before:]
    page.close()
    assert written[-1]["field"] == "panes.file"
    assert written[-1]["file"]["name"] == "c.pdb"
    assert base64.b64decode(written[-1]["file"]["data"]) == data


def test_ver102_m_a_writes_select_selects_its_item(charged: Served, browser: Browser) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    _file_tool(page, charged.url)
    page.locator(f"{FILE_TOOL} [data-action='make']").click()
    page.wait_for_function(
        "() => window.__nanopnp.state().selection?.startsWith('molecular/')", timeout=10_000
    )
    selection = state(page)["selection"]
    page.close()
    assert selection == "molecular/charged-tube"


# Whether the areas' boxes stand the same over two animation frames.
BOXES_STAND = (
    "async () => { const boxes = () => JSON.stringify(window.__nanopnp.state().boxes);"
    " const first = boxes();"
    " await new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(done)));"
    " return boxes() === first; }"
)


def _three_areas(served: Served, browser: Browser, width: int = 1440) -> list[dict[str, Any]]:
    page = browser.new_page(viewport={"width": width, "height": 900})
    _file_tool(page, served.url)
    page.wait_for_function(
        "() => window.__nanopnp.state().groups.some((g) => g.views.some((v) => "
        "decodeURIComponent(v).includes('under')))",
        timeout=10_000,
    )
    until(lambda: page.evaluate(BOXES_STAND), "the areas standing still")
    boxes: list[dict[str, Any]] = state(page)["boxes"]
    page.close()
    return [{**box, "views": [unquote(view) for view in box["views"]]} for box in boxes]


def _box(boxes: list[dict[str, Any]], name: str) -> dict[str, Any]:
    found = [box for box in boxes if any(f"n={name}" in view for view in box["views"])]
    assert len(found) == 1, f"{name} stands in {len(found)} areas: {boxes}"
    return found[0]


def test_ver102_m_a_view_named_beside_opens_in_a_second_area(
    charged: Served, browser: Browser
) -> None:
    boxes = _three_areas(charged, browser)
    assert _box(boxes, "beside") != _box(boxes, "file")


def test_ver102_n_a_tools_three_views_beside_open_in_an_area_each(
    charged: Served, browser: Browser
) -> None:
    boxes = _three_areas(charged, browser)
    assert len(boxes) == 3


def test_ver102_n_the_view_beside_right_stands_over_the_full_height(
    charged: Served, browser: Browser
) -> None:
    boxes = _three_areas(charged, browser)
    first, right, under = (_box(boxes, name) for name in ("file", "beside", "under"))
    assert right["left"] > first["left"]
    assert right["top"] == pytest.approx(first["top"], abs=2)
    assert right["height"] == pytest.approx(under["top"] + under["height"] - first["top"], abs=2)


def test_ver102_n_the_view_beside_down_stands_under_the_first(
    charged: Served, browser: Browser
) -> None:
    boxes = _three_areas(charged, browser)
    first, right, under = (_box(boxes, name) for name in ("file", "beside", "under"))
    assert under["left"] == pytest.approx(first["left"], abs=2)
    assert under["top"] > first["top"]
    assert under["left"] + under["width"] <= right["left"] + 2


def test_ver102_n_a_tools_shown_write_hears_its_row_selected(
    charged: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    page.goto(charged.url)
    ready(page)
    # The study's tools stand under its row once Study's suite shows, whatever suite the page
    # opened on.
    execute(page, "app:show-field", {"item": STUDY, "path": "panes.count"})
    page.wait_for_selector(SERVED_ROW, timeout=10_000)
    before = len(shown_rows(page, 0))
    page.locator(f"[data-tool-row='{STUDY}#panes:file']").click()
    page.wait_for_selector(FILE_FIELD, timeout=10_000)
    root: str = page.evaluate(
        "async () => (await (await fetch('api/read/frame/project')).json()).value.root"
    )
    found = shown_rows(page, before + 1)[before:]
    page.close()
    assert {"root": root, "item": STUDY, "tool": "panes:file"} in found


def _discard(page: Page, answer: str) -> None:
    page.locator(f"{FILE_TOOL} [data-action='discard']").click()
    dialog = page.get_by_role("alertdialog")
    dialog.wait_for(timeout=10_000)
    dialog.get_by_role("button", name=answer).click()
    dialog.wait_for(state="detached", timeout=10_000)


def test_ver102_n_an_action_that_names_confirm_writes_nothing_where_cancelled(
    charged: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    _file_tool(page, charged.url)
    before = len(writes(page, 0))
    _discard(page, "Cancel")
    quiet(page)
    written = writes(page, 0)[before:]
    page.close()
    assert all(each["action"] != "discard" for each in written)


def test_ver102_n_an_action_that_names_confirm_writes_once_confirmed(
    charged: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    _file_tool(page, charged.url)
    before = len(writes(page, 0))
    _discard(page, "Discard")
    written = writes(page, before + 1)[before:]
    page.close()
    assert [each["action"] for each in written] == ["discard"]


SAID = "[data-region='properties'] [data-said='notes']"


def test_ver102_o_a_note_a_write_adds_is_said_by_the_panes_status_and_the_first_draw_is_silent(
    charged: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    served_form(page, charged.url)
    _settled(page)
    first = page.locator(SAID).text_content()
    count = page.locator(f"{field('panes.count')} input")
    # Each value is typed once the form read after the one before stands, which redraws the box.
    for value in ("7", "8"):
        count.fill(value)
        count.press("Enter")
        page.wait_for_function(
            "([selector, value]) => document.querySelector(selector)?.textContent"
            ".includes(`${value} nm`)",
            arg=[SAID, value],
            timeout=10_000,
        )
    said = page.locator(SAID).text_content()
    regions = page.locator(SAID).count()
    role = page.locator(SAID).get_attribute("role")
    statuses = page.locator("[data-region='properties'] [aria-live]:not([role='status'])").count()
    page.close()
    assert first == ""
    assert said == "Note: Counted. The count is 8 nm."
    assert regions == 1
    assert role == "status"
    assert statuses == 0


def test_ver102_o_in_a_narrow_view_area_a_tools_views_beside_open_as_tabs_of_one_area(
    charged: Served, browser: Browser
) -> None:
    boxes = _three_areas(charged, browser, width=600)
    assert len(boxes) == 1
    assert _box(boxes, "file") == _box(boxes, "beside") == _box(boxes, "under")


def test_ver102_p_a_writes_tool_shows_its_suite_and_selects_its_row(
    charged: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    _file_tool(page, charged.url)
    page.locator(f"{FILE_TOOL} [data-action='show']").click()
    page.wait_for_function(
        "() => window.__nanopnp.state().tool === 'physics:conditions'", timeout=10_000
    )
    found = state(page)
    row = page.locator("[data-tool-row='physics/charged-tube#physics:conditions']")
    row.wait_for(timeout=10_000)
    selected = row.locator("xpath=ancestor::*[@role='row'][1]").get_attribute("aria-selected")
    page.close()
    assert (found["suite"], found["selection"]) == ("physics", "physics/charged-tube")
    assert selected == "true"


def _asked(page: Page, answer: str) -> bool:
    page.evaluate(
        "() => { window.__asked = window.__nanopnp.execute("
        "'app:ask', {question: 'The run is stopped.', label: 'Stop run'}); }"
    )
    dialog = page.get_by_role("alertdialog")
    dialog.wait_for(timeout=10_000)
    dialog.get_by_role("button", name=answer, exact=True).click()
    dialog.wait_for(state="detached", timeout=10_000)
    said: bool = page.evaluate("() => window.__asked")
    return said


def test_ver102_p_ask_resolves_true_once_confirmed(charged: Served, browser: Browser) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    page.goto(charged.url)
    ready(page)
    said = _asked(page, "Stop run")
    page.close()
    assert said is True


def test_ver102_p_ask_resolves_false_where_cancelled(charged: Served, browser: Browser) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    page.goto(charged.url)
    ready(page)
    said = _asked(page, "Cancel")
    page.close()
    assert said is False


NEW_STUDY = "[role='dialog']"


def _new_study_dialog(page: Page, url: str, by: str) -> None:
    page.goto(url)
    ready(page)
    if by == "plus":
        page.get_by_role("button", name="New study", exact=True).click()
    else:
        execute(page, "app:new-study")
    page.locator(NEW_STUDY).get_by_role("heading", name="New study").wait_for(timeout=10_000)


@pytest.mark.parametrize("by", ["plus", "command"])
def test_ver102_p_the_plus_and_the_command_open_new_study(
    charged: Served, browser: Browser, by: str
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    _new_study_dialog(page, charged.url, by)
    dialog = state(page)["dialog"]
    page.close()
    assert dialog == "new-study"


def test_ver102_p_new_studys_labels_stand_beside_their_boxes(
    charged: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    _new_study_dialog(page, charged.url, "command")
    boxes = page.evaluate(
        """() => [...document.querySelectorAll('[role=dialog] .np-Pairs .np-Label')].map((label) =>
        {
          const box = label.nextElementSibling.getBoundingClientRect();
          const own = label.getBoundingClientRect();
          return {label: label.textContent, right: own.right, left: box.left,
                  own: own.top + own.height / 2, box: box.top + box.height / 2};
        })"""
    )
    page.close()
    assert [each["label"] for each in boxes] == [
        "Name",
        "Molecular model",
        "Continuum model",
        "Physics model",
    ]
    assert all(
        each["right"] <= each["left"] and abs(each["own"] - each["box"]) <= 2 for each in boxes
    ), boxes


def test_ver102_p_create_study_is_held_until_a_name_is_typed(
    charged: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    _new_study_dialog(page, charged.url, "command")
    create = page.locator(NEW_STUDY).get_by_role("button", name="Create study")
    held = create.is_disabled()
    why = page.locator(f"{NEW_STUDY} #np-ask-why").inner_text()
    page.locator(NEW_STUDY).get_by_role("textbox", name="Name").fill("second")
    page.close()
    assert held
    assert why == "Name the study."


def test_ver102_p_create_study_makes_its_file_over_the_models_and_the_tree_selects_it(
    servers: Servers, browser: Browser
) -> None:
    # A study is made, which a shared server's reset would leave among the project's items.
    with servers.private("charged-tube", PANES_SITE) as served:
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        _new_study_dialog(page, served.url, "plus")
        page.locator(NEW_STUDY).get_by_role("textbox", name="Name").fill("second")
        page.locator(NEW_STUDY).get_by_role("button", name="Create study").click()
        page.wait_for_function(
            "() => window.__nanopnp.state().selection === 'study/second'", timeout=10_000
        )
        root: str = page.evaluate(
            "async () => (await (await fetch('api/read/frame/project')).json()).value.root"
        )
        page.close()
        written = yaml.safe_load(Path(root, "studies", "second.yaml").read_text(encoding="utf-8"))
    assert {kind: Path(path).stem for kind, path in written["models"].items()} == {
        "molecular": "charged-tube",
        "continuum": "charged-tube",
        "physics": "charged-tube",
    }


NODE_ROW = "[data-region='rail'] [data-node='{}']"


def _analysis_tree(page: Page, url: str) -> None:
    page.goto(url)
    ready(page)
    execute(page, "app:suite-analysis")
    page.wait_for_selector(NODE_ROW.format("panes/things:one"), timeout=10_000)


def _node_field(page: Page, node: str) -> None:
    page.wait_for_function(
        "(node) => document.querySelector(\"[data-region='properties'] [data-field='panes.node']"
        ' input")?.value === node',
        arg=node,
        timeout=10_000,
    )


def test_ver102_v_a_served_tree_stands_for_the_items_and_a_node_shows_its_tools_form_and_views(
    charged: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    _analysis_tree(page, charged.url)
    before = page.evaluate(
        "async () => (await (await fetch('api/read/frame/project')).json()).value.current"
    )
    items = page.locator("[data-region='rail'] [data-item]").count()
    one = page.locator(NODE_ROW.format("panes/things:one"))
    mark = one.locator("[data-mark='warning']").get_attribute("title")
    one.click()
    _node_field(page, "panes/things:one")
    page.wait_for_selector(
        "[data-view-id*='node%20panes%2Fthings%3Aone'], [data-view-id*='node panes/things:one']",
        timeout=10_000,
    )
    selected = state(page)["selection"]
    # The keys reach the node under it: down, then Enter selects.
    one.focus()
    page.keyboard.press("ArrowDown")
    page.keyboard.press("Enter")
    _node_field(page, "panes/things:inner")
    after = page.evaluate(
        "async () => (await (await fetch('api/read/frame/project')).json()).value.current"
    )
    page.close()
    assert items == 0
    assert mark == "two deviations"
    assert selected == "panes/things:one"
    assert after == before


BOTTOM_TABS = "[data-region='bottom'] [role='tab']"


def _bottom_tabs(page: Page) -> tuple[list[str], str]:
    names = page.locator(BOTTOM_TABS).all_inner_texts()
    shown = page.locator(f"{BOTTOM_TABS}[aria-selected='true']").inner_text()
    return [name.strip() for name in names], shown.strip()


def test_ver112_k_analysis_lists_its_tables_in_the_bottom_panel_and_another_suite_the_queue(
    charged: Served, browser: Browser
) -> None:
    # A table tab left in every suite would read Analysis's results under Study; a saved tab the
    # suite does not list would leave the panel with no tab shown.
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    _analysis_tree(page, charged.url)
    execute(page, "app:show-queue")
    page.locator(BOTTOM_TABS, has_text="Probes").click()
    page.wait_for_selector(
        "[data-region='bottom'] .np-PanelView .np-ViewContent :is(table, p)", timeout=10_000
    )
    analysis = _bottom_tabs(page)
    execute(page, "app:suite-study")
    page.wait_for_function(
        f'() => document.querySelectorAll("{BOTTOM_TABS}").length === 4', timeout=10_000
    )
    study = _bottom_tabs(page)
    saved = state(page)["workspace"]["frame"]["bottom_tab"]
    execute(page, "app:suite-analysis")
    page.wait_for_function(
        f'() => document.querySelectorAll("{BOTTOM_TABS}").length === 7', timeout=10_000
    )
    again = _bottom_tabs(page)
    page.close()
    assert analysis == (
        ["Queue", "Log", "Problems", "Changed values", "Probes", "Quantities", "Cut values"],
        "Probes",
    )
    assert study == (["Queue", "Log", "Problems", "Changed values"], "Queue")
    assert saved == "analysis:probes"
    assert again[1] == "Probes"


def test_ver102_v_a_heads_add_selects_its_answer_and_a_node_deleted_closes_its_views(
    charged: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    _analysis_tree(page, charged.url)
    root: str = page.evaluate(
        "async () => (await (await fetch('api/read/frame/project')).json()).value.root"
    )
    before = len(writes(page, 0))
    page.locator("[data-branch='panes/things'] button[aria-label='Add a thing']").click()
    page.wait_for_function(
        "() => window.__nanopnp.state().selection === 'panes/things:two'", timeout=10_000
    )
    added = writes(page, before + 1)[before:]
    page.locator(NODE_ROW.format("panes/things:one")).click()
    _node_field(page, "panes/things:one")
    opened = page.locator("[data-view-id*='things']").count()
    page.locator("[data-node-menu='panes/things:one']").click()
    page.get_by_role("menuitem", name="Delete").click()
    dialog = page.get_by_role("alertdialog")
    dialog.wait_for(timeout=10_000)
    dialog.get_by_role("button", name="Delete").click()
    page.wait_for_selector(NODE_ROW.format("panes/things:one"), state="detached", timeout=10_000)
    page.wait_for_function(
        "() => ![...document.querySelectorAll('[data-view-id]')]"
        ".some((node) => decodeURIComponent(node.dataset.viewId).includes('things:one'))",
        timeout=10_000,
    )
    page.close()
    assert {"root": root, "node": "panes/things", "action": "add"} in added
    assert opened >= 1
