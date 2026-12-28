"""A one-axis sweep of a case held in Python, and the executor that runs a planned sweep."""

from __future__ import annotations

import logging
import multiprocessing
import time
from collections.abc import Callable, Iterator, Mapping, Sequence
from concurrent.futures import FIRST_COMPLETED, Future, ProcessPoolExecutor, wait
from concurrent.futures.process import BrokenProcessPool
from contextlib import contextmanager
from dataclasses import dataclass, replace
from pathlib import Path
from typing import TYPE_CHECKING

import yaml

from nanopnp.api.case import Case
from nanopnp.api.session import Session
from nanopnp.core.errors import (
    EXIT_UNEXPECTED,
    InvalidValueError,
    MissingFileError,
    NanopnpError,
    classify,
)
from nanopnp.core.hashing import Canonicalisable
from nanopnp.core.stages import CancelToken, SolveHook, StageHook
from nanopnp.io.artefact import SOLUTION_SCHEMA, SWEEP_SCHEMA, Artefact, StageInputs, SweepArtefact
from nanopnp.io.case import CaseDocument, CaseValidationError, FieldValue, dumps_case
from nanopnp.io.case_paths import UnknownCasePathError, field_path, input_paths, substitute
from nanopnp.io.store import Store, atomic_write_bytes
from nanopnp.pipeline.case import resolve
from nanopnp.pipeline.run import MissingUpstreamError, stored_upstream
from nanopnp.sweep.collect import SweepCollectionError, collect, read_member
from nanopnp.sweep.document import loads_sweep
from nanopnp.sweep.forecast import Forecast, forecast
from nanopnp.sweep.plan import (
    MESH_ERROR,
    PLAN_FILENAME,
    SIZE_SCALE,
    Point,
    SweepPlan,
    SweepPlanError,
    build_plan,
    read_plan,
    write_plan,
)
from nanopnp.sweep.run import (
    MEMBERS_DIRNAME,
    MemberResult,
    member_from_row,
    pin_threads,
    refusal_by_gate,
)

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from matplotlib.axes import Axes
    from matplotlib.figure import Figure

logger = logging.getLogger(__name__)

__all__ = [
    "BASE_FILENAME",
    "SWEEP_FILENAME",
    "Sweep",
    "SweepResult",
    "WorkerKilledError",
    "mesh_error",
    "plan_sweep",
    "run_plan",
    "run_point",
    "sweep",
]

BASE_FILENAME = "base.case.yaml"

SWEEP_FILENAME = "sweep.yaml"


class WorkerKilledError(NanopnpError):
    """A sweep's worker process ended without an answer, twice on the same point.

    Exit 1: neither the case nor a gate nor the solve refused the point. The operating system
    ended the process, and another run with more memory may pass.
    """

    exit_code = EXIT_UNEXPECTED


@dataclass(frozen=True)
class SweepResult:
    """A collected sweep: the dataset over its members, the plan and the directory of its files."""

    dataset: SweepArtefact
    plan: SweepPlan
    directory: Path

    @property
    def rows(self) -> list[Mapping[str, Canonicalisable]]:
        """The dataset's rows, one per point, in plan order."""
        rows = self.dataset.summary.get("rows")
        return list(rows) if isinstance(rows, list) else []

    def plot_iv(self, *, ax: Axes | None = None, annotate: bool = True) -> Axes:
        """Draw the current against the bias, with the rectification and conductance of the sweep.

        Raises
        ------
        InvalidValueError
            No row reports a current, or the sweep is not over the bias.
        MissingExtraError
            Matplotlib is not installed.
        """
        from nanopnp.plot import panels

        return panels.plot_iv(self.dataset, ax=ax, annotate=annotate)

    def figure(self) -> Figure:
        """Draw the sweep's dataset as the stored figure of its schema.

        Raises
        ------
        MissingExtraError
            Matplotlib is not installed.
        """
        from nanopnp.plot import figure

        return figure(self.dataset)


