"""The workbench's servers for the browser and server tests: started, read, reset and stopped.

A test file that starts ``nanopnp gui`` or its server module imports the helpers from here. A
helper skips, or fails under ``NANOPNP_REQUIRE_BROWSER=1``, where its browser or the built front
end is missing. ``tests/gui/conftest.py`` holds one ``browser`` and one ``servers`` per worker:
``Servers`` keeps a server per state, fixture plugin and owner, and ``reset`` puts back, at a
test's entry, what the tests before it changed.
"""

from __future__ import annotations

import asyncio
import contextlib
import http.client
import importlib.util
import json
import os
import queue
import re
import secrets
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
from collections.abc import Callable, Coroutine, Iterator
from dataclasses import dataclass, field
from pathlib import Path
from types import ModuleType
from typing import TYPE_CHECKING, Any, NamedTuple
from urllib.parse import urlsplit

import pytest
import yaml
from filelock import FileLock

import nanopnp
from nanopnp.api.project import Project
from nanopnp.core.paths import DATA_DIR
from nanopnp.gui.web.settings import SETTINGS_FILENAME
from nanopnp.gui.web.theme import TOKENS
from nanopnp.gui.workbench import server
from nanopnp.gui.workbench.app import STATIC, built
from nanopnp.gui.workbench.states import SHARED, SOLVED, boot, share
from nanopnp.io.project import STORE_FOLDER
from tests import REPOSITORY
from tests.conftest import shared_directory

if TYPE_CHECKING:
    from playwright.sync_api import Page, ViewportSize

# Text without subpixels, so that every host draws it as a picture of the window does.
BROWSER_ARGS = [
    "--enable-unsafe-swiftshader",
    "--use-gl=angle",
    "--use-angle=swiftshader",
    "--disable-lcd-text",
]
VIEWPORT: ViewportSize = {"width": 1440, "height": 900}
"""The size of every browser test's page: the workbench's desktop layout."""
READY_WAIT_S = 120
WEB = REPOSITORY / "web"
STOP_WITHIN_S = 10
TAIL_CHARACTERS = 4000
LOG_LINES = 20

CLI = ["-c", "import sys; from nanopnp.cli import main; sys.exit(main(sys.argv[1:]))", "gui"]
MODULE = ["-m", "nanopnp.gui.workbench.server"]

ROOT = REPOSITORY
SCRIPTS = ROOT / ".claude" / "scripts" / "gui"
GALLERY = SCRIPTS / "gallery" / "gallery.py"

PORE = "pore"
RESIDUES = (100, 130)
"""The residues of chains A to L the tests' pore project holds."""
ASKED = "asked"
"""The project in which three requests of an assistant wait, on a budget (``asked.py``)."""
ASSISTED = "assisted"
"""The project with an assistant's conversations and a request that waits (``assisted.py``)."""
EMPTY_PROJECT = "empty-project"
"""A server of a project ``Project.create`` makes, holding no item, given to the command line."""

POLL_S = 0.05
"""How often ``until`` asks again."""

QUIET_WAIT_MS = 30_000
"""How long ``quiet`` waits for the page's requests and its timed save to end."""

SETTLED_WAIT_S = 60.0
"""How long ``reset`` waits for the queue's stopped entries to end."""


def until(test: Callable[[], object], what: str, timeout_s: float = 30.0) -> None:
    """Wait until ``test`` answers true; fail naming ``what`` after ``timeout_s`` seconds."""
    deadline = time.monotonic() + timeout_s
    while not test():
        if time.monotonic() > deadline:
            pytest.fail(f"{what} did not happen within {timeout_s} s")
        time.sleep(POLL_S)  # noqa: TID251 - the poll's interval, in a loop that ends on its condition or its deadline


def quiet(page: Page) -> None:
    """Wait until the page has no request in flight and no save waiting on its timer."""
    page.wait_for_function(
        "() => window.__nanopnp.state().pending === 0", polling=50, timeout=QUIET_WAIT_MS
    )


