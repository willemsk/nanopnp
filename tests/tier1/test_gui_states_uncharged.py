"""VER-78: the state ``uncharged`` shows each suite, and each tool row of each item draws."""

from __future__ import annotations

from collections.abc import Iterator
from typing import TYPE_CHECKING

import pytest
from gui_physics import served
from gui_states import SUITES, browser, walk

if TYPE_CHECKING:
    from gui_views import Served
    from playwright.sync_api import Browser

__all__ = ["browser"]


@pytest.fixture(scope="module")
def uncharged(tmp_path_factory: pytest.TempPathFactory) -> Iterator[Served]:
    with served(tmp_path_factory, "uncharged") as found:
        yield found


@pytest.mark.parametrize("suite", SUITES)
def test_ver78_each_tool_row_of_the_uncharged_state_draws_its_form_and_views(
    uncharged: Served, browser: Browser, suite: str
) -> None:
    walked = walk(browser, uncharged, suite)
    assert walked.failed == []
    assert walked.errors == []
    assert walked.outside == []
    assert walked.rows or suite == "analysis", "the suite lists no tool row"
