"""Long work that goes on behind the calls that ask for it, one piece for each thing asked about."""

from __future__ import annotations

import threading
from collections.abc import Callable, Hashable
from contextlib import nullcontext
from dataclasses import dataclass, field

from nanopnp.core.errors import EXIT_UNEXPECTED, NanopnpError
from nanopnp.gui.web.turn import TURN

__all__ = ["Behind", "SupersededError"]


class SupersededError(NanopnpError):
    """The work was given up, since what it is made of changed or it was asked for anew.

    Exit 1: it never leaves the workbench, whose caller reads what changed and asks again.
    """

    exit_code = EXIT_UNEXPECTED


_OLD = object()
"""The stamp of a result that is to be made again, which no call asks for."""


@dataclass
class _Work[T]:
    basis: Hashable
    stamp: Hashable
    ended: threading.Event = field(default_factory=threading.Event)
    given_up: bool = False
    value: T | None = None
    error: Exception | None = None
    # What names the end to a caller that did not wait for it.
    told: Callable[[], None] | None = None


class Behind[T]:
    """Work made in a thread of its own, its last result kept for each thing asked about.

    A result is given only for the ``basis`` it was made of. Work of another basis is given up at
    its next step, and what it made by then is dropped.
    """

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._running: dict[Hashable, _Work[T]] = {}
        self._kept: dict[Hashable, _Work[T]] = {}

    def ask(
        self,
        key: Hashable,
        basis: Hashable,
        make: Callable[[Callable[[], None]], T],
        *,
        stamp: Hashable = None,
        wait_s: float | None = None,
        told: Callable[[], None] | None = None,
    ) -> T | None:
        """Return what ``make`` makes of ``basis``, or None where it is not known in time.

        Parameters
        ----------
        key
            What is asked about; one piece of work runs for it at a time.
        make
            Makes the result. It is handed a call to make before each of its steps, which lets
            the other calls of the workbench go first and ends work given up.
        stamp
            What the result may be behind on: one of another stamp stands until the next is made,
            and work of another stamp runs to its end first.
        wait_s
            The longest wait in seconds; None waits until the result is known.
        told
            Called once the work ends, where this call did not wait for it.

        Raises
        ------
        SupersededError
            The work was given up: read the basis again and ask again.
        """
        with self._lock:
            kept = self._kept.get(key)
            if kept is not None and kept.basis != basis:
                kept = None
            if kept is not None and kept.stamp == stamp:
                return _given(kept)
            work = self._running.get(key)
            if work is None or work.basis != basis:
                waits = None
                if work is not None:
                    # Who waits to be told hears of the newer work's end, not of the older's too.
                    work.given_up = True
                    waits, work.told = work.told, None
                work = self._running[key] = _Work(basis, stamp, told=waits)
                threading.Thread(
                    target=self._make, args=(key, work, make), name="nanopnp behind", daemon=True
                ).start()
        # A call that does not wait keeps its turn, and the work makes way for the rest of it. One
        # that waits is not made way for: each would wait for the other until the bound.
        with nullcontext() if wait_s == 0.0 else TURN.apart():
            known = work.ended.wait(wait_s)
        if not known:
            with self._lock:
                if not work.ended.is_set():
                    work.told = told or work.told
                    return None if kept is None else _given(kept)
        if work.given_up:
            raise SupersededError("What was asked for changed while it was worked out.")
        if work.stamp != stamp and wait_s is None:
            return self.ask(key, basis, make, stamp=stamp)
        if work.stamp != stamp:
            return self.ask(key, basis, make, stamp=stamp, wait_s=0.0, told=told)
        return _given(work)

    def renew(self, key: Hashable) -> None:
        """Have what is known of ``key`` made again when next asked for, and stand until it is."""
        with self._lock:
            kept = self._kept.get(key)
            if kept is not None:
                kept.stamp = _OLD

    def drop(self, key: Hashable) -> None:
        """Forget what is known of ``key`` and give up the work on it.

        No call that did not wait is told: the caller has each ask again itself.
        """
        with self._lock:
            self._kept.pop(key, None)
            work = self._running.pop(key, None)
            if work is not None:
                work.given_up = True
                work.told = None

    def _make(self, key: Hashable, work: _Work[T], make: Callable[[Callable[[], None]], T]) -> None:
        def step() -> None:
            TURN.make_way()
            if work.given_up:
                raise SupersededError("What was asked for changed while it was worked out.")

        try:
            work.value = make(step)
        except SupersededError:
            work.given_up = True
        except Exception as error:
            # The call that asks for it raises it, and says it as it says an error of its own.
            work.error = error
        with self._lock:
            if self._running.get(key) is work:
                del self._running[key]
                if not work.given_up:
                    self._kept[key] = work
            work.ended.set()
            told = work.told
        if told is not None:
            told()


def _given[T](work: _Work[T]) -> T | None:
    if work.error is not None:
        raise work.error
    return work.value