def run_apart[T](main: Callable[[], Coroutine[Any, Any, T]]) -> T:
    """Run ``main`` by ``asyncio.run`` in a thread of its own; return its value or raise its error.

    Playwright's sync API holds this thread's event loop until the session ends, even where no
    browser launches, so ``asyncio.run`` here would raise.
    """
    found: list[T] = []
    failed: list[BaseException] = []

    def run() -> None:
        try:
            found.append(asyncio.run(main()))
        except BaseException as error:  # handed to the test's thread
            failed.append(error)

    thread = threading.Thread(target=run, daemon=True)
    thread.start()
    thread.join()
    if failed:
        raise failed[0]
    return found[0]


def script(path: Path, name: str) -> ModuleType:
    """Return a kept script, loaded from its file as the module ``name``."""
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def gallery() -> ModuleType:
    """Return the gallery's module, loaded from its file."""
    return script(GALLERY, "gallery_fixture")


def pore() -> ModuleType:
    """Return the pore's kept script, loaded from its file."""
    return script(SCRIPTS / "pore.py", "pore_fixture")


def asked() -> ModuleType:
    """Return the kept script of an assistant's requests, loaded from its file."""
    return script(SCRIPTS / "asked.py", "asked_fixture")


def assisted() -> ModuleType:
    """Return the kept script of the assistant's conversations, loaded from its file."""
    return script(SCRIPTS / "assisted.py", "assisted_fixture")


def require_front_end() -> None:
    """Skip, or fail under ``NANOPNP_REQUIRE_BROWSER=1``, where the front end is not built."""
    if built():
        return
    message = f"the front end is not built ({STATIC / 'index.html'}): run `uv run just web`"
    if os.environ.get("NANOPNP_REQUIRE_BROWSER") == "1":
        pytest.fail(f"NANOPNP_REQUIRE_BROWSER=1 and {message}")
    pytest.skip(message)


def require_views() -> None:
    """Skip, or fail under ``NANOPNP_REQUIRE_BROWSER=1``, where the plugin views is not built."""
    require_front_end()
    if (STATIC / "plugins" / "views" / "plugin.json").is_file():
        return
    message = "the plugin views is not built: run `uv run just web`"
    if os.environ.get("NANOPNP_REQUIRE_BROWSER") == "1":
        pytest.fail(f"NANOPNP_REQUIRE_BROWSER=1 and {message}")
    pytest.skip(message)


def _start(
    *arguments: str, entry: list[str] = MODULE, config: Path | None = None
) -> tuple[subprocess.Popen[str], re.Match[str]]:
    # The settings and the last project are the user's, so a test server keeps its own.
    environment = {**os.environ, **({} if config is None else {"NANOPNP_CONFIG": str(config)})}
    command = [sys.executable, *entry, "--no-browser", *arguments]
    process, line = _launched(command, environment)
    found = server.READY.match(line)
    if found is None:
        ended(process)
        raise AssertionError(f"the first line of output is not the ready line: {line!r}")
    return process, found


# Starts the server and returns its first line of output. A server that prints none within
# READY_WAIT_S, or ends first, is killed, and the test fails with its command and the tail of
# its errors.
def _launched(
    command: list[str], environment: dict[str, str] | None = None
) -> tuple[subprocess.Popen[str], str]:
    with tempfile.TemporaryFile(mode="w+", encoding="utf-8", errors="replace") as errors:
        process = subprocess.Popen(
            command,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=errors,
            text=True,
            env=environment,
        )
        stdout = process.stdout
        assert stdout is not None
        lines: queue.Queue[str] = queue.Queue()
        threading.Thread(target=lambda: lines.put(stdout.readline()), daemon=True).start()
        line: str | None
        try:
            line = lines.get(timeout=READY_WAIT_S)
        except queue.Empty:
            line = None
        if line:
            return process, line.strip()
        ended(process)
        errors.seek(0)
        tail = errors.read()[-TAIL_CHARACTERS:]
        when = f"within {READY_WAIT_S} s" if line is None else "before the server ended"
        pytest.fail(f"no ready line {when} from {command}: {tail}")


