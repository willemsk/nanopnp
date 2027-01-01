"""What an assistant asks to have solved, as the question to the user shows it."""

from __future__ import annotations

import shlex
import subprocess
import sys
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Literal

from nanopnp.agent.budget import time_words
from nanopnp.agent.named import held_folder, held_study, within
from nanopnp.api.agreed import StudyChangedError
from nanopnp.core.errors import InvalidValueError, listed
from nanopnp.core.stages import STAGE_WORDS

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.agent.budget import Budget
    from nanopnp.api.project import Preflight, Project
    from nanopnp.api.project.runs import RebuildForecast
    from nanopnp.api.sweep import Estimate, Forecast, Sweep

__all__ = ["Foreseen", "Proposal", "What", "check_rebuild", "foreseen", "propose"]

What = Literal["study", "sweep", "mesh-check", "rebuild"]
"""What is solved: a study once, its sweep, its mesh check, or a run whose solve was removed."""

_FLAGS: Mapping[What, tuple[str, ...]] = {"sweep": ("--sweep",), "mesh-check": ("--mesh-check",)}


@dataclass(frozen=True)
class Foreseen:
    """What a run of a study would do, with its points where it has several.

    Parameters
    ----------
    study
        The forecast of the study's own run.
    planned
        The sweep or the ladder of the mesh check; None for the study alone, as the next two are.
    points
        What the points build and reuse.
    estimate
        How long the points take one after another. A mesh check has none, because its finer
        meshes take longer than any run on record.
    """

    study: Preflight
    planned: Sweep | None = None
    points: Forecast | None = None
    estimate: Estimate | None = None


def foreseen(
    project: Project, study: str, what: Literal["study", "sweep", "mesh-check"]
) -> Foreseen:
    """Return what a run of a study, of its sweep or of its mesh check would do; nothing is run.

    Raises
    ------
    NanopnpError
        If the study or its sweep is refused, as its run would be.
    """
    studies = project.studies
    found = studies.preflight(study)
    if what == "study":
        return Foreseen(found)
    planned = studies.plan_sweep(study) if what == "sweep" else studies.plan_mesh_check(study)
    estimate = studies.sweep_estimate(study, planned) if what == "sweep" else None
    return Foreseen(found, planned, planned.forecast(), estimate)


@dataclass(frozen=True)
class Proposal:
    """A solve that an assistant asks for, as the user is asked for a yes to it.

    Parameters
    ----------
    project
        The project's folder.
    study
        The study's name; of a rebuild, the name of the folder that holds the study's runs.
    run
        The run that is rebuilt, by its path in the project; None for the other three.
    points
        How many solves it counts on the budget.
    builds
        How many of the points build each stage.
    reuses
        How many of the points find each stage in the store.
    seconds
        How long the stages that build are expected to take; None where nothing on record says.
    key
        What the yes holds for: the study's key, the hash of the sweep's plan, or the hash of
        the run's manifest.
    """

    project: Path
    study: str
    what: What
    run: str | None
    points: int
    builds: Mapping[str, int]
    reuses: Mapping[str, int]
    seconds: float | None
    key: str

    def command(self, budget: Budget | None = None) -> str:
        """Return the command with which the user starts the same solve in a terminal.

        Parameters
        ----------
        budget
            What is left of it is the command's time limit. With none, the user puts one in.
        """
        if self.run is not None:
            return _typed(
                "nanopnp",
                "reproduce",
                str(self.project / self.run),
                "--store",
                str(self.project / "store"),
            )
        run = _typed(
            "nanopnp",
            "project",
            "run",
            str(self.project),
            self.study,
            *_FLAGS.get(self.what, ()),
        )
        limit = f"{budget.left_s:.0f}s" if budget is not None and budget.left_s >= 1.0 else "<time>"
        return f"{run} --time-limit {limit}"

    def words(self, budget: Budget) -> str:
        """Return the question that asks the user for a yes, with what is left of the budget."""
        solves = "1 solve" if self.points == 1 else f"{self.points} solves"
        left = "1 solve" if budget.left_solves == 1 else f"{budget.left_solves} solves"
        return " ".join(
            [
                f"Solve {self._named()} in the project {self.project}?",
                self.forecast(),
                self._time(budget),
                f"Uses {solves} of the budget for the assistant's solves. Remaining budget: "
                f"{time_words(budget.left_s)}, {left}. The solve is stopped if the time runs out.",
            ]
        )

    def _named(self) -> str:
        if self.what == "rebuild":
            return f"the run {self.run} again, whose stored solve was deleted,"
        if self.what == "study":
            return f"the study {self.study}"
        kind = "sweep" if self.what == "sweep" else "mesh check"
        points = "1 point" if self.points == 1 else f"{self.points} points"
        return f"the {kind} of the study {self.study}, {points},"

    def forecast(self) -> str:
        """Return what it builds and what it finds in the store, in words."""
        if not self.builds:
            return "Nothing to compute: every result is already stored."
        # What a part of the points reuses is said by how many of them build it.
        reuses = {stage: count for stage, count in self.reuses.items() if stage not in self.builds}
        reused = f" Reuses {self._counted(reuses)}." if reuses else ""
        return f"Computes {self._counted(self.builds)}.{reused}"

    def _counted(self, stages: Mapping[str, int]) -> str:
        # The stages of one count together, in the order in which they are walked.
        named: dict[int, list[str]] = {}
        for stage, count in stages.items():
            named.setdefault(count, []).append(STAGE_WORDS.get(stage, stage))
        if self.points == 1:
            return f"the {listed(STAGE_WORDS.get(stage, stage) for stage in stages)}"
        return ", and ".join(
            f"the {listed(names)} for "
            f"{'each point' if count == self.points else f'{count} of the points'}"
            for count, names in named.items()
        )

    def _time(self, budget: Budget) -> str:
        if not self.builds:
            return "Takes only a moment."
        if self.seconds is None:
            return "No time estimate available."
        took = time_words(self.seconds)
        about = took if self.seconds < 1.0 else f"about {took}"
        said = f"Estimated time: {about}, based on earlier runs."
        return (
            said
            if self.seconds <= budget.left_s
            else f"{said} That is longer than the remaining time."
        )


