"""VER-103 (y) and (aa): the window's picture, and a column's width until a reload."""

from __future__ import annotations

import base64
import io
from typing import TYPE_CHECKING, Any
from urllib.parse import urlencode

import numpy as np
import pytest
from PIL import Image
from playwright.sync_api import expect

from tests.gui.gui_server import quiet
from tests.gui.gui_views import (
    READY,
    READY_WAIT_MS,
    execute,
    opened,
    read,
    served,
    still,
)

if TYPE_CHECKING:
    from playwright.sync_api import Locator, Page

    from tests.gui.gui_server import Served

__all__ = ["served"]

DRAWN_WAIT_MS = 60_000
BUILT_WAIT_MS = 120_000


def _id(kind: str, **subject: str) -> str:
    return f"{kind}?{urlencode(sorted(subject.items()))}"


MOLECULE = _id("views:molecule", source="gallery/molecule")


def _panel(view: str) -> str:
    return f'[data-view-id="{view}"]'


def _drawn(page: Page, view: str, at_least: int = 1, wait_ms: int = DRAWN_WAIT_MS) -> None:
    page.wait_for_function(
        "([id, n]) => (window.__nanopnp.state().revs[id] ?? 0) >= n",
        arg=[view, at_least],
        timeout=wait_ms,
    )


# The plugin's page, opened on the shared views: each test here takes it by the plugin's name.
@pytest.fixture
def page(page: Page, served: Served) -> Page:
    found, errors, _asked = opened(page, served)
    assert errors == []
    return found


def _probe(page: Page, view: str) -> dict[str, Any]:
    found: dict[str, Any] = page.evaluate("(id) => window.__nanopnp.probe(id)", view)
    return found


TABLE = _id("views:table", source="gallery/table")


def _write(page: Page, name: str, values: dict[str, Any]) -> None:
    page.evaluate(
        """async ([name, values]) => {
          const answer = await fetch(`api/write/${name}`, {method: 'POST',
            headers: {'Content-Type': 'application/json'}, body: JSON.stringify(values)});
          if (!answer.ok) throw new Error(await answer.text());
        }""",
        [name, values],
    )


# The table as it was read.

ORDER = 3


def _table_probe(page: Page) -> dict[str, Any]:
    return _probe(page, TABLE)


def _head(page: Page, column: int) -> None:
    page.locator(f"{_panel(TABLE)} thead th[data-column='{column}'] button").click()


def _group(page: Page, group: str) -> None:
    page.locator(f"{_panel(TABLE)} tr[data-header='{group}'] button").click()


def _as_read(page: Page) -> dict[str, Any]:
    # A folded group's rows stand in the page, hidden.
    execute(page, "gallery:table")
    _drawn(page, TABLE)
    page.wait_for_selector(
        f"{_panel(TABLE)} tbody tr[data-key]", state="attached", timeout=DRAWN_WAIT_MS
    )
    for _ in range(2):
        if _table_probe(page)["sort"] is not None:
            _head(page, _table_probe(page)["sort"]["column"])
    for group in _table_probe(page)["folded"]:
        _group(page, group)
    page.locator(f"{_panel(TABLE)} [data-filter]").fill("")
    scene: dict[str, Any] = read(page, "gallery/table")
    return scene


# A column's width set by its edge (WB-143).

MEANING = 1


def _grip(page: Page, view: str, column: int) -> Locator:
    return page.locator(f"{_panel(view)} thead th[data-column='{column}'] [role='separator']")


def _widths(page: Page, view: str) -> list[float]:
    found: list[float] = page.locator(f"{_panel(view)} thead th").evaluate_all(
        "(heads) => heads.map((head) => head.getBoundingClientRect().width)"
    )
    return found


def _drag_edge(page: Page, grip: Locator, by: float) -> None:
    box = grip.bounding_box()
    assert box is not None
    x, y = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
    page.mouse.move(x, y)
    page.mouse.down()
    page.mouse.move(x + by / 2, y)
    page.mouse.move(x + by, y)
    page.mouse.up()


