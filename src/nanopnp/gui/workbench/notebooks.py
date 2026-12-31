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
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import quote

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

_LAUNCHER = "nanopnp.gui.workbench.notebook_launcher"

_SEE_WHY = "Run `marimo edit` in a terminal to see why."

MARIMO_MISSING = (
    "Open in Marimo needs the notebook extra, but marimo is not installed. Install the extras "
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


@dataclass
class _Server:
    # One project's server: starting until it stands, or is refused.
    process: subprocess.Popen[bytes] | None = None
    port: int = 0
    token: str = ""
    stands: bool = False
    refused: str = ""
    left: bool = False  # ended by the workbench, so that its start goes no further
    thread: threading.Thread | None = field(default=None, repr=False)

    def ended(self) -> bool:
        return self.process is not None and self.process.poll() is not None


class Notebooks:
    """The workbench's notebook servers, one per project folder, each ended with the workbench.

    A server is ``marimo edit`` over the project's ``notebooks/`` folder: on the loopback, on a
    free port, with a token of its own that its command line never holds, no browser and no
    update check. Its page is Marimo's own, opened in a tab of its own. It runs under a launcher,
    which ends it where the workbench is killed.
    """

    def __init__(self) -> None:
        # Held to read and set a project's server, never across a start.
        self._lock = threading.Lock()
        self._servers: dict[Path, _Server] = {}

    def start(self, root: Path, done: Callable[[], None]) -> None:
        """Start the server of the project at ``root`` where none stands or starts; do not wait.

        A thread starts it, and calls ``done`` once :meth:`address` gives its address or why it
        did not start. An earlier refusal is dropped, and a server that has ended is started again.

        Raises
        ------
        MissingExtraError
            Marimo is not installed.
        """
        require_marimo()
        with self._lock:
            held = self._servers.get(root)
            if held is not None and not held.refused and not held.ended():
                return
            server = self._servers[root] = _Server()
            earlier = None if held is None else held.process
            server.thread = threading.Thread(
                target=self._started,
                args=(root, server, earlier, done),
                name="notebook server",
                daemon=True,
            )
            server.thread.start()

    def address(self, root: Path, name: str) -> tuple[str | None, str | None]:
        """Return the address of a notebook with its token, and why its server did not start.

        ``name`` is a notebook of the project at ``root``. Both are None while the server starts.
        """
        with self._lock:
            server = self._servers.get(root)
            if server is None:
                return None, None
            if server.refused:
                return None, server.refused
            if not server.stands:
                return None, None
            if server.ended():
                return None, f"Marimo has ended. {_SEE_WHY}"
            query = f"file={quote(name)}&access_token={server.token}"
            return f"http://{HOST}:{server.port}/?{query}", None

    def forget(self, root: Path) -> None:
        """End the notebook server of the project at ``root``, where one runs or starts."""
        with self._lock:
            server = self._servers.pop(root, None)
        if server is not None:
            self._leave([server])

    def stop(self) -> None:
        """End every notebook server and what it started, each within :data:`STOP_S`."""
        with self._lock:
            servers, self._servers = list(self._servers.values()), {}
        self._leave(servers)

    def _leave(self, servers: list[_Server]) -> None:
        with self._lock:
            for server in servers:
                server.left = True
        for server in servers:
            if server.process is not None:
                _end(server.process)
            if server.thread is not None:
                # A start that had no process yet ends the one that it makes.
                server.thread.join(STOP_S)

    def _started(
        self,
        root: Path,
        server: _Server,
        earlier: subprocess.Popen[bytes] | None,
        done: Callable[[], None],
    ) -> None:
        refused = ""
        try:
            if earlier is not None:
                _end(earlier)
            process, port, token = _start(root / NOTEBOOKS_FOLDER)
            with self._lock:
                server.process, server.port, server.token = process, port, token
                left = server.left
            if left:
                _end(process)
                return
            refused = self._waited(server, process)
        except Exception as error:
            logger.exception("The notebook server of %s did not start.", root)
            refused = f"Marimo did not start: {error}. {_SEE_WHY}"
        with self._lock:
            if server.left:
                return
            server.stands, server.refused = not refused, refused
        done()

    @staticmethod
    def _waited(server: _Server, process: subprocess.Popen[bytes]) -> str:
        # Why the server did not come to answer, or nothing once it has.
        deadline = time.monotonic() + READY_S
        while time.monotonic() < deadline and not server.left:
            if process.poll() is not None:
                return f"Marimo ended before it answered. {_SEE_WHY}"
            if _healthy(server.port):
                return ""
            time.sleep(_POLL_S)
        _end(process)
        return f"Marimo did not start within {READY_S:.0f} s. {_SEE_WHY}"


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        probe.bind((HOST, 0))
        port: int = probe.getsockname()[1]
    return port


def _command(folder: Path, port: int) -> list[str]:
    return [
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
        # The token is read from the standard input, which the launcher writes, so that no other
        # user reads it in the process list.
        "--token-password-file",
        "-",
        "--skip-update-check",
        "--no-sandbox",
    ]


def _start(folder: Path) -> tuple[subprocess.Popen[bytes], int, str]:
    folder.mkdir(parents=True, exist_ok=True)
    port = _free_port()
    token = secrets.token_urlsafe(16)
    # Under a process that ends Marimo once its own standard input closes, as it does with the
    # workbench, however that ends.
    command = [sys.executable, "-P", "-m", _LAUNCHER, *_command(folder, port)]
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
    process.stdin.write(f"{token}\n".encode())
    process.stdin.flush()
    return process, port, token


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
    if process.poll() is None:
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
        # A notebook's kernel outlives its server, and both outlive a launcher that was killed
        # alone: what is left of the group is killed whole.
        with contextlib.suppress(ProcessLookupError, PermissionError):
            os.killpg(process.pid, signal.SIGKILL)
    if process.poll() is None:
        process.kill()
        process.wait(STOP_S)
    if process.stdin is not None:
        with contextlib.suppress(OSError):
            process.stdin.close()
    logger.debug("A notebook server ended: process %d", process.pid)
