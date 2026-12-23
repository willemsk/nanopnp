"""VER-103 (f) to (h): the plot, the molecule and the equations draw the library's scenes."""

from __future__ import annotations

import base64
import csv
import io
import math
from pathlib import Path
from typing import TYPE_CHECKING, Any
from urllib.parse import urlencode
from xml.etree import ElementTree

import numpy as np
import pytest
from PIL import Image
from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import expect

from nanopnp.api.results import RunData
from nanopnp.gui.workbench.interface import Look
from nanopnp.gui.workbench.scenes import BOUNDARY, display_of, revolved
from nanopnp.plot.data import axial_cutline
from tests.gui.gui_server import quiet, until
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
    from playwright.sync_api import BrowserContext, Locator, Page, Route

    from tests.gui.gui_server import Served

__all__ = ["served"]

DRAWN_WAIT_MS = 60_000
MINUS = "\N{MINUS SIGN}"
BUILT_WAIT_MS = 120_000


def _id(kind: str, **subject: str) -> str:
    return f"{kind}?{urlencode(sorted(subject.items()))}"


CUT = _id("views:plot", source="gallery/cut", quantity="potential", cut="c1")
ELECTROLYTE = _id("views:plot", source="gallery/chart", which="electrolyte")
MOLECULE = _id("views:molecule", source="gallery/molecule")
EQUATIONS = _id("views:equations", source="gallery/equations")
MUTED = _id("views:plot", source="gallery/chart", which="muted")
STEPS = _id("views:plot", source="gallery/steps")
TURNED = _id("views:revolved", source="gallery/revolved", quantity="c_Na+_mol_m3")
# The grey a part the field does not map takes on the light theme's canvas, #b4b4b4.
LIGHT_GREY = [0xB4 / 255] * 3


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


def _graph(page: Page, view: str) -> dict[str, Any]:
    found: dict[str, Any] = page.evaluate(
        """(id) => {
          const panel = [...document.querySelectorAll("[data-view-id]")]
            .find((node) => node.dataset.viewId === id);
          const graph = panel.querySelector('.js-plotly-plot');
          return {
            data: graph.data.map((trace) => ({ x: trace.x, y: trace.y, shape: trace.line?.shape })),
            layout: JSON.parse(JSON.stringify(graph.layout)),
            ticks: Object.fromEntries(
              [...graph.querySelectorAll(".cartesianlayer .subplot")].flatMap((subplot) => {
                const [x, y] = [...subplot.classList].find((name) => name !== "subplot").split("y");
                const texts = (axis) =>
                  [...subplot.querySelectorAll(`.${axis}axislayer-above .${axis}tick text`)]
                    .map((node) => node.textContent);
                return [[x.replace("x", "xaxis"), texts("x")], [`yaxis${y}`, texts("y")]];
              }),
            ),
          };
        }""",
        view,
    )
    return found


# The plugin's page, opened on the shared views: each test here takes it by the plugin's name.
@pytest.fixture
def page(page: Page, served: Served) -> Page:
    found, errors, _asked = opened(page, served)
    assert errors == []
    return found


def test_ver103_f_the_plot_along_the_cut_holds_the_librarys_cutline(page: Page) -> None:
    execute(page, "gallery:cut")
    _drawn(page, CUT)
    run = Path(read(page, "gallery/run"))
    fields = RunData.open(run).fields()
    assert fields is not None
    _unit, factor = display_of("potential")
    z_nm, values = axial_cutline(fields, "potential", r_nm=0.0)
    expected = np.where(np.isfinite(values), values * factor, np.nan)
    trace = _graph(page, CUT)["data"][0]
    shown = np.array([math.nan if y is None else y for y in trace["y"]], dtype=np.float64)
    scale = float(np.nanmax(np.abs(expected)))
    assert np.array_equal(np.isnan(shown), np.isnan(expected))
    assert np.allclose(trace["x"], z_nm, rtol=0.0, atol=1e-12 * float(np.max(np.abs(z_nm))))
    assert np.nanmax(np.abs(shown - expected)) <= 1e-12 * scale


def test_ver103_f_the_cuts_table_holds_the_same_values_in_the_servers_text(page: Page) -> None:
    execute(page, "gallery:cut")
    _drawn(page, CUT)
    page.locator(f"{_panel(CUT)} .np-views-strip button[data-tool='table']").click()
    page.wait_for_selector(f"{_panel(CUT)} .np-views-plot-table tbody tr", timeout=DRAWN_WAIT_MS)
    cells = page.evaluate(
        """(selector) => [...document.querySelectorAll(selector)].map((row) =>
          [...row.querySelectorAll('td')].map((cell) => ({
            value: cell.dataset.value === undefined ? null : Number(cell.dataset.value),
            text: cell.textContent,
          })))""",
        f"{_panel(CUT)} .np-views-plot-table tbody tr",
    )
    scene = read(page, "gallery/cut", {"quantity": "potential", "cut": "c1"})
    assert cells == scene["table"]["rows"]
    trace = _graph(page, CUT)["data"][0]
    assert [row[1]["value"] for row in cells] == trace["y"]
    assert [row[0]["value"] for row in cells] == trace["x"]


def test_ver103_f_a_square_root_axis_is_ticked_in_its_own_units(page: Page) -> None:
    execute(page, "gallery:electrolyte")
    _drawn(page, ELECTROLYTE)
    scene = read(page, "gallery/chart", {"which": "electrolyte"})
    graph = _graph(page, ELECTROLYTE)
    found = [
        (index, axis)
        for index, panel in enumerate(scene["panels"])
        for axis in ("x", "y")
        if panel[axis]["scale"] == "sqrt"
    ]
    assert found
    for index, axis in found:
        name = f"{axis}axis{'' if index == 0 else index + 1}"
        layout = graph["layout"][name]
        values = [float(text.replace(MINUS, "-")) for text in layout["ticktext"]]
        assert len(values) >= 2
        assert layout["tickvals"] == pytest.approx(
            [math.copysign(math.sqrt(abs(value)), value) for value in values], rel=1e-12
        )
        assert graph["ticks"][name]
        assert set(graph["ticks"][name]) <= set(layout["ticktext"])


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


def _turned_camera(page: Page) -> dict[str, Any]:
    found: dict[str, Any] = _probe(page, TURNED)["camera"]
    return found


def _turned_open(page: Page) -> None:
    # The view may have drawn before in this page and been closed since: its own probe says it drew.
    execute(page, "gallery:revolved-sodium")
    _turned_frames(page, 0)


def _turned_frames(page: Page, after: int) -> None:
    page.wait_for_function(
        "([id, n]) => (window.__nanopnp.probe(id)?.frames ?? 0) > n",
        arg=[TURNED, after],
        timeout=DRAWN_WAIT_MS,
    )


