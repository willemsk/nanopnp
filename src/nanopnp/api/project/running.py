"""A study, its sweep or its mesh check run to the end in a process of its own, or planned."""

from __future__ import annotations

import logging
import time
from collections.abc import Callable
from dataclasses import replace
from pathlib import Path
from typing import TYPE_CHECKING, Literal

from nanopnp.api.agreed import StudyChangedError, agreed_study, check_agreed
from nanopnp.api.case import Case
from nanopnp.api.project.folder import ProjectError, ProjectFolder
from nanopnp.api.project.runs import ProjectRuns
from nanopnp.api.project.runs.read import _removed
from nanopnp.api.session import Session
from nanopnp.api.solver import (
    RunEvent,
    RunRequest,
    SolveOutcome,
    SolverProcess,
    check_time_limit,
    follow_solve,
)
from nanopnp.api.sweep import Sweep, plan_mesh_error
from nanopnp.core.errors import EXIT_CANCELLED, InvalidValueError, NanopnpError, refusal_of
from nanopnp.core.stages import Cancelled
from nanopnp.io.project import RUNS_FOLDER, STORE_FOLDER
from nanopnp.sweep.collect import collect
from nanopnp.sweep.document import load_sweep
from nanopnp.sweep.estimate import Estimate, estimate
from nanopnp.sweep.plan import build_plan, read_plan

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.core.stages import CancelToken

__all__ = ["RunKind", "check_kind", "plan_mesh_check", "plan_sweep", "run", "sweep_estimate"]

logger = logging.getLogger(__name__)

RunKind = Literal["study", "sweep", "mesh-check"]
"""What is run of a study: the study itself, its sweep, or its mesh check."""


def plan_sweep(
    folder: ProjectFolder,
    name: str,
    *,
    between: Callable[[], None] | None = None,
    agreed: str | None = None,
) -> Sweep:
    """Plan the sweep that a study's sweep file describes; nothing is written.

    Raises
    ------
    ProjectError
        The study has no sweep file.
    StudyChangedError
        The plan's hash is another than ``agreed``, where one is given.
    """
    folder.path("study", name)  # refuses a name that is no item's
    source = folder.sweep_file(name)
    if not source.is_file():
        raise ProjectError(
            f"The study {name} has no sweep: there is no {source}. Set its axes in the workbench, "
            "or write that file."
        )
    # The members' meshes are gated by their own walks, in the solving process.
    plan = build_plan(load_sweep(source), source=source, check_meshes=False, between=between)
    check_agreed(plan.hash, agreed)
    store = folder.store()
    return Sweep(plan, store.sweep_directory(plan.name, plan.hash), Session(store))


def plan_mesh_check(
    folder: ProjectFolder,
    name: str,
    *,
    between: Callable[[], None] | None = None,
    agreed: str | None = None,
) -> Sweep:
    """Plan a study's solves on its own mesh and three finer ones; nothing is written.

    The plan records the study, since its base case is a copy of the study's file.

    Raises
    ------
    StudyChangedError
        The study's key is another than ``agreed``, where one is given.
    """
    store = folder.store()
    study = folder.path("study", name)
    planned = plan_mesh_error(
        Case.load(study) if agreed is None else agreed_study(study, agreed),
        session=Session(store),
        write=False,
        between=between,
    )
    plan = replace(planned.plan, study=name)
    return replace(planned, plan=plan, directory=store.sweep_directory(plan.name, plan.hash))


def sweep_estimate(folder: ProjectFolder, name: str, sweep: Sweep, *, workers: int = 1) -> Estimate:
    """Return how long a planned sweep of a study will take, by the study's recorded times."""
    times = ProjectRuns(folder).stage_times(name)
    return estimate(sweep.plan, sweep.forecast(), times, workers=workers)


def check_kind(what: str) -> None:
    """Refuse a kind of run that is none of a study's three."""
    if what != "study" and what not in _PLANNERS:
        raise InvalidValueError(
            f"A run of a study is one of study, sweep and mesh-check, and not {what}."
        )


def run(  # noqa: PLR0913
    folder: ProjectFolder,
    name: str,
    *,
    what: RunKind = "study",
    time_limit_s: float | None = None,
    started: float | None = None,
    threads: int = 1,
    cancel: CancelToken | None = None,
    on_event: Callable[[RunEvent], None] | None = None,
    clock: Callable[[], float] = time.monotonic,
    agreed: str | None = None,
) -> SolveOutcome:
    """Run a study to its end; see :meth:`ProjectStudies.run`."""
    began = clock() if started is None else started
    check_time_limit(time_limit_s)
    if threads < 1:
        raise InvalidValueError(f"The run has threads={threads}. A run needs 1 thread or more.")

    def follow(case: Path, plan: Path | None = None) -> SolveOutcome:
        request = RunRequest(
            case=str(case),
            store=str(folder.root / STORE_FOLDER),
            runs=str(folder.root / RUNS_FOLDER),
            threads=threads,
            plan=None if plan is None else str(plan),
            agreed=agreed,
            study=str(folder.path("study", name)) if what == "mesh-check" else None,
        )
        return follow_solve(
            SolverProcess(request),
            time_limit_s=time_limit_s,
            started=began,
            cancel=cancel,
            on_event=on_event,
            clock=clock,
        )

    def over() -> bool:
        return time_limit_s is not None and clock() - began >= time_limit_s

    def refused(error: Exception) -> SolveOutcome:
        # As the solving process gives the refusal of a study that it reads itself.
        refusal = refusal_of(error)
        return SolveOutcome("failed", None, refusal, refusal.exit_code, False, clock() - began)

    if what == "study":
        try:
            study = folder.path("study", name)
        except ProjectError as error:
            return refused(error)
        outcome = follow(study)
        if outcome.limit_reached and outcome.directory is not None:
            # Made by this run alone: the process names no folder that was there before it wrote.
            _removed(outcome.directory)
            outcome = replace(outcome, directory=None)
        return outcome
    check_kind(what)
    limit_reached = False

    def between() -> None:
        nonlocal limit_reached
        if cancel is not None and cancel.cancelled():
            raise Cancelled("The run was cancelled while its points were planned.")
        if over():
            limit_reached = True
            raise Cancelled("The time limit was reached while the points were planned.")

    try:
        planned = _PLANNERS[what](folder, name, between=between, agreed=agreed)
        between()
        plan = planned.write()
    except Cancelled:
        return SolveOutcome("cancelled", None, None, EXIT_CANCELLED, limit_reached, clock() - began)
    except (NanopnpError, OSError) as error:
        return refused(error)
    outcome = follow(plan, plan)
    changed = outcome.refusal is not None and outcome.refusal.kind == StudyChangedError.__name__
    # A study that has changed solved no point, and points of an earlier run are not this run's.
    return outcome if outcome.state == "finished" or changed else _collected(outcome, plan)


def _collected(outcome: SolveOutcome, plan: Path) -> SolveOutcome:
    # A process ended after its cancel's grace, or killed, collected nothing; each point that it
    # finished left its record.
    try:
        collect(read_plan(plan), plan.parent)
    except (NanopnpError, OSError) as error:
        logger.warning("The points that finished are in no dataset: %s", error)
        return outcome
    return replace(outcome, directory=plan.parent)


_PLANNERS: dict[str, Callable[..., Sweep]] = {"sweep": plan_sweep, "mesh-check": plan_mesh_check}
