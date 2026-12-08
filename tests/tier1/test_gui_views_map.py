"""VER-103: the shared map draws the server's scene, and every number it shows is the library's."""

from __future__ import annotations

import io
from pathlib import Path
from typing import TYPE_CHECKING, Any
from urllib.parse import urlsplit

import numpy as np
import pytest
from gui_views import Served, browser, execute, opened, read, served
from PIL import Image

from nanopnp.api.results import RunData
from nanopnp.gui.workbench.interface import Look
from nanopnp.gui.workbench.scenes import field
from nanopnp.post.fields import field_values, subdivided

if TYPE_CHECKING:
    from playwright.sync_api import Browser, Page

    from nanopnp.post.fields import SolutionFields

__all__ = ["browser", "served"]

DRAWN_WAIT_MS = 60_000
# A pixel of the map is its table's colour where it lies within this of an entry, per channel
# summed: software WebGL interpolates between neighbouring entries.
NEAR = 12


@pytest.fixture(scope="module")
def run_fields(browser: Browser, served: Served) -> SolutionFields:
    page, _, _ = opened(browser, served)
    try:
        folder = read(page, "gallery/run")
    finally:
        page.close()
    found = RunData.open(Path(folder)).fields()
    assert found is not None
    return found


def _view(page: Page, prefix: str) -> str:
    page.wait_for_function(
        """(prefix) => Object.keys(window.__nanopnp.state().revs)
             .some((id) => id.startsWith(prefix))""",
        arg=prefix,
        timeout=DRAWN_WAIT_MS,
    )
    ids = [
        each
        for each in page.evaluate("() => Object.keys(window.__nanopnp.state().revs)")
        if each.startswith(prefix)
    ]
    assert len(ids) == 1, ids
    return str(ids[0])


def _probe(page: Page, view: str) -> dict[str, Any]:
    found: dict[str, Any] = page.evaluate("(id) => window.__nanopnp.state().probes[id]", view)
    return found


def _opened_map(page: Page, command: str = "gallery:map") -> str:
    execute(page, command)
    return _view(page, "views:map?")


def test_ver103_a_before_a_view_opens_the_page_asks_only_the_plugins_module_and_styles(
    browser: Browser, served: Served
) -> None:
    page, errors, asked = opened(browser, served)
    try:
        own = {
            urlsplit(url).path.split("/plugins/views/", 1)[1]
            for url in asked
            if "/plugins/views/" in url
        }
        allowed = {"index.js", "plugin.json", "views.css", "map/map.css", "plot/plot.css"}
        assert "index.js" in own
        assert own <= allowed, own - allowed
        _opened_map(page)
        later = {urlsplit(url).path for url in asked if "/plugins/views/" in url}
        assert any(path.endswith(".js") and not path.endswith("/index.js") for path in later), later
        assert errors == []
    finally:
        page.close()


def test_ver103_b_a_field_map_draws_the_scenes_layers_on_one_webgl_canvas_with_every_triangle(
    browser: Browser, served: Served, run_fields: SolutionFields
) -> None:
    page, errors, asked = opened(browser, served)
    try:
        view = _opened_map(page)
        probe = _probe(page, view)
        scene = field(run_fields, "potential", look=Look())
        assert probe["layers"] == [layer["id"] for layer in scene.head["layers"]]
        cells = field_values(run_fields, "potential")[1]
        assert probe["triangles"] == len(subdivided(np.asarray(cells)))
        assert probe["frames"] >= 1
        assert probe["contextLost"] == 0
        canvases = page.evaluate(
            """(id) => [...document.querySelector(`[data-view-id='${CSS.escape(id)}']`)
                 .querySelectorAll('canvas')].map((each) => each.getContext('webgl2') !== null)""",
            view,
        )
        assert canvases == [True]
        assert errors == []
        foreign = [url for url in asked if not url.startswith((served.origin, "data:"))]
        assert foreign == []
    finally:
        page.close()


def _shares(page: Page, view: str, light: np.ndarray, dark: np.ndarray) -> tuple[int, int]:
    """Count the canvas's pixels near the dark table alone and near the light table alone."""
    canvas = page.locator(f"[data-view-id='{view}'] canvas")
    shot = Image.open(io.BytesIO(canvas.screenshot())).convert("RGB")
    pixels = np.asarray(shot, dtype=np.int32)[::3, ::3].reshape(-1, 3)

    def near(table: np.ndarray) -> np.ndarray:
        rows = table[:, :3].astype(np.int32)
        distance = np.abs(pixels[:, None, :] - rows[None, :, :]).sum(axis=2).min(axis=1)
        found: np.ndarray = distance <= NEAR
        return found

    by_dark, by_light = near(dark), near(light)
    return int((by_dark & ~by_light).sum()), int((by_light & ~by_dark).sum())


def test_ver103_i_in_the_dark_theme_the_map_colours_by_the_scenes_dark_table(
    browser: Browser, served: Served, run_fields: SolutionFields
) -> None:
    scene = field(run_fields, "potential", look=Look())
    light, dark = scene.arrays["bar.field.light"], scene.arrays["bar.field.dark"]
    assert not np.array_equal(light, dark), "the potential's map has one table for both themes"
    shares = {}
    for theme in ("dark", "light"):
        page = browser.new_page(viewport={"width": 1440, "height": 900}, color_scheme=theme)
        try:
            page.goto(served.url)
            page.wait_for_function(
                "() => document.body.dataset.ready === 'true'", timeout=DRAWN_WAIT_MS
            )
            view = _opened_map(page)
            assert _probe(page, view)["theme"] == theme
            shares[theme] = _shares(page, view, light, dark)
        finally:
            page.close()
    by_dark, by_light = shares["dark"]
    assert by_dark > 20 * max(by_light, 1), shares
    by_dark, by_light = shares["light"]
    assert by_light > 20 * max(by_dark, 1), shares