def test_ver112_d_the_revolution_draws_each_part_of_the_librarys_scene(page: Page) -> None:
    # A part dropped, drawn from the wrong array or coloured by the bar where the field does not
    # map it differs from the scene the library builds over the same run.
    _turned_open(page)
    data = RunData.open(Path(read(page, "gallery/run")))
    fields = data.fields()
    assert fields is not None
    scene = revolved(fields, "c_Na+_mol_m3", look=Look(), mesh=data.mesh())
    probe = _probe(page, TURNED)
    parts = scene.head["parts"]
    assert [part["id"] for part in probe["parts"]] == [part["id"] for part in parts]
    for drawn, part in zip(probe["parts"], parts, strict=True):
        assert drawn["triangles"] == len(scene.arrays[part["triangles"]]), part["id"]
        assert drawn["mapped"] == (part["values"] is not None)
        assert drawn["shown"] and drawn["opacity"] == 1.0
        if not drawn["mapped"]:
            assert drawn["colours"] == pytest.approx(LIGHT_GREY)
    assert {part["id"] for part in probe["parts"] if not part["mapped"]} >= {BOUNDARY}
    assert any(part["mapped"] for part in probe["parts"])
    assert probe["frames"] >= 1 and probe["contextLost"] == 0


def test_ver112_d_the_revolutions_keys_turn_and_zoom_it_and_0_fits_it_again(page: Page) -> None:
    _turned_open(page)
    holder = page.locator(f"{_panel(TURNED)} .np-revolved")
    holder.press("0")
    fitted = _turned_camera(page)
    for key in ("ArrowRight", "ArrowUp"):
        frames = _probe(page, TURNED)["frames"]
        holder.press(key)
        _turned_frames(page, frames)
        turned = _turned_camera(page)
        assert not np.allclose(turned["position"], fitted["position"]), key
        assert np.allclose(turned["focal"], fitted["focal"]), key
    frames = _probe(page, TURNED)["frames"]
    holder.press("+")
    _turned_frames(page, frames)
    assert _turned_camera(page)["angle"] < fitted["angle"]
    frames = _probe(page, TURNED)["frames"]
    holder.press("0")
    _turned_frames(page, frames)
    again = _turned_camera(page)
    assert np.allclose(again["position"], fitted["position"], rtol=1e-6)
    assert again["angle"] == pytest.approx(fitted["angle"])


def test_ver103_g_the_equations_view_draws_each_block_with_mathml(page: Page) -> None:
    execute(page, "gallery:equations")
    _drawn(page, EQUATIONS)
    scene = read(page, "gallery/equations")
    shown = page.evaluate(
        """(selector) => [...document.querySelectorAll(selector)].map((block) => ({
          id: block.dataset.block,
          mathml: block.querySelectorAll(":scope > .np-views-equation-math math").length,
          errors: block.querySelectorAll(".katex-error, [data-error]").length,
        }))""",
        f"{_panel(EQUATIONS)} .np-views-equation",
    )
    assert scene["blocks"]
    assert [each["id"] for each in shown] == [each["id"] for each in scene["blocks"]]
    assert all(each["mathml"] == 1 and each["errors"] == 0 for each in shown)


# Each trace's name and opacity, and each entry of the key with its text and its swatch's opacity.
TRACES_AND_KEY = """(id) => {
  const panel = [...document.querySelectorAll("[data-view-id]")]
    .find((node) => node.dataset.viewId === id);
  const graph = panel.querySelector(".js-plotly-plot");
  return {
    traces: graph.data.map((trace) => ({ name: trace.name, opacity: trace.opacity ?? 1 })),
    key: [...graph.querySelectorAll(".legend .traces")].map((entry) => ({
      text: entry.querySelector(".legendtext")?.textContent ?? "",
      opacity: Number(getComputedStyle(entry.querySelector(".layers") ?? entry).opacity),
    })),
  };
}"""


def test_ver118_p_a_muted_series_is_drawn_faded_and_its_key_says_not_applied(
    page: Page,
) -> None:
    execute(page, "gallery:muted")
    _drawn(page, MUTED)
    scene = read(page, "gallery/chart", {"which": "muted"})
    muted = [each["label"] for each in scene["series"] if each.get("muted")]
    applied = [each["label"] for each in scene["series"] if not each.get("muted")]
    found = page.evaluate(TRACES_AND_KEY, MUTED)
    faded = {each["name"]: each["opacity"] for each in found["traces"]}
    keyed = {each["text"]: each["opacity"] for each in found["key"]}
    assert muted
    assert all(label.endswith("not applied") for label in muted)
    assert all(faded[label] == pytest.approx(0.35) for label in muted)
    assert all(faded[label] == 1 for label in applied)
    assert all(label in keyed for label in muted)
    assert all(keyed[label] < 1 for label in muted)


def test_ver118_p_an_unverified_block_draws_its_mark_named_by_its_sentence(page: Page) -> None:
    execute(page, "gallery:equations")
    _drawn(page, EQUATIONS)
    scene = read(page, "gallery/equations")
    marked = [each for each in scene["blocks"] if each["unverified"]]
    assert len(marked) == 1
    block = page.locator(f"{_panel(EQUATIONS)} [data-block='{marked[0]['id']}']")
    names = marked[0]["unverified"]
    words = f"No analytic case verifies {names[0]}."
    mark = block.get_by_role("note", name=words)
    expect(mark).to_have_text("Unverified")
    expect(mark).to_have_attribute("title", words)
    assert page.locator(f"{_panel(EQUATIONS)} [data-unverified]").count() == 1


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


def test_ver103_k_a_stepped_series_is_drawn_flat_over_each_interval(page: Page) -> None:
    execute(page, "gallery:steps")
    _drawn(page, STEPS)
    scene = read(page, "gallery/steps")
    (series,) = scene["series"]
    trace = _graph(page, STEPS)["data"][0]
    assert series["steps"] is True
    assert series["y"][-1] is None
    assert trace["shape"] == "hv"
    assert trace["x"] == series["x"]
    # Each value holds from its x to the next; the last interval's value stands at its closing x.
    assert trace["y"] == [*series["y"][:-1], series["y"][-2]]


def test_ver103_k_a_stepped_series_table_has_a_row_per_interval(page: Page) -> None:
    execute(page, "gallery:steps")
    _drawn(page, STEPS)
    page.locator(f"{_panel(STEPS)} .np-views-strip button[data-tool='table']").click()
    page.wait_for_selector(f"{_panel(STEPS)} .np-views-plot-table tbody tr", timeout=DRAWN_WAIT_MS)
    cells = page.evaluate(
        """(selector) => [...document.querySelectorAll(selector)].map((row) =>
          [...row.querySelectorAll('td')].map((cell) =>
            cell.dataset.value === undefined ? null : Number(cell.dataset.value)))""",
        f"{_panel(STEPS)} .np-views-plot-table tbody tr",
    )
    (series,) = read(page, "gallery/steps")["series"]
    assert len(cells) == len(series["x"]) - 1
    assert [row[0] for row in cells] == series["x"][:-1]
    assert [row[1] for row in cells] == series["y"][:-1]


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


def _table(page: Page) -> None:
    execute(page, "gallery:table")
    _drawn(page, TABLE)
    page.wait_for_selector(f"{_panel(TABLE)} tbody tr[data-key]", timeout=DRAWN_WAIT_MS)


def _row_picked(page: Page, key: str) -> None:
    page.wait_for_selector(
        f"{_panel(TABLE)} tbody tr[data-key='{key}'][data-picked]", timeout=PICK_WAIT_MS
    )


