"""The background server: started apart from its terminal, found by its record, stopped by it."""

from __future__ import annotations

import contextlib
import ctypes
import http.client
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
from typing import TYPE_CHECKING, Literal

from nanopnp.agent.chat.key import KEY_VARIABLE
from nanopnp.core.errors import EXIT_UNEXPECTED, NanopnpError
from nanopnp.core.paths import config_root

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import re
    from collections.abc import Callable, Sequence

    from pydantic import SecretStr

__all__ = [
    "DETACHED_VARIABLE",
    "RECORD_FILENAME",
    "Found",
    "Running",
    "ServerStartError",
    "Stopped",
    "find",
    "forget",
    "log_path",
    "process_alive",
    "process_started",
    "record_path",
    "remember",
    "same_process",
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
_STATE_WAIT_S = 5.0

# The command line's own entry, so that the server it starts resolves its project as it does.
_ENTRY = "import sys; from nanopnp.cli import main; sys.exit(main(sys.argv[1:]))"


class ServerStartError(NanopnpError):
    """The background server ended, or printed no ready line in time.

    Exit 1: the server's own failure, which no value of the command names. Its log's tail, in the
    message, is the diagnostic.
    """

    exit_code = EXIT_UNEXPECTED


Stopped = Literal["stopped", "ended", "left"]
"""How ``--stop`` left a server: stopped of itself, ended by force, or left as another's process."""


@dataclass(frozen=True)
class Running:
    """A background server's record: where it answers, its launch token and its process.

    ``started`` is the process's start time as :func:`process_started` reads it, which tells the
    server's process from another that took its id; None in a record that names none.
    """

    url: str
    port: int
    token: str
    pid: int
    log: str
    started: str | None = None


@dataclass(frozen=True)
class Found:
    """A record whose server runs: it answers, or its process lives, not shown to be another's."""

    running: Running
    answers: bool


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
    payload = {
        "url": url,
        "port": port,
        "token": token,
        "pid": os.getpid(),
        "started": process_started(os.getpid()),
        "log": str(log_path()),
    }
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
            started=None if payload.get("started") is None else str(payload["started"]),
        )
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return None


def _opener() -> urllib.request.OpenerDirector:
    # No proxy: one set in the environment would be asked for the loopback port.
    return urllib.request.build_opener(urllib.request.ProxyHandler({}))


def _answers(running: Running) -> bool:
    root = running.url.partition("/?")[0]
    try:
        with _opener().open(f"{root}/api/health?token={running.token}", timeout=_ANSWER_WAIT_S):
            return True
    except (OSError, urllib.error.URLError, http.client.HTTPException):
        return False  # the last: another program on the port, which speaks no HTTP


def find() -> Found | None:
    """Return the background server the record names, dropping a record whose server has ended.

    A record that does not answer is kept while its process lives and is not shown to be
    another's, a server too busy to answer, so that ``nanopnp gui`` refuses to start a second and
    ``--stop`` can end it. It is dropped where it does not read, its process has ended, or another
    process holds its id.
    """
    path = record_path()
    if not path.exists():
        return None
    running = _read(path)
    if running is not None and _answers(running):
        return Found(running, answers=True)
    if running is None:
        path.unlink(missing_ok=True)
        return None
    if same_process(running) is False:
        # By its process id, so that a record a server started meanwhile has written is kept.
        forget(running.pid)
        return None
    return Found(running, answers=False)


def same_process(running: Running) -> bool | None:
    """Whether the record's process still runs, told by its start time.

    False where it has ended or another process holds its id; None where it lives but its start
    time, or the record's, cannot be read, so that it cannot be told apart.
    """
    if not process_alive(running.pid):
        return False
    if running.started is None:
        return None
    now = process_started(running.pid)
    if now is None:
        # A process that ended after the first look has no start time to read.
        return None if process_alive(running.pid) else False
    return now == running.started


