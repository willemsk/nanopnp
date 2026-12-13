"""VER-103: the shared map draws the server's scene, and every number it shows is the library's."""

from __future__ import annotations

import io
import re
from pathlib import Path
from typing import TYPE_CHECKING, Any
from urllib.parse import urlsplit

import numpy as np
import pytest
from gui_views import Served, browser, execute, opened, read, served
from PIL import Image

from nanopnp.api.results import RunData
from nanopnp.gui.workbench.interface import Look
from nanopnp.gui.workbench.scenes import display_of, field
from nanopnp.post.fields import field_at, field_values, subdivided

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
        # The server writes the run's fields once a map reads them.
        _opened_map(page)
        folder = read(page, "gallery/run")
    finally:
        page.close()
    found = RunData.open(Path(folder)).fields()
    assert found is not None
    return found


# The gallery's maps by their view ids; the project's workspace keeps them open across pages.
POTENTIAL = "views:map?quantity=potential&source=gallery%2Ffield"
OUTLINE = "views:map?source=gallery%2Foutline"


def _view(page: Page, view: str) -> str:
    page.wait_for_function(
        "(id) => (window.__nanopnp.state().revs[id] ?? 0) > 0", arg=view, timeout=DRAWN_WAIT_MS
    )
    return view


def _probe(page: Page, view: str) -> dict[str, Any]:
    found: dict[str, Any] = page.evaluate("(id) => window.__nanopnp.state().probes[id]", view)
    return found


def _opened_map(page: Page, command: str = "gallery:map", view: str = POTENTIAL) -> str:
    execute(page, command)
    return _view(page, view)


def _start_on(browser: Browser, served: Served, suite: str | None) -> Any:  # noqa: ANN401
    # Save the project's workspace showing ``suite`` without laying out a page, and return the
    # workspace it held.
    context = browser.new_context()
    try:
        context.request.get(served.url)
        held = context.request.get(f"{served.origin}/api/read/frame/workspace").json()["value"]
        root = context.request.get(f"{served.origin}/api/read/frame/project").json()["value"]
        workspace = {**(held or {}), "suite": suite}
        answer = context.request.post(
            f"{served.origin}/api/write/frame/workspace",
            data={"workspace": workspace, "root": root["root"]},
        )
        assert answer.ok, answer.text()
    finally:
        context.close()
    return held


def test_ver103_a_before_a_view_opens_the_page_asks_only_the_plugins_module_and_styles(
    browser: Browser, served: Served
) -> None:
    # Molecular, the first suite, opens its molecule at the start; Study opens its Case table, whose
    # chunk, with the two it shares (sentence, source), is all it may ask before the map opens.
    held = _start_on(browser, served, "study")
    page, errors, asked = opened(browser, served)
    try:
        own = {
            urlsplit(url).path.split("/plugins/views/", 1)[1]
            for url in asked
            if "/plugins/views/" in url
        }
        allowed = {"index.js", "plugin.json", "views.css", "map/map.css", "plot/plot.css"}
        assert "index.js" in own
        chunk = re.compile(r"(view|sentence|source)-[\w-]+\.js")
        extra = {name for name in own - allowed if chunk.fullmatch(name)}
        assert len(extra) <= 3, extra
        assert own <= allowed | extra, own - allowed - extra
        _opened_map(page)
        later = {urlsplit(url).path for url in asked if "/plugins/views/" in url}
        assert any(path.endswith(".js") and not path.endswith("/index.js") for path in later), later
        assert errors == []
    finally:
        page.close()
        _start_on(browser, served, None if held is None else held.get("suite"))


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


# A point inside the pore's lumen, in nm, where the potential is defined.
LUMEN_NM = (1.0, 0.5)
# Each of the map's marks is written to 0.01 nm.
HUNDREDTH = 0.01
WRITTEN_WAIT_MS = 20_000


def _hundredths(value: float) -> bool:
    return abs(value / HUNDREDTH - round(value / HUNDREDTH)) < 1e-9


def _focus(page: Page, view: str) -> None:
    page.locator(f"[data-view-id='{view}'] .np-map").focus()


