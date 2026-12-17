"""VER-78: the states ``empty`` and ``refused`` show each suite, and each tool row draws."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
from gui_physics import served
from gui_states import SUITES, walk

if TYPE_CHECKING:
    from gui_server import Served, Servers
    from playwright.sync_api import Browser


@pytest.fixture(scope="module")
def empty(servers: Servers) -> Served:
    return served(servers, "empty")


@pytest.fixture(scope="module")
def refused(servers: Servers) -> Served:
    return served(servers, "refused")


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
