"""VER-103 (f) to (h): the plot, the molecule and the equations draw the library's scenes."""

from __future__ import annotations

import base64
import io
import math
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
    click_residue,
    drawn_points,
    execute,
    opened,
    read,
    served,
    stands,
    still,
)

if TYPE_CHECKING:
    from playwright.sync_api import Locator, Page

    from tests.gui.gui_server import Served

__all__ = ["served"]

DRAWN_WAIT_MS = 60_000
MINUS = "\N{MINUS SIGN}"
BUILT_WAIT_MS = 120_000


def _id(kind: str, **subject: str) -> str:
    return f"{kind}?{urlencode(sorted(subject.items()))}"


MOLECULE = _id("views:molecule", source="gallery/molecule")


def _panel(view: str) -> str:
    return f'[data-view-id="{view}"]'


def _state(page: Page) -> dict[str, Any]:
    found: dict[str, Any] = page.evaluate("() => window.__nanopnp.state()")
    return found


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


def test_ver103_g_the_molecule_view_builds_its_viewer_once(page: Page) -> None:
    execute(page, "gallery:molecule")
    _drawn(page, MOLECULE, wait_ms=BUILT_WAIT_MS)
    probe = _probe(page, MOLECULE)
    assert probe["builds"] == 1
    assert probe["canvases"] == 1
    assert probe["draws"] >= 1


# What a molecule shown again may change: its mounts, and its probe's canvas and builds.
SHOWN_MOLECULE = """(id) => {
  const state = window.__nanopnp.state();
  const probe = state.probes[id] ?? {};
  return [state.mounts[id], probe.canvasCreated, probe.builds, probe.canvases];
}"""


def test_ver103_h_a_molecule_moved_hidden_and_shown_keeps_its_one_mount_and_canvas(
    page: Page,
) -> None:
    execute(page, "gallery:molecule")
    _drawn(page, MOLECULE, wait_ms=BUILT_WAIT_MS)
    before = _probe(page, MOLECULE)
    execute(page, "workspace:split-right")
    execute(page, "workspace:move-to-next")
    execute(page, "gallery:equations")
    hidden = _state(page)
    execute(page, "gallery:molecule")
    page.wait_for_function("(id) => window.__nanopnp.state().activeView === id", arg=MOLECULE)
    stands(page, SHOWN_MOLECULE, MOLECULE)
    after = _state(page)
    assert any(
        MOLECULE in group["views"] and group["active"] != MOLECULE for group in hidden["groups"]
    )
    assert after["activeView"] == MOLECULE
    assert after["mounts"][MOLECULE] == 1
    probe = after["probes"][MOLECULE]
    assert probe["canvasCreated"] == before["canvasCreated"]
    assert probe["builds"] == 1 and probe["canvases"] == 1
    assert probe["contextLost"] == 0


TABLE = _id("views:table", source="gallery/table")
RESIDUES = {"A:1", "A:2", "A:3"}
PICK_WAIT_MS = 30_000


def _write(page: Page, name: str, values: dict[str, Any]) -> None:
    page.evaluate(
        """async ([name, values]) => {
          const answer = await fetch(`api/write/${name}`, {method: 'POST',
            headers: {'Content-Type': 'application/json'}, body: JSON.stringify(values)});
          if (!answer.ok) throw new Error(await answer.text());
        }""",
        [name, values],
    )


def _molecule(page: Page) -> dict[str, Any]:
    execute(page, "gallery:molecule")
    _drawn(page, MOLECULE, wait_ms=BUILT_WAIT_MS)
    return _probe(page, MOLECULE)


def test_ver103_l_a_residue_clicked_in_the_molecule_is_written_with_its_key(page: Page) -> None:
    _write(page, "gallery/clear", {})
    _molecule(page)
    # The tiny helix, a thin strip off the canvas's middle, is clicked where the fitted view draws
    # it, once the view has stopped fitting.
    still(page, MOLECULE)
    points = drawn_points(page, MOLECULE)
    assert points
    found: list[str] = []
    for x, y in points:
        if click_residue(page, MOLECULE, x, y) is not None:
            found = read(page, "gallery/molecule")["picked"]
            break
    assert len(found) == 1
    assert found[0] in RESIDUES


