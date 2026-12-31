"""Comment Mode freezes the window, pins comments in the workbench's own terms, and saves them."""

from __future__ import annotations

import contextlib
import json
import os
import re
import struct
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any
from urllib.parse import parse_qs, urlsplit

import pytest

from tests import REPOSITORY
from tests.gui.gui_frame import execute, ready
from tests.gui.gui_server import CLI, _start, _stop, quiet, require_front_end, require_views

if TYPE_CHECKING:
    from collections.abc import Iterator

    from playwright.sync_api import Browser, Page

TOOL = REPOSITORY / "tools" / "comment-mode"
READY_WAIT_MS = 60_000
WAIT_MS = 20_000
WIDTH, HEIGHT = 1280, 800
FROZEN = "[data-comments] img[data-frozen]"
# A map's probe names its camera once it is drawn: r and z in nm at its centre, CSS pixels per nm.
MAP_DRAWN = """() => Object.values(window.__nanopnp.state().probes ?? {}).some(
  (probe) => probe && probe.camera && probe.plot && probe.plot.width > 0)"""
MAP = """() => {
  const probes = window.__nanopnp.state().probes;
  const id = Object.keys(probes).find((key) => probes[key] && probes[key].camera);
  const probe = window.__nanopnp.probe(id);
  const box = document.querySelector(`[data-view-id="${CSS.escape(id)}"]`).getBoundingClientRect();
  return { id, camera: probe.camera, plot: probe.plot, box: [box.x, box.y, box.width, box.height] };
}"""
# The first form field shown right of the panel Comment Mode draws on the left.
FIELD = """() => {
  for (const node of document.querySelectorAll("[data-field]")) {
    const box = node.getBoundingClientRect();
    if (box.width > 0 && box.height > 0 && box.right > 400 && box.bottom < innerHeight) {
      const y = box.top + Math.min(box.height / 2, 14);
      return { field: node.dataset.field, x: box.right - 12, y };
    }
  }
  return null;
}"""
OFFSET_PX = 20.0
# The map's own readout of the point under the pointer, which it works out from its drawing.
READOUT = re.compile(r"r = ([\u2212-]?[\d.]+) nm, z = ([\u2212-]?[\d.]+) nm")
READ_OUT = "(id) => /^r = /.test(window.__nanopnp.probe(id).readout ?? '')"


@dataclass(frozen=True)
class Saved:
    folder: Path
    session: dict[str, Any]
    report: str
    raw: bytes
    annotated: bytes
    map: dict[str, Any]
    field: dict[str, Any]
    token: str
    retried: str
    notices: list[str]


def _png_size(data: bytes) -> tuple[int, int]:
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def _freeze(page: Page) -> None:
    page.keyboard.press("Control+Shift+K")
    page.wait_for_selector(FROZEN, timeout=WAIT_MS)
    page.wait_for_function(
        "(s) => { const i = document.querySelector(s); return i?.complete && i.naturalWidth > 0; }",
        arg=FROZEN,
        timeout=WAIT_MS,
    )
    page.get_by_role("button", name="Move panel").click()


def _comment(page: Page, number: int, text: str) -> None:
    page.locator(f"[data-comment='{number}'] textarea").fill(text)