def test_ver103_m_a_tables_row_clicked_is_written_with_its_key_and_drawn_picked(
    page: Page,
) -> None:
    _write(page, "gallery/clear", {})
    _table(page)
    page.locator(f"{_panel(TABLE)} tbody tr[data-key='s1'] td").first.click()
    _row_picked(page, "s1")
    scene = read(page, "gallery/table")
    marked = page.locator(f"{_panel(TABLE)} tbody tr[data-picked]").count()
    assert scene["picked"] == ["s1"]
    assert marked == 1


def test_ver103_m_a_tables_row_reached_by_the_arrows_and_entered_is_written(page: Page) -> None:
    _write(page, "gallery/clear", {})
    _table(page)
    page.locator(f"{_panel(TABLE)} .np-views-table-body").focus()
    page.keyboard.press("ArrowDown")
    page.keyboard.press("ArrowDown")
    page.keyboard.press("Enter")
    _row_picked(page, "s1")
    assert read(page, "gallery/table")["picked"] == ["s1"]


def test_ver103_m_a_number_typed_and_entered_is_written_picking_nothing_and_escape_writes_none(
    page: Page,
) -> None:
    # A box whose Enter picks its row, or whose Escape still writes the text, sends what the user
    # took back.
    _write(page, "gallery/clear", {})
    _table(page)
    box = page.locator(f"{_panel(TABLE)} tbody tr[data-key='s1'] input[data-field='order']")
    box.fill("12.5")
    box.press("Enter")
    page.wait_for_selector(
        f"{_panel(TABLE)} tbody tr[data-key='s1'] input[data-read='12.5']", timeout=PICK_WAIT_MS
    )
    entered = read(page, "gallery/table")
    box.fill("99")
    box.press("Escape")
    expect(box).to_have_value("12.5")
    quiet(page)
    escaped = read(page, "gallery/table")["rows"][1][3]
    shown = box.input_value()
    _write(page, "gallery/clear", {})
    assert entered["rows"][1][3] == "12.5"
    assert entered["picked"] == []
    assert (escaped, shown) == ("12.5", "12.5")


def test_ver103_m_the_filter_leaves_the_rows_that_hold_each_typed_word(page: Page) -> None:
    _table(page)
    scene = read(page, "gallery/table")
    word = scene["rows"][0][1].split()[0]
    box = page.locator(f"{_panel(TABLE)} [data-filter]")
    box.fill(word)
    kept = page.evaluate(
        """(selector) => [...document.querySelectorAll(selector)]
          .filter((row) => !row.hidden).map((row) => row.dataset.key)""",
        f"{_panel(TABLE)} tbody tr:not(.np-views-group)",
    )
    count = page.locator(f"{_panel(TABLE)} [data-count]").text_content()
    box.fill("")
    expected = [
        key
        for key, row in zip(scene["keys"], scene["rows"], strict=True)
        if word.lower() in " ".join(row).lower()
    ]
    assert kept == expected
    assert 0 < len(kept) <= len(scene["rows"])
    assert count == f"{len(kept)} of {len(scene['rows'])} rows"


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


# The plot's zoom, pan, key, copies and saves (WB-85, WB-112).

IV = _id("views:plot", source="gallery/chart", which="iv")
# The I-V chart, read through the page with a second series beside its first and the gallery's
# topic, so that a key stands over two entries and a write makes the view read again.
IV_READ = "**/api/read/gallery/chart?which=iv*"
SECOND = {"id": "iv-twice", "label": "Twice the current", "colour": "#d62728"}
DRAG_STEPS = 8
WHEEL_DELTA_PX = -240


def _keyed(page: Page) -> None:
    if getattr(page, "_keyed", False):
        return

    def twice(route: Any) -> None:  # noqa: ANN401 - Playwright's route
        answer = route.fetch()
        body = answer.json()
        scene = body["value"]
        (first,) = scene["series"]
        doubled = [None if y is None else 2 * y for y in first["y"]]
        scene["series"].append({**first, **SECOND, "y": doubled})
        scene["topics"] = ["gallery:marks"]
        route.fulfill(response=answer, json=body)

    page.route(IV_READ, twice)
    page._keyed = True  # type: ignore[attr-defined]


def _plot_probe(page: Page, view: str) -> dict[str, Any]:
    return _probe(page, view)


def _drew(page: Page, view: str, draws: int) -> None:
    page.wait_for_function(
        "([id, n]) => (window.__nanopnp.probe(id)?.draws ?? 0) > n",
        arg=[view, draws],
        timeout=DRAWN_WAIT_MS,
    )


def _tool(page: Page, view: str, tool: str) -> None:
    draws = _plot_probe(page, view)["draws"]
    page.locator(f"{_panel(view)} .np-views-strip button[data-tool='{tool}']").click()
    _drew(page, view, draws)


def _laid_out(page: Page, view: str, axis: str = "xaxis") -> list[float]:
    found: list[float] = page.evaluate(
        """([id, axis]) => {
          const panel = [...document.querySelectorAll("[data-view-id]")]
            .find((node) => node.dataset.viewId === id);
          return [...panel.querySelector('.js-plotly-plot')._fullLayout[axis].range];
        }""",
        [view, axis],
    )
    return found


def _area(page: Page, view: str) -> dict[str, float]:
    found: dict[str, float] = page.evaluate(
        """(id) => {
          const panel = [...document.querySelectorAll("[data-view-id]")]
            .find((node) => node.dataset.viewId === id);
          const graph = panel.querySelector('.js-plotly-plot');
          const box = graph.getBoundingClientRect();
          const x = graph._fullLayout.xaxis;
          const y = graph._fullLayout.yaxis;
          return {left: box.left + x._offset, top: box.top + y._offset,
            width: x._length, height: y._length};
        }""",
        view,
    )
    return found


def _fitted(page: Page, view: str) -> tuple[list[float], list[float]]:
    execute(page, "gallery:cut" if view == CUT else "gallery:iv")
    _drawn(page, view)
    _tool(page, view, "fit")
    _tool(page, view, "zoom-box")
    return _laid_out(page, view), _laid_out(page, view, "yaxis")


def _drag(page: Page, start: tuple[float, float], end: tuple[float, float]) -> None:
    page.mouse.move(*start)
    page.mouse.down()
    page.mouse.move(*end, steps=DRAG_STEPS)
    page.mouse.up()


def _kept(page: Page, view: str, axis: str = "xaxis") -> None:
    page.wait_for_function(
        "([id, axis]) => window.__nanopnp.probe(id)?.ranges?.[axis] !== undefined",
        arg=[view, axis],
        timeout=DRAWN_WAIT_MS,
    )


def test_ver103_u_a_drag_across_a_plot_zooms_its_panel_to_the_box_drawn(page: Page) -> None:
    x0, y0 = _fitted(page, CUT)
    area = _area(page, CUT)
    left, right = area["left"] + 0.3 * area["width"], area["left"] + 0.6 * area["width"]
    high, low = area["top"] + 0.25 * area["height"], area["top"] + 0.75 * area["height"]
    _drag(page, (left, high), (right, low))
    _kept(page, CUT, "yaxis")
    x1, y1 = _laid_out(page, CUT), _laid_out(page, CUT, "yaxis")
    kept = _plot_probe(page, CUT)["ranges"]
    pixel_x = (x0[1] - x0[0]) / area["width"]
    pixel_y = (y0[1] - y0[0]) / area["height"]
    assert x1[0] == pytest.approx(x0[0] + 0.3 * (x0[1] - x0[0]), abs=pixel_x)
    assert x1[1] == pytest.approx(x0[0] + 0.6 * (x0[1] - x0[0]), abs=pixel_x)
    assert y1[1] == pytest.approx(y0[1] - 0.25 * (y0[1] - y0[0]), abs=pixel_y)
    assert y1[0] == pytest.approx(y0[1] - 0.75 * (y0[1] - y0[0]), abs=pixel_y)
    assert kept["xaxis"] == x1
    assert kept["yaxis"] == y1