def _click_as_it_reads(page: Page, *, answered: bool, turned: bool = False) -> None:
    # A click placed at the start of Mol*'s read of what it drew, and handled. The pointer's move
    # starts the read, whose fence is the sign to click at once.
    _write(page, "gallery/clear", {})
    _molecule(page)
    still(page, MOLECULE)
    x, y = drawn_points(page, MOLECULE)[0]
    before = _probe(page, MOLECULE)["clicks"]
    page.evaluate(
        """([id, x, y, answered, turned]) => {
          const canvas = document.querySelector(`[data-view-id="${id}"] canvas`);
          const context = WebGL2RenderingContext.prototype;
          if (!answered) context.clientWaitSync = () => context.TIMEOUT_EXPIRED;
          const fence = context.fenceSync;
          context.fenceSync = function (...given) {
            context.fenceSync = fence;
            queueMicrotask(() => {
              for (const [type, buttons] of [["mousedown", 1], ["mouseup", 0]]) {
                canvas.dispatchEvent(
                  new MouseEvent(type, { clientX: x, clientY: y, buttons, bubbles: true }),
                );
              }
              if (turned) {
                canvas.dispatchEvent(
                  new KeyboardEvent("keydown", { key: "ArrowRight", bubbles: true }),
                );
              }
              window.__clickedAtFence = true;
            });
            return fence.apply(this, given);
          };
        }""",
        [MOLECULE, x, y, answered, turned],
    )
    page.mouse.move(x, y)
    page.wait_for_function(
        "([id, n]) => window.__clickedAtFence && window.__nanopnp.probe(id).clicks > n",
        arg=[MOLECULE, before],
        timeout=PICK_WAIT_MS,
    )


@pytest.mark.parametrize("answered", [True, False])
def test_ver103_l_a_click_made_while_the_molecule_reads_what_it_drew_picks_its_residue(
    page: Page, answered: bool
) -> None:
    # After a redraw Mol* reads the residues under the pointer in the background, a few frames and
    # longer on a busy computer, and gives up where the graphics card does not answer. A click made
    # meanwhile found nothing, and nothing said so.
    _click_as_it_reads(page, answered=answered)
    clicked = _probe(page, MOLECULE)["clicked"]
    assert clicked in RESIDUES
    assert read(page, "gallery/molecule")["picked"] == [clicked]


def test_ver103_l_a_click_whose_molecule_turns_before_it_is_read_picks_no_other_residue(
    page: Page,
) -> None:
    # The point clicked shows another residue once the molecule has turned.
    _click_as_it_reads(page, answered=False, turned=True)
    assert _probe(page, MOLECULE)["clicked"] is None
    assert read(page, "gallery/molecule")["picked"] == []


def test_ver103_l_the_scenes_picked_residues_are_drawn_selected_with_no_file_read_again(
    page: Page,
) -> None:
    before = _molecule(page)
    asked: list[str] = []
    page.on("request", lambda request: asked.append(request.url))
    _write(page, "gallery/molecule-look", {"picked": "A:2"})
    page.wait_for_function(
        "(id) => JSON.stringify(window.__nanopnp.probe(id)?.picked) === '[\"A:2\"]'",
        arg=MOLECULE,
        timeout=PICK_WAIT_MS,
    )
    after = _probe(page, MOLECULE)
    assert after["loads"] == before["loads"]
    assert not any(url.endswith("structure.pdb") for url in asked)
    assert after["builds"] == 1


