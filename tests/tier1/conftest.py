"""Tier 1's markers, and the worker's one Chromium and its workbench servers for the GUI tests."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
from gui_server import Servers, _launch
from playwright.sync_api import expect

if TYPE_CHECKING:
    from playwright.sync_api import Browser

_TIER_DIR = Path(__file__).parent

EXPECT_WAIT_MS = 30_000
"""How long a Playwright ``expect`` waits, which a loaded runner stretches past its 5 s."""


# A session hook: it sees every collected item, so the path check keeps the tiers apart. A test
# that takes the `browser` fixture runs in CI's legs, not in the push gate (SPECIFICATION.md 7.6).
@pytest.hookimpl(tryfirst=True)
def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    for item in items:
        if Path(item.path).is_relative_to(_TIER_DIR):
            item.add_marker(pytest.mark.tier1)
            if "browser" in getattr(item, "fixturenames", ()):
                item.add_marker(pytest.mark.ci)


# One per worker: a session fixture imported into two modules would run once per module.
@pytest.fixture(scope="session")
def browser() -> Iterator[Browser]:
    handle, chromium = _launch()
    expect.set_options(timeout=EXPECT_WAIT_MS)
    yield chromium
    chromium.close()
    handle.stop()


@pytest.fixture(scope="session")
def servers(tmp_path_factory: pytest.TempPathFactory) -> Iterator[Servers]:
    kept = Servers(tmp_path_factory)
    try:
        yield kept
    finally:
        kept.close()
