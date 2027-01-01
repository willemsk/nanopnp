"""A study's runs and sweeps in the queue, and a run unfolded to its convergence."""

from __future__ import annotations

import json
import logging
import math
from collections.abc import Callable, Iterable, Sequence
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal, cast

import yaml

from nanopnp.api.project import Project
from nanopnp.api.solver import RunRequest, SolverProcess
from nanopnp.core.errors import NanopnpError
from nanopnp.gui.convergence import RESIDUAL, UPDATE, Band, ConvergenceModel
from nanopnp.gui.run_model import RunControl
from nanopnp.gui.web.chart import Axis as ChartAxis
from nanopnp.gui.web.chart import Band as ChartBand
from nanopnp.gui.web.chart import Chart, Panel, Series
from nanopnp.gui.web.numbers import science
from nanopnp.gui.web.plane import SERIES
from nanopnp.gui.web.queue import LOCK, Cause, Entry, Queue, cause_of
from nanopnp.io.artefact import SWEEP_SCHEMA
from nanopnp.io.case import CaseValidationError
from nanopnp.io.manifest import MANIFEST_FILENAME
from nanopnp.io.project import (
    FOLDERS,
    RUNS_FOLDER,
    STORE_FOLDER,
    SWEEPS_FOLDER,
    ItemKind,
    project_lock,
)
from nanopnp.io.runs import RunRecord, read_record
from nanopnp.io.store import Store, atomic_write_bytes
from nanopnp.plot.data import NewtonRung, newton_history
from nanopnp.sweep import cluster
from nanopnp.sweep.collect import collect
from nanopnp.sweep.document import Axis, load_sweep, loads_sweep
from nanopnp.sweep.plan import (
    PLAN_FILENAME,
    SweepPlan,
    SweepPlanError,
    read_plan,
)

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.api.sweep import Sweep

__all__ = [
    "OTHER_SOLVE_NOTE",
    "RUNG_COLUMNS",
    "RUNS_TOOL",
    "SCHEDULERS",
    "SERVED_NOTE",
    "Scheduler",
    "cluster_script",
    "convergence_chart",
    "mesh_label",
    "queue_planned",
    "queue_points",
    "queue_rebuild",
    "queue_run",
    "queue_sweep",
    "recorded_convergence",
    "rung_rows",
    "sweep_file",
    "sweep_label",
    "write_script",
    "write_sweep",
]

logger = logging.getLogger(__name__)

RUNG_COLUMNS: list[dict[str, str]] = [
    {"name": "number", "label": "#", "field": "number", "align": "right"},
    {"name": "rung", "label": "Continuation step", "field": "rung", "align": "left"},
    {"name": "steps", "label": "Steps", "field": "steps", "align": "right"},
    {"name": "closed_on", "label": "Closed on", "field": "closed_on", "align": "left"},
    {"name": "last", "label": "Last update", "field": "last", "align": "right"},
    {"name": "damping", "label": "Least damping", "field": "damping", "align": "right"},
    {"name": "forced", "label": "Forced", "field": "forced", "align": "right"},
    {"name": "note", "label": "Note", "field": "note", "align": "left"},
]
"""The columns of a run's rung table."""

RUNS_TOOL = "study:runs"
"""The tool a run's line in the queue opens under its study: Study's Runs."""

# The column's head says that these are what closed the rung.
_CLOSED = {"residual": "residual", "update": "update", "": "—"}

_AXES = ("Newton step", "Residual, update")


def _request(
    project: Project,
    case: Path,
    *,
    threads: int,
    upto: str | None = None,
    plan: Path | None = None,
    index: int | None = None,
    agreed: str | None = None,
    study: Path | None = None,
) -> RunRequest:
    return RunRequest(
        case=str(case),
        store=str(project.root / STORE_FOLDER),
        upto=upto,
        runs=str(project.root / RUNS_FOLDER),
        threads=threads,
        plan=None if plan is None else str(plan),
        index=index,
        agreed=agreed,
        study=None if study is None else str(study),
    )


