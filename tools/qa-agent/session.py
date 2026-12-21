"""One scenario's workbench and browser, held between the driver's commands.

``qa.py serve`` starts this in the background as ``session.py <folder> <comment mode> <target>…``.
It starts ``nanopnp gui`` on the target, opens its page in a browser of its own, writes
``session.json`` once the page is ready, and answers one verb per connection on the loopback
address until ``stop``, or until nothing has asked for ``IDLE_S``. The server stops when its input
closes, so it ends with this process however that ends.
"""

from __future__ import annotations

import contextlib
import json
import os
import re
import secrets
import subprocess
import sys
import threading
import time
from collections.abc import Callable
from multiprocessing.connection import Connection, Listener
from pathlib import Path
from queue import Empty, Queue
from typing import TYPE_CHECKING, Any

import guard
import qa

if TYPE_CHECKING:
    from playwright.sync_api import ConsoleMessage, Locator, Page, Response, Route

IDLE_S = 45 * 60
"""How long a session that nothing asks lives, so that an agent that ends early leaves none."""

VIEWPORT = (1440, 900)
"""The page's size in CSS pixels, which are the pixels of its pictures."""

ACTION_MS = 10_000
READY_MS = 120_000
WAIT_MOST_S = 240.0
SETTLE_MS = 5_000
STOP_WITHIN_S = 15

# Software WebGL, as the browser suite launches it; and no name but the loopback address resolves,
# so that the page reaches the workbench alone.
BROWSER = [
    "--enable-unsafe-swiftshader",
    "--use-gl=angle",
    "--use-angle=swiftshader",
    "--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1",
]

CODE = re.compile(r"/api/write/(console/|analysis/notebook\b)")
"""The workbench's writes that run code or start a server that does, with all its user may do."""

NO_CODE = "The QA agent's browser runs no code, so its console and Open in Marimo are refused."

POINT = re.compile(r"(\d+(?:\.\d+)?),(\d+(?:\.\d+)?)")
"""A target given as a point of the picture, ``x,y`` in pixels; any other is a selector."""

FROZEN = "[data-comments] img[data-frozen]"
FROZEN_DRAWN = (
    "(s) => { const i = document.querySelector(s); return i?.complete && i.naturalWidth > 0; }"
)
ANSWERED = """() => !document.querySelector("[data-comments]")
  || document.querySelector("[data-comments] [data-save][data-retry]")"""
LONG = ("probes", "commands")
"""The parts of the page's state that ``state`` gives only when asked for by name."""
QUIET = "() => (window.__nanopnp?.state().pending ?? 0) === 0"
PANEL_PX = 360
"""The width at the window's right that Comment Mode's panel covers until it is moved."""


def point(text: str) -> tuple[float, float]:
    """Return a point of the picture, or refuse."""
    found = POINT.fullmatch(text)
    if found is None:
        raise qa.RefusedError(f"{text!r} is not a point; write x,y in the picture's pixels.")
    return float(found[1]), float(found[2])


def refuse_code(route: Route) -> None:
    """Refuse a write that would run code, in the workbench's own form of a refusal."""
    route.fulfill(status=422, json={"refusal": NO_CODE})


def narrowed(value: Any, path: str) -> str:  # noqa: ANN401 - whatever the page's hook reports
    """Return the part of a value that a dotted path names, as JSON."""
    for key in filter(None, path.split(".")):
        try:
            value = value[int(key)] if isinstance(value, list) else value[key]
        except (KeyError, IndexError, ValueError, TypeError):
            names = list(value) if isinstance(value, dict) else type(value).__name__
            raise qa.RefusedError(f"No {key!r} here; there is {names}.") from None
    return json.dumps(value, indent=1, ensure_ascii=False)


