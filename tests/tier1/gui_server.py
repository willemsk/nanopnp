"""The workbench's server for the browser and server tests: started, read, stopped, and Chromium.

A test file that starts ``nanopnp gui`` or its server module imports the helpers from here. A
helper skips, or fails under ``NANOPNP_REQUIRE_BROWSER=1``, where its browser or the built front
end is missing.
"""

from __future__ import annotations

import contextlib
import http.client
import os
import queue
import re
import socket
import subprocess
import sys
import tempfile
import threading
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from nanopnp.gui.web import server
from nanopnp.gui.workbench.app import STATIC, built

if TYPE_CHECKING:
    from playwright.sync_api import Browser, Playwright

BROWSER_ARGS = ["--enable-unsafe-swiftshader", "--use-gl=angle", "--use-angle=swiftshader"]
READY_WAIT_S = 120
STOP_WITHIN_S = 10
TAIL_CHARACTERS = 4000

CLI = ["-c", "import sys; from nanopnp.cli import main; sys.exit(main(sys.argv[1:]))", "gui"]
MODULE = ["-m", "nanopnp.gui.web.server"]


def require_front_end() -> None:
    """Skip, or fail under ``NANOPNP_REQUIRE_BROWSER=1``, where the front end is not built."""
    if built():
        return
    message = f"the front end is not built ({STATIC / 'index.html'}): run `uv run just web`"
    if os.environ.get("NANOPNP_REQUIRE_BROWSER") == "1":
        pytest.fail(f"NANOPNP_REQUIRE_BROWSER=1 and {message}")
    pytest.skip(message)


# Returns (playwright, browser), or skips, or fails where the gate requires a browser.
def _launch() -> tuple[Playwright, Browser]:
    sync = pytest.importorskip("playwright.sync_api")
    required = os.environ.get("NANOPNP_REQUIRE_BROWSER") == "1"
    handle = sync.sync_playwright().start()
    try:
        path = os.environ.get("NANOPNP_CHROMIUM")
        browser = handle.chromium.launch(args=BROWSER_ARGS, executable_path=path or None)
    except Exception as error:
        handle.stop()
        if required:
            pytest.fail(f"NANOPNP_REQUIRE_BROWSER=1 and no browser launches: {error}")
        pytest.skip(f"no browser: {error}")
    return handle, browser


def _start(
    *arguments: str, entry: list[str] = MODULE, config: Path | None = None
) -> tuple[subprocess.Popen[str], re.Match[str]]:
    # The settings and the last project are the user's, so a test server keeps its own.
    environment = {**os.environ, **({} if config is None else {"NANOPNP_CONFIG": str(config)})}
    command = [sys.executable, *entry, "--no-browser", *arguments]
    process, line = _launched(command, environment)
    found = server.READY.match(line)
    if found is None:
        process.kill()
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
        process.kill()
        with contextlib.suppress(subprocess.TimeoutExpired):
            process.wait(STOP_WITHIN_S)
        errors.seek(0)
        tail = errors.read()[-TAIL_CHARACTERS:]
        ended = f"within {READY_WAIT_S} s" if line is None else "before the server ended"
        pytest.fail(f"no ready line {ended} from {command}: {tail}")


# Closes the server's input, waits for it to stop, and kills it whatever the wait raised.
def _stop(process: subprocess.Popen[str]) -> None:
    assert process.stdin is not None
    process.stdin.close()
    try:
        process.wait(STOP_WITHIN_S)
    finally:
        process.kill()


def _status(
    url: str, path: str, *, host: str | None = None, cookie: str | None = None
) -> tuple[int, str | None]:
    port = int(re.search(r":(\d+)/", url).group(1))  # type: ignore[union-attr]
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    headers = {"Host": host} if host else {}
    if cookie:
        headers["Cookie"] = cookie
    connection.request("GET", path, headers=headers)
    response = connection.getresponse()
    return response.status, response.getheader("Set-Cookie")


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