def _drive(page: Page, url: str, feedback: Path) -> Saved:
    page.goto(url)
    page.wait_for_function(
        "() => window.__nanopnp && window.__nanopnp.ready", timeout=READY_WAIT_MS
    )
    page.keyboard.press("Control+Alt+2")
    page.wait_for_function(MAP_DRAWN, timeout=READY_WAIT_MS)
    shown = page.evaluate(MAP)
    field = page.evaluate(FIELD)
    assert field is not None, "no form field is shown beside the map"
    plot = shown["plot"]
    x = plot["left"] + plot["width"] / 2 + OFFSET_PX
    y = plot["top"] + plot["height"] / 2 - OFFSET_PX
    page.mouse.move(x, y)
    page.wait_for_function(READ_OUT, arg=shown["id"], timeout=WAIT_MS)
    readout = page.evaluate("(id) => window.__nanopnp.probe(id).readout", shown["id"])
    _freeze(page)
    page.mouse.click(x, y)
    _comment(page, 1, "The potential is too high here.")
    page.locator("input[value='region']").check()
    page.mouse.move(x - 40, y - 30)
    page.mouse.down()
    page.mouse.move(x + 40, y + 30, steps=4)
    page.mouse.up()
    page.locator("input[value='view']").check()
    page.mouse.click(x, y + 40)
    page.locator("input[value='point']").check()
    page.mouse.click(field["x"], field["y"])
    _comment(page, 4, "This field's unit is missing.")
    page.locator("[data-title]").fill("Map and field")
    page.locator("[data-save]").click()
    page.wait_for_selector("[data-comments]", state="detached", timeout=WAIT_MS)
    folder = next(feedback.iterdir())
    # A second freeze into the same session whose file cannot be read: the save is refused, the
    # frozen window stays with Retry, and once the file is whole again the retry saves capture 2.
    whole = (folder / "session.json").read_bytes()
    (folder / "session.json").write_text("{", encoding="utf-8")
    _freeze(page)
    page.mouse.click(x, y)
    page.locator("[data-save]").click()
    page.wait_for_selector("[data-save][data-retry]", timeout=WAIT_MS)
    retried = page.locator(".npc-said").inner_text()
    assert page.locator(FROZEN).count() == 1, "a refused save closed the frozen window"
    (folder / "session.json").write_bytes(whole)
    page.locator("[data-save]").click()
    page.wait_for_selector("[data-comments]", state="detached", timeout=WAIT_MS)
    notices = [each["text"] for each in page.evaluate("() => window.__nanopnp.state().notices")]
    captures = folder / "captures"
    return Saved(
        folder=folder,
        session=json.loads((folder / "session.json").read_text(encoding="utf-8")),
        report=(folder / "REPORT.md").read_text(encoding="utf-8"),
        raw=(captures / "01-raw.png").read_bytes(),
        annotated=(captures / "01-annotated.png").read_bytes(),
        map={**shown, "x": x, "y": y, "readout": readout},
        field=field,
        token=parse_qs(urlsplit(url).query)["token"][0],
        retried=retried,
        notices=notices,
    )


# Comment Mode's wheel, which `uv run just web` builds; skipped or failed as the front end is.
def _wheel() -> Path:
    wheels = sorted((TOOL / "dist").glob("*.whl"))
    if wheels:
        return wheels[-1]
    message = f"Comment Mode's wheel is not built ({TOOL / 'dist'}): run `uv run just web`"
    if os.environ.get("NANOPNP_REQUIRE_BROWSER") == "1":
        pytest.fail(f"NANOPNP_REQUIRE_BROWSER=1 and {message}")
    pytest.skip(message)


# A server with Comment Mode installed, for its caller alone: its page's address, and the folder
# that the saved comments go to.
@contextlib.contextmanager
def _commented(tmp_path_factory: pytest.TempPathFactory) -> Iterator[tuple[str, Path]]:
    require_front_end()
    require_views()
    # Installed for this server alone, as `just comment-mode` runs it beside the environment.
    site = tmp_path_factory.mktemp("site")
    with zipfile.ZipFile(_wheel()) as archive:
        archive.extractall(site)
    paths = [str(site), *filter(None, [os.environ.get("PYTHONPATH")])]
    feedback = tmp_path_factory.mktemp("feedback")
    with pytest.MonkeyPatch.context() as patch:
        patch.setenv("PYTHONPATH", os.pathsep.join(paths))
        patch.setenv("NANOPNP_DEV_TOOLS", "1")
        patch.setenv("NANOPNP_FEEDBACK", str(feedback))
        config = tmp_path_factory.mktemp("config")
        process, found = _start("--state", "charged-tube", entry=CLI, config=config)
    try:
        yield found.group(1), feedback
    finally:
        _stop(process)


@pytest.fixture(scope="module")
def saved(tmp_path_factory: pytest.TempPathFactory, browser: Browser) -> Iterator[Saved]:
    with _commented(tmp_path_factory) as (url, feedback):
        page = browser.new_page(viewport={"width": WIDTH, "height": HEIGHT})
        try:
            yield _drive(page, url, feedback)
        finally:
            page.close()


def _annotations(saved: Saved, capture: int = 0) -> list[dict[str, Any]]:
    return list(saved.session["captures"][capture]["annotations"])


def test_the_frozen_picture_is_the_window_at_its_pixels_and_the_annotated_one_draws_the_pins(
    saved: Saved,
) -> None:
    assert saved.raw.startswith(b"\x89PNG") and saved.annotated.startswith(b"\x89PNG")
    assert _png_size(saved.raw) == (WIDTH, HEIGHT)
    assert _png_size(saved.annotated) == (WIDTH, HEIGHT)
    assert saved.raw != saved.annotated


