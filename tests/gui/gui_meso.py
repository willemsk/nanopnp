"""Meso's servers and page: the pore's project or a state, with no gallery, and its suite.

A test file of Meso imports ``served`` and the helpers from here. ``served(..., "pore")`` serves
the project ``.claude/scripts/gui/pore.py`` builds of residues 100 to 130, whose continuum model
``pore`` is walked to its charge over ``pore-prepared``; any other name is a state, served as
``gui_physics.py:served`` serves it. Each server keeps its own ``NANOPNP_CONFIG``, a temporary
folder.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any
from urllib.parse import quote

from tests.gui.gui_molecular import BUILD_WAIT_MS, PORE, RESIDUES, served, until
from tests.gui.gui_physics import FORM_WAIT_MS
from tests.gui.gui_views import execute

if TYPE_CHECKING:
    from playwright.sync_api import Page

__all__ = ["BUILD_WAIT_MS", "PORE", "RESIDUES", "served", "until"]

TOOLS = ("density", "outline", "charge")
"""Meso's tools, by their nouns, in the tree's order."""

VIEWS = (
    ("views:molecule", "scene", "Structure"),
    ("views:map", "map", "Map"),
    ("views:table", "residues", "Residues"),
)
"""The views every Meso tool opens: the kind, the read and the title of each."""


def show_meso(page: Page) -> str:
    """Show Meso and return the continuum model it opens on, ``continuum/<name>``."""
    execute(page, "app:suite-meso")
    page.wait_for_function(
        "() => (window.__nanopnp.state().selection ?? '').startsWith('continuum/')",
        timeout=FORM_WAIT_MS,
    )
    item: str = page.evaluate("() => window.__nanopnp.state().selection")
    return item


def row(item: str, tool: str) -> str:
    """Return the selector of a tool's row under ``item`` in the tree."""
    return f"[data-tool-row='{item}#meso:{tool}']"


def form(tool: str, inner: str = "") -> str:
    """Return the selector of a tool's form in the properties pane, or of ``inner`` in it."""
    return f"[data-region='properties'] [data-tool='meso:{tool}'] {inner}".strip()


def field(tool: str, path: str) -> str:
    """Return the selector of a field of a tool's form."""
    return form(tool, f"[data-field='{path}']")


def action(tool: str, name: str) -> str:
    """Return the selector of an action's button in a tool's form."""
    return form(tool, f"button[data-action='{name}']")


def select_tool(page: Page, item: str, tool: str) -> None:
    """Select a tool's row under ``item`` in the tree, and wait for its form."""
    page.locator(row(item, tool)).click()
    page.wait_for_selector(form(tool, "[data-field='built-over']"), timeout=FORM_WAIT_MS)


def view_ids(item: str) -> list[str]:
    """Return the ids of the views every Meso tool opens for ``item``, in their order."""
    model = item.removeprefix("continuum/")
    found = []
    for kind, read_name, title in VIEWS:
        subject = {
            "item": item,
            "model": model,
            "source": f"meso/{read_name}",
            "title": f"{title}, {model}",
        }
        query = "&".join(f"{key}={quote(value, safe='')}" for key, value in sorted(subject.items()))
        found.append(f"{kind}?{query}")
    return found


def state(page: Page) -> dict[str, Any]:
    """Return the page's state, as its test hook gives it."""
    found: dict[str, Any] = page.evaluate("() => window.__nanopnp.state()")
    return found


def probe(page: Page, view: str) -> dict[str, Any]:
    """Return what ``view`` draws, as its test hook gives it."""
    found: dict[str, Any] = page.evaluate("(id) => window.__nanopnp.probe(id)", view)
    return found


def drawn(page: Page, view: str, at_least: int = 1, timeout_ms: int = FORM_WAIT_MS) -> None:
    """Wait until ``view`` is drawn ``at_least`` times."""
    page.wait_for_function(
        "([id, n]) => (window.__nanopnp.state().revs[id] ?? 0) >= n",
        arg=[view, at_least],
        timeout=timeout_ms,
    )


def row_state(
    page: Page, item: str, tool: str, wanted: str, timeout_ms: int = FORM_WAIT_MS
) -> None:
    """Wait until a tool's row under ``item`` reads the state ``wanted``."""
    page.wait_for_selector(f"{row(item, tool)}[data-state='{wanted}']", timeout=timeout_ms)


def write(page: Page, name: str, body: dict[str, Any]) -> int:
    """Call Meso's write ``name`` from the page, as its front end does; return the status."""
    status: int = page.evaluate(
        """async ([name, body]) => (await fetch(`api/write/meso/${name}`, {
          method: 'POST', headers: {'content-type': 'application/json'},
          body: JSON.stringify(body)})).status""",
        [name, body],
    )
    return status
