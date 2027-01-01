"""An assistant's requests in the workbench: shown, answered, and solved on the user's budget."""

from __future__ import annotations

import logging
import threading
import time
from collections.abc import Callable, Hashable, Iterable, Iterator, Mapping, Sequence
from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import TYPE_CHECKING, Literal

from pydantic import BaseModel

from nanopnp.agent.actions import Answer, Outcome, begin
from nanopnp.agent.budget import (
    HOLD_S,
    Budget,
    Hold,
    HoldLostError,
    clear_budget,
    read_budget,
    seconds_of,
    set_budget,
    take,
    time_words,
)
from nanopnp.agent.named import held_folder, held_study
from nanopnp.agent.proposal import Proposal, What, propose
from nanopnp.agent.requests import (
    ENDED,
    REQUESTS_FOLDER,
    AnswerState,
    Request,
    answer_request,
    answered,
    move_answer,
    read_answers,
    read_requests,
    settle_answers,
    show_request,
    waiting,
)
from nanopnp.agent.solves import SPEND_S
from nanopnp.api.project import project_lock
from nanopnp.api.project.runs import remove_folder
from nanopnp.core.errors import InvalidValueError, NanopnpError, listed
from nanopnp.core.paths import without_root
from nanopnp.core.stages import STAGE_WORDS
from nanopnp.gui.web.behind import Behind, SupersededError
from nanopnp.gui.web.fields import plain
from nanopnp.gui.web.queue import LOCK, Entry, Queue
from nanopnp.gui.web.runs import queue_planned, queue_rebuild, queue_run
from nanopnp.gui.web.study import StudyModel, plan_basis
from nanopnp.gui.workbench.suites.served import project_of, refused
from nanopnp.io.manifest import MANIFEST_FILENAME
from nanopnp.io.project import RUNS_FOLDER, SWEEPS_FOLDER
from nanopnp.io.stamps import stamp_of

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.api.project import Project
    from nanopnp.api.sweep import Sweep
    from nanopnp.gui.workbench.interface import Context, Look
    from nanopnp.gui.workbench.opened import Opened

__all__ = ["ACTOR", "REQUESTS_TOPIC", "Requests"]

logger = logging.getLogger(__name__)

REQUESTS_TOPIC = "frame:requests"
"""The topic that a change of the requests, or of the budget, names."""

ACTOR = "the user, in the workbench"
"""Who the record of actions names for what the user pressed here."""

WAIT_S = 1.0
"""How long a read of the requests waits for what they would build, in seconds."""

STOPPED_MOST = 20
"""How many of the requests whose solves the budget stopped each project keeps for its pages."""

_KINDS: Mapping[What, str] = {
    "study": "run",
    "sweep": "sweep",
    "mesh-check": "mesh check",
    "rebuild": "repeated run",
}

_STANDS: Mapping[AnswerState, str] = {
    "declined": "Declined.",
    "queued": "Approved and queued.",
    "running": "Solving.",
    "finished": "Solved.",
    "failed": "The solve failed.",
    "stopped": "The solve was stopped.",
}

_USED_UP = "The solve was stopped because the time budget ran out."
_CLOSED = "The workbench was closed before the solve finished."
_GONE = "This request is closed. It was answered in another window, or the assistant withdrew it."


class BudgetView(BaseModel):
    """The two limits on an assistant's solves, and what is left of each.

    Parameters
    ----------
    time_limit
        The time as the user types it, such as ``2h``.
    limit, spent, left
        The solving time in words.
    solving
        Whether a program solves on it now, which clearing it stops.
    """

    time_limit: str
    limit: str
    solves: int
    spent: str
    spent_solves: int
    left: str
    left_solves: int
    solving: bool = False


