"""The notebook servers of *Open in Marimo* and the write that starts one (VER-115 (k))."""

from __future__ import annotations

import http.client
import json
import shutil
import sys
import threading
from pathlib import Path
from urllib.parse import urlencode, urlsplit

import pytest

from nanopnp.api.project import Project
from nanopnp.core.stages import MissingExtraError
from nanopnp.gui.web.states import SOLVED
from nanopnp.gui.workbench import notebooks as module
from nanopnp.gui.workbench.interface import Context
from nanopnp.gui.workbench.notebooks import READY_S, STOP_S, Notebooks, marimo_installed
from nanopnp.gui.workbench.suites.analysis import NOTEBOOK_TOPIC, AnalysisSide
from nanopnp.io.project import NOTEBOOKS_FOLDER
from tests.gui.gui_server import _start, _stop, fixture_project, require_front_end, until
from tests.tier1.gui.test_gui_history import Bench

psutil = pytest.importorskip("psutil")
# Not imported here: on Windows Marimo's import sets an event loop that starts no process, and every
# browser test collected in the same process then fails.
pytestmark = pytest.mark.skipif(not marimo_installed(), reason="could not import 'marimo'")

PLANTED = "raise SystemExit('planted')\n"

NOTEBOOK = """import marimo

app = marimo.App()


@app.cell
def _():
    1
    return


if __name__ == "__main__":
    app.run()
"""


def _request(port: int, path: str, cookie: str = "") -> http.client.HTTPResponse:
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    try:
        connection.request("GET", path, headers={"Cookie": cookie} if cookie else {})
        answer = connection.getresponse()
        answer.read()
    finally:
        connection.close()
    return answer


# What stands in for Marimo: it reads its token to the end, as Marimo does, then serves once a file
# `go` stands beside its script, or ends once a file `end` does. Its child sleeps on. Not an
# HTTPServer, whose bind looks its host's name up: on a macOS runner that took over 30 s.
STAND_IN = """import http.server, pathlib, socketserver, subprocess, sys, time

token = sys.stdin.read()
here = pathlib.Path(__file__).parent
sleep = "import threading; threading.Event().wait(600)"
child = subprocess.Popen([sys.executable, "-c", sleep])
(here / f"started-{len(list(here.glob('started-*')))}").write_text(f"{token} {child.pid}")
while not (here / "go").exists():
    if (here / "end").exists():
        child.kill()
        raise SystemExit(1)
    time.sleep(0.02)  # noqa: TID251 - a poll that ends once either file stands


class Health(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()

    def log_message(self, *_):
        pass


socketserver.TCPServer(("127.0.0.1", int(sys.argv[1])), Health).serve_forever()
"""


