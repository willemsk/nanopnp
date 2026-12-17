"""A plugin's job: its own work run in the project's queue, in a thread, that a user may cancel."""

from __future__ import annotations

import logging
import threading
from collections.abc import Callable
from typing import TYPE_CHECKING

from nanopnp.core.errors import InvalidValueError, NanopnpError
from nanopnp.gui.web.queue import LOCK, Cause, Entry, Queue, Status

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from pydantic import JsonValue

__all__ = ["Job", "queue_job"]

logger = logging.getLogger(__name__)


class Job:
    """What a job's work is handed: whether it was cancelled, and the means to say how it goes.

    Parameters
    ----------
    queue
        The project's queue the job's entry stands in.
    send
        Sends a stream message on one of the plugin's channels, from any thread.
    changed
        Names a topic the job changed, which every page listening on it reads again.
    """

    def __init__(
        self,
        queue: Queue,
        send: Callable[[str, JsonValue], None],
        changed: Callable[[str], None],
    ) -> None:
        self._queue = queue
        self._send = send
        self._changed = changed
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None
        self._outcome: tuple[Status, Cause | None, str] | None = None
        self.entry: Entry | None = None
        """The job's entry in the queue, once it is queued."""
        self.progress: tuple[int, int] | None = None
        """The steps done, of how many, as :meth:`steps` last said; None where it said none."""
        self.last = ""
        """The line the job said last, which the queue shows beside its entry."""

    @property
    def cancelled(self) -> bool:
        """Whether the user cancelled the job: its work returns at its next check."""
        return self._stop.is_set()

    def say(self, line: str) -> None:
        """Add a line about the job to the queue's log, which its entry shows too."""
        self.last = line
        self._queue.say(line, self.entry)

    def steps(self, done: int, of: int) -> None:
        """Say how far the job is: ``done`` steps of ``of``, which the queue's entry shows.

        Raises
        ------
        InvalidValueError
            Unless 0 ≤ done ≤ of and of > 0.
        """
        if not 0 <= done <= of or of <= 0:
            raise InvalidValueError(
                f"A job's steps are {done} of {of}; they are 0 ≤ done ≤ of, of > 0."
            )
        with LOCK:
            self.progress = (done, of)
            self._queue.moved += 1

    def changed(self, topic: str) -> None:
        """Name a topic the job changed, which every page listening on it reads again now."""
        self._changed(topic)

    def send(self, channel: str, data: JsonValue) -> None:
        """Send ``data`` on the plugin's ``channel``, ``<plugin>:<name>``, to every page."""
        self._send(channel, data)

    def _start(self, work: Callable[[Job], object], label: str) -> None:
        def run() -> None:
            try:
                work(self)
            except NanopnpError as error:
                self._outcome = ("failed", "refused", f"{label} was refused: {error}")
            except Exception as error:
                logger.exception("the job %s failed", label)
                self._outcome = ("failed", "fault", f"{label} failed: {error}")
            else:
                self._outcome = ("done", None, "")

        self._thread = threading.Thread(target=run, name=f"nanopnp job {label}", daemon=True)
        self._thread.start()

    def _poll(self) -> None:
        thread, entry = self._thread, self.entry
        if thread is None or thread.is_alive() or entry is None:
            return
        if self.cancelled:
            self._queue.set(entry, "failed", "dropped")
            self._queue.say(f"cancelled {entry.label}", entry)
            return
        status, cause, said = self._outcome or ("failed", "fault", f"{entry.label} ended")
        if said:
            self._queue.say(said, entry)
        self._queue.set(entry, status, cause or "fault")


def queue_job(
    queue: Queue,
    label: str,
    work: Callable[[Job], object],
    *,
    send: Callable[[str, JsonValue], None],
    changed: Callable[[str], None],
    item: str = "",
    tool: str = "",
) -> Entry:
    """Queue ``work`` as a job, started in a thread of its own once a slot is free.

    The job is done once ``work`` returns, blocked where it raises a
    :class:`~nanopnp.core.errors.NanopnpError`, failed where it raises anything else, and
    dropped once it was cancelled, whatever it then does. It is never queued again by *Retry*,
    and the history does not undo it, as it does not undo a build.
    """
    job = Job(queue, send, changed)
    # The pump starts no entry while the lock is held: the job knows its entry before it runs.
    with LOCK:
        entry = queue.add(
            label,
            start=lambda: job._start(work, label),
            poll=job._poll,
            cancel=job._stop.set,
        )
        entry.item, entry.tool, entry.job = item, tool, job
        job.entry = entry
    return entry
