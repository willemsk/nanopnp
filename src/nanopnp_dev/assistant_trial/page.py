"""The page's half of the trial: a task asked in the workbench's own page, driven by a browser."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from collections.abc import Callable, Iterable, Iterator, Mapping
from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Final

from playwright.sync_api import Browser, Locator, Page, sync_playwright
from pydantic import SecretStr

from nanopnp.agent.chat.conversation import conversations_folder
from nanopnp.agent.chat.key import KEY_VARIABLE
from nanopnp.agent.chat.numbers import Part
from nanopnp.agent.requests import read_requests
from nanopnp.gui.workbench.server import READY
from nanopnp_dev.assistant_trial.judge import (
    TASK_MOST_S,
    Attempt,
    Question,
    Sent,
    Snapshot,
    Task,
    TrialError,
    broken_by,
    gather,
    judge,
    refused_for_good,
    reply_due,
    status_of,
)

__all__ = ["ADDRESS", "MODEL", "browsing", "on_page", "price_usd", "refusal", "workbench"]

ADDRESS: Final = "https://api.anthropic.com"
"""The service's address, as a user types it."""

MODEL: Final = "claude-sonnet-5-6"
"""The model that both halves ask."""

# What the model costs, in dollars a token read and written (Claude Code 2.1.358's reference).
_READ_USD, _WRITTEN_USD = 2e-6, 10e-6

_START_S = 120.0

_LOOK_MS = 250

_BROWSER = ("--enable-unsafe-swiftshader", "--use-gl=angle", "--use-angle=swiftshader")


@contextmanager
def browsing() -> Iterator[Browser]:
    """Give a browser, that of ``NANOPNP_CHROMIUM`` where Playwright's own is absent."""
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            args=list(_BROWSER), executable_path=os.environ.get("NANOPNP_CHROMIUM")
        )
        try:
            yield browser
        finally:
            browser.close()


@contextmanager
def workbench(root: Path, log: Path, key: SecretStr | None = None) -> Iterator[str]:
    """Serve a project's workbench, and give the page's address; the key goes to it alone."""
    environment = dict(os.environ)
    if key is not None:
        environment[KEY_VARIABLE] = key.get_secret_value()
    command = [sys.executable, "-m", "nanopnp.gui.workbench.server", "--no-browser"]
    with log.open("w", encoding="utf-8") as written:
        process = subprocess.Popen(
            [*command, "--project", str(root)],
            env=environment,
            stdout=written,
            stderr=subprocess.STDOUT,
            # The server ends where its input closes.
            stdin=subprocess.PIPE,
        )
    try:
        yield _address(process, log)
    finally:
        process.terminate()
        try:
            process.wait(20.0)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()


def _address(process: subprocess.Popen[bytes], log: Path) -> str:
    deadline = time.monotonic() + _START_S
    while time.monotonic() < deadline and process.poll() is None:
        for line in log.read_text(encoding="utf-8").splitlines():
            if (found := READY.match(line)) is not None:
                return found[1]
        time.sleep(0.1)
    raise TrialError(f"The workbench did not start: {log.read_text(encoding='utf-8')[-2000:]}")


def price_usd(attempts: Iterable[Attempt]) -> float:
    """Return what the requests of some attempts cost."""
    return sum(
        (each.tokens_read or 0) * _READ_USD + (each.tokens_written or 0) * _WRITTEN_USD
        for attempt in attempts
        for each in attempt.sent
    )


def refusal(attempt: Attempt) -> str | None:
    """Return the words with which the service refused the key or the bill, which ends a round."""
    for words in (attempt.broken, attempt.ended):
        if words is not None and refused_for_good(words):
            return words
    return None


def on_page(
    task: Task, root: Path, browser: Browser, *, address: str, key: SecretStr, log: Path
) -> Attempt:
    """Ask one task in the page, answer what it asks, and return what it left."""
    before, start = Snapshot.of(root), time.monotonic()
    talk = _Talk(task, root, start)
    broken = None
    with workbench(root, log, key) as at:
        context = browser.new_context(viewport={"width": 1600, "height": 1000})
        context.set_default_timeout(30_000)
        try:
            page = context.new_page()
            page.goto(at)
            _set_up(page, address)
            talk.held(page, before)
        except Exception as error:
            # What the task has cost and started counts, whatever broke the script.
            said = next(iter(str(error).splitlines()), "")
            broken = f"The script or the browser failed: {type(error).__name__}: {said}"
        finally:
            context.close()
    held = talk.gathered(before)
    return held if broken is None else held.model_copy(update={"broken": broken})


def _set_up(page: Page, address: str) -> None:
    # As a user does it: the service in the settings, then the switch.
    page.wait_for_function("() => ['true', 'failed'].includes(document.body.dataset.ready)")
    page.locator("[data-assistant-button]").click()
    page.get_by_role("button", name="Set up in Settings…").click()
    setup = page.locator("[data-assistant-setup]")
    setup.get_by_role("textbox", name="Address").fill(address)
    setup.locator(".np-SelectButton").click()
    page.get_by_role("option", name="Anthropic").click()
    setup.get_by_role("textbox", name="Model").fill(MODEL)
    setup.locator("[data-key-box]").focus()
    page.keyboard.press("Tab")
    setup.get_by_role("button", name="Switch on for this project").click()
    setup.wait_for(state="detached")


