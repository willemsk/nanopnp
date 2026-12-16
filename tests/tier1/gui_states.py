"""VER-78's walk: a state of the workbench, each suite shown and each tool row of each item chosen.

A test file of the states imports ``SUITES``, ``walk`` and ``browser`` from here, and serves its
states by ``gui_physics.served``. A test is a state and a suite; its assertion is the list of the
rows that failed, each with what failed, so one row's failure names it and hides no other.
"""

from __future__ import annotations

import time
from collections.abc import Iterator
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

import pytest
from gui_server import _launch
from gui_views import READY, READY_WAIT_MS, Served, execute

if TYPE_CHECKING:
    from playwright.sync_api import Browser, Page

SUITES = ("molecular", "meso", "continuum", "physics", "study", "analysis")
"""Each suite, shown by its command ``app:suite-<suite>``."""

STEP_WAIT_MS = 60_000
"""How long a chosen row has to draw its form and the views it opens."""

SETTLE_MS = 500
"""How long the open views must stay the same, each drawn, before the next row is chosen."""

TOOL_ROWS = (
    "() => [...document.querySelectorAll('[data-region=rail] [data-tool-row]')]"
    ".map((e) => e.dataset.toolRow)"
)
VIEW_IDS = "() => [...document.querySelectorAll('[data-view-id]')].map((n) => n.dataset.viewId)"
UNDRAWN = (
    "() => [...document.querySelectorAll('[data-view-id]')]"
    ".map((node) => node.dataset.viewId)"
    ".filter((id) => (window.__nanopnp.state().revs[id] ?? 0) < 1)"
)


@pytest.fixture(scope="module")
def browser() -> Iterator[Browser]:
    handle, chromium = _launch()
    yield chromium
    chromium.close()
    handle.stop()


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


def _choose(page: Page, row: str, walked: Walked) -> str | None:
    tool = row.partition("#")[2]
    try:
        page.locator(f"[data-tool-row='{row}']").click()
        page.wait_for_selector(
            f"[data-region='properties'] [data-tool='{tool}']", timeout=STEP_WAIT_MS
        )
    except Exception as error:  # a Playwright timeout or a detached row
        return f"{row}: no form ({type(error).__name__})"
    # A view opens a moment after the form, so the walk waits for the views to stand still, drawn.
    before: list[str] | None = None
    deadline = time.monotonic() + STEP_WAIT_MS / 1000
    while time.monotonic() < deadline:
        views: list[str] = page.evaluate(VIEW_IDS)
        undrawn: list[str] = page.evaluate(UNDRAWN)
        if not undrawn and views == before:
            walked.views[row] = views
            return None
        before = views
        page.wait_for_timeout(SETTLE_MS)
    return f"{row}: views not drawn, {', '.join(page.evaluate(UNDRAWN)) or 'none open'}"


def walk(browser: Browser, served: Served, suite: str) -> Walked:
    """Show ``suite`` in a new page and choose each tool row of each item; return what failed."""
    walked = Walked()
    page = browser.new_page(viewport={"width": 1440, "height": 900})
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
    try:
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
        if suite == "analysis":
            if page.evaluate("() => window.__nanopnp.state().project") is not None:
                try:
                    page.wait_for_selector(
                        "[data-region='rail'] [data-suite-tree='analysis']", timeout=STEP_WAIT_MS
                    )
                except Exception as error:
                    walked.failed.append(f"analysis: no tree of results ({type(error).__name__})")
            return walked
        walked.rows = page.evaluate(TOOL_ROWS)
        for row in walked.rows:
            failed = _choose(page, row, walked)
            if failed is not None:
                walked.failed.append(failed)
    finally:
        page.close()
    return walked