class RequestView(BaseModel):
    """One request that waits, with what the workbench worked out of it.

    Parameters
    ----------
    points
        How many solves it counts; None until it is worked out, as ``builds`` to ``key`` are.
    builds, reuses
        How many of the points build each stage, by its name in words, or find it in the store.
    forecast
        The two in words.
    time
        How long it takes, in words; None where nothing on record says.
    key
        What a yes holds for, which *Approve* sends back.
    blocked
        Why it cannot be approved now; None where it can, or where it is still worked out.
    over
        What to expect where it can be approved and is likely to take longer than the time left.
    working
        Whether it is still being worked out.
    """

    id: str
    at: datetime
    actor: str
    study: str
    what: str
    run: str | None
    points: int | None = None
    builds: dict[str, int] | None = None
    reuses: dict[str, int] | None = None
    forecast: str | None = None
    time: str | None = None
    key: str | None = None
    blocked: str | None = None
    over: str | None = None
    working: bool = False


class StoppedView(BaseModel):
    """An approved request whose solves the budget stopped, and that in words, with why."""

    id: str
    said: str


class RequestsView(BaseModel):
    """The budget, None where none is set, and the requests that wait, the oldest first.

    Parameters
    ----------
    stopped
        What the budget stopped since the workbench was started, the oldest first.
    """

    budget: BudgetView | None
    requests: list[RequestView]
    stopped: list[StoppedView] = []


class SolveView(BaseModel):
    """How a solve that an assistant asked for stands, for the user.

    Parameters
    ----------
    state
        ``waiting``, the state of its answer, or ``gone`` where neither is kept any more.
    said
        That in words.
    request
        What the list of requests shows of it while it waits.
    budget
        The budget that it would run on, likewise; None also where none is set.
    run, sweep
        What the solve wrote, by its path in the project.
    """

    state: Literal["waiting", "gone"] | AnswerState
    said: str
    request: RequestView | None = None
    budget: BudgetView | None = None
    run: str | None = None
    sweep: str | None = None


@dataclass
class _Approved:
    # One request that the user approved, and its entries in the queue.
    request: Request
    entries: tuple[Entry, ...]
    sweep: str | None = None
    said: tuple[AnswerState, str | None] = ("queued", None)
    # Why the budget stopped what of it had not ended; None where it stopped none of it.
    stopped: str | None = None


@dataclass
class _Solving:
    # What the workbench solves on one project's budget, which it holds until the last one ends.
    project: Project
    queue: Queue
    hold: Hold
    left_s: float
    # The clock at the last tick, and as the time was last written.
    ticked: float
    written: float
    unspent: float = 0.0
    running: int = 0
    approved: list[_Approved] = field(default_factory=list)
    # Why the budget stopped every entry; None while it lets them run.
    stopped: str | None = None
    # Whether the end of the last entry has had its write asked for.
    ending: bool = False

    @property
    def over(self) -> bool:
        return all(entry.ended for each in self.approved for entry in each.entries)


