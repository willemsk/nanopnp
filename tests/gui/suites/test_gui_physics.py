"""VER-104, VER-129: Physics edits a physics model through a served tool, as the library does."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest
import yaml
from playwright.sync_api import expect

from nanopnp.api.project import Project
from nanopnp.physics.registry import declaration
from tests.gui.gui_physics import (
    WRITTEN_WAIT_MS,
    drawn,
    field,
    form,
    reset_physics,
    root,
    select_tool,
    served,
    show_physics,
    state,
    view_id,
)
from tests.gui.gui_server import post, quiet, reset, until

if TYPE_CHECKING:
    from collections.abc import Iterator

    from playwright.sync_api import Page

    from tests.gui.gui_server import Served, Servers

TOOLS = {
    "equations": ("views:equations", "equations", "Equations"),
    "electrolyte": ("views:plot", "electrolyte", "Electrolyte"),
    "conditions": ("views:map", "conditions", "Conditions"),
    "names": ("views:table", "names", "Variable names"),
    "exposed": ("views:table", "exposed", "Exposed values"),
}
"""Each tool, by its noun: the kind of its view, the read that gives the scene, and its title."""
TEMPERATURE = "electrolyte.temperature_K"
CONCENTRATION = "electrolyte.concentration_M"
PROTEIN = "physics.solid_permittivities.protein"
"""A value the model's file refuses below zero: a write of it leaves the file as it was."""
VIEW_REFUSAL = ".np-ViewRefusal:not([hidden])"


def _reset(found: Served) -> Served:
    reset(found)
    reset_physics(found)
    return found


@pytest.fixture
def charged(servers: Servers) -> Served:
    return _reset(served(servers, "charged-tube"))


class Shown:
    def __init__(self, page: Page, errors: list[str], asked: list[str]) -> None:
        self.page = page
        self.errors = errors
        self.asked = asked
        self.item = show_physics(page)
        self.name = self.item.removeprefix("physics/")
        self.root = root(page)
        self.file = Project.open(self.root).path("physics", self.name)

    def view(self, tool: str) -> str:
        kind, source, title = TOOLS[tool]
        return view_id(kind, source, self.item, title)

    def body(self) -> dict[str, Any]:
        loaded = yaml.safe_load(self.file.read_text(encoding="utf-8"))
        assert isinstance(loaded, dict)
        return loaded


def _open(page: Page, url: str) -> tuple[Page, list[str], list[str]]:
    errors: list[str] = []
    asked: list[str] = []
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("request", lambda request: asked.append(request.url))
    page.goto(url)
    page.wait_for_function(
        "() => ['true', 'failed'].includes(document.body.dataset.ready)", timeout=90_000
    )
    assert page.evaluate("() => document.body.dataset.ready") == "true"
    return page, errors, asked


@pytest.fixture
def shown(charged: Served, page: Page) -> Shown:
    return Shown(*_open(page, charged.url))


@pytest.mark.parametrize("state_name", ["charged-tube", "uncharged", "refused"])
def test_ver104_a_each_state_shows_each_tools_form_and_view_with_no_error_or_outside_request(
    state_name: str, servers: Servers, page: Page
) -> None:
    found = _reset(served(servers, state_name))
    page, errors, asked = _open(page, found.url)
    try:
        shown = Shown(page, errors, asked)
        drawn_views: dict[str, int] = {}
        formed: dict[str, int] = {}
        for tool in TOOLS:
            select_tool(page, shown.item, tool)
            drawn(page, shown.view(tool))
            drawn_views[tool] = state(page)["revs"][shown.view(tool)]
            formed[tool] = page.locator(form(tool, "[data-field]")).count()
        banners = page.locator(".np-Banner").count()
        refused = page.locator(VIEW_REFUSAL).all_text_contents()
    finally:
        page.close()
    # A blob of the page's own origin is a file the molecule read, swapped in memory.
    outside = [
        url for url in asked if not url.startswith((f"{found.origin}/", f"blob:{found.origin}/"))
    ]
    assert banners == 0
    assert all(count >= 1 for count in drawn_views.values()), drawn_views
    assert all(count >= 1 for count in formed.values()), formed
    assert refused == []
    assert errors == []
    assert outside == []


def _changed_count(page: Page) -> int:
    return int(page.locator("[data-changed-count]").get_attribute("data-changed-count") or "-1")