def test_ver103_aa_a_columns_edge_dragged_sets_its_width_alone_until_the_page_is_loaded_again(
    page: Page,
) -> None:
    # A drag that moved the columns beside it, or that the next read undid, loses a reader's place.
    scene = _as_read(page)
    before = _widths(page, TABLE)
    by = 60.0 - before[MEANING]
    _drag_edge(page, _grip(page, TABLE, MEANING), by)
    dragged = _widths(page, TABLE)
    draws = _table_probe(page)["draws"]
    _write(page, "gallery/clear", {})
    page.wait_for_function(
        "([id, n]) => window.__nanopnp.probe(id).draws > n",
        arg=[TABLE, draws],
        timeout=DRAWN_WAIT_MS,
    )
    after = _widths(page, TABLE)
    # The row's words are cut, and whole in the cell's tooltip.
    cell = page.locator(f"{_panel(TABLE)} tbody tr[data-key='s0'] td").first
    cell.hover()
    expect(cell).to_have_attribute("title", scene["rows"][0][MEANING].replace("$", ""))
    assert dragged[MEANING] == pytest.approx(60.0, abs=1.0)
    for column in (0, 2, ORDER):
        assert dragged[column] == pytest.approx(before[column], abs=1.0)
    assert after == pytest.approx(dragged, abs=1.0)
    assert _table_probe(page)["sort"] is None
    page.reload()
    page.wait_for_function(READY, timeout=READY_WAIT_MS)
    _as_read(page)
    assert _widths(page, TABLE) == pytest.approx(before, abs=1.0)


MAP = _id("views:map", source="gallery/field", quantity="potential")
REVOLVED = _id("views:revolved", source="gallery/revolved", quantity="potential")
# Of the window's pixels, the share a picture may draw otherwise than the screen: a title's ellipsis
# differs in under 0.1 % of them, and no pixel of a view's canvas does
# (knowledge/07-software-stack/a-picture-of-the-window-copied-by-snapdom.md); a canvas copied blank
# differs in most. Text that the screen antialiased by subpixels would add about 2.5 %, which
# BROWSER_ARGS turns off.
WINDOW_SHARE = 0.03
CANVAS_SHARE = 0.01
# A channel's step that the eye sees, of 255.
SEEN = 16


def _pictured_as_shown(page: Page, panel: str) -> None:
    page.mouse.move(0, 0)
    screen = np.asarray(Image.open(io.BytesIO(page.screenshot())).convert("RGB")).astype(int)
    address = page.evaluate("() => window.__nanopnp.execute('gallery:picture')")
    head, data = address.split(",", 1)
    assert head == "data:image/png;base64"
    picture = np.asarray(Image.open(io.BytesIO(base64.b64decode(data))).convert("RGB")).astype(int)
    assert picture.shape == screen.shape
    seen = np.abs(picture - screen).max(axis=2) > SEEN
    assert seen.mean() < WINDOW_SHARE
    left, top, right, bottom = page.evaluate(
        "(selector) => { const b = document.querySelector(selector).getBoundingClientRect();"
        " return [b.left, b.top, b.right, b.bottom].map(Math.round); }",
        f"{panel} canvas",
    )
    rows, columns = screen.shape[:2]
    top, left, bottom, right = max(top, 0), max(left, 0), min(bottom, rows), min(right, columns)
    assert right > left and bottom > top
    assert seen[top:bottom, left:right].mean() < CANVAS_SHARE


@pytest.mark.parametrize(
    ("command", "view"),
    [("gallery:map", MAP), ("gallery:revolved", REVOLVED), ("gallery:molecule", MOLECULE)],
)
def test_ver103_y_the_windows_picture_holds_each_webgl_view_as_the_screen_shows_it(
    page: Page, command: str, view: str
) -> None:
    execute(page, command)
    _drawn(page, view, wait_ms=BUILT_WAIT_MS)
    if view == MOLECULE:
        still(page, MOLECULE)
    quiet(page)
    _pictured_as_shown(page, _panel(view))


# The bottom panel mounts a view outside the dock, whose drawings the picture asks for apart.
def test_ver103_y_the_windows_picture_holds_a_map_in_the_bottom_panel_as_the_screen_shows_it(
    page: Page,
) -> None:
    execute(page, "app:suite-gallery")
    execute(page, "app:show-bottom", {"tab": "gallery:field"})
    _drawn(page, f"bottom:{MAP}", wait_ms=BUILT_WAIT_MS)
    quiet(page)
    _pictured_as_shown(page, "[data-bottom-tab='gallery:field']")


# Below 768 px the frame stacks and the page scrolls: the picture is the part the window shows, not
# the whole page shrunk into it.
def test_ver103_y_a_scrolled_narrow_windows_picture_is_the_part_it_shows(
    page: Page, served: Served
) -> None:
    page.set_viewport_size({"width": 700, "height": 900})
    opened(page, served)
    execute(page, "gallery:map")
    _drawn(page, MAP, wait_ms=BUILT_WAIT_MS)
    page.evaluate(
        "(selector) => document.querySelector(selector).scrollIntoView({ block: 'center' })",
        f"{_panel(MAP)} canvas",
    )
    assert page.evaluate("() => document.scrollingElement.scrollTop") > 0
    quiet(page)
    _pictured_as_shown(page, _panel(MAP))
