"""Spawned processes: work done once in one, and one ended with every process it started."""

from __future__ import annotations

import contextlib
import multiprocessing
import os
import queue as queue_module
import signal
import subprocess
import sys
import threading
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, ClassVar, NoReturn

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from collections.abc import Callable
    from multiprocessing.process import BaseProcess
    from multiprocessing.queues import Queue

__all__ = ["OneShotProcess", "end_own_tree", "end_tree", "own_group"]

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
            try:
                os.killpg(pid, signal.SIGTERM)
            except ProcessLookupError:
                # Still importing, it leads no group yet and has started nothing: ended alone.
                process.terminate()
            except PermissionError:
                pass
        process.join(wait_s)
    if sys.platform != "win32" and pid is not None:
        # What the child started stays in the group once the child has gone: killed whole.
        with contextlib.suppress(ProcessLookupError, PermissionError):
            os.killpg(pid, signal.SIGKILL)
    if process.is_alive():
        process.kill()
        process.join(wait_s)


@dataclass
class OneShotProcess[Request, Event](ABC):
    """One request answered in a spawned child: start it, drain what it posted, stop it."""

    request: Request
    _process: BaseProcess | None = field(default=None, repr=False)
    _events: Queue[Event] | None = field(default=None, repr=False)
    # The child always ends by posting its answer or its failure, after its steps, so an exit
    # before either was drained means it died unanswered.
    answered: bool = field(default=False, repr=False)

    steps: ClassVar[tuple[type, ...]] = ()
    """The events that say how far the child is, and answer nothing."""

    @abstractmethod
    def _child(self) -> tuple[Callable[[Request, Queue[Event]], None], str]:
        """Return the function that the child runs, and the name it runs under."""

    def start(self) -> None:
        """Spawn the child.

        Raises
        ------
        RuntimeError
            If this process has already been started.
        """
        if self._process is not None:
            raise RuntimeError(
                f"This {type(self).__name__} has already been started. Construct another one "
                "rather than restarting it, which drains its first events into the second."
            )
        context = multiprocessing.get_context("spawn")
        self._events = context.Queue()
        work, name = self._child()
        self._process = context.Process(
            target=work, args=(self.request, self._events), name=name, daemon=True
        )
        self._process.start()

    def drain(self) -> tuple[Event, ...]:
        """Return every event posted since the last call, oldest first."""
        if self._events is None:
            return ()
        found: list[Event] = []
        while True:
            try:
                found.append(self._events.get_nowait())
            except queue_module.Empty:
                self.answered = self.answered or any(
                    not isinstance(event, self.steps) for event in found
                )
                return tuple(found)

    @property
    def running(self) -> bool:
        """Whether the child is alive."""
        return self._process is not None and self._process.is_alive()

    def terminate(self, timeout: float = 1.0) -> None:
        """Stop the child and wait for it to go, killing it after ``timeout`` seconds.

        A superseded child must stop before a new one writes the files that both do.
        """
        if self._process is None:
            return
        if self._process.is_alive():
            self._process.terminate()
        self._process.join(timeout)
        if self._process.is_alive():
            self._process.kill()
            self._process.join(timeout)

    def join(self, timeout: float | None = None) -> None:
        """Wait for the child to exit."""
        if self._process is not None:
            self._process.join(timeout)
