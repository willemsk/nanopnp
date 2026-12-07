"""The background server: it outlives its command, is found and not doubled, and stops whole."""

from __future__ import annotations

import json
import os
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

ENTRY = ["-c", "import sys; from nanopnp.cli import main; sys.exit(main(sys.argv[1:]))", "gui"]
COMMAND_WAIT_S = 150.0

# A server that never answers its health route within the command's wait, and ends on /api/stop.
SILENT = """
import http.server, os, threading, time

class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        time.sleep(60)

    def do_POST(self):
        self.send_response(200)
        self.end_headers()
        threading.Timer(0.2, os._exit, (0,)).start()

    def log_message(self, *arguments):
        pass

server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
print(server.server_address[1], flush=True)
server.serve_forever()
"""


def _run(config: Path, *arguments: str) -> subprocess.CompletedProcess[str]:
    environment = {**os.environ, "NANOPNP_CONFIG": str(config)}
    environment.pop(background.DETACHED_VARIABLE, None)
    return subprocess.run(
        [sys.executable, *ENTRY, "--no-browser", *arguments],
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
        return int(error.code)


@pytest.fixture(scope="module")
def detached(
    tmp_path_factory: pytest.TempPathFactory,
) -> Iterator[tuple[Path, str, dict[str, Any]]]:
    # Today's workbench: the server's lifetime is the same for either, and today's needs no built
    # front end, which the nightly legs on macOS and Windows do not build.
    config = tmp_path_factory.mktemp("config")
    started = _run(config, "--detach", "--classic")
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


def test_stop_ends_the_detached_server_removes_its_record_and_leaves_no_process(
    detached: tuple[Path, str, dict[str, Any]],
) -> None:
    config, _, record = detached
    stopped = _run(config, "--stop")
    assert stopped.returncode == 0, stopped.stdout + stopped.stderr
    assert stopped.stdout.startswith("stopped the background server"), stopped.stdout
    assert not (config / background.RECORD_FILENAME).exists()
    assert not background.process_alive(int(record["pid"]))
    assert _run(config, "--stop").stdout.strip() == "no background server runs"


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
        for arguments in ((), ("--classic", "--state", "empty")):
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


def test_a_record_whose_process_id_another_process_took_is_dropped_and_that_process_spared(
    tmp_path: Path,
) -> None:
    other = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(120)"])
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
        other.kill()
        other.wait()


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