@dataclass(frozen=True)
class Sweep:
    """A planned sweep, its files in one directory of the store."""

    plan: SweepPlan
    directory: Path
    session: Session

    def forecast(self) -> Forecast:
        """Return the stages a run of this sweep would build, keyed against the session's store."""
        return forecast(self.plan, store=self.session.store, stages=self.session.own_stages)

    def run(self, *, workers: int = 1) -> SweepResult:
        """Run every point, warm-starting each from its parent, and collect the dataset."""
        write_plan(self.plan, self.directory)
        run_plan(self.plan, self.directory, session=self.session, workers=workers)
        return SweepResult(collect(self.plan, self.directory), self.plan, self.directory)


def _plain(value: FieldValue) -> FieldValue:
    # An element of an ndarray is a numpy scalar, and a row of a 2-D one an array: neither can be
    # written by YAML or the content hash, and ``tolist`` turns both into plain Python.
    tolist = getattr(value, "tolist", None)
    return tolist() if callable(tolist) else value


def sweep(
    case: Case,
    *,
    session: Session,
    axis: str,
    values: Sequence[FieldValue],
    origin: int = 0,
    workers: int = 1,
    check_meshes: bool = True,
) -> SweepResult:
    """Plan, run and collect a sweep of ``case`` over one field; see :func:`plan_sweep`.

    Parameters
    ----------
    workers
        Processes the points of a wave are spread over; 1 runs them in this one.
    """
    planned = plan_sweep(
        case,
        session=session,
        axis=axis,
        values=values,
        origin=origin,
        check_meshes=check_meshes,
    )
    return planned.run(workers=workers)


def mesh_error(
    case: Case,
    *,
    session: Session,
    meshes: int = 4,
    ratio: float = 1.5,
    workers: int = 1,
) -> SweepResult:
    """Solve ``case`` on its own mesh and finer ones and estimate each quantity's mesh error.

    The ladder is ``numerics.mesh.size_scale`` divided by ``ratio`` to the powers 0 to
    ``meshes - 1``; the first member is the case's own mesh, whose value the estimate is of.

    Raises
    ------
    InvalidValueError
        Fewer than three meshes, or a ratio under 1.1.
    """
    if meshes < 3:
        raise InvalidValueError(
            f"The estimate has meshes={meshes}. A mesh-error estimate reads an order from three "
            "meshes or more."
        )
    if not ratio >= 1.1:  # NaN fails too
        raise InvalidValueError(
            f"The ladder has ratio={ratio}. A mesh-error ladder needs a ratio of 1.1 or more "
            "between its meshes, a tenth in h."
        )
    outputs = list(case["outputs"] or [])
    asked = case if MESH_ERROR in outputs else case.with_(outputs=[*outputs, MESH_ERROR])
    scale = float(case["numerics.mesh.size_scale"])
    return sweep(
        asked,
        session=session,
        axis=SIZE_SCALE,
        values=[scale / ratio**k for k in range(meshes)],
        origin=0,
        workers=workers,
    )


def plan_sweep(
    case: Case,
    *,
    session: Session,
    axis: str,
    values: Sequence[FieldValue],
    origin: int = 0,
    check_meshes: bool = True,
) -> Sweep:
    """Plan a sweep of ``case`` over one field, as a sweep file over the same base would.

    Parameters
    ----------
    session
        Whose store the sweep's files and members are written into.
    axis
        The field swept: a dotted case path, or the leaf name one field ends in.
    origin
        Index into ``values`` of the point every other point warm-starts towards.
    check_meshes
        Whether to run the mesh gate once per distinct mesh with a wall correction.

    Raises
    ------
    SweepPlanError
        The case, or a value of the axis, names an input file by a relative path, which the
        store's copy of the case would read against another directory.
    """
    # A file case reads its relative paths beside it; the store's copy would not.
    case = case.with_()
    relative = _relative_inputs(case)
    if relative:
        raise SweepPlanError(
            f"The case {case.name!r} names {', '.join(relative)} by a relative path. Its "
            "copy in the store reads it against another directory. Load the case from a "
            "file, or name the input by an absolute path."
        )
    dotted = field_path(axis)
    if dotted.startswith("models.") and case.models_record is not None:
        # Beside the study, as Case.with_ reads it; the store's copy of the study is elsewhere.
        beside = case.models_record.base
        values = [str((beside / Path(str(value))).resolve()) for value in values]
    # The plan is built in memory, so no planning step reads a relative value against the
    # store's directory, where every member is resolved. A model file and a variable are no input.
    relative = [
        entry
        for value in values
        if isinstance(value, str | Mapping) and not dotted.startswith(("models.", "variables."))
        for entry in _relative_inputs(case, {dotted: _plain(value)})
    ]
    if relative:
        raise SweepPlanError(
            f"The axis {dotted!r} sets {', '.join(relative)} by a relative path. Each member's "
            "copy in the store reads it against another directory. Name the input by an "
            "absolute path."
        )
    name = case.name
    document = {
        "schema": SWEEP_SCHEMA,
        "name": name,
        "base": BASE_FILENAME,
        "axes": [
            {
                "name": dotted.rsplit(".", 1)[-1],
                "path": dotted,
                "values": [_plain(value) for value in values],
                "origin": origin,
            }
        ],
    }
    text = yaml.safe_dump(document, sort_keys=False)
    base_text = case.dumps(study=case.models_record is not None).encode("utf-8")
    planned = build_plan(loads_sweep(text), base=case, check_meshes=check_meshes)
    directory = session.store.sweep_directory(name, planned.hash)
    directory.mkdir(parents=True, exist_ok=True)
    atomic_write_bytes(directory / BASE_FILENAME, base_text)
    atomic_write_bytes(directory / SWEEP_FILENAME, text.encode("utf-8"))
    return Sweep(
        replace(planned, base_path=(directory / BASE_FILENAME).resolve()), directory, session
    )


