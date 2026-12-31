"""VER-153 (a): the assistant's column with its server, over a model service that the test plays."""

from __future__ import annotations

from typing import TYPE_CHECKING

from playwright.sync_api import expect

from nanopnp.io.project import ACTIONS_RECORD
from nanopnp_dev.stand_in import Play, StandIn
from tests.gui.gui_frame import execute, ready
from tests.gui.gui_server import _kept, quiet, until

if TYPE_CHECKING:
    from pathlib import Path

    from playwright.sync_api import Page

    from tests.gui.gui_server import Servers

STUDY = "charged-tube"
BIAS = "boundary_conditions.bias_V"
ELSEWHERE = "http://example.org"
READS_ON = (
    f"Read [the guide]({ELSEWHERE}/guide).\n\n![A pore]({ELSEWHERE}/pore.png)\n\n"
    f'<img src="{ELSEWHERE}/pixel.png"> The bias is set.'
)


def _files(root: Path) -> dict[str, bytes]:
    # Every file of the project but the record of actions, which keeps each call for good.
    return {name: body for name, (body, _) in _kept(root).files.items() if name != ACTIONS_RECORD}


def test_ver153_a_nothing_is_sent_before_the_switch_and_an_edit_of_the_assistant_is_undone_whole(
    servers: Servers, page: Page
) -> None:
    # A page that asks the service before the switch, loads what an answer points at, or undoes
    # less than the assistant changed would show nothing of it.
    faults: list[str] = []
    page.on(
        "console",
        lambda said: faults.append(f"console: {said.text}") if said.type == "error" else None,
    )
    page.on("pageerror", lambda error: faults.append(f"page error: {error}"))
    with servers.private(STUDY) as served, StandIn() as service:
        own = (f"{served.origin}/", f"blob:{served.origin}/", "data:")
        page.on(
            "request",
            lambda sent: None if sent.url.startswith(own) else faults.append(f"sent: {sent.url}"),
        )
        root = served.root
        assert root is not None
        page.goto(served.url)
        ready(page)
        page.locator("[data-assistant-button]").click()
        column = page.locator("[data-region='assistant']")
        words = column.get_by_role("textbox", name="Message to the assistant")

        # Set, and not switched on: the address stands complete, and nothing has asked it.
        column.get_by_role("button", name="Set up in Settings…").click()
        setup = page.locator("[data-assistant-setup]")
        setup.get_by_role("textbox", name="Address").fill(service.address)
        setup.get_by_role("textbox", name="Model").fill("small")
        setup.locator("[data-key-box]").focus()
        page.keyboard.press("Tab")
        expect(setup.locator("[data-address]")).to_contain_text("/v1/chat/completions")
        page.keyboard.press("Escape")
        expect(setup).to_have_count(0)
        expect(words).to_have_count(0)
        quiet(page)
        assert service.asked == []

        column.get_by_role("button", name="Switch on in Settings…").click()
        setup.get_by_role("button", name="Switch on for this project").click()
        expect(setup).to_have_count(0)
        expect(words).to_be_focused()
        quiet(page)
        before = _files(root)
        assert service.asked == []

        edit = {"item": f"physics/{STUDY}", "path": BIAS, "value": 0.075}
        service.play(Play(calls=(("set_value", edit),)), Play(READS_ON))
        words.fill("Set the bias to 75 mV.")
        words.press("Enter")
        card = column.locator("[data-edit]")
        expect(card).to_contain_text("50 mV → is now  75 mV")
        expect(column.get_by_role("log")).to_contain_text("The bias is set.")
        assert len(service.asked) == 2
        assert _files(root) != before
        expect(column.locator("img")).to_have_count(0)
        expect(column.locator("a")).to_have_count(0)

        card.get_by_role("button", name="Undo").click()
        expect(card).to_have_attribute("data-stands", "undone")
        until(lambda: _files(root) == before, "the project's files as before the edit")
        quiet(page)
        assert _files(root) == before
        execute(page, "app:toggle-assistant")
        expect(column).to_have_count(0)
        assert len(service.asked) == 2
    assert faults == []
