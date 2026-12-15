"""The shared views' server: the rebuilt workbench in the state ``solved``, with the gallery.

A test file of the shared views imports ``served`` and ``browser`` from here as its fixtures. The
gallery, ``.claude/scripts/gui/gallery/``, is a fixture plugin whose reads build each scene with
``nanopnp.gui.workbench.scenes`` over the solved run, and whose commands open each view.
"""

from __future__ import annotations

import importlib.util
import io
import math
import os
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from types import ModuleType
from typing import TYPE_CHECKING, Any
from urllib.parse import urlsplit

import numpy as np
import pytest
from PIL import Image
from test_gui_screens import CLI, _launch, _start, _stop
from test_gui_workbench import require_front_end

from nanopnp.gui.workbench.app import STATIC

if TYPE_CHECKING:
    from playwright.sync_api import Browser, Page

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / ".claude" / "scripts" / "gui"
GALLERY = SCRIPTS / "gallery" / "gallery.py"

READY = "() => document.body.dataset.ready === 'true' || document.body.dataset.ready === 'failed'"
READY_WAIT_MS = 90_000
# A click's pick is a round trip to the server and a draw, which a loaded runner stretches.
CLICK_WAIT_MS = 30_000


def script(path: Path, name: str) -> ModuleType:
    """Return a kept script, loaded from its file as the module ``name``."""
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def gallery() -> ModuleType:
    """Return the gallery's module, loaded from its file."""
    return script(GALLERY, "gallery_fixture")


def require_views() -> None:
    """Skip, or fail under ``NANOPNP_REQUIRE_BROWSER=1``, where the plugin views is not built."""
    require_front_end()
    if (STATIC / "plugins" / "views" / "plugin.json").is_file():
        return
    message = "the plugin views is not built: run `uv run just web`"
    if os.environ.get("NANOPNP_REQUIRE_BROWSER") == "1":
        pytest.fail(f"NANOPNP_REQUIRE_BROWSER=1 and {message}")
    pytest.skip(message)


@dataclass(frozen=True)
class Served:
    """A running server: its page's address, its origin and its configuration folder."""

    url: str
    origin: str
    config: Path


@contextmanager
def serve(
    tmp_path_factory: pytest.TempPathFactory,
    state: str = "solved",
    *,
    with_gallery: bool = True,
    project: Path | None = None,
) -> Iterator[Served]:
    """Start the workbench in ``state`` or on a ``project`` folder, with the gallery where asked."""
    require_views()
    sites = [gallery().install(tmp_path_factory.mktemp("gallery-site"))] if with_gallery else []
    paths = [*map(str, sites), *filter(None, [os.environ.get("PYTHONPATH")])]
    with pytest.MonkeyPatch.context() as patch:
        patch.setenv("PYTHONPATH", os.pathsep.join(paths))
        config = tmp_path_factory.mktemp(f"config-{state if project is None else project.name}")
        given = ["--state", state] if project is None else [str(project)]
        process, found = _start(*given, entry=CLI, config=config)
    parts = urlsplit(found.group(1))
    try:
        yield Served(found.group(1), f"{parts.scheme}://{parts.netloc}", config)
    finally:
        _stop(process)


@pytest.fixture(scope="module")
def served(tmp_path_factory: pytest.TempPathFactory) -> Iterator[Served]:
    with serve(tmp_path_factory) as found:
        yield found


@pytest.fixture(scope="module")
def browser() -> Iterator[Browser]:
    handle, chromium = _launch()
    yield chromium
    chromium.close()
    handle.stop()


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