def _relative_inputs(
    case: CaseDocument, assignments: Mapping[str, FieldValue] | None = None
) -> list[str]:
    if assignments:
        try:
            case = substitute(case, assignments)
        except (CaseValidationError, UnknownCasePathError, ValueError):
            return []  # build_plan refuses the value, naming its axis
    return [
        f"{dotted} = {value}"
        for dotted, value in input_paths(case).items()
        if not Path(value).is_absolute()
    ]


def _parent_artefact(
    plan: SweepPlan, point: Point, session: Session, *, base: CaseDocument
) -> tuple[Artefact | None, str]:
    if point.parent is None:
        return None, "this point is the root of its tree and has no neighbour to start from"
    from nanopnp.solve.stage import SolveStage

    parent = plan.point(point.parent)
    resolved = plan.held_member(point.parent)
    if resolved is None:
        # The base the member's own walk reads against, or the parent's key would be taken
        # from files read in another directory and no member would ever start warm.
        resolved = resolve(plan.case(point.parent, base=base), base=plan.base_path.parent)
    try:
        # Keyed on the artefacts the parent's own walk handed its solve, not on
        # the bare case: a generated mesh exists only as stage 6's stored
        # artefact, and a bare-case key raised for every such sweep, which
        # silently made every member cold.
        upstream = stored_upstream(
            resolved.document,
            resolved=resolved,
            store=session.store,
            stages=session.own_stages,
        )
    except MissingUpstreamError as error:
        # The parent has not run, which is a fallback rather than a failure. Any
        # other error is a defect and is left to raise.
        return None, (
            f"the store holds no converged state for parent point {parent.index} "
            f"({parent.point_id}); not even its upstream artefacts are stored: {error}"
        )
    key = SolveStage().key(StageInputs(resolved=resolved, upstream=upstream))
    found = session.store.get(SOLUTION_SCHEMA, key.hash)
    if found is None:
        return None, (
            f"the store holds no converged state for parent point {parent.index} "
            f"({parent.point_id}); its artefact would be {key.short_hash}"
        )
    return found, ""


def run_point(
    plan: SweepPlan,
    index: int,
    *,
    session: Session,
    directory: Path,
    cancel: CancelToken | None = None,
    on_solve: SolveHook | None = None,
    on_stage: StageHook | None = None,
) -> MemberResult:
    """Run one member through ``session`` and return its record, capturing whatever it raised.

    A member always writes its run directory, and takes no workspace of the session's.

    A cancelled member is returned as cancelled, with no numbers. Its record is written only where
    the sweep holds no solve of the same point: an ``ok`` record of an earlier run stays, so the
    dataset and every later reader of the sweep's folder have the point as solved. A member that
    fails replaces the record.

    Parameters
    ----------
    index
        Which point to run.
    cancel
        Polled at each stage and Newton step; a set token ends the member as cancelled.
    on_solve
        Called with each continuation rung and Newton step of the member's solve.
    on_stage
        Called as each stage of the member's walk starts.
    """
    # Held from the parent's lookup to the member's walk, so no clean-up removes the warm start
    # between them.
    with session.store.using():
        return _run_point(
            plan,
            index,
            session=session,
            directory=directory,
            cancel=cancel,
            on_solve=on_solve,
            on_stage=on_stage,
        )


