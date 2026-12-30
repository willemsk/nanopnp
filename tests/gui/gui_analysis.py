"""Analysis's server and page: the rebuilt workbench in the state ``solved``, without the gallery.

A test file of Analysis imports ``served`` and the helpers from here. The server keeps its own
``NANOPNP_CONFIG``, a temporary folder, and imports the state's fixture as a project, whose study is
solved once and swept over two biases, with the comparison ``tube-bias``; the first read of the
tree of results writes its defaults.
"""

from __future__ import annotations

from typing import TYPE_CHECKING
from urllib.parse import unquote

from tests.gui.gui_physics import FORM_WAIT_MS, WRITTEN_WAIT_MS, drawn, root, served, state
from tests.gui.gui_server import quiet
from tests.gui.gui_views import execute

if TYPE_CHECKING:
    from playwright.sync_api import Page

__all__ = [
    "FORM_WAIT_MS",
    "WRITTEN_WAIT_MS",
    "root",
    "served",
    "state",
]

SHOWN = "analysis/data:shown"
"""The node of the shown run, first under *Data*."""


def row(node: str) -> str:
    """Return the selector of a node's row in the tree of results."""
    return f"[data-region='rail'] [data-node='{node}']"


def show_analysis(page: Page) -> None:
    """Show Analysis with its tree read and its frame as it opens, then every view closed.

    Analysis opens a plot group by itself once it has read its tree, so "no view open" just after a
    reset only says that the plot is still to come. The views are closed once the layout has ended,
    and none opens after that until a test asks for one.
    """
    execute(page, "app:suite-analysis")
    # The tree read; its row is drawn hidden where the project's saved frame folds the rail.
    page.wait_for_selector(row(SHOWN), state="attached", timeout=FORM_WAIT_MS)
    # The layout of the suite's first showing ends first: a reset during it would lay out twice.
    quiet(page)
    execute(page, "workspace:reset-layout", {"asked": True})
    page.wait_for_selector(row(SHOWN), timeout=FORM_WAIT_MS)
    page.wait_for_function("() => window.__nanopnp.state().groups.length > 0", timeout=FORM_WAIT_MS)
    quiet(page)
    while opened_views(page):
        execute(page, "workspace:close-view")
    quiet(page)
    assert opened_views(page) == []


def form(tool: str, inner: str = "") -> str:
    """Return the selector of a tool's form in the properties pane, or of ``inner`` in it."""
    return f"[data-region='properties'] [data-tool='analysis:{tool}'] {inner}".strip()


def field(tool: str, path: str) -> str:
    """Return the selector of a field of a tool's form."""
    return form(tool, f"[data-field='{path}']")


def select(page: Page, node: str, tool: str) -> None:
    """Select a node of the tree, and wait for its tool's form."""
    page.locator(row(node)).click()
    page.wait_for_selector(
        form(tool, "[data-field], [data-note], [data-table]"), timeout=FORM_WAIT_MS
    )


def opened_views(page: Page, prefix: str = "") -> list[str]:
    """Return the ids of the views open in the dock whose id starts with ``prefix``."""
    return [
        view
        for group in state(page)["groups"]
        for view in group["views"]
        if view.startswith(prefix)
    ]


def view_of(page: Page, node: str, kind: str = "views:") -> str:
    """Wait for the view ``node`` opens, of ``kind``, and return its id once it is drawn."""
    page.wait_for_function(
        """([node, kind]) => window.__nanopnp.state().groups.some((g) => g.views.some(
          (v) => v.startsWith(kind) && decodeURIComponent(v).includes(`item=${node}`)))""",
        arg=[node, kind],
        timeout=FORM_WAIT_MS,
    )
    found = [view for view in opened_views(page, kind) if f"item={node}" in unquote(view)]
    drawn(page, found[-1])
    return found[-1]


def bottom_rows(page: Page) -> list[list[str]]:
    """Return the cells of each row of the table the bottom panel shows, not its groups' headers.

    A number cell's text is its box's.
    """
    found: list[list[str]] = page.evaluate(
        """() => [...document.querySelectorAll(
            "[data-region='bottom'] .np-PanelView tbody tr:not(.np-views-group)")]
            .map((row) => [...row.children].map(
              (cell) => cell.querySelector("input")?.value ?? cell.textContent))"""
    )
    return found
