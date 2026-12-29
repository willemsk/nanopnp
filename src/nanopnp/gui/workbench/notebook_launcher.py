"""Runs a notebook server for as long as the workbench that started this process holds its pipe."""

from __future__ import annotations

import contextlib
import os
import signal
import subprocess
import sys
import threading
from typing import TYPE_CHECKING

from nanopnp.api.processes import end_own_tree

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from collections.abc import Sequence

__all__ = ["GRACE_S", "main"]

GRACE_S = 4.0
"""How long the server is given to end by itself once the workbench has gone, in seconds."""

_STDIN = 0


def main(command: Sequence[str]) -> None:
    """Run ``command`` until it ends or the standard input closes, then end all that it started.

    The standard input gives one line, the server's token, which ``command`` reads to the end of
    its own input. The input then stays open: the system closes it with the workbench, also where
    that is killed.
    """
    if sys.platform != "win32":
        if os.getpgrp() != os.getpid():
            # The end below reaches the whole group, so that it is this process's own.
            os.setpgid(0, 0)
        # A stop of the group asks the server to end, and this process ends after it. Not ignored,
        # since the server would inherit that.
        signal.signal(signal.SIGTERM, lambda *_: None)
    token = _line()
    if token is None:
        return
    server = subprocess.Popen(
        list(command),
        stdin=subprocess.PIPE,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    assert server.stdin is not None
    with contextlib.suppress(OSError):
        server.stdin.write(token)
        server.stdin.close()
    # Started after the server: on Windows a read that waits on a pipe holds up what copies it.
    threading.Thread(target=_end_with_input, args=(server,), daemon=True).start()
    server.wait()
    end_own_tree()


# Read past Python's buffer, whose lock a thread that waits on it would hold as the process ends.
def _line() -> bytes | None:
    read = b""
    while not read.endswith(b"\n"):
        each = _read(1)
        if not each:
            return None
        read += each
    return read[:-1]


def _read(size: int) -> bytes:
    try:
        return os.read(_STDIN, size)
    except OSError:  # Windows, where the pipe's other end was killed
        return b""


def _end_with_input(server: subprocess.Popen[bytes]) -> None:
    while _read(4096):
        pass
    if sys.platform != "win32":
        os.killpg(os.getpgrp(), signal.SIGTERM)
        with contextlib.suppress(subprocess.TimeoutExpired):
            server.wait(GRACE_S)
    end_own_tree()


if __name__ == "__main__":
    main(sys.argv[1:])
