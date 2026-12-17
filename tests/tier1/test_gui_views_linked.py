"""VER-103 (d): while a map's cut is dragged, the plot that follows it reads and draws again."""

from __future__ import annotations

import math
from pathlib import Path
from typing import TYPE_CHECKING, Any
from urllib.parse import urlencode

import numpy as np
import pytest
from gui_views import execute, opened, read, served

from nanopnp.api.results import RunData
from nanopnp.gui.workbench.scenes import display_of
from nanopnp.plot.data import axial_cutline

if TYPE_CHECKING:
    from gui_server import Served
    from playwright.sync_api import Browser, Page

    from nanopnp.post.fields import SolutionFields

__all__ = ["served"]

DRAWN_WAIT_MS = 60_000
WRITTEN_WAIT_MS = 20_000
# How long the plot may take to draw the dragged cut's place while the pointer is still down.
FOLLOW_WAIT_MS = 20_000


def _id(kind: str, **subject: str) -> str:
    return f"{kind}?{urlencode(sorted(subject.items()))}"


MAP = _id("views:map", source="gallery/field", quantity="potential")
PLOT = _id("views:plot", source="gallery/cut", quantity="potential", cut="c1")
# Where the cut starts and where it is dragged to, towards the axis, and the pointer's z, in nm.
START_NM, END_NM, Z_NM = 1.0, 0.5, 0.5


def _drawn(page: Page, view: str, at_least: int = 1) -> None:
    page.wait_for_function(
        "([id, n]) => (window.__nanopnp.state().revs[id] ?? 0) >= n",
        arg=[view, at_least],
        timeout=DRAWN_WAIT_MS,
    )


def _probe(page: Page, view: str) -> dict[str, Any]:
    found: dict[str, Any] = page.evaluate("(id) => window.__nanopnp.probe(id)", view)
    return found


def _wait_probe(page: Page, view: str, test: str, argument: Any = None) -> None:  # noqa: ANN401
    page.wait_for_function(
        f"([id, argument]) => {{ const probe = window.__nanopnp.probe(id); return {test}; }}",
        arg=[view, argument],
        timeout=WRITTEN_WAIT_MS,
    )


def _pixel(probe: dict[str, Any], r: float, z: float) -> tuple[float, float]:
    camera, plot = probe["camera"], probe["plot"]
    (centre_r, centre_z), scale = camera["centre"], camera["scale"]
    return (
        plot["left"] + plot["width"] / 2 + (r - centre_r) * scale,
        plot["top"] + plot["height"] / 2 - (z - centre_z) * scale,
    )


def _r(probe: dict[str, Any], x: float) -> float:
    camera, plot = probe["camera"], probe["plot"]
    return float(camera["centre"][0] + (x - plot["left"] - plot["width"] / 2) / camera["scale"])


def _trace(page: Page) -> np.ndarray:
    """Return the plot's first curve's values, NaN where it has none."""
    found = page.evaluate(
        """(id) => {
          const panel = [...document.querySelectorAll("[data-view-id]")]
            .find((node) => node.dataset.viewId === id);
          return panel.querySelector('.js-plotly-plot').data[0].y;
        }""",
        PLOT,
    )
    return np.array([math.nan if y is None else y for y in found], dtype=np.float64)


def _cutline(fields: SolutionFields, r_nm: float) -> np.ndarray:
    _, factor = display_of("potential")
    values = axial_cutline(fields, "potential", r_nm=r_nm)[1]
    found: np.ndarray = np.where(np.isfinite(values), values * factor, np.nan)
    return found


# The page's side of `_holds`, over the plot's first curve: a gap is null or NaN, sent as null.
HOLDS = """([id, expected]) => {
  const panel = [...document.querySelectorAll("[data-view-id]")]
    .find((node) => node.dataset.viewId === id);
  const shown = panel?.querySelector('.js-plotly-plot')?.data?.[0]?.y;
  if (!shown || shown.length !== expected.length) return false;
  const gap = (value) => value === null || value === undefined || Number.isNaN(value);
  let scale = 0;
  for (const value of expected) if (!gap(value)) scale = Math.max(scale, Math.abs(value));
  for (let k = 0; k < expected.length; k += 1) {
    if (gap(shown[k]) !== gap(expected[k])) return false;
    if (!gap(expected[k]) && Math.abs(shown[k] - expected[k]) > 1e-12 * scale) return false;
  }
  return true;
}"""