def test_a_comment_on_a_field_map_is_anchored_at_its_r_and_z_and_its_view(saved: Saved) -> None:
    point, region, view, field = _annotations(saved)
    assert [point["kind"], region["kind"], view["kind"], field["kind"]] == [
        "point",
        "region",
        "view",
        "point",
    ]
    read = READOUT.search(saved.map["readout"])
    assert read is not None, f"the map's readout names no r and z: {saved.map['readout']!r}"
    r, z = (float(each.replace("\u2212", "-")) for each in read.groups())
    for each in (point, region, view):
        assert each["anchor"]["view"]["id"] == saved.map["id"]
        assert each["anchor"]["view"]["kind"] == "views:map"
    # The readout writes r and z to 0.01 nm and the anchor to 0.001 nm: they differ by at most half
    # of the one and half of the other.
    assert point["anchor"]["map"]["r_nm"] == pytest.approx(r, rel=0, abs=5.5e-3)
    assert point["anchor"]["map"]["z_nm"] == pytest.approx(z, rel=0, abs=5.5e-3)
    assert z != 0.0, "the point lies off the axis z = 0, so a sign of z is checked"
    assert region["box"] == pytest.approx([saved.map["x"] - 40, saved.map["y"] - 30, 80, 60])
    assert view["box"] == pytest.approx(saved.map["box"])
    assert point["text"] == "The potential is too high here."


def test_a_comment_on_a_form_field_is_anchored_at_its_case_path(saved: Saved) -> None:
    field = _annotations(saved)[3]
    assert field["anchor"]["field"] == saved.field["field"]
    assert f"field `{saved.field['field']}`" in saved.report


def test_the_bundle_holds_the_session_the_telemetry_and_no_launch_token(saved: Saved) -> None:
    assert saved.folder.name.endswith("-map-and-field")
    assert saved.session["session"] == saved.folder.name
    assert [capture["number"] for capture in saved.session["captures"]] == [1, 2]
    telemetry = saved.session["captures"][0]["telemetry"]
    assert telemetry["state"]["suite"] == "meso"
    assert telemetry["project"]["name"] == "charged-tube"
    assert "entries" in telemetry["queue"]
    assert isinstance(telemetry["console"], list) and isinstance(telemetry["failed"], list)
    text = (saved.folder / "session.json").read_text(encoding="utf-8")
    assert saved.token not in text and saved.token not in saved.report
    assert "## Capture 02" in saved.report


def test_a_refused_save_keeps_the_frozen_window_and_its_retry_saves(saved: Saved) -> None:
    assert "cannot be read" in saved.retried
    assert any("saved capture 2" in each for each in saved.notices), saved.notices


# Captures the assistant's page with `key` typed in the key's box and not sent; returns the
# picture and the folder of the bundle.
def _typed(page: Page, url: str, feedback: Path, key: str) -> tuple[bytes, Path]:
    before = set(feedback.iterdir())
    page.goto(url)
    ready(page)
    box = page.locator("[data-region='assistant'] [data-key-box]")
    box.fill(key)
    quiet(page)
    _freeze(page)
    page.mouse.click(WIDTH / 2, HEIGHT / 2)
    page.locator("[data-title]").fill("The key")
    page.locator("[data-save]").click()
    page.wait_for_selector("[data-comments]", state="detached", timeout=WAIT_MS)
    (folder,) = set(feedback.iterdir()) - before
    (raw,) = folder.rglob("*-raw.png")
    return raw.read_bytes(), folder


def test_ver153_b_a_key_typed_in_the_assistants_box_is_in_no_picture_and_no_file_of_a_bundle(
    tmp_path_factory: pytest.TempPathFactory, browser: Browser
) -> None:
    # A picture that draws the box's letters, or a file that keeps its value, gives the key to
    # whoever reads the comments.
    narrow, wide = "sk-illiilliilliilli", "sk-WWMMWWMMWWMMWWMM"
    with _commented(tmp_path_factory) as (url, feedback):
        pictures = []
        page = browser.new_page(viewport={"width": WIDTH, "height": HEIGHT})
        page.goto(url)
        ready(page)
        execute(page, "app:toggle-assistant")
        quiet(page)
        page.close()
        for key in (narrow, wide, narrow + "i"):
            # Each in a tab of its own, so that a bundle holds one capture and no notice of another.
            page = browser.new_page(viewport={"width": WIDTH, "height": HEIGHT})
            try:
                picture, folder = _typed(page, url, feedback, key)
            finally:
                page.close()
            pictures.append(picture)
            files = [path for path in folder.rglob("*") if path.is_file()]
            assert len(files) >= 4
            assert [path.name for path in files if key.encode() in path.read_bytes()] == []
        assert pictures[0] == pictures[1]
        # One dot more shows, so the box is in the picture.
        assert pictures[2] != pictures[0]