class Requests:
    """The requests of the projects that a workbench opened, and its solves on their budgets.

    The queue's tick adds up the time that the approved entries run, on the server's loop. A call
    of the pump writes it to the budget in a worker thread, because it waits for the project.

    Parameters
    ----------
    clock
        Gives the time in seconds that the solves are measured with.
    """

    def __init__(self, opened: Opened, clock: Callable[[], float] = time.monotonic) -> None:
        self._opened = opened
        self._clock = clock
        # Held by each call that changes what is solved; the tick, which waits for no file, takes
        # the queue's lock alone, as the others do for what it reads.
        self._lock = threading.RLock()
        self._solving: dict[Path, _Solving] = {}
        self._stopped: dict[Path, list[StoppedView]] = {}
        self._proposals: Behind[Proposal] = Behind()

    # What the page reads and writes.

    def read(self, context: Context) -> object:
        """Return the budget and the requests that wait, each as the workbench works it out.

        Each request returned is thereby shown, which is written for the server that asked.
        """
        return self._read(context).model_dump(mode="json")

    def stands(self, context: Context, ids: Sequence[str]) -> dict[str, SolveView]:
        """Return how each of these requests stands, in the words that :meth:`read` has for it."""
        if context.project is None or not ids:
            return {}
        root, view = context.project.root, self._read(context, ids)
        waits = {each.id: each for each in view.requests}
        stopped = {each.id: each.said for each in view.stopped}
        found = {}
        for id_ in ids:
            answer = answered(root, id_)
            if id_ in waits:
                held = waits[id_]
                said = held.blocked or held.over or "Approve or decline this request."
                found[id_] = SolveView(state="waiting", said=said, request=held, budget=view.budget)
            elif answer is None:
                gone = "This request is closed. It was withdrawn or ended earlier."
                found[id_] = SolveView(state="gone", said=gone)
            else:
                said = stopped.get(id_) or answer.message or _STANDS[answer.state]
                words = plain(without_root(said, root), context.look)
                found[id_] = SolveView(
                    state=answer.state, said=words, run=answer.run, sweep=answer.sweep
                )
        return found

    def _read(self, context: Context, ids: Sequence[str] | None = None) -> RequestsView:
        # Of the requests with these ids alone, where they are given: each one read is marked as
        # shown, which the program that left it takes for the user's having seen it.
        project = context.project
        if project is None:
            return RequestsView(budget=None, requests=[])
        root = project.root
        budget = read_budget(root)
        if self._held_elsewhere(root, budget):
            self._opened.later((_HELD, root), SPEND_S, lambda: self._until_let_go(root))
        until = time.monotonic() + WAIT_S
        views = []
        for request in read_requests(root):
            if ids is not None and request.id not in ids:
                continue
            views.append(self._view(project, request, budget, context.look, until))
            try:
                show_request(root, request)
            except (NanopnpError, OSError) as error:
                logger.warning("The request %s cannot be marked as shown: %s", request.id, error)
        with LOCK:
            stopped = list(self._stopped.get(root, ()))
        return RequestsView(budget=_budget_view(budget), requests=views, stopped=stopped)

    def approve(self, context: Context, id: str, key: str, root: str | None = None) -> object:
        """Queue what a request asks for, on the budget, where it is still what the page showed.

        Parameters
        ----------
        key
            The key of the forecast that the page showed.
        """
        project = project_of(context, root)
        began = self._clock()
        request = self._waiting(project, id)

        def work() -> None:
            planned, points = _agreed(project, request, key)
            self._start(project, request, key, planned, points, began)

        try:
            self._recorded(context, project, request, "approve-request", work)
        finally:
            context.changed(REQUESTS_TOPIC)
        context.changed("frame:queue")
        context.changed("frame:log")
        return None

    def decline(self, context: Context, id: str, root: str | None = None) -> object:
        """Answer a request with a no, which starts nothing."""
        project = project_of(context, root)
        request = self._waiting(project, id)

        def work() -> None:
            answer_request(project.root, request.id, "declined")

        try:
            self._recorded(context, project, request, "decline-request", work)
        finally:
            context.changed(REQUESTS_TOPIC)
        return None

    def set_limits(
        self,
        context: Context,
        time_limit: str | None,
        solves: str | int | None,
        root: str | None = None,
    ) -> object:
        """Set both limits of the project's budget, as typed, or clear it with None for both."""
        project = project_of(context, root)
        with refused(project, context.look), _files_worded():
            if time_limit is None and solves is None:
                clear_budget(project.root)
            else:
                typed = "" if solves is None else str(solves).strip()
                if not (time_limit or "").strip() or not typed:
                    raise InvalidValueError("Enter both limits, a time and a number of solves.")
                seconds = seconds_of(time_limit or "")
                if not typed.isdecimal():
                    raise InvalidValueError(
                        "The number of solves is a whole number, 1 or more, such as 10."
                    )
                set_budget(project.root, time_limit_s=seconds, solves=int(typed))
        if project.root in self._solving:
            # What runs on the budget reads the new limit at once.
            self._later(project.root, 0.0)
        context.changed(REQUESTS_TOPIC)
        return None

    # What the server calls.

    def opens(self, project: Project) -> None:
        """End the answers that a workbench which is gone left, soon after a project is opened."""
        root = project.root
        if (root / REQUESTS_FOLDER).is_dir():
            self._opened.later((_SETTLE, root), 0.0, lambda: self._settle(root))

    def tick(self) -> None:
        """Add up the time that the approved solves ran, and stop them once it is used up."""
        now = self._clock()
        with LOCK:
            for root, solving in tuple(self._solving.items()):
                solving.unspent += solving.running * (now - solving.ticked)
                solving.ticked = now
                solving.running = sum(
                    entry.status == "running" for each in solving.approved for entry in each.entries
                )
                if solving.stopped is None and not solving.unspent < solving.left_s:
                    self._stop(root, solving, _USED_UP, "the time budget ran out")
                if solving.over and not solving.ending:
                    solving.ending = True
                    self._later(root, 0.0)

    def forget(self, root: Path) -> None:
        """End what is solved on the budget of the project at ``root``, whose folder is replaced."""
        self._close(root)
        with LOCK:
            self._stopped.pop(root, None)

    def stop(self) -> None:
        """Write the time of every solve that the server's end stopped, and let each budget go."""
        for root in tuple(self._solving):
            self._close(root)

    # How a request is worked out.

    def _view(
        self,
        project: Project,
        request: Request,
        budget: Budget | None,
        look: Look,
        until: float,
    ) -> RequestView:
        view = RequestView(
            id=request.id,
            at=request.at,
            actor=request.actor,
            study=request.study,
            what=request.what,
            run=request.run,
        )
        try:
            found = self._proposed(project, request, max(until - time.monotonic(), 0.0))
        except (NanopnpError, OSError, ValueError) as error:
            view.blocked = plain(without_root(str(error), project.root), look)
            return view
        if found is None:
            view.working = True
            return view
        view.points = found.points
        view.builds, view.reuses = _worded(found.builds), _worded(found.reuses)
        view.forecast = _forecast_words(found)
        view.time = None if found.seconds is None else time_words(found.seconds)
        view.key = found.key
        view.blocked = self._blocked(project.root, budget, found.points)
        if view.blocked is None and budget is not None and found.seconds is not None:
            left = budget.left_s
            if found.seconds > left:
                what = {"sweep": "sweep", "mesh-check": "mesh check"}.get(request.what, "solve")
                view.over = (
                    f"The {what} is expected to take longer than the {time_words(left)} left in "
                    "the budget. It will be stopped when the time runs out."
                )
        return view

    def _proposed(self, project: Project, request: Request, wait_s: float) -> Proposal | None:
        # None while it is worked out, whose end names the topic.
        named = request.study if request.run is None else request.run

        def make(step: Callable[[], None]) -> Proposal:
            step()
            return propose(project, request.what, named)

        def told() -> None:
            if self._opened.events is not None:
                self._opened.events.publish((REQUESTS_TOPIC,))

        try:
            return self._proposals.ask(
                (str(project.root), request.id),
                _basis(project, request),
                make,
                stamp=self._stamp(project, request),
                wait_s=wait_s,
                told=told,
            )
        except SupersededError:
            # The study moved while it was worked out: the page asks again as it hears of it.
            return None

    def _stamp(self, project: Project, request: Request) -> Hashable:
        # What the store and the times of earlier runs, which a forecast reads, turn on.
        ended = sum(entry.ended for entry in self._opened.queues_for(project.root).snapshot())
        runs = (
            project.root / RUNS_FOLDER / request.study
            if request.run is None
            else held_folder(project, request.run).parent
        )
        return ended, self._opened.cleaned, stamp_of(runs)

    def _held_elsewhere(self, root: Path, budget: Budget | None) -> bool:
        held = budget is not None and budget.hold is not None and budget.hold.live
        return held and root not in self._solving

    def _until_let_go(self, root: Path) -> tuple[str, ...]:
        # Nothing that the server follows tells that another program let the budget go.
        try:
            held = self._held_elsewhere(root, read_budget(root))
        except (NanopnpError, OSError) as error:
            logger.warning("Whether the budget is still held cannot be read yet: %s", error)
            held = True
        if not held:
            return (REQUESTS_TOPIC,)
        self._opened.later((_HELD, root), SPEND_S, lambda: self._until_let_go(root))
        return ()

    def _blocked(self, root: Path, budget: Budget | None, points: int) -> str | None:
        if budget is None:
            return "No budget is set. Set a time and a number of solves first."
        if self._held_elsewhere(root, budget):
            return "Another program is using this budget. Wait until its solve has ended."
        if not budget.left_s > 0.0:
            return "The time budget is used up. Set the limits again."
        if not points <= budget.left_solves:
            needs = "1 solve" if points == 1 else f"{points} solves"
            left = f"only {budget.left_solves}" if budget.left_solves else "none"
            return (
                f"This needs {needs}, but the budget has {left} left. Set the limits again, with "
                "enough solves."
            )
        return None

    # How one is answered.

    def _waiting(self, project: Project, id_: str) -> Request:
        request = waiting(project.root, id_)
        if request is None:
            raise InvalidValueError(_GONE)
        return request

    def _recorded(
        self,
        context: Context,
        project: Project,
        request: Request,
        name: str,
        work: Callable[[], None],
    ) -> None:
        # What the user pressed, with its line in the record of actions, which is opened first.
        arguments: dict[str, object] = {"study": request.study, "what": request.what}
        if request.run is not None:
            arguments["run"] = request.run
        call = begin(project.root, name, arguments, actor=ACTOR)
        if isinstance(call, Outcome):
            raise InvalidValueError(call.message or "")
        outcome = Outcome("failed", message="The action was interrupted.")
        try:
            with refused(project, context.look), _files_worded():
                work()
            outcome = Outcome("done", {})
        except InvalidValueError as error:
            outcome = Outcome("refused", message=str(error))
            raise
        except Exception as error:
            outcome = Outcome("failed", message=str(error))
            raise
        finally:
            call.end(outcome, Answer({}, request=request.id))

    def _start(
        self,
        project: Project,
        request: Request,
        key: str,
        planned: Sweep | None,
        points: int,
        began: float,
    ) -> None:
        root = project.root
        with self._lock:
            blocked = self._blocked(root, read_budget(root), points)
            if blocked is not None:
                raise InvalidValueError(blocked)
            solving = self._solving.get(root)
            if solving is not None and solving.stopped is not None:
                raise InvalidValueError(
                    "The solves that the budget stopped are still ending. Try again in a moment."
                )
            if planned is not None:
                # Not under the queue's lock, for which the server's loop waits at each tick.
                planned.write()
            fresh = solving is None
            # One hold of the project over the three, so that a request answered or withdrawn
            # meanwhile counts nothing.
            with project_lock(root):
                self._waiting(project, request.id)
                if solving is None:
                    hold = take(root, points, "workbench")
                    try:
                        left = hold.spend(0.0)
                    except BaseException:
                        _uncount(hold, points, fresh)
                        raise
                    now = self._clock()
                    queue = self._opened.queues_for(root)
                    solving = _Solving(project, queue, hold, left, now, now)
                else:
                    solving.hold.count(points)
                try:
                    answer_request(root, request.id, "queued")
                except BaseException:
                    _uncount(solving.hold, points, fresh)
                    raise
            try:
                with LOCK:
                    self._queue(solving, request, key, planned)
                    solving.unspent += self._clock() - began
                    solving.ending = False
                    self._solving[root] = solving
            except Exception as error:
                logger.exception("The request %s was not queued.", request.id)
                _uncount(solving.hold, points, fresh)
                try:
                    move_answer(root, request.id, "failed", message=str(error))
                except (NanopnpError, OSError) as unwritten:
                    logger.warning("The answer to %s is not written: %s", request.id, unwritten)
                    self._later_settled(root)
                raise
            self._later(root, SPEND_S)

    def _queue(self, solving: _Solving, request: Request, key: str, planned: Sweep | None) -> None:
        project, queue = solving.project, solving.queue
        threads = int(str(self._opened.settings.value("threads_per_solve")))
        if planned is not None:
            entries = queue_planned(
                queue, project, request.study, planned, threads=threads, agreed=key
            )
        elif request.run is not None:
            run = held_folder(project, request.run)
            entries = (queue_rebuild(queue, project, run, threads=threads, agreed=key),)
        else:
            entry = queue_run(queue, project, request.study, threads=threads, agreed=key)
            entry.voided = lambda: _late(solving, entry)
            entries = (entry,)
        sweep = None if planned is None else f"{SWEEPS_FOLDER}/{planned.directory.name}"
        solving.approved.append(_Approved(request, entries, sweep))

    # How its time is written, in a worker thread.

    def _later(self, root: Path, delay_s: float) -> None:
        self._opened.later((_SPEND, root), delay_s, lambda: self._write(root))

    def _write(self, root: Path) -> tuple[str, ...]:
        with self._lock:
            solving = self._solving.get(root)
            if solving is None:
                return ()
            with LOCK:
                seconds, over = solving.unspent, solving.over
                states = [(each, _state(each)) for each in solving.approved]
            now, written = self._clock(), True
            try:
                left = solving.hold.spend(seconds)
            except HoldLostError as error:
                why = "the budget was cleared, or another program took it"
                self._stop(root, solving, str(error), why)
            except (NanopnpError, OSError) as error:
                logger.warning("The time of the solves is not written yet: %s", error)
                written = False
                # By then another program may take the budget, and nothing would keep the limit.
                if not now - solving.written < HOLD_S:
                    written = True
                    self._stop(
                        root,
                        solving,
                        f"The time cannot be written to the budget: {error}",
                        "its time cannot be written to the budget",
                    )
            else:
                with LOCK:
                    solving.unspent -= seconds
                    solving.left_s, solving.written = left, now
                if not left > 0.0:
                    self._stop(root, solving, _USED_UP, "the time budget ran out")
            told = _say(root, states)
            # An answer that cannot be written is tried again, where its project still stands.
            if over and written and (told or not root.is_dir()):
                _let_go(solving.hold)
                with LOCK:
                    self._solving.pop(root, None)
            else:
                self._later(root, SPEND_S)
        return (REQUESTS_TOPIC,)

    def _stop(self, root: Path, solving: _Solving, why: str, because: str) -> None:
        # Each waiting entry is dropped, and each running one cancelled. The assistant is told
        # `why`, and the user, in the log and by the page, what was stopped and `because` of what.
        with LOCK:
            if solving.stopped is not None:
                return
            solving.stopped = why
            for each in solving.approved:
                going = [entry for entry in each.entries if not entry.ended]
                if going:
                    each.stopped = why
                for entry in going:
                    solving.queue.drop(entry)
                if going:
                    asked = f"{_KINDS[each.request.what]} of {each.request.study}"
                    said = f"The {asked} was stopped, because {because}."
                    solving.queue.say(said, going[0])
                    kept = self._stopped.setdefault(root, [])
                    kept.append(StoppedView(id=each.request.id, said=said))
                    del kept[:-STOPPED_MOST]

    def _close(self, root: Path) -> None:
        with self._lock:
            with LOCK:
                solving = self._solving.pop(root, None)
                if solving is None:
                    return
                now = self._clock()
                seconds = solving.unspent + solving.running * (now - solving.ticked)
                states = [(each, _state(each, closed=True)) for each in solving.approved]
            if not root.is_dir():
                return
            for last in (False, False, True):
                try:
                    solving.hold.spend(seconds)
                    break
                except NanopnpError as error:
                    logger.warning("The time of the solves was not written: %s", error)
                    break
                except OSError as error:
                    # Such as a file that another program reads for a moment.
                    logger.warning("The time of the solves is not written yet: %s", error)
                    if not last:
                        time.sleep(SPEND_S)
            _say(root, states)
            _let_go(solving.hold)

    def _settle(self, root: Path) -> tuple[str, ...]:
        if not root.is_dir():
            return ()
        try:
            if root not in self._solving:
                settle_answers(root)
            left = any(answer.state not in ENDED for answer in read_answers(root))
        except (NanopnpError, OSError) as error:
            logger.warning("The answers of a workbench that is gone are not ended yet: %s", error)
            left = True
        if left:
            self._later_settled(root)
        return ()

    def _later_settled(self, root: Path) -> None:
        # A workbench that was killed holds the budget until its last write is that old.
        self._opened.later((_SETTLE, root), HOLD_S + 1.0, lambda: self._settle(root))


