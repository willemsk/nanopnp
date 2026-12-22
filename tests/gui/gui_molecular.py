"""Molecular's servers and page: the pore's project or a state, with no gallery, and its suite.

A test file of Molecular imports ``served`` and the helpers from here. ``served(..., "pore")``
serves a copy of the project ``.claude/scripts/gui/pore.py`` builds of residues 100 to 130, built
once per run; any other name is a state, served as ``gui_physics.py:served`` serves it. Each
server keeps its own ``NANOPNP_CONFIG``, a temporary folder.
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import TYPE_CHECKING, Any
from urllib.parse import quote

from nanopnp.api.project import Project
from tests.gui import gui_server
from tests.gui.gui_physics import FORM_WAIT_MS, served
from tests.gui.gui_server import PORE, RESIDUES, pore, post
from tests.gui.gui_views import execute, read

__all__ = ["PORE", "RESIDUES", "pore", "served"]

if TYPE_CHECKING:
    from playwright.sync_api import Page

    from tests.gui.gui_server import Served

BUILD_WAIT_MS = 120_000
"""How long a build of the pore's ensemble or protonation, through the queue, may take."""

STRUCTURE = ("views:molecule", "scene", "structure", "Structure")
GROUPS = ("views:table", "groups", None, "Titratable groups")
RMSD = ("views:plot", "rmsd", None, "Frames' RMSD")
TITRATION = ("views:plot", "titration", None, "Net charge against pH")
TOOLS: dict[str, tuple[tuple[str, str, str | None, str], ...]] = {
    "prepare": (("views:molecule", "scene", "orientation", "Orientation"),),
    "ensemble": (STRUCTURE, RMSD),
    "protonation": (STRUCTURE, TITRATION, GROUPS),
    "edit": (STRUCTURE, GROUPS),
    "view": (STRUCTURE, GROUPS),
    "exposed": (("views:table", "exposed", None, "Exposed values"),),
}
"""Each tool, by its noun: the kind, the read, the part and the title of each view it opens."""


PREPARED = "pore-prepared"
"""The pore's model prepared from its deposited one, beside it in the pore's project."""


def reset_molecular(served: Served) -> None:
    """Cancel the pore's models' drafts, Prepare's and View's, which the server holds."""
    assert served.root is not None
    held = Project.open(served.root).items("molecular")
    writes = [(PORE, "prepare"), (PREPARED, "prepare"), (PREPARED, "view")]
    for name, tool in writes:
        if name in held:
            body = {"root": str(served.root), "item": f"molecular/{name}"}
            post(
                served,
                "molecular",
                "set",
                {**body, "tool": f"molecular:{tool}", "action": "cancel"},
            )


def show_molecular(page: Page) -> str:
    """Show Molecular and return the molecular model it opens on, ``molecular/<name>``."""
    execute(page, "app:suite-molecular")
    page.wait_for_function(
        "() => (window.__nanopnp.state().selection ?? '').startsWith('molecular/')",
        timeout=FORM_WAIT_MS,
    )
    item: str = page.evaluate("() => window.__nanopnp.state().selection")
    return item


def row(item: str, tool: str) -> str:
    """Return the selector of a tool's row under ``item`` in the tree."""
    return f"[data-tool-row='{item}#molecular:{tool}']"


def form(tool: str, inner: str = "") -> str:
    """Return the selector of a tool's form in the properties pane, or of ``inner`` in it."""
    return f"[data-region='properties'] [data-tool='molecular:{tool}'] {inner}".strip()


def field(tool: str, path: str) -> str:
    """Return the selector of a field of a tool's form."""
    return form(tool, f"[data-field='{path}']")


def select_item(page: Page, item: str) -> None:
    """Select a molecular model, so that its tools' rows stand under it in the tree.

    A model no study uses has no row until it is selected, so it is shown by its command.
    """
    if page.evaluate("() => window.__nanopnp.state().selection") != item:
        execute(page, "app:show-item", {"item": item})
        page.wait_for_function(
            "(item) => window.__nanopnp.state().selection === item",
            arg=item,
            timeout=FORM_WAIT_MS,
        )


def select_tool(page: Page, item: str, tool: str) -> None:
    """Select a tool's row under ``item`` in the tree, and wait for its form."""
    if page.locator(row(item, tool)).count() == 0:
        select_item(page, item)
    page.locator(row(item, tool)).click()
    last = "[data-field='expose']" if tool == "exposed" else "[data-table='built']"
    page.wait_for_selector(form(tool, last), timeout=FORM_WAIT_MS)


def view_ids(tool: str, item: str) -> list[str]:
    """Return the ids of the views a Molecular tool opens for ``item``, in its order."""
    model = item.removeprefix("molecular/")
    found = []
    for kind, read_name, part, title in TOOLS[tool]:
        subject = {
            "item": item,
            "model": model,
            "source": f"molecular/{read_name}",
            "title": f"{title}, {model}",
            **({} if part is None else {"part": part}),
        }
        # As encodeURIComponent writes the subject: it leaves !'()* unescaped.
        query = "&".join(
            f"{key}={quote(value, safe="!'()*")}" for key, value in sorted(subject.items())
        )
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


def root(page: Page) -> Path:
    """Return the folder of the project the page shows."""
    return Path(read(page, "frame/project")["root"])


def choose(page: Page, selector: str, key: str) -> None:
    """Open the choice at ``selector`` and pick its option ``key``."""
    page.locator(f"{selector} button.np-SelectButton").click()
    page.locator(f"[role='option'][data-key='{key}']").click()


def find(page: Page, selector: str, typed: str, key: str) -> None:
    """Type ``typed`` into the searchable choice at ``selector``, then pick its option ``key``."""
    page.locator(f"{selector} input").fill(typed)
    page.locator(f"[role='option'][data-key='{key}']").click()


def write(page: Page, name: str, body: dict[str, Any]) -> int:
    """Call Molecular's write ``name`` from the page, as its front end does; return the status."""
    status: int = page.evaluate(
        """async ([name, body]) => (await fetch(`api/write/molecular/${name}`, {
          method: 'POST', headers: {'content-type': 'application/json'},
          body: JSON.stringify(body)})).status""",
        [name, body],
    )
    return status


def until(test: Callable[[], bool], what: str, timeout_ms: int = BUILD_WAIT_MS) -> None:
    """Wait until ``test`` holds; fail naming ``what`` after ``timeout_ms``."""
    gui_server.until(test, what, timeout_ms / 1000)
