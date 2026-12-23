"""VER-102 (t): a typed value undone and redone by its keys, and by a second page."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from tests.gui.gui_frame import (
    PANES_SITE,
    WAIT_MS,
    WRITTEN_WAIT_S,
    ready,
)
from tests.gui.gui_physics import field as physics_field
from tests.gui.gui_physics import root as physics_root
from tests.gui.gui_physics import select_tool, show_physics
from tests.gui.gui_server import until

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