_SPEND = "requests-spend"
_SETTLE = "requests-settle"
_HELD = "requests-held"


@contextmanager
def _files_worded() -> Iterator[None]:
    # The server answers an error of the system with no word of what to do.
    try:
        yield
    except OSError as error:
        raise InvalidValueError(
            "The budget's file, or one of the project, cannot be read or written: "
            f"{error.strerror or error}. Try again in a moment."
        ) from error


def _agreed(project: Project, request: Request, key: str) -> tuple[Sweep | None, int]:
    # The plan of a sweep or a mesh check, and how many solves the request counts, where it is
    # still what the page showed.
    _check_study(project, request)
    planned, studies = None, project.studies
    if request.what in ("sweep", "mesh-check"):
        study = held_study(project, request.study)
        if request.what == "sweep":
            planned = studies.plan_sweep(study)
            found = planned.plan.hash
        else:
            found = studies.agreed_key(study, "mesh-check")
            planned = studies.plan_mesh_check(study)
        points = len(planned.plan.points)
    else:
        named = request.study if request.run is None else request.run
        proposal = propose(project, request.what, named)
        found, points = proposal.key, proposal.points
    if found != key:
        what = "study" if request.run is None else "run"
        raise InvalidValueError(
            f"The {what} has changed since this page showed the request, so nothing was queued. "
            "Check what it computes now, and approve it again."
        )
    return planned, points


