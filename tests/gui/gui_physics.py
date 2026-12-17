"""Physics' server and page: the rebuilt workbench in a state, without the gallery, and its suite.

A test file of Physics imports ``served`` and the helpers from here. Each server keeps its own
``NANOPNP_CONFIG``, a temporary folder, and imports its state's fixture as a project.
"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING, Any
from urllib.parse import quote

from nanopnp.api.project import Project
from tests.gui.gui_server import post
from tests.gui.gui_views import execute, read

if TYPE_CHECKING:
    from playwright.sync_api import Page

    from tests.gui.gui_server import Served, Servers

FORM_WAIT_MS = 30_000
WRITTEN_WAIT_MS = 30_000

SELECTED_ROWS = (
    "() => [...document.querySelectorAll('[role=row][aria-selected=true] [data-tool-row]')]"
    ".map((e) => e.dataset.toolRow)"
)
FOCUSED = "() => document.activeElement?.closest('[data-field]')?.dataset.field ?? null"


def served(servers: Servers, state: str, own: str | None = None) -> Served:
    """Return the worker's server of ``state``, with no plugin; ``own`` names one for a file."""
    return servers.get(state, own=own)


def reset_physics(served: Served) -> None:
    """Forget each physics model's change kept for its Undo, as the page's Dismiss does."""
    assert served.root is not None
    for name in Project.open(served.root).items("physics"):
        post(
            served,
            "physics",
            "set",
            {
                "root": str(served.root),
                "item": f"physics/{name}",
                "tool": "physics:equations",
                "action": "dismiss",
            },
        )


def show_physics(page: Page) -> str:
    """Show Physics and return the physics model it opens on, ``physics/<name>``."""
    execute(page, "app:suite-physics")
    page.wait_for_function(
        "() => (window.__nanopnp.state().selection ?? '').startsWith('physics/')",
        timeout=FORM_WAIT_MS,
    )
    item: str = page.evaluate("() => window.__nanopnp.state().selection")
    return item


def select_tool(page: Page, item: str, tool: str) -> None:
    """Select a tool's row under ``item`` in the tree, and wait for its form."""
    page.locator(f"[data-tool-row='{item}#physics:{tool}']").click()
    page.wait_for_selector(form(tool, "[data-field='shown-in']"), timeout=FORM_WAIT_MS)


def form(tool: str, inner: str = "") -> str:
    """Return the selector of a tool's form in the properties pane, or of ``inner`` in it."""
    return f"[data-region='properties'] [data-tool='physics:{tool}'] {inner}".strip()


def field(tool: str, path: str) -> str:
    """Return the selector of a field of a tool's form."""
    return form(tool, f"[data-field='{path}']")


def view_id(kind: str, read_name: str, item: str, title: str) -> str:
    """Return the id of the view a Physics tool opens for ``item``."""
    model = item.removeprefix("physics/")
    subject = {
        "item": item,
        "model": model,
        "source": f"physics/{read_name}",
        "title": f"{title}, {model}",
    }
    query = "&".join(f"{key}={quote(value, safe='')}" for key, value in sorted(subject.items()))
    return f"{kind}?{query}"


def state(page: Page) -> dict[str, Any]:
    """Return the page's state, as its test hook gives it."""
    found: dict[str, Any] = page.evaluate("() => window.__nanopnp.state()")
    return found


def drawn(page: Page, view: str, at_least: int = 1) -> None:
    """Wait until ``view`` is drawn ``at_least`` times."""
    page.wait_for_function(
        "([id, n]) => (window.__nanopnp.state().revs[id] ?? 0) >= n",
        arg=[view, at_least],
        timeout=FORM_WAIT_MS,
    )


def root(page: Page) -> Path:
    """Return the folder of the project the page shows."""
    return Path(read(page, "frame/project")["root"])


def choose(page: Page, selector: str, key: str) -> None:
    """Open the choice at ``selector`` and pick its option ``key``."""
    page.locator(f"{selector} button.np-SelectButton").click()
    page.locator(f"[role='option'][data-key='{key}']").click()