def ended(process: subprocess.Popen[str]) -> None:
    """Kill ``process`` where it still runs, reap it, and close its pipes."""
    process.kill()
    with contextlib.suppress(subprocess.TimeoutExpired):
        process.wait(STOP_WITHIN_S)
    for pipe in (process.stdin, process.stdout):
        if pipe is not None:
            with contextlib.suppress(BrokenPipeError):
                pipe.close()


# Closes the server's input, waits for it to stop, and kills it whatever the wait raised.
def _stop(process: subprocess.Popen[str]) -> None:
    assert process.stdin is not None
    process.stdin.close()
    try:
        process.wait(STOP_WITHIN_S)
    finally:
        ended(process)


def _status(
    url: str, path: str, *, host: str | None = None, cookie: str | None = None
) -> tuple[int, str | None]:
    port = int(re.search(r":(\d+)/", url).group(1))  # type: ignore[union-attr]
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    headers = {"Host": host} if host else {}
    if cookie:
        headers["Cookie"] = cookie
    try:
        connection.request("GET", path, headers=headers)
        response = connection.getresponse()
        return response.status, response.getheader("Set-Cookie")
    finally:
        connection.close()


def boot_of(url: str) -> str | None:
    """Return the boot ``/api/health`` names at ``url``'s server, or None while none answers."""
    port = int(re.search(r":(\d+)/", url).group(1))  # type: ignore[union-attr]
    token = urlsplit(url).query.removeprefix("token=")
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    try:
        connection.request("GET", f"/api/health?token={token}")
        response = connection.getresponse()
        if response.status != 200:
            return None
        found: str = json.loads(response.read())["boot"]
    except OSError:
        return None
    finally:
        connection.close()
    return found


def dev_site(folder: Path) -> Path:
    """Copy the ``nanopnp`` that runs into ``folder``, the site a test's ``--dev`` server imports.

    The server watches its copy's ``gui/``, so a change a test makes reloads that server alone, and
    no other ``--dev`` server, a developer's own or another test's, that watches the source tree.
    """
    package = Path(nanopnp.__file__).parent
    copy = folder / "nanopnp"
    shutil.copytree(package, copy, ignore=shutil.ignore_patterns("__pycache__"))
    # A checkout's data and tokens lie outside its package, where the wheel puts them inside.
    if not (copy / "data").is_dir():
        shutil.copytree(DATA_DIR, copy / "data")
    beside = copy / "gui" / "web" / "tokens.css"
    if not beside.is_file():
        shutil.copyfile(TOKENS, beside)
    return folder


def change_source(site: Path) -> None:
    """Add a module to ``site``'s ``nanopnp/gui/``, outside its server's folders: a reload."""
    added = site / "nanopnp" / "gui" / f"_reload_probe_{secrets.token_hex(4)}.py"
    added.write_text('"""Added by a test that reloads a --dev server."""\n', encoding="utf-8")


def require_watch() -> None:
    """Skip, or fail under ``NANOPNP_REQUIRE_BROWSER=1``, where the front end cannot be built."""
    require_front_end()
    if shutil.which("node") is not None and (WEB / "node_modules" / "vite").is_dir():
        return
    message = "Node.js or the front end's packages are missing: run `uv run just web`"
    if os.environ.get("NANOPNP_REQUIRE_BROWSER") == "1":
        pytest.fail(f"NANOPNP_REQUIRE_BROWSER=1 and {message}")
    pytest.skip(message)


def checkout_site(folder: Path) -> Path:
    """Lay out a checkout in ``folder``: ``src/nanopnp``, as built, and the front end's source.

    A ``--dev`` server run from its ``src`` watches the copy's front end and builds it into the
    copy's package, so a change a test makes builds and reloads that server's pages alone. The
    packages and the vendored libraries are linked, never changed.
    """
    dev_site(folder / "src")
    web = folder / "web"
    web.mkdir()
    for name in ("src", "plugins", "licences"):
        shutil.copytree(WEB / name, web / name)
    for name in ("index.html", "fonts.css", "build.mjs", "package.json"):
        shutil.copyfile(WEB / name, web / name)
    for name in ("node_modules", "vendor"):
        (web / name).symlink_to(WEB / name, target_is_directory=True)
    design = folder / "docs" / "design"
    design.mkdir(parents=True)
    shutil.copyfile(REPOSITORY / "docs" / "design" / "tokens.css", design / "tokens.css")
    return folder


