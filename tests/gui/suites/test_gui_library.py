"""VER-120: a model is made, cloned, renamed and deleted in the Library, and its files with it."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

import pytest
from playwright.sync_api import Locator, expect

from nanopnp.api.project import Project
from nanopnp.gui.workbench.states import SHARED
from tests.gui.gui_physics import served
from tests.gui.gui_server import reset, until
from tests.gui.gui_views import opened

if TYPE_CHECKING:
    from playwright.sync_api import Page

    from tests.gui.gui_server import Served, Servers

TUBE = "charged-tube"
WAIT_MS = 30_000
NODES = {
    "library/sources:all": "All models",
    "library/sources:project": "This project",
    "library/sources:user": "My library",
    "library/sources:presets": "Built-in",
    "library/use:in-use": "In use",
    "library/use:unused": "Unused",
    "library/use:updates": "Updates",
}
RAIL = '[data-region="rail"]'
PANE = '[data-region="properties"]'
TABLE = '.np-View[data-view-kind="views:table"]'


class Shown:
    """A page over the state ``shared``, its Library shown."""

    def __init__(self, page: Page, found: Served) -> None:
        self.page, self.errors, self.asked = opened(page, found)
        self.origin = found.origin
        assert found.root is not None
        self.root = found.root

    @property
    def project(self) -> Project:
        return Project.open(self.root)

    def library(self) -> None:
        self.page.keyboard.press("Control+Alt+0")
        expect(self.page.locator(f"{RAIL} [data-suite-tree=library]")).to_be_visible(
            timeout=WAIT_MS
        )

    def node(self, node: str) -> None:
        self.page.locator(f'{RAIL} [data-node="{node}"]').click()
        expect(self.page.locator(f"{PANE} .np-HeadItem")).to_contain_text(NODES[node])

    def pick(self, key: str) -> None:
        name = key.rpartition("/")[2]
        self.page.locator(f'{TABLE} tr[data-key="{key}"]').click()
        expect(self.page.locator(f"{PANE} h3", has_text=re.compile(f"^{name}$"))).to_be_visible(
            timeout=WAIT_MS
        )

    def act(self, name: str) -> None:
        self.page.locator(PANE).get_by_role("button", name=name, exact=True).click()

    def dialog(self) -> Locator:
        return self.page.get_by_role("dialog").or_(self.page.get_by_role("alertdialog")).last

    def quiet_errors(self) -> None:
        assert self.errors == []
        own = (f"{self.origin}/", f"blob:{self.origin}/")
        assert [address for address in self.asked if not address.startswith(own)] == []


@pytest.fixture
def shown(page: Page, servers: Servers) -> Shown:
    found = served(servers, SHARED)
    reset(found)
    return Shown(page, found)


def test_ver120_l_a_model_is_made_cloned_renamed_and_deleted_there(shown: Shown) -> None:
    page = shown.page

    def name(word: str, action: str) -> None:
        dialog = shown.dialog()
        dialog.get_by_role("textbox", name="Name").fill(word)
        dialog.get_by_role("button", name=action).click()

    shown.library()
    shown.node("library/sources:project")
    shown.act("New physics model…")
    name("fresh", "Create")
    # A model just made opens in the suite that edits it.
    expect(page.locator('[data-suite="physics"]')).to_have_attribute("aria-current", "page")
    until(lambda: "fresh" in shown.project.items("physics"), "the model made")

    shown.library()
    shown.node("library/sources:project")
    shown.pick("project/physics/fresh")
    shown.act("Duplicate…")
    name("second-fresh", "Duplicate")
    expect(page.locator(f"{PANE} h3", has_text=re.compile("^second-fresh$"))).to_be_visible()
    shown.act("Rename…")
    name("renamed", "Rename")
    expect(page.locator(f"{PANE} h3", has_text=re.compile("^renamed$"))).to_be_visible()
    assert "second-fresh" not in shown.project.items("physics")
    shown.act("Delete…")
    shown.dialog().get_by_role("button", name="Delete").click()
    expect(page.locator(f'{TABLE} tr[data-key="project/physics/renamed"]')).to_have_count(0)
    assert {"fresh"} == set(shown.project.items("physics")) - {TUBE, "nacl-fork", "spare"}
    shown.quiet_errors()
