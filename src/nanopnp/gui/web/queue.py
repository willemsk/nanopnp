"""The workbench's run queue and log, kept by the server for the bottom panel."""

from __future__ import annotations

import logging
import threading
import time
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING, Literal

from nanopnp.core.errors import EXIT_CASE, EXIT_GATE, InvalidValueError

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.gui.run_model import RunModel
    from nanopnp.gui.web.jobs import Job

__all__ = ["LOCK", "Cause", "Entry", "Line", "Queue", "Status", "cause_of"]

Status = Literal["waiting", "running", "done", "failed"]
Cause = Literal["refused", "fault", "dropped"]
"""Why a failed entry ended: a check refused it, it broke, or it was dropped or stopped."""

# Each word an entry's state is said in, with its glyph, as the frame's line counts them in order.
_GLYPH = {
    "waiting": "○",
    "running": "▶",
    "done": "✓",
    "blocked": "✕",
    "failed": "!",
    "stopped": "\u2013",
}

logger = logging.getLogger(__name__)

LOCK = threading.RLock()
"""Held by each change of a queue, and by each read of the builds it moves: the pump ticks on the
server's loop while writes add entries and poll builds in worker threads."""


def cause_of(exit_code: int) -> Cause:
    """Return why a walk ending with ``exit_code`` failed: a case or gate refused it, or a fault."""
    return "refused" if exit_code in (EXIT_CASE, EXIT_GATE) else "fault"


@dataclass(eq=False)
class Entry:
    """One build or run in the queue.

    Parameters
    ----------
    suite
        The suite whose model the entry builds, which the frame marks while it runs; empty for a
        study's run.
    study
        The study a run or a sweep's member runs; empty for a build.
    start
        Starts the entry's walk once a slot is free; None where nothing waits to start.
    poll
        Reads what the running walk has said, and moves the entry when it ends.
    cancel
        Asks the running walk to stop at its next check.
    run
        A study's run or a sweep's member: the events its convergence in the Runs tool draws.
    after
        The entries that end before this one starts, as a sweep's earlier waves.
    then
        Called once when the entry ends, however it ends: its walk done or failed, dropped
        before it started, or refused its start.
    cause
        Why a failed entry ended; None for any other.
    item
        The project item the entry builds or runs, ``<kind>/<name>``; empty where it names none.
    said
        When the log last said something about the entry, in seconds since the epoch; None where
        it never did.
    tool
        The tool, ``<plugin>:<noun>``, the entry's line opens under its item; empty where the line
        selects the item alone.
    queued
        When the entry was queued, in seconds since the epoch.
    counted
        Whether the entry is a study's own run, which Study's *Runs* lists and counts; False for
        a sweep's point, a rebuild and a build.
    point
        Whether the entry is a sweep's point, which Study's *Runs* lists under its sweep, by its
        label and uncounted.
    sweep
        The name of the sweep's folder a point is of; empty for any other entry.
    index
        The point's index in its sweep's plan; None for any other entry.
    again
        Queues the entry's work again from the files as they are now, as *Retry* does; None where
        the work cannot be queued again.
    cleared
        Whether *Clear finished* hid the ended entry from the queue's list; Study's *Runs* still
        lists it.
    job
        A plugin's job: the steps and the last line it said, which the queue shows; None for a
        build or a run.
    voided
        Asked once as a run ends as finished: whether it ends as stopped all the same, as one
        does that finished after an assistant's budget stopped it. None for one that never does.
    copied
        Whether this is a copy that :meth:`Queue.snapshot` gave, which the queue does not move.
    """

    number: int
    label: str
    status: Status = "waiting"
    suite: str = ""
    start: Callable[[], None] | None = field(default=None, repr=False)
    poll: Callable[[], None] | None = field(default=None, repr=False)
    cancel: Callable[[], None] | None = field(default=None, repr=False)
    run: RunModel | None = field(default=None, repr=False)
    after: tuple[Entry, ...] = field(default=(), repr=False)
    study: str = ""
    then: Callable[[], None] | None = field(default=None, repr=False)
    cause: Cause | None = None
    item: str = ""
    said: float | None = None
    tool: str = ""
    queued: float = field(default_factory=time.time)
    counted: bool = False
    point: bool = False
    sweep: str = ""
    index: int | None = None
    again: Callable[[], None] | None = field(default=None, repr=False)
    cleared: bool = False
    job: Job | None = field(default=None, repr=False)
    voided: Callable[[], bool] | None = field(default=None, repr=False)
    copied: bool = field(default=False, repr=False)

    def state(self) -> str:
        """Return the entry's state as its glyph and word."""
        return f"{_GLYPH[self.word]} {self.word}"

    def line(self) -> str:
        """Return the entry as a glyph, a word and its label, and a running run's stage."""
        progress = self.run.progress_line() if self.run is not None else ""
        shown = f"{self.state()}  {self.label}"
        return f"{shown} — {progress}" if progress else shown

    @property
    def ended(self) -> bool:
        """Whether the entry is done or failed."""
        return self.status in ("done", "failed")

    @property
    def word(self) -> str:
        """The entry's state in a word: one a check refused is *blocked*, one dropped *stopped*."""
        if self.status != "failed":
            return self.status
        return {"refused": "blocked", "dropped": "stopped"}.get(self.cause or "", "failed")


