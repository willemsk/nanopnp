"""VER-78: the states ``empty`` and ``refused`` show each suite, and each tool row draws."""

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
def empty(tmp_path_factory: pytest.TempPathFactory) -> Iterator[Served]:
    with served(tmp_path_factory, "empty") as found:
        yield found


@pytest.fixture(scope="module")
def refused(tmp_path_factory: pytest.TempPathFactory) -> Iterator[Served]:
    with served(tmp_path_factory, "refused") as found:
        yield found


@pytest.mark.parametrize("suite", SUITES)
def test_ver78_the_empty_state_shows_each_suite_with_no_row_and_no_error(
    empty: Served, browser: Browser, suite: str
) -> None:
    walked = walk(browser, empty, suite)
    assert walked.failed == []
    assert walked.errors == []
    assert walked.outside == []
    assert walked.rows == []


@pytest.mark.parametrize("suite", SUITES)
def test_ver78_each_tool_row_of_the_refused_state_draws_its_form_and_views(
    refused: Served, browser: Browser, suite: str
) -> None:
    walked = walk(browser, refused, suite)
    assert walked.failed == []
    assert walked.errors == []
    assert walked.outside == []
    assert walked.rows or suite == "analysis", "the suite lists no tool row"
