"""End a spawned process and every process it started, on every platform."""

from __future__ import annotations

import contextlib
import os
import signal
import subprocess
import sys
from typing import TYPE_CHECKING

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from multiprocessing.process import BaseProcess

__all__ = ["end_tree", "own_group"]


def own_group() -> None:
    """Put the calling process in a process group of its own, so :func:`end_tree` ends it whole.

    Called first in a spawned child. Windows has no process groups to join: ``taskkill /T`` follows
    the processes' parents instead.
    """
    if sys.platform != "win32":
        os.setsid()


def end_tree(process: BaseProcess, wait_s: float) -> None:
    """End ``process`` and what it started, waiting up to ``wait_s`` after each signal.

    On POSIX it is asked first, then killed; on Windows ``taskkill /F`` ends it at once.

    A child that called :func:`own_group` is ended with its whole group, a process its own started
    included, even once the child itself has gone.
    """
    pid = process.pid
    if pid is not None and process.is_alive():
        if sys.platform == "win32":
            # Neither terminate() nor kill() reaches a child on Windows; taskkill ends the tree.
            subprocess.run(
                ["taskkill", "/PID", str(pid), "/T", "/F"], check=False, capture_output=True
            )
        else:
            with contextlib.suppress(ProcessLookupError, PermissionError):
                os.killpg(pid, signal.SIGTERM)
        process.join(wait_s)
    if sys.platform != "win32" and pid is not None:
        # What the child started stays in the group once the child has gone: killed whole.
        with contextlib.suppress(ProcessLookupError, PermissionError):
            os.killpg(pid, signal.SIGKILL)
    if process.is_alive():
        process.kill()
        process.join(wait_s)