def _queued(
    queue: Queue,
    label: str,
    request: RunRequest,
    *,
    after: tuple[Entry, ...] = (),
    then: Callable[[], None] | None = None,
    study: str = "",
) -> Entry:
    process = SolverProcess(request)
    control = RunControl(process=process)
    entry = queue.add(
        label,
        start=process.start,
        cancel=process.cancel,
        run=control.model,
        after=after,
    )
    entry.study = study
    entry.item = f"study/{study}"
    entry.tool = RUNS_TOOL
    # Called by the queue as the entry ends, so a member dropped unstarted counts as one ended.
    entry.then = then

    copied = 0
    shown = ""

    def poll() -> None:
        nonlocal copied, shown
        model = control.poll()
        for line in model.log[copied:]:
            queue.say(f"{label}: {line}", entry)
        copied = len(model.log)
        progress = model.progress_line()
        if progress != shown:
            shown = progress
            queue.moved += 1
        if not model.settled or entry.ended:
            return
        if model.state == "finished" and (entry.voided is None or not entry.voided()):
            queue.set(entry, "done")
        else:
            stopped = model.state in ("cancelled", "finished")
            cause: Cause = "dropped" if stopped else cause_of(model.exit_code)
            queue.set(entry, "failed", cause)

    entry.poll = poll
    return entry


def queue_run(
    queue: Queue,
    project: Project,
    study: str,
    *,
    threads: int = 1,
    upto: str | None = None,
    agreed: str | None = None,
) -> Entry:
    """Queue a study's walk, which writes its record into ``runs/<study>/``.

    It starts when the queue has a slot, its solve pinned to ``threads``. A whole walk is one of
    the study's runs, which Study's *Runs* counts and the queue's line names by its place there.

    Parameters
    ----------
    agreed
        The study's key as its run was agreed to: the run fails, with nothing solved, where the
        study has another as it starts. None runs the study as it is then, and so does *Retry*,
        which is the user's own run.
    """
    request = _request(
        project, project.path("study", study), threads=threads, upto=upto, agreed=agreed
    )
    entry = _queued(
        queue, f"{study} run" if upto is None else f"{study} to {upto}", request, study=study
    )
    entry.counted = upto is None

    def again() -> None:
        queue_run(queue, project, study, threads=threads, upto=upto)

    entry.again = again
    queue.pump()
    return entry


def queue_rebuild(
    queue: Queue,
    project: Project,
    run: Path,
    *,
    threads: int = 1,
    study: str | None = None,
    agreed: str | None = None,
) -> Entry:
    """Queue the rebuild of a run whose solve was cleaned from the store.

    The entry fails naming each recorded scalar the rebuilt run moved.

    Parameters
    ----------
    study
        The study the run belongs to; None takes its folder's parent, as a study's own run is
        filed. A sweep's member is filed in the store, and names its study here.
    agreed
        The hash of the run's manifest as its rebuild was agreed to: the entry fails, with nothing
        solved, where another run stands in the folder as it starts. None rebuilds the run that
        stands there then, and so does *Retry*, which is the user's own rebuild.
    """
    study = study or run.parent.name
    request = RunRequest(
        case=str(run / "case.yaml"),
        store=str(project.root / STORE_FOLDER),
        runs=str(project.root / RUNS_FOLDER),
        threads=threads,
        rebuild=str(run),
        agreed=agreed,
    )
    entry = _queued(queue, f"{study}: solve {run.name[:12]} again", request, study=study)

    def again() -> None:
        queue_rebuild(queue, project, run, threads=threads, study=study)

    entry.again = again
    queue.pump()
    return entry


def sweep_label(study: str, index: int, total: int) -> str:
    """Return the queue's label of a sweep's point, its index counted from 0."""
    return f"{study} sweep, point {index + 1} of {total}"


def mesh_label(study: str, index: int, total: int) -> str:
    """Return the queue's label of a mesh check's solve, its index counted from 0."""
    return f"{study} mesh check, mesh {index + 1} of {total}"


def sweep_file(project: Project, study: str) -> Path:
    """Return the file a study's sweep is kept in."""
    return project.root / SWEEPS_FOLDER / f"{study}.sweep.yaml"


