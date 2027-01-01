"""How long a sweep will take, from the times that earlier runs recorded."""

from __future__ import annotations

import heapq
import json
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from statistics import median
from typing import TYPE_CHECKING

from nanopnp.core.errors import NanopnpError, listed
from nanopnp.core.stages import describe
from nanopnp.io.runs import RUN_RECORD_FILENAME, held_record
from nanopnp.sweep.collect import SweepCollectionError, read_member
from nanopnp.sweep.plan import PLAN_FILENAME
from nanopnp.sweep.run import MEMBERS_DIRNAME

if TYPE_CHECKING:
    from nanopnp.io.runs import RunRecord
    from nanopnp.sweep.forecast import Forecast
    from nanopnp.sweep.plan import Point, SweepPlan
    from nanopnp.sweep.run import MemberResult

__all__ = [
    "Estimate",
    "StageTimes",
    "duration",
    "estimate",
    "store_times",
    "times_of",
    "words",
]

SOLVE = "solve"

MINUTE_S = 60.0
HOUR_S = 3600.0


@dataclass(frozen=True)
class StageTimes:
    """What the stages of earlier runs took to build, in seconds.

    Parameters
    ----------
    seconds
        By stage, the time of each run that built it; the solve is left out.
    warm
        The solves that started from a neighbour's solution.
    cold
        The solves that ran the full ladder.
    runs
        The finished runs that were read, whether or not they hold a time.
    """

    seconds: Mapping[str, tuple[float, ...]]
    warm: tuple[float, ...]
    cold: tuple[float, ...]
    runs: int

    @property
    def solves(self) -> int:
        """The count of solves with a time."""
        return len(self.warm) + len(self.cold)


@dataclass(frozen=True)
class Estimate:
    """How long a sweep will take, and what the figure rests on.

    Parameters
    ----------
    seconds
        The wall time; None where a stage that builds has no recorded time.
    longest_seconds
        The time of the longest point; None as ``seconds`` is.
    workers
        The points run at once.
    solves
        The recorded solves the figure rests on.
    runs
        The finished runs that were read.
    untimed
        The stages that build and have no recorded time.
    cold_for_warm
        Whether a point that starts from a neighbour was counted at the time of a full ladder.
    """

    seconds: float | None
    longest_seconds: float | None
    workers: int
    solves: int
    runs: int
    untimed: tuple[str, ...]
    cold_for_warm: bool


def times_of(pairs: Iterable[tuple[RunRecord, MemberResult | None]]) -> StageTimes:
    """Return the stage times of finished runs, each with its member where it is a sweep's point."""
    seconds: dict[str, list[float]] = {}
    warm: list[float] = []
    cold: list[float] = []
    runs = 0
    for record, member in pairs:
        runs += 1
        started = None if member is None or member.warm_start is None else member.warm_start
        for stage in record.stages:
            if stage.took is None:
                continue
            if stage.name != SOLVE:
                seconds.setdefault(stage.name, []).append(stage.took)
            elif started is not None and started.get("status") == "warm":
                warm.append(stage.took)
            else:
                cold.append(stage.took)
    return StageTimes(
        seconds={name: tuple(each) for name, each in seconds.items()},
        warm=tuple(warm),
        cold=tuple(cold),
        runs=runs,
    )


def store_times(
    folders: Iterable[Path], plan: SweepPlan, *, runs: Path | None = None
) -> StageTimes:
    """Return the stage times of the runs on record over a plan's base case.

    A file that does not read is passed over, and a folder or a run given twice counts once.

    Parameters
    ----------
    folders
        The folders of sweeps to read; one whose plan names another base case is passed over.
    runs
        A folder of runs, of which those of the base case itself count too.
    """
    base = plan.base_path.resolve()
    found: dict[Path, tuple[RunRecord, MemberResult | None]] = {}
    for folder in dict.fromkeys(each.resolve() for each in folders):
        if _base_of(folder / PLAN_FILENAME) != base:
            continue
        for path in sorted((folder / MEMBERS_DIRNAME).glob("*.json")):
            try:
                member = read_member(path)
            except SweepCollectionError:
                continue
            if member.directory is None:
                continue
            run = (folder / member.directory).resolve()
            record = held_record(run)
            if record is not None and SOLVE in record.artefacts:
                found.setdefault(run, (record, member))
    for path in sorted(runs.glob(f"*/{RUN_RECORD_FILENAME}")) if runs is not None else ():
        record = held_record(path.parent)
        if record is not None and record.case == plan.base_hash and SOLVE in record.artefacts:
            found.setdefault(path.parent.resolve(), (record, None))
    return times_of(found.values())


