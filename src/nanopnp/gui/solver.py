"""The bridge between the shell and a solve: one spawned process, plain data both ways."""

from __future__ import annotations

import logging
import multiprocessing
import queue as queue_module
import threading
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING, TypeAlias

from nanopnp.core.errors import EXIT_CANCELLED, EXIT_OK, EXIT_UNEXPECTED, Refusal, refusal_of
from nanopnp.gui.processes import end_tree, own_group

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from multiprocessing.process import BaseProcess
    from multiprocessing.queues import Queue
    from multiprocessing.synchronize import Event as EventType

    from nanopnp.api.session import Session

logger = logging.getLogger(__name__)

CANCEL_GRACE_S = 5.0
"""How long a cancelled child is given to reach its next check before it is ended, in seconds."""

STOP_S = 5.0
"""How long an ended child is given to exit after each signal, in seconds."""

__all__ = [
    "CANCEL_GRACE_S",
    "STOP_S",
    "Cancelled",
    "EventCancel",
    "Failed",
    "Finished",
    "Iteration",
    "Produced",
    "Progress",
    "QueueArtefact",
    "QueueProgress",
    "QueueSolve",
    "QueueStage",
    "RunEvent",
    "RunRequest",
    "Rung",
    "SolverProcess",
    "Stage",
    "Started",
    "failed",
    "failure_event",
]


@dataclass(frozen=True)
class RunRequest:
    """Everything the solver child needs, as strings it re-resolves for itself.

    Parameters
    ----------
    upto
        The last stage to walk, or ``None`` for the whole pipeline.
    write
        Whether the walk writes a run directory; a model built alone writes none.
    runs
        The folder run directories go to, ``runs/<name>/<key>``; the store's own by default.
    threads
        The linear-algebra thread count the child is pinned to before it loads a library.
    plan
        A sweep plan's file: the child runs member ``index`` of it into the plan's folder, in
        place of ``case``.
    rebuild
        A project's run directory whose solve was cleaned from the store: the child reproduces
        it into the project's store, in place of ``case``, and fails naming each scalar that
        moved.
    """

    case: str
    store: str | None = None
    upto: str | None = None
    write: bool = True
    runs: str | None = None
    threads: int = 1
    plan: str | None = None
    index: int | None = None
    rebuild: str | None = None


@dataclass(frozen=True)
class Started:
    """The child is up and about to read the case."""

    case: str
    store: str | None


@dataclass(frozen=True)
class Stage:
    """A pipeline stage is about to run."""

    name: str
    index: int
    total: int


@dataclass(frozen=True)
class Produced:
    """A stage's artefact is in the store, named by its schema and hash."""

    name: str
    schema: str
    hash: str
    cached: bool
    store: str


@dataclass(frozen=True)
class Rung:
    """A continuation rung is about to be solved.

    Parameters
    ----------
    reporting
        Whether the rung's solve reports Newton steps; a silent rung is not a failed one.
    """

    name: str
    stage: int
    index: int
    total: int
    reporting: bool
    tolerance: float


@dataclass(frozen=True)
class Iteration:
    """One accepted Newton step of the rung most recently announced."""

    iteration: int
    residual: float
    update: float
    damping: float
    trials: int
    forced: bool


@dataclass(frozen=True)
class Progress:
    """A completion fraction in [0, 1] and its caption, ending at 1."""

    fraction: float
    message: str


@dataclass(frozen=True)
class Finished:
    """The run completed and wrote its run directory."""

    directory: str
    exit_code: int = EXIT_OK


@dataclass(frozen=True)
class Failed:
    """The run raised: the refusal, its case paths and file, and the exit class it returns.

    Parameters
    ----------
    refusal
        What the exception carried, its exit code the §3.1 class: 3 the case, 4 a gate,
        5 convergence, 1 unclassified.
    """

    refusal: Refusal

    @property
    def exit_code(self) -> int:
        """Return the exit class the command line would return."""
        return self.refusal.exit_code

    @property
    def error(self) -> str:
        """Return the name of the exception's class."""
        return self.refusal.kind

    @property
    def message(self) -> str:
        """Return the whole words, the file they are about first."""
        return str(self.refusal)


def failed(kind: str, message: str, exit_code: int = EXIT_UNEXPECTED) -> Failed:
    """Return the :class:`Failed` event of a failure no exception carries."""
    return Failed(Refusal(kind, message, (), None, exit_code))


@dataclass(frozen=True)
class Cancelled:
    """The run stopped because the token was set, naming where it stopped."""

    where: str
    exit_code: int = EXIT_CANCELLED


RunEvent: TypeAlias = (
    Started | Stage | Produced | Rung | Iteration | Progress | Finished | Failed | Cancelled
)


@dataclass(frozen=True)
class QueueProgress:
    """A progress callback that posts onto a queue."""

    queue: Queue[RunEvent]

    def __call__(self, fraction: float, message: str) -> None:
        """Post a ``Progress`` event."""
        self.queue.put(Progress(fraction=float(fraction), message=str(message)))


