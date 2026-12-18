"""VER-115 (l): the console's tab in every suite; a source coloured, run, folded and interrupted."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

import pytest
from playwright.sync_api import expect

from tests.gui.gui_frame import WAIT_MS, execute, ready

if TYPE_CHECKING:
    from playwright.sync_api import Page

    from tests.gui.gui_server import Served, Servers

BOTTOM_TABS = "[data-region='bottom'] [role='tab']"
SUITES = (
    "() => [...document.querySelectorAll('[data-region=suites] [data-suite]')]"
    ".map((e) => e.dataset.suite)"
)
LINES = "[data-region='bottom'] .np-console-line"
STATE = "[data-region='bottom'] .np-console-state"
# The first source spawns the console's process, which imports the library and opens the project.
STARTED_WAIT_MS = 60_000


@pytest.fixture
def consoled(servers: Servers) -> Served:
    # The console's process is spawned, interrupted and restarted on this file's server alone.
    return servers.get("charged-tube", own="console")


def _out(page: Page, text: str | re.Pattern[str], timeout: float = WAIT_MS) -> None:
    expect(page.locator(f"{LINES}[data-kind='out']", has_text=text).last).to_be_visible(
        timeout=timeout
    )


def _send(page: Page, source: str) -> None:
    # Typed and sent by Enter. Once its line shows, the state beside it is the one it was taken in.
    page.keyboard.type(source)
    page.keyboard.press("Enter")
    expect(page.locator(f"{LINES}[data-kind='in']").last).to_have_text(
        f">>> {source}", timeout=WAIT_MS
    )


def _ran(page: Page, source: str, timeout: float = WAIT_MS) -> None:
    _send(page, source)
    # The tab names the prompt once the process is up: IPython, as the console extra is installed.
    expect(page.locator(STATE)).to_have_text("IPython, ready", timeout=timeout)


def test_ver115_l_the_console_tab_stands_in_every_suite(consoled: Served, page: Page) -> None:
    page.goto(consoled.url)
    ready(page)
    execute(page, "app:show-queue")
    suites: list[str] = page.evaluate(SUITES)
    assert suites
    for suite in suites:
        execute(page, f"app:suite-{suite}")
        expect(page.locator(BOTTOM_TABS, has_text="Console")).to_have_count(1, timeout=WAIT_MS)


def test_ver115_l_by_keys_alone_a_source_runs_a_loop_is_interrupted_and_a_restart_forgets(
    consoled: Served, page: Page
) -> None:
    page.goto(consoled.url)
    ready(page)
    page.keyboard.press("Control+K")
    # The palette's search takes the focus a frame after it opens; a key typed first is lost.
    expect(page.get_by_role("searchbox", name="Search the commands")).to_be_focused(timeout=WAIT_MS)
    page.keyboard.type("Show the Python console")
    page.keyboard.press("Enter")
    box = page.get_by_role("textbox", name="Python to run")
    expect(box).to_be_focused(timeout=WAIT_MS)

    _ran(page, "kept = 6 * 7", STARTED_WAIT_MS)
    # The box colours Python's syntax as it is typed: the text is drawn by the shade under it.
    page.keyboard.type("for each in range(3): pass  # three")
    shade = page.locator("[data-region='bottom'] .np-console-shade")
    expect(shade.locator(".np-code-keyword").first).to_have_text("for")
    expect(shade.locator(".np-code-builtin")).to_have_text("range")
    expect(shade.locator(".np-code-number")).to_have_text("3")
    expect(shade.locator(".np-code-comment")).to_have_text("# three")
    page.keyboard.press("Control+A")
    page.keyboard.press("Backspace")
    expect(shade).to_have_text("")

    _ran(page, "print(kept)")
    _out(page, re.compile(r"^42$"))

    # Sent, the source is coloured above the box, and its output folds by its chevron, which
    # Shift+Tab reaches from the box: the last block's.
    expect(page.locator(f"{LINES}[data-kind='in']").last.locator(".np-code-builtin")).to_have_text(
        "print"
    )
    block = page.locator("[data-region='bottom'] .np-console-block").last
    fold = block.get_by_role("button", name="Output, 1 line")
    expect(fold).to_have_attribute("aria-expanded", "true")
    page.keyboard.press("Shift+Tab")
    expect(fold).to_be_focused()
    page.keyboard.press("Enter")
    expect(fold).to_have_attribute("aria-expanded", "false")
    expect(block.locator(".np-console-line[data-kind='out']")).to_be_hidden()
    expect(block.locator(".np-console-folded")).to_have_text("1 line")
    page.keyboard.press("Space")
    expect(fold).to_have_attribute("aria-expanded", "true")
    _out(page, re.compile(r"^42$"))
    page.keyboard.press("Tab")
    expect(box).to_be_focused()

    _send(page, "while True: pass")
    interrupt = page.get_by_role("button", name="Interrupt", exact=True)
    expect(interrupt).to_be_enabled()
    page.keyboard.press("Tab")
    expect(interrupt).to_be_focused()
    page.keyboard.press("Enter")
    _out(page, "KeyboardInterrupt")
    # The source's end follows its last line, and holds *Interrupt* again.
    expect(page.locator(STATE)).to_have_text("IPython, ready", timeout=WAIT_MS)
    expect(interrupt).to_be_disabled()
    expect(box).to_be_focused()

    # Escape in the box interrupts as *Interrupt* does, and names the key in its tooltip's keys.
    expect(interrupt).to_have_attribute("aria-keyshortcuts", "Escape")
    _send(page, "while True: pass")
    expect(interrupt).to_be_enabled()
    page.keyboard.press("Escape")
    expect(page.locator(STATE)).to_have_text("IPython, ready", timeout=WAIT_MS)
    expect(interrupt).to_be_disabled()
    expect(box).to_be_focused()

    # The interrupt held, the focus passes it by to *Restart*; the question's Cancel comes first.
    page.keyboard.press("Tab")
    expect(page.get_by_role("button", name="Restart", exact=True)).to_be_focused()
    page.keyboard.press("Enter")
    question = page.get_by_role("alertdialog", name="Restart?")
    expect(question).to_be_visible(timeout=WAIT_MS)
    page.keyboard.press("Tab")
    expect(question.get_by_role("button", name="Restart", exact=True)).to_be_focused()
    page.keyboard.press("Enter")
    expect(page.locator(f"{LINES}[data-kind='note']", has_text="Restarted")).to_have_count(
        1, timeout=WAIT_MS
    )
    expect(box).to_be_focused()

    _ran(page, "print(kept)", STARTED_WAIT_MS)
    _out(page, "NameError")
