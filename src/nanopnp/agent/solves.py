"""The solves that an assistant's server runs, each in a process of its own, on the budget."""

from __future__ import annotations

import logging
import secrets
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING, Literal, Protocol

from nanopnp.agent.budget import HOLD_S, Hold, HoldLostError, take
from nanopnp.agent.named import within
from nanopnp.agent.proposal import Proposal, What, check_rebuild
from nanopnp.api.solver import Progress, RunEvent, SolveOutcome, Stage
from nanopnp.core.errors import InvalidValueError, NanopnpError
from nanopnp.core.stages import CancelFlag

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.api.project import Project
    from nanopnp.core.hashing import Canonicalisable

__all__ = ["SPEND_S", "ServerSolves", "SolveState", "Solves", "State"]

logger = logging.getLogger(__name__)

SPEND_S = 2.0
"""How often the time that a solve has taken is written to the budget, in seconds."""

_LAST_WRITES = 3
"""How often the time of a solve that has ended is tried to be written."""

State = Literal["running", "stopping", "finished", "failed", "cancelled", "limit"]
"""Where a solve stands; ``limit`` is one that the budget's time stopped."""


@dataclass(frozen=True)
class SolveState:
    """One solve that an assistant started, as it stands now.

    Parameters
    ----------
    points
        How many solves it counted on the budget.
    at
        When it started.
    seconds
        How long it has taken, or took.
    stage
        The stage that started last; None before the first.
    progress
        What a sweep or a mesh check said last of its points; None for the other two.
    run
        The run that it wrote or rebuilt, by its path in the project; None where there is none.
    sweep
        The folder that holds the points of a sweep or of a mesh check, likewise.
    message
        Why it failed or was stopped, or how many points of a sweep or of a mesh check finished
        where not all did; None otherwise.
    """

    id: str
    study: str
    what: What
    points: int
    state: State
    at: datetime
    seconds: float
    stage: str | None = None
    progress: str | None = None
    run: str | None = None
    sweep: str | None = None
    message: str | None = None

    def document(self) -> dict[str, Canonicalisable]:
        """Return the state as JSON-ready data."""
        return {
            "solve": self.id,
            "study": self.study,
            "what": self.what,
            "points": self.points,
            "state": self.state,
            "at": self.at.isoformat(timespec="seconds"),
            "seconds": self.seconds,
            "stage": self.stage,
            "progress": self.progress,
            "run": self.run,
            "sweep": self.sweep,
            "message": self.message,
        }


class Solves(Protocol):
    """What runs the solves that a user said yes to."""

    def start(self, project: Project, proposal: Proposal) -> str:
        """Start a solve that the user said yes to, on the budget, and return its id."""

    def states(self) -> tuple[SolveState, ...]:
        """Return each solve that this program started, the oldest first."""

    def cancel(self, solve: str) -> SolveState:
        """Ask a solve to stop, and return how it stands."""


class ServerSolves:
    """The solves of one server, which end with it.

    Parameters
    ----------
    clock
        Gives the time in seconds that the solves are measured with.
    every_s
        How often the time taken is written to the budget.
    """

    def __init__(
        self, *, clock: Callable[[], float] = time.monotonic, every_s: float = SPEND_S
    ) -> None:
        self._clock = clock
        self._every_s = every_s
        self._solves: dict[str, _Solve] = {}

    def start(self, project: Project, proposal: Proposal) -> str:
        """Start a solve that the user said yes to, on the budget, and return its id.

        Raises
        ------
        BudgetError
            If the budget lets it not start.
        StudyChangedError
            If another run stands in the folder of a rebuild now.
        InvalidValueError
            If the solve of a rebuild is stored again.
        """
        began = self._clock()
        if proposal.run is not None:
            check_rebuild(project, project.root / proposal.run, proposal.key)
        hold = take(project.root, proposal.points, "server")
        try:
            solve = _Solve(project, proposal, hold, hold.spend(0.0), self._clock, began)
            solve.start(self._every_s)
        except BaseException:
            hold.close()
            raise
        self._solves[solve.id] = solve
        return solve.id

    def states(self) -> tuple[SolveState, ...]:
        """Return each solve that this server started, the oldest first."""
        return tuple(solve.state() for solve in tuple(self._solves.values()))

    def cancel(self, solve: str) -> SolveState:
        """Ask a solve to stop, and return how it stands. It has ended within 15 s.

        Raises
        ------
        InvalidValueError
            If the server started no such solve, or the solve has ended.
        """
        found = self._solves.get(solve)
        if found is None:
            raise InvalidValueError(f"This server started no solve {solve}.")
        found.cancel()
        return found.state()