def change_front_end(site: Path) -> str:
    """Add an export to the plugin ``about``'s source in ``site``; return the text it holds."""
    probe = f"rebuilt-{secrets.token_hex(4)}"
    with (site / "web" / "plugins" / "about" / "index.ts").open("a", encoding="utf-8") as source:
        source.write(f'\nexport const reloadProbe = "{probe}";\n')
    return probe


def _outside_address() -> str | None:
    probe = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        probe.connect(("192.0.2.1", 9))
        address: str = probe.getsockname()[0]
    except OSError:
        return None
    finally:
        probe.close()
    return None if address.startswith("127.") else address


class Site(NamedTuple):
    """A fixture plugin's folder: its name, and the function that writes it into a folder."""

    name: str
    write: Callable[[Path], object]


GALLERY_SITE = Site("gallery", lambda folder: gallery().install(folder))
"""The gallery, ``.claude/scripts/gui/gallery/``, whose reads build each scene over the run."""


@dataclass(frozen=True)
class _Kept:
    # What a server held at its ready line: each file by its path relative to its folder, with
    # its bytes and its time, and each folder.
    files: dict[str, tuple[bytes, int]]
    folders: frozenset[str]


@dataclass(frozen=True)
class Served:
    """A running server: its page's address, origin, configuration folder, project and cookie."""

    url: str
    origin: str
    config: Path
    root: Path | None
    cookie: str
    project: _Kept | None = field(default=None, compare=False, repr=False)
    settings: _Kept | None = field(default=None, compare=False, repr=False)
    theme: object = field(default=None, compare=False, repr=False)


def _kept(folder: Path, skip: str | None = None) -> _Kept:
    files: dict[str, tuple[bytes, int]] = {}
    folders: set[str] = set()
    for path in sorted(folder.rglob("*")):
        relative = path.relative_to(folder)
        if skip is not None and relative.parts[0] == skip:
            continue
        if path.is_dir():
            folders.add(relative.as_posix())
        else:
            files[relative.as_posix()] = (path.read_bytes(), path.stat().st_mtime_ns)
    return _Kept(files, frozenset(folders))


# Puts a folder back as `kept` holds it: each changed or missing file written with its time, each
# added file deleted, then each added folder that stands empty.
def _put_back(folder: Path, kept: _Kept, skip: str | None = None) -> None:
    for path in sorted(folder.rglob("*"), reverse=True):
        relative = path.relative_to(folder)
        name = relative.as_posix()
        if skip is not None and relative.parts[0] == skip:
            continue
        if path.is_dir():
            if name not in kept.folders and not any(path.iterdir()):
                path.rmdir()
        elif name not in kept.files:
            path.unlink()
    for name in kept.folders:
        (folder / name).mkdir(parents=True, exist_ok=True)
    for name, (body, time_ns) in kept.files.items():
        path = folder / name
        if path.is_file():
            found = path.stat()
            if found.st_mtime_ns == time_ns and found.st_size == len(body):
                continue
            if path.read_bytes() == body:
                os.utime(path, ns=(found.st_atime_ns, time_ns))
                continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(body)
        os.utime(path, ns=(time_ns, time_ns))


