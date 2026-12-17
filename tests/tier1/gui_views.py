"""The shared views' server: the rebuilt workbench in the state ``solved``, with the gallery.

A test file of the shared views imports ``served`` from here as its fixture: the worker's server,
reset at each test's entry by ``gui_server.reset`` and ``reset_views``. The gallery,
``.claude/scripts/gui/gallery/``, is a fixture plugin whose reads build each scene with
``nanopnp.gui.workbench.scenes`` over the solved run, and whose commands open each view.
"""

from __future__ import annotations

import io
import math
from typing import TYPE_CHECKING, Any

import numpy as np
import pytest
from gui_server import GALLERY_SITE, Served, Servers, post, quiet, reset
from PIL import Image

from nanopnp.gui.web.states import SOLVED

if TYPE_CHECKING:
    from playwright.sync_api import Browser, Page

READY = "() => document.body.dataset.ready === 'true' || document.body.dataset.ready === 'failed'"
READY_WAIT_MS = 90_000
# A click's pick is a round trip to the server and a draw, which a loaded runner stretches.
CLICK_WAIT_MS = 30_000


def reset_views(served: Served) -> None:
    """Take the gallery's marks, outline and framing, held in the server's memory, back."""
    post(served, "gallery", "reset")


def shared(servers: Servers) -> Served:
    """Return the worker's server of the shared views, reset for what follows."""
    found = servers.get(SOLVED, GALLERY_SITE)
    reset(found)
    reset_views(found)
    return found


@pytest.fixture
def served(servers: Servers) -> Served:
    return shared(servers)


def opened(browser: Browser, served: Served) -> tuple[Page, list[str], list[str]]:
    """Open the page; return it, its console errors and page errors, and the addresses it asked."""
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    errors: list[str] = []
    asked: list[str] = []
    page.on(
        "console", lambda message: errors.append(message.text) if message.type == "error" else None
    )
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("request", lambda request: asked.append(request.url))
    page.goto(served.url)
    page.wait_for_function(READY, timeout=READY_WAIT_MS)
    assert page.evaluate("() => document.body.dataset.ready") == "true", page.evaluate(
        "() => window.__nanopnp.error"
    )
    return page, errors, asked


def execute(page: Page, command: str, args: dict[str, Any] | None = None) -> None:
    """Run a command of the page, as the palette does."""
    page.evaluate("([id, args]) => window.__nanopnp.execute(id, args)", [command, args or {}])


def read(page: Page, name: str, parameters: dict[str, Any] | None = None) -> Any:  # noqa: ANN401
    """Call a read of the server from the page, as a plugin does, and return its value."""
    return page.evaluate(
        """async ([name, parameters]) => {
          const query = new URLSearchParams(parameters).toString();
          const answer = await fetch(`api/read/${name}${query ? `?${query}` : ""}`);
          return (await answer.json()).value;
        }""",
        [name, parameters or {}],
    )


def probe(page: Page, view: str) -> Any:  # noqa: ANN401
    """Return what ``view`` draws, as its probe gives it, or None where it gives none."""
    return page.evaluate("(id) => window.__nanopnp.probe(id) ?? null", view)


def measure(page: Page, view: str, name: str) -> Any:  # noqa: ANN401
    """Return ``view``'s measure ``name``, found now, which its probe is too costly to hold."""
    return page.evaluate("([id, name]) => window.__nanopnp.measure(id, name) ?? null", [view, name])


def click_residue(page: Page, view: str, x: float, y: float) -> str | None:
    """Click the molecule ``view`` at a page point; return the residue the click picked, once drawn.

    The view counts a click once it has handled it, and names the residue the server answered it
    picked: None where the click hit no residue, or picked again the one picked, which unpicks it.
    """
    before = probe(page, view)["clicks"]
    page.mouse.click(x, y)
    page.wait_for_function(
        "([id, n]) => (window.__nanopnp.probe(id)?.clicks ?? 0) > n",
        arg=[view, before],
        timeout=CLICK_WAIT_MS,
    )
    key: str | None = probe(page, view)["clicked"]
    if key is not None:
        page.wait_for_function(
            "([id, key]) => (window.__nanopnp.probe(id)?.picked ?? []).includes(key)",
            arg=[view, key],
            timeout=CLICK_WAIT_MS,
        )
    return key


def stands(page: Page, measure: str, arg: object, timeout_ms: int = CLICK_WAIT_MS) -> None:
    """Wait until the page's reads are answered and ``measure(arg)`` holds over two frames.

    ``measure`` is a JavaScript function's source; what a change of layout or style moves stands
    once its measure gives the same JSON on two animation frames in a row.
    """
    quiet(page)
    page.wait_for_function(
        f"""async (arg) => {{
          const measure = {measure};
          const before = JSON.stringify(measure(arg));
          await new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(done)));
          return before !== undefined && JSON.stringify(measure(arg)) === before;
        }}""",
        arg=arg,
        timeout=timeout_ms,
    )


def still(page: Page, view: str, quiet_ms: int = 1000, timeout_ms: int = 60_000) -> None:
    """Wait until ``view`` has drawn nothing for ``quiet_ms``: its camera has stopped fitting."""
    page.wait_for_function(
        """async ([id, quiet]) => {
          const draws = () => window.__nanopnp.probe(id)?.draws;
          const before = draws();
          await new Promise((resolve) => setTimeout(resolve, quiet));
          return before !== undefined && draws() === before;
        }""",
        arg=[view, quiet_ms],
        timeout=timeout_ms,
    )


# A pixel is drawn where its colour lies this far from the background's, per channel summed; it is
# deep in the drawing where every pixel within DEPTH of it is drawn too, by default.
INK = 60
DEPTH = 3


def drawn_points(
    page: Page, view: str, count: int = 24, spacing_px: float = 8.0, depth: int = DEPTH
) -> list[tuple[float, float]]:
    """Return page points deep inside what ``view``'s canvas draws, nearest its middle first.

    A click at one lands on the drawing wherever the camera's fit has put it on the canvas. The
    background is the canvas's commonest colour; at most ``count`` points, ``spacing_px`` apart,
    each with every pixel within ``depth`` of it drawn.
    """
    canvas = page.locator(f'[data-view-id="{view}"] canvas')
    # The shot scrolls the canvas into view, which moves its box.
    shot = np.asarray(Image.open(io.BytesIO(canvas.screenshot())).convert("RGB"), dtype=np.int64)
    box = canvas.bounding_box()
    assert box is not None
    packed = (shot[..., 0] << 16) | (shot[..., 1] << 8) | shot[..., 2]
    colours, counts = np.unique(packed, return_counts=True)
    background = colours[np.argmax(counts)]
    back = np.array([background >> 16, (background >> 8) & 255, background & 255])
    ink = np.abs(shot - back).sum(axis=2) > INK
    # Beyond the canvas's edges nothing is drawn.
    padded = np.pad(ink, depth)
    height, width = ink.shape
    deep = ink.copy()
    for dy in range(2 * depth + 1):
        for dx in range(2 * depth + 1):
            deep &= padded[dy : dy + height, dx : dx + width]
    rows, cols = np.nonzero(deep)
    if rows.size == 0:
        return []
    scale = shot.shape[1] / box["width"]
    order = np.argsort((rows - rows.mean()) ** 2 + (cols - cols.mean()) ** 2)
    points: list[tuple[float, float]] = []
    for index in order:
        point = (box["x"] + (cols[index] + 0.5) / scale, box["y"] + (rows[index] + 0.5) / scale)
        if all(math.dist(point, kept) >= spacing_px for kept in points):
            points.append(point)
            if len(points) == count:
                break
    return points