def test_ver103_u_shift_and_a_drag_pans_the_plot(page: Page) -> None:
    x0, _y0 = _fitted(page, CUT)
    area = _area(page, CUT)
    middle = area["top"] + 0.5 * area["height"]
    start = area["left"] + 0.6 * area["width"]
    page.keyboard.down("Shift")
    _drag(page, (start, middle), (start - 0.2 * area["width"], middle))
    page.keyboard.up("Shift")
    _kept(page, CUT)
    x1 = _laid_out(page, CUT)
    pixel = (x0[1] - x0[0]) / area["width"]
    assert x1[1] - x1[0] == pytest.approx(x0[1] - x0[0], rel=1e-9)
    assert x1[0] == pytest.approx(x0[0] + 0.2 * (x0[1] - x0[0]), abs=pixel)


def test_ver103_u_the_wheel_zooms_the_plot(page: Page) -> None:
    x0, _y0 = _fitted(page, CUT)
    area = _area(page, CUT)
    page.mouse.move(area["left"] + 0.5 * area["width"], area["top"] + 0.5 * area["height"])
    page.mouse.wheel(0, WHEEL_DELTA_PX)
    _kept(page, CUT)
    x1 = _laid_out(page, CUT)
    assert x0[0] < x1[0] < x1[1] < x0[1]


def test_ver103_u_a_read_keeps_the_plots_zoom(page: Page) -> None:
    x0, _y0 = _fitted(page, CUT)
    _tool(page, CUT, "zoom-in")
    zoomed = _laid_out(page, CUT)
    draws = _plot_probe(page, CUT)["draws"]
    _write(page, "gallery/clear", {})
    _drew(page, CUT, draws)
    after = _laid_out(page, CUT)
    assert zoomed[1] - zoomed[0] < x0[1] - x0[0]
    assert after == zoomed


def test_ver103_u_fit_gives_back_the_scenes_range(page: Page) -> None:
    x0, y0 = _fitted(page, CUT)
    _tool(page, CUT, "zoom-in")
    _tool(page, CUT, "fit")
    assert (_laid_out(page, CUT), _laid_out(page, CUT, "yaxis")) == (x0, y0)
    assert _plot_probe(page, CUT)["ranges"] == {}


def test_ver103_u_a_double_click_gives_back_the_scenes_range(page: Page) -> None:
    x0, y0 = _fitted(page, CUT)
    _tool(page, CUT, "zoom-in")
    area = _area(page, CUT)
    draws = _plot_probe(page, CUT)["draws"]
    page.mouse.dblclick(area["left"] + 0.5 * area["width"], area["top"] + 0.5 * area["height"])
    _drew(page, CUT, draws)
    page.wait_for_function(
        "(id) => Object.keys(window.__nanopnp.probe(id).ranges).length === 0",
        arg=CUT,
        timeout=DRAWN_WAIT_MS,
    )
    assert (_laid_out(page, CUT), _laid_out(page, CUT, "yaxis")) == (x0, y0)


def _visible(page: Page, view: str) -> list[Any]:
    found: list[Any] = page.evaluate(
        """(id) => {
          const panel = [...document.querySelectorAll("[data-view-id]")]
            .find((node) => node.dataset.viewId === id);
          return panel.querySelector('.js-plotly-plot').data.map((trace) => trace.visible ?? true);
        }""",
        view,
    )
    return found


def _shown_again(page: Page) -> None:
    _keyed(page)
    execute(page, "gallery:iv")
    _drawn(page, IV)
    page.wait_for_selector(f"{_panel(IV)} .legend .traces", timeout=DRAWN_WAIT_MS)
    if any(each != True for each in _visible(page, IV)):  # noqa: E712 - Plotly's visible is true or a word
        page.locator(f"{_panel(IV)} .legend .traces").first.dblclick()
        page.wait_for_function(
            "(id) => window.__nanopnp.probe(id).hidden.length === 0",
            arg=IV,
            timeout=DRAWN_WAIT_MS,
        )


def test_ver103_u_a_legend_entry_clicked_hides_its_series_which_a_read_keeps_hidden(
    page: Page,
) -> None:
    _shown_again(page)
    page.locator(f"{_panel(IV)} .legend .traces").nth(1).click()
    page.wait_for_function(
        "(id) => window.__nanopnp.probe(id).hidden.length === 1",
        arg=IV,
        timeout=DRAWN_WAIT_MS,
    )
    draws = _plot_probe(page, IV)["draws"]
    _write(page, "gallery/clear", {})
    _drew(page, IV, draws)
    hidden = _plot_probe(page, IV)["hidden"]
    visible = _visible(page, IV)
    _shown_again(page)
    assert hidden == [SECOND["id"]]
    assert visible == [True, "legendonly"]


def test_ver103_u_a_legend_entry_double_clicked_leaves_its_series_alone_shown(page: Page) -> None:
    _shown_again(page)
    page.locator(f"{_panel(IV)} .legend .traces").nth(1).dblclick()
    page.wait_for_function(
        "(id) => window.__nanopnp.probe(id).hidden.length === 1",
        arg=IV,
        timeout=DRAWN_WAIT_MS,
    )
    hidden = _plot_probe(page, IV)["hidden"]
    visible = _visible(page, IV)
    _shown_again(page)
    assert hidden == ["iv"]
    assert visible == ["legendonly", True]


def test_ver103_u_after_the_dark_theme_the_plot_draws_on_the_dark_canvas(page: Page) -> None:
    execute(page, "gallery:cut")
    _drawn(page, CUT)
    _write(page, "frame/setting", {"id": "theme", "value": "dark"})
    page.wait_for_function("() => document.documentElement.dataset.theme === 'dark'")
    dark = _canvas_plot(page)
    page.wait_for_function(
        """([id, colour]) => {
          const panel = [...document.querySelectorAll("[data-view-id]")]
            .find((node) => node.dataset.viewId === id);
          const layout = panel.querySelector('.js-plotly-plot').layout;
          return layout.paper_bgcolor.toLowerCase() === colour;
        }""",
        arg=[CUT, dark],
        timeout=DRAWN_WAIT_MS,
    )
    _write(page, "frame/setting", {"id": "theme", "value": None})
    page.wait_for_function("() => document.documentElement.dataset.theme !== 'dark'")
    assert dark != _canvas_plot(page)


def _copied(page: Page, view: str, tool: str) -> str:
    page.context.grant_permissions(["clipboard-read", "clipboard-write"])
    page.evaluate("() => navigator.clipboard.writeText('')")
    page.locator(f"{_panel(view)} .np-views-strip button[data-tool='{tool}']").click()
    # A function waited for that returns a promise is met at once: the clipboard is polled.
    clipboard = "() => navigator.clipboard.readText()"
    until(lambda: page.evaluate(clipboard) != "", "the text on the clipboard")
    text: str = page.evaluate(clipboard)
    return text


