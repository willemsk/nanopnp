"""VER-102 (t), (u): the frame's undo and redo of a typed value, by its keys, menu and palette."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
import yaml
from playwright.sync_api import expect

from tests.gui.gui_frame import (
    FOCUSED,
    PANES_SITE,
    WAIT_MS,
    WRITTEN_WAIT_S,
    api,
    execute,
    ready,
    state,
)
from tests.gui.gui_physics import field as physics_field
from tests.gui.gui_physics import root as physics_root
from tests.gui.gui_physics import select_tool, show_physics
from tests.gui.gui_server import quiet, until

if TYPE_CHECKING:
    from collections.abc import Callable

    from playwright.sync_api import BrowserContext, Page

    from tests.gui.gui_server import Served, Servers


@pytest.fixture
def undoing(servers: Servers) -> Served:
    # Physics' model is edited and its history walked on this file's server alone; each test types
    # a temperature of its own, so that no test's value is the one the file holds already.
    return servers.get("charged-tube", PANES_SITE, own="undoing")


TEMPERATURE = "electrolyte.temperature_K"
TEMPERATURE_BOX = f"{physics_field('electrolyte', TEMPERATURE)} input"
UNDO_NAMES = "(label) => window.__nanopnp.state().history.undo === label"
REDO_NAMES = "(label) => window.__nanopnp.state().history.redo === label"
# Each Ctrl+Z and Ctrl+Shift+Z the page hears, and whether a handler took it from the browser.
KEYS_HEARD = (
    "window.__keys = [];"
    "window.addEventListener('keydown', (e) => { if (e.ctrlKey && e.code === 'KeyZ') "
    "window.__keys.push(e.defaultPrevented); });"
)


@dataclass(frozen=True)
class Edited:
    item: str
    file: Path
    before: bytes
    after: bytes
    label: str


def _physics(page: Page, url: str) -> tuple[str, Path]:
    page.goto(url)
    ready(page)
    item = show_physics(page)
    select_tool(page, item, "electrolyte")
    return item, physics_root(page) / "models" / "physics" / f"{item.partition('/')[2]}.yaml"


def _becomes(file: Path, expected: bytes) -> bytes:
    until(lambda: file.read_bytes() == expected, f"{file.name} holding its bytes", WRITTEN_WAIT_S)
    return file.read_bytes()


def _changes(file: Path, held: bytes) -> None:
    until(lambda: file.read_bytes() != held, f"{file.name} written", WRITTEN_WAIT_S)


def _type_temperature(page: Page, item: str, file: Path, value: str) -> Edited:
    # Typed and entered in its box, then the box left, so that the next chord reaches the frame.
    before = file.read_bytes()
    box = page.locator(TEMPERATURE_BOX)
    box.fill(value)
    box.press("Enter")
    label = f"Temperature of physics model {item.partition('/')[2]}"
    # The label is every temperature step's, so a test after another waits for the file too.
    _changes(file, before)
    page.wait_for_function(UNDO_NAMES, arg=label, timeout=WAIT_MS)
    page.evaluate("() => document.activeElement?.blur()")
    return Edited(item, file, before, file.read_bytes(), label)


def _edit_menu(page: Page) -> dict[str, tuple[str, bool]]:
    page.get_by_role("button", name="Edit", exact=True).click()
    page.wait_for_selector("[role=menu][aria-label=Edit]", timeout=WAIT_MS)
    found: dict[str, tuple[str, bool]] = {
        key: (text, disabled)
        for key, text, disabled in page.evaluate(
            "() => [...document.querySelectorAll('[role=menu][aria-label=Edit] [role=menuitem]')]"
            ".map((e) => [e.dataset.key, e.querySelector('span').textContent, "
            "e.getAttribute('aria-disabled') === 'true'])"
        )
    }
    page.keyboard.press("Escape")
    return found


def test_ver102_t_ctrl_z_outside_a_box_undoes_a_typed_value_and_ctrl_shift_z_redoes_it(
    undoing: Served, page: Page
) -> None:
    item, file = _physics(page, undoing.url)
    edited = _type_temperature(page, item, file, "301.25")
    page.keyboard.press("Control+z")
    undone = _becomes(file, edited.before)
    page.wait_for_function(REDO_NAMES, arg=edited.label, timeout=WAIT_MS)
    page.keyboard.press("Control+Shift+z")
    redone = _becomes(file, edited.after)
    assert edited.after != edited.before
    assert undone == edited.before
    assert redone == edited.after


def test_ver102_t_the_edit_menu_after_file_names_the_step_and_holds_redo_where_none_is_undone(
    undoing: Served, page: Page
) -> None:
    item, file = _physics(page, undoing.url)
    menus = page.evaluate(
        "() => [...document.querySelectorAll('.np-MenuButton')].map((e) => e.textContent)"
    )
    edited = _type_temperature(page, item, file, "302.25")
    after_edit = _edit_menu(page)
    page.get_by_role("button", name="Edit", exact=True).click()
    page.locator("[role=menuitem][data-key='app:undo']").click()
    undone = _becomes(file, edited.before)
    page.wait_for_function(REDO_NAMES, arg=edited.label, timeout=WAIT_MS)
    after_undo = _edit_menu(page)
    assert menus[:2] == ["File", "Edit"]
    assert after_edit["app:undo"] == (f"Undo: {edited.label}", False)
    assert after_edit["app:redo"] == ("Redo", True)
    assert undone == edited.before
    assert after_undo["app:redo"] == (f"Redo: {edited.label}", False)


def test_ver102_t_ctrl_z_in_a_text_box_is_left_to_the_box_and_undoes_no_step(
    undoing: Served, page: Page
) -> None:
    page.add_init_script(KEYS_HEARD)
    item, file = _physics(page, undoing.url)
    edited = _type_temperature(page, item, file, "303.25")
    writes: list[str] = []
    page.on("request", lambda request: writes.append(api(request.url)))
    box = page.locator(TEMPERATURE_BOX)
    box.click()
    box.press("End")
    page.keyboard.type("5")
    page.keyboard.press("Control+z")
    page.wait_for_function("() => window.__keys.length > 0", timeout=WAIT_MS)
    quiet(page)
    heard = page.evaluate("() => window.__keys")
    box.press("Escape")
    assert heard == [False]
    assert "api/write/frame/undo" not in writes
    assert file.read_bytes() == edited.after


def test_ver102_t_a_notice_says_what_was_undone_moving_nothing_and_show_opens_its_field(
    undoing: Served, page: Page
) -> None:
    item, file = _physics(page, undoing.url)
    edited = _type_temperature(page, item, file, "304.25")
    execute(page, "app:suite-continuum")
    page.wait_for_function("() => window.__nanopnp.state().suite === 'continuum'")
    page.keyboard.press("Control+z")
    notice = page.locator(".np-Notice", has_text=f"Undone: {edited.label}")
    notice.wait_for(timeout=WAIT_MS)
    stayed = state(page)["suite"]
    notice.get_by_role("button", name="Show", exact=True).click()
    page.wait_for_function(f"() => ({FOCUSED})() === '{TEMPERATURE}'", timeout=WAIT_MS)
    shown = state(page)
    assert stayed == "continuum"
    assert shown["suite"] == "physics"
    assert shown["selection"] == item


def test_ver102_t_one_notice_stands_for_the_last_undo_or_redo_and_says_both_values(
    undoing: Served, page: Page
) -> None:
    # A notice for each step stacks over the plot, and none says what the value went back to.
    item, file = _physics(page, undoing.url)
    first = _type_temperature(page, item, file, "303.5")
    second = _type_temperature(page, item, file, "304.5")
    notices = page.locator(".np-NoticeText")
    page.keyboard.press("Control+z")
    expect(notices).to_have_text([f"Undone: {first.label}, from 304.5\u202fK to 303.5\u202fK"])
    page.keyboard.press("Control+z")
    _becomes(file, first.before)
    expect(notices).to_have_count(1)
    page.wait_for_function(REDO_NAMES, arg=first.label, timeout=WAIT_MS)
    page.keyboard.press("Control+Shift+z")
    _becomes(file, first.after)
    expect(notices).to_have_text(re.compile("^Redone: .* to 303"))
    page.keyboard.press("Control+Shift+z")
    expect(notices).to_have_text([f"Redone: {first.label}, from 303.5\u202fK to 304.5\u202fK"])
    assert file.read_bytes() == second.after
    execute(page, "app:show-log")
    log = page.locator("[data-region='bottom'] [role='tabpanel']")
    for words in (f"Undone: {first.label}, from", f"Redone: {first.label}, from"):
        expect(log.get_by_text(words)).to_have_count(2)


def test_ver102_t_a_second_page_of_the_project_undoes_the_step_the_first_made(
    undoing: Served, new_context: Callable[..., BrowserContext]
) -> None:
    # Two contexts, as two windows of the browser: neither shares the other's storage.
    first, second = new_context().new_page(), new_context().new_page()
    item, file = _physics(first, undoing.url)
    second.goto(undoing.url)
    ready(second)
    edited = _type_temperature(first, item, file, "305.25")
    second.wait_for_function(UNDO_NAMES, arg=edited.label, timeout=WAIT_MS)
    second.keyboard.press("Control+z")
    undone = _becomes(file, edited.before)
    first.wait_for_function(REDO_NAMES, arg=edited.label, timeout=WAIT_MS)
    assert undone == edited.before


def test_ver102_t_the_palette_lists_undo_and_redo_under_edit(undoing: Served, page: Page) -> None:
    page.goto(undoing.url)
    ready(page)
    execute(page, "app:palette")
    page.wait_for_selector("[role=option]", timeout=WAIT_MS)
    sections = page.evaluate(
        "() => Object.fromEntries([...document.querySelectorAll('.np-PaletteSection')].map((s) => "
        "[s.querySelector('.np-PaletteHead').textContent, [...s.querySelectorAll('[role=option]')]"
        ".map((o) => o.dataset.key)]))"
    )
    assert sections.get("Edit") == ["app:redo", "app:undo"]


def test_ver102_u_a_forms_reset_writes_at_once_and_ctrl_z_puts_the_value_back(
    undoing: Served, page: Page
) -> None:
    item, file = _physics(page, undoing.url)
    edited = _type_temperature(page, item, file, "306.25")
    page.locator(physics_field("electrolyte", TEMPERATURE)).get_by_role(
        "button", name="Reset Temperature", exact=True
    ).click()
    _changes(file, edited.after)
    reset = yaml.safe_load(file.read_text(encoding="utf-8"))
    asked = page.get_by_role("alertdialog").count()
    # The reset's button hides itself and leaves the focus in the field's box, where Ctrl+Z still
    # takes back the reset: nothing was typed there.
    page.wait_for_function(f"() => ({FOCUSED})() === '{TEMPERATURE}'", timeout=WAIT_MS)
    page.keyboard.press("Control+z")
    undone = _becomes(file, edited.after)
    assert "temperature_K" not in reset.get("electrolyte", {})
    assert asked == 0
    assert undone == edited.after


def test_ver102_u_a_changed_values_reset_writes_at_once(undoing: Served, page: Page) -> None:
    item, file = _physics(page, undoing.url)
    edited = _type_temperature(page, item, file, "307.25")
    execute(page, "app:show-changes")
    page.locator(f"[data-path='{TEMPERATURE}'] button", has_text="Reset").first.click()
    _changes(file, edited.after)
    reset = yaml.safe_load(file.read_text(encoding="utf-8"))
    asked = page.get_by_role("alertdialog").count()
    assert "temperature_K" not in reset.get("electrolyte", {})
    assert asked == 0
