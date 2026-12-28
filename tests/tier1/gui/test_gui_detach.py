"""The background server: it outlives its command, is found and not doubled, and stops whole."""

from __future__ import annotations

import contextlib
import json
import os
import shutil
import signal
import socket
import subprocess
import sys
import threading
import urllib.error
import urllib.request
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

from nanopnp.gui.web import background, server
from nanopnp.gui.workbench import notebooks
from tests.gui.gui_server import require_front_end, until

ENTRY = ["-c", "import sys; from nanopnp.cli import main; sys.exit(main(sys.argv[1:]))", "gui"]
COMMAND_WAIT_S = 150.0

# A server that never answers its health route within the command's wait, and ends on /api/stop.
SILENT = """
import http.server, os, threading

STOPPED = threading.Event()

class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        STOPPED.wait(60)

    def do_POST(self):
        STOPPED.set()
        self.send_response(200)
        self.end_headers()
        threading.Timer(0.2, os._exit, (0,)).start()

    def log_message(self, *arguments):
        pass

server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
print(server.server_address[1], flush=True)
server.serve_forever()
"""

# A run the server starts before it serves: a SolverProcess, spawned and tracked as the queue's runs
# are, whose stage sleeps until it is cancelled. Its child's process id goes to the file named.
RUN = """
from pathlib import Path


def wait_until_cancelled(request, events, cancel):
    cancel.wait()


def start(told):
    from nanopnp.gui import solver
    from nanopnp.gui.web import server

    solver._worker = wait_until_cancelled
    process = solver.SolverProcess(solver.RunRequest(case="run.case.yaml"))
    process.start()
    server.track(process)
    Path(told).write_text(str(process._process.pid), encoding="utf-8")
"""

CHILD_END_WAIT_S = 10.0


def test_another_program_that_speaks_no_http_reads_as_no_server() -> None:
    """Its answer is no error of the connection, so `nanopnp gui` ended in a traceback."""
    listener = socket.create_server(("127.0.0.1", 0))
    port = listener.getsockname()[1]

    def serve() -> None:
        for _ in range(2):
            connection, _ = listener.accept()
            with connection:
                connection.recv(65536)
                connection.sendall(b"SSH-2.0-OpenSSH_9.6\r\n")

    thread = threading.Thread(target=serve, daemon=True)
    thread.start()
    try:
        url = f"http://127.0.0.1:{port}/?token=t"
        running = background.Running(pid=os.getpid(), port=port, token="t", url=url, log="")
        assert not background._answers(running)
        assert not notebooks._healthy(port)
    finally:
        listener.close()
        thread.join(timeout=10)


def _run(
    config: Path, *arguments: str, cwd: Path | None = None
) -> subprocess.CompletedProcess[str]:
    environment = {**os.environ, "NANOPNP_CONFIG": str(config)}
    environment.pop(background.DETACHED_VARIABLE, None)
    return subprocess.run(
        # -P, as the installed command, which imports nothing from the current folder.
        [sys.executable, "-P", *ENTRY, "--no-browser", *arguments],
        cwd=cwd,
        # A foreground server, which a refusal that failed would start, stops on its closed input.
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        env=environment,
        timeout=COMMAND_WAIT_S,
        check=False,
    )


def _ready(output: str) -> str:
    found = server.READY.match(output.splitlines()[0])
    assert found is not None, output
    return found.group(1)


def _health(url: str, host: str) -> int:
    root, _, token = url.partition("/?token=")
    request = urllib.request.Request(f"{root}/api/health?token={token}", headers={"Host": host})
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with opener.open(request, timeout=10) as answer:
            return int(answer.status)
    except urllib.error.HTTPError as error:
        with error:
            return int(error.code)


@pytest.fixture(scope="module")
def detached(
    tmp_path_factory: pytest.TempPathFactory,
) -> Iterator[tuple[Path, str, dict[str, Any]]]:
    require_front_end()
    config = tmp_path_factory.mktemp("config")
    # A module of a received project, named as one the server imports, ran in place of it.
    received = tmp_path_factory.mktemp("received")
    (received / "yaml.py").write_text("raise SystemExit('planted')\n", encoding="utf-8")
    started = _run(config, "--detach", cwd=received)
    assert started.returncode == 0, started.stdout + started.stderr
    record = json.loads((config / background.RECORD_FILENAME).read_text(encoding="utf-8"))
    yield config, started.stdout, record
    pid = int(record["pid"])
    if background.process_alive(pid):
        _run(config, "--stop")