def test_ver103_x_a_plots_copy_csv_holds_its_columns_and_each_value_whole(page: Page) -> None:
    execute(page, "gallery:cut")
    _drawn(page, CUT)
    text = _copied(page, CUT, "copy-csv")
    scene = read(page, "gallery/cut", {"quantity": "potential", "cut": "c1"})
    head, *rows = list(csv.reader(io.StringIO(text, newline="")))
    assert text.endswith("\r\n")
    assert head == scene["table"]["columns"]
    assert len(rows) == len(scene["table"]["rows"])
    for row, cells in zip(rows, scene["table"]["rows"], strict=True):
        for field, cell in zip(row, cells, strict=True):
            assert (float(field) if cell["value"] is not None else field) == (
                cell["value"] if cell["value"] is not None else cell["text"]
            )


def test_ver103_x_a_plots_copy_latex_holds_a_table_of_the_servers_texts(page: Page) -> None:
    execute(page, "gallery:cut")
    _drawn(page, CUT)
    text = _copied(page, CUT, "copy-latex")
    scene = read(page, "gallery/cut", {"quantity": "potential", "cut": "c1"})
    lines = text.strip().split("\n")
    columns = scene["table"]["columns"]
    assert lines[0] == "\\begin{tabular}{" + "l" * len(columns) + "}"
    assert lines[1] == " & ".join(_latex(each) for each in columns) + " \\\\"
    assert lines[2] == "\\hline"
    assert lines[3:-1] == [
        " & ".join(_latex(cell["text"]) for cell in row) + " \\\\" for row in scene["table"]["rows"]
    ]
    assert lines[-1] == "\\end{tabular}"


# LaTeX's special characters outside mathematics, as a text writes each.
LATEX = {
    "\\": "\\textbackslash{}",
    "^": "\\textasciicircum{}",
    "~": "\\textasciitilde{}",
    **{each: f"\\{each}" for each in "{}&%#_"},
}


def _latex(sentence: str) -> str:
    parts = sentence.split("$")
    return "".join(
        f"${part}$" if index % 2 else "".join(LATEX.get(each, each) for each in part)
        for index, part in enumerate(parts)
    )


def _saved(page: Page, view: str, tool: str) -> tuple[bytes, dict[str, int]]:
    size: dict[str, int] = page.evaluate(
        """(id) => {
          const panel = [...document.querySelectorAll("[data-view-id]")]
            .find((node) => node.dataset.viewId === id);
          const layout = panel.querySelector('.js-plotly-plot')._fullLayout;
          return {width: layout.width, height: layout.height};
        }""",
        view,
    )
    with page.expect_download() as info:
        page.locator(f"{_panel(view)} .np-views-strip button[data-tool='{tool}']").click()
    path = info.value.path()
    return Path(path).read_bytes(), size


WHITE = (255, 255, 255)


def test_ver103_x_a_plots_save_png_is_white_at_twice_its_pixels(page: Page) -> None:
    execute(page, "gallery:cut")
    _drawn(page, CUT)
    data, size = _saved(page, CUT, "save-png")
    image = Image.open(io.BytesIO(data)).convert("RGB")
    assert image.size == (2 * size["width"], 2 * size["height"])
    assert image.getpixel((0, 0)) == WHITE
    assert image.getpixel((image.width - 1, image.height - 1)) == WHITE


def test_ver103_x_a_plots_save_svg_is_white_at_twice_its_pixels(page: Page) -> None:
    execute(page, "gallery:cut")
    _drawn(page, CUT)
    data, size = _saved(page, CUT, "save-svg")
    root = ElementTree.fromstring(data)
    background = root.find(".//{http://www.w3.org/2000/svg}rect")
    assert root.tag == "{http://www.w3.org/2000/svg}svg"
    assert (float(root.get("width", "0")), float(root.get("height", "0"))) == (
        2 * size["width"],
        2 * size["height"],
    )
    assert background is not None
    assert "rgb(255, 255, 255)" in (background.get("style") or "")


# The table's sort, folds and copies (WB-106, WB-112), and the equations' copy.

ORDER = 3
SPECIAL = 'a, "b" _^~\\{}'
SCROLLED_PX = 40
SHORT_BODY = "flex: none; height: 120px;"
TABLE_BODY = f"{_panel(TABLE)} .np-views-table-body"


def _bodies(page: Page) -> list[dict[str, Any]]:
    found: list[dict[str, Any]] = page.evaluate(
        """(selector) => [...document.querySelectorAll(selector)].map((body) => {
          const header = body.querySelector('tr.np-views-group');
          const rows = [...body.querySelectorAll('tr:not(.np-views-group)')];
          return {
            group: header?.dataset.header ?? null,
            headerShown: header ? !header.hidden && header.offsetParent !== null : null,
            expanded: header?.querySelector('button').getAttribute('aria-expanded') ?? null,
            keys: rows.map((row) => row.dataset.key),
            shown: rows.filter((row) => row.offsetParent !== null).map((row) => row.dataset.key),
          };
        })""",
        f"{_panel(TABLE)} tbody",
    )
    return found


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


def _by_group(scene: dict[str, Any], key: Any = None) -> list[list[str]]:  # noqa: ANN401
    runs: list[list[tuple[int, str]]] = []
    last = object()
    for index, (each, group) in enumerate(zip(scene["keys"], scene["groups"], strict=True)):
        if group != last:
            runs.append([])
            last = group
        runs[-1].append((index, each))
    return [[each for _, each in (sorted(run, key=key) if key else run)] for run in runs]


def test_ver103_v_a_column_head_sorts_each_group_by_the_scenes_values_then_as_read(
    page: Page,
) -> None:
    scene = _as_read(page)
    values = [row[ORDER] for row in scene["values"]]
    order = []
    for _ in range(3):
        _head(page, ORDER)
        order.append([body["keys"] for body in _bodies(page)])
    sorts = page.evaluate(
        "(selector) => document.querySelector(selector).getAttribute('aria-sort')",
        f"{_panel(TABLE)} thead th[data-column='{ORDER}']",
    )
    assert order[0] == _by_group(scene, key=lambda pair: values[pair[0]])
    assert order[1] == _by_group(scene, key=lambda pair: -values[pair[0]])
    assert order[2] == _by_group(scene)
    assert sorts is None


def test_ver103_v_a_groups_header_folds_its_rows_and_shows_them_again(page: Page) -> None:
    _as_read(page)
    _group(page, "First")
    folded = _bodies(page)
    _group(page, "First")
    shown = _bodies(page)
    assert folded[0]["shown"] == []
    assert folded[0]["expanded"] == "false"
    assert folded[0]["headerShown"] is True
    assert folded[1]["shown"] == folded[1]["keys"]
    assert shown[0]["shown"] == shown[0]["keys"]
    assert shown[0]["expanded"] == "true"


