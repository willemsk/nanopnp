"""Tier 1's marker, and its refusal of a browser test, which belongs to ``tests/gui/``."""

from __future__ import annotations

from pathlib import Path

import pytest

_TIER_DIR = Path(__file__).parent


# A session hook: it sees every collected item, so the path check keeps the tiers apart. A Tier 1
# test that takes a browser would run in the push gate, which runs none (SPECIFICATION.md 7.1).
@pytest.hookimpl(tryfirst=True)
def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    browsing = []
    for item in items:
        if Path(item.path).is_relative_to(_TIER_DIR):
            item.add_marker(pytest.mark.tier1)
            if "browser" in getattr(item, "fixturenames", ()):
                browsing.append(item.nodeid)
    if browsing:
        raise pytest.UsageError(
            f"Tier 1 holds no browser test; move these to tests/gui/: {', '.join(browsing)}"
        )
