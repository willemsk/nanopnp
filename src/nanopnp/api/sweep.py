"""A one-axis sweep of a case held in Python, and the executor that runs a planned sweep."""

from __future__ import annotations

import logging
import multiprocessing
import time
from collections.abc import Callable, Iterator, Mapping, Sequence
from concurrent.futures import FIRST_COMPLETED, Future, ProcessPoolExecutor, wait
from concurrent.futures.process import BrokenProcessPool
from contextlib import contextmanager
from dataclasses import dataclass, field, replace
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
from nanopnp.core.stages import (
    Cancelled,
    CancelToken,
    Progress,
    SolveHook,
    StageHook,
    check_cancelled,
    report,
)
from nanopnp.io.artefact import SOLUTION_SCHEMA, SWEEP_SCHEMA, Artefact, StageInputs, SweepArtefact
from nanopnp.io.case import CaseDocument, CaseValidationError, FieldValue, dumps_case
from nanopnp.io.case_paths import UnknownCasePathError, field_path, input_paths, substitute
from nanopnp.io.store import Store, atomic_write_bytes
from nanopnp.pipeline.case import resolve
from nanopnp.pipeline.run import MissingUpstreamError, stored_upstream
from nanopnp.sweep.collect import DATASET_FILENAME, SweepCollectionError, collect, read_member
from nanopnp.sweep.document import loads_sweep
from nanopnp.sweep.estimate import Estimate
from nanopnp.sweep.forecast import Forecast, forecast
from nanopnp.sweep.plan import (
    MESH_ERROR,
    PLAN_FILENAME,
    SIZE_SCALE,
    SWEEP_ONLY_OUTPUTS,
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
    "Estimate",
    "Forecast",
    "Sweep",
    "SweepResult",
    "WorkerKilledError",
    "mesh_error",
    "plan_mesh_error",
    "plan_sweep",
    "run_plan",
    "run_point",
    "sweep",
]

BASE_FILENAME = "base.case.yaml"

SWEEP_FILENAME = "sweep.yaml"

_POLL_S = 0.5
# How long a wait on the workers lasts before the cancel is read again.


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
    """A planned sweep and the directory of the store its files belong in.

    Parameters
    ----------
    unwritten
        The text of each file the plan rests on and :meth:`write` has still to write, by its name
        in the directory.
    """

    plan: SweepPlan
    directory: Path
    session: Session
    unwritten: Mapping[str, str] = field(default_factory=dict, repr=False)

    def forecast(self) -> Forecast:
        """Return the stages a run of this sweep would build, keyed against the session's store."""
        return forecast(self.plan, store=self.session.store, stages=self.session.own_stages)

    def write(self) -> Path:
        """Write the plan and the files it rests on, and return the plan's file."""
        return write_plan(self._based().plan, self.directory)

    def run(
        self,
        *,
        workers: int = 1,
        progress: Progress | None = None,
        cancel: CancelToken | None = None,
        on_stage: StageHook | None = None,
        on_solve: SolveHook | None = None,
    ) -> SweepResult:
        """Run every point, warm-starting each from its parent, and collect the dataset.

        Parameters
        ----------
        progress
            Called as each point ends, with the share of the points that ended.
        cancel
            Polled between the points, and within each one where ``workers`` is 1.
        on_stage, on_solve
            Called as each stage starts and each solve advances, where ``workers`` is 1.

        Raises
        ------
        Cancelled
            ``cancel`` was set before every point had ended. The dataset is collected first, and
            holds each point that did.
        InvalidValueError
            ``workers`` is over 1 and the session holds stages of its own, which no worker has.
        """
        self.session._check_workers(workers)
        plan = self._based().plan
        write_plan(plan, self.directory)
        points = len(plan.points)
        ended = 0

        def counted(member: MemberResult) -> None:
            nonlocal ended
            ended += 1
            report(progress, ended / points, f"point {ended} of {points}: {member.status}")

        members = run_plan(
            plan,
            self.directory,
            session=self.session,
            workers=workers,
            cancel=cancel,
            on_member=counted,
            on_stage=on_stage,
            on_solve=on_solve,
        )
        result = SweepResult(collect(plan, self.directory), plan, self.directory)
        finished = sum(1 for member in members if member.status != "cancelled")
        if finished < points and cancel is not None and cancel.cancelled():
            raise Cancelled(
                f"The sweep was cancelled after {finished} of its {points} points had finished. "
                f"{self.directory / DATASET_FILENAME} holds them."
            )
        return result

    def _based(self) -> Sweep:
        # This sweep with its files written, and its plan naming the base case among them.
        if not self.unwritten:
            return self
        self.directory.mkdir(parents=True, exist_ok=True)
        for name, text in self.unwritten.items():
            atomic_write_bytes(self.directory / name, text.encode("utf-8"))
        base = (self.directory / BASE_FILENAME).resolve()
        return replace(self, plan=replace(self.plan, base_path=base), unwritten={})


