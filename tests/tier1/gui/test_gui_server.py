"""VER-78: the workbench's server keeps its contract, and its vendored libraries are unmodified."""

from __future__ import annotations

import hashlib
import http.client
import json
import os
import re
import signal
import socket
import sys
import time
from pathlib import Path
from urllib.parse import urlsplit

import pytest

from nanopnp.gui.workbench import server
from tests import REPOSITORY
from tests.gui.gui_server import (
    CLI,
    STOP_WITHIN_S,
    _launched,
    _outside_address,
    _start,
    _status,
    boot_of,
    change_front_end,
    change_source,
    checkout_site,
    dev_site,
    ended,
    require_front_end,
    require_watch,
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
        own = cookie.split(";")[0]
        assert _status(url, "/api/health", cookie=own)[0] == 200
        # Every program of 127.0.0.1 shares its cookies: another's must not hide the workbench's.
        for other in ('prefs={"theme":"dark"}', "flag", "a/b=1", 'user="2|1:0|10:1|4:aa="'):
            assert _status(url, "/api/health", cookie=f"{other}; {own}")[0] == 200
            assert _status(url, "/api/health", cookie=other)[0] == 403
        assert _status(url, "/api/health?token=%C3%A9")[0] == 403
        assert process.stdin is not None
        started = time.monotonic()
        process.stdin.close()
        assert process.wait(STOP_WITHIN_S) == 0
        assert time.monotonic() - started < STOP_WITHIN_S
    finally:
        ended(process)
    terminated, _ = _start(config=tmp_path)
    try:
        terminated.send_signal(signal.SIGTERM)
        terminated.wait(STOP_WITHIN_S)
    finally:
        ended(terminated)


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
        ended(process)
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
        ended(process)


def test_ver78_the_reloading_server_prints_its_line_and_stops_with_its_input(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    require_front_end()
    # From the source tree it would watch, and build into, the checkout's own front end.
    monkeypatch.setenv("PYTHONPATH", str(dev_site(tmp_path / "site")))
    process, found = _start("--dev", "--port", "0", config=tmp_path / "config")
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
        ended(process)


def test_ver78_a_dev_server_reloads_on_any_workbench_module_and_names_its_new_boot(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A page tells a restart by the boot its stream names first; a reload that kept the boot, or
    # a change outside the server's own folders that did not reload, would leave a run looking
    # as if it still ran.
    require_front_end()
    site = dev_site(tmp_path / "site")
    monkeypatch.setenv("PYTHONPATH", str(site))
    process, found = _start("--dev", "--port", "0", config=tmp_path / "config")
    try:
        url = found.group(1)
        until(lambda: boot_of(url) is not None, "the reloading server's answer", ANSWER_WAIT_S)
        first = boot_of(url)
        parts = urlsplit(url)
        events = http.client.HTTPConnection("127.0.0.1", parts.port, timeout=ANSWER_WAIT_S)
        events.request("GET", f"/api/events?{parts.query}")
        stream = events.getresponse()
        heard = [stream.readline().strip() for _ in range(5)]
        events.close()
        change_source(site)
        until(
            lambda: boot_of(url) not in (None, first),
            "a new boot after a change to the workbench's source",
            ANSWER_WAIT_S,
        )
        assert heard[0].startswith(b":")
        boot = f'data: {{"boot": "{first}", "builds": 0}}'.encode()
        assert heard[2:4] == [b"event: boot", boot]
        assert process.stdin is not None
        process.stdin.close()
        assert process.wait(STOP_WITHIN_S) == 0
    finally:
        ended(process)


def test_ver78_k_dev_server_builds_again_the_plugin_a_change_reaches_and_names_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A page runs the files it loaded at its start: a rebuild it is not told of leaves it on the
    # old ones, and a rebuild of every part on each change makes the loop slow.
    require_watch()
    site = checkout_site(tmp_path / "site")
    static = site / "src" / "nanopnp" / "gui" / "workbench" / "static"
    others = [static / "index.html", static / "plugins" / "views" / "index.js"]
    before = [path.stat().st_mtime_ns for path in others]
    monkeypatch.setenv("PYTHONPATH", str(site / "src"))
    process, found = _start("--dev", "--port", "0", config=tmp_path / "config")
    try:
        parts = urlsplit(found.group(1))
        events = http.client.HTTPConnection("127.0.0.1", parts.port, timeout=ANSWER_WAIT_S)
        events.request("GET", f"/api/events?{parts.query}")
        stream = events.getresponse()
        heard = [stream.readline().strip()]
        while heard[-1] != b"event: boot":
            heard.append(stream.readline().strip())
        probe = change_front_end(site)
        # The stream's keep-alive comments come within any read's timeout: the wait has its own.
        deadline = time.monotonic() + ANSWER_WAIT_S
        while heard[-1] != b"event: built":
            assert time.monotonic() < deadline, heard
            heard.append(stream.readline().strip())
        data = stream.readline().strip()
        events.close()
        # A page whose stream was closed meanwhile hears the rebuild in the count its boot names.
        again = http.client.HTTPConnection("127.0.0.1", parts.port, timeout=ANSWER_WAIT_S)
        again.request("GET", f"/api/events?{parts.query}")
        reopened = again.getresponse()
        named = [reopened.readline().strip() for _ in range(4)]
        again.close()
        assert data == b'data: {"built": ["about"]}'
        assert named[2] == b"event: boot"
        assert json.loads(named[3].removeprefix(b"data:"))["builds"] == 1
        assert probe in (static / "plugins" / "about" / "index.js").read_text(encoding="utf-8")
        assert [path.stat().st_mtime_ns for path in others] == before
        assert process.stdin is not None
        process.stdin.close()
        assert process.wait(STOP_WITHIN_S) == 0
    finally:
        ended(process)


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


@pytest.mark.parametrize("library", ["molstar", "katex", "fonts"])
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
