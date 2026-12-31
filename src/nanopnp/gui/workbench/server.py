"""The workbench's local server: loopback only, one ready line, a token, stops with its input."""

from __future__ import annotations

import _thread
import argparse
import asyncio
import hashlib
import hmac
import json
import logging
import multiprocessing
import os
import re
import secrets
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time
import webbrowser
from collections.abc import AsyncIterator, Callable, Sequence
from contextlib import asynccontextmanager, suppress
from pathlib import Path
from typing import IO, TYPE_CHECKING
from urllib.parse import parse_qs

import uvicorn
from fastapi import FastAPI
from uvicorn.supervisors.watchfilesreload import WatchFilesReload

from nanopnp.agent.chat.key import KEY_VARIABLE, Keys, take_key
from nanopnp.api.processes import end_tree
from nanopnp.api.project import Project
from nanopnp.core.public import __version__
from nanopnp.gui.web import settings
from nanopnp.gui.web.builds import cancel_builds
from nanopnp.gui.workbench import app as rebuilt_app
from nanopnp.gui.workbench import background
from nanopnp.gui.workbench.events import Events
from nanopnp.gui.workbench.opened import Opened, pump
from nanopnp.gui.workbench.states import (
    SHARED,
    SOLVED,
    STATES,
    Workbench,
    boot,
    boot_case,
    boot_project,
    cap_store,
)

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from multiprocessing.process import BaseProcess
    from types import FrameType

    from pydantic import SecretStr
    from starlette.types import ASGIApp, Message, Receive, Scope, Send

    from nanopnp.api.solver import SolverProcess

__all__ = [
    "COOKIE",
    "HOST",
    "READY",
    "Guard",
    "build_app",
    "main",
    "open_last_project",
    "serve",
    "track",
]

HOST = "127.0.0.1"
"""The only interface the server binds (ADR-004's NOTE, the desktop wrapper)."""

READY = re.compile(r"^nanopnp-gui ready (http://127\.0\.0\.1:\d+/\?token=[\w-]+)$")
"""The one line a wrapper reads from standard output to learn the address."""

COOKIE = "nanopnp_token"
"""The prefix of the launch cookie's name, which ``Guard`` completes with a digest of the token."""


def open_last_project() -> bool:
    """Whether the workbench opens the last project when it starts without one."""
    return bool(settings.load().value("open_last_project"))


def _ready_line(url: str, *, as_json: bool) -> str:
    return json.dumps({"ready": url}) if as_json else f"nanopnp-gui ready {url}"


_FORBIDDEN = b"forbidden: a foreign Host, or neither the launch token nor its cookie"
_CHILDREN: list[SolverProcess] = []


def track(process: SolverProcess) -> None:
    """Register a running solve, so the server cancels it when it stops."""
    _CHILDREN.append(process)


def _stop_children() -> None:
    for process in _CHILDREN:
        if process.running:
            process.cancel()
    _CHILDREN.clear()
    cancel_builds()


class Guard:
    """ASGI middleware: refuse a foreign Host, and a request without the launch token.

    A page opened with ``?token=`` receives the token as an ``HttpOnly``, ``SameSite=Strict``
    cookie, so that its later requests and its websocket carry it without the query. The cookie's
    name carries a digest of the token: a browser keeps one cookie per name for every port of
    127.0.0.1, so two workbenches sharing a name would overwrite each other's token.
    """

    def __init__(self, app: ASGIApp, token: str) -> None:
        self.app = app
        self.token = token
        self.cookie = f"{COOKIE}_{hashlib.sha256(token.encode()).hexdigest()[:12]}"
        self.hosts: frozenset[str] = frozenset()
        self.stopping: list[Callable[[], None]] = []
        """Called as the server begins to stop, before it waits on the open responses."""
        self.exit: Callable[[], None] = lambda: None
        """Asks the server to stop as an interrupt does; the server that runs the app sets it."""

    def _is_token(self, candidate: str) -> bool:
        # Bytes, because compare_digest refuses a str outside ASCII, and a request may send any.
        return hmac.compare_digest(candidate.encode(), self.token.encode())

    # Returns (allowed, set_cookie).
    def _allowed(self, scope: Scope) -> tuple[bool, bool]:
        headers = {key.lower(): value for key, value in scope["headers"]}
        if headers.get(b"host", b"").decode("latin-1") not in self.hosts:
            return False, False
        query = parse_qs(scope["query_string"].decode("latin-1")).get("token", [""])[0]
        if self._is_token(query):
            return True, True
        # Split by hand: every port of 127.0.0.1 shares its cookies, and SimpleCookie stops at the
        # first one of another program that it cannot read, or raises.
        for sent in headers.get(b"cookie", b"").decode("latin-1").split(";"):
            name, _, value = sent.strip().partition("=")
            if name == self.cookie and self._is_token(value):
                return True, False
        return False, False

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        """Pass an allowed request on; answer any other with 403."""
        if scope["type"] not in {"http", "websocket"}:
            await self.app(scope, receive, send)
            return
        allowed, set_cookie = self._allowed(scope)
        if not allowed:
            if scope["type"] == "websocket":
                await send({"type": "websocket.close", "code": 1008})
                return
            await send(
                {
                    "type": "http.response.start",
                    "status": 403,
                    "headers": [(b"content-type", b"text/plain; charset=utf-8")],
                }
            )
            await send({"type": "http.response.body", "body": _FORBIDDEN})
            return
        if not set_cookie or scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        async def with_cookie(message: Message) -> None:
            if message["type"] == "http.response.start":
                value = f"{self.cookie}={self.token}; HttpOnly; SameSite=Strict; Path=/"
                message = {
                    **message,
                    "headers": [*message["headers"], (b"set-cookie", value.encode())],
                }
            await send(message)

        await self.app(scope, receive, with_cookie)


