"""What a study holds and what is held of it, which each read and write starts from."""

from __future__ import annotations

from collections.abc import Hashable, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING

from nanopnp.core.errors import InvalidValueError, UnknownNameError
from nanopnp.gui.web.blocked import study_blocked
from nanopnp.gui.web.fields import plain
from nanopnp.gui.web.runs import Scheduler, cluster_script
from nanopnp.gui.web.study import (
    Listed,
    ListedSweep,
    Planned,
    StudyModel,
    SweepMode,
    SweepRows,
    axes,
    axis_paths,
    listed_runs,
    listed_sweeps,
    planned,
    planned_so_far,
    read_sweep,
    sweep_estimate,
    sweep_rows,
)
from nanopnp.gui.workbench.interface import Look
from nanopnp.gui.workbench.suites.study.words import (
    NAME,
    NO_SWEEP,
    NOT_CHECKED,
    PLAN_TOPIC,
    _ended,
    _key,
    run_state,
)

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.api.project.runs import Staleness
    from nanopnp.gui.workbench.interface import Context
    from nanopnp.gui.workbench.opened import Opened
    from nanopnp.gui.workbench.suites.study.side import StudySide
    from nanopnp.sweep.estimate import Estimate


@dataclass(frozen=True)
class RunsListed:
    """What *Runs* lists of a study: its runs, then its sweeps with their points."""

    runs: list[Listed]
    sweeps: list[ListedSweep]


# What no file holds of one study: what is shown, the run picked and the adders' boxes.
@dataclass
class _Held:
    whole: bool = False
    picked: str | None = None
    boxes: dict[str, str] = field(default_factory=dict)
    more: str | None = None
    mode: SweepMode = "every"
    # Whether a CSV of points chosen next stays linked, or is copied in; None until it is set.
    linked: bool | None = None
    scheduler: Scheduler = "slurm"
    seen: Hashable = None
    # The folder names of the sweeps whose points *Runs* lists.
    opened: set[str] = field(default_factory=set)
    # The key of the run or point the picked one is compared with.
    other: str | None = None