@dataclass(frozen=True)
class QueueStage:
    """A stage callback that posts onto a queue."""

    queue: Queue[RunEvent]

    def __call__(self, name: str, index: int, total: int) -> None:
        """Post a ``Stage`` event."""
        self.queue.put(Stage(name=str(name), index=int(index), total=int(total)))


@dataclass(frozen=True)
class QueueArtefact:
    """An artefact callback that posts onto a queue."""

    queue: Queue[RunEvent]
    store: str

    def __call__(self, name: str, schema: str, hash: str, cached: bool) -> None:
        """Post a ``Produced`` event."""
        self.queue.put(
            Produced(
                name=str(name),
                schema=str(schema),
                hash=str(hash),
                cached=bool(cached),
                store=self.store,
            )
        )


@dataclass(frozen=True)
class QueueSolve:
    """A solve callback that posts onto a queue, with numbers kept as numbers."""

    queue: Queue[RunEvent]

    def rung(
        self, name: str, stage: int, index: int, total: int, reporting: bool, tolerance: float
    ) -> None:
        """Post one continuation rung."""
        self.queue.put(
            Rung(
                name=str(name),
                stage=int(stage),
                index=int(index),
                total=int(total),
                reporting=bool(reporting),
                tolerance=float(tolerance),
            )
        )

    def rung_solved(self, name: str, seconds: float, iterations: int) -> None:
        """Post nothing: the shell reads the rung's time from the manifest."""

    def step(
        self,
        iteration: int,
        residual: float,
        update: float,
        damping: float,
        trials: int,
        forced: bool,
    ) -> None:
        """Post one accepted Newton step."""
        self.queue.put(
            Iteration(
                iteration=int(iteration),
                residual=float(residual),
                update=float(update),
                damping=float(damping),
                trials=int(trials),
                forced=bool(forced),
            )
        )


class EventCancel:
    """A cancel token over a :class:`multiprocessing.Event`, for crossing processes."""

    def __init__(self, event: EventType) -> None:
        self._event = event

    def cancel(self) -> None:
        """Ask the running stage to stop at its next check."""
        self._event.set()

    def cancelled(self) -> bool:
        """Return whether the stage should raise ``Cancelled``."""
        return self._event.is_set()


def failure_event(error: BaseException) -> Failed:
    """Return the :class:`Failed` event that one exception produces."""
    return Failed(refusal_of(error))


def _worker(request: RunRequest, events: Queue[RunEvent], cancel: EventType) -> None:
    # A group of its own, so that a hard stop ends it whole, with what a stage of its starts.
    own_group()

    from nanopnp.sweep.run import pin_threads

    # First: the count reaches the linear-algebra libraries only before they load.
    pin_threads(request.threads)

    from nanopnp.api.case import Case
    from nanopnp.api.session import Session
    from nanopnp.core.stages import Cancelled as CancelledError
    from nanopnp.io.store import Store

    events.put(Started(case=request.case, store=request.store))
    try:
        # Resolved here rather than left to the Session, so the root every
        # ``Produced`` names is the one the walk wrote into.
        root = Path(request.store) if request.store is not None else None
        store = Store(root, runs=request.runs)
        if request.plan is not None:
            events.put(_member(request, Session(store), events, EventCancel(cancel)))
            return
        if request.rebuild is not None:
            events.put(_rebuilt(request, events, EventCancel(cancel)))
            return
        result = Session(store, write=request.write).run(
            Case.load(request.case),
            upto=request.upto,
            progress=QueueProgress(events),
            cancel=EventCancel(cancel),
            on_stage=QueueStage(events),
            on_solve=QueueSolve(events),
            on_artefact=QueueArtefact(events, str(store.root)),
        )
    except CancelledError as cancelled:
        events.put(Cancelled(where=str(cancelled)))
    except BaseException as error:
        # failure_event, not a copy: the Tier-1 test pinning the §3.1 codes calls it,
        # so the path that runs is the path tested.
        events.put(failure_event(error))
    else:
        events.put(Finished(directory=str(result.directory)))


def _rebuilt(request: RunRequest, events: Queue[RunEvent], cancel: EventCancel) -> RunEvent:
    from nanopnp.api.project import Project

    assert request.rebuild is not None and request.runs is not None
    run = Path(request.rebuild)
    # The project holds its runs folder; its rebuild compares every recorded scalar.
    found = Project.open(Path(request.runs).parent).runs.rebuild(
        run, progress=QueueProgress(events), cancel=cancel
    )
    if found.drifts:
        moved = "; ".join(
            f"{drift.path} recorded {drift.recorded}, rebuilt {drift.reproduced}"
            for drift in found.drifts
        )
        return failed("Drift", f"the rebuilt run moved: {moved}")
    return Finished(directory=str(run))