def _run_point(
    plan: SweepPlan,
    index: int,
    *,
    session: Session,
    directory: Path,
    cancel: CancelToken | None,
    on_solve: SolveHook | None,
    on_stage: StageHook | None,
) -> MemberResult:
    from nanopnp.core.stages import Cancelled

    point = plan.point(index)
    started = time.perf_counter()
    base = plan.base_case()
    try:
        warm, reason = _parent_artefact(plan, point, session, base=base)
    except Exception as error:
        # The parent's case resolves as this member's does, so an error keying
        # it is this member's to report, classified, rather than one that ends
        # the whole sweep.
        return _failed(point, error, started, directory)
    held = plan.held_member(index)
    document = held.document if held is not None else plan.case(index, base=base)
    # The *member's* case, not the base case it was substituted from. The
    # manifest embeds this text beside the member's own case hash and writes it
    # back out as the run directory's ``case.yaml``, which is the file QR-08's
    # reproduction re-runs (§5.3.3): the base case there would reproduce the
    # origin of every axis and report it under this member's identity. And
    # ``case_path`` stays ``None`` for the same reason — a member is a case
    # assembled in memory, and recording the base case as its source file would
    # make the manifest name a file whose contents are not the case that ran.
    case_text = dumps_case(document)
    logger.info(
        "point %d/%d (%s, wave %d) %s",
        index,
        len(plan.points),
        point.point_id,
        point.wave,
        "warm from " + warm.short_hash if warm is not None else "cold",
    )
    solutions: list[str] = []

    def kept(name: str, schema: str, hash: str, cached: bool) -> None:
        if schema == SOLUTION_SCHEMA:
            solutions.append(hash)

    try:
        result = session._member()._walk(
            document,
            case_text=case_text,
            # Beside the base case, which is the file the member was substituted from: a
            # member is the same case at one point, so it reads the same files.
            base=plan.base_path.parent,
            arguments={"solve": {"warm_start": warm, "cold_reason": reason}},
            resolved=held,
            cancel=cancel,
            on_stage=on_stage,
            on_solve=on_solve,
            on_artefact=kept,
        )
    except Cancelled as error:
        return _failed(point, error, started, directory, cancelled=True)
    except Exception as error:
        # A failure after the solve, as of the two current routes, leaves a solution in the store.
        solution = session.store.get(SOLUTION_SCHEMA, solutions[-1]) if solutions else None
        return _failed(point, error, started, directory, solution=solution)

    solve = result.artefacts.get("solve")
    solved = dict(solve.summary) if solve is not None else {}
    qoi = result.artefacts.get("qoi")
    # ``all([])`` is True, so the empty case is spelt out: a run that never
    # reached the solve did not have one served from the cache, and a row saying
    # it did would subtract that member from the QR-06 throughput figure.
    solves = [record for record in result.stages if record.name == "solve"]
    cached = bool(solves) and all(record.cached for record in solves)
    member = MemberResult(
        index=index,
        point_id=point.point_id,
        assignments=dict(point.assignments),
        wave=point.wave,
        status="ok",
        quantities=dict(result.quantities),
        directory=str(result.directory),
        manifest=result.manifest.hash,
        solution=solve.hash if solve is not None else None,
        seconds=time.perf_counter() - started,
        iterations=_count(solved.get("iterations")),
        cached=cached,
        warm_start=_mapping(solved.get("warm_start")),
        wall_distance=_mapping(solved.get("wall_distance")),
        route_agreement=_route_agreement(qoi),
        elements=_elements(result.artefacts.get("mesh")) if plan.mesh_error else None,
    )
    member.write(directory / MEMBERS_DIRNAME)
    return member


def _mapping(value: Canonicalisable) -> dict[str, Canonicalisable] | None:
    return dict(value) if isinstance(value, Mapping) else None