def _polled(cancel: CancelToken | None) -> Callable[[], None]:
    # Called between two points that are planned or keyed, which takes minutes over many of them.
    return lambda: check_cancelled(cancel, "its points were planned")


def _plain(value: FieldValue) -> FieldValue:
    # An element of an ndarray is a numpy scalar, and a row of a 2-D one an array: neither can be
    # written by YAML or the content hash, and ``tolist`` turns both into plain Python.
    tolist = getattr(value, "tolist", None)
    return tolist() if callable(tolist) else value


def sweep(  # noqa: PLR0913
    case: Case,
    *,
    session: Session,
    axis: str,
    values: Sequence[FieldValue],
    origin: int = 0,
    workers: int = 1,
    check_meshes: bool = True,
    progress: Progress | None = None,
    cancel: CancelToken | None = None,
) -> SweepResult:
    """Plan, run and collect a sweep of ``case`` over one field; see :func:`plan_sweep`.

    Parameters
    ----------
    workers
        Processes the points of a wave are spread over; 1 runs them in this one.
    progress, cancel
        As :meth:`Sweep.run` takes them.
    """
    planned = plan_sweep(
        case,
        session=session,
        axis=axis,
        values=values,
        origin=origin,
        check_meshes=check_meshes,
        between=_polled(cancel),
    )
    return planned.run(workers=workers, progress=progress, cancel=cancel)


def mesh_error(
    case: Case,
    *,
    session: Session,
    meshes: int = 4,
    ratio: float = 1.5,
    workers: int = 1,
    progress: Progress | None = None,
    cancel: CancelToken | None = None,
) -> SweepResult:
    """Solve ``case`` on its own mesh and finer ones and estimate each quantity's mesh error.

    See :func:`plan_mesh_error` for the ladder and :meth:`Sweep.run` for the rest.
    """
    planned = plan_mesh_error(
        case, session=session, meshes=meshes, ratio=ratio, between=_polled(cancel)
    )
    return planned.run(workers=workers, progress=progress, cancel=cancel)