def _check_study(project: Project, request: Request) -> None:
    # The refusal of `held_study` tells an assistant which studies there are; the user declines.
    if request.run is None and request.study not in project.items("study"):
        raise InvalidValueError(
            f"The study {request.study} is no longer in the project. Decline the request."
        )


def _basis(project: Project, request: Request) -> Hashable:
    # What a proposal is made of.
    if request.run is not None:
        return stamp_of(held_folder(project, request.run) / MANIFEST_FILENAME)
    _check_study(project, request)
    return plan_basis(StudyModel(project, held_study(project, request.study)))


def _budget_view(budget: Budget | None) -> BudgetView | None:
    if budget is None:
        return None
    return BudgetView(
        time_limit=_typed(budget.time_limit_s),
        limit=time_words(budget.time_limit_s),
        solves=budget.solves,
        spent=time_words(budget.spent_s),
        spent_solves=budget.spent_solves,
        left=time_words(budget.left_s),
        left_solves=budget.left_solves,
        solving=budget.hold is not None and budget.hold.live,
    )


def _typed(seconds: float) -> str:
    # A time as the user types it, and as `seconds_of` reads it back.
    unit, size = next(
        ((unit, size) for unit, size in (("h", 3600.0), ("min", 60.0)) if seconds % size == 0.0),
        ("s", 1.0),
    )
    return f"{seconds / size:.10g}{unit}"