def test_ver103_l_the_molecules_bar_shows_the_scenes_texts(page: Page) -> None:
    _molecule(page)
    bar = page.locator(f"{_panel(MOLECULE)} [data-bar]")
    bar.wait_for(timeout=PICK_WAIT_MS)
    title = bar.locator(".np-views-molecule-bar-title").text_content()
    low = bar.locator("[data-end='low']").text_content()
    high = bar.locator("[data-end='high']").text_content()
    assert title == "Charge"
    assert low == f"{MINUS}1 e"
    assert high == "+1 e"


def _canvas_plot(page: Page) -> str:
    colour: str = page.evaluate(
        "() => getComputedStyle(document.documentElement).getPropertyValue('--canvas-plot').trim()"
    )
    return colour.lower()


def test_ver103_l_a_theme_background_follows_the_theme(page: Page) -> None:
    _molecule(page)
    _write(page, "gallery/molecule-look", {"background": "theme"})
    shown = {}
    for theme in ("dark", "light"):
        _write(page, "frame/setting", {"id": "theme", "value": theme})
        page.wait_for_function(
            "(theme) => document.documentElement.dataset.theme === theme", arg=theme
        )
        expected = _canvas_plot(page)
        page.wait_for_function(
            "([id, colour]) => window.__nanopnp.probe(id)?.background === colour",
            arg=[MOLECULE, expected],
            timeout=PICK_WAIT_MS,
        )
        shown[theme] = _probe(page, MOLECULE)["background"]
    _write(page, "frame/setting", {"id": "theme", "value": None})
    _write(page, "gallery/molecule-look", {})
    assert shown["dark"] != shown["light"]


SWITCH = f"{_panel(MOLECULE)} [data-switches] button[data-tool='one']"


def test_ver103_o_a_molecules_switch_pressed_is_written_and_drawn_as_the_scene_says(
    page: Page,
) -> None:
    _write(page, "gallery/clear", {})
    _molecule(page)
    button = page.locator(SWITCH)
    button.wait_for(timeout=PICK_WAIT_MS)
    before = button.get_attribute("aria-pressed")
    button.click()
    page.wait_for_function(
        "(id) => window.__nanopnp.probe(id).switches[0].on === true",
        arg=MOLECULE,
        timeout=PICK_WAIT_MS,
    )
    scene = read(page, "gallery/molecule")
    after = button.get_attribute("aria-pressed")
    _write(page, "gallery/clear", {})
    assert before == "false"
    assert scene["switches"] == [{"id": "one", "label": "One subunit", "on": True}]
    assert after == "true"


def test_ver103_o_the_molecules_keys_stand_under_its_canvas(page: Page) -> None:
    _molecule(page)
    keys = page.locator(f"{_panel(MOLECULE)} [data-keys]")
    keys.wait_for(timeout=PICK_WAIT_MS)
    texts = keys.locator(".np-views-molecule-key").all_text_contents()
    canvas = page.locator(f"{_panel(MOLECULE)} canvas").first.bounding_box()
    box = keys.bounding_box()
    scene = read(page, "gallery/molecule")
    assert texts == [each["text"] for each in scene["keys"]]
    assert canvas is not None
    assert box is not None
    assert box["y"] >= canvas["y"] + canvas["height"] - 1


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


# The molecule's camera, its views along the axis, its one strip, its empty sentence, its link and
# its picture (criterion 16; WB-06, WB-112).

MOLECULE_EMPTY = _id("views:molecule", source="gallery/molecule", empty="1")
EMPTY_READ = "**/api/read/gallery/molecule?*empty=1*"
EMPTY_SAID = "No structure yet: choose its file in Prepare structure."
AXIS_A = (-20.0, 20.0)
KEPT_A = 1e-6


def _camera(page: Page, view: str) -> dict[str, list[float]]:
    found: dict[str, list[float]] = _probe(page, view)["camera"]
    return found


def _near(a: dict[str, list[float]], b: dict[str, list[float]], within: float = KEPT_A) -> bool:
    return all(
        math.dist(a[part], b[part]) <= within * max(1.0, math.hypot(*b[part]))
        if part == "up"
        else math.dist(a[part], b[part]) <= within
        for part in ("position", "target", "up")
    )