def test_detached_server_returns_ready_and_its_record_names_its_address(
    detached: tuple[Path, str, dict[str, Any]],
) -> None:
    config, output, record = detached
    assert _ready(output) == record["url"]
    assert background.process_alive(int(record["pid"]))
    if sys.platform != "win32":
        mode = (config / background.RECORD_FILENAME).stat().st_mode & 0o777
        assert mode == 0o600, oct(mode)


def test_detached_server_answers_the_host_a_forwarded_port_presents(
    detached: tuple[Path, str, dict[str, Any]],
) -> None:
    _, _, record = detached
    url, port = str(record["url"]), record["port"]
    assert _health(url, f"127.0.0.1:{port}") == 200
    assert _health(url, f"localhost:{port}") == 200
    assert _health(url, f"evil.example:{port}") == 403


def test_a_second_command_opens_the_detached_server_and_starts_none(
    detached: tuple[Path, str, dict[str, Any]],
) -> None:
    config, _, record = detached
    again = _run(config)
    assert again.returncode == 0, again.stdout + again.stderr
    assert _ready(again.stdout) == record["url"]
    now = json.loads((config / background.RECORD_FILENAME).read_text(encoding="utf-8"))
    assert now["pid"] == record["pid"]


def _reap(pid: int) -> None:
    # The dropped Popen's own clean-up may reap it first.
    with contextlib.suppress(ChildProcessError):
        os.waitpid(pid, 0)


def _children(pid: int) -> set[int] | None:
    if sys.platform == "win32" or shutil.which("ps") is None:
        return None
    listed = subprocess.run(
        ["ps", "-A", "-o", "pid=", "-o", "ppid="], capture_output=True, text=True, check=True
    )
    pairs = (line.split() for line in listed.stdout.splitlines() if line.strip())
    return {int(child) for child, parent in pairs if int(parent) == pid}