def _late(solving: _Solving, entry: Entry) -> bool:
    # Whether a study's run that finished did so after the budget stopped it: it then ends as
    # stopped, and the folder that it made goes. The queue asks, holding its lock.
    if solving.stopped is None or entry.run is None:
        return False
    model = entry.run
    if model.directory is not None and not model.replaced:
        remove_folder(model.directory)
        model.directory = None
    return True


def _state(each: _Approved, *, closed: bool = False) -> tuple[AnswerState, str | None]:
    # How a request stands by its entries, and what is said of it; the queue's lock is held.
    entries = each.entries
    words = [entry.word for entry in entries]
    if not all(entry.ended for entry in entries):
        if closed:
            return "stopped", each.stopped or _CLOSED
        started = any(word != "waiting" for word in words)
        return ("running" if started else "queued"), None
    if "stopped" in words:
        return "stopped", each.stopped or "It was stopped in the workbench's queue."
    failed = [entry for entry, word in zip(entries, words, strict=True) if word != "done"]
    if not failed:
        return "finished", None
    why = next((entry.run.diagnosis for entry in failed if entry.run and entry.run.diagnosis), "")
    if len(entries) == 1:
        return "failed", why or "The solve failed."
    said = f"{len(failed)} of {len(entries)} points failed. {why}".strip()
    return ("failed" if len(failed) == len(entries) else "finished"), said


