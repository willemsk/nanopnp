"""VER-103: the shared map draws the server's scene, and every number it shows is the library's."""

from __future__ import annotations

import re
from pathlib import Path
from typing import TYPE_CHECKING, Any
from urllib.parse import urlsplit

import numpy as np
import pytest

from nanopnp.api.results import RunData
from nanopnp.gui.workbench.interface import Look
from nanopnp.gui.workbench.scenes import display_of
from nanopnp.post.fields import field_at, field_values
from tests.gui.gui_server import VIEWPORT
from tests.gui.gui_views import execute, opened, read, served, shared

if TYPE_CHECKING:
    from collections.abc import Callable

    from playwright.sync_api import Browser, BrowserContext, Page

    from nanopnp.post.fields import SolutionFields
    from tests.gui.gui_server import Served, Servers

__all__ = ["served"]

DRAWN_WAIT_MS = 60_000


@pytest.fixture(scope="module")
def run_fields(browser: Browser, servers: Servers) -> SolutionFields:
    # A module's fixture outlives each test's page, so it opens its own.
    page, _, _ = opened(browser.new_page(viewport=VIEWPORT), shared(servers))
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


def _view(page: Page, view: str) -> str:
    page.wait_for_function(
        "(id) => (window.__nanopnp.state().revs[id] ?? 0) > 0", arg=view, timeout=DRAWN_WAIT_MS
    )
    return view


def _probe(page: Page, view: str) -> dict[str, Any]:
    found: dict[str, Any] = page.evaluate("(id) => window.__nanopnp.probe(id)", view)
    return found


def _opened_map(page: Page, command: str = "gallery:map", view: str = POTENTIAL) -> str:
    execute(page, command)
    return _view(page, view)


def _start_on(new_context: Callable[..., BrowserContext], served: Served, suite: str) -> None:
    # Save the project's workspace showing ``suite`` without laying out a page; the next test's
    # reset puts the project's file back.
    context = new_context()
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


IMPORTED = re.compile(r"""\bfrom\s*["'`]\./([\w-]+\.js)["'`]""")
"""A module that a built chunk imports as it loads, beside it."""


def _chunk_of(page: Page, served: Served, kind: str) -> set[str]:
    # The chunk that the module of `views` loads for ``kind``, and the modules it imports.
    def text(name: str) -> str:
        answer = page.context.request.get(f"{served.origin}/plugins/views/{name}")
        assert answer.ok, name
        return answer.text()

    named = re.search(rf"\b{kind}:\(\)=>import\([\"'`]\./([\w-]+\.js)[\"'`]\)", text("index.js"))
    assert named is not None, kind
    found, waiting = set[str](), {named[1]}
    while waiting:
        name = waiting.pop()
        found.add(name)
        waiting |= set(IMPORTED.findall(text(name))) - found
    return found


def _asked_of_views(asked: list[str]) -> set[str]:
    paths = (urlsplit(url).path for url in asked)
    return {path.split("/plugins/views/", 1)[1] for path in paths if "/plugins/views/" in path}


def test_ver103_a_before_a_view_opens_the_page_asks_only_the_plugins_module_and_styles(
    page: Page, new_context: Callable[..., BrowserContext], served: Served
) -> None:
    # Study opens its Case table at the start, and no other view of `views`. Once that is drawn, so
    # that each of its modules is asked, the page has asked for nothing that is not the table's own.
    _start_on(new_context, served, "study")
    page, errors, asked = opened(page, served)
    _view(page, page.locator("[data-view-id^='views:table']").get_attribute("data-view-id") or "")
    start = {"index.js", "plugin.json", "views.css", "map/map.css", "plot/plot.css"}
    table = _chunk_of(page, served, "table")
    before = _asked_of_views(asked)
    assert "index.js" in before
    assert before - start == table
    _opened_map(page)
    drawn = _asked_of_views(asked) - before
    assert drawn, "the map's own chunk"
    assert drawn == _chunk_of(page, served, "map") - table
    assert errors == []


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
        f"([id, argument]) => {{ const probe = window.__nanopnp.probe(id); return {test}; }}",
        arg=[view, argument],
        timeout=WRITTEN_WAIT_MS,
    )


def test_ver103_c_a_probe_placed_by_keys_alone_holds_field_at_and_shows_the_servers_text(
    page: Page, served: Served, run_fields: SolutionFields
) -> None:
    page, errors, _ = opened(page, served)
    execute(page, "gallery:clear")
    view = _opened_map(page)
    _focus(page, view)
    page.keyboard.press("p")
    # The probe starts at the camera's centre once focused: a map framed from r = 0 moves its
    # centre as the readout's lines change the plot's height.
    start = _probe(page, view)["pending"]["at"]
    _press_towards(page, start[0], LUMEN_NM[0], "ArrowRight", "ArrowLeft")
    _press_towards(page, start[1], LUMEN_NM[1], "ArrowUp", "ArrowDown")
    page.keyboard.press("Enter")
    _wait_probe(page, view, "probe.probes.length === 1")
    (placed,) = _probe(page, view)["probes"]
    stored = read(page, "gallery/marks", {"quantity": "potential"})["probes"]
    assert stored == [placed]
    assert (placed["r_nm"], placed["z_nm"]) == pytest.approx(LUMEN_NM, abs=1e-9)
    assert _hundredths(placed["r_nm"]) and _hundredths(placed["z_nm"])
    _, factor = display_of("potential", Look())
    nodal = np.abs(field_values(run_fields, "potential")[2]).max() * factor
    expected = field_at(
        run_fields, "potential", np.array([placed["r_nm"]]), np.array([placed["z_nm"]])
    )[0]
    assert abs(placed["value"] - expected * factor) <= 1e-12 * nodal
    shown = page.locator(f"[data-view-id='{view}'] .np-map-probe text").all_text_contents()
    assert shown == [placed["text"]]
    assert errors == []