def _loaded(page: Page, view: str, loads: int) -> None:
    page.wait_for_function(
        "([id, n]) => { const probe = window.__nanopnp.probe(id);"
        " return probe !== undefined && probe.loads > n && !probe.busy; }",
        arg=[view, loads],
        timeout=BUILT_WAIT_MS,
    )
    still(page, view)


def _turned(page: Page, view: str) -> dict[str, list[float]]:
    page.locator(f"{_panel(view)} .np-views-strip button[data-tool='turn-left']").click()
    page.locator(f"{_panel(view)} .np-views-strip button[data-tool='turn-up']").click()
    still(page, view)
    return _camera(page, view)


def test_ver103_w_a_molecule_keeps_its_camera_through_a_new_look_of_the_same_framing(
    page: Page,
) -> None:
    _write(page, "gallery/clear", {})
    loads = _molecule(page)["loads"]
    still(page, MOLECULE)
    turned = _turned(page, MOLECULE)
    _write(page, "gallery/molecule-look", {"representation": "ball_and_stick"})
    _loaded(page, MOLECULE, loads)
    after = _camera(page, MOLECULE)
    _write(page, "gallery/clear", {})
    assert _near(after, turned)


def test_ver103_w_a_molecule_fits_again_once_its_framing_changes(page: Page) -> None:
    # The camera a molecule opened afresh stands at is the scene's fit.
    _close(page, "gallery:molecule", MOLECULE)
    execute(page, "gallery:molecule")
    _loaded(page, MOLECULE, 0)
    fitted = _camera(page, MOLECULE)
    turned = _turned(page, MOLECULE)
    _write(page, "gallery/refile", {})
    page.wait_for_function(
        """([id, turned]) => {
          const now = window.__nanopnp.probe(id).camera.position;
          return Math.hypot(...now.map((value, k) => value - turned[k])) > 1e-3;
        }""",
        arg=[MOLECULE, turned["position"]],
        timeout=BUILT_WAIT_MS,
    )
    still(page, MOLECULE)
    after = _camera(page, MOLECULE)
    assert not _near(after, turned)
    assert _near(after, fitted, 1e-3)


def _tool_of(page: Page, view: str, tool: str) -> None:
    page.locator(f"{_panel(view)} .np-views-strip button[data-tool='{tool}']").click()


def test_ver103_w_top_stands_the_camera_on_the_axis_on_the_cis_side(page: Page) -> None:
    _molecule(page)
    still(page, MOLECULE)
    before = _camera(page, MOLECULE)
    _tool_of(page, MOLECULE, "top")
    still(page, MOLECULE)
    camera = _camera(page, MOLECULE)
    _tool_of(page, MOLECULE, "fit")
    middle = sum(AXIS_A) / 2
    away = math.dist(before["position"], before["target"])
    assert camera["target"] == pytest.approx([0.0, 0.0, middle], abs=KEPT_A)
    assert camera["position"][:2] == pytest.approx([0.0, 0.0], abs=KEPT_A)
    assert camera["position"][2] > middle
    assert math.dist(camera["position"], camera["target"]) == pytest.approx(away, rel=1e-9)


def test_ver103_w_the_scenes_switches_stand_in_the_tools_one_strip(page: Page) -> None:
    _molecule(page)
    page.locator(SWITCH).wait_for(timeout=PICK_WAIT_MS)
    strips = page.evaluate(
        """(selector) => [...document.querySelectorAll(selector)].map((strip) =>
          [...strip.children].map((each) =>
            each.matches('[role=separator]') ? '|' : each.dataset.tool))""",
        f"{_panel(MOLECULE)} .np-views-strip",
    )
    (tools,) = strips
    assert tools[:7] == [
        "turn-left",
        "turn-right",
        "turn-up",
        "turn-down",
        "zoom-in",
        "zoom-out",
        "fit",
    ]
    assert tools[-2:] == ["|", "one"]