class Session:
    """A scenario's page, and what each verb does in it."""

    def __init__(
        self, folder: Path, page: Page, server: subprocess.Popen[str] | None = None
    ) -> None:
        self.folder = folder
        self.page = page
        self.server = server
        self.died = False
        self.pictures = len(list((folder / "pictures").glob("*.png")))
        self.problems: list[str] = qa.problems(folder)
        self.told = len(self.problems)
        page.set_default_timeout(ACTION_MS)
        page.on("console", self._console)
        page.on("pageerror", lambda error: self._problem(f"page error: {error}"))
        page.on("response", self._response)
        page.on("crash", lambda _: self._problem("the page crashed"))

    def _problem(self, text: str) -> None:
        self.problems.append(" ".join(text.split())[:600])
        qa.write(self.folder / "problems.json", self.problems)

    # The browser logs every answer of 400 or more; a refusal (422) is the workbench's own, and a
    # server's error is told by its response.
    def _console(self, message: ConsoleMessage) -> None:
        if message.type == "error" and "Failed to load resource" not in message.text:
            self._problem(f"console error: {message.text}")

    def _response(self, response: Response) -> None:
        if response.status >= 500:
            path = response.url.split("?")[0].split("/", 3)[-1]
            self._problem(f"{response.status} from /{path}")

    def ended(self) -> None:
        """Note once a workbench that died; one that *Quit* ended exits 0."""
        exit_code = self.server.poll() if self.server else None
        if exit_code and not self.died:
            self.died = True
            self._problem(f"the workbench ended by itself, exit {exit_code}")

    def one(self, selector: str) -> Locator:
        """Return the element a selector names; Playwright refuses one that names several."""
        return self.page.locator(selector)

    def where(self, target: str) -> tuple[float, float]:
        """Return the point a target names: itself, or the middle of its element."""
        if POINT.fullmatch(target):
            return point(target)
        self.one(target).scroll_into_view_if_needed()
        box = self.one(target).bounding_box()
        if box is None:
            raise qa.RefusedError(f"{target} is not shown.")
        return box["x"] + box["width"] / 2, box["y"] + box["height"] / 2

    def look(self, of: str | None = None) -> str:
        """Save a picture of the page, or of one element, and return its file."""
        self.pictures += 1
        path = self.folder / "pictures" / f"{self.pictures:03}.png"
        if of is None:
            self.page.screenshot(path=path)
        else:
            self.one(of).screenshot(path=path)
        return f"picture: {path}"

    def read(self, of: str | None = None) -> str:
        """Return the page, or one element, as its accessibility tree in words."""
        return self.one(of or "body").aria_snapshot()

    def click(self, target: str, button: str, double: bool) -> str:
        """Click a point or an element."""
        count = 2 if double else 1
        if POINT.fullmatch(target):
            self.page.mouse.click(*point(target), button=button, click_count=count)  # type: ignore[arg-type]
        else:
            self.one(target).click(button=button, click_count=count)  # type: ignore[arg-type]
        return f"clicked {target}"

    def hover(self, target: str) -> str:
        """Move the pointer to a point or an element."""
        self.page.mouse.move(*self.where(target))
        return f"over {target}"

    def drag(self, start: str, end: str) -> str:
        """Drag from one target to another."""
        there = self.where(end)  # before the button goes down, so that a wrong end holds nothing
        self.page.mouse.move(*self.where(start))
        self.page.mouse.down()
        self.page.mouse.move(*there, steps=8)
        self.page.mouse.up()
        return f"dragged {start} to {end}"

    def wheel(self, target: str, delta: str) -> str:
        """Turn the wheel over a target; a negative turn is upwards."""
        self.page.mouse.move(*self.where(target))
        self.page.mouse.wheel(0, float(delta))
        return f"turned {delta} over {target}"

    def press(self, keys: str) -> str:
        """Press a key or a chord, as in ``Control+Alt+2``."""
        self.page.keyboard.press(keys)
        return f"pressed {keys}"

    def type(self, text: str) -> str:
        """Type into what has the focus."""
        self.page.keyboard.type(text)
        return "typed"

    def fill(self, target: str, text: str) -> str:
        """Replace a box's text and leave it, which sends it; nothing has the focus then."""
        box = self.one(target)
        box.fill(text)
        box.blur()
        return f"filled {target}"

    def select(self, target: str, value: str) -> str:
        """Choose an option of a native list."""
        self.one(target).select_option(value)
        return f"chose {value}"

    def wait(self, target: str, gone: bool, seconds: float) -> str:
        """Wait until an element is shown, or gone."""
        most = min(seconds, WAIT_MOST_S) * 1000
        self.one(target).first.wait_for(state="hidden" if gone else "visible", timeout=most)
        return f"{target} is {'gone' if gone else 'shown'}"

    def state(self, path: str) -> str:
        """Return the page's own account of what it shows, or the part a dotted path names."""
        found = self.page.evaluate("() => window.__nanopnp.state()")
        if not path:
            for name in LONG:
                found[name] = f"left out: ask for state {name}"
        return narrowed(found, path)

    def probe(self, view: str, path: str) -> str:
        """Return what one view reports of its drawing; a part of its id names it."""
        shown = list(self.page.evaluate("() => window.__nanopnp.state().probes"))
        found = [each for each in shown if view in each]
        if len(found) != 1:
            raise qa.RefusedError(f"{view!r} names {len(found)} views; they are {shown}.")
        return narrowed(self.page.evaluate("(id) => window.__nanopnp.probe(id)", found[0]), path)

    def resize(self, width: str, height: str) -> str:
        """Give the window another size."""
        self.page.set_viewport_size({"width": int(width), "height": int(height)})
        return f"the window is {width} x {height}"

    def reload(self) -> str:
        """Load the page again."""
        self.page.reload()
        self.ready()
        return "loaded again"

    def ready(self) -> None:
        """Wait until the workbench says it is ready."""
        script = "() => window.__nanopnp && window.__nanopnp.ready"
        self.page.wait_for_function(script, timeout=READY_MS)

    def settle(self) -> None:
        """Wait until the page has sent and read what the verb asked for, or for a short while."""
        from playwright.sync_api import TimeoutError as TimedOut

        with contextlib.suppress(TimedOut):  # after Quit no request of the page is answered
            self.page.wait_for_function(QUIET, timeout=SETTLE_MS)

    def file(self, **asked: Any) -> str:  # noqa: ANN401 - the verb's own arguments, all text
        """File one finding through Comment Mode, by its own keys and panel."""
        pinned = self.where(asked["target"])
        to = self.where(asked["to"]) if asked["to"] else None
        try:
            return self._file(pinned, to, asked)
        finally:
            # An overlay left open would cover the page, and the next chord would close it.
            overlay = self.page.locator("[data-comments]")
            if overlay.count():
                overlay.get_by_role("button", name="Close", exact=True).click()

    def _file(
        self, pinned: tuple[float, float], to: tuple[float, float] | None, asked: dict[str, Any]
    ) -> str:
        page, (x, y) = self.page, pinned
        width = (page.viewport_size or {"width": VIEWPORT[0]})["width"]
        page.keyboard.press("Control+Shift+K")
        page.wait_for_selector(FROZEN, timeout=READY_MS)
        page.wait_for_function(FROZEN_DRAWN, arg=FROZEN)
        if x > width - PANEL_PX:
            page.get_by_role("button", name="Move panel").click()
        kind = "region" if to else "view" if asked["view"] else "point"
        page.locator(f"[data-comments] input[value='{kind}']").check()
        page.mouse.move(x, y)
        page.mouse.down()
        if to:
            page.mouse.move(*to, steps=4)
        page.mouse.up()
        comment = page.locator("[data-comment='1']")
        comment.get_by_label("Tag").select_option(asked["tag"] or "polish")
        if asked["checkpoint"]:  # nobody has to act on it, so it is filed as closed
            comment.get_by_label("Status").select_option("dismissed")
        comment.locator("textarea").fill(asked["text"])
        page.locator("[data-title]").fill(f"qa {self.folder.name}")
        page.locator("[data-save]").click()
        # The panel closes once the save is written, and offers to try again where it was refused.
        page.wait_for_function(ANSWERED, timeout=READY_MS)
        if page.locator("[data-comments]").count():
            said = page.locator("[data-comments] output").inner_text()
            raise qa.RefusedError(f"Comment Mode could not save, so nothing is filed: {said}")
        # The notice of the save would lie over the next pictures.
        notice = page.locator("[data-notice]").filter(has_text="Comment Mode saved")
        notice.first.get_by_role("button", name="Close the notice").click()
        ended = f"*-qa-{self.folder.name}"
        found = max(guard.feedback().glob(ended), key=lambda each: each.stat().st_mtime)
        kept = self.folder / "bundles.json"
        filed = qa.load(kept) if kept.is_file() else []
        filed.append(
            {"session": found.name, **{name: asked[name] for name in ("tag", "text", "checkpoint")}}
        )
        qa.write(kept, filed)
        return f"filed in {found}"

    def unmatched(self, asked: dict[str, Any]) -> str | None:
        """Return which of a failed verb's selectors names nothing, in place of a time-out."""
        for name in ("target", "start", "end", "of", "to"):
            given = asked.get(name)
            if given and not POINT.fullmatch(given) and not self.one(given).count():
                return f"Nothing on the page matches {given}."
        return None

    def answer(self, asked: dict[str, Any]) -> dict[str, object]:
        """Do one verb, and say what the page logged or failed since the last."""
        from playwright.sync_api import Error

        does: Callable[..., str] = getattr(self, asked.pop("verb"))
        try:
            ok, text = True, does(**asked)
            self.settle()
        except (Error, qa.RefusedError, ValueError) as error:
            missing = self.unmatched(asked) if "Timeout" in str(error) else None
            ok, text = False, missing or str(error)
        self.ended()
        fresh, self.told = self.problems[self.told :], len(self.problems)
        return {"ok": ok, "text": "\n".join([text, *(f"PROBLEM: {each}" for each in fresh)])}


