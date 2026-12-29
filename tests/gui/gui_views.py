"""The shared views' server: the rebuilt workbench in the state ``solved``, with the gallery.

A test file of the shared views imports ``served`` from here as its fixture: the worker's server,
reset at each test's entry by ``gui_server.reset`` and ``reset_views``. The gallery,
``.claude/scripts/gui/gallery/``, is a fixture plugin whose reads build each scene with
``nanopnp.gui.workbench.scenes`` over the solved run, and whose commands open each view.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest

from nanopnp.gui.workbench.states import SOLVED
from tests.gui.gui_server import GALLERY_SITE, Served, Servers, post, quiet, reset

if TYPE_CHECKING:
    from playwright.sync_api import Page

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


def opened(page: Page, served: Served) -> tuple[Page, list[str], list[str]]:
    """Open the page; return it, its console errors and page errors, and the addresses it asked."""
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


def measure(page: Page, view: str, name: str) -> Any:  # noqa: ANN401
    """Return ``view``'s measure ``name``, found now, which its probe is too costly to hold."""
    return page.evaluate("([id, name]) => window.__nanopnp.measure(id, name) ?? null", [view, name])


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