def build_app(
    token: str, bench: Workbench, events: Events | None = None, key: SecretStr | None = None
) -> Guard:
    """Return the FastAPI app, serving the workbench of ``bench``, behind its guard.

    The app serves the workbench's page and its plugins' channel, and sends its pages ``events``,
    new ones unless given. The guard learns its allowed Host values once the port is bound, so the
    caller sets ``guard.hosts`` before serving. ``key`` is the assistant's, from the environment.
    """
    opened = Opened(bench)
    opened.assistant.keys = Keys(key)
    events = Events() if events is None else events

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        # A plugin's job sends its stream from its own thread, through the loop the pages read on.
        events.bind(asyncio.get_running_loop())
        pumping = asyncio.create_task(pump(opened, events))
        yield
        pumping.cancel()
        with suppress(asyncio.CancelledError):
            await pumping
        # The assistant first, so that it begins nothing that the lines below would have ended.
        await asyncio.to_thread(opened.assistant.stop)
        # Then the consoles: what a source started is in its console's group, ended whole.
        opened.consoles.stop()
        # Before the queues, whose stop would read as the user's.
        opened.requests.stop()
        for queue in opened.every_queue():
            queue.stop()
        _stop_children()
        opened.notebooks.stop()

    app = FastAPI(title="nanopnp workbench", lifespan=lifespan)

    @app.get("/api/health")
    def health() -> dict[str, str]:
        """Say that the server is up, which version of nanopnp runs it, and its boot."""
        return {"status": "ok", "version": __version__, "boot": events.boot}

    @app.post("/api/stop")
    def stop() -> dict[str, str]:
        """Stop the server, its runs with it, as an interrupt does: `nanopnp gui --stop`."""
        guard.exit()
        return {"status": "stopping"}

    # The guard is built below; Quit asks it at the time, as `/api/stop` does.
    rebuilt_app.install(app, opened, events, stop=lambda: guard.exit())  # noqa: PLW0108
    guard = Guard(app, token)
    guard.stopping.append(events.close)
    return guard


# A uvicorn server that announces the address it bound, once, on standard output. A detached
# one writes its record first and removes it once its runs have stopped.
class _Server(uvicorn.Server):
    def __init__(
        self,
        config: uvicorn.Config,
        guard: Guard,
        token: str,
        *,
        browser: bool,
        as_json: bool,
        detached: bool = False,
    ) -> None:
        super().__init__(config)
        self._json = as_json
        self._guard = guard
        self._token = token
        self._browser = browser
        self._detached = detached
        guard.exit = self._exit

    def _exit(self) -> None:
        self.should_exit = True

    # Bind, then name the address (ADR-004's NOTE describes the wrapper that reads it).
    async def startup(self, sockets: list[socket.socket] | None = None) -> None:
        await super().startup(sockets)
        if not self.started:
            return
        port = self.servers[0].sockets[0].getsockname()[1]
        self._guard.hosts = frozenset({f"{HOST}:{port}", f"localhost:{port}"})
        url = f"http://{HOST}:{port}/?token={self._token}"
        if self._detached:
            background.remember(url, port, self._token)
        print(_ready_line(url, as_json=self._json), flush=True)
        if self._browser:
            webbrowser.open(url)

    # An open event stream would hold the shutdown, which waits on every response, for good.
    async def shutdown(self, sockets: list[socket.socket] | None = None) -> None:
        for stop in self._guard.stopping:
            stop()
        await super().shutdown(sockets)
        if self._detached:
            background.forget(os.getpid())