def _elements(mesh: Artefact | None) -> int | None:
    return None if mesh is None else _count(mesh.summary.get("elements"))


def _count(value: Canonicalisable) -> int | None:
    return int(value) if isinstance(value, int) and not isinstance(value, bool) else None


def _route_agreement(qoi: Artefact | None) -> float | None:
    if qoi is None:
        return None
    routes = qoi.summary.get("route_agreement")
    if not isinstance(routes, Mapping):
        return None
    found = routes.get("relative_difference")
    return float(found) if isinstance(found, int | float) else None


def _failed(
    point: Point,
    error: BaseException,
    started: float,
    directory: Path,
    *,
    cancelled: bool = False,
    solution: Artefact | None = None,
) -> MemberResult:
    logger.warning(
        "Point %d (%s) raised %s: %s", point.index, point.point_id, type(error).__name__, error
    )
    member = MemberResult(
        index=point.index,
        point_id=point.point_id,
        assignments=dict(point.assignments),
        wave=point.wave,
        status="cancelled" if cancelled else "failed",
        exit_class=classify(error),
        error=f"{type(error).__name__}: {error}",
        quantities=None,
        seconds=time.perf_counter() - started,
        warm_start=None if solution is None else _mapping(solution.summary.get("warm_start")),
        refusal=refusal_by_gate(error),
        start_refusal=refusal_by_gate(error.__cause__),
    )
    # A cancel says nothing of an earlier solve of the point; a failure does.
    if not (cancelled and _solved_before(point, directory)):
        member.write(directory / MEMBERS_DIRNAME)
    return member


def _solved_before(point: Point, directory: Path) -> bool:
    path = directory / MEMBERS_DIRNAME / f"{point.index:06d}.json"
    if not path.is_file():
        return False
    try:
        held = read_member(path)
    except SweepCollectionError:
        return False
    # The index alone may be another point's, from a plan written into the folder before.
    return held.status == "ok" and held.point_id == point.point_id


def _worker(arguments: tuple[str, int, Store, str]) -> dict[str, Canonicalisable]:
    plan_path, index, store, directory = arguments
    plan = read_plan(Path(plan_path))
    return run_point(plan, index, session=Session(store), directory=Path(directory)).row()


def run_plan(
    plan: SweepPlan,
    directory: Path,
    *,
    session: Session,
    workers: int = 1,
    indices: Sequence[int] | None = None,
    fail_fast: bool = False,
) -> tuple[MemberResult, ...]:
    """Run a plan wave by wave through ``session`` and return every member's record.

    ``workers=1`` runs in this process; ``indices`` restricts the points run; ``fail_fast`` stops at
    the first member that does not reach ``ok``.
    """
    selected = sorted(set(range(len(plan.points)) if indices is None else indices))
    if indices is None:
        _announce(plan, session)
    waves: dict[int, list[int]] = {}
    for index in selected:
        waves.setdefault(plan.point(index).wave, []).append(index)

    results: list[MemberResult] = []
    # One pool for the whole plan, not one per wave. ``spawn`` re-imports the
    # package in each worker, which costs about a second, and paying that once
    # per wave would put the *dispatch's* startup cost into a measurement of the
    # dispatch (QR-06): on a nine-point grid in five waves it took the measured
    # efficiency at four workers from 0.75 to 0.29.
    with _pool(plan, directory, workers=workers) as run_wave:
        for wave in sorted(waves):
            batch = waves[wave]
            logger.info("wave %d: %d point(s) on %d worker(s)", wave, len(batch), workers)
            found = run_wave(batch, session)
            results.extend(found)
            if fail_fast and any(member.status != "ok" for member in found):
                failed = next(member for member in found if member.status != "ok")
                logger.error(
                    "The sweep stops: point %d (%s) exited %d.",
                    failed.index,
                    failed.point_id,
                    failed.exit_class,
                )
                break
    return tuple(sorted(results, key=lambda member: member.index))


def _announce(plan: SweepPlan, session: Session) -> None:
    # Advisory: a forecast that cannot be made must not stop the run it describes.
    try:
        found = forecast(plan, store=session.store, stages=session.own_stages)
    except Exception as error:
        logger.warning("There is no forecast of the stages this sweep rebuilds: %s", error)
        return
    builds = ", ".join(f"{count} {name}" for name, count in found.builds.items() if count)
    logger.info("forecast: %s builds of %d point(s)", builds or "no", len(plan.points))
    for line in found.warnings():
        logger.warning("Forecast: %s", line)