def _filed(path: str, value: Any) -> Any:  # noqa: ANN401 - an axis's value
    # A value as a sweep's file holds it: a model's name as its file beside the study.
    if not path.startswith("models.") or str(value).endswith(".yaml"):
        return value
    folder = FOLDERS[cast("ItemKind", path.removeprefix("models."))]
    return f"../{folder}/{value}.yaml"


def write_sweep(project: Project, study: str, axes: Sequence[Axis]) -> Path:
    """Write a study's sweep over ``axes`` and return its file.

    An axis over ``models.<kind>`` takes model names, written as their files beside the study.
    The name and the workers of the file already there are kept.

    Raises
    ------
    CaseValidationError
        If the file there does not read or varies another case, or the axes form no sweep
        document, such as two of one name; nothing is written.
    """
    with project_lock(project.root):
        return _write_sweep(project, study, axes)


def _write_sweep(project: Project, study: str, axes: Sequence[Axis]) -> Path:
    target = sweep_file(project, study)
    # Its CSV unread, so that a sweep whose CSV is gone can still be written over.
    held = load_sweep(target, read_linked=False) if target.is_file() else None
    base = None if held is None else held.base_path(target)
    if base is not None and (base.parent.name, base.stem) != (FOLDERS["study"], study):
        raise CaseValidationError(
            f"The sweep in {target} varies {base}, not the study {study}, so it is not changed "
            f"here. Set its base to ../{FOLDERS['study']}/{study}.yaml first."
        )
    written: list[dict[str, Any]] = []
    for axis in axes:
        drawn = axis.written()
        if axis.path is not None and axis.values is not None:
            drawn["values"] = [_filed(axis.path, value) for value in axis.values]
        if axis.assignments is not None:
            drawn["assignments"] = [
                {path: _filed(path, value) for path, value in step.items()}
                for step in axis.assignments
            ]
        written.append(drawn)
    document = {
        "schema": SWEEP_SCHEMA,
        "name": study if held is None else held.name,
        "base": f"../{FOLDERS['study']}/{study}.yaml",
        "axes": written,
        **({} if held is None or held.workers is None else {"workers": held.workers}),
    }
    text = yaml.safe_dump(document, sort_keys=False)
    # Read back before it is written: a file its loader refuses would hide every axis.
    loads_sweep(text, source=str(target), beside=target.parent)
    # A new project has no sweeps folder until its first sweep.
    target.parent.mkdir(parents=True, exist_ok=True)
    atomic_write_bytes(target, text.encode("utf-8"))
    return target


def _write_planned(project: Project, study: str) -> tuple[SweepPlan, Path]:
    # The study's sweep planned, its plan written into the sweep's own folder.
    planned = project.studies.plan_sweep(study)
    planned.write()
    return planned.plan, planned.directory


Scheduler = Literal["slurm", "shell"]
SCHEDULERS: dict[Scheduler, str] = {"slurm": "Slurm", "shell": "Shell script"}
"""What a cluster script is written for, with the title each shows."""


def cluster_script(
    project: Project,
    plan: SweepPlan,
    scheduler: Scheduler,
    *,
    workers: int,
    longest_seconds: float | None = None,
) -> dict[Path, str]:
    """Return the script that runs a study's planned sweep on a cluster, by file; none is written.

    The first file is the one to run.

    Parameters
    ----------
    workers
        The points a plain script runs at once.
    longest_seconds
        What the longest point is estimated to take on the one thread a job has: a Slurm job's
        limit is twice that where it passes the library's own, which None leaves.

    Raises
    ------
    InvalidValueError
        Slurm cannot read the project's folder as written, as where it holds a space.
    """
    root = project.root
    folder = project.session().store.sweep_directory(plan.name, plan.hash)
    plan_file = folder / PLAN_FILENAME
    store, runs = root / STORE_FOLDER, root / RUNS_FOLDER
    if scheduler == "shell":
        out = folder / "run.sh"
        return cluster.shell(
            plan, plan_file, store=store, runs=runs, workdir=root, out=out, workers=workers
        )
    limit = cluster.TIME_LIMIT
    if longest_seconds is not None:
        hours, minutes, _ = (int(part) for part in limit.split(":"))
        needed = math.ceil(2.0 * longest_seconds / 60.0)
        if needed > 60 * hours + minutes:
            limit = f"{needed // 60:02d}:{needed % 60:02d}:00"
    out = folder / "submit.sh"
    return cluster.slurm(plan, plan_file, store=store, runs=runs, workdir=root, out=out, time=limit)