# A detached server outlives the call that started it, which keeps no handle to reap it by.
@pytest.mark.filterwarnings("ignore:subprocess .* is still running:ResourceWarning")
def test_stop_ends_the_detached_server_and_its_runs_children_and_removes_its_record(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    require_front_end()
    config = tmp_path / "config"
    (tmp_path / "stub_run.py").write_text(RUN, encoding="utf-8")
    told = tmp_path / "run.pid"
    monkeypatch.setenv("NANOPNP_CONFIG", str(config))
    monkeypatch.setenv(
        "PYTHONPATH", os.pathsep.join(filter(None, (str(tmp_path), os.environ.get("PYTHONPATH"))))
    )
    monkeypatch.delenv(background.DETACHED_VARIABLE, raising=False)
    # The command line's own entry, which first starts the run in the server's process.
    monkeypatch.setattr(
        background, "_ENTRY", f"import stub_run; stub_run.start({str(told)!r}); {background._ENTRY}"
    )
    running = background.start(["--state", "empty"], server.READY.match)
    if sys.platform != "win32":
        # This worker is the server's parent, where the command line's would have exited: reaped
        # as it ends, so that it is not left a zombie, which the stop on macOS (no /proc) waits on.
        threading.Thread(target=_reap, args=(running.pid,), daemon=True).start()
    run = int(told.read_text(encoding="utf-8"))
    try:
        assert background.process_alive(run)
        children = _children(running.pid)
        if children is not None:
            assert run in children, children
        stopped = _run(config, "--stop")
        assert stopped.returncode == 0, stopped.stdout + stopped.stderr
        assert stopped.stdout.startswith("stopped the background server"), stopped.stdout
        assert not (config / background.RECORD_FILENAME).exists()
        assert not background.process_alive(running.pid)
        # An orphan is reaped by its new parent, a moment after the server ends.
        left = {run, *(children or ())}
        until(
            lambda: not any(background.process_alive(pid) for pid in left),
            f"the end of the server's children {sorted(left)} after the stop",
            CHILD_END_WAIT_S,
        )
        assert _run(config, "--stop").stdout.strip() == "no background server runs"
    finally:
        for pid in (running.pid, run):
            if background.process_alive(pid):
                os.kill(pid, signal.SIGKILL if sys.platform != "win32" else signal.SIGTERM)


def _write_record(config: Path, port: int, pid: int, started: str | None) -> Path:
    record = config / background.RECORD_FILENAME
    record.write_text(
        json.dumps(
            {
                "url": f"http://127.0.0.1:{port}/?token=silent",
                "port": port,
                "token": "silent",
                "pid": pid,
                "started": started,
                "log": str(config / "gui-server.log"),
            }
        ),
        encoding="utf-8",
    )
    return record


def _free_port() -> int:
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return int(probe.getsockname()[1])


def test_a_silent_background_server_is_refused_not_doubled_and_stop_still_ends_it(
    tmp_path: Path,
) -> None:
    silent = subprocess.Popen([sys.executable, "-c", SILENT], stdout=subprocess.PIPE, text=True)
    # Reaped as it ends, so that it is not left a zombie the stop would wait on.
    threading.Thread(target=silent.wait, daemon=True).start()
    try:
        assert silent.stdout is not None
        port = int(silent.stdout.readline())
        record = _write_record(tmp_path, port, silent.pid, background.process_started(silent.pid))
        written = record.read_bytes()
        for arguments in ((), ("--state", "empty")):
            refused = _run(tmp_path, *arguments)
            assert refused.returncode == 2, refused.stdout + refused.stderr
            assert f"http://127.0.0.1:{port}" in refused.stderr, refused.stderr
            assert "nanopnp gui --stop" in refused.stderr, refused.stderr
            assert "nanopnp-gui ready" not in refused.stdout, refused.stdout
            assert record.read_bytes() == written
        stopped = _run(tmp_path, "--stop")
        assert stopped.returncode == 0, stopped.stdout + stopped.stderr
        assert stopped.stdout.startswith("stopped the background server"), stopped.stdout
        assert silent.wait(10) == 0
        assert not record.exists()
    finally:
        silent.kill()
        silent.wait()
        assert silent.stdout is not None
        silent.stdout.close()


def test_a_record_whose_process_id_another_process_took_is_dropped_and_that_process_spared(
    tmp_path: Path,
) -> None:
    # A child that waits on its input, and ends once the test closes it.
    other = subprocess.Popen(
        [sys.executable, "-c", "import sys; sys.stdin.read()"], stdin=subprocess.PIPE
    )
    try:
        started = background.process_started(other.pid)
        assert started is not None
        record = _write_record(tmp_path, _free_port(), other.pid, f"{started}0")
        stopped = _run(tmp_path, "--stop")
        assert stopped.stdout.strip() == "no background server runs", stopped.stdout
        assert not record.exists()
        assert other.poll() is None
        assert background.process_alive(other.pid)
    finally:
        assert other.stdin is not None
        other.stdin.close()
        try:
            other.wait(CHILD_END_WAIT_S)
        finally:
            other.kill()
            other.wait()


def test_a_child_ended_and_not_reaped_reads_as_ended() -> None:
    # Until its parent waits on it, an ended child is a zombie, which `os.kill` still reaches.
    child = subprocess.Popen([sys.executable, "-c", "pass"])
    try:
        until(lambda: not background.process_alive(child.pid), "the child's end", CHILD_END_WAIT_S)
        assert child.poll() == 0
    finally:
        child.kill()
        child.wait()


def test_a_record_whose_server_is_gone_is_dropped(tmp_path: Path) -> None:
    # A process that has ended, and a port that nothing listens on.
    ended = subprocess.run(
        [sys.executable, "-c", "import os; print(os.getpid())"],
        capture_output=True,
        text=True,
        check=True,
    )
    pid = int(ended.stdout)
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
    record = tmp_path / background.RECORD_FILENAME
    record.write_text(
        json.dumps(
            {
                "url": f"http://127.0.0.1:{port}/?token=gone",
                "port": port,
                "token": "gone",
                "pid": pid,
                "log": str(tmp_path / "gui-server.log"),
            }
        ),
        encoding="utf-8",
    )
    stopped = _run(tmp_path, "--stop")
    assert stopped.stdout.strip() == "no background server runs", stopped.stdout + stopped.stderr
    assert not record.exists()