def _base_of(path: Path) -> Path | None:
    # The one line of a plan that says whose it is; its points are not checked for that.
    try:
        parsed = json.loads(path.read_text(encoding="utf-8"))
        return Path(parsed["base"]["path"]).resolve()
    except (OSError, ValueError, KeyError, TypeError):
        return None


def estimate(plan: SweepPlan, forecast: Forecast, times: StageTimes, *, workers: int) -> Estimate:
    """Return how long the sweep takes to run what ``forecast`` says is left to build.

    A finer mesh of a ladder that estimates a mesh error has no recorded time: it takes many times
    as long as the mesh whose times are on record.

    Parameters
    ----------
    workers
        The points run at once, at least 1.
    """
    typical = {name: median(each) for name, each in times.seconds.items() if each}
    warm = median(times.warm) if times.warm else None
    cold = median(times.cold) if times.cold else None

    def took(point: Point, stage: str) -> float | None:
        if stage != SOLVE:
            return typical.get(stage)
        first, second = (cold, warm) if point.parent is None else (warm, cold)
        return second if first is None else first

    finer = {index for ladder in plan.ladders for index in ladder[1:]}
    untimed: dict[str, None] = {}
    cold_for_warm = False
    seconds: list[float] = []
    for point, stages in zip(plan.points, forecast.points, strict=True):
        total = 0.0
        for stage in stages:
            time = None if point.index in finer else took(point, stage)
            if time is None:
                untimed.setdefault(stage)
                continue
            total += time
            cold_for_warm |= stage == SOLVE and point.parent is not None and warm is None
        seconds.append(total)
    return Estimate(
        seconds=None
        if untimed
        else sum(_makespan(seconds[first:last], workers) for first, last in plan.waves()),
        longest_seconds=None if untimed else max(seconds, default=0.0),
        workers=workers,
        solves=times.solves,
        runs=times.runs,
        untimed=tuple(untimed),
        cold_for_warm=cold_for_warm and not untimed,
    )


def _makespan(seconds: Sequence[float], workers: int) -> float:
    # Each point goes, in plan order, to the worker that is free first.
    free = [0.0] * max(workers, 1)
    for each in seconds:
        heapq.heapreplace(free, free[0] + each)
    return max(free)


def duration(seconds: float) -> str:
    """Return a time in words, rounded as an estimate deserves: ``2 h 10 min``."""
    if seconds < MINUTE_S:
        return "under 1 min"
    minutes = round(seconds / MINUTE_S)
    if minutes < 60:
        return f"{minutes} min"
    tens = 10 * round(seconds / (10 * MINUTE_S))
    if tens < 600:
        hours, rest = divmod(tens, 60)
        return f"{hours} h {rest} min" if rest else f"{hours} h"
    return f"{round(seconds / HOUR_S)} h"


def words(estimate: Estimate, *, at: str, of: str) -> str:
    """Return an estimate as a sentence, with its basis.

    Parameters
    ----------
    at
        What runs at once, in the plural, such as ``workers``.
    of
        What the earlier solves are of, such as ``this study``.
    """
    if estimate.seconds is None:
        if not estimate.runs:
            return "No estimate yet: run the study once."
        return (
            "No estimate yet: no run on record holds a time for "
            f"{listed(f'the {_stage_words(name)}' for name in estimate.untimed)}."
        )
    if not estimate.longest_seconds:
        return "Nothing is left to solve."
    said = duration(estimate.seconds)
    about = said.capitalize() if said.startswith("under") else f"About {said}"
    # The solves are the basis, and the runs where what is left holds no solve that was timed.
    basis = (
        _counted(estimate.solves, "earlier solves")
        if estimate.solves
        else _counted(estimate.runs, "earlier runs")
    )
    sentence = f"{about} at {_counted(estimate.workers, at)}, from {basis} of {of}."
    if estimate.cold_for_warm:
        sentence += (
            " Points that start from a neighbour are counted as first runs, so it is likely less."
        )
    return sentence


def _counted(count: int, plural: str) -> str:
    if count != 1:
        return f"{count} {plural}"
    # The noun is the first word that ends in s, as in "parallel solves" and "earlier solves".
    noun = next(word for word in plural.split() if word.endswith("s"))
    return f"1 {plural.replace(noun, noun.removesuffix('s'), 1)}"


def _stage_words(name: str) -> str:
    try:
        title = describe(name).title
    except NanopnpError:  # an extension's own stage
        return name
    return title if title[1:2].isupper() else title[0].lower() + title[1:]