def write_script(
    project: Project,
    study: str,
    scheduler: Scheduler,
    *,
    workers: int,
    longest_seconds: float | None = None,
) -> tuple[Path, ...]:
    """Plan a study's sweep and write its cluster script beside the plan; return the files.

    See :func:`cluster_script` for the parameters.
    """
    plan, _ = _write_planned(project, study)
    texts = cluster_script(
        project, plan, scheduler, workers=workers, longest_seconds=longest_seconds
    )
    for path, text in texts.items():
        # As bytes: bash reads no carriage return, which a text written on Windows would hold.
        atomic_write_bytes(path, text.encode("utf-8"))
    return tuple(texts)


def queue_sweep(
    queue: Queue, project: Project, study: str, *, threads: int = 1
) -> tuple[Entry, ...]:
    """Plan a study's sweep, write the plan, and queue every point of it (:func:`queue_points`)."""
    planned = project.studies.plan_sweep(study)
    planned.write()
    return queue_planned(queue, project, study, planned, threads=threads)


def queue_planned(
    queue: Queue,
    project: Project,
    study: str,
    planned: Sweep,
    *,
    threads: int = 1,
    agreed: str | None = None,
) -> tuple[Entry, ...]:
    """Queue every point of a planned sweep or mesh check of a study, whose plan is written.

    Parameters
    ----------
    agreed
        As :func:`queue_points` takes it.
    """
    points = range(len(planned.plan.points))
    folder = planned.directory.name
    return queue_points(queue, project, study, folder, points, threads=threads, agreed=agreed)


def queue_points(
    queue: Queue,
    project: Project,
    study: str,
    sweep: str,
    indices: Iterable[int],
    *,
    threads: int = 1,
    agreed: str | None = None,
) -> tuple[Entry, ...]:
    """Queue some points of the sweep of the folder ``sweep``, wave by wave, over its plan.

    A point starts once every point of an earlier wave that is queued, here or before, has ended,
    as its warm start needs. Its earlier entries lose their *Retry*, so that a point is queued
    again from its newest entry alone. The dataset is collected when the last entry of the sweep
    ends.

    Parameters
    ----------
    agreed
        The key of what was agreed to: a sweep's plan by its hash, and a mesh check's study, whose
        plan is made on a copy of it. A point fails, with nothing solved, where the study has
        changed as it starts. None checks nothing, and so does *Retry*.

    Raises
    ------
    SweepPlanError
        The sweep's plan does not read; nothing is queued.
    """
    directory = project.root / SWEEPS_FOLDER / sweep
    plan_file = directory / PLAN_FILENAME
    try:
        plan = read_plan(plan_file)
    except (AttributeError, KeyError, OSError, TypeError, ValueError) as error:
        raise SweepPlanError(
            "The sweep's plan is missing or cannot be read, so none of its points can run. Run "
            "the sweep again from Sweep.",
            file=plan_file.relative_to(project.root).as_posix(),
        ) from error
    # A mesh check's plan alone names its study, because its base case is a copy of it.
    checks = plan.study is not None
    kind = "mesh check" if checks else "sweep"
    chosen = sorted((plan.point(index) for index in set(indices)), key=lambda p: (p.wave, p.index))

    def gather() -> None:
        # Another entry of the sweep may still run: a point retried beside the ones left.
        if not all(entry.ended for entry in queue.entries if entry.sweep == sweep):
            return
        try:
            collect(read_plan(plan_file), directory)
        except (NanopnpError, OSError, ValueError) as error:
            logger.warning("The %s %s was not collected: %s", kind, plan.name, error)
            queue.say(f"{study} {kind} not collected: {error}")
            return
        queue.say(f"collected {study} {kind} into {directory.relative_to(project.root)}")

    def member(index: int, after: tuple[Entry, ...]) -> Entry:
        request = _request(
            project,
            plan_file,
            threads=threads,
            plan=plan_file,
            index=index,
            agreed=agreed,
            study=project.path("study", study) if checks and agreed is not None else None,
        )
        label = (mesh_label if checks else sweep_label)(study, index, len(plan.points))
        entry = _queued(queue, label, request, after=after, then=gather, study=study)
        entry.point, entry.sweep, entry.index = True, sweep, index

        def again() -> None:
            queue_points(queue, project, study, sweep, (index,), threads=threads)

        entry.again = again
        return entry

    entries: list[Entry] = []
    # Held over them all, so that none starts, or ends and collects, before the last is queued.
    with LOCK:
        for entry in queue.entries:
            if entry.sweep == sweep and entry.index in {point.index for point in chosen}:
                entry.again = None
        live = [
            (plan.point(entry.index).wave, entry)
            for entry in queue.entries
            if entry.sweep == sweep and entry.index is not None and not entry.ended
        ]
        for point in chosen:
            after = tuple(entry for wave, entry in live if wave < point.wave)
            entries.append(member(point.index, after))
            live.append((point.wave, entries[-1]))
        queue.pump()
    return tuple(entries)