def _drew(page: Page, expected: np.ndarray, what: str) -> None:
    # Waits until the plot holds `expected`, then asserts it as `_holds` reads it.
    sent = [None if math.isnan(value) else float(value) for value in expected]
    page.wait_for_function(HOLDS, arg=[PLOT, sent], timeout=FOLLOW_WAIT_MS)
    assert _holds(_trace(page), expected), what


def _holds(shown: np.ndarray, expected: np.ndarray) -> bool:
    """Whether the plot holds ``expected``: the same gaps, and values within 10⁻¹² of its scale."""
    if shown.shape != expected.shape or not np.array_equal(np.isnan(shown), np.isnan(expected)):
        return False
    scale = float(np.nanmax(np.abs(expected)))
    return bool(np.nanmax(np.abs(shown - expected)) <= 1e-12 * scale)


def test_ver103_d_while_a_cut_is_dragged_the_plot_that_follows_it_draws_again_before_release(
    browser: Browser, served: Served
) -> None:
    page, errors, _ = opened(browser, served)
    try:
        execute(page, "gallery:clear")
        # The plot, then the map moved to an area of its own beside it: both shown at once.
        execute(page, "gallery:cut")
        _drawn(page, PLOT)
        # The gallery's first read wrote the run's fields file.
        fields = RunData.open(Path(read(page, "gallery/run"))).fields()
        assert fields is not None
        execute(page, "gallery:map")
        _drawn(page, MAP)
        execute(page, "workspace:split-right")
        groups = page.evaluate("() => window.__nanopnp.state().groups")
        assert {group["active"] for group in groups} >= {MAP, PLOT}, groups

        typed = page.locator("[data-region='properties'] [data-field='cut:c1'] input")
        typed.fill(str(START_NM))
        typed.press("Enter")
        _wait_probe(page, MAP, "probe.cuts[0].at_nm === argument", START_NM)
        _drew(page, _cutline(fields, START_NM), "the plot did not draw the typed cut")

        probe = _probe(page, MAP)
        start, end = _pixel(probe, START_NM, Z_NM), _pixel(probe, END_NM, Z_NM)
        draws = _probe(page, PLOT)["draws"]
        page.mouse.move(*start)
        page.mouse.down()
        page.mouse.move(*end, steps=10)
        # The pointer is still down: the line stands at the dragged place, and nothing is written.
        line = page.locator(f"[data-view-id='{MAP}'] [data-cut='c1'] line.np-map-mark")
        box = page.locator(f"[data-view-id='{MAP}'] .np-map-plot").bounding_box()
        assert box is not None
        dragged = round(_r(probe, float(line.get_attribute("x1") or "nan") + box["x"]), 2)
        assert dragged == pytest.approx(END_NM, abs=0.01)
        assert dragged != START_NM
        expected = _cutline(fields, dragged)
        _drew(page, expected, "the plot did not follow the dragged cut")
        assert _probe(page, PLOT)["draws"] > draws
        (stored,) = read(page, "gallery/marks", {"quantity": "potential"})["cuts"]
        assert stored["at_nm"] == START_NM
        page.mouse.up()

        _wait_probe(page, MAP, "probe.cuts[0].at_nm !== argument", START_NM)
        (stored,) = read(page, "gallery/marks", {"quantity": "potential"})["cuts"]
        assert stored["at_nm"] == _probe(page, MAP)["cuts"][0]["at_nm"]
        _drew(page, _cutline(fields, stored["at_nm"]), "the plot did not draw the written cut")
        assert errors == []
    finally:
        page.close()