def browser_path(known: str) -> str | None:
    """Return the browser to launch where Playwright's own is not installed."""
    named = os.environ.get("NANOPNP_CHROMIUM")
    beside = Path(os.environ.get("PLAYWRIGHT_BROWSERS_PATH", "")) / "chromium"
    if named or Path(known).exists():
        return named
    return str(beside) if beside.is_file() else None


def ready_line(server: subprocess.Popen[str]) -> str:
    """Return the address the server prints once it answers."""
    assert server.stdout is not None
    line = server.stdout.readline()
    if not line:
        raise SystemExit("the workbench ended before it was ready")
    return str(json.loads(line)["ready"])


def stopped(session: Session, server: subprocess.Popen[str]) -> dict[str, object]:
    """Return the answer to ``stop``: whether the workbench still ran."""
    session.ended()
    ended = server.poll()
    said = "" if ended is None else f"; the workbench had ended by itself, exit {ended}"
    return {"ok": True, "text": f"stopped{said}"}


def answer_until_stopped(session: Session, folder: Path, server: subprocess.Popen[str]) -> None:
    """Answer each connection's verb, one at a time, until ``stop`` or a long silence."""
    key = secrets.token_bytes(32)
    lines: Queue[Connection] = Queue()
    with Listener(("127.0.0.1", 0), authkey=key) as listener:

        def hear() -> None:
            while True:
                try:
                    lines.put(listener.accept())
                except Exception:  # a caller without the key, or the listener closed
                    time.sleep(0.05)

        threading.Thread(target=hear, daemon=True).start()
        there = folder / "session.part"
        there.touch(mode=0o600)
        qa.write(there, {"port": listener.address[1], "key": key.hex(), "workbench": server.pid})
        there.replace(folder / "session.json")
        while True:
            try:
                line = lines.get(timeout=IDLE_S)
            except Empty:
                return
            with line:
                # A caller that was killed, or that only asks whether this answers, hangs up.
                try:
                    asked = json.loads(line.recv_bytes())
                except (OSError, EOFError):
                    continue
                stopping = asked["verb"] == "stop"
                answer = stopped(session, server) if stopping else session.answer(asked)
                with contextlib.suppress(OSError):
                    line.send_bytes(json.dumps(answer).encode())
            if stopping:
                return