def _press_towards(page: Page, start: float, end: float, more: str, less: str) -> None:
    """Press the arrows that move a mark from ``start`` to ``end``: 0.1 nm with Shift, else 0.01."""
    steps = round((end - start) / HUNDREDTH)
    key = more if steps > 0 else less
    tenths, hundredths = divmod(abs(steps), 10)
    for _ in range(tenths):
        page.keyboard.press(f"Shift+{key}")
    for _ in range(hundredths):
        page.keyboard.press(key)


def _wait_probe(page: Page, view: str, test: str, argument: Any = None) -> None:  # noqa: ANN401
    page.wait_for_function(
        "([id, argument]) => { const probe = window.__nanopnp.state().probes[id]; "
        f"return {test}; }}",
        arg=[view, argument],
        timeout=WRITTEN_WAIT_MS,
    )


def _settled(page: Page, view: str) -> dict[str, Any]:
    """Return the map's probe once its camera, plot box and vertices have held for several frames.

    A write redraws the map, and a map fitted before it may fit again once the scene is read back;
    a pointer pressed in that gap lands where the mark no longer is, pans the plane and writes
    nothing, so a drag aims only at a probe that has stopped moving.
    """
    page.wait_for_function(
        """(id) => new Promise((resolve) => {
          const key = () => {
            const p = window.__nanopnp.state().probes[id];
            return JSON.stringify([p.camera, p.plot, p.vertices, p.pending, p.outline]);
          };
          let last = key();
          let held = 0;
          const tick = () => {
            const now = key();
            held = now === last ? held + 1 : 0;
            last = now;
            if (held >= 5) resolve(true);
            else requestAnimationFrame(tick);
          };
          requestAnimationFrame(tick);
        })""",
        arg=view,
        timeout=WRITTEN_WAIT_MS,
    )
    return _probe(page, view)


def _pixel(probe: dict[str, Any], r: float, z: float) -> tuple[float, float]:
    """Return the page's pixel of a point of the plane, from the map's camera and plot box."""
    camera, plot = probe["camera"], probe["plot"]
    (centre_r, centre_z), scale = camera["centre"], camera["scale"]
    return (
        plot["left"] + plot["width"] / 2 + (r - centre_r) * scale,
        plot["top"] + plot["height"] / 2 - (z - centre_z) * scale,
    )


def _plane(probe: dict[str, Any], x: float, y: float) -> tuple[float, float]:
    camera, plot = probe["camera"], probe["plot"]
    (centre_r, centre_z), scale = camera["centre"], camera["scale"]
    return (
        centre_r + (x - plot["left"] - plot["width"] / 2) / scale,
        centre_z - (y - plot["top"] - plot["height"] / 2) / scale,
    )


def _drag(page: Page, start: tuple[float, float], end: tuple[float, float]) -> None:
    page.mouse.move(*start)
    page.mouse.down()
    for k in range(1, 11):
        page.mouse.move(
            start[0] + (end[0] - start[0]) * k / 10, start[1] + (end[1] - start[1]) * k / 10
        )
    page.mouse.up()


def test_ver103_c_a_probe_placed_by_keys_alone_holds_field_at_and_shows_the_servers_text(
    browser: Browser, served: Served, run_fields: SolutionFields
) -> None:
    page, errors, _ = opened(browser, served)
    try:
        execute(page, "gallery:clear")
        view = _opened_map(page)
        centre = _probe(page, view)["camera"]["centre"]
        _focus(page, view)
        page.keyboard.press("p")
        _press_towards(page, round(centre[0], 2), LUMEN_NM[0], "ArrowRight", "ArrowLeft")
        _press_towards(page, round(centre[1], 2), LUMEN_NM[1], "ArrowUp", "ArrowDown")
        page.keyboard.press("Enter")
        _wait_probe(page, view, "probe.probes.length === 1")
        (placed,) = _probe(page, view)["probes"]
        stored = read(page, "gallery/marks", {"quantity": "potential"})["probes"]
        assert stored == [placed]
        assert (placed["r_nm"], placed["z_nm"]) == pytest.approx(LUMEN_NM, abs=1e-9)
        assert _hundredths(placed["r_nm"]) and _hundredths(placed["z_nm"])
        _, factor = display_of("potential")
        nodal = np.abs(field_values(run_fields, "potential")[2]).max() * factor
        expected = field_at(
            run_fields, "potential", np.array([placed["r_nm"]]), np.array([placed["z_nm"]])
        )[0]
        assert abs(placed["value"] - expected * factor) <= 1e-12 * nodal
        shown = page.locator(f"[data-view-id='{view}'] .np-map-probe text").all_text_contents()
        assert shown == [placed["text"]]
        assert errors == []
    finally:
        page.close()


