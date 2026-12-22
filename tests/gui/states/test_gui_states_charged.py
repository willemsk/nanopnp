"""VER-78: the state ``charged-tube`` shows each suite, and each tool row of each item draws."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from tests.gui.gui_physics import served
from tests.gui.gui_states import SUITES, TREED, walk

if TYPE_CHECKING:
    from playwright.sync_api import Page

    from tests.gui.gui_server import Served, Servers


@pytest.fixture(scope="module")
def charged(servers: Servers) -> Served:
    return served(servers, "charged-tube")


@pytest.mark.parametrize("suite", SUITES)
def test_ver78_each_tool_row_of_the_charged_state_draws_its_form_and_views(
    charged: Served, page: Page, suite: str
) -> None:
    walked = walk(page, charged, suite)
    assert walked.failed == []
    assert walked.errors == []
    assert walked.outside == []
    assert walked.rows or suite in TREED, "the suite lists no tool row"