def propose(project: Project, what: What, name: str) -> Proposal:
    """Return the solve of a study, or the rebuild of a run, that a user can say yes to.

    Parameters
    ----------
    name
        The study's name, or the run's folder by its path in the project for a rebuild.

    Raises
    ------
    NanopnpError
        If the study is refused, as its run would be; if the project holds no such study or run;
        or if the run's solve is still stored.
    """
    if what == "rebuild":
        return _rebuild(project, name)
    study = held_study(project, name)
    # Read first: a change that falls before the forecast is read then moves the key, and the
    # solve is refused, where a later key would let it pass under the older forecast.
    key = None if what == "sweep" else project.studies.agreed_key(study, what)
    found = foreseen(project, study, what)
    if found.planned is None or found.points is None:
        builds = dict.fromkeys(found.study.builds, 1)
        reuses = dict.fromkeys(found.study.reuses, 1)
        seconds = None if found.study.timed is None else found.study.timed[0]
        points = 1
    else:
        builds, reuses = (
            {stage: count for stage, count in counts.items() if count}
            for counts in (found.points.builds, found.points.reused)
        )
        seconds = None if found.estimate is None else found.estimate.seconds
        points = len(found.planned.plan.points)
        key = found.planned.plan.hash if key is None else key
    assert key is not None
    return Proposal(
        project=project.root,
        study=study,
        what=what,
        run=None,
        points=points,
        builds=builds,
        reuses=reuses,
        seconds=seconds if builds else 0.0,
        key=key,
    )


def _rebuild(project: Project, name: str) -> Proposal:
    folder = held_folder(project, name)
    found = check_rebuild(project, folder)
    return Proposal(
        project=project.root,
        study=folder.parent.name,
        what="rebuild",
        run=within(project, folder),
        points=1,
        builds=dict.fromkeys(found.builds, 1),
        reuses=dict.fromkeys(found.reuses, 1),
        seconds=found.seconds,
        key=found.key,
    )


def check_rebuild(project: Project, run: Path, agreed: str | None = None) -> RebuildForecast:
    """Refuse the rebuild of a run whose solve is stored, and return what it would do.

    Parameters
    ----------
    agreed
        The :attr:`Proposal.key` of the run that the user said yes to; None for any.

    Raises
    ------
    ProjectError
        If the folder holds no run.
    InvalidValueError
        If the run's solve is still stored, or was never reached.
    StudyChangedError
        If another run stands in the folder than the one that the user said yes to.
    """
    state = project.runs.state(run)
    if state != "removed":
        why = (
            "The run's solve is still stored, so there is nothing to solve again."
            if state == "solved"
            else "The run ended before its solve, so there is no solve to repeat. Run its study."
        )
        raise InvalidValueError(f"{within(project, run)}: {why}")
    found = project.runs.rebuild_forecast(run)
    if agreed is not None and found.key != agreed:
        raise StudyChangedError(
            f"Another run stands in {within(project, run)} now than when its rebuild was agreed "
            "to, so nothing was solved. Ask for the rebuild again."
        )
    return found


def _typed(*words: str) -> str:
    # As the terminal of this computer reads them back.
    return subprocess.list2cmdline(words) if sys.platform == "win32" else shlex.join(words)
