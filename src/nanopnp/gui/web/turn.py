"""One served call at a time works in Python, since several at once slow each other down."""

from __future__ import annotations

import math
import threading
import time
from collections.abc import Iterator
from contextlib import contextmanager

__all__ = ["GRACE_S", "TURN", "WAIT_S", "Turn"]

WAIT_S = 2.0
"""How long a call waits for the one that works before it works beside it, in seconds."""

GRACE_S = 0.05
"""How long a call that goes last waits for another to come before it takes the turn, in seconds."""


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
        # The calls among them that go first.
        self._first = 0
        # The calls that do not go last, counted as each comes.
        self._come = 0
        # When each call that works beside the turn began, by its own object.
        self._beside: dict[object, float] = {}
        self._mine = threading.local()

    @property
    def held(self) -> bool:
        """Whether this thread holds the turn."""
        return bool(getattr(self._mine, "held", False))

    @contextmanager
    def taken(
        self, *, first: bool = False, last: bool = False, waits: bool = True
    ) -> Iterator[None]:
        """Work in turn; a thread that holds it already goes on.

        Parameters
        ----------
        first
            Go before every other call that waits, for what answers a click.
        last
            Let every other call that waits, or comes within :data:`GRACE_S`, go first, for what
            no one looks at first.
        waits
            With false, go on at once, and :attr:`held` says whether the turn was free.
        """
        if self.held:
            yield
            return
        with self._free:
            if waits and last:
                come, until = self._come, time.monotonic() + self._wait_s
                self._free.wait_for(lambda: self._come > come, min(GRACE_S, self._wait_s))
                self._free.wait_for(self._idle, max(0.0, until - time.monotonic()))
            elif waits:
                self._waiting += 1
                self._first += first
                self._come += 1
                self._free.notify_all()
                try:
                    self._free.wait_for(
                        lambda: not self._busy and (first or self._first == 0), self._wait_s
                    )
                finally:
                    self._waiting -= 1
                    self._first -= first
            # A call that did not wait takes no turn from one that does.
            if not self._busy and (waits or self._waiting == 0):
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
        if getattr(self._mine, "call", None) is not None:
            yield
            return
        call = self._mine.call = object()
        with self._free:
            self._beside[call] = time.monotonic()
        try:
            yield
        finally:
            self._mine.call = None
            with self._free:
                del self._beside[call]
                self._free.notify_all()

    @contextmanager
    def apart(self) -> Iterator[None]:
        """Wait on another thread's work, which makes way for this one no more meanwhile.

        The turn is given up and not taken again. A call beside it is one again after the wait.
        """
        self.give()
        call: object | None = getattr(self._mine, "call", None)
        if call is None:
            yield
            return
        with self._free:
            # As one that began long ago, which nothing waits for.
            self._beside[call] = -math.inf
            self._free.notify_all()
        try:
            yield
        finally:
            with self._free:
                self._beside[call] = time.monotonic()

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
