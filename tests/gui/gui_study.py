"""Study's server and page: the rebuilt workbench in the state ``solved``, without the gallery.

A test file of Study imports ``served`` and the helpers from here. The server keeps its own
``NANOPNP_CONFIG``, a temporary folder, and imports the state's fixture as a project, whose study is
solved once and swept over two biases.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any
from urllib.parse import quote

from nanopnp.api.project import Project
from tests.gui.gui_physics import FORM_WAIT_MS, WRITTEN_WAIT_MS, choose, drawn, root, served, state
from tests.gui.gui_server import post
from tests.gui.gui_views import execute

if TYPE_CHECKING:
    from playwright.sync_api import Page

    from tests.gui.gui_server import Served

__all__ = ["FORM_WAIT_MS", "WRITTEN_WAIT_MS", "choose", "drawn", "root", "served", "state"]

TOOLS = ("overview", "setup", "sweep", "runs")
"""Study's tools, by their nouns, in the tree's order."""

VIEWS: dict[str, tuple[tuple[str, str, str], ...]] = {
    "overview": (("views:table", "case", "Case"),),
    "setup": (("study:map", "map", "Study"),),
    "sweep": (("views:table", "points", "Points"),),
    "runs": (
        ("views:plot", "convergence", "Convergence"),
        ("views:table", "manifest", "Manifest"),
        ("views:table", "differences", "Differences"),
        ("views:table", "runs", "Runs"),
        ("views:table", "rungs", "Rungs"),
    ),
}
"""The views each tool opens: the kind, the read and the title of each."""

SHOWN = {
    "overview": "[data-field='whole']",
    "setup": "[data-field='more']",
    "sweep": "[data-field='sweep-mode']",
    "runs": "[data-note='picked']",
}
"""What each tool's form holds once it is drawn."""


BOXES = ("whole", "more", "variable-name", "variable-value", "variable-unit")
"""Setup's boxes whose typing the server holds, not the study's file."""

HELD = {"points-linked": False, "script-scheduler": "slurm"}
"""Sweep's fields that the server holds, not the sweep's file, each with its first value."""


def reset_study(served: Served) -> None:
    """Empty each study's typed boxes, reset what Sweep holds, pick no run and shut its sweeps."""
    assert served.root is not None
    root = str(served.root)
    project = Project.open(served.root)
    for name in project.items("study"):
        for box in BOXES:
            body = {"root": root, "item": f"study/{name}", "tool": "study:setup", "field": box}
            post(served, "study", "set", {**body, "value": None})
        for name_held, value in HELD.items():
            body = {"root": root, "item": f"study/{name}", "tool": "study:sweep"}
            post(served, "study", "set", {**body, "field": name_held, "value": value})
        post(served, "study", "pick", {"root": root, "study": name, "key": None})
        for sweep in project.runs.sweeps(name):
            shut = {"root": root, "study": name, "key": f"sweep:{sweep.name}", "open": False}
            post(served, "study", "fold", shut)


def show_study(page: Page) -> str:
    """Show Study and return the study it opens on, ``study/<name>``."""
    execute(page, "app:suite-study")
    page.wait_for_function(
        "() => (window.__nanopnp.state().selection ?? '').startsWith('study/')",
        timeout=FORM_WAIT_MS,
    )
    item: str = page.evaluate("() => window.__nanopnp.state().selection")
    return item


def row(item: str, tool: str) -> str:
    """Return the selector of a tool's row in the tree; Overview is the study's own row."""
    if tool == "overview":
        return f"[data-project-tree] [data-item='{item}'] .np-StudyName"
    return f"[data-tool-row='{item}#study:{tool}']"


def select_tool(page: Page, item: str, tool: str) -> None:
    """Select a tool's row under ``item`` in the tree, and wait for its form."""
    page.locator(row(item, tool)).click()
    page.wait_for_selector(form(tool, SHOWN[tool]), timeout=FORM_WAIT_MS)


def form(tool: str, inner: str = "") -> str:
    """Return the selector of a tool's form in the properties pane, or of ``inner`` in it."""
    return f"[data-region='properties'] [data-tool='study:{tool}'] {inner}".strip()


def field(tool: str, path: str) -> str:
    """Return the selector of a field of a tool's form."""
    return form(tool, f"[data-field='{path}']")


def action(tool: str, name: str) -> str:
    """Return the selector of an action's button in a tool's form."""
    return form(tool, f"button[data-action='{name}']")


def view_id(kind: str, read_name: str, item: str, title: str) -> str:
    """Return the id of the view a Study tool opens for ``item``."""
    study = item.removeprefix("study/")
    subject = {
        "item": item,
        "source": f"study/{read_name}",
        "study": study,
        "title": f"{title}, {study}",
    }
    query = "&".join(f"{key}={quote(value, safe='')}" for key, value in sorted(subject.items()))
    return f"{kind}?{query}"


def views(tool: str, item: str) -> list[str]:
    """Return the ids of the views ``tool`` opens for ``item``, in their order."""
    return [view_id(kind, name, item, title) for kind, name, title in VIEWS[tool]]


def table_rows(page: Page, view: str) -> list[dict[str, Any]]:
    """Return the rows of a table view, not its groups' headers.

    Each row's key, whether it is picked, its cells, its group, and its head whole: its group and
    a dot before the rest it shows, where it stands under its group.
    """
    found: list[dict[str, Any]] = page.evaluate(
        """(id) => [...document.querySelectorAll(
            `[data-view-id="${id}"] tbody tr:not(.np-views-group)`)].map((row) => ({
          key: row.dataset.key ?? null,
          picked: row.dataset.picked !== undefined,
          cells: [...row.children].map((cell) => cell.textContent),
          group: row.dataset.group ?? null,
          head: `${row.dataset.prefix ?? ''}${row.children[0]?.textContent ?? ''}`,
        }))""",
        view,
    )
    return found


def run_rows(page: Page, view: str) -> list[dict[str, Any]]:
    """Return the rows of *Runs* that are a run of the study's, not a sweep or a point."""
    return [
        row for row in table_rows(page, view) if str(row["key"]).startswith(("entry:", "record:"))
    ]


def table_groups(page: Page, view: str) -> list[str]:
    """Return the headers of a table view's groups, in their order."""
    found: list[str] = page.evaluate(
        """(id) => [...document.querySelectorAll(
            `[data-view-id="${id}"] tbody tr.np-views-group`)].map((row) => row.textContent)""",
        view,
    )
    return found


def write(page: Page, name: str, body: dict[str, Any]) -> int:
    """Call Study's write ``name`` from the page, as its front end does; return the status."""
    status: int = page.evaluate(
        """async ([name, body]) => (await fetch(`api/write/study/${name}`, {
          method: 'POST', headers: {'content-type': 'application/json'},
          body: JSON.stringify(body)})).status""",
        [name, body],
    )
    return status