def process_started(pid: int) -> str | None:
    """Return the start time of the process ``pid`` as the system states it, or None.

    The clock ticks after boot of ``/proc/<pid>/stat``'s field 22 on Linux, the creation time
    of ``GetProcessTimes`` on Windows, and ``ps``'s ``lstart`` elsewhere. Only equality is read:
    one process gives the same value each time, and another that later takes its id does not.
    """
    if sys.platform == "win32":
        query_limited_information = 0x1000
        kernel = ctypes.windll.kernel32
        handle = kernel.OpenProcess(query_limited_information, False, pid)
        if not handle:
            return None
        try:
            # FILETIME: creation, exit, kernel and user time, in 100 ns since 1601.
            times = [ctypes.c_ulonglong() for _ in range(4)]
            if not kernel.GetProcessTimes(handle, *(ctypes.byref(each) for each in times)):
                return None
            return str(times[0].value)
        finally:
            kernel.CloseHandle(handle)
    with contextlib.suppress(OSError, IndexError):
        # Fields from the third follow the command's closing parenthesis; the 22nd is the start.
        # The command's name is any bytes, so it is decoded with replacement.
        stat = Path(f"/proc/{pid}/stat").read_text(encoding="utf-8", errors="replace")
        return stat.rpartition(")")[2].split()[19]
    # macOS has no /proc. `ps` rather than libproc's `proc_pidinfo` through ctypes: its output is
    # fixed by the C locale and UTC, where a struct's layout could not be checked off a Mac; a
    # second's resolution is enough, as an id comes back only after the system has used the rest.
    try:
        listed = subprocess.run(
            ["ps", "-o", "lstart=", "-p", str(pid)],
            capture_output=True,
            text=True,
            env={**os.environ, "LC_ALL": "C", "TZ": "UTC0"},
            timeout=_ANSWER_WAIT_S,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    return listed.stdout.strip() or None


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
        stat = status.read_text(encoding="utf-8", errors="replace")
        return stat.rpartition(")")[2].split()[0] != "Z"
    # macOS has no /proc, and `os.kill` reaches a zombie there: `ps` names its state, `Z` for one.
    try:
        listed = subprocess.run(
            ["ps", "-o", "stat=", "-p", str(pid)],
            capture_output=True,
            text=True,
            env={**os.environ, "LC_ALL": "C"},
            timeout=_STATE_WAIT_S,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return True
    state = listed.stdout.strip()
    if not state:
        # `ps` names no process that is gone; one that fails says why, and an unknown state, as
        # where it cannot run, reads as running, so that a live server's record is kept.
        return bool(listed.stderr.strip())
    return not state.startswith("Z")


def start(
    arguments: Sequence[str],
    ready: Callable[[str], re.Match[str] | None],
    key: SecretStr | None = None,
) -> Running:
    """Start ``nanopnp gui <arguments>`` apart from this terminal, and return once it is ready.

    The server runs in a session of its own (a detached process on Windows), with no standard
    input and its output in :func:`log_path`, and writes its record once it has bound. ``ready``
    matches the ready line and returns the address as its first group. ``key`` is the assistant's,
    which goes into the server's environment alone, and which the server takes out of it.
    """
    log = log_path()
    log.parent.mkdir(parents=True, exist_ok=True)
    # -P: `-c` alone imports from the current folder first, which may be a project received.
    command = [sys.executable, "-P", "-c", _ENTRY, "gui", "--no-browser", *arguments]
    environment = {**os.environ, DETACHED_VARIABLE: "1"}
    if key is not None:
        environment[KEY_VARIABLE] = key.get_secret_value()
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


def stop(running: Running) -> Stopped:
    """Ask the server to stop as an interrupt does, wait for it, and end it if it does not.

    Returns ``stopped`` where it stopped of itself and ``ended`` where it was ended. A process
    that its start time shows to be another's, or whose start time cannot be read and that
    neither took the stop nor answers the record's token, is never signalled: it is ``left``,
    running, and its record removed.
    """
    root = running.url.partition("/?")[0]
    request = urllib.request.Request(f"{root}/api/stop?token={running.token}", method="POST")
    took = False
    with contextlib.suppress(OSError, urllib.error.URLError, http.client.HTTPException):
        _opener().open(request, timeout=_ANSWER_WAIT_S).close()
        took = True
    deadline = time.monotonic() + STOP_WAIT_S
    while time.monotonic() < deadline:
        if same_process(running) is False:
            forget(running.pid)
            return "stopped"
        time.sleep(0.1)
    # Checked again at the kill, so that an id another process has taken since is not signalled.
    # Only the server holds the record's token, so where no start time compares, its answer does.
    identified = same_process(running)
    if identified is None:
        identified = took or _answers(running)
    if not identified:
        forget(running.pid)
        return "left"
    # The server did not end within the wait: the forcible end, which leaves its runs.
    with contextlib.suppress(OSError):
        os.kill(running.pid, signal.SIGKILL if sys.platform != "win32" else signal.SIGTERM)
    forget(running.pid)
    return "ended"