class _Solve:
    # One solve: a thread that follows its process, and one that writes its time to the budget.
    def __init__(
        self,
        project: Project,
        proposal: Proposal,
        hold: Hold,
        limit_s: float,
        clock: Callable[[], float],
        began: float,
    ) -> None:
        self.id = secrets.token_hex(8)
        self._project = project
        self._proposal = proposal
        self._hold = hold
        self._limit_s = limit_s
        self._clock = clock
        self._began = began
        self._at = datetime.now(UTC)
        self._spent_until = began
        self._cancel = CancelFlag()
        self._over = threading.Event()
        # Why the budget stops the solve: "" once its time is spent, else in words.
        self._stopped: str | None = None
        self._stage: str | None = None
        self._progress: str | None = None
        self._ended: _End | None = None

    def start(self, every_s: float) -> None:
        threading.Thread(
            target=self._run, args=(every_s,), name=f"nanopnp-solve-{self.id}", daemon=True
        ).start()

    def cancel(self) -> None:
        if self._ended is not None:
            raise InvalidValueError(f"The solve {self.id} has ended. Read how with read_solves.")
        self._cancel.cancel()

    def state(self) -> SolveState:
        asked = self._cancel.cancelled() or self._stopped is not None
        end = self._ended or _End(
            "stopping" if asked else "running",
            self._clock() - self._began,
            message=self._stopped or None,
        )
        proposal = self._proposal
        written = None if end.directory is None else within(self._project, end.directory)
        several = proposal.what in ("sweep", "mesh-check")
        return SolveState(
            id=self.id,
            study=proposal.study,
            what=proposal.what,
            points=proposal.points,
            state=end.state,
            at=self._at,
            seconds=end.seconds,
            stage=self._stage,
            progress=self._progress,
            run=proposal.run if several or written is None else written,
            sweep=written if several else None,
            message=end.message,
        )

    def _run(self, every_s: float) -> None:
        spender = threading.Thread(
            target=self._spend, args=(every_s,), name=f"nanopnp-budget-{self.id}", daemon=True
        )
        spender.start()
        try:
            end = self._end(self._follow())
        except Exception as error:
            logger.exception("The solve %s failed.", self.id)
            end = _End("failed", 0.0, message=str(error))
        self._over.set()
        spender.join()
        over_at = self._clock()
        for _ in range(_LAST_WRITES):
            if self._write_time(over_at):
                break
            time.sleep(every_s)
        try:
            self._hold.close()
        except (NanopnpError, OSError) as error:
            logger.warning("The budget stays held for up to %g s: %s", HOLD_S, error)
        # Last, so that a solve that reads as ended holds the budget no more.
        self._ended = replace(end, seconds=over_at - self._began)

    def _follow(self) -> SolveOutcome:
        proposal, project = self._proposal, self._project
        if proposal.what == "rebuild":
            assert proposal.run is not None
            return project.runs.rebuild_apart(
                project.root / proposal.run,
                time_limit_s=self._limit_s,
                started=self._began,
                cancel=self._cancel,
                on_event=self._heard,
                clock=self._reading,
                agreed=proposal.key,
            )
        return project.studies.run(
            proposal.study,
            what=proposal.what,
            time_limit_s=self._limit_s,
            started=self._began,
            cancel=self._cancel,
            on_event=self._heard,
            clock=self._reading,
            agreed=proposal.key,
        )

    def _reading(self) -> float:
        # Once the budget stops the solve, the clock stands past the limit that the solve started
        # with, so that it ends, and leaves behind, what one that reaches that limit does.
        # A second past it, because the sum alone can round to a time under the limit.
        now = self._clock()
        return now if self._stopped is None else max(now, self._began + self._limit_s + 1.0)

    def _heard(self, event: RunEvent) -> None:
        if isinstance(event, Stage):
            self._stage = event.name
        elif isinstance(event, Progress) and self._proposal.what in ("sweep", "mesh-check"):
            self._progress = event.message

    def _spend(self, every_s: float) -> None:
        while not self._over.wait(every_s):
            self._write_time(self._clock())

    def _write_time(self, now: float) -> bool:
        # Whether nothing is left to write.
        try:
            left = self._hold.spend(now - self._spent_until)
        except HoldLostError as error:
            self._stop(str(error))
        except (NanopnpError, OSError) as error:
            logger.warning("The time of the solve %s is not written yet: %s", self.id, error)
            # By then another program may take the budget, and nothing would keep the limit.
            if not now - self._spent_until < HOLD_S:
                self._stop(f"The time that it takes cannot be written to the budget: {error}")
            return False
        else:
            self._spent_until = now
            if not left > 0.0:
                self._stop("")
        return True

    def _stop(self, why: str) -> None:
        if self._stopped is None:
            self._stopped = why

    def _end(self, outcome: SolveOutcome) -> _End:
        if outcome.state == "finished":
            missed = self._missed(outcome.directory)
            return _End("finished", outcome.seconds, outcome.directory, missed)
        if outcome.refusal is not None:
            return _End("failed", outcome.seconds, outcome.directory, str(outcome.refusal))
        if not outcome.limit_reached:
            return _End("cancelled", outcome.seconds, outcome.directory)
        if self._stopped:
            return _End("cancelled", outcome.seconds, outcome.directory, self._stopped)
        return _End(
            "limit",
            outcome.seconds,
            outcome.directory,
            "The solve used up the time that it had of the budget for an assistant's solves, so it "
            "was stopped. A longer time that was set as it ran holds for the next solve. The user "
            "sets the limits again with `nanopnp agent budget`.",
        )

    def _missed(self, folder: Path | None) -> str | None:
        # A sweep ends as finished once its points are collected, whatever became of each.
        if folder is None or self._proposal.what not in ("sweep", "mesh-check"):
            return None
        dataset = self._project.runs.dataset(folder).summary
        finished, points = dict(dataset["counts"]).get("ok", 0), dataset["points"]
        if finished == points:
            return None
        return f"{finished} of {points} points finished. Read the sweep for what the others did."


@dataclass(frozen=True)
class _End:
    # How a solve stands: its state, the seconds that it took, what it wrote and why it stopped.
    state: State
    seconds: float
    directory: Path | None = None
    message: str | None = None