def test_ver103_v_the_sort_a_fold_and_the_scroll_stand_through_a_read(page: Page) -> None:
    _as_read(page)
    _head(page, ORDER)
    _group(page, "Second")
    page.evaluate(
        """([selector, style, top]) => {
          const body = document.querySelector(selector);
          body.style.cssText = style;
          body.scrollTop = top;
          document.activeElement?.blur();
        }""",
        [TABLE_BODY, SHORT_BODY, SCROLLED_PX],
    )
    before = _bodies(page)
    draws = _table_probe(page)["draws"]
    _write(page, "gallery/clear", {})
    page.wait_for_function(
        "([id, n]) => window.__nanopnp.probe(id).draws > n",
        arg=[TABLE, draws],
        timeout=DRAWN_WAIT_MS,
    )
    after = _bodies(page)
    scrolled = page.evaluate(
        """(selector) => {
          const body = document.querySelector(selector);
          const top = body.scrollTop;
          body.style.cssText = '';
          return top;
        }""",
        TABLE_BODY,
    )
    _as_read(page)
    assert after == before
    assert after[1]["shown"] == []
    assert scrolled == SCROLLED_PX


def test_ver103_v_a_filter_neither_unfolds_a_folded_group_nor_hides_its_header_while_a_row_holds_it(
    page: Page,
) -> None:
    scene = _as_read(page)
    first = scene["groups"].index("First")
    word = scene["rows"][first][1].split()[0]
    _group(page, "First")
    page.locator(f"{_panel(TABLE)} [data-filter]").fill(word)
    filtered = _bodies(page)
    _as_read(page)
    assert filtered[0]["shown"] == []
    assert filtered[0]["expanded"] == "false"
    assert filtered[0]["headerShown"] is True


# Rows under rows, a long table's window, and a view's pace (WB-140; QR-16).

OPENING = _id("views:table", source="gallery/opening")
LONG = _id("views:table", source="gallery/long")
PACED = _id("views:table", source="gallery/paced")
PACE_MS = 500
LONG_ROWS = 1000


def _opening(page: Page) -> None:
    execute(page, "gallery:opening")
    expect(page.locator(f"{_panel(OPENING)} tbody tr[data-key='b:0']")).to_be_visible()


def _keys(page: Page, view: str) -> list[str]:
    found: list[str] = page.locator(f"{_panel(view)} tbody tr[data-key]").evaluate_all(
        "(rows) => rows.filter((row) => row.offsetParent !== null).map((row) => row.dataset.key)"
    )
    return found


def _focused(page: Page) -> str | None:
    key: str | None = page.evaluate("() => document.activeElement?.dataset.key ?? null")
    return key


def test_ver103_z_a_rows_button_and_the_right_arrow_show_the_rows_under_it(page: Page) -> None:
    # A button that picks its row in place of opening it, or a key the row passes over, leaves a
    # sweep's points out of a keyboard's reach.
    _opening(page)
    row = page.locator(f"{_panel(OPENING)} tbody tr[data-key='a']")
    button = row.get_by_role("button", name="Sweep A", exact=True)
    expect(button).to_have_attribute("aria-expanded", "false")
    button.click()
    expect(button).to_have_attribute("aria-expanded", "true")
    expect(button).to_be_focused()
    opened_by_button = _keys(page, OPENING)
    picked = read(page, "gallery/opening")["picked"]
    button.click()
    expect(page.locator(f"{_panel(OPENING)} tr[data-key='a:0']")).to_have_count(0)
    row.focus()
    page.keyboard.press("ArrowRight")
    expect(page.locator(f"{_panel(OPENING)} tr[data-key='a:0']")).to_be_visible()
    assert opened_by_button == ["r1", "r2", "a", "a:0", "a:1", "a:2", "b", "b:0", "b:1", "b:2", "c"]
    assert picked == []
    assert _keys(page, OPENING) == opened_by_button
    expect(row).to_be_focused()
    # A chord is the browser's or the system's, as Command and Left, and folds nothing.
    folds: list[str] = []
    page.on("request", lambda asked: folds.append(asked.url) if "open-row" in asked.url else None)
    page.keyboard.press("Control+ArrowLeft")
    quiet(page)
    assert folds == []
    assert _keys(page, OPENING) == opened_by_button
    page.keyboard.press("ArrowLeft")
    expect(page.locator(f"{_panel(OPENING)} tr[data-key='a:0']")).to_have_count(0)


def test_ver103_z_the_sort_keeps_each_row_under_its_parent(page: Page) -> None:
    # Sorted alone, a point of 8 nA stands under a run and reads as the run's.
    _opening(page)
    orders = []
    for _ in range(3):
        page.locator(f"{_panel(OPENING)} thead th[data-column='1'] button").click()
        orders.append(_keys(page, OPENING))
    assert orders[0] == ["a", "r1", "c", "b", "b:1", "b:2", "b:0", "r2"]
    assert orders[1] == ["r2", "b", "b:0", "b:2", "b:1", "c", "r1", "a"]
    assert orders[2] == ["r1", "r2", "a", "b", "b:0", "b:1", "b:2", "c"]


def test_ver103_z_the_filter_keeps_a_parent_whose_row_holds_the_words(page: Page) -> None:
    # Only the points hold the word: without their sweep's row, nothing says whose they are.
    _opening(page)
    page.locator(f"{_panel(OPENING)} [data-filter]").fill("brine")
    expect(page.locator(f"{_panel(OPENING)} [data-count]")).to_have_text("4 of 8 rows")
    assert _keys(page, OPENING) == ["b", "b:0", "b:1", "b:2"]


def _long(page: Page) -> None:
    execute(page, "gallery:long")
    expect(page.locator(f"{_panel(LONG)} tbody tr[data-key='n0']")).to_be_visible()


def test_ver103_z_a_long_table_draws_the_rows_near_the_visible_ones_and_reaches_its_last(
    page: Page,
) -> None:
    # A window that stops short, or a key that ends at its edge, hides the oldest runs unsaid.
    _long(page)
    table = page.locator(f"{_panel(LONG)} table")
    expect(table).to_have_attribute("aria-rowcount", str(LONG_ROWS + 1))
    drawn_first = _table_drawn(page)
    page.locator(f"{_panel(LONG)} .np-views-table-body").focus()
    page.keyboard.press("End")
    last = page.locator(f"{_panel(LONG)} tbody tr[data-key='n{LONG_ROWS - 1}']")
    expect(last).to_be_focused()
    expect(last).to_be_in_viewport(ratio=1.0)
    expect(last).to_have_attribute("aria-rowindex", str(LONG_ROWS + 1))
    drawn_last = _table_drawn(page)
    page.keyboard.press("ArrowUp")
    before = _focused(page)
    page.keyboard.press("ArrowDown")
    page.keyboard.press("Enter")
    expect(page.locator(f"{_panel(LONG)} tbody tr[data-picked]")).to_have_attribute(
        "data-key", f"n{LONG_ROWS - 1}"
    )
    heights = page.locator(f"{_panel(LONG)} tbody tr[data-key]").evaluate_all(
        "(rows) => [...new Set(rows.map((row) => row.offsetHeight))]"
    )
    assert 0 < drawn_first < 300
    assert 0 < drawn_last < 300
    assert before == f"n{LONG_ROWS - 2}"
    assert read(page, "gallery/long")["picked"] == [f"n{LONG_ROWS - 1}"]
    assert len(heights) == 1
    expect(last).to_be_focused()