def test_ver103_d_a_cut_moved_by_a_typed_value_an_arrow_and_a_drag_stands_where_it_was_written(
    browser: Browser, served: Served
) -> None:
    page, errors, _ = opened(browser, served)
    try:
        execute(page, "gallery:clear")
        view = _opened_map(page)
        _focus(page, view)

        def stored() -> float:
            (cut,) = read(page, "gallery/marks", {"quantity": "potential"})["cuts"]
            return float(cut["at_nm"])

        def stands(at: float) -> None:
            _wait_probe(page, view, "probe.cuts[0].at_nm === argument", at)
            assert stored() == at
            assert _hundredths(at)

        typed = page.locator("[data-region='properties'] [data-field='cut:c1'] input")
        typed.fill("1.23")
        typed.press("Enter")
        stands(1.23)

        _focus(page, view)
        page.keyboard.press("]")
        assert _probe(page, view)["chosen"] == {"kind": "cut", "id": "c1"}
        page.keyboard.press("ArrowRight")
        page.keyboard.press("Shift+ArrowRight")
        stands(1.34)
        page.keyboard.press("Escape")

        probe = _probe(page, view)
        x, y = _pixel(probe, 1.34, LUMEN_NM[1])
        # While it is dragged the line follows the pointer, and nothing is written till the release.
        page.mouse.move(x, y)
        page.mouse.down()
        page.mouse.move(x + 20, y, steps=4)
        line = page.locator(f"[data-view-id='{view}'] [data-cut='c1'] line.np-map-mark")
        left = page.locator(f"[data-view-id='{view}'] .np-map-plot").bounding_box()
        assert left is not None
        assert float(line.get_attribute("x1") or "nan") + left["x"] == pytest.approx(
            x + 20, abs=0.5
        )
        assert stored() == 1.34
        page.mouse.up()
        _wait_probe(page, view, "probe.cuts[0].at_nm !== 1.34")
        stands(_probe(page, view)["cuts"][0]["at_nm"])
        probe = _settled(page, view)
        x, y = _pixel(probe, probe["cuts"][0]["at_nm"], LUMEN_NM[1])
        _drag(page, (x, y), (x + 57, y + 3))
        _wait_probe(page, view, "probe.cuts[0].at_nm !== argument", probe["cuts"][0]["at_nm"])
        at = _probe(page, view)["cuts"][0]["at_nm"]
        stands(at)
        assert at == pytest.approx(_plane(probe, x + 57, y)[0], abs=HUNDREDTH)
        assert errors == []
    finally:
        page.close()