def test_ver104_b_a_typed_value_stands_in_the_file_with_its_marks_and_a_refused_one_at_its_field(
    shown: Shown,
) -> None:
    page = shown.page
    select_tool(page, shown.item, "electrolyte")
    box = page.locator(f"{field('electrolyte', TEMPERATURE)} input")
    marked_before = page.locator(f"{field('electrolyte', TEMPERATURE)} [data-changed]").count()
    count_before = _changed_count(page)
    box.fill("301.5")
    box.press("Enter")
    until(lambda: shown.body().get("electrolyte", {}).get("temperature_K") == 301.5, "set")
    page.wait_for_selector(
        f"{field('electrolyte', TEMPERATURE)} [data-changed='value']", timeout=WRITTEN_WAIT_MS
    )
    page.wait_for_function(
        "(n) => Number(document.querySelector('[data-changed-count]')?.dataset.changedCount) === n",
        arg=count_before + 1,
        timeout=WRITTEN_WAIT_MS,
    )
    select_tool(page, shown.item, "conditions")
    solid = page.locator(f"{field('conditions', PROTEIN)} input")
    # A number box sends its text: the solids' table reads it as a number.
    solid.fill("4")
    solid.press("Enter")
    until(
        lambda: (
            shown.body().get("physics", {}).get("solid_permittivities", {}).get("protein") == 4.0
        ),
        "permittivity set",
    )
    page.wait_for_selector(
        f"{field('conditions', PROTEIN)} [data-changed='value']", timeout=WRITTEN_WAIT_MS
    )
    written = shown.file.read_bytes()
    # The second is typed at once: the read that shows the first may land after its refusal,
    # which then stands (REV-8.14-2).
    solid.fill("-2")
    solid.press("Enter")
    refusal = page.locator(f"{field('conditions', PROTEIN)} .np-Refusal")
    refusal.wait_for(timeout=WRITTEN_WAIT_MS)
    refused = refusal.text_content()
    assert marked_before == 0
    # The schema's refusal of the value, not a refusal of the text.
    assert refused
    assert "> 0" in refused
    assert shown.file.read_bytes() == written
    assert shown.errors == [] or all("status of 422" in error for error in shown.errors)
    # Once the first write's reads have landed, the refusal and the text refused still stand.
    quiet(page)
    expect(refusal).to_be_visible()
    expect(solid).to_have_value("-2")


def test_ver129_g_a_term_left_out_is_followed_to_the_file_through_a_reload_and_undone(
    shown: Shown,
) -> None:
    # A chip that turns without its write, or a write its block does not show, misstates the model.
    page = shown.page
    before = shown.file.read_bytes()
    own = [term.name for term in declaration(shown.body()["physics"]["model"]).terms]
    select_tool(page, shown.item, "equations")
    drawn(page, shown.view("equations"))
    chip = page.locator("[data-chip='Advection']")
    flux = page.locator("[data-block='Nernst\N{EN DASH}Planck'] > .np-views-equation-math")
    expect(chip).to_have_attribute("aria-pressed", "true")
    whole = flux.text_content()
    expect(flux.locator("[data-term='0']")).to_have_count(1)
    chip.click()
    until(
        lambda: (
            shown.body()["physics"].get("terms") == [name for name in own if name != "Advection"]
        ),
        "Advection left out of the file",
    )
    expect(page.locator("[data-terms='out'] [data-chip='Advection']")).to_have_attribute(
        "aria-pressed", "false", timeout=WRITTEN_WAIT_MS
    )
    expect(flux.locator("[data-term]")).to_have_count(0)
    assert flux.text_content() != whole
    quiet(page)
    page.reload()
    page.wait_for_function("() => document.body.dataset.ready === 'true'", timeout=90_000)
    expect(page.locator("[data-terms='out'] [data-chip='Advection']")).to_be_visible(
        timeout=WRITTEN_WAIT_MS
    )
    page.wait_for_function(
        "() => window.__nanopnp.state().history.undo !== null", timeout=WRITTEN_WAIT_MS
    )
    page.keyboard.press("ControlOrMeta+z")
    until(lambda: shown.file.read_bytes() == before, "the term's step undone")
    expect(chip).to_have_attribute("aria-pressed", "true", timeout=WRITTEN_WAIT_MS)
    expect(page.locator("[data-terms='out']")).to_have_count(0)
    assert flux.text_content() == whole
    assert shown.errors == []


@pytest.fixture
def shown_si(charged: Served, page: Page) -> Iterator[Shown]:
    post(charged, "frame", "setting", {"id": "units", "value": "si"})
    yield Shown(*_open(page, charged.url))
    post(charged, "frame", "setting", {"id": "units", "value": "natural"})


def test_ver125_n_a_concentration_typed_under_si_is_stored_in_m_and_read_back_as_typed(
    shown_si: Shown,
) -> None:
    # The page adds the unit a bare number is read in: sent without it, 150 is stored as 150 M.
    page = shown_si.page
    select_tool(page, shown_si.item, "electrolyte")
    box = page.locator(f"{field('electrolyte', CONCENTRATION)} input")
    expect(box).to_have_value("1000")
    box.fill("150")
    box.press("Enter")
    until(lambda: shown_si.body()["electrolyte"]["concentration_M"] == 0.15, "set")
    quiet(page)
    expect(box).to_have_value("150")
    unit = page.locator(f"{field('electrolyte', CONCENTRATION)} .np-Unit")
    assert unit.text_content() == "mol m\u207b\u00b3"
    # The form drawn anew shows what the file holds.
    select_tool(page, shown_si.item, "conditions")
    select_tool(page, shown_si.item, "electrolyte")
    expect(box).to_have_value("150")
    assert shown_si.errors == []