def _table_drawn(page: Page) -> int:
    drawn: int = _probe(page, LONG)["drawn"]
    assert drawn == page.locator(f"{_panel(LONG)} tbody tr[data-key]").count()
    return drawn


def test_ver103_z_a_row_scrolled_out_of_a_long_table_keeps_the_arrows_place(page: Page) -> None:
    # The focus dropped to the page's body with its row, a keyboard starts again from the top.
    _long(page)
    body = page.locator(f"{_panel(LONG)} .np-views-table-body")
    body.focus()
    page.keyboard.press("Home")
    page.keyboard.press("ArrowDown")
    page.keyboard.press("ArrowDown")
    body.evaluate("(element) => { element.scrollTop = element.scrollHeight / 2; }")
    expect(page.locator(f"{_panel(LONG)} tbody tr[data-key='n2']")).to_have_count(0)
    expect(body).to_be_focused()
    visible = body.evaluate(
        """(element) => {
          const box = element.getBoundingClientRect();
          return [...element.querySelectorAll('tbody tr[data-key]')].some((row) => {
            const at = row.getBoundingClientRect();
            return at.top <= box.top + box.height / 2 && at.bottom >= box.top + box.height / 2;
          });
        }"""
    )
    page.keyboard.press("ArrowDown")
    assert visible
    assert _focused(page) == "n3"
    expect(page.locator(f"{_panel(LONG)} tbody tr[data-key='n3']")).to_be_in_viewport(ratio=1.0)


def _grouped(route: Route) -> None:
    # The long table's answer with its rows under two headers.
    answer = route.fetch()
    body = answer.json()
    rows = body["value"]["rows"]
    body["value"]["groups"] = [
        "first" if at < len(rows) // 2 else "second" for at in range(len(rows))
    ]
    route.fulfill(response=answer, json=body)


def test_ver103_z_a_groups_header_scrolled_out_of_a_long_table_leaves_the_table_the_focus(
    page: Page,
) -> None:
    # The focus dropped to the page's body with the header, no key scrolls the table any more.
    page.route("**/api/read/gallery/long*", _grouped)
    _long(page)
    header = page.locator(f"{_panel(LONG)} tr[data-header='first'] button")
    header.focus()
    body = page.locator(f"{_panel(LONG)} .np-views-table-body")
    body.evaluate("(element) => { element.scrollTop = element.scrollHeight / 2; }")
    expect(header).to_have_count(0)
    expect(body).to_be_focused()


def test_ver103_z_a_long_tables_filter_sort_and_copy_reach_the_rows_not_drawn(page: Page) -> None:
    # Taken from the page's rows, each would answer for the few drawn and say nothing of the rest.
    _long(page)
    scene = read(page, "gallery/long")
    by_order = sorted(range(LONG_ROWS), key=lambda k: scene["values"][k][1])
    page.locator(f"{_panel(LONG)} thead th[data-column='1'] button").click()
    first = page.locator(f"{_panel(LONG)} tbody tr[data-key]").first
    expect(first).to_have_attribute("data-key", f"n{by_order[0]}")
    rows = list(csv.reader(io.StringIO(_copied(page, LONG, "copy-csv"), newline="")))
    assert rows[1:] == [scene["rows"][k] for k in by_order]
    page.locator(f"{_panel(LONG)} [data-filter]").fill("row 77")
    kept = [k for k in by_order if "77" in f"{scene['rows'][k][0]} {scene['rows'][k][1]}"]
    expect(page.locator(f"{_panel(LONG)} [data-count]")).to_have_text(
        f"{len(kept)} of {LONG_ROWS} rows"
    )
    assert _keys(page, LONG) == [f"n{k}" for k in kept]


def test_ver103_z_a_paced_view_reads_once_for_many_topics_and_never_drops_the_last(
    context: BrowserContext, served: Served
) -> None:
    # Read at each topic, a running sweep's list is never still; the last topic dropped, it shows
    # a run as running for ever.
    context.clock.install()
    page, _errors, _asked = opened(context.new_page(), served)
    execute(page, "gallery:paced")
    shown = page.locator(f"{_panel(PACED)} tbody th")
    expect(shown).to_be_visible()
    quiet(page)
    reads: list[str] = []
    page.on(
        "request",
        lambda asked: reads.append(asked.url) if "read/gallery/paced" in asked.url else None,
    )

    def paused() -> bool:
        try:
            context.clock.pause_at(page.evaluate("() => Date.now()") / 1000 + 1)
        except PlaywrightError as error:
            if "to the past" not in error.message:
                raise
            return False
        return True

    def beat(times: int) -> int:
        heard: int = page.evaluate("() => window.__nanopnp.execute('gallery:heard')")
        for _ in range(times):
            _write(page, "gallery/beat", {})
        page.wait_for_function(
            "async (n) => (await window.__nanopnp.execute('gallery:heard')) >= n",
            arg=heard + times,
        )
        quiet(page)
        return int(read(page, "gallery/paced")["rows"][0][0])

    until(paused, "the page's clock pausing")
    # The pace since the view's first read is over, so this topic reads at once.
    first = beat(1)
    expect(shown).to_have_text(str(first))
    last = beat(10)
    reads.clear()
    expect(shown).to_have_text(str(first))
    context.clock.run_for(PACE_MS - 1)
    quiet(page)
    early = list(reads)
    context.clock.run_for(1)
    expect(shown).to_have_text(str(last))
    quiet(page)
    assert early == []
    assert len(reads) == 1
    context.clock.run_for(PACE_MS)
    quiet(page)
    assert len(reads) == 1


# A column's width set by its edge (WB-143).

MEANING = 1
STEP_PX = 16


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


def _cut(page: Page, column: int) -> int:
    count: int = page.locator(f"{_panel(TABLE)} tbody tr[data-key]").evaluate_all(
        """(rows, column) => rows.map((row) => row.cells[column])
          .filter((cell) => cell.scrollWidth > cell.clientWidth).length""",
        column,
    )
    return count


# The heads and the names of rows with rows of their own whose words an ellipsis cuts.
def _cut_names(page: Page, view: str) -> list[str]:
    found: list[str] = page.locator(
        f"{_panel(view)} :is(thead th > button > span, .np-views-opens-name)"
    ).evaluate_all(
        """(names) => names.filter((name) =>
          name.scrollWidth > name.clientWidth || name.scrollHeight > name.clientHeight + 1)
          .map((name) => name.textContent)"""
    )
    return found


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