def main(folder: Path, site: Path, target: list[str]) -> None:
    """Start the workbench and the browser, answer until stopped, and end both."""
    from playwright.sync_api import sync_playwright

    # The workbench alone keeps its temporary files in the scenario's folder: the browser's socket
    # there would have a longer path than a socket may.
    environment = {
        **qa.environment(folder),
        "NANOPNP_DEV_TOOLS": "1",
        "NANOPNP_FEEDBACK": str(guard.feedback()),
        "PYTHONPATH": str(site),
    }
    (folder / "pictures").mkdir(exist_ok=True)
    options = ["--port", "0", "--no-browser", "--json"]
    server = subprocess.Popen(
        [sys.executable, "-c", qa.CLI, "gui", *target, *options],
        env=environment,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
    )
    try:
        address = ready_line(server)
        with sync_playwright() as playwright:
            path = browser_path(playwright.chromium.executable_path)
            browser = playwright.chromium.launch(executable_path=path, args=BROWSER)
            width, height = VIEWPORT
            page = browser.new_page(viewport={"width": width, "height": height})
            page.context.route(CODE, refuse_code)
            session = Session(folder, page, server)
            page.goto(address)
            session.ready()
            answer_until_stopped(session, folder, server)
            browser.close()
    finally:
        assert server.stdin is not None
        server.stdin.close()
        try:
            server.wait(STOP_WITHIN_S)
        except subprocess.TimeoutExpired:
            server.kill()
            server.wait()
        (folder / "session.json").unlink(missing_ok=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3:])