@pytest.fixture
def stand_in(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    folder = tmp_path / "stand-in"
    folder.mkdir()
    script = folder / "marimo.py"
    script.write_text(STAND_IN, encoding="utf-8")
    monkeypatch.setattr(
        module, "_command", lambda _folder, port: [sys.executable, str(script), str(port)]
    )
    return folder


def _opened(notebooks: Notebooks, root: Path, name: str) -> str:
    # The address once the server stands, as the page reads it.
    done = threading.Event()
    notebooks.start(root, done.set)
    until(lambda: notebooks.address(root, name) != (None, None), "the server's start", READY_S)
    address, refused = notebooks.address(root, name)
    assert address is not None and refused is None
    return address


def _runs(process: psutil.Process) -> bool:
    # One ended and not yet reaped runs no more.
    try:
        return process.is_running() and process.status() != psutil.STATUS_ZOMBIE
    except psutil.NoSuchProcess:
        return False


def _refuses(port: int) -> bool:
    try:
        _request(port, "/health")
    except ConnectionRefusedError:
        return True
    except (ConnectionError, http.client.HTTPException):
        # A server that is ending cuts a connection it had taken: its port may not refuse yet.
        return False
    return False


def test_ver115_k_a_notebook_server_serves_by_its_token_alone_once_and_ends_at_its_stop(
    tmp_path: Path,
) -> None:
    root = tmp_path / "project"
    (root / NOTEBOOKS_FOLDER).mkdir(parents=True)
    (root / NOTEBOOKS_FOLDER / "a.py").write_text(NOTEBOOK, encoding="utf-8")
    # A module of a received project, named as one Marimo imports, ran before any notebook opened.
    (root / NOTEBOOKS_FOLDER / "click.py").write_text(PLANTED, encoding="utf-8")
    notebooks = Notebooks()
    try:
        address = _opened(notebooks, root, "a.py")
        # Started once for two calls: the same server, by its port, its token and its process.
        assert _opened(notebooks, root, "a.py") == address
        parts = urlsplit(address)
        assert parts.hostname == "127.0.0.1" and parts.port is not None
        port = parts.port
        token = dict(pair.split("=") for pair in parts.query.split("&"))["access_token"]
        # The command lines as read once: another worker's zombie or a process not ours to
        # read answers None there, where calling cmdline() on it would raise.
        processes = [
            p for p in psutil.process_iter(["cmdline"]) if str(port) in (p.info["cmdline"] or [])
        ]
        # One server, and on Windows two processes: a virtual environment's python.exe starts the
        # Python it stands for, with its own arguments.
        held = {process.pid for process in processes}
        assert len([process for process in processes if process.ppid() not in held]) == 1
        assert not any(token in part for process in processes for part in process.info["cmdline"])

        health = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
        health.request("GET", "/health")
        answer = health.getresponse()
        assert answer.status == 200 and json.loads(answer.read())["status"] == "healthy"
        health.close()

        # The token is taken as a cookie, with which the named file's page is served.
        given = _request(port, f"/?{parts.query}")
        assert given.status in (302, 303, 307)
        cookie = "; ".join(c.split(";")[0] for c in given.headers.get_all("Set-Cookie") or [])
        assert cookie
        assert _request(port, "/?file=a.py", cookie).status == 200
        # Without the token, the login.
        refused = _request(port, "/?file=a.py")
        assert refused.status in (302, 303, 307)
        assert "login" in (refused.getheader("Location") or "")
    finally:
        notebooks.stop()
    # The stop waits for the process it started: on Windows the Python under it may still be ending.
    until(
        lambda: not any(process.is_running() for process in processes),
        "the notebook server's processes ended",
        STOP_S,
    )
    assert _refuses(port)


@pytest.fixture(scope="module")
def solved(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return fixture_project(tmp_path_factory, SOLVED)


def test_ver115_k_a_second_write_is_answered_while_the_first_notebooks_server_starts(
    solved: Path, tmp_path: Path, stand_in: Path
) -> None:
    # The first write waited for Marimo, up to 30 s, and every other write waited behind it.
    root = tmp_path / "solved"
    shutil.copytree(solved, root)
    bench = Bench(root, SOLVED)
    analysis = AnalysisSide(bench.opened)

    def context() -> Context:
        return Context(project=bench.project)

    analysis.tree(context())
    first, second = [group.id for group in bench.project.results.read().plot_groups[:2]]
    file = f"{NOTEBOOKS_FOLDER}/{second}.py"
    try:
        for group in (first, second):
            answer = analysis.notebook(context(), str(root), group)
            assert answer == {"file": f"{NOTEBOOKS_FOLDER}/{group}.py"}
        until(lambda: (stand_in / "started-0").exists(), "the stand-in's start")
        waiting = {"address": None, "refused": None}
        assert analysis.notebook_address(context(), str(root), file) == waiting
        assert NOTEBOOK_TOPIC not in bench.opened.run_due()
        (stand_in / "go").touch()
        # The topic is named once the address stands, and the page then reads it.
        until(lambda: NOTEBOOK_TOPIC in bench.opened.run_due(), "the server's topic")
        found = analysis.notebook_address(context(), str(root), file)
        assert isinstance(found, dict) and found["refused"] is None
        parts = urlsplit(str(found["address"]))
        assert f"file={second}.py" in parts.query and parts.port is not None
        assert _request(parts.port, "/health").status == 200
        assert not (stand_in / "started-1").exists(), "one server for both"
    finally:
        bench.opened.notebooks.stop()


def test_ver115_k_a_server_that_does_not_start_says_why_until_the_next_write_tries_again(
    tmp_path: Path, stand_in: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root, notebooks, told = tmp_path / "project", Notebooks(), threading.Semaphore(0)

    def refused() -> str:
        notebooks.start(root, told.release)
        assert told.acquire(timeout=READY_S), "the start's end is told"
        address, why = notebooks.address(root, "a.py")
        assert address is None and why is not None
        return why

    try:
        (stand_in / "end").touch()
        assert refused().startswith("Marimo ended before it answered.")
        (stand_in / "end").unlink()
        with monkeypatch.context() as brief:
            brief.setattr(module, "READY_S", 0.3)
            assert refused().startswith("Marimo did not start within 0 s.")
        (stand_in / "go").touch()
        assert _opened(notebooks, root, "a.py")
        # One that ended since is said too, and started again.
        server = notebooks._servers[root]
        assert server.process is not None
        module._end(server.process)
        assert notebooks.address(root, "a.py")[1] == f"Marimo has ended. {module._SEE_WHY}"
        assert _opened(notebooks, root, "a.py")
        # A start that the workbench ends goes no further, and leaves no process.
        (stand_in / "go").unlink()
        other = tmp_path / "other"
        notebooks.start(other, told.release)
        starting = notebooks._servers[other]
        until(lambda: starting.process is not None, "the process of the start")
        notebooks.forget(other)
        assert starting.ended() and not told.acquire(blocking=False)
        assert notebooks.address(other, "a.py") == (None, None)
    finally:
        notebooks.stop()


def test_ver115_k_the_write_keeps_a_notebook_there_and_without_marimo_writes_nothing(
    solved: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = tmp_path / "solved"
    shutil.copytree(solved, root)
    bench = Bench(root, SOLVED)
    analysis = AnalysisSide(bench.opened)
    # The tree's read writes the defaults' plot groups.
    analysis.tree(Context(project=bench.project))
    groups = [group.id for group in bench.project.results.read().plot_groups]
    kept, written, refused = groups[0], groups[1], groups[2]
    folder = root / NOTEBOOKS_FOLDER
    folder.mkdir()
    mine = b"# the user's own notebook\r\n"
    (folder / f"{kept}.py").write_bytes(mine)
    try:
        answer = analysis.notebook(Context(project=bench.project), str(root), kept)
        assert answer == {"file": f"{NOTEBOOKS_FOLDER}/{kept}.py"}
        assert (folder / f"{kept}.py").read_bytes() == mine
        analysis.notebook(Context(project=bench.project), str(root), written)
        assert (folder / f"{written}.py").read_text(encoding="utf-8") == (
            bench.project.results.notebook(written)
        )
    finally:
        bench.opened.notebooks.stop()

    monkeypatch.setitem(sys.modules, "marimo", None)
    with pytest.raises(MissingExtraError, match="notebook extra"):
        analysis.notebook(Context(project=bench.project), str(root), refused)
    assert not (folder / f"{refused}.py").exists()


def test_ver115_k_the_launcher_ends_marimo_and_its_child_once_its_pipe_closes(
    tmp_path: Path, stand_in: Path
) -> None:
    # Marimo, in a session of its own with its input closed, outlived a workbench that was killed.
    process, _port, token = module._start(tmp_path / "notebooks")
    try:
        started = stand_in / "started-0"
        until(lambda: started.exists() and bool(started.read_text()), "the token read", READY_S)
        # Read to its end, while the launcher's own pipe stays open.
        given, child = started.read_text(encoding="utf-8").split()
        assert given == token and process.poll() is None
        marimo = psutil.Process(int(child)).parent()
        held = [psutil.Process(process.pid), marimo, psutil.Process(int(child))]
        assert process.pid != marimo.pid
        assert process.stdin is not None
        process.stdin.close()
        until(lambda: not any(map(_runs, held)), "all three ended", STOP_S)
        assert process.wait(STOP_S) is not None
    finally:
        module._end(process)


@pytest.mark.skipif(sys.platform == "win32", reason="a process that has gone names no tree there")
def test_ver115_k_a_server_whose_launcher_was_killed_alone_is_ended_all_the_same(
    tmp_path: Path, stand_in: Path
) -> None:
    # The end stopped at the launcher that had gone, so that Marimo and its kernels ran on.
    process, _port, _token = module._start(tmp_path / "notebooks")
    try:
        started = stand_in / "started-0"
        until(lambda: started.exists() and bool(started.read_text()), "the token read", READY_S)
        child = psutil.Process(int(started.read_text(encoding="utf-8").split()[1]))
        held = [child.parent(), child]
        process.kill()
        process.wait(STOP_S)
        assert all(map(_runs, held))
    finally:
        module._end(process)
    until(lambda: not any(map(_runs, held)), "both ended", STOP_S)


def test_ver115_k_the_launcher_ends_where_marimo_ends_first(tmp_path: Path, stand_in: Path) -> None:
    # The workbench asks the launcher whether its server still stands.
    process, _port, _token = module._start(tmp_path / "notebooks")
    try:
        started = stand_in / "started-0"
        until(lambda: started.exists() and bool(started.read_text()), "the token read", READY_S)
        (stand_in / "end").touch()
        until(lambda: process.poll() is not None, "the launcher ended with its server", STOP_S)
    finally:
        module._end(process)


@pytest.mark.parametrize("killed", [False, True], ids=["stopped", "killed"])
def test_ver115_k_a_served_workbench_ends_the_notebook_server_its_write_started(
    solved: Path, tmp_path: Path, killed: bool
) -> None:
    require_front_end()
    root = tmp_path / "solved"
    shutil.copytree(solved, root)
    process, found = _start("--project", str(root), config=tmp_path / "config")
    try:
        served = urlsplit(found.group(1))
        assert served.port is not None
        port = served.port
        host = http.client.HTTPConnection("127.0.0.1", port, timeout=60)
        host.request("GET", f"/?{served.query}")
        cookie = (host.getresponse().getheader("Set-Cookie") or "").split(";")[0]
        host.close()
        writing = http.client.HTTPConnection("127.0.0.1", port, timeout=60)
        writing.request("GET", "/api/read/analysis/tree", headers={"Cookie": cookie})
        writing.getresponse().read()
        group = Project.open(root).results.read().plot_groups[0].id
        writing.request(
            "POST",
            "/api/write/analysis/notebook",
            body=json.dumps({"root": str(root), "group": group}),
            headers={"Cookie": cookie, "Content-Type": "application/json"},
        )
        answer = writing.getresponse()
        body = json.loads(answer.read())
        writing.close()
        assert answer.status == 200, body
        file = body["value"]["file"]
        query = urlencode({"root": str(root), "file": file})

        def address() -> str | None:
            asking = http.client.HTTPConnection("127.0.0.1", port, timeout=60)
            path = f"/api/read/analysis/notebook_address?{query}"
            asking.request("GET", path, headers={"Cookie": cookie})
            found = json.loads(asking.getresponse().read())["value"]
            asking.close()
            assert found["refused"] is None
            return found["address"]

        until(lambda: address() is not None, "the notebook's address", READY_S)
        notebook = urlsplit(address() or "")
        assert notebook.port is not None
        assert _request(notebook.port, "/health").status == 200
        assert (root / file).is_file()
        if killed:
            # As a crash or a supervisor ends it: no clean-up of the workbench runs.
            process.kill()
            process.wait(STOP_S)
    finally:
        _stop(process)
    until(lambda: _refuses(notebook.port), "the notebook server ended with the workbench", 10)
