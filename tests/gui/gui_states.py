"""VER-78's walk: a state of the workbench, each suite shown, each tool row of each item chosen.

A test file of the states imports ``SUITES`` and ``walk`` from here, and serves its states by
``gui_physics.served``; each walk resets its server first. A test is a state and a suite; its
assertion is the list of the rows that failed, each with what failed, so one row's failure names it
and hides no other.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from tests.gui.gui_server import reset
from tests.gui.gui_views import READY, READY_WAIT_MS, execute, read

if TYPE_CHECKING:
    from playwright.sync_api import Page

    from tests.gui.gui_server import Served

SUITES = ("library", "molecular", "meso", "continuum", "physics", "study", "analysis")
"""Each suite, shown by its command ``app:suite-<suite>``."""

TREED = ("library", "analysis")
"""The suites that show a tree of their own in the project tree's place, and list no tool row."""

KINDS = {suite: "continuum" if suite == "meso" else suite for suite in SUITES}
"""The kind of item each suite's tools edit."""

STEP_WAIT_MS = 60_000
"""How long a chosen row has to draw its form and the views it opens."""

SETTLE_MS = 500
"""How long the open views must stay the same, each drawn, before the next row is chosen."""

TOOL_ROWS = (
    "([item, suite]) => [...document.querySelectorAll('[data-region=rail] [data-tool-row]')]"
    ".map((e) => e.dataset.toolRow).filter((row) => row.startsWith(`${item}#${suite}:`))"
)
VIEW_IDS = "() => [...document.querySelectorAll('[data-view-id]')].map((n) => n.dataset.viewId)"
UNDRAWN = (
    "() => [...document.querySelectorAll('[data-view-id]')]"
    ".map((node) => node.dataset.viewId)"
    ".filter((id) => (window.__nanopnp.state().revs[id] ?? 0) < 1)"
)
# Polled every SETTLE_MS: true once every open view is drawn and the list of them is the one the
# poll before found, kept on the page.
SETTLED = f"""() => {{
  const views = JSON.stringify(({VIEW_IDS})());
  const before = window.__walkedViews;
  window.__walkedViews = views;
  return ({UNDRAWN})().length === 0 && views === before;
}}"""


@dataclass
class Walked:
    """What a walk found: the rows chosen, those that failed, the page's faults and the views."""

    rows: list[str] = field(default_factory=list)
    failed: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    outside: list[str] = field(default_factory=list)
    views: dict[str, list[str]] = field(default_factory=dict)


def _outside(origin: str) -> tuple[str, ...]:
    return (f"{origin}/", f"blob:{origin}/", "data:")


def tool_row(row: str) -> str:
    """Return the selector of ``<item>#<tool>`` in the tree; Overview is the study's own."""
    item, _, tool = row.partition("#")
    if tool == "study:overview":
        return f"[data-project-tree] [data-item='{item}'] .np-StudyName"
    return f"[data-tool-row='{row}']"


def unfold(page: Page, item: str) -> None:
    """Bring ``item``'s tools into the project tree: its study unfolded, or itself at the foot."""
    tree = read(page, "frame/tree")
    named = [
        study["name"]
        for study in tree["studies"]
        if item == f"study/{study['name']}"
        or any(model["item"] == item for model in study["models"].values())
    ]
    now = page.evaluate("() => window.__nanopnp.state().study")
    if not named:
        execute(page, "app:show-item", {"item": item})
    elif now not in named:
        page.locator(f"[data-item='study/{named[0]}'] .np-Chevron").click()
    page.wait_for_selector(f"[data-project-tree] [data-item='{item}']", timeout=STEP_WAIT_MS)


def _choose(page: Page, row: str, walked: Walked) -> str | None:
    tool = row.partition("#")[2]
    try:
        page.locator(tool_row(row)).click()
        page.wait_for_selector(
            f"[data-region='properties'] [data-tool='{tool}']", timeout=STEP_WAIT_MS
        )
    except Exception as error:  # a Playwright timeout or a detached row
        return f"{row}: no form ({type(error).__name__})"
    # A view opens a moment after the form, so the walk waits for the views to stand still, drawn.
    page.evaluate("() => { window.__walkedViews = undefined; }")
    try:
        page.wait_for_function(SETTLED, polling=SETTLE_MS, timeout=STEP_WAIT_MS)
    except Exception:  # a Playwright timeout
        return f"{row}: views not drawn, {', '.join(page.evaluate(UNDRAWN)) or 'none open'}"
    walked.views[row] = page.evaluate(VIEW_IDS)
    return None


def walk(page: Page, served: Served, suite: str) -> Walked:
    """Reset ``served``, show ``suite`` in a new page, choose each tool row; return what failed."""
    reset(served)
    walked = Walked()
    page.on(
        "console",
        lambda message: (
            walked.errors.append(f"console: {message.text}") if message.type == "error" else None
        ),
    )
    page.on("pageerror", lambda error: walked.errors.append(f"page error: {error}"))
    allowed = _outside(served.origin)
    page.on(
        "request",
        lambda request: (
            None if request.url.startswith(allowed) else walked.outside.append(request.url)
        ),
    )
    page.goto(served.url)
    page.wait_for_function(READY, timeout=READY_WAIT_MS)
    if page.evaluate("() => document.body.dataset.ready") != "true":
        walked.failed.append(
            f"the page did not ready: {page.evaluate('() => window.__nanopnp.error')}"
        )
        return walked
    execute(page, f"app:suite-{suite}")
    page.wait_for_function(
        "(suite) => window.__nanopnp.state().suite === suite", arg=suite, timeout=STEP_WAIT_MS
    )
    if page.evaluate("() => window.__nanopnp.state().project") is None:
        return walked
    if suite in TREED:
        try:
            page.wait_for_selector(
                f"[data-region='rail'] [data-suite-tree='{suite}']", timeout=STEP_WAIT_MS
            )
        except Exception as error:
            walked.failed.append(f"{suite}: no tree of its own ({type(error).__name__})")
        return walked
    kind = KINDS[suite]
    for held in read(page, "frame/project")["items"][kind]:
        item = f"{kind}/{held['name']}"
        unfold(page, item)
        rows = page.evaluate(TOOL_ROWS, [item, suite])
        if suite == "study":
            rows = [f"{item}#study:overview", *rows]
        walked.rows += rows
        for row in rows:
            failed = _choose(page, row, walked)
            if failed is not None:
                walked.failed.append(failed)
    return walked