ANNOUNCE_WAIT_S = 60.0
"""How long ``--dev`` waits for its address to accept a connection before it prints nothing."""

STOP_GRACE_S = 5.0
"""How long a ``--dev`` worker has to stop on its own before its supervisor ends it."""

WORKER_END_S = 5.0
"""How long the supervisor waits, on Windows, for a worker's ended tree to have gone."""

# Its shutdown gives the open responses 5 s, then each console and, last, each notebook server up to
# 10 s: a worker killed before that end leaves its notebook servers running for good.
RELOAD_GRACE_S = 60.0
"""How long a ``--dev`` worker has to stop for a reload before its supervisor kills it."""

_DEV_STOP = "dev-stop"
_DEV_BUILT = "dev-built"

BUILT_POLL_S = 0.2
"""How often a ``--dev`` worker looks for a rebuild of the front end."""

WATCH_WAIT_S = 30.0
"""How long ``--dev`` waits for the front end's watch to start before it serves without one."""

_log = logging.getLogger("nanopnp.gui.web.server")

_DEV_ENVIRONMENT = (
    "NANOPNP_GUI_TOKEN",
    "NANOPNP_GUI_WORK",
    "NANOPNP_GUI_CASE",
    "NANOPNP_GUI_STATE",
    "NANOPNP_GUI_PROJECT",
    "NANOPNP_GUI_WALK",
)


# The server watches its input on a descriptor of its own, which no child inherits, and leaves the
# null device in its place. On Windows a --dev worker given the pipe blocked at its start while the
# server read it, and a console, a solve or a build most likely does too; on any platform a child
# that read its input could take the end that stops the server.
def _own_input() -> int | None:
    try:
        stdin = sys.stdin.fileno()
    except (AttributeError, OSError):
        return None
    watched = os.dup(stdin)
    null = os.open(os.devnull, os.O_RDONLY)
    os.dup2(null, stdin)
    os.close(null)
    return watched


def _watch_input(server: uvicorn.Server | None, source: int) -> None:
    with os.fdopen(source, "rb") as watched:
        watched.read()
    if server is not None:
        server.should_exit = True
    else:
        _stop_dev(Path(os.environ["NANOPNP_GUI_WORK"]))


# A worker ends its notebook servers last. Elsewhere than on Windows the signal only asks it to stop
# again, so it still does; on Windows it would end the worker outright and leave them running, so
# there its whole tree ends.
def _end_worker(worker: BaseProcess) -> None:
    if sys.platform == "win32":
        end_tree(worker, WORKER_END_S)
    else:
        worker.terminate()


# The reloading supervisor asks its workers to stop through a file in the folder they share, and
# stops on SIGINT in its main thread. On Windows uvicorn's supervisor only waits for its worker,
# which a console's Ctrl+C would end, and os.kill with SIGINT would orphan the worker. So it
# repeats the signal until it exits, and ends each worker, one started by a reload included, that
# outlives STOP_GRACE_S.
def _stop_dev(work: Path) -> None:
    (work / _DEV_STOP).touch()
    seen: dict[int | None, float] = {}
    while True:
        _thread.interrupt_main(signal.SIGINT)
        now = time.monotonic()
        for worker in multiprocessing.active_children():
            if now - seen.setdefault(worker.pid, now) > STOP_GRACE_S:
                _end_worker(worker)
        time.sleep(0.2)


# The file that asks the --dev worker of this process id to stop, so that a reload starts another.
def _reload_stop(work: Path, pid: int | None) -> Path:
    return work / f"{_DEV_STOP}-{pid}"