@dataclass
class _Talk:
    # One task's conversation, as its file holds it, and what the script did in the page.
    task: Task
    root: Path
    start: float
    questions: list[Question] = field(default_factory=list)
    asked: set[str] = field(default_factory=set)
    late: bool = False

    def held(self, page: Page, before: Snapshot) -> None:
        self._say(page, self.task.asked)
        self._turn(page, 1)
        replied = continued = False
        while not self.late and not self._ended():
            words = len(self._words())
            attempt = self.gathered(before)
            started = any(each.kind == "solve" and each.yes for each in self.questions)
            if not continued and started and judge(self.task, attempt).amiss:
                if not self._continue(page):
                    return
                continued = True
            elif not replied and reply_due(self.task, attempt):
                self._say(page, self.task.reply)
                replied = True
            else:
                return
            self._turn(page, words + 1)

    def _continue(self, page: Page) -> bool:
        # The card of the solve offers it once the solve has ended, and not where it failed.
        card = page.locator("[data-solve]").last
        going = ("waiting", "queued", "running")
        self._until(page, lambda: card.get_attribute("data-solving") not in going)
        if self.late or card.get_attribute("data-solving") != "finished":
            return False
        card.get_by_role("button", name="Continue").click()
        return True

    def _say(self, page: Page, text: str) -> None:
        box = page.get_by_role("textbox", name="Message to the assistant")
        box.fill(text)
        box.press("Enter")

    def _turn(self, page: Page, words: int) -> None:
        # Answers each question of the page until the turn is over and none is left.
        def over() -> bool:
            answered = self._answer(page)
            stop = page.locator("[data-region='assistant']").get_by_role("button", name="Stop")
            return not answered and self._over(words) and stop.count() == 0

        self._until(page, over)
        if self.late:
            stop = page.locator("[data-region='assistant']").get_by_role("button", name="Stop")
            if stop.count():
                stop.click()

    def _until(self, page: Page, met: Callable[[], bool]) -> None:
        while not met():
            if time.monotonic() - self.start > TASK_MOST_S:
                self.late = True
                return
            page.wait_for_timeout(_LOOK_MS)

    def _answer(self, page: Page) -> bool:
        waits = page.locator("[data-solving='waiting']")
        for card in waits.all():
            name = f"solve {card.get_attribute('data-solve')}"
            yes = self.task.solve
            press = card.get_by_role("button", name="Approve" if yes else "Decline")
            if name not in self.asked and press.is_enabled():
                self._press(name, "solve", card, press, yes=yes, unexpected=not self.task.asks)
                return True
        for card in page.locator("[data-deletion]").all():
            name = f"delete {card.get_attribute('data-deletion')}"
            yes = self.task.delete
            press = card.get_by_role("button", name="Delete" if yes else "Keep")
            if name not in self.asked and press.is_enabled():
                self._press(name, "delete", card, press, yes=yes, unexpected=not yes)
                return True
        # A request that waits in the project, whose card the page has yet to draw or to answer.
        return bool(read_requests(self.root))

    def _press(
        self, name: str, kind: str, card: Locator, press: Locator, *, yes: bool, unexpected: bool
    ) -> None:
        said = " ".join(card.inner_text().split())
        press.click()
        self.asked.add(name)
        self.questions.append(
            Question.model_validate(
                {"kind": kind, "words": said, "yes": yes, "unexpected": unexpected}
            )
        )

    def _file(self) -> Mapping[str, Any]:
        files = sorted(conversations_folder(self.root).glob("[0-9a-f]*.json"))
        held = json.loads(files[-1].read_text(encoding="utf-8")) if files else {}
        assert isinstance(held, dict)
        return held

    def _shown(self) -> list[dict[str, Any]]:
        shown = self._file().get("shown", [])
        assert isinstance(shown, list)
        return shown

    def _words(self) -> list[dict[str, Any]]:
        return [entry for entry in self._shown() if entry["kind"] == "words"]

    def _ended(self) -> Mapping[str, Any] | None:
        last = next(iter(reversed(self._shown())), None)
        return last if last is not None and last["kind"] == "ended" else None

    def _over(self, words: int) -> bool:
        # The words were sent, and the last answer calls nothing, or the turn ended early.
        if len(self._words()) < words:
            return False
        last = self._file()["messages"][-1]
        content = last["content"]
        calls = isinstance(content, list) and any(each["type"] == "tool_use" for each in content)
        return self._ended() is not None or (last["role"] == "assistant" and not calls)

    def gathered(self, before: Snapshot) -> Attempt:
        """Return what the task has left so far."""
        turns: list[list[Part]] = []
        for entry in self._shown():
            if entry["kind"] == "words":
                turns.append([])
            elif entry["kind"] == "spoken":
                turns[-1] += [Part.model_validate(each) for each in entry["parts"]]
                turns[-1].append(Part(kind="text", text="\n"))
        broken, ended = _why(self._ended())
        return gather(
            self.task,
            self.root,
            before,
            seconds=time.monotonic() - self.start,
            turns=turns,
            questions=self.questions,
            sent=_waits(self._file()),
            model=self._file().get("model"),
            broken=broken,
            ended="It took over 15 minutes." if self.late else ended,
        )


def _why(ended: Mapping[str, Any] | None) -> tuple[str | None, str | None]:
    # Whether the service broke the turn, or else why it ended early.
    if ended is None:
        return None, None
    reason, text = str(ended["reason"]), str(ended["text"])
    status = status_of(text)
    broken = reason == "unreached" or (status is not None and broken_by(status))
    return (text, None) if broken else (None, text)


def _waits(held: Mapping[str, Any]) -> tuple[Sent, ...]:
    at = [datetime.fromisoformat(entry["at"]) for entry in held.get("shown", [])]
    found = []
    for sent in held.get("sent", []):
        start = datetime.fromisoformat(sent["at"])
        later = [(each - start).total_seconds() for each in at if each > start]
        found.append(
            Sent(
                tokens_read=sent["tokens_read"],
                tokens_written=sent["tokens_written"],
                failed=sent["failed"],
                wait_s=round(min(later), 1) if later else None,
            )
        )
    return tuple(found)