def test_ver103_e_an_outlines_vertex_moved_by_an_arrow_and_a_drag_is_written_and_drawn_there(
    browser: Browser, served: Served
) -> None:
    page, errors, _ = opened(browser, served)
    try:
        execute(page, "gallery:clear")
        execute(page, "gallery:outline")
        view = _view(page, OUTLINE)
        _wait_probe(page, view, "probe.vertices !== null")

        def stored() -> list[list[float]]:
            found: list[list[float]] = read(page, "gallery/marks")["vertices"]["points"]
            return found

        def drawn(index: int, point: list[float]) -> None:
            probe = _probe(page, view)
            assert probe["vertices"] == stored()
            box = page.locator(f"[data-view-id='{view}'] [data-vertex='{index}']").bounding_box()
            assert box is not None
            centre = (box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
            assert centre == pytest.approx(_pixel(probe, *point), abs=0.5)

        before = stored()
        read_before = _probe(page, view)["scene"]
        _focus(page, view)
        page.keyboard.press("]")
        page.keyboard.press("]")
        assert _probe(page, view)["chosen"] == {"kind": "vertex", "index": 0}
        page.keyboard.press("ArrowRight")
        moved = [round(before[0][0] + HUNDREDTH, 2), before[0][1]]
        _wait_probe(page, view, "probe.vertices[0][0] === argument", moved[0])
        assert stored()[0] == moved
        drawn(0, moved)
        page.keyboard.press("Escape")
        # The corner's write has the scene read again, and a map fitted to its window fits again
        # to the one read back: the drag aims at the camera that read leaves.
        _wait_probe(page, view, "probe.scene > argument", read_before)

        probe = _settled(page, view)
        start = _pixel(probe, *before[1])
        end = (start[0] - 40, start[1] + 25)
        _drag(page, start, end)
        _wait_probe(page, view, "probe.vertices[1][0] !== argument", before[1][0])
        dragged = stored()[1]
        assert all(_hundredths(value) for value in dragged)
        assert dragged == pytest.approx(list(_plane(probe, *end)), abs=HUNDREDTH)
        drawn(1, dragged)
        # The marks' outline, drawn while the corner moved, gives way to the scene's once read.
        _wait_probe(page, view, "probe.outline === argument", False)
        assert page.locator(f"[data-view-id='{view}'] [data-outline]").count() == 0
        assert errors == []
    finally:
        page.close()


def _write(page: Page, name: str, values: dict[str, Any]) -> None:
    page.evaluate(
        """async ([name, values]) => {
          const answer = await fetch(`api/write/${name}`, {method: 'POST',
            headers: {'Content-Type': 'application/json'}, body: JSON.stringify(values)});
          if (!answer.ok) throw new Error(await answer.text());
        }""",
        [name, values],
    )


def _outline(page: Page) -> str:
    execute(page, "gallery:clear")
    execute(page, "gallery:outline")
    view = _view(page, OUTLINE)
    _wait_probe(page, view, "probe.vertices !== null")
    return view


def _stored(page: Page) -> dict[str, Any]:
    found: dict[str, Any] = read(page, "gallery/marks")["vertices"]
    return found


def _choose_first_vertex(page: Page, view: str) -> None:
    _focus(page, view)
    page.keyboard.press("]")
    page.keyboard.press("]")
    _wait_probe(page, view, "probe.chosen?.kind === 'vertex' && probe.chosen.index === 0")


def test_ver103_n_a_vertex_chosen_by_keys_is_written(browser: Browser, served: Served) -> None:
    page, errors, _ = opened(browser, served)
    try:
        view = _outline(page)
        _choose_first_vertex(page, view)
        page.wait_for_function(
            "async () => (await (await fetch('api/read/gallery/marks')).json())"
            ".value.vertices.chosen === 0",
            timeout=WRITTEN_WAIT_MS,
        )
        chosen = _stored(page)["chosen"]
        page.keyboard.press("Escape")
        assert chosen == 0
        assert errors == []
    finally:
        page.close()


def test_ver103_n_the_scenes_chosen_vertex_is_drawn_chosen(
    browser: Browser, served: Served
) -> None:
    page, errors, _ = opened(browser, served)
    try:
        view = _outline(page)
        _write(page, "gallery/choose-vertex", {"index": 2})
        _wait_probe(page, view, "probe.chosen?.kind === 'vertex' && probe.chosen.index === 2")
        chosen = _probe(page, view)["chosen"]
        _write(page, "gallery/choose-vertex", {"index": None})
        assert chosen == {"kind": "vertex", "index": 2}
        assert errors == []
    finally:
        page.close()


def test_ver103_n_insert_writes_the_chosen_vertexs_edge_and_delete_the_vertex(
    browser: Browser, served: Served
) -> None:
    page, errors, _ = opened(browser, served)
    try:
        view = _outline(page)
        before = _stored(page)["points"]
        _choose_first_vertex(page, view)
        page.keyboard.press("Insert")
        _wait_probe(page, view, "probe.vertices.length === argument", len(before) + 1)
        inserted = _stored(page)["points"]
        _wait_probe(page, view, "probe.chosen?.kind === 'vertex' && probe.chosen.index === 1")
        page.keyboard.press("Delete")
        _wait_probe(page, view, "probe.vertices.length === argument", len(before))
        after = _stored(page)["points"]
        middle = [round((before[0][k] + before[1][k]) / 2, 2) for k in (0, 1)]
        assert inserted == [before[0], middle, *before[1:]]
        assert after == before
        assert errors == []
    finally:
        page.close()


def test_ver103_n_a_double_click_on_an_edge_writes_that_edge(
    browser: Browser, served: Served
) -> None:
    page, errors, _ = opened(browser, served)
    try:
        view = _outline(page)
        before = _stored(page)["points"]
        probe = _probe(page, view)
        a, b = _pixel(probe, *before[2]), _pixel(probe, *before[3])
        page.mouse.dblclick(a[0] + (b[0] - a[0]) / 3, a[1] + (b[1] - a[1]) / 3)
        _wait_probe(page, view, "probe.vertices.length === argument", len(before) + 1)
        inserted = _stored(page)["points"]
        _write(page, "gallery/remove-vertex", {"index": 3})
        _wait_probe(page, view, "probe.vertices.length === argument", len(before))
        middle = [round((before[2][k] + before[3][k]) / 2, 2) for k in (0, 1)]
        assert inserted == [*before[:3], middle, *before[3:]]
        assert errors == []
    finally:
        page.close()


def test_ver103_n_a_scene_of_another_window_is_fitted_again_while_the_view_is_fitted(
    browser: Browser, served: Served
) -> None:
    page, errors, _ = opened(browser, served)
    try:
        view = _outline(page)
        _focus(page, view)
        page.keyboard.press("0")
        scale = _probe(page, view)["camera"]["scale"]
        _write(page, "gallery/widen-outline", {"wide": True})
        _wait_probe(page, view, "probe.camera.scale < argument * 0.9", scale)
        wide = _probe(page, view)["camera"]["scale"]
        _write(page, "gallery/widen-outline", {"wide": False})
        _wait_probe(page, view, "probe.camera.scale > argument * 1.1", wide)
        assert wide == pytest.approx(scale / 2, rel=1e-9)
        assert errors == []
    finally:
        page.close()


def test_ver103_h_a_map_moved_hidden_and_shown_again_is_mounted_once_and_keeps_its_canvas(
    browser: Browser, served: Served
) -> None:
    page, errors, _ = opened(browser, served)
    try:
        view = _opened_map(page)
        canvas = "(id) => document.querySelector(`[data-view-id='${CSS.escape(id)}'] canvas`)"
        page.evaluate(f"(id) => {{ window.__kept = ({canvas})(id); }}", view)

        def area() -> dict[str, Any]:
            groups = page.evaluate("() => window.__nanopnp.state().groups")
            (found,) = [group for group in groups if view in group["views"]]
            return dict(found)

        # Moved to an area of its own, then hidden behind a view opened there.
        execute(page, "gallery:plane")
        execute(page, "gallery:map")
        before = area()["views"]
        execute(page, "workspace:split-right")
        assert area()["views"] != before
        execute(page, "gallery:map-sodium")
        assert area()["active"] != view
        frames = _probe(page, view)["frames"]
        execute(page, "gallery:map")
        _wait_probe(page, view, "probe.frames > argument", frames)
        state = page.evaluate(
            f"""(id) => {{
              const kept = ({canvas})(id);
              return {{ same: kept === window.__kept,
                        lost: kept.getContext('webgl2').isContextLost() }};
            }}""",
            view,
        )
        assert state == {"same": True, "lost": False}
        assert page.evaluate("(id) => window.__nanopnp.state().mounts[id]", view) == 1
        probe = _probe(page, view)
        assert (probe["canvasCreated"], probe["contextLost"]) == (1, 0)
        assert errors == []
    finally:
        page.close()


HANDLES = "views:map?source=gallery%2Fregions"


def test_ver103_j_a_handle_moved_by_an_arrow_a_click_and_a_drag_is_written_along_its_axis(
    browser: Browser, served: Served
) -> None:
    page, errors, _ = opened(browser, served)
    try:
        execute(page, "gallery:clear")
        execute(page, "gallery:handles")
        view = _view(page, HANDLES)
        _wait_probe(page, view, "probe.handles.length === 2")

        def stored() -> dict[str, dict[str, Any]]:
            listed = read(page, "gallery/handle-marks")["handles"]
            return {each["id"]: each for each in listed}

        def grip(handle: str) -> tuple[float, float]:
            # The handles are drawn anew as the view redraws: a grip's centre is read in the page,
            # in one step, once its rect is there.
            found = page.wait_for_function(
                """(selector) => {
                  const rect = document.querySelector(selector)?.getBoundingClientRect();
                  if (!rect || rect.width === 0) return null;
                  return [rect.x + rect.width / 2, rect.y + rect.height / 2];
                }""",
                arg=f"[data-view-id='{view}'] [data-handle='{handle}'] rect",
                timeout=DRAWN_WAIT_MS,
            ).json_value()
            return found[0], found[1]

        before = stored()
        _focus(page, view)
        page.keyboard.press("]")
        assert _probe(page, view)["chosen"] == {"kind": "handle", "id": "face"}
        page.keyboard.press("ArrowUp")
        page.keyboard.press("Shift+ArrowUp")
        moved = round(before["face"]["at_nm"] + 0.11, 2)
        _wait_probe(page, view, "probe.handles[0].at_nm === argument", moved)
        assert stored()["face"]["at_nm"] == moved
        assert stored()["face"]["span_nm"] == before["face"]["span_nm"]
        probe = _probe(page, view)
        assert grip("face")[1] == pytest.approx(_pixel(probe, 0.0, moved)[1], abs=0.5)

        # A click moves the chosen handle to it, along its axis alone.
        x, y = _pixel(probe, 1.0, -1.0)
        page.mouse.click(x, y)
        _wait_probe(page, view, "probe.handles[0].at_nm !== argument", moved)
        clicked = stored()["face"]["at_nm"]
        assert _hundredths(clicked)
        assert clicked == pytest.approx(_plane(probe, x, y)[1], abs=HUNDREDTH)
        page.keyboard.press("Escape")

        probe = _settled(page, view)
        start = grip("edge")
        end = (start[0] - 30, start[1] + 20)
        _drag(page, start, end)
        _wait_probe(page, view, "probe.handles[1].at_nm !== argument", before["edge"]["at_nm"])
        edge = stored()["edge"]
        assert _hundredths(edge["at_nm"])
        assert edge["at_nm"] == pytest.approx(_plane(probe, *end)[0], abs=HUNDREDTH)
        assert edge["span_nm"] == before["edge"]["span_nm"]
        drawn = _probe(page, view)
        assert grip("edge")[0] == pytest.approx(_pixel(drawn, edge["at_nm"], 0.0)[0], abs=0.5)
        assert errors == []
    finally:
        page.close()


def test_ver103_j_a_region_chosen_by_keys_is_picked(browser: Browser, served: Served) -> None:
    page, errors, _ = opened(browser, served)
    try:
        execute(page, "gallery:clear")
        execute(page, "gallery:handles")
        view = _view(page, HANDLES)
        _wait_probe(page, view, "probe.handles.length === 2")
        _focus(page, view)
        chosen = None
        for _ in range(4):
            page.keyboard.press("]")
            chosen = _probe(page, view)["chosen"]
            if chosen == {"kind": "pick", "id": "right"}:
                break
        assert chosen == {"kind": "pick", "id": "right"}
        page.keyboard.press("Enter")
        _wait_probe(page, view, "probe.picked.includes('region-right')")
        assert _probe(page, view)["picked"] == ["region-right"]
        assert errors == []
    finally:
        page.close()


# WCAG 2.2's 1.4.12: the text spacing a reader may set, which no text may lose under.
TEXT_SPACING = (
    "* { line-height: 1.5 !important; letter-spacing: 0.12em !important;"
    " word-spacing: 0.16em !important; } p { margin-bottom: 2em !important; }"
)
# The deployed charge's ends, the longest a bar holds: a sign, a number and a unit with a power.
LONG_ENDS = {"high": "4.165e9", "low": "\N{MINUS SIGN}4.165e9"}
BAR_ENDS = """([id, ends]) => {
  const map = document.querySelector(`[data-view-id='${CSS.escape(id)}']`);
  const column = map.querySelector('.np-map-column');
  for (const [which, number] of Object.entries(ends)) {
    const end = column.querySelector(`.np-map-bar-${which} .np-map-bar-text`);
    end.replaceChildren();
    const shown = document.createElement('span');
    shown.className = 'np-map-bar-number';
    shown.textContent = `${which === 'high' ? '≥' : '≤'}\\u202f${number}\\u202f`;
    const unit = document.createElement('span');
    unit.className = 'np-map-bar-unit';
    unit.textContent = 'C m⁻³';
    end.append(shown, document.createElement('wbr'), unit);
  }
  const box = (element) => {
    const { left, right, top, bottom } = element.getBoundingClientRect();
    return { left, right, top, bottom };
  };
  return {
    below: column.classList.contains('np-map-column-below'),
    column: box(column),
    ends: Object.fromEntries(['high', 'low'].map((which) => {
      const end = column.querySelector(`.np-map-bar-${which}`);
      return [which, { ...box(end), overflow: end.scrollWidth - end.clientWidth }];
    })),
  };
}"""


def _ends_whole(found: dict[str, Any]) -> None:
    column, high, low = found["column"], found["ends"]["high"], found["ends"]["low"]
    for end in (high, low):
        assert end["overflow"] <= 0, found
        assert end["left"] >= column["left"] - 0.5, found
        assert end["right"] <= column["right"] + 0.5, found
        assert end["top"] >= column["top"] - 0.5, found
        assert end["bottom"] <= column["bottom"] + 0.5, found
    apart = (
        high["right"] <= low["left"]
        or low["right"] <= high["left"]
        or high["bottom"] <= low["top"]
        or low["bottom"] <= high["top"]
    )
    assert apart, found


def test_ver103_p_a_bars_long_ends_wrap_whole_within_its_column_under_the_text_spacing(
    browser: Browser, served: Served
) -> None:
    page, errors, _ = opened(browser, served)
    try:
        view = _opened_map(page)
        page.add_style_tag(content=TEXT_SPACING)
        page.wait_for_timeout(300)
        found = page.evaluate(BAR_ENDS, [view, LONG_ENDS])
        assert not found["below"]
        _ends_whole(found)
        assert errors == []
    finally:
        page.close()


def test_ver103_p_a_bars_long_ends_wrap_whole_within_its_row_under_a_narrow_map(
    browser: Browser, served: Served
) -> None:
    page, errors, _ = opened(browser, served)
    try:
        # The map alone in the view area, as a narrow window opens a tool's views (WB-96), once
        # every view the workspace restored has drawn: a view closed while it opens logs an error.
        _opened_map(page)
        page.wait_for_function(
            "() => [...document.querySelectorAll('[data-view-id]')].every((node) =>"
            " (window.__nanopnp.state().revs[node.dataset.viewId] ?? 0) >= 1)",
            timeout=DRAWN_WAIT_MS,
        )
        execute(page, "workspace:reset-layout", {"asked": True})
        view = _opened_map(page)
        groups = page.evaluate("() => window.__nanopnp.state().groups")
        assert [group for group in groups if view in group["views"]] == groups, groups
        page.set_viewport_size({"width": 320, "height": 900})
        page.wait_for_function(
            "(id) => document.querySelector(`[data-view-id='${CSS.escape(id)}'] "
            ".np-map-column-below`) !== null",
            arg=view,
            timeout=DRAWN_WAIT_MS,
        )
        page.add_style_tag(content=TEXT_SPACING)
        page.wait_for_timeout(300)
        found = page.evaluate(BAR_ENDS, [view, LONG_ENDS])
        assert found["below"]
        _ends_whole(found)
        assert errors == []
    finally:
        page.close()