def _own(entry: Entry) -> None:
    # A copy moved would leave the queue's own entry as it was, and nothing would say so.
    if entry.copied:
        raise InvalidValueError(f"{entry.label} is a copy. Give the queue's own entry.")


@dataclass(frozen=True)
class Line:
    """One line of the log: when it was said, the entry it is about, if any, and its text."""

    time: float
    entry: int | None
    text: str


@dataclass
class Queue:
    """The builds and runs waiting, running and done, and the log lines they wrote.

    Parameters
    ----------
    limit
        How many entries run at once, the user's *Parallel solves*.
    moved
        Counts each change of an entry or the log, so a window redraws only after one.
    lines
        The log's lines as :meth:`say` kept them, each with its time and entry.
    """

    entries: list[Entry] = field(default_factory=list)
    log: list[str] = field(default_factory=list)
    limit: int = 1
    moved: int = 0
    lines: list[Line] = field(default_factory=list)

    def add(
        self,
        label: str,
        status: Status = "waiting",
        *,
        suite: str = "",
        start: Callable[[], None] | None = None,
        poll: Callable[[], None] | None = None,
        cancel: Callable[[], None] | None = None,
        run: RunModel | None = None,
        after: tuple[Entry, ...] = (),
    ) -> Entry:
        """Append an entry and say so in the log; one with ``start`` waits for :meth:`pump`."""
        with LOCK:
            entry = Entry(
                len(self.entries) + 1, label, status, suite, start, poll, cancel, run, after
            )
            self.entries.append(entry)
            self.say(f"queued {label}", entry)
            return entry

    def set(self, entry: Entry, status: Status, cause: Cause = "fault") -> None:
        """Move an entry to a status and say so in the log; one that ends calls its ``then``.

        ``cause`` says why a failed entry ended; it is kept for that status alone.
        """
        with LOCK:
            _own(entry)
            ended = entry.ended
            entry.status = status
            entry.cause = cause if status == "failed" else None
            self.say(f"{entry.word} {entry.label}", entry)
            if entry.ended and not ended and entry.then is not None:
                entry.then()

    def say(self, line: str, entry: Entry | None = None) -> None:
        """Add a line to the log, about ``entry`` where one is given."""
        with LOCK:
            now = time.time()
            self.log.append(line)
            self.lines.append(Line(now, None if entry is None else entry.number, line))
            if entry is not None:
                entry.said = now
            self.moved += 1

    def snapshot(self) -> tuple[Entry, ...]:
        """Return a copy of each entry, all as they stand at one moment.

        The queue moves in another thread than the one that answers a read. A read that asks an
        entry's state more than once, or looks on the disk for what an entry wrote, takes it from
        one snapshot, taken before it looks: what a run said to be done wrote is then there.

        A copy tells the state alone. The queue's own entry, of the same number, is the one that
        :meth:`set`, :meth:`drop` and :meth:`retry` move, and they refuse a copy.
        """
        with LOCK:
            return tuple(replace(entry, copied=True) for entry in self.entries)

    def running(self) -> int:
        """Return how many entries run now."""
        return sum(entry.status == "running" for entry in self.entries)

    def pump(self) -> tuple[Entry, ...]:
        """Start waiting entries, in order, while fewer than :attr:`limit` run.

        An entry whose earlier entries in ``after`` have not all ended keeps waiting; the
        entries after it may start. Return the entries started.
        """
        with LOCK:
            return self._pump()

    def _pump(self) -> tuple[Entry, ...]:
        started: list[Entry] = []
        free = self.limit - self.running()
        for entry in list(self.entries):
            if free <= 0:
                break
            if entry.status != "waiting" or entry.start is None:
                continue
            if not all(earlier.ended for earlier in entry.after):
                continue
            self.set(entry, "running")
            start, entry.start = entry.start, None
            try:
                start()
            except Exception as error:
                # A walk that cannot start, as a child the system refuses, ends its entry alone.
                # Named by its class: some errors carry no words, and the page sends the user here.
                kind = type(error).__name__
                logger.warning("%s did not start (%s): %s", entry.label, kind, error)
                self.set(entry, "failed")
                self.say(f"{entry.label} did not start ({kind}): {error}", entry)
                continue
            started.append(entry)
            free -= 1
        return tuple(started)

    def tick(self) -> None:
        """Read what each running entry has said, then start what the freed slots allow."""
        with LOCK:
            for entry in list(self.entries):
                if entry.status == "running" and entry.poll is not None:
                    entry.poll()
            self.pump()

    def drop(self, entry: Entry) -> None:
        """End a waiting entry unstarted, or ask a running one to stop."""
        with LOCK:
            _own(entry)
            if entry.status == "waiting":
                entry.start = None
                self.set(entry, "failed", "dropped")
            elif entry.status == "running" and entry.cancel is not None:
                entry.cancel()

    def stop(self) -> None:
        """Drop every waiting and running entry, as the server does when it stops."""
        with LOCK:
            for entry in list(self.entries):
                self.drop(entry)

    def clear_finished(self) -> None:
        """Hide every ended entry from the queue's list; the entries themselves are kept."""
        with LOCK:
            for entry in self.entries:
                if entry.ended:
                    entry.cleared = True
            self.moved += 1

    def retry(self, entry: Entry) -> None:
        """Queue a failed entry's work again, once, as a new entry, from the files as they are.

        Raises
        ------
        InvalidValueError
            If the entry has not failed, was queued again before, or its work cannot be queued
            again.
        """
        with LOCK:
            _own(entry)
            again = entry.again
            if entry.status != "failed" or again is None:
                raise InvalidValueError(
                    f"{entry.label} cannot be queued again. Only a failed build or run can be "
                    "queued again, and only once."
                )
            # Taken before the work is queued: a second press, or a press before the page reads
            # the queue again, queues nothing more.
            entry.again = None
        try:
            again()
        except BaseException:
            # Nothing was queued: the entry may be retried once its files are put right.
            with LOCK:
                entry.again = again
            raise

    def status_line(self, entries: Sequence[Entry] | None = None) -> str:
        """Return the one line the frame always shows, of the entries not cleared.

        ``entries`` is the snapshot to count, so that the line agrees with a list drawn from it;
        None takes one now.
        """
        found = self.snapshot() if entries is None else entries
        listed = [entry for entry in found if not entry.cleared]
        if not listed:
            return "Queue empty"
        words = [entry.word for entry in listed]
        shown = [f"{words.count(word)} {word}" for word in _GLYPH if word in words]
        return "Queue: " + ", ".join(shown)