def _say(root: Path, states: Iterable[tuple[_Approved, tuple[AnswerState, str | None]]]) -> bool:
    # Whether each answer says how its request stands.
    told = True
    for each, state in states:
        if state == each.said:
            continue
        run = None
        if each.request.what == "study" and each.entries[0].run is not None:
            directory = each.entries[0].run.directory
            if state[0] == "finished" and directory is not None:
                run = directory.relative_to(root).as_posix()
        try:
            move_answer(
                root, each.request.id, state[0], run=run, sweep=each.sweep, message=state[1]
            )
        except (NanopnpError, OSError) as error:
            logger.warning("How the request %s stands is not written: %s", each.request.id, error)
            told = False
            continue
        each.said = state
    return told


def _worded(stages: Mapping[str, int]) -> dict[str, int]:
    return {STAGE_WORDS.get(stage, stage): count for stage, count in stages.items()}


# What a request builds and what it finds in the store, as a list of values: the assistant's own
# program words the same counts in sentences, ``Proposal.forecast``.
def _forecast_words(found: Proposal) -> str:
    if not found.builds:
        return "Nothing to compute. Every result is already stored."
    # What a part of the points reuses is said by how many of them build it.
    reuses = {stage: count for stage, count in found.reuses.items() if stage not in found.builds}
    words = f"Computes: {_counted(found.builds, found.points)}."
    return f"{words} Reuses: {_counted(reuses, found.points)}." if reuses else words


def _counted(stages: Mapping[str, int], points: int) -> str:
    words = {STAGE_WORDS.get(stage, stage): count for stage, count in stages.items()}
    if points == 1:
        return listed(words)
    return ", ".join(f"{name} \N{MULTIPLICATION SIGN}{count}" for name, count in words.items())


def _uncount(hold: Hold, points: int, fresh: bool) -> None:
    # Nothing was queued, so nothing counts; a hold taken for it alone is let go.
    try:
        hold.give_back(points)
    except (NanopnpError, OSError) as error:
        logger.warning("The solves that never started stay counted on the budget: %s", error)
    if fresh:
        _let_go(hold)


def _let_go(hold: Hold) -> None:
    try:
        hold.close()
    except (NanopnpError, OSError) as error:
        logger.warning("The budget stays held for up to %g s: %s", HOLD_S, error)