@contextmanager
def _pool(
    plan: SweepPlan, directory: Path, *, workers: int
) -> Iterator[Callable[[Sequence[int], Session], list[MemberResult]]]:
    if workers <= 1:

        def sequential(batch: Sequence[int], session: Session) -> list[MemberResult]:
            return [run_point(plan, index, session=session, directory=directory) for index in batch]

        yield sequential
        return

    plan_path = directory / PLAN_FILENAME
    if not plan_path.is_file():
        raise MissingFileError(
            f"A parallel sweep runs its workers from {plan_path}, which is not there. "
            "Write the plan into the sweep directory before dispatching it."
        )
    held = _Workers(plan, directory, workers)
    try:
        yield held.run
    except BaseException:
        held.stop()
        raise
    held.close()


class _Workers:
    # The worker processes of one sweep. Not multiprocessing.Pool, whose map waits for ever on a
    # point whose worker was killed, as the operating system does when memory runs out.

    def __init__(self, plan: SweepPlan, directory: Path, workers: int) -> None:
        self._plan = plan
        self._directory = directory
        self._workers = workers
        self._pool = self._fresh()

    def _fresh(self) -> ProcessPoolExecutor:
        context = multiprocessing.get_context("spawn")
        return ProcessPoolExecutor(self._workers, mp_context=context, initializer=pin_threads)

    def run(self, batch: Sequence[int], session: Session) -> list[MemberResult]:
        found: dict[int, MemberResult] = {}
        waiting = list(batch)
        while waiting:
            killed = self._parallel(waiting, found, session)
            if killed is None:
                break
            for index in killed:
                logger.warning(
                    "A worker process was killed while point %d (%s) ran. The point runs again "
                    "alone.",
                    index,
                    self._plan.point(index).point_id,
                )
            self._renew()
            for index in killed:
                found[index] = self._alone(index, session)
        return [found[index] for index in batch]

    def _parallel(
        self, waiting: list[int], found: dict[int, MemberResult], session: Session
    ) -> list[int] | None:
        # Empties ``waiting`` as it hands the points out, one to each worker at most, so that a
        # killed worker interrupts only points that ran; None once every point has answered.
        running: dict[Future[dict[str, Canonicalisable]], int] = {}
        killed: list[int] = []
        broken = False
        while running or (waiting and not broken):
            while waiting and not broken and len(running) < self._workers:
                try:
                    running[self._submit(waiting[0], session)] = waiting[0]
                except BrokenProcessPool:  # a worker killed between two points
                    broken = True
                else:
                    waiting.pop(0)
            done, _ = wait(running, return_when=FIRST_COMPLETED)
            for future in done:
                index = running.pop(future)
                try:
                    found[index] = member_from_row(future.result())
                except BrokenProcessPool:
                    broken = True
                    killed.append(index)
        return sorted(killed) if broken else None

    def _alone(self, index: int, session: Session) -> MemberResult:
        started = time.perf_counter()
        try:
            return member_from_row(self._submit(index, session).result())
        except BrokenProcessPool:
            self._renew()
        # FR-24
        error = WorkerKilledError(
            "The worker process of this point was killed twice, the second time with no other "
            "point running. The most likely cause is that the computer ran out of memory. Use "
            "fewer --workers, a coarser mesh, or a computer with more memory."
        )
        return _failed(self._plan.point(index), error, started, self._directory)

    def _submit(self, index: int, session: Session) -> Future[dict[str, Canonicalisable]]:
        # The store itself: its root alone loses a project's runs and sweeps folders.
        plan_path = str(self._directory / PLAN_FILENAME)
        return self._pool.submit(_worker, (plan_path, index, session.store, str(self._directory)))

    def _renew(self) -> None:
        self._pool.shutdown()
        self._pool = self._fresh()

    def close(self) -> None:
        self._pool.shutdown()

    def stop(self) -> None:
        # An interrupted sweep ends its workers rather than wait for the points they run.
        for process in list((self._pool._processes or {}).values()):
            process.terminate()
        self._pool.shutdown(cancel_futures=True)
