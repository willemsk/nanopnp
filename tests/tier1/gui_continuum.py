"""Continuum's server and page: the rebuilt workbench in a state, with no gallery, and its suite.

A test file of Continuum imports ``served`` and the helpers from here. Each server keeps its own
``NANOPNP_CONFIG``, a temporary folder, and imports its state's fixture as a project.
"""

from __future__ import annotations

import time
from collections.abc import Callable
from pathlib import Path
from typing import TYPE_CHECKING, Any
from urllib.parse import quote

import pytest
from gui_physics import FORM_WAIT_MS, served
from gui_views import execute, read

if TYPE_CHECKING:
    from playwright.sync_api import Page

__all__ = ["served"]

BUILD_WAIT_MS = 90_000
"""How long a build of the charged tube's region or mesh, through the queue, may take."""

TOOLS = {
    "region": (("views:map", "region", "Region"),),
    "mesh": (("views:map", "mesh", "Mesh"), ("views:plot", "quality", "Mesh quality")),
    "exposed": (("views:table", "exposed", "Exposed values"),),
}
"""Each tool, by its noun: the kind, the read and the title of each view it opens."""


def show_continuum(page: Page) -> str:
    """Show Continuum and return the continuum model it opens on, ``continuum/<name>``."""
    execute(page, "app:suite-continuum")
    page.wait_for_function(
        "() => (window.__nanopnp.state().selection ?? '').startsWith('continuum/')",
        timeout=FORM_WAIT_MS,
    )
    item: str = page.evaluate("() => window.__nanopnp.state().selection")
    return item


def row(item: str, tool: str) -> str:
    """Return the selector of a tool's row under ``item`` in the tree."""
    return f"[data-tool-row='{item}#continuum:{tool}']"


def select_tool(page: Page, item: str, tool: str) -> None:
    """Select a tool's row under ``item`` in the tree, and wait for its form."""
    page.locator(row(item, tool)).click()
    page.wait_for_selector(form(tool, "[data-field='built-over']"), timeout=FORM_WAIT_MS)


def form(tool: str, inner: str = "") -> str:
    """Return the selector of a tool's form in the properties pane, or of ``inner`` in it."""
    return f"[data-region='properties'] [data-tool='continuum:{tool}'] {inner}".strip()


def field(tool: str, path: str) -> str:
    """Return the selector of a field of a tool's form."""
    return form(tool, f"[data-field='{path}']")


def view_ids(tool: str, item: str) -> list[str]:
    """Return the ids of the views a Continuum tool opens for ``item``, in its order."""
    model = item.removeprefix("continuum/")
    found = []
    for kind, read_name, title in TOOLS[tool]:
        subject = {
            "item": item,
            "model": model,
            "source": f"continuum/{read_name}",
            "title": f"{title}, {model}",
            "tool": tool,
        }
        query = "&".join(f"{key}={quote(value, safe='')}" for key, value in sorted(subject.items()))
        found.append(f"{kind}?{query}")
    return found


def state(page: Page) -> dict[str, Any]:
    """Return the page's state, as its test hook gives it."""
    found: dict[str, Any] = page.evaluate("() => window.__nanopnp.state()")
    return found


def probe(page: Page, view: str) -> dict[str, Any]:
    """Return what the map ``view`` draws, as its test hook gives it."""
    found: dict[str, Any] = page.evaluate("(id) => window.__nanopnp.probe(id)", view)
    return found


def drawn(page: Page, view: str, at_least: int = 1) -> None:
    """Wait until ``view`` is drawn ``at_least`` times."""
    page.wait_for_function(
        "([id, n]) => (window.__nanopnp.state().revs[id] ?? 0) >= n",
        arg=[view, at_least],
        timeout=FORM_WAIT_MS,
    )


def row_state(
    page: Page, item: str, tool: str, wanted: str, timeout_ms: int = FORM_WAIT_MS
) -> None:
    """Wait until a tool's row under ``item`` reads the state ``wanted``."""
    page.wait_for_selector(f"{row(item, tool)}[data-state='{wanted}']", timeout=timeout_ms)


def root(page: Page) -> Path:
    """Return the folder of the project the page shows."""
    return Path(read(page, "frame/project")["root"])


def choose(page: Page, selector: str, key: str) -> None:
    """Open the choice at ``selector`` and pick its option ``key``."""
    page.locator(f"{selector} button.np-SelectButton").click()
    page.locator(f"[role='option'][data-key='{key}']").click()


def write(page: Page, name: str, body: dict[str, Any]) -> int:
    """Call Continuum's write ``name`` from the page, as its front end does; return the status."""
    status: int = page.evaluate(
        """async ([name, body]) => (await fetch(`api/write/continuum/${name}`, {
          method: 'POST', headers: {'content-type': 'application/json'},
          body: JSON.stringify(body)})).status""",
        [name, body],
    )
    return status


def until(test: Callable[[], bool], what: str, timeout_ms: int = BUILD_WAIT_MS) -> None:
    """Wait until ``test`` holds; fail naming ``what`` after ``timeout_ms``."""
    deadline = time.monotonic() + timeout_ms / 1000
    while not test():
        if time.monotonic() > deadline:
            pytest.fail(f"not within {timeout_ms} ms: {what}")
        time.sleep(0.1)


def pixel(found: dict[str, Any], r: float, z: float) -> tuple[float, float]:
    """Return the page's pixel of the point (r, z) of a map, from its probe."""
    camera, plot = found["camera"], found["plot"]
    (centre_r, centre_z), scale = camera["centre"], camera["scale"]
    return (
        plot["left"] + plot["width"] / 2 + (r - centre_r) * scale,
        plot["top"] + plot["height"] / 2 - (z - centre_z) * scale,
    )
