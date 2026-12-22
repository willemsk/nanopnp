"""End a spawned process and every process it started, on every platform."""

from __future__ import annotations

import contextlib
import multiprocessing
import os
import signal
import subprocess
import sys
import threading
from typing import TYPE_CHECKING, NoReturn

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from multiprocessing.process import BaseProcess

__all__ = ["end_own_tree", "end_tree", "own_group"]

# Held by the thread that ends this process, and never released: on Windows a second taskkill of
# the same tree could end the first before it is done.
_ENDING = threading.Lock()


def own_group() -> None:
    """Put the calling child in a process group of its own, ended whole once its parent has gone.

    Called first in a spawned child, so that :func:`end_tree` ends it with what it starts. Out of
    its parent's group, the child no longer shares a signal that ends the parent, such as its
    terminal's hangup, so a thread ends the child's group once the parent has gone, however it went.
    Windows has no process groups to join: ``taskkill /T`` follows the processes' parents instead.
    """
    if sys.platform != "win32":
        os.setsid()
    parent = multiprocessing.parent_process()
    if parent is not None:
        threading.Thread(
            target=_end_with, args=(parent,), name="nanopnp-parent-watch", daemon=True
        ).start()


def _end_with(parent: BaseProcess) -> None:
    # The parent's sentinel is ready once the parent has gone, whatever ended it.
    parent.join()
    end_own_tree()


def end_own_tree() -> NoReturn:
    """End the calling process at once, with every process it started.

    For a child that called :func:`own_group`. It must not simply exit where it may have started
    processes: on Windows they are found through their parent, and outlive one that has gone.
    """
    _ENDING.acquire()
    try:
        if sys.platform == "win32":
            subprocess.run(
                ["taskkill", "/PID", str(os.getpid()), "/T", "/F"], check=False, capture_output=True
            )
        else:
            # The group is this child's own: own_group made it its leader.
            os.killpg(os.getpgrp(), signal.SIGKILL)
    finally:
        os._exit(1)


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
