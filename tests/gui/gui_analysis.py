"""Analysis's server and page: the rebuilt workbench in the state ``solved``, without the gallery.

A test file of Analysis imports ``served`` and the helpers from here. The server keeps its own
``NANOPNP_CONFIG``, a temporary folder, and imports the state's fixture as a project, whose study is
solved once and swept over two biases, with the comparison ``tube-bias``; the first read of the
tree of results writes its defaults.
"""

from __future__ import annotations

import base64
import json
import struct
from typing import TYPE_CHECKING, Any
from urllib.parse import unquote

import numpy as np

from tests.gui.gui_physics import FORM_WAIT_MS, WRITTEN_WAIT_MS, drawn, root, served, state
from tests.gui.gui_study import table_rows
from tests.gui.gui_views import execute

if TYPE_CHECKING:
    from playwright.sync_api import Page

__all__ = [
    "FORM_WAIT_MS",
    "WRITTEN_WAIT_MS",
    "drawn",
    "root",
    "served",
    "state",
    "table_rows",
]

SHOWN = "analysis/data:shown"
"""The node of the shown run, first under *Data*."""

TREE_ROWS = (
    "() => [...document.querySelectorAll(\"[data-region='rail'] [data-node], "
    "[data-region='rail'] [data-branch]\")].map((e) => e.dataset.node ?? e.dataset.branch)"
)
FOCUSED_ROW = (
    "() => { const row = document.activeElement?.querySelector('[data-node], [data-branch]');"
    " return row ? (row.dataset.node ?? row.dataset.branch) : null; }"
)


def row(node: str) -> str:
    """Return the selector of a node's row in the tree of results."""
    return f"[data-region='rail'] [data-node='{node}']"


def show_analysis(page: Page) -> None:
    """Show Analysis with its tree read, laid out afresh as it opens: no view open."""
    execute(page, "app:suite-analysis")
    # The tree read; its row is drawn hidden where the project's saved frame folds the rail.
    page.wait_for_selector(row(SHOWN), state="attached", timeout=FORM_WAIT_MS)
    execute(page, "workspace:reset-layout", {"asked": True})
    page.wait_for_selector(row(SHOWN), timeout=FORM_WAIT_MS)
    page.wait_for_function(
        "() => window.__nanopnp.state().groups.length === 0", timeout=FORM_WAIT_MS
    )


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


def write(page: Page, name: str, body: dict[str, Any]) -> tuple[int, Any]:
    """Call Analysis's write ``name`` from the page, as its front end does; return its answer."""
    status, text = page.evaluate(
        """async ([name, body]) => {
          const answer = await fetch(`api/write/analysis/${name}`, {
            method: 'POST', headers: {'content-type': 'application/json'},
            body: JSON.stringify(body)});
          return [answer.status, await answer.text()];
        }""",
        [name, body],
    )
    loaded = json.loads(text) if text else {}
    return int(status), loaded.get("value") if isinstance(loaded, dict) else None


def arrays(
    page: Page, name: str, parameters: dict[str, str]
) -> tuple[dict[str, Any], dict[str, np.ndarray]]:
    """Return a read of arrays as the page receives it: its head and each array by name."""
    encoded: str = page.evaluate(
        """async ([name, parameters]) => {
          const query = new URLSearchParams(parameters).toString();
          const answer = await fetch(`api/read/${name}?${query}`);
          const bytes = new Uint8Array(await answer.arrayBuffer());
          let text = '';
          for (let k = 0; k < bytes.length; k += 0x8000) {
            text += String.fromCharCode(...bytes.subarray(k, k + 0x8000));
          }
          return btoa(text);
        }""",
        [name, parameters],
    )
    body = base64.b64decode(encoded)
    (length,) = struct.unpack_from("<I", body)
    lead = 4 + length
    described = json.loads(body[4:lead])
    start = lead + (-lead % 8)
    found: dict[str, np.ndarray] = {}
    for each in described["arrays"]:
        dtype = np.dtype(each["dtype"]).newbyteorder("<")
        count = int(np.prod(each["shape"])) if each["shape"] else 1
        found[each["name"]] = np.frombuffer(
            body, dtype=dtype, count=count, offset=start + each["offset"]
        ).reshape(each["shape"])
    return described["head"], found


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