class _StudyRead:
    def __init__(self, opened: Opened, side: StudySide) -> None:
        self.opened = opened
        self._side = side

    def model(self, context: Context, item: str) -> StudyModel:
        """Return the study ``item`` names, over the window's queue."""
        project = context.project
        if project is None:
            raise InvalidValueError("No project is open. Open or create one first.")
        name = item.removeprefix(f"{NAME}/")
        if name not in project.items("study"):
            raise UnknownNameError(f"The project has no study {name}.")
        return StudyModel(project, name, self.opened.bench.queue)

    def held(self, model: StudyModel) -> _Held:
        """Return what is held of the study: what is shown, the run picked, the typed boxes."""
        with self._side.lock:
            return self._side.kept.setdefault(_key(model), _Held())

    def comparable(self, model: StudyModel, rows: RunsListed) -> dict[str, tuple[str, Path]]:
        """Return each run and point that holds a record, by its key: its name and its folder."""
        found = {run.key: (run.name, run.record) for run in rows.runs if run.record is not None}
        labels = axis_paths(model) if rows.sweeps else {}
        for sweep in rows.sweeps:
            total = len(sweep.points)
            for point in sweep.points:
                if point.record is not None:
                    # Two sweeps of a study label their points alike. The point's place comes first,
                    # so that a box narrower than the name shows it.
                    named = sweep.named(labels)
                    name = f"Point {point.index + 1} of {total}, {named[:1].lower()}{named[1:]}"
                    found[point.key] = (name, point.record)
        return found

    def other(self, model: StudyModel, names: Mapping[str, object]) -> str | None:
        """Return the key of the run the picked one is compared with, where it is still listed."""
        key = self.held(model).other
        picked = self.picked(model)
        return key if key in names and (picked is None or picked.key != key) else None

    def stale(self, model: StudyModel, rows: Sequence[Listed]) -> dict[str, Staleness]:
        """Return what makes each solved run of ``rows`` out of date, by its key, where one is."""
        # Two sweeps that share a point share its run.
        solved: dict[Path, list[str]] = {}
        for row in rows:
            if row.record is not None and run_state(row)[0] == "built":
                solved.setdefault(row.record, []).append(row.key)
        found = self.opened.outdated.of(model.project, tuple(solved))
        return {key: answer for run, answer in found.items() if answer.stale for key in solved[run]}

    def rows(self, model: StudyModel) -> RunsListed:
        """Return what *Runs* lists: the study's runs, then its sweeps, each the newest first."""
        queue = self.opened.bench.queue
        return RunsListed(listed_runs(model, queue), listed_sweeps(model, queue))

    def picked(
        self, model: StudyModel, rows: RunsListed | None = None
    ) -> Listed | ListedSweep | None:
        """Return the row picked, a point's too, else the newest run, else the newest sweep.

        An entry picked stays picked while the queue holds it: a run as its record once it wrote
        one, else as the entry, ended or not; a sweep's point as that point. A point stays picked
        while its sweep is shut.
        """
        rows = self.rows(model) if rows is None else rows
        points = [point for sweep in rows.sweeps for point in sweep.points]
        key = self.held(model).picked
        if key is not None and key.startswith("entry:"):
            number = key.removeprefix("entry:")
            held = (row for row in (*rows.runs, *points) if number in row.numbers)
            key = next((row.key for row in held), None)
        listed: list[Listed | ListedSweep] = [*rows.runs, *rows.sweeps]
        found = next((row for row in (*listed, *points) if row.key == key), None)
        return found or next(iter(listed), None)

    def _threads(self) -> int:
        return int(str(self.opened.settings.value("threads_per_solve")))

    def _rows(self, model: StudyModel) -> SweepRows | None:
        read = read_sweep(model)
        if not read.axes and read.refusal is None:
            return SweepRows(self.held(model).mode)
        return sweep_rows(read.axes, read.refusal) if read.axes else None

    def keeps_linked(self, model: StudyModel) -> bool:
        """Return whether a CSV chosen next stays linked: as set, else as the sweep's CSV is now."""
        held = self.held(model).linked
        return any(axis.csv is not None for axis in axes(model)) if held is None else held

    def at_once(self) -> int:
        """Return how many solves the workbench runs at once, its setting *Parallel solves*."""
        return int(str(self.opened.settings.value("solves_at_once")))

    def planned(self, model: StudyModel, *, whole: bool = False) -> Planned:
        """Return the study's sweep planned, or with ``whole`` false what is known of it by now.

        What is not known yet is named on ``PLAN_TOPIC`` once it is.
        """
        ended, cleaned = _ended(self.opened), self.opened.cleaned
        if whole:
            return planned(model, ended, cleaned)

        def told() -> None:
            self.opened.later((PLAN_TOPIC, *_key(model)), 0.0, lambda: (PLAN_TOPIC,))

        return planned_so_far(model, ended, cleaned, told=told)

    def estimated(
        self, model: StudyModel, found: Planned, *, cold: bool = False
    ) -> Estimate | None:
        """Return how long the sweep ``found`` will take here; None where that is not known.

        With ``cold``, every solve is counted at the time of a full ladder.
        """
        return sweep_estimate(
            model, found, workers=self.at_once(), ended=_ended(self.opened), cold=cold
        )

    def script(
        self, model: StudyModel, found: Planned, look: Look
    ) -> tuple[tuple[Path, ...], str | None]:
        """Return the files of the sweep's cluster script, or none and why it cannot be written."""
        reason = self._sweep_held(model, found, look)
        if reason is not None or found.plan is None:
            return (), reason or NO_SWEEP
        try:
            texts = cluster_script(
                model.project, found.plan, self.held(model).scheduler, workers=self.at_once()
            )
        except InvalidValueError as error:
            return (), plain(str(error), look)
        return tuple(texts), None

    # Why the sweep ``found`` neither runs nor is scripted, or None where it may.
    def _sweep_held(self, model: StudyModel, found: Planned, look: Look) -> str | None:
        read = read_sweep(model)
        if read.refusal is not None:
            if not read.axes:
                return "The sweep's file cannot be loaded. See the note for the reason."
            # A CSV among several axes, a form the rows do not hold, has no row to say it.
            row = "the note" if sweep_rows(read.axes) is None else "the row of its axis"
            return f"The CSV of points cannot be read. See {row} for the reason."
        if not read.axes:
            return "Add an axis to sweep."
        # A point takes its axis's value for the study's: the plan says whether one is refused.
        if found.checking:
            return NOT_CHECKED
        if found.refusal is None:
            return None
        blocked = study_blocked(model, look)
        if blocked is None or blocked.path in [
            path for axis in axes(model) for path in axis.paths()
        ]:
            return "The sweep cannot be planned. See the note for the reason."
        return blocked.first
