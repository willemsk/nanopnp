"""The background server: started apart from its terminal, found by its record, stopped by it."""

from __future__ import annotations

import contextlib
import ctypes
import json
import os
import signal
import subprocess
import sys
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

from nanopnp.core.errors import EXIT_UNEXPECTED, NanopnpError
from nanopnp.core.paths import config_root

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import re
    from collections.abc import Callable, Sequence

__all__ = [
    "DETACHED_VARIABLE",
    "RECORD_FILENAME",
    "Running",
    "ServerStartError",
    "find",
    "forget",
    "log_path",
    "process_alive",
    "record_path",
    "remember",
    "start",
    "stop",
]

DETACHED_VARIABLE = "NANOPNP_GUI_DETACHED"
"""Set in the background server's environment: it writes its record and reads no input."""

RECORD_FILENAME = "gui-server.json"
"""The record of the running background server, in the configuration folder."""

LOG_FILENAME = "gui-server.log"
"""The background server's output, beside its record."""

START_WAIT_S = 120.0
"""How long ``--detach`` waits for the server's ready line: a fixture state is walked first."""

STOP_WAIT_S = 30.0
"""How long ``--stop`` waits for the server to stop its runs and end before it ends it."""

_ANSWER_WAIT_S = 3.0

# The command line's own entry, so that the server it starts resolves its project as it does.
_ENTRY = "import sys; from nanopnp.cli import main; sys.exit(main(sys.argv[1:]))"


class ServerStartError(NanopnpError):
    """The background server ended, or printed no ready line in time.

    Exit 1: the server's own failure, which no value of the command names. Its log's tail, in the
    message, is the diagnostic.
    """

    exit_code = EXIT_UNEXPECTED


@dataclass(frozen=True)
class Running:
    """A background server's record: where it answers, its launch token and its process."""

    url: str
    port: int
    token: str
    pid: int
    log: str


def record_path() -> Path:
    """Return the record's path, in the user's configuration folder."""
    return config_root() / RECORD_FILENAME


def log_path() -> Path:
    """Return the background server's log, beside its record."""
    return config_root() / LOG_FILENAME


def remember(url: str, port: int, token: str) -> None:
    """Write this process's record, readable by the user alone, as the server it runs binds."""
    path = record_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {"url": url, "port": port, "token": token, "pid": os.getpid(), "log": str(log_path())}
    written = path.with_name(f".{RECORD_FILENAME}.{os.getpid()}")
    descriptor = os.open(written, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
        json.dump(payload, handle)
    written.replace(path)


def forget(pid: int | None = None) -> None:
    """Remove the record; with ``pid``, only where it is that process's."""
    path = record_path()
    if pid is not None:
        found = _read(path)
        if found is None or found.pid != pid:
            return
    path.unlink(missing_ok=True)


def _read(path: Path) -> Running | None:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
        return Running(
            url=str(payload["url"]),
            port=int(payload["port"]),
            token=str(payload["token"]),
            pid=int(payload["pid"]),
            log=str(payload["log"]),
        )
    except (OSError, ValueError, KeyError, TypeError):
        return None


def _opener() -> urllib.request.OpenerDirector:
    # No proxy: one set in the environment would be asked for the loopback port.
    return urllib.request.build_opener(urllib.request.ProxyHandler({}))


def _answers(running: Running) -> bool:
    root = running.url.partition("/?")[0]
    try:
        with _opener().open(f"{root}/api/health?token={running.token}", timeout=_ANSWER_WAIT_S):
            return True
    except (OSError, urllib.error.URLError):
        return False


def find() -> Running | None:
    """Return the running background server, dropping a record whose server has ended.

    A record whose process lives but does not answer, a server too busy to, is kept, so that
    ``--stop`` can still reach it once it answers.
    """
    path = record_path()
    if not path.exists():
        return None
    running = _read(path)
    if running is not None and _answers(running):
        return running
    if running is None or not process_alive(running.pid):
        path.unlink(missing_ok=True)
    return None


def process_alive(pid: int) -> bool:
    """Whether the process ``pid`` runs: a zombie has ended."""
    if sys.platform == "win32":
        still_active = 259
        query_limited_information = 0x1000
        kernel = ctypes.windll.kernel32
        handle = kernel.OpenProcess(query_limited_information, False, pid)
        if not handle:
            return False
        try:
            code = ctypes.c_ulong()
            if not kernel.GetExitCodeProcess(handle, ctypes.byref(code)):
                return False
            return code.value == still_active
        finally:
            kernel.CloseHandle(handle)
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    status = Path(f"/proc/{pid}/stat")
    with contextlib.suppress(OSError):
        return status.read_text(encoding="utf-8").rpartition(")")[2].split()[0] != "Z"
    return True


def start(arguments: Sequence[str], ready: Callable[[str], re.Match[str] | None]) -> Running:
    """Start ``nanopnp gui <arguments>`` apart from this terminal, and return once it is ready.

    The server runs in a session of its own (a detached process on Windows), with no standard
    input and its output in :func:`log_path`, and writes its record once it has bound. ``ready``
    matches the ready line and returns the address as its first group.
    """
    log = log_path()
    log.parent.mkdir(parents=True, exist_ok=True)
    command = [sys.executable, "-c", _ENTRY, "gui", "--no-browser", *arguments]
    environment = {**os.environ, DETACHED_VARIABLE: "1"}
    # The ready line names the token, so the log is the user's alone, as the record is.
    descriptor = os.open(log, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    log.chmod(0o600)
    with os.fdopen(descriptor, "w", encoding="utf-8") as output:
        if sys.platform == "win32":
            flags = subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP
            child = subprocess.Popen(
                command,
                stdin=subprocess.DEVNULL,
                stdout=output,
                stderr=subprocess.STDOUT,
                env=environment,
                creationflags=flags,
            )
        else:
            child = subprocess.Popen(
                command,
                stdin=subprocess.DEVNULL,
                stdout=output,
                stderr=subprocess.STDOUT,
                env=environment,
                start_new_session=True,
            )
    deadline = time.monotonic() + START_WAIT_S
    while time.monotonic() < deadline:
        for line in log.read_text(encoding="utf-8", errors="replace").splitlines():
            found = ready(line.strip())
            if found is not None:
                running = _read(record_path())
                if running is not None and running.url == found.group(1):
                    return running
        if child.poll() is not None:
            break
        time.sleep(0.1)
    if child.poll() is None:
        child.kill()
        child.wait()
    tail = "\n".join(log.read_text(encoding="utf-8", errors="replace").splitlines()[-20:])
    raise ServerStartError(
        f"The background server printed no ready line within {START_WAIT_S:.0f} s "
        f"(exit status {child.poll()}). Its log, {log}, ends with these lines.\n{tail}"
    )


def stop(running: Running) -> bool:
    """Ask the server to stop as an interrupt does, wait for it, and end it if it does not.

    Returns whether it stopped of itself.
    """
    root = running.url.partition("/?")[0]
    request = urllib.request.Request(f"{root}/api/stop?token={running.token}", method="POST")
    with contextlib.suppress(OSError, urllib.error.URLError):
        _opener().open(request, timeout=_ANSWER_WAIT_S).close()
    deadline = time.monotonic() + STOP_WAIT_S
    while time.monotonic() < deadline:
        if not process_alive(running.pid):
            forget(running.pid)
            return True
        time.sleep(0.1)
    # The server did not end within the wait: the forcible end, which leaves its runs.
    with contextlib.suppress(OSError):
        os.kill(running.pid, signal.SIGKILL if sys.platform != "win32" else signal.SIGTERM)
    forget(running.pid)
    return False