def plan_mesh_error(
    case: Case,
    *,
    session: Session,
    meshes: int = 4,
    ratio: float = 1.5,
    write: bool = True,
    between: Callable[[], None] | None = None,
) -> Sweep:
    """Plan the solves of ``case`` on its own mesh and finer ones that estimate its mesh error.

    The ladder is ``numerics.mesh.size_scale`` divided by ``ratio`` to the powers 0 to
    ``meshes - 1``; the first member is the case's own mesh, whose value the estimate is of. An
    output of the case that a sweep of another field takes, such as ``rectification``, is left out.

    Parameters
    ----------
    write, between
        As :func:`plan_sweep` takes them.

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
    written = list(case["outputs"] or [])
    # Another output of a sweep reads several biases, and this ladder is at one.
    outputs = [word for word in written if word == MESH_ERROR or word not in SWEEP_ONLY_OUTPUTS]
    if MESH_ERROR not in outputs:
        outputs.append(MESH_ERROR)
    asked = case if outputs == written else case.with_(outputs=outputs)
    scale = float(case["numerics.mesh.size_scale"])
    return plan_sweep(
        asked,
        session=session,
        axis=SIZE_SCALE,
        values=[scale / ratio**k for k in range(meshes)],
        write=write,
        between=between,
    )


def plan_sweep(
    case: Case,
    *,
    session: Session,
    axis: str,
    values: Sequence[FieldValue],
    origin: int = 0,
    check_meshes: bool = True,
    write: bool = True,
    between: Callable[[], None] | None = None,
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
        Whether to run the mesh gate once per distinct mesh with a wall correction. Each mesh
        that the case generates is built into the session's store for it, where its points find it.
    write
        Whether to write the case and the sweep document into the store at once. Otherwise nothing
        is written until the sweep is, or runs, and each generated mesh is checked when its first
        point solves.
    between
        Called before each point is resolved and before each stage of a mesh that is built; what
        it raises ends the planning.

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
    planned = build_plan(
        loads_sweep(text),
        base=case,
        check_meshes=check_meshes,
        store=session.store if write else None,
        between=between,
    )
    # Beside the folder its members were resolved in, so that a plan not written yet reads no file.
    beside = case.models_record.base if case.models_record is not None else Path()
    unwritten = Sweep(
        replace(planned, base_path=beside.resolve() / BASE_FILENAME),
        session.store.sweep_directory(name, planned.hash),
        session,
        {BASE_FILENAME: case.dumps(study=case.models_record is not None), SWEEP_FILENAME: text},
    )
    return unwritten._based() if write else unwritten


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


def run_plan(  # noqa: PLR0913
    plan: SweepPlan,
    directory: Path,
    *,
    session: Session,
    workers: int = 1,
    indices: Sequence[int] | None = None,
    fail_fast: bool = False,
    cancel: CancelToken | None = None,
    on_member: Callable[[MemberResult], None] | None = None,
    on_stage: StageHook | None = None,
    on_solve: SolveHook | None = None,
) -> tuple[MemberResult, ...]:
    """Run a plan wave by wave through ``session`` and return the record of each member that ended.

    ``workers=1`` runs in this process; ``indices`` restricts the points run; ``fail_fast`` stops at
    the first member that does not reach ``ok``.

    Parameters
    ----------
    cancel
        Once set, no further point starts and the workers are ended with the points they run. A
        point that runs in this process stops at its next check.
    on_member
        Called with each member's record as it ends.
    on_stage, on_solve
        Passed to :func:`run_point` where ``workers`` is 1; they do not cross to a worker.
    """

    def ended(member: MemberResult) -> MemberResult:
        if on_member is not None:
            on_member(member)
        return member

    selected = sorted(set(range(len(plan.points)) if indices is None else indices))
    if indices is None:
        _announce(plan, session, cancel)
    waves: dict[int, list[int]] = {}
    for index in selected:
        waves.setdefault(plan.point(index).wave, []).append(index)

    results: list[MemberResult] = []
    # One pool for the whole plan, not one per wave. ``spawn`` re-imports the
    # package in each worker, which costs about a second, and paying that once
    # per wave would put the *dispatch's* startup cost into a measurement of the
    # dispatch (QR-06): on a nine-point grid in five waves it took the measured
    # efficiency at four workers from 0.75 to 0.29.
    hooks = _Hooks(ended, cancel, on_stage, on_solve)
    with _pool(plan, directory, workers=workers, hooks=hooks) as run_wave:
        for wave in sorted(waves):
            if hooks.cancelled():
                break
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


def _announce(plan: SweepPlan, session: Session, cancel: CancelToken | None) -> None:
    # Advisory: a forecast that cannot be made must not stop the run it describes.
    try:
        found = forecast(
            plan, store=session.store, stages=session.own_stages, between=_polled(cancel)
        )
    except Cancelled:
        return  # the run then starts no point
    except Exception as error:
        logger.warning("There is no forecast of the stages this sweep rebuilds: %s", error)
        return
    builds = ", ".join(f"{count} {name}" for name, count in found.builds.items() if count)
    logger.info("forecast: %s builds of %d point(s)", builds or "no", len(plan.points))
    for line in found.warnings():
        logger.warning("Forecast: %s", line)


@dataclass(frozen=True)
class _Hooks:
    ended: Callable[[MemberResult], MemberResult]
    cancel: CancelToken | None
    on_stage: StageHook | None
    on_solve: SolveHook | None

    def cancelled(self) -> bool:
        return self.cancel is not None and self.cancel.cancelled()


@contextmanager
def _pool(
    plan: SweepPlan, directory: Path, *, workers: int, hooks: _Hooks
) -> Iterator[Callable[[Sequence[int], Session], list[MemberResult]]]:
    if workers <= 1:

        def sequential(batch: Sequence[int], session: Session) -> list[MemberResult]:
            members: list[MemberResult] = []
            for index in batch:
                if hooks.cancelled():
                    break
                member = run_point(
                    plan,
                    index,
                    session=session,
                    directory=directory,
                    cancel=hooks.cancel,
                    on_solve=hooks.on_solve,
                    on_stage=hooks.on_stage,
                )
                members.append(hooks.ended(member))
            return members

        yield sequential
        return

    plan_path = directory / PLAN_FILENAME
    if not plan_path.is_file():
        raise MissingFileError(
            f"A parallel sweep runs its workers from {plan_path}, which is not there. "
            "Write the plan into the sweep directory before dispatching it."
        )
    held = _Workers(plan, directory, workers, hooks)
    try:
        yield held.run
    except BaseException:
        held.stop()
        raise
    held.close()


class _Workers:
    # The worker processes of one sweep. Not multiprocessing.Pool, whose map waits for ever on a
    # point whose worker was killed, as the operating system does when memory runs out.

    def __init__(self, plan: SweepPlan, directory: Path, workers: int, hooks: _Hooks) -> None:
        self._plan = plan
        self._directory = directory
        self._workers = workers
        self._hooks = hooks
        self._pool = self._fresh()

    def _fresh(self) -> ProcessPoolExecutor:
        context = multiprocessing.get_context("spawn")
        return ProcessPoolExecutor(self._workers, mp_context=context, initializer=pin_threads)

    def run(self, batch: Sequence[int], session: Session) -> list[MemberResult]:
        # The points of the batch that ended: every one of them, but after a cancel.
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
                member = self._alone(index, session)
                if member is None:
                    break
                found[index] = self._hooks.ended(member)
        return [found[index] for index in batch if index in found]

    def _parallel(
        self, waiting: list[int], found: dict[int, MemberResult], session: Session
    ) -> list[int] | None:
        # Empties ``waiting`` as it hands the points out, one to each worker at most, so that a
        # killed worker interrupts only points that ran; None once every point has answered, or the
        # cancel has ended the workers.
        running: dict[Future[dict[str, Canonicalisable]], int] = {}
        killed: list[int] = []
        broken = False
        while running or (waiting and not broken):
            while (
                waiting
                and not broken
                and len(running) < self._workers
                and not self._hooks.cancelled()
            ):
                try:
                    running[self._submit(waiting[0], session)] = waiting[0]
                except BrokenProcessPool:  # a worker killed between two points
                    broken = True
                else:
                    waiting.pop(0)
            done, _ = wait(running, timeout=_POLL_S, return_when=FIRST_COMPLETED)
            for future in done:
                index = running.pop(future)
                try:
                    member = member_from_row(future.result())
                except BrokenProcessPool:
                    broken = True
                    killed.append(index)
                else:
                    found[index] = self._hooks.ended(member)
            if self._hooks.cancelled():
                # A point ended here was not killed for want of memory, so it does not run again.
                self.stop()
                return None
        return sorted(killed) if broken else None

    def _alone(self, index: int, session: Session) -> MemberResult | None:
        # None where the cancel ended the worker, or came before the point started.
        if self._hooks.cancelled():
            return None
        started = time.perf_counter()
        try:
            future = self._submit(index, session)
        except BrokenProcessPool:  # a worker killed while it held no point
            self._renew()
            future = self._submit(index, session)
        while not wait([future], timeout=_POLL_S).done:
            if self._hooks.cancelled():
                self.stop()
                return None
        try:
            return member_from_row(future.result())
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
        future = self._pool.submit(_worker, (plan_path, index, session.store, str(self._directory)))
        # The pool wakes its watcher before it starts the worker, so the watcher may not hold the
        # new process and would see its end only once another point ends. Woken again, it does.
        with self._pool._shutdown_lock:
            wakeup = self._pool._executor_manager_thread_wakeup
            if wakeup is not None:
                wakeup.wakeup()
        return future

    def _renew(self) -> None:
        self._pool.shutdown()
        self._pool = self._fresh()

    def close(self) -> None:
        self._pool.shutdown()

    def stop(self) -> None:
        # A sweep interrupted or cancelled ends its workers rather than wait for their points.
        for process in list((self._pool._processes or {}).values()):
            process.terminate()
        self._pool.shutdown(cancel_futures=True)