def _close(page: Page, command: str, view: str) -> None:
    if view not in _state(page)["mounts"] or _state(page)["mounts"][view] == 0:
        return
    if not page.locator(_panel(view)).count():
        return
    execute(page, command)
    page.wait_for_function("(id) => window.__nanopnp.state().activeView === id", arg=view)
    execute(page, "workspace:close-view")
    page.wait_for_selector(_panel(view), state="detached", timeout=DRAWN_WAIT_MS)


def test_ver103_w_an_empty_scene_shows_its_sentence_in_place_of_the_canvas(page: Page) -> None:
    execute(page, "gallery:molecule-empty")
    _drawn(page, MOLECULE_EMPTY, wait_ms=BUILT_WAIT_MS)
    said = page.locator(f"{_panel(MOLECULE_EMPTY)} [data-empty]")
    said.wait_for(timeout=PICK_WAIT_MS)
    text = said.text_content()
    canvas = page.locator(f"{_panel(MOLECULE_EMPTY)} canvas").first.is_visible()
    _close(page, "gallery:molecule-empty", MOLECULE_EMPTY)
    assert text == EMPTY_SAID
    assert not canvas


def test_ver103_x_two_molecules_pinned_by_link_share_the_camera_moved_in_either(
    page: Page,
) -> None:
    _close(page, "gallery:molecule-empty", MOLECULE_EMPTY)

    def whole(route: Any) -> None:  # noqa: ANN401 - Playwright's route
        route.continue_(url=route.request.url.replace("empty=1", "empty="))

    # A second molecule: the empty one, read whole.
    page.route(EMPTY_READ, whole)
    try:
        execute(page, "gallery:molecule-empty")
        _drawn(page, MOLECULE_EMPTY, wait_ms=BUILT_WAIT_MS)
        still(page, MOLECULE_EMPTY)
        _tool_of(page, MOLECULE_EMPTY, "link")
        _molecule(page)
        still(page, MOLECULE)
        _tool_of(page, MOLECULE, "link")
        moved_here = _turned(page, MOLECULE)
        page.wait_for_function(
            "([a, b]) => { const p = window.__nanopnp.state().probes;"
            " return JSON.stringify(p[a].camera) === JSON.stringify(p[b].camera); }",
            arg=[MOLECULE, MOLECULE_EMPTY],
            timeout=PICK_WAIT_MS,
        )
        followed = _camera(page, MOLECULE_EMPTY)
        execute(page, "gallery:molecule-empty")
        moved_there = _turned(page, MOLECULE_EMPTY)
        execute(page, "gallery:molecule")
        page.wait_for_function(
            "([a, b]) => { const p = window.__nanopnp.state().probes;"
            " return JSON.stringify(p[a].camera) === JSON.stringify(p[b].camera); }",
            arg=[MOLECULE, MOLECULE_EMPTY],
            timeout=PICK_WAIT_MS,
        )
        back = _camera(page, MOLECULE)
        _tool_of(page, MOLECULE, "link")
    finally:
        _close(page, "gallery:molecule-empty", MOLECULE_EMPTY)
        page.unroute(EMPTY_READ, whole)
    assert _near(followed, moved_here)
    assert _near(back, moved_there)


def test_ver103_x_a_molecules_save_png_is_a_picture_of_its_canvas(page: Page) -> None:
    _molecule(page)
    still(page, MOLECULE)
    size = page.evaluate(
        "(selector) => { const c = document.querySelector(selector); return [c.width, c.height]; }",
        f"{_panel(MOLECULE)} canvas",
    )
    with page.expect_download() as info:
        _tool_of(page, MOLECULE, "save-png")
    image = Image.open(info.value.path())
    assert image.format == "PNG"
    assert list(image.size) == size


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


def _pictured_as_shown(page: Page, view: str) -> None:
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
        f"{_panel(view)} canvas",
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
    _pictured_as_shown(page, view)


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
    _pictured_as_shown(page, MAP)
