"""Tier 1's markers, and the worker's one Chromium and its workbench servers for the GUI tests.

pytest-playwright gives each browser test its page, context and the trace and screenshot of a
failure (RUL-8.30-6); the three session fixtures below override its launch, its browser and its
contexts' size, and ``servers`` keeps the workbench's servers, which stay the project's own.
"""

from __future__ import annotations

import os
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pytest
from gui_server import BROWSER_ARGS, VIEWPORT, Servers
from playwright.sync_api import expect

if TYPE_CHECKING:
    from playwright.sync_api import Browser

_TIER_DIR = Path(__file__).parent

EXPECT_WAIT_MS = 30_000
"""How long a Playwright ``expect`` waits, which a loaded runner stretches past its 5 s."""


# A session hook: it sees every collected item, so the path check keeps the tiers apart. A test
# that takes the `browser` fixture, itself or through `page`, `context` or `new_context`, runs in
# CI's legs, not in the push gate (SPECIFICATION.md 7.6).
@pytest.hookimpl(tryfirst=True)
def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    for item in items:
        if Path(item.path).is_relative_to(_TIER_DIR):
            item.add_marker(pytest.mark.tier1)
            if "browser" in getattr(item, "fixturenames", ()):
                item.add_marker(pytest.mark.ci)


@pytest.fixture(scope="session")
def browser_type_launch_args(browser_type_launch_args: dict[str, Any]) -> dict[str, Any]:
    """Add the software GL flags and ``NANOPNP_CHROMIUM``'s browser to the plugin's options."""
    path = os.environ.get("NANOPNP_CHROMIUM")
    return {**browser_type_launch_args, "args": BROWSER_ARGS, "executable_path": path or None}


# One per worker. Where no browser launches, every browser test skips, or fails under
# NANOPNP_REQUIRE_BROWSER=1, which CI's legs set (VER-78).
@pytest.fixture(scope="session")
def browser(launch_browser: Callable[[], Browser]) -> Iterator[Browser]:
    try:
        chromium = launch_browser()
    except Exception as error:
        if os.environ.get("NANOPNP_REQUIRE_BROWSER") == "1":
            pytest.fail(f"NANOPNP_REQUIRE_BROWSER=1 and no browser launches: {error}")
        pytest.skip(f"no browser: {error}")
    expect.set_options(timeout=EXPECT_WAIT_MS)
    yield chromium
    chromium.close()


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args: dict[str, Any]) -> dict[str, Any]:
    """Size each context's pages at the workbench's desktop layout."""
    return {**browser_context_args, "viewport": VIEWPORT}


@pytest.fixture(scope="session")
def servers(tmp_path_factory: pytest.TempPathFactory) -> Iterator[Servers]:
    kept = Servers(tmp_path_factory)
    try:
        yield kept
    finally:
        kept.close()