def test_ver103_aa_the_arrows_and_enter_on_a_columns_edge_set_its_width(page: Page) -> None:
    # Set by a drag alone, a width is out of a keyboard's reach (WCAG 2.2 2.1.1, 2.5.7).
    _as_read(page)
    before = _widths(page, TABLE)
    grip = _grip(page, TABLE, MEANING)
    page.locator(f"{_panel(TABLE)} thead th[data-column='{MEANING}'] button").focus()
    page.keyboard.press("Tab")
    expect(grip).to_be_focused()
    expect(grip).to_have_accessible_name("Width of Meaning")
    page.keyboard.press("ArrowLeft")
    page.keyboard.press("ArrowLeft")
    page.keyboard.press("ArrowRight")
    stepped = _widths(page, TABLE)
    # A chord is the browser's or the workbench's, as Command and Left, and sets no width.
    page.keyboard.press("Control+ArrowLeft")
    chorded = _widths(page, TABLE)
    expect(grip).to_have_attribute("aria-valuenow", str(round(stepped[MEANING])))
    page.keyboard.press("Enter")
    back = _widths(page, TABLE)
    page.keyboard.press("Enter")
    whole = _cut(page, MEANING)
    page.keyboard.press("Enter")
    assert stepped[MEANING] == pytest.approx(before[MEANING] - STEP_PX, abs=1.0)
    assert chorded == stepped
    assert back == pytest.approx(before, abs=1.0)
    assert whole == 0
    assert _widths(page, TABLE) == pytest.approx(before, abs=1.0)
    # The column keeps its own name, without its edge's.
    expect(
        page.locator(_panel(TABLE)).get_by_role("columnheader", name="Meaning", exact=True)
    ).to_have_count(1)


def test_ver103_aa_a_double_click_shows_a_columns_longest_text_and_a_box_is_never_cut(
    page: Page,
) -> None:
    _as_read(page)
    before = _widths(page, TABLE)
    _drag_edge(page, _grip(page, TABLE, ORDER), -before[ORDER])
    boxed = _widths(page, TABLE)[ORDER]
    _drag_edge(page, _grip(page, TABLE, MEANING), 60.0 - before[MEANING])
    cut = _cut(page, MEANING)
    grip = _grip(page, TABLE, MEANING)
    grip.dblclick()
    given_back = _widths(page, TABLE)[MEANING]
    grip.dblclick()
    assert boxed == pytest.approx(before[ORDER], abs=1.0)
    assert cut > 0
    assert given_back == pytest.approx(before[MEANING], abs=1.0)
    assert _cut(page, MEANING) == 0


def test_ver103_aa_a_command_shows_every_columns_text_whole_and_gives_the_widths_back(
    page: Page,
) -> None:
    # An edge is under 24 px wide: this press does its work for a pointer that cannot hit it.
    _as_read(page)
    before = _widths(page, TABLE)
    page.locator(f"{_panel(TABLE)} .np-views-table-body").click()
    page.get_by_role("button", name="View", exact=True).click()
    item = page.get_by_role("menuitem", name="Show the table's texts whole")
    item.click()
    until(lambda: _widths(page, TABLE) != before, "the widths set")
    cut = [_cut(page, column) for column in range(ORDER)]
    heads = _cut_names(page, TABLE)
    execute(page, "views:whole-columns")
    assert cut == [0, 0, 0]
    assert heads == []
    assert _widths(page, TABLE) == pytest.approx(before, abs=1.0)


def test_ver103_aa_a_name_beside_its_chevron_and_a_head_longer_than_its_cells_stand_whole(
    page: Page,
) -> None:
    # Measured by its words alone, a name loses the room of its chevron, and a head its arrow's.
    _opening(page)
    page.locator(f"{_panel(OPENING)} .np-views-table-body").click(position={"x": 2, "y": 2})
    before = _widths(page, OPENING)
    execute(page, "views:whole-columns")
    until(lambda: page.locator(f"{_panel(OPENING)} table[data-sized]").count() == 1, "widths set")
    cut = _cut_names(page, OPENING)
    execute(page, "views:whole-columns")
    assert cut == []
    assert _widths(page, OPENING) == pytest.approx(before, abs=1.0)


LONGEST = 900


def _longest_far_down(route: Route) -> None:
    # The long table's answer with one name longer than the others, out of the page at first.
    answer = route.fetch()
    body = answer.json()
    body["value"]["rows"][LONGEST][0] = f"Row {LONGEST}, whose name is the longest of all"
    route.fulfill(response=answer, json=body)


def test_ver103_aa_a_long_tables_column_is_as_wide_as_the_longest_text_out_of_the_page(
    page: Page,
) -> None:
    # Measured on the rows drawn, the column cuts the longest once it is scrolled to.
    page.route("**/api/read/gallery/long*", _longest_far_down)
    _long(page)
    grip = _grip(page, LONG, 0)
    grip.dblclick()
    page.locator(f"{_panel(LONG)} .np-views-table-body").evaluate(
        "(body, share) => { body.scrollTop = body.scrollHeight * share; }", LONGEST / LONG_ROWS
    )
    row = page.locator(f"{_panel(LONG)} tbody tr[data-key='n{LONGEST}'] th")
    expect(row).to_be_visible()
    cut = row.evaluate("(cell) => cell.scrollWidth > cell.clientWidth")
    grip.dblclick()
    assert not cut


def test_ver103_aa_a_long_table_keeps_a_width_set_as_it_scrolls(page: Page) -> None:
    # Measured again at each scroll, a column would follow the rows the window happens to hold.
    _long(page)
    before = _widths(page, LONG)
    _drag_edge(page, _grip(page, LONG, 0), 80)
    dragged = _widths(page, LONG)
    page.locator(f"{_panel(LONG)} .np-views-table-body").focus()
    page.keyboard.press("End")
    expect(page.locator(f"{_panel(LONG)} tbody tr[data-key='n{LONG_ROWS - 1}']")).to_be_focused()
    assert dragged[0] == pytest.approx(before[0] + 80, abs=1.0)
    assert dragged[1:] == pytest.approx(before[1:], abs=1.0)
    assert _widths(page, LONG) == pytest.approx(dragged, abs=1.0)


def test_ver103_x_a_tables_copy_csv_holds_its_columns_and_quotes_a_field_as_rfc_4180_says(
    page: Page,
) -> None:
    scene = _as_read(page)
    text = _copied(page, TABLE, "copy-csv")
    rows = list(csv.reader(io.StringIO(text, newline="")))
    expected = [[cell.replace("$", "") for cell in row] for row in scene["rows"]]
    assert rows[0] == scene["columns"]
    assert sorted(rows[1:]) == sorted(expected)
    assert '"a, ""b"" _^~\\{}"' in text
    assert text.endswith("\r\n")


def test_ver103_x_a_tables_copy_latex_escapes_latexs_special_characters_outside_dollars(
    page: Page,
) -> None:
    scene = _as_read(page)
    text = _copied(page, TABLE, "copy-latex")
    lines = text.strip().split("\n")
    special = next(row for row in scene["rows"] if row[1] == SPECIAL)
    assert lines[1] == " & ".join(scene["columns"]) + " \\\\"
    assert (
        f'$q$ & a, "b" \\_\\textasciicircum{{}}\\textasciitilde{{}}\\textbackslash{{}}\\{{\\}} & '
        f"{special[2]} & {special[3]} \\\\"
    ) in lines
    assert sorted(lines[3:-1]) == sorted(
        " & ".join(_latex(cell) for cell in row) + " \\\\" for row in scene["rows"]
    )


def test_ver103_x_the_equations_copy_latex_holds_each_blocks_latex(page: Page) -> None:
    execute(page, "gallery:equations")
    _drawn(page, EQUATIONS)
    text = _copied(page, EQUATIONS, "copy-latex")
    scene = read(page, "gallery/equations")
    assert text == "\n\n".join(each["latex"] for each in scene["blocks"]) + "\n"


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
