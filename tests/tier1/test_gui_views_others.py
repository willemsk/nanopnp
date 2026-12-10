"""VER-103 (f) to (h): the plot, the molecule and the equations draw the library's scenes."""

from __future__ import annotations

import math
from pathlib import Path
from typing import TYPE_CHECKING, Any
from urllib.parse import urlencode

import numpy as np
import pytest
from gui_views import Served, browser, execute, opened, read, served

from nanopnp.api.results import RunData
from nanopnp.gui.workbench.scenes import display_of
from nanopnp.plot.data import axial_cutline

if TYPE_CHECKING:
    from playwright.sync_api import Browser, Page

__all__ = ["browser", "served"]

DRAWN_WAIT_MS = 60_000
MINUS = "\N{MINUS SIGN}"
BUILT_WAIT_MS = 120_000


def _id(kind: str, **subject: str) -> str:
    return f"{kind}?{urlencode(sorted(subject.items()))}"


CUT = _id("views:plot", source="gallery/cut", quantity="potential", cut="c1")
ELECTROLYTE = _id("views:plot", source="gallery/chart", which="electrolyte")
MOLECULE = _id("views:molecule", source="gallery/molecule")
EQUATIONS = _id("views:equations", source="gallery/equations")
STEPS = _id("views:plot", source="gallery/steps")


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


@pytest.fixture(scope="module")
def page(browser: Browser, served: Served) -> Page:
    found, errors, _asked = opened(browser, served)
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
    page.wait_for_selector(f"{_panel(CUT)} .np-views-table tbody tr", timeout=DRAWN_WAIT_MS)
    cells = page.evaluate(
        """(selector) => [...document.querySelectorAll(selector)].map((row) =>
          [...row.querySelectorAll('td')].map((cell) => ({
            value: cell.dataset.value === undefined ? null : Number(cell.dataset.value),
            text: cell.textContent,
          })))""",
        f"{_panel(CUT)} .np-views-table tbody tr",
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
    found: dict[str, Any] = _state(page)["probes"][view]
    return found


def test_ver103_g_the_molecule_view_builds_its_viewer_once(page: Page) -> None:
    execute(page, "gallery:molecule")
    _drawn(page, MOLECULE, wait_ms=BUILT_WAIT_MS)
    probe = _probe(page, MOLECULE)
    assert probe["builds"] == 1
    assert probe["canvases"] == 1
    assert probe["draws"] >= 1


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
    page.wait_for_timeout(1000)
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
    page.wait_for_selector(f"{_panel(STEPS)} .np-views-table tbody tr", timeout=DRAWN_WAIT_MS)
    cells = page.evaluate(
        """(selector) => [...document.querySelectorAll(selector)].map((row) =>
          [...row.querySelectorAll('td')].map((cell) =>
            cell.dataset.value === undefined ? null : Number(cell.dataset.value)))""",
        f"{_panel(STEPS)} .np-views-table tbody tr",
    )
    (series,) = read(page, "gallery/steps")["series"]
    assert len(cells) == len(series["x"]) - 1
    assert [row[0] for row in cells] == series["x"][:-1]
    assert [row[1] for row in cells] == series["y"][:-1]
