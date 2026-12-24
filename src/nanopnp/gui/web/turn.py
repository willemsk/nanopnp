"""One served call at a time works in Python, since several at once slow each other down."""

from __future__ import annotations

import threading
import time
from collections.abc import Iterator
from contextlib import contextmanager

__all__ = ["TURN", "WAIT_S", "Turn"]

WAIT_S = 2.0
"""How long a call waits for the one that works before it works beside it, in seconds."""


class Turn:
    """The turn to work, which one thread holds at a time and none waits for longer than a while.

    Threads that read many small files at once hand Python's interpreter lock to each other at
    each file, which takes longer than reading the file: seven reads of a large project took 7 s
    together and 2 s one after another.

    Parameters
    ----------
    wait_s
        The longest wait for the turn, after which a thread works without it.
    """

    def __init__(self, wait_s: float = WAIT_S) -> None:
        self._wait_s = wait_s
        self._free = threading.Condition()
        self._busy = False
        self._waiting = 0
        # When each call that works beside the turn began, by its own object.
        self._beside: dict[object, float] = {}
        self._mine = threading.local()

    @property
    def held(self) -> bool:
        """Whether this thread holds the turn."""
        return bool(getattr(self._mine, "held", False))

    @contextmanager
    def taken(self, *, last: bool = False) -> Iterator[None]:
        """Work in turn; a thread that holds it already goes on.

        Parameters
        ----------
        last
            Let every other call that waits go first, for what no one looks at first.
        """
        if self.held:
            yield
            return
        with self._free:
            if last:
                self._free.wait_for(self._idle, self._wait_s)
            else:
                self._waiting += 1
                try:
                    self._free.wait_for(lambda: not self._busy, self._wait_s)
                finally:
                    self._waiting -= 1
            if not self._busy:
                self._busy = self._mine.held = True
        try:
            yield
        finally:
            self.give()

    @contextmanager
    def beside(self) -> Iterator[None]:
        """Work without the turn and wait for no one, while long work makes way for this too.

        A call that reads a thousand small files hands the interpreter's lock over at each, and
        waits at each for work that runs beside it: 0.2 s of its own took 2.8 s. It is made way
        for no longer than the bound, since it may itself wait on another process.
        """
        call = object()
        with self._free:
            self._beside[call] = time.monotonic()
        try:
            yield
        finally:
            with self._free:
                del self._beside[call]
                self._free.notify_all()

    def give(self) -> None:
        """Give the turn up, before a long piece of work or a wait on another thread."""
        if self.held:
            self._mine.held = False
            with self._free:
                self._busy = False
                self._free.notify_all()

    def make_way(self) -> None:
        """Let the calls that work or wait now finish, where this thread works beside them."""
        if not self.held:
            with self._free:
                self._free.wait_for(self._quiet, self._wait_s)

    def _quiet(self) -> bool:
        since = time.monotonic() - self._wait_s
        return self._idle() and all(began <= since for began in self._beside.values())

    def _idle(self) -> bool:
        return not self._busy and self._waiting == 0


TURN = Turn()
"""The server's turn."""
