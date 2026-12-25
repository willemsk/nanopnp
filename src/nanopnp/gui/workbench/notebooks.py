"""The notebook servers of *Open in Marimo*: one ``marimo edit`` per project, on the loopback."""

from __future__ import annotations

import contextlib
import http.client
import importlib.util
import logging
import os
import secrets
import signal
import socket
import subprocess
import sys
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import quote

from nanopnp.core.errors import InvalidValueError
from nanopnp.core.stages import MissingExtraError
from nanopnp.io.project import NOTEBOOKS_FOLDER

__all__ = [
    "HOST",
    "MARIMO_MISSING",
    "READY_S",
    "STOP_S",
    "Notebooks",
    "marimo_installed",
    "require_marimo",
]

logger = logging.getLogger(__name__)

HOST = "127.0.0.1"
"""The interface a notebook server listens on: the loopback alone."""

READY_S = 30.0
"""How long a notebook server started is given to answer ``/health``, in seconds."""

STOP_S = 5.0
"""How long a notebook server stopped is given to end before it is killed, in seconds."""

_POLL_S = 0.1


MARIMO_MISSING = (
    "Open in Marimo needs the notebook extra: marimo is not installed. Install the extras "
    "with `uv sync --all-extras`."
)
"""Why *Open in Marimo* is refused where Marimo is not installed."""


def marimo_installed() -> bool:
    """Return whether Marimo imports, without importing it."""
    return importlib.util.find_spec("marimo") is not None


def require_marimo() -> None:
    """Refuse where Marimo is not installed, naming the extra that brings it."""
    if not marimo_installed():
        raise MissingExtraError(MARIMO_MISSING, name="marimo")


@dataclass(frozen=True)
class _Served:
    process: subprocess.Popen[bytes]
    port: int
    token: str


class Notebooks:
    """The workbench's notebook servers, one per project folder, each ended with the workbench.

    A server is ``marimo edit`` over the project's ``notebooks/`` folder: on the loopback, on a
    free port, with a token of its own that its command line never holds, no browser and no
    update check. Its page is Marimo's own, opened in a tab of its own.
    """

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._served: dict[Path, _Served] = {}

    def address(self, root: Path, name: str) -> str:
        """Return the address of the notebook ``name`` of the project at ``root``, with its token.

        The project's server is started at the first call, and again where it has ended.

        Raises
        ------
        MissingExtraError
            Marimo is not installed.
        InvalidValueError
            The server did not answer within :data:`READY_S`.
        """
        require_marimo()
        with self._lock:
            served = self._served.get(root)
            if served is None or served.process.poll() is not None:
                served = _start(root / NOTEBOOKS_FOLDER)
                self._served[root] = served
        return f"http://{HOST}:{served.port}/?file={quote(name)}&access_token={served.token}"

    def forget(self, root: Path) -> None:
        """End the notebook server of the project at ``root``, where one runs."""
        with self._lock:
            served = self._served.pop(root, None)
        if served is not None:
            _end(served.process)

    def stop(self) -> None:
        """End every notebook server and what it started, each within :data:`STOP_S`."""
        with self._lock:
            served, self._served = list(self._served.values()), {}
        for each in served:
            _end(each.process)


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        probe.bind((HOST, 0))
        port: int = probe.getsockname()[1]
    return port


def _start(folder: Path) -> _Served:
    folder.mkdir(parents=True, exist_ok=True)
    port = _free_port()
    token = secrets.token_urlsafe(16)
    command = [
        sys.executable,
        # `-m` alone imports from the project's notebooks/ first.
        "-P",
        "-m",
        "marimo",
        "-q",
        "edit",
        str(folder),
        "--headless",
        "--host",
        HOST,
        "--port",
        str(port),
        # The token is read from the standard input, so that no other user reads it in the
        # process list.
        "--token-password-file",
        "-",
        "--skip-update-check",
        "--no-sandbox",
    ]
    # A group of its own, which the stop ends whole: Marimo runs each notebook in a child.
    if sys.platform == "win32":
        process = subprocess.Popen(
            command,
            cwd=folder,
            stdin=subprocess.PIPE,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=subprocess.CREATE_NEW_PROCESS_GROUP,
        )
    else:
        process = subprocess.Popen(
            command,
            cwd=folder,
            stdin=subprocess.PIPE,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
    assert process.stdin is not None
    process.stdin.write(token.encode())
    process.stdin.close()
    deadline = time.monotonic() + READY_S
    while time.monotonic() < deadline:
        if process.poll() is not None:
            break
        if _healthy(port):
            return _Served(process, port, token)
        time.sleep(_POLL_S)
    _end(process)
    raise InvalidValueError(
        f"Marimo did not start within {READY_S:.0f} s. Run `marimo edit` in a terminal to see why."
    )


def _healthy(port: int) -> bool:
    # Read straight from the loopback, never through a proxy the environment names.
    connection = http.client.HTTPConnection(HOST, port, timeout=2)
    try:
        connection.request("GET", "/health")
        return connection.getresponse().status == http.HTTPStatus.OK
    except (OSError, http.client.HTTPException):
        return False  # the last: another program on the port, which speaks no HTTP
    finally:
        connection.close()


def _end(process: subprocess.Popen[bytes]) -> None:
    if process.poll() is not None:
        return
    if sys.platform == "win32":
        # Neither terminate() nor kill() reaches a child on Windows; taskkill ends the tree.
        subprocess.run(
            ["taskkill", "/PID", str(process.pid), "/T", "/F"],
            check=False,
            capture_output=True,
        )
    else:
        with contextlib.suppress(ProcessLookupError):
            os.killpg(process.pid, signal.SIGTERM)
    with contextlib.suppress(subprocess.TimeoutExpired):
        process.wait(STOP_S)
    if sys.platform != "win32":
        # A notebook's kernel left in the group outlives its server: the group is killed whole.
        with contextlib.suppress(ProcessLookupError, PermissionError):
            os.killpg(process.pid, signal.SIGKILL)
    if process.poll() is None:
        process.kill()
        process.wait(STOP_S)
    logger.debug("A notebook server ended: process %d", process.pid)