# uvicorn restarts a worker on Windows by a Ctrl+C event, which every process of the console may
# hear and a worker may never get: the reload then waits for it for ever. So a reload asks its
# worker through a file on every platform, as a stop does, and ends one that does not answer.
class _Reloader(WatchFilesReload):
    def __init__(
        self,
        config: uvicorn.Config,
        target: Callable[[list[socket.socket] | None], None],
        sockets: list[socket.socket],
        work: Path,
    ) -> None:
        super().__init__(config, target, sockets)
        self.work = work

    def restart(self) -> None:
        stop = _reload_stop(self.work, self.process.pid)
        stop.touch()
        self.process.join(RELOAD_GRACE_S)
        if self.process.is_alive():
            self.process.kill()
            self.process.join()
        stop.unlink(missing_ok=True)
        # Asked to stop meanwhile, it starts no other: on Windows its shutdown only waits for the
        # worker, and one started after the Ctrl+C never heard it.
        if not self.should_exit.is_set():
            self.startup()  # starts the next worker


# A --dev worker stops through its own shutdown, which cancels its solves and builds, when the
# supervisor asks or is gone: uvicorn's handler of SIGTERM ends its serving.
def _watch_supervisor(*stops: Path) -> None:
    supervisor = multiprocessing.parent_process()
    while not any(stop.exists() for stop in stops) and (
        supervisor is None or supervisor.is_alive()
    ):
        time.sleep(0.2)
    _thread.interrupt_main(signal.SIGTERM)


def _boot(
    case: str | None,
    state: str | None,
    work: Path,
    project: str | None = None,
    *,
    walk: bool = False,
) -> Workbench:
    if project:
        opened = Project.open(project)
        if walk:
            return boot_project(opened)
        cap_store(opened)
        return Workbench(opened.name, project=opened)
    if case:
        return boot_case(Path(case), work)
    return boot(state or "empty", work)


# A --dev worker stops on SIGTERM, or on the SIGINT of a terminal's Ctrl+C, and its pages' event
# streams would hold its stop for the whole grace; uvicorn's handlers, installed before the app is
# built, run once they are ended.
def _end_streams_on_stop(guard: Guard) -> None:
    if threading.current_thread() is not threading.main_thread():
        return
    previous: dict[int, object] = {
        number: signal.getsignal(number) for number in (signal.SIGINT, signal.SIGTERM)
    }

    def ending(number: int, frame: FrameType | None) -> None:
        try:
            loop: asyncio.AbstractEventLoop | None = asyncio.get_running_loop()
        except RuntimeError:
            loop = None
        for stop in guard.stopping:
            if loop is None:
                stop()
            else:
                loop.call_soon_threadsafe(stop)
        handler = previous[number]
        if callable(handler):
            handler(number, frame)

    for number in previous:
        signal.signal(number, ending)


def dev_app() -> Guard:
    """Return the app of a ``--dev`` worker, which the reloading supervisor starts afresh.

    The supervisor passes the launch token, the folder that keeps the store between reloads, and
    the case or state in environment variables.
    """
    token, work, case, state, project, walk = (os.environ.get(name) for name in _DEV_ENVIRONMENT)
    assert token is not None and work is not None
    bench = _boot(case, state, Path(work), project, walk=bool(walk))
    events = Events()
    # One reading gives both the count and what the watcher compares with, so that a rebuild
    # between two readings is neither missed nor left out of the count.
    seen = _read_built(Path(work) / _DEV_BUILT)
    found = _builds(seen)
    events.builds = 0 if found is None else found[1]
    guard = build_app(token, bench, events)
    threading.Thread(
        target=_watch_built, args=(Path(work) / _DEV_BUILT, events, seen), daemon=True
    ).start()
    # A worker stops as the supervisor stops it: uvicorn's handler of SIGTERM ends its serving.
    guard.exit = lambda: _thread.interrupt_main(signal.SIGTERM)
    _end_streams_on_stop(guard)
    stops = Path(work) / _DEV_STOP, _reload_stop(Path(work), os.getpid())
    threading.Thread(target=_watch_supervisor, args=stops, daemon=True).start()
    port = int(os.environ["NANOPNP_GUI_PORT"])
    guard.hosts = frozenset({f"{HOST}:{port}", f"localhost:{port}"})
    return guard


# The front end's watch writes the names of what each rebuild built, and how many rebuilds it has
# made, into a file the supervisor and its workers share; a worker sends each new one to its pages.
# A worker started by a reload takes the file as it finds it, its count named by its stream's boot
# event, so a page that missed a rebuild meanwhile hears another count there.
def _watch_built(built: Path, events: Events, seen: str | None) -> None:
    while True:
        time.sleep(BUILT_POLL_S)
        text = _read_built(built)
        if text is None or text == seen:
            continue
        seen = text
        found = _builds(text)
        if found is not None:
            events.rebuilt(*found)


