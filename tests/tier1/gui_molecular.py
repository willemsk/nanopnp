"""Molecular's servers and page: the pore's project or a state, with no gallery, and its suite.

A test file of Molecular imports ``served`` and the helpers from here. ``served(..., "pore")``
serves the project ``.claude/scripts/gui/pore.py`` builds of residues 100 to 130; any other name is
a state, served as ``gui_physics.py:served`` serves it. Each server keeps its own
``NANOPNP_CONFIG``, a temporary folder.
"""

from __future__ import annotations

import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from pathlib import Path
from types import ModuleType
from typing import TYPE_CHECKING, Any
from urllib.parse import quote

import pytest
from gui_physics import FORM_WAIT_MS
from gui_views import SCRIPTS, Served, execute, read, require_views, script, serve

if TYPE_CHECKING:
    from playwright.sync_api import Page

PORE = "pore"
RESIDUES = (100, 130)
"""The residues of chains A to L the tests' project holds."""

BUILD_WAIT_MS = 120_000
"""How long a build of the pore's ensemble or protonation, through the queue, may take."""

STRUCTURE = ("views:molecule", "scene", "structure", "Structure")
GROUPS = ("views:table", "groups", None, "Titratable groups")
TOOLS: dict[str, tuple[tuple[str, str, str | None, str], ...]] = {
    "prepare": (("views:molecule", "scene", "orientation", "Orientation"),),
    "ensemble": (STRUCTURE,),
    "protonation": (STRUCTURE, GROUPS),
    "edit": (STRUCTURE, GROUPS),
    "view": (STRUCTURE, GROUPS),
    "exposed": (("views:table", "exposed", None, "Exposed values"),),
}
"""Each tool, by its noun: the kind, the read, the part and the title of each view it opens."""


def pore() -> ModuleType:
    """Return the pore's kept script, loaded from its file."""
    return script(SCRIPTS / "pore.py", "pore_fixture")


@contextmanager
def served(tmp_path_factory: pytest.TempPathFactory, state: str) -> Iterator[Served]:
    """Start the workbench on the pore's project, or in ``state``; stop it on leaving."""
    if state != PORE:
        with serve(tmp_path_factory, state, with_gallery=False) as found:
            yield found
        return
    require_views()
    folder = pore().build(tmp_path_factory.mktemp(PORE), RESIDUES)
    with serve(tmp_path_factory, with_gallery=False, project=folder) as found:
        yield found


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
    """Select a molecular model in the tree, so that its tools' rows stand under it."""
    if page.evaluate("() => window.__nanopnp.state().selection") != item:
        page.locator(f"[data-item='{item}']").click()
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


def root(page: Page) -> Path:
    """Return the folder of the project the page shows."""
    return Path(read(page, "frame/project")["root"])


def choose(page: Page, selector: str, key: str) -> None:
    """Open the choice at ``selector`` and pick its option ``key``."""
    page.locator(f"{selector} button.np-SelectButton").click()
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
    deadline = time.monotonic() + timeout_ms / 1000
    while not test():
        if time.monotonic() > deadline:
            pytest.fail(f"not within {timeout_ms} ms: {what}")
        time.sleep(0.1)