def _theme(config: Path) -> object:
    try:
        held = yaml.safe_load((config / SETTINGS_FILENAME).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None
    return held.get("theme") if isinstance(held, dict) else None


def fetched(
    served: Served, method: str, path: str, body: dict[str, Any] | None = None
) -> tuple[int, str, bytes]:
    """Return the status, the media type and the body, as they are, of ``path`` on ``served``."""
    parts = urlsplit(served.url)
    assert parts.hostname is not None and parts.port is not None
    connection = http.client.HTTPConnection(parts.hostname, parts.port, timeout=60)
    headers = {"Cookie": served.cookie}
    payload = None
    if body is not None:
        headers["Content-Type"] = "application/json"
        payload = json.dumps(body)
    try:
        connection.request(method, path, body=payload, headers=headers)
        answer = connection.getresponse()
        return answer.status, answer.getheader("Content-Type") or "", answer.read()
    finally:
        connection.close()


def _ask(
    served: Served, method: str, path: str, body: dict[str, Any] | None = None
) -> tuple[int, Any]:
    status, _, answered = fetched(served, method, path, body)
    return status, json.loads(answered or b"null")


def post(served: Served, owner: str, name: str, values: dict[str, Any] | None = None) -> Any:  # noqa: ANN401
    """Call the write ``<owner>/<name>`` with ``values``, as the page does; return its value."""
    status, body = _ask(served, "POST", f"/api/write/{owner}/{name}", values or {})
    assert status == 200, f"the write {owner}/{name} answered {status}: {body}"
    return body["value"]


def get(served: Served, owner: str, name: str) -> Any:  # noqa: ANN401
    """Call the read ``<owner>/<name>``, as the page does; return its value."""
    status, body = _ask(served, "GET", f"/api/read/{owner}/{name}")
    assert status == 200, f"the read {owner}/{name} answered {status}: {body}"
    return body["value"]


def log_end(served: Served) -> str:
    """Return the last lines of the server's log, which say why a run failed."""
    lines = get(served, "frame", "log")["lines"][-LOG_LINES:]
    return "\n".join(["The log ends:", *(line["text"] for line in lines)])


def served_at(url: str, config: Path) -> Served:
    """Return the server at ``url``: its cookie, its project's root and what it holds now."""
    parts = urlsplit(url)
    status, cookie = _status(url, f"/?{parts.query}")
    assert status == 200 and cookie is not None, f"the page answered {status} with no cookie"
    bare = Served(url, f"{parts.scheme}://{parts.netloc}", config, None, cookie.split(";")[0])
    held = get(bare, "frame", "project")["root"]
    root = None if held is None else Path(held)
    return Served(
        bare.url,
        bare.origin,
        config,
        root,
        bare.cookie,
        project=None if root is None else _kept(root, STORE_FOLDER),
        settings=_kept(config),
        theme=_theme(config),
    )


def _ended(served: Served) -> bool:
    entries = get(served, "frame", "queue")["entries"]
    return not any(entry["status"] in {"waiting", "running"} for entry in entries)


def reset(served: Served) -> None:
    """Put back what the tests before this one changed on ``served``, before its page opens.

    The queue is stopped and emptied of ended entries; the project's files outside its store and
    the configuration folder are put back; the project is opened again, so the server reads its
    files anew, and the user's settings are read again. The project's undo history stays.
    """
    post(served, "frame", "cancel-all")
    until(lambda: _ended(served), "the queue's stopped entries ending", SETTLED_WAIT_S)
    post(served, "frame", "clear-finished")
    if served.root is not None and served.project is not None:
        _put_back(served.root, served.project, STORE_FOLDER)
        post(served, "frame", "open-project", {"path": str(served.root)})
    if served.settings is not None:
        _put_back(served.config, served.settings)
    post(served, "frame", "setting", {"id": "theme", "value": served.theme})
    # The setting's save writes the user's file even where none stood; its values are the same.
    if served.settings is not None:
        _put_back(served.config, served.settings)


def fixture_project(tmp_path_factory: pytest.TempPathFactory, name: str) -> Path:
    """Return the root of the project ``name``, ``solved``, ``shared`` or the pore, built once.

    Every worker shares one build under a lock; a server serves a copy of it. The build stands
    where it was made, so the store its run records name stays readable; a file beside it marks
    it whole.
    """
    if name in {SOLVED, SHARED}:
        key, inside = name, Path(SOLVED, "project")
    else:
        key, inside = f"{PORE}-{RESIDUES[0]}-{RESIDUES[1]}", Path("project")
    # ``shared`` grows out of a copy of ``solved``, so that one solve serves both.
    solved = fixture_project(tmp_path_factory, SOLVED) if name == SHARED else None
    shared = shared_directory(tmp_path_factory)
    built_at = shared / f"gui-{key}"
    whole = shared / f"gui-{key}.built"
    with FileLock(str(shared / f"gui-{key}.lock")):
        if not whole.is_file():
            shutil.rmtree(built_at, ignore_errors=True)
            if solved is not None:
                shutil.copytree(solved, built_at / inside)
                share(Project.open(built_at / inside))
            elif name == SOLVED:
                boot(SOLVED, built_at)
            else:
                pore().build(built_at / inside, RESIDUES)
            whole.touch()
    return built_at / inside


class Servers:
    """The worker's servers, started on first use and kept by state, fixture plugin and owner."""

    def __init__(self, tmp_path_factory: pytest.TempPathFactory) -> None:
        self._factory = tmp_path_factory
        self._running: dict[
            tuple[str, str | None, str | None], tuple[subprocess.Popen[str], Served]
        ] = {}
        self._sites: dict[str, Path] = {}

    def get(self, state: str, site: Site | None = None, own: str | None = None) -> Served:
        """Return the server of ``state`` with ``site``'s plugin, started on first use.

        ``own`` names a server for one file's tests alone, which no other file's test resets.
        """
        key = (state, None if site is None else site.name, own)
        if key not in self._running:
            self._running[key] = self._start(state, site)
        return self._running[key][1]

    @contextlib.contextmanager
    def private(self, state: str, site: Site | None = None) -> Iterator[Served]:
        """Start a server of ``state`` for one test; stop it on leaving."""
        process, served = self._start(state, site)
        try:
            yield served
        finally:
            _stop(process)

    def close(self) -> None:
        """Stop every server kept."""
        running, self._running = self._running, {}
        for process, _ in running.values():
            # `_stop` kills a server that outlives its wait, so the next is stopped too.
            with contextlib.suppress(subprocess.TimeoutExpired):
                _stop(process)

    def _site(self, site: Site) -> Path:
        if site.name not in self._sites:
            folder = self._factory.mktemp(f"site-{site.name}")
            site.write(folder)
            self._sites[site.name] = folder
        return self._sites[site.name]

    def _start(self, state: str, site: Site | None) -> tuple[subprocess.Popen[str], Served]:
        require_views()
        if state in {SOLVED, SHARED, PORE}:
            copy = self._factory.mktemp(f"project-{state}") / "project"
            shutil.copytree(fixture_project(self._factory, state), copy)
            given, entry = (
                ([str(copy)], CLI) if state == PORE else (["--project", str(copy)], MODULE)
            )
        elif state == ASKED:
            # Built where it is served: a budget's file is named by its project's path.
            given = ["--project", str(asked().build(self._factory.mktemp("project-asked") / "p"))]
            entry = MODULE
        elif state == ASSISTED:
            made_at = self._factory.mktemp("project-assisted") / "p"
            given, entry = ["--project", str(assisted().build(made_at))], MODULE
        elif state == EMPTY_PROJECT:
            made = Project.create(self._factory.mktemp(f"project-{state}") / "project", "empty")
            given, entry = [str(made.root)], CLI
        else:
            given, entry = ["--state", state], CLI
        sites = [] if site is None else [str(self._site(site))]
        paths = [*sites, *filter(None, [os.environ.get("PYTHONPATH")])]
        config = self._factory.mktemp(f"config-{state}")
        with pytest.MonkeyPatch.context() as patch:
            patch.setenv("PYTHONPATH", os.pathsep.join(paths))
            # A test's save to the library of the user goes to a folder of its own.
            patch.setenv("NANOPNP_LIBRARY", str(config / "library"))
            if state in {ASKED, ASSISTED}:
                patch.setenv("NANOPNP_CONFIG", str(config))
                planted = asked().plant_budget if state == ASKED else assisted().converse
                planted(given[1])
            process, found = _start(*given, entry=entry, config=config)
        try:
            return process, served_at(found.group(1), config)
        except BaseException:
            _stop(process)
            raise