def _member(
    request: RunRequest, session: Session, events: Queue[RunEvent], cancel: EventCancel
) -> RunEvent:
    from nanopnp.api.sweep import run_point
    from nanopnp.sweep.plan import read_plan

    assert request.plan is not None and request.index is not None
    plan_file = Path(request.plan)
    member = run_point(
        read_plan(plan_file),
        request.index,
        session=session,
        directory=plan_file.parent,
        cancel=cancel,
        on_solve=QueueSolve(events),
        on_stage=QueueStage(events),
    )
    if member.status == "ok" and member.directory is not None:
        return Finished(directory=member.directory)
    if member.status == "cancelled":
        return Cancelled(where=member.error or "cancelled")
    return failed("SweepMember", member.error or "", member.exit_class)


@dataclass
class SolverProcess:
    """One background solve: start it, cancel it, drain what it has said.

    A cancelled child stops at its next check. One that has not ended :data:`CANCEL_GRACE_S`
    after the cancel, inside a factorisation or another step that checks for none, is ended
    with every process it started, and :meth:`drain` then gives a :class:`Cancelled` in place
    of its last word.

    Parameters
    ----------
    request
        The case and the store, as plain strings.
    """

    request: RunRequest
    _process: BaseProcess | None = field(default=None, repr=False)
    _events: Queue[RunEvent] | None = field(default=None, repr=False)
    _cancel: EventType | None = field(default=None, repr=False)
    _lock: threading.Lock = field(default_factory=threading.Lock, repr=False)
    _held: list[RunEvent] = field(default_factory=list, repr=False)
    _timer: threading.Timer | None = field(default=None, repr=False)
    _stopped: bool = field(default=False, repr=False)

    def start(self) -> None:
        """Spawn the child and begin the run; raise RuntimeError if already started."""
        if self._process is not None:
            raise RuntimeError(
                "this SolverProcess has already been started; construct another one rather "
                "than restarting it, or its first run's events would be drained into the second"
            )
        context = multiprocessing.get_context("spawn")
        self._events = context.Queue()
        self._cancel = context.Event()
        self._process = context.Process(
            target=_worker,
            args=(self.request, self._events, self._cancel),
            name=f"nanopnp-solve-{Path(self.request.case).stem}",
            daemon=True,
        )
        self._process.start()
        logger.info("solving %s in process %s", self.request.case, self._process.pid)

    def cancel(self) -> None:
        """Ask the child to stop at its next cancellation check; nothing is written.

        A child still running :data:`CANCEL_GRACE_S` later is ended, with what it started.
        """
        if self._cancel is None:
            return
        with self._lock:
            if self._timer is not None:
                # Set once already. A child ended inside its check can leave the event's lock
                # held, and setting it again would then wait for ever.
                return
            timer = self._timer = threading.Timer(CANCEL_GRACE_S, self._stop)
            timer.daemon = True
        self._cancel.set()
        timer.start()

    def drain(self) -> tuple[RunEvent, ...]:
        """Return every event posted since the last call, oldest first."""
        with self._lock:
            found = [*self._held, *self._read()]
            self._held.clear()
            return tuple(found)

    @property
    def stopped(self) -> bool:
        """Whether the child was ended after its cancel's grace, rather than stopping itself."""
        return self._stopped

    def _read(self) -> list[RunEvent]:
        # Never once the child is ended: one killed while it wrote leaves the queue's pipe
        # holding part of a message, which a read waits on for ever.
        found: list[RunEvent] = []
        if self._events is None or self._stopped:
            return found
        while True:
            try:
                found.append(self._events.get_nowait())
            except queue_module.Empty:
                return found

    def _stop(self) -> None:
        with self._lock:
            process = self._process
            if process is None or process.exitcode is not None:
                return
            self._held.extend(self._read())
            if any(isinstance(event, (Finished, Failed, Cancelled)) for event in self._held):
                # Its last word came in the grace: it is exiting, and its result stands.
                return
            self._stopped = True
            self._held.append(
                Cancelled(
                    where=f"The run was ended, as it was still running {CANCEL_GRACE_S:g} s "
                    "after its cancel."
                )
            )
        # Outside the lock: an end can wait twice STOP_S, and drain() is called under the
        # queue's lock. The Cancelled is held first, so a child seen ended reads cancelled.
        end_tree(process, STOP_S)
        logger.info("ended process %s %g s after its cancel", process.pid, CANCEL_GRACE_S)

    @property
    def running(self) -> bool:
        """Whether the child is alive: not yet while :meth:`start` spawns it."""
        return self._process is not None and self._process.is_alive()

    @property
    def ended(self) -> bool:
        """Whether the child has exited; not before it starts, nor while :meth:`start` spawns it."""
        return self._process is not None and self._process.exitcode is not None

    @property
    def exit_code(self) -> int | None:
        """The child's process exit status, or ``None`` while it is running."""
        return None if self._process is None else self._process.exitcode

    def join(self, timeout: float | None = None) -> None:
        """Wait for the child to exit."""
        if self._process is not None:
            self._process.join(timeout)
