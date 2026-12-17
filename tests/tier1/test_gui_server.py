"""VER-78: the workbench's server keeps its contract, and its vendored libraries are unmodified."""

from __future__ import annotations

import hashlib
import json
import os
import re
import signal
import socket
import sys
import time
from pathlib import Path

import pytest

from nanopnp.gui.web import server
from tests import REPOSITORY
from tests.gui.gui_server import (
    CLI,
    STOP_WITHIN_S,
    _launched,
    _outside_address,
    _start,
    _status,
    require_front_end,
    until,
)

ANSWER_WAIT_S = 30.0
IDLE_S = 10
"""The frame's idle window, which the server's stop must beat."""


def test_ver78_the_server_keeps_its_contract(tmp_path: Path) -> None:
    require_front_end()
    process, found = _start(config=tmp_path)
    url = found.group(1)
    token = url.split("token=")[1]
    port = int(re.search(r":(\d+)/", url).group(1))  # type: ignore[union-attr]
    try:
        address = _outside_address()
        if address is not None:
            with pytest.raises(OSError), socket.create_connection((address, port), timeout=3):
                pass
        assert _status(url, "/api/health")[0] == 403
        assert _status(url, f"/api/health?token={token}", host="evil.example")[0] == 403
        assert _status(url, "/api/health?token=wrong")[0] == 403
        status, cookie = _status(url, f"/api/health?token={token}")
        assert status == 200
        assert cookie is not None and "HttpOnly" in cookie and "SameSite=Strict" in cookie
        assert cookie.startswith(f"{server.COOKIE}_")
        assert _status(url, "/api/health", cookie=cookie.split(";")[0])[0] == 200
        assert _status(url, "/api/health?token=%C3%A9")[0] == 403
        assert process.stdin is not None
        started = time.monotonic()
        process.stdin.close()
        assert process.wait(STOP_WITHIN_S) == 0
        assert time.monotonic() - started < STOP_WITHIN_S
    finally:
        process.kill()
    terminated, _ = _start(config=tmp_path)
    try:
        terminated.send_signal(signal.SIGTERM)
        terminated.wait(STOP_WITHIN_S)
    finally:
        terminated.kill()


def test_ver102_g_the_server_says_ready_first_refuses_a_foreign_host_or_token_and_stops(
    tmp_path: Path,
) -> None:
    require_front_end()
    process, found = _start(entry=CLI, config=tmp_path)
    url = found.group(1)
    token = url.split("token=")[1]
    try:
        foreign = _status(url, f"/?token={token}", host="evil.example")[0]
        none = _status(url, "/api/health")[0]
        wrong = _status(url, "/api/health?token=wrong")[0]
        right = _status(url, f"/api/health?token={token}")[0]
        assert process.stdin is not None
        started = time.monotonic()
        process.stdin.close()
        code = process.wait(STOP_WITHIN_S)
        took = time.monotonic() - started
    finally:
        process.kill()
    assert found.string == f"nanopnp-gui ready {url}"
    assert (foreign, none, wrong, right) == (403, 403, 403, 200)
    assert code == 0
    assert took < IDLE_S


def test_ver78_the_command_line_entry_writes_its_ready_line_as_json(tmp_path: Path) -> None:
    require_front_end()
    # The settings and the last project are the user's, so a test server keeps its own.
    environment = {**os.environ, "NANOPNP_CONFIG": str(tmp_path)}
    process, line = _launched([sys.executable, *CLI, "--no-browser", "--json"], environment)
    try:
        assert process.stdin is not None
        record = json.loads(line)
        assert server.READY.match(f"nanopnp-gui ready {record['ready']}")
        process.stdin.close()
        assert process.wait(STOP_WITHIN_S) == 0
    finally:
        process.kill()


def test_ver78_the_reloading_server_prints_its_line_and_stops_with_its_input(
    tmp_path: Path,
) -> None:
    require_front_end()
    process, found = _start("--dev", "--port", "0", config=tmp_path)
    try:
        token = found.group(1).split("token=")[1]

        def answers() -> bool:
            try:
                return _status(found.group(1), f"/api/health?token={token}")[0] == 200
            except OSError:
                return False

        until(answers, "the reloading server's answer", ANSWER_WAIT_S)
        assert process.stdin is not None
        process.stdin.close()
        assert process.wait(STOP_WITHIN_S) == 0
    finally:
        process.kill()


def test_ver78_the_server_cancels_the_solves_it_started() -> None:
    class Solve:
        running = True
        cancelled = False

        def cancel(self) -> None:
            self.cancelled = True

    solve = Solve()
    server.track(solve)  # type: ignore[arg-type]
    server._stop_children()
    assert solve.cancelled


@pytest.mark.parametrize("library", ["molstar", "katex"])
def test_con09_the_vendored_libraries_are_unmodified(library: str) -> None:
    folder = REPOSITORY / "web" / "vendor" / library
    notice = (folder / "NOTICE.md").read_text(encoding="utf-8")
    shipped = [
        path
        for path in sorted(folder.rglob("*"))
        if path.is_file() and path.name != "NOTICE.md" and not path.name.startswith("LICENSE")
    ]
    assert shipped
    for path in shipped:
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        assert digest in notice, f"{path.name} differs from the build NOTICE.md names"