def _read_built(built: Path) -> str | None:
    try:
        return built.read_text(encoding="utf-8")
    except OSError:
        return None


def _builds(text: str | None) -> tuple[list[str], int] | None:
    if text is None:
        return None
    try:
        record = json.loads(text)
        return [str(part) for part in record["built"]], int(record["count"])
    except (ValueError, KeyError, TypeError):
        return None


def _watch_front_end(work: Path) -> subprocess.Popen[str] | None:
    # Only a checkout's package has the front end's source beside it, and only there does the
    # build write the files this server serves. An installed package has none: nothing to watch.
    package = Path(__file__).parents[2]
    web = package.parents[1] / "web"
    if package.parent.name != "src" or not (web / "build.mjs").is_file():
        return None
    node = shutil.which("node")
    if node is None or not (web / "node_modules" / "vite").is_dir():
        _log.warning(
            "A change to the front end is not built again, as Node.js or the front end's "
            "packages are missing. Install Node.js 22.12 or later, then run uv run just web."
        )
        return None
    # The watch ends at the end of its input, which ends with this process however it stops.
    # Its first line says that it watches, which the ready line waits for: a change made once
    # the ready line is printed is built.
    watch = subprocess.Popen(
        [node, str(web / "build.mjs"), "--watch", str(work / _DEV_BUILT)],
        cwd=web,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    watching = threading.Event()
    threading.Thread(target=_pass_on, args=(watch.stdout, watching), daemon=True).start()
    if not watching.wait(WATCH_WAIT_S):
        _log.warning("The front end's watch did not start: a change to it is not built again.")
    return watch


# The watch's output goes to standard error, which keeps standard output's ready line first.
def _pass_on(output: IO[str], watching: threading.Event) -> None:
    for line in output:
        watching.set()
        sys.stderr.write(line)
        sys.stderr.flush()
    watching.set()


def _announce(url: str, port: int, *, browser: bool, as_json: bool) -> None:
    # The reloading supervisor binds the port before its first worker has started, so the first
    # connection that succeeds is the earliest moment the address works; the ready line and the
    # browser wait for it, as the plain server's do for its bind.
    deadline = time.monotonic() + ANNOUNCE_WAIT_S
    while time.monotonic() < deadline:
        try:
            socket.create_connection((HOST, port), timeout=1.0).close()
        except OSError:
            time.sleep(0.1)
            continue
        print(_ready_line(url, as_json=as_json), flush=True)
        if browser:
            webbrowser.open(url)
        return


# Serve with reload: a change to the Python of `gui/` and its folders restarts the worker, which a
# page hears as a new boot on its event stream. From a checkout a change to the front end's
# source builds again what it reaches, which a page hears as a `built` event.
def _serve_dev(
    boot_environment: dict[str, str],
    port: int,
    token: str,
    work: Path,
    *,
    browser: bool,
    as_json: bool,
) -> None:
    if port == 0:  # a reloading server keeps one address, so it is chosen before the first worker
        with socket.socket() as probe:
            probe.bind((HOST, 0))
            port = probe.getsockname()[1]
    os.environ.update(
        NANOPNP_GUI_TOKEN=token,
        NANOPNP_GUI_WORK=str(work),
        NANOPNP_GUI_PORT=str(port),
        **boot_environment,
    )
    url = f"http://{HOST}:{port}/?token={token}"
    watch = _watch_front_end(work)
    threading.Thread(
        target=_announce,
        args=(url, port),
        kwargs={"browser": browser, "as_json": as_json},
        daemon=True,
    ).start()
    for left in work.glob(f"{_DEV_STOP}*"):
        left.unlink(missing_ok=True)
    # With no input to watch (sys.stdin None, or no descriptor) it serves until a signal.
    watched = _own_input()
    if watched is not None:
        threading.Thread(target=_watch_input, args=(None, watched), daemon=True).start()
    # The page is served from its built files as they are, so a rebuild of the front end needs a
    # reload of the page alone, which its `built` event asks; the worker's event streams end once
    # it is signalled (`_end_streams_on_stop`).
    config = uvicorn.Config(
        "nanopnp.gui.workbench.server:dev_app",
        factory=True,
        host=HOST,
        port=port,
        reload=True,
        reload_dirs=[str(Path(__file__).parents[1])],
        reload_includes=["*.py"],
        reload_excludes=["static/*"],
        timeout_graceful_shutdown=int(STOP_GRACE_S),
        log_level="warning",
    )
    try:
        bound = config.bind_socket()
        with suppress(KeyboardInterrupt):
            _Reloader(config, uvicorn.Server(config).run, [bound], work).run()
    finally:
        if watch is not None and watch.stdin is not None:
            with suppress(OSError):
                watch.stdin.close()


def serve(  # noqa: PLR0913
    *,
    case: Path | None = None,
    state: str | None = None,
    project: Path | None = None,
    walk: bool = False,
    port: int = 0,
    no_browser: bool = False,
    dev: bool = False,
    as_json: bool = False,
    detached: bool = False,
    key: SecretStr | None = None,
) -> int:
    """Serve the workbench on the loopback interface until standard input closes or a signal.

    The ready line goes to standard output once the address accepts a connection, as one JSON
    object ``{"ready": url}`` where ``as_json`` is set. A desktop wrapper starts the server with
    ``no_browser`` and port 0, reads that line, loads its address, and closes the standard input
    to stop the server. A ``project`` opens as it is, with nothing walked, unless ``walk`` takes
    its first study to the charge stage, as a fixture state does. The workbench needs its built
    front end. A ``detached`` server reads no input: it writes its record once bound, and stops on
    ``--stop``, *Quit* or a signal. ``key`` is the assistant's, taken from the environment where a
    caller has not taken it, before a process is started that would inherit it.
    """
    taken = take_key()
    key = taken if key is None else key
    rebuilt_app.require_built()
    if dev and key is not None:
        # The supervisor's one environment goes to Node, the browser and each worker alike.
        _log.warning(
            "With --dev the assistant's key in the environment variable %s is dropped. Paste the "
            "key in the page after each reload.",
            KEY_VARIABLE,
        )
    token = secrets.token_urlsafe(32)
    with tempfile.TemporaryDirectory(prefix="nanopnp-gui-") as work:
        if dev:
            boot_environment = {
                "NANOPNP_GUI_CASE": str(case or ""),
                "NANOPNP_GUI_STATE": state or "",
                "NANOPNP_GUI_PROJECT": str(project or ""),
                "NANOPNP_GUI_WALK": "1" if walk else "",
            }
            _serve_dev(
                boot_environment,
                port,
                token,
                Path(work),
                browser=not no_browser,
                as_json=as_json,
            )
            return 0
        opened = None if project is None else str(project)
        bench = _boot(str(case or ""), state, Path(work), opened, walk=walk)
        guard = build_app(token, bench, key=key)
        config = uvicorn.Config(guard, host=HOST, port=port, log_level="warning")
        server = _Server(
            config, guard, token, browser=not no_browser, as_json=as_json, detached=detached
        )
        watched = None if detached else _own_input()
        if watched is not None:
            threading.Thread(target=_watch_input, args=(server, watched), daemon=True).start()
        try:
            server.run()
        finally:
            if detached:
                background.forget(os.getpid())
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    """Run ``python -m nanopnp.gui.workbench.server``, the entry a desktop wrapper starts."""
    key = take_key()
    parser = argparse.ArgumentParser(prog="nanopnp gui", description=serve.__doc__)
    parser.add_argument("case", nargs="?", type=Path, help="A case file, walked to its charge.")
    parser.add_argument(
        "--state", choices=(*STATES, SOLVED, SHARED), help="A fixture state in place of a case."
    )
    parser.add_argument(
        "--project", type=Path, help="A project folder, opened with its first study walked."
    )
    parser.add_argument("--port", type=int, default=0, help="The port. 0 picks a free one.")
    parser.add_argument("--no-browser", action="store_true", help="Open no browser.")
    parser.add_argument("--dev", action="store_true", help="Reload on a change to the source.")
    parser.add_argument("--json", action="store_true", help="Write the ready line as JSON.")
    args = parser.parse_args(argv)
    if args.case is not None and args.state is not None:
        parser.error("Give a case file or --state, not both.")
    if args.project is not None and (args.case is not None or args.state is not None):
        parser.error("Give a project folder, a case file or --state, not more than one.")
    return serve(
        case=args.case,
        state=args.state,
        project=args.project,
        walk=args.project is not None,
        port=args.port,
        no_browser=args.no_browser,
        dev=args.dev,
        as_json=args.json,
        key=key,
    )


if __name__ == "__main__":  # pragma: no cover - run as a script, never imported by a test
    sys.exit(main())