def _silence(band: Band) -> str:
    if band.steps:
        return ""
    if band.reporting is None:
        return "no Newton step recorded"
    if not band.reporting:
        return "no Newton steps"
    return "converged on entry" if band.closed else ""


SERVED_NOTE = "This solve was already stored. These are its original steps."
"""The note a replayed record adds when its run took its solve from the store."""


def recorded_convergence(
    directory: Path, store: Store | None = None, *, record: RunRecord | None = None
) -> ConvergenceModel | None:
    """Return a recorded run's convergence, replayed from its solve's stored Newton history.

    None where the run reached no solve, the store no longer holds it, or the solve predates the
    history. A rung recorded without its tolerance takes the run's resolved Newton tolerance.

    Parameters
    ----------
    store
        The project's store, read before the one the record names: a project moved or copied
        keeps its store and its records' old folder.
    record
        The run's record where the caller has read it; None reads it.
    """
    record = read_record(directory) if record is None else record
    solve = record.artefacts.get("solve")
    root = record.store
    if solve is None:
        return None
    stores = [*([store] if store is not None else []), *([Store(Path(root))] if root else [])]
    schema, digest = solve.schema_, solve.hash
    artefact = next(
        (found for each in stores if (found := each.get(schema, digest, mark=False)) is not None),
        None,
    )
    rungs = None if artefact is None else newton_history(artefact)
    if artefact is None or rungs is None:
        return None
    # The solve's key holds the tolerance it ran with, whatever the release's default now is.
    newton = artefact.parameters.get("newton")
    keyed = newton.get("relative_tolerance") if isinstance(newton, dict) else None

    model = ConvergenceModel()
    for index, rung in enumerate(rungs):
        tolerance = rung.tolerance if rung.tolerance is not None else keyed
        model.rung(
            rung.name,
            rung.stage,
            index,
            len(rungs),
            rung.reporting,
            float(tolerance) if isinstance(tolerance, int | float) else math.nan,
        )
        model.bands[-1].forced_known = rung.forced is not None
        trials = rung.trials if rung.trials is not None else [1] * len(rung.iteration)
        forced = rung.forced if rung.forced is not None else [False] * len(rung.iteration)
        for step in range(len(rung.iteration)):
            model.step(
                int(rung.iteration[step]),
                float(rung.residual[step]),
                float(rung.update[step]),
                float(rung.damping[step]),
                int(trials[step]),
                bool(forced[step]),
            )
    model.settle(finished=True)
    model.count_omitted()
    if not _made_by(rungs, directory):
        model.note = OTHER_SOLVE_NOTE
    elif any(stage.name == "solve" and stage.cached for stage in record.stages):
        model.note = SERVED_NOTE
    return model


OTHER_SOLVE_NOTE = "These steps are from another solve and differ from this run's record."
"""The note a replayed record adds when the stored history differs from the run's manifest."""


def _made_by(rungs: Sequence[NewtonRung], directory: Path) -> bool:
    # A rebuild, or a warm-started solve of an evicted key, rewrites the history under the key the
    # record names; the run's own manifest keeps each rung's name and Newton iterations.
    try:
        manifest = json.loads((directory / MANIFEST_FILENAME).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return True
    solver = manifest.get("solver") if isinstance(manifest, dict) else None
    run = solver.get("run") if isinstance(solver, dict) else None
    recorded = run.get("rungs") if isinstance(run, dict) else None
    if not isinstance(recorded, list):
        return True
    if len(recorded) != len(rungs):
        return False
    for entry, rung in zip(recorded, rungs, strict=True):
        if not isinstance(entry, dict):
            return False
        newton = entry.get("newton")
        steps = newton.get("iterations", 0) if isinstance(newton, dict) else 0
        if entry.get("rung") != rung.name or steps != len(rung.iteration):
            return False
    return True


# The least of 1, 2 and 5 times a power of ten that spans ``span`` in at most ``most`` steps.
def _nice_step(span: float, most: int) -> int:
    power = 1
    while True:
        for factor in (1, 2, 5):
            if span / (factor * power) <= most:
                return factor * power
        power *= 10


def convergence_chart(model: ConvergenceModel) -> Chart:
    """Return a run's convergence chart: a band per rung, the residual and the update on decades.

    A silent rung's band says which silence it is, and each curve breaks at every band's start,
    so none is drawn across a rung. No threshold is drawn, the tolerance being the rung's own. A
    solve served from the store draws nothing and says so.
    """
    x_label, y_label = _AXES
    named = "Convergence of the run"
    if not model.bands:
        empty = Panel(ChartAxis(x_label, range=(0.0, 1.0)), ChartAxis(y_label, "log", (0.1, 10.0)))
        return Chart((empty,), notes=(model.summary,), label=f"{named}: nothing drawn")
    x_low, x_high = model.x_range
    y_low, y_high = model.y_range
    bands = tuple(
        ChartBand(
            f"rung-{index}",
            model.extent(band),
            label=band.name,
            # A band too narrow for its name shows the rung's number, as the table does.
            short=str(index + 1),
            note=_silence(band),
            shaded=index % 2 == 0,
        )
        for index, band in enumerate(model.bands)
    )
    series: list[Series] = []
    for kind, title, colour, dash in (
        (RESIDUAL, "Residual", SERIES[0], ()),
        (UPDATE, "Relative update", SERIES[1], (5.0, 3.0)),
    ):
        x: list[float] = []
        y: list[float | None] = []
        for band in model.bands:
            x.append(model.extent(band)[0])
            y.append(None)
            for at, value in model.samples(band, kind):
                x.append(at)
                y.append(value)
        series.append(Series(kind, title, tuple(x), tuple(y), colour, dash, marks=True))
    step = _nice_step(x_high - x_low, 8)
    panel = Panel(
        ChartAxis(
            x_label,
            range=(x_low, x_high),
            ticks=tuple(float(tick) for tick in range(0, math.floor(x_high) + 1, step)),
            exact=True,
        ),
        ChartAxis(
            y_label,
            "log",
            range=(10.0**y_low, 10.0**y_high),
            ticks=tuple(10.0**decade for decade in model.ticks()),
        ),
    )
    return Chart(
        (panel,),
        tuple(series),
        bands,
        label=f"{named}: {', '.join(band.name for band in model.bands)}",
        banded="Continuation step",
    )


def rung_rows(model: ConvergenceModel) -> list[dict[str, str]]:
    """Return a run's rung table: each rung's steps, the test that closed it, and its damping."""
    rows: list[dict[str, str]] = []
    for index, band in enumerate(model.bands):
        stepped = bool(band.steps)
        last = band.steps[-1].update if stepped else None
        rows.append(
            {
                "key": str(index),
                "number": str(index + 1),
                "rung": band.name,
                "steps": str(len(band.steps)) if band.reporting or band.steps else "—",
                "closed_on": _CLOSED[band.closed_on()],
                "last": "—"
                if last is None
                else f"{science(last, 2)} {'≤' if last <= band.tolerance else '>'} "
                f"{science(band.tolerance, 1)}",
                "damping": f"{band.minimum_damping:.3g}" if stepped else "—",
                "forced": str(band.forced_steps),
                "note": band.note(),
            }
        )
    return rows
