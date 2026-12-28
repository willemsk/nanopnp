"""An explainer's data made: its files pinned, its states solved, and both exported to an index."""

from __future__ import annotations

import gzip
import hashlib
import io
import json
import logging
import math
import re
import tarfile
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import asdict, dataclass, field, replace
from itertools import batched
from pathlib import Path
from typing import TYPE_CHECKING, Any, Final, NamedTuple

from pydantic import ValidationError

from nanopnp.api.case import Case
from nanopnp.api.session import Session
from nanopnp.api.sweep import run_plan
from nanopnp.core.errors import EXIT_CONVERGENCE, InvalidValueError, listed
from nanopnp.core.public import __version__
from nanopnp.io.case import CaseDocument, FieldValue, dump_case, render_problems
from nanopnp.io.case_paths import substitute
from nanopnp.io.defaults import deviations
from nanopnp.io.vocabulary import concentration_field_name
from nanopnp.mesh.ingest import deployed_mesh
from nanopnp.numerics.gates import PACKING_LIMIT, PackingFractionGate, PositivityGate
from nanopnp.numerics.measures import AXISYMMETRIC
from nanopnp.physics.equations import FACTOR_MEANINGS
from nanopnp.physics.registry import TERMS_PATH
from nanopnp.pipeline.case import resolve
from nanopnp.post.export import attribute_name, fields_of
from nanopnp.post.fields import FIELD_ALIASES, field_unit
from nanopnp.post.indicator import axial_indicator, fluid_elements
from nanopnp.post.qoi import ROUTE_AGREEMENT_TOLERANCE, RouteDisagreementError, term_loads
from nanopnp.post.sections import lumen_currents
from nanopnp.post.stage import BAND_FRACTION
from nanopnp.sweep.collect import read_members
from nanopnp.sweep.plan import PLAN_FILENAME, SweepPlan, build_plan, read_plan, write_plan
from nanopnp.sweep.run import MemberResult
from nanopnp.validation.explainer_index import (
    INDEX_SCHEMA,
    PART_SCHEMA,
    ClaimRecord,
    Codes,
    Computed,
    CouplingRecord,
    ExplainerDataError,
    FilePin,
    GridRecord,
    Index,
    MapFile,
    MeshCheckRecord,
    MeshPin,
    Outcome,
    Part,
    Pins,
    PointRecord,
    Profile,
    Quantity,
    Refusal,
    Scale,
    StateRecord,
    SwitchRecord,
    compared,
    correction_parameters,
    encoded,
    file_pin,
    outwards,
    program_changes,
    rounded,
    scale_of,
    solver_digest,
)
from nanopnp.validation.explainers import (
    Claim,
    Compiled,
    Job,
    MapField,
    State,
    Study,
    StudySweep,
    dumped,
    pinned,
)
from nanopnp.validation.runs import reopen

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

    from nanopnp.io.store import Store
    from nanopnp.physics.equations import Mark
    from nanopnp.post.fields import SolutionFields
    from nanopnp.validation.runs import ReopenedRun

__all__ = [
    "Confirmation",
    "Ended",
    "Prepared",
    "computed_now",
    "confirmation",
    "exported",
    "joined",
    "prepared",
    "recorded",
    "results_of",
    "solved",
]

logger = logging.getLogger(__name__)

CLAIM_TOLERANCE: Final = 1.0e-4
"""How far a claim's sample may differ, relative to the full model's own range or current.

The solves stop at a relative update of 1e-6; this leaves room for the difference between two
starting points and none for a dependence that a reader could see.
"""

SUM_TOLERANCE: Final = 1.0e-8
"""How far the terms' currents may miss the species' own, relative to the largest: round-off."""

STATES_IN_A_FILE = 12

RETRIES = 2
"""How many other starts a refused state is given."""

SAME_REFUSAL: Final = 1.0e-3
"""How close the refused values of two starts are, relative, where both belong to the solution."""

PROFILE_HEIGHTS = 41

NO_CURRENT_A = 1.0e-18
"""A current that no page shows a digit of; without migration every term is far below it."""

_REST = 1.0e-12
"""A speed below this share of the velocity's scale is round-off, so the water is at rest."""

_UNDERSHOOT = 0.1
"""The share of an ion's least nodal value below which a value between nodes is a dip of its cell's
quadratic and not the solution's."""

_SOLVER_FAILURES = frozenset({"IterativeSolveError"})
"""The errors of a solve that found no solution, beside those of the exit class of convergence."""


@dataclass(frozen=True)
class Prepared:
    """The pinned files on disk, each named by its digest, and their record."""

    pins: Pins
    folder: Path

    @property
    def mesh(self) -> Path:
        """The states' mesh."""
        return self.folder / f"{self.pins.mesh.sha256}.msh"

    @property
    def check(self) -> Path:
        """The mesh check's mesh."""
        return self.folder / f"{self.pins.check.sha256}.msh"

    @property
    def pqr(self) -> Path | None:
        """The protonated atoms, of a pore built from a structure."""
        return None if self.pins.pqr is None else self.folder / f"{self.pins.pqr.sha256}.pqr"

    def files(self) -> tuple[Path, ...]:
        """Return every file."""
        return tuple(path for path in (self.mesh, self.check, self.pqr) if path is not None)

    def verify(self) -> None:
        """Refuse a file whose bytes are not those of its digest."""
        for path in self.files():
            found = file_pin(path).sha256
            if found != path.stem:
                raise ExplainerDataError(f"{path} does not have its digest. It has {found}.")

    def case(self, base: CaseDocument, job: Job) -> CaseDocument:
        """Return the case a job solves: the base on the states' mesh, or on the check's."""
        return pinned(base, self.check if job.mesh_check else self.mesh, self.pqr)


def prepared(study: Study, base: Case, folder: Path, *, session: Session) -> Prepared:
    """Make a study's two meshes, and the protonated atoms of a pore built from a structure.

    Parameters
    ----------
    base
        The study's base case, read from a folder that holds the structure it names.
    folder
        Where the files are written, each under its digest.

    Raises
    ------
    InvalidValueError
        The mesh check has the mesh of the states, or the base case sets a key that the program
        does not take beside a mesh and its atoms.
    """
    from nanopnp.charge.protonation import export_pqr

    folder.mkdir(parents=True, exist_ok=True)

    def made(case: Case) -> tuple[Path, str, int]:
        result = session.run(case, upto="mesh")
        artefact = result.artefacts["mesh"]
        return (
            Path(artefact.payload["mesh"]),
            str(artefact.summary["content_hash"]),
            int(artefact.summary["elements"]),
        )

    def kept(source: Path, suffix: str) -> FilePin:
        pin = file_pin(source)
        (folder / f"{pin.sha256}{suffix}").write_bytes(source.read_bytes())
        return pin

    meshes = []
    for case in (base, base.with_(study.mesh_check.set)):
        path, content, elements = made(case)
        pin = kept(path, ".msh")
        meshes.append(MeshPin(**pin.model_dump(), content_hash=content, elements=elements))
    atoms = None
    if base.structure is not None:
        artefact = session.run(base, upto="protonation").artefacts["protonation"]
        plain = folder / "atoms.pqr"
        export_pqr(Path(next(iter(artefact.payload.values()))), plain)
        atoms = kept(plain, ".pqr")
        plain.unlink()
    try:
        pins = Pins(mesh=meshes[0], check=meshes[1], pqr=atoms)
    except ValidationError as error:
        raise InvalidValueError(render_problems(study.name, error)) from None
    found = Prepared(pins, folder)
    pinned(base, found.mesh, found.pqr)
    return found


class Ended(NamedTuple):
    """How a state's solve ended: its member's record, and the state that it started from, by id.

    ``start`` is None for a solve from scratch, also where a neighbour's state was tried first.
    """

    state: State
    member: MemberResult
    start: str | None = None


Solve = Callable[[StudySweep], tuple[SweepPlan, Sequence[MemberResult]]]


def solved(
    compiled: Compiled,
    sweeps: Iterable[StudySweep],
    folder: Path,
    *,
    base: CaseDocument,
    session: Session,
    workers: int = 1,
    retries: int = RETRIES,
) -> list[Ended]:
    """Solve sweeps one after another, and return how each state's solve ended.

    A state that a gate refused, or whose solve did not converge, is solved again from up to
    ``retries`` solved states beside it, because a solve can fail on the way to a solution that
    another start reaches. Where two starts are refused at the same value, the solution itself is,
    and no third is tried. A start is the one really used: a member whose neighbour's state fails
    is solved from scratch, whichever neighbour that was, and both refusals are read. A state
    that has a solution, which the two current routes refuse, has no further start: the store
    would give the same solution back. Each sweep's files
    go to a folder of its own in ``folder``, where :func:`recorded` reads them.
    """

    def solve(sweep: StudySweep) -> tuple[SweepPlan, Sequence[MemberResult]]:
        directory = folder / sweep.name
        directory.mkdir(parents=True, exist_ok=True)
        case = dump_case(sweep.base, directory / "base.case.yaml")
        document = sweep.document(case.resolve(), workers)
        (directory / "sweep.yaml").write_text(dumped(document), encoding="utf-8")
        plan = _grown(build_plan(document), sweep)
        write_plan(plan, directory)
        return plan, run_plan(plan, directory, session=session, workers=workers)

    return _outcomes(compiled, sweeps, base, solve, retries)


def recorded(
    compiled: Compiled, sweeps: Iterable[StudySweep], folder: Path, *, base: CaseDocument
) -> list[Ended]:
    """Return what :func:`solved` returned, from the files it left in ``folder``."""

    def read(sweep: StudySweep) -> tuple[SweepPlan, Sequence[MemberResult]]:
        directory = folder / sweep.name
        plan, members = read_plan(directory / PLAN_FILENAME), read_members(directory)
        if len(members) != len(sweep.states):
            raise ExplainerDataError(
                f"The sweep {sweep.name} has {len(members)} of its {len(sweep.states)} states "
                "solved. Run its job again."
            )
        return plan, members

    return _outcomes(compiled, sweeps, base, read, RETRIES)


def _outcomes(
    compiled: Compiled,
    sweeps: Iterable[StudySweep],
    base: CaseDocument,
    solve: Solve,
    retries: int,
) -> list[Ended]:
    found: dict[str, Ended] = {}
    tried: set[tuple[str, str | None]] = set()
    settled: set[str] = set()
    # What a gate refused of each state, by the start it was reached from; None is from scratch.
    refused: dict[str, dict[str | None, Mapping[str, Any]]] = {}
    solutions: dict[str, str] = {}
    offers: dict[str, str | None] = {}

    def taken(sweep: StudySweep) -> None:
        plan, members = solve(sweep)
        states = [sweep.state(point.assignments) for point in plan.points]
        held = {member.index: member for member in members}
        solutions.update(
            {str(each.solution): states[each.index].id for each in members if each.solution}
        )
        for member in members:
            state, parent = states[member.index], plan.point(member.index).parent
            # A neighbour without a solution gives no start.
            offered = states[parent].id if parent is not None and _solution(held[parent]) else None
            if offered is not None:
                tried.add((state.id, offered))
            start = _start(member, offered, solutions)
            reached = refused.setdefault(state.id, {})
            for begun, refusal in ((offered, member.start_refusal), (start, member.refusal)):
                if refusal is None:
                    continue
                if any(
                    other != begun and _same_refusal(each, refusal)
                    for other, each in reached.items()
                ):
                    settled.add(state.id)
                reached.setdefault(begun, refusal)
            if member.status != "ok" and _solution(member):
                settled.add(state.id)
            before = found.get(state.id)
            if before is None or (before.member.status != "ok" and member.status == "ok"):
                found[state.id] = Ended(state, member, start)
                offers[state.id] = offered

    name = ""
    for sweep in sweeps:
        name = sweep.name.rpartition("-")[0]
        taken(sweep)
    for turn in range(retries):
        ended = list(found.values())
        again = compiled.retry(
            [
                each.state
                for each in ended
                if (each.member.refusal is not None or _diverged(each.member))
                and each.state.id not in settled
            ],
            # No published state starts from a sample, whose own start the index does not hold.
            [each.state for each in ended if each.member.status == "ok" and not each.state.sample],
            tried,
            f"{name}-retry-{turn}",
            base=base,
        )
        if again is None:
            break
        taken(again)
    # A store that held some states already can name a start that a later sweep reads.
    return [
        each._replace(start=_start(each.member, offers[key], solutions))
        for key, each in found.items()
    ]


def _solution(member: MemberResult) -> bool:
    # A solve that converged is in the store, though its currents may be refused after it.
    return member.status == "ok" or member.warm_start is not None


def _start(member: MemberResult, offered: str | None, solutions: Mapping[str, str]) -> str | None:
    # The record of a solution read from the store names the start of the solve that made it.
    record = member.warm_start or {}
    if record.get("status") != "warm":
        return None
    return solutions.get(str(record.get("source")), offered)


def _diverged(member: MemberResult) -> bool:
    return member.status != "ok" and (
        member.exit_class == EXIT_CONVERGENCE
        or str(member.error).partition(":")[0] in _SOLVER_FAILURES
    )


def _same_refusal(one: Mapping[str, Any], other: Mapping[str, Any]) -> bool:
    return (one["gate"], one["quantity"]) == (other["gate"], other["quantity"]) and math.isclose(
        one["value"], other["value"], rel_tol=SAME_REFUSAL
    )


def _grown(plan: SweepPlan, sweep: StudySweep) -> SweepPlan:
    # The plan of a list of states with each one's start as the sweep names it, in waves.
    if not sweep.parents:
        return plan
    states = [sweep.state(point.assignments) for point in plan.points]
    waves: dict[str, int] = {}

    def wave(identity: str) -> int:
        if identity not in waves:
            start = sweep.parents.get(identity)
            waves[identity] = 0 if start is None else 1 + wave(start)
        return waves[identity]

    order = sorted(range(len(states)), key=lambda at: wave(states[at].id))
    index = {states[at].id: new for new, at in enumerate(order)}
    points = tuple(
        replace(
            plan.points[at],
            index=new,
            wave=waves[states[at].id],
            parent=index.get(sweep.parents.get(states[at].id, "")),
        )
        for new, at in enumerate(order)
    )
    # The members that the plan holds resolved are in the order it had.
    return replace(plan, points=points, _resolved_members=None)


@dataclass(frozen=True)
class _Values:
    # One state's quantities on the grid, in the units of the page, with what they span.
    values: dict[str, np.ndarray]
    codes: dict[str, Codes]
    rest: bool


@dataclass(frozen=True)
class _Drawn:
    # A quantity as the study draws it: its key among a run's fields and how it is coded.
    name: str
    field: str
    unit: str
    factor: float
    codes: Codes
    over_bulk: bool = False
    limits: tuple[float, float] | None = None


_UNITS = {"_mol_m3": ("M", 1.0e-3), "_V": ("mV", 1.0e3), "_m_s": ("mm/s", 1.0e3)}
_VELOCITY = "velocity"


def _drawn(name: str, group: MapField, codes: Codes, *, over_bulk: bool = False) -> _Drawn:
    known = {"u_r": "_m_s", "u_z": "_m_s"}.get(name, name)
    unit, factor = next(
        (found for suffix, found in _UNITS.items() if known.endswith(suffix)), ("", 1.0)
    )
    if not unit:
        unit = field_unit(name)
    codes = codes if group.scale is None else group.scale
    return _Drawn(name, group.field, unit, factor, codes, over_bulk, group.limits)


def _quantities(study: Study, species: Sequence[str]) -> list[_Drawn]:
    found: list[_Drawn] = []
    for entry in study.fields:
        group = MapField(field=entry) if isinstance(entry, str) else entry
        if group.field == "concentrations":
            found += [_drawn(name, group, "log", over_bulk=True) for name in species]
        elif group.field == "potential":
            found.append(_drawn("phi_V", group, "linear"))
        elif group.field == _VELOCITY:
            found += [_drawn(name, group, "signed") for name in ("u_r", "u_z")]
        else:
            found.append(_drawn(group.field, group, "linear"))
    return found


def _grid(study: Study) -> tuple[np.ndarray, np.ndarray]:
    import numpy as np

    grid = study.grid
    across, up = grid.steps()
    r, z = np.meshgrid(
        grid.step_nm * np.arange(across), grid.z_nm[0] + grid.step_nm * np.arange(up)
    )
    return r, z


def _values(study: Study, run: ReopenedRun, fields: SolutionFields) -> _Values:
    import numpy as np

    located = fields.locate(*_grid(study))
    flows = "u_m_s" in fields.info
    floor = _REST * run.scales.velocity_m_s
    values: dict[str, np.ndarray] = {}
    codes: dict[str, Codes] = {}
    # Whether the water is at rest is the run's, whether or not the study draws the velocity.
    rest = not flows or all(
        float(np.nanmax(np.abs(located.read(name)), initial=0.0)) < floor for name in ("u_r", "u_z")
    )
    for drawn in _quantities(study, fields.species):
        if FIELD_ALIASES.get(drawn.name, (drawn.name, None))[0] not in fields.info:
            # Without the flow a run holds no velocity and no pressure.
            continue
        read = located.read(drawn.name)
        if drawn.name in fields.species:
            # Between the nodes that the positivity gate reads, a quadratic can dip below zero.
            least = float(fields.fluid[2][drawn.name].min())
            read = np.where(read > _UNDERSHOOT * least, read, np.nan)
        if drawn.field == _VELOCITY:
            read = np.where(np.abs(read) < floor, 0.0, read)
        values[drawn.name] = read * drawn.factor
        codes[drawn.name] = drawn.codes
    return _Values(values, codes, rest)


def _order(run: ReopenedRun) -> int:
    return int(run.resolved.model_options.get("order", AXISYMMETRIC.element_order))


def _solved_outcome(run: ReopenedRun) -> Outcome:
    # The run's own currents, and each term's over the same band, whose sum they are.
    quantities = run.quantities
    currents = {name: float(value) for name, value in dict(quantities["currents_A"]).items()}
    lower, upper = (float(value) for value in quantities["indicator_band_nm"])
    order = _order(run)
    indicator = axial_indicator(
        run.solution.space.mesh, lower_nm=lower, upper_nm=upper, order=order
    )
    loads = term_loads(run.solution, AXISYMMETRIC.at_order(order), indicator.space)
    terms = loads.currents(indicator)
    for name, parts in terms.items():
        largest = max(abs(value) for value in parts.values())
        if not abs(math.fsum(parts.values()) - currents[name]) <= SUM_TOLERANCE * largest:
            raise ExplainerDataError(
                f"The terms of {name}'s flux do not add up to its current in {run.directory}."
            )
    return Outcome(
        status="solved",
        current_A=rounded(float(quantities["current_A"])),
        currents_A={name: rounded(value) for name, value in currents.items()},
        terms_A={
            name: {part: rounded(value) for part, value in parts.items()}
            for name, parts in terms.items()
        },
        driven=bool(quantities.get("routes_checked", True)),
    )


def _profile(run: ReopenedRun, outcome: Outcome) -> Profile:
    import numpy as np

    data = deployed_mesh(run.resolved, run.mesh, solved=True).data
    low, high = fluid_elements(run.solution.space.mesh).wall_nm
    heights = np.linspace(low, high, PROFILE_HEIGHTS + 2)[1:-1]
    order = _order(run)
    found = lumen_currents(
        run.solution, AXISYMMETRIC.at_order(order), data, heights, order=order, by_term=True
    )
    terms = found.terms_A or {}
    gap = max(
        float(np.max(np.abs(values - outcome.currents_A[name])))
        for name, values in found.currents_A.items()
    )
    # A species' current is what is left of terms that nearly cancel, and the quadrature errs by a
    # share of the terms, at a low bias as at a high one.
    largest = max(
        float(np.max(np.abs(each))) for parts in terms.values() for each in parts.values()
    )
    if not gap <= ROUTE_AGREEMENT_TOLERANCE * max(largest, NO_CURRENT_A):
        raise ExplainerDataError(
            f"The current through a section of the lumen departs from that of the run "
            f"{run.directory} by {gap:.3g} A, {gap / max(largest, NO_CURRENT_A):.2g} of the "
            f"largest term's current. The limit is {ROUTE_AGREEMENT_TOLERANCE:.0e}."
        )

    def row(values: np.ndarray) -> list[float]:
        return [rounded(float(value)) for value in values]

    return Profile(
        z_nm=row(found.z_nm),
        half_nm=row(found.half_nm),
        departure_A=rounded(gap),
        currents_A={name: row(values) for name, values in found.currents_A.items()},
        terms_A={
            name: {part: row(values) for part, values in parts.items()}
            for name, parts in terms.items()
        },
    )


def _failures(outcomes: Sequence[Ended]) -> None:
    # A crash or a full disk is no result of the model, and all of them are named at once.
    unexplained = [
        f"{state.id} ({_off(state)}): {member.error}"
        for state, member, _ in outcomes
        if member.status != "ok" and member.refusal is None and not _diverged(member)
    ]
    if unexplained:
        raise ExplainerDataError(
            "These states failed for another reason than a gate or a solve that does not converge, "
            "so they are not exported:\n  " + "\n  ".join(unexplained)
        )


def _off(state: State) -> str:
    off = [key for key, on in state.settings.items() if not on]
    return f"point {state.point}, " + (f"without {listed(off)}" if off else "every switch on")


def _without_solution(member: MemberResult) -> Outcome:
    if member.refusal is None:
        # The solver's own words, without the name of its error.
        why = str(member.error).partition(": ")[2] or str(member.error)
        return Outcome(status="not converged", why=why)
    record = dict(member.refusal or {})
    value = record["value"]
    record["value"] = value if value is not None and math.isfinite(value) else None
    return Outcome(status="refused", refusal=Refusal(**record))


def exported(
    compiled: Compiled,
    job: Job,
    outcomes: Sequence[Ended],
    folder: Path,
    *,
    computed: Computed,
    store: Store,
    pins: Pins | None = None,
) -> Path:
    """Write a job's part of the index, and its archive of maps, into ``folder``.

    Parameters
    ----------
    pins
        The pinned files; a job solved on another mesh than its own is refused.

    Returns
    -------
    Path
        The part's file. Its archive is beside it, named by its digest.

    Raises
    ------
    ExplainerDataError
        A failure that is neither a gate's nor a solve without convergence, a sample that
        contradicts its claim, or a mesh check solved on the mesh of the states it checks.
    """
    # An approach solves states of other jobs too.
    own = {state.id for state in compiled.solved(job)}
    outcomes = [each for each in outcomes if each.state.id in own]
    _failures(outcomes)
    study = compiled.study
    presets = {
        compiled.at(point, off).id
        for off in compiled.presets().values()
        for point in range(len(compiled.points))
    }
    records: dict[str, Outcome] = {}
    values: dict[str, _Values] = {}
    kept: dict[str, _Values] = {}
    profiles: dict[str, Profile] = {}
    bulks: dict[str, dict[str, float]] = {}
    meshes: set[str] = set()
    for state, member, _ in outcomes:
        if member.status != "ok":
            records[state.id] = _without_solution(member)
            continue
        run = reopen(Path(str(member.directory)), store=store)
        meshes.add(deployed_mesh(run.resolved, run.mesh, solved=True).content_hash)
        records[state.id] = outcome = _solved_outcome(run)
        if job.mesh_check:
            continue
        fields = fields_of(run.solution, reservoir_ratio=run.resolved.reservoir_ratio)
        read = _values(study, run, fields)
        (kept if state.sample else values)[state.id] = read
        if state.id in presets:
            bulks[state.id] = fields.bulk_mol_m3
            profiles[state.id] = _profile(run, outcome)
        logger.info("exported %s (%s)", state.id, _off(state))
    mesh = _one_mesh(job, meshes, pins)
    folder.mkdir(parents=True, exist_ok=True)
    files, places = _files([state for state, *_ in outcomes if state.id in values], values)
    archive = _archived(files, folder) if files else None
    part = Part(
        schema=PART_SCHEMA,
        study=study.name,
        computed=computed,
        job=job.name,
        mesh=mesh,
        states={state.id: records[state.id] for state, *_ in outcomes if not state.sample},
        starts={
            each.state.id: each.start
            for each in outcomes
            if each.start is not None and not each.state.sample
        },
        places=places,
        rest=[each for each, read in values.items() if read.rest],
        files=[
            MapFile(
                name=file.name,
                archive=archive.sha256 if archive else "",
                scales=file.scales,
                states=file.states,
            )
            for file in files
        ],
        extents=_extents(study, {each: values[each] for each in bulks}, bulks),
        profiles=profiles,
        samples=_samples(compiled, outcomes, records, {**values, **kept}),
        archive=archive,
    )
    target = folder / f"{job.name}.part.json"
    target.write_text(part.model_dump_json(by_alias=True) + "\n", encoding="utf-8")
    return target


def _one_mesh(job: Job, meshes: Iterable[str], pins: Pins | None) -> str:
    found = sorted(meshes)
    if not found and pins is not None:
        # No state has a solution, so none names its mesh: the job solves on the pinned one alone.
        return (pins.check if job.mesh_check else pins.mesh).content_hash
    if len(found) != 1:
        raise ExplainerDataError(
            f"The states of {job.name} were solved on {len(found)} meshes. They need one."
        )
    if pins is not None:
        own = pins.check if job.mesh_check else pins.mesh
        if found[0] != own.content_hash:
            other = "the mesh of the states it checks" if job.mesh_check else "another mesh"
            raise ExplainerDataError(
                f"The runs of {job.name} name the mesh {found[0][:12]}, which is not the pinned "
                f"mesh {own.content_hash[:12]}. They were solved on {other}."
            )
    return found[0]


@dataclass(frozen=True)
class _File:
    scales: dict[str, Scale]
    states: list[str]
    held: bytes = field(repr=False)

    @property
    def name(self) -> str:
        return f"{hashlib.sha256(self.held).hexdigest()[:16]}.maps"


def _files(
    states: Sequence[State], values: Mapping[str, _Values]
) -> tuple[list[_File], dict[str, tuple[str, int]]]:
    groups: dict[tuple[tuple[str, ...], bool], list[str]] = {}
    for state in states:
        read = values[state.id]
        # Water at rest and an undriven pore have ranges of their own, which another state's
        # would blur or be blurred by.
        groups.setdefault((tuple(read.values), read.rest), []).append(state.id)
    files: list[_File] = []
    places: dict[str, tuple[str, int]] = {}
    codes = {name: each for read in values.values() for name, each in read.codes.items()}
    for (names, _), ids in groups.items():
        for chunk in batched(ids, STATES_IN_A_FILE):
            scales = {
                name: scale_of(codes[name], [values[each].values[name] for each in chunk])
                for name in names
            }
            raw = b"".join(
                encoded(values[each].values[name], scales[name]).tobytes()
                for name in names
                for each in chunk
            )
            file = _File(scales, list(chunk), gzip.compress(raw, compresslevel=9, mtime=0))
            files.append(file)
            places |= {each: (file.name, place) for place, each in enumerate(chunk)}
    return files, places


def _archived(files: Sequence[_File], folder: Path) -> FilePin:
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w", format=tarfile.USTAR_FORMAT) as archive:
        for file in files:
            entry = tarfile.TarInfo(file.name)
            entry.size = len(file.held)
            archive.addfile(entry, io.BytesIO(file.held))
    held = buffer.getvalue()
    pin = FilePin(sha256=hashlib.sha256(held).hexdigest(), bytes=len(held))
    (folder / f"{pin.sha256}.tar").write_bytes(held)
    return pin


def _extents(
    study: Study, values: Mapping[str, _Values], bulks: Mapping[str, Mapping[str, float]]
) -> dict[str, tuple[float, float]]:
    # What each quantity spans over the presets, a concentration over its bulk.
    import numpy as np

    found: dict[str, tuple[float, float]] = {}
    for each, read in values.items():
        for drawn in _quantities(study, list(bulks[each])):
            if drawn.name not in read.values:
                continue
            held = read.values[drawn.name]
            if drawn.over_bulk:
                held = held / (bulks[each][drawn.name] * drawn.factor)
            low, high = found.get(drawn.name, (math.inf, -math.inf))
            found[drawn.name] = (
                min(low, float(np.nanmin(held))),
                max(high, float(np.nanmax(held))),
            )
    return found


def _samples(
    compiled: Compiled,
    outcomes: Sequence[Ended],
    records: Mapping[str, Outcome],
    values: Mapping[str, _Values],
) -> dict[int, float]:
    # The largest departure of each claim's samples from the state that stands for them.
    import numpy as np

    largest: dict[int, float] = {}
    for state, *_ in outcomes:
        if not state.sample or state.claim is None:
            continue
        off = [key for key, on in state.settings.items() if not on]
        stands, full = compiled.at(state.point, off), compiled.at(state.point)
        claim = compiled.study.claims[state.claim]
        found, expected = records[state.id], records[stands.id]
        if found.status != "solved" and expected.status == "solved":
            raise ExplainerDataError(
                f"The sample {state.id} ({_off(state)}) has no solution from any start, so it does "
                f"not test the study's claim on it. It is {found.status}: "
                f"{found.why or (found.refusal.text if found.refusal else '')}"
            )
        if found.status == "solved" and expected.status != "solved":
            raise _contradicted(
                claim, state, f"it is solved, and the state it equals is {expected.status}"
            )
        departure = 0.0
        if found.status == "solved":
            # Without a full model, against the state's own currents, which can be round-off.
            whole = records.get(full.id)
            against = (whole.currents_A if whole is not None else {}) or expected.currents_A
            scale = max(NO_CURRENT_A, *(abs(each) for each in against.values()))
            for name, current in found.currents_A.items():
                gap = abs(current - expected.currents_A[name])
                departure = max(departure, gap / scale)
            reference = values.get(full.id, values[stands.id]).values
            for name in {*values[state.id].values, *values[stands.id].values}:
                mine, other = (
                    np.nan_to_num(values[each].values.get(name, np.zeros(1)))
                    for each in (state.id, stands.id)
                )
                wide = np.nan_to_num(reference.get(name, np.zeros(1)))
                span = float(wide.max() - wide.min())
                if full.id not in values:
                    # A state that nothing drives is even, so its own range can be round-off.
                    span = max(span, float(np.abs(wide).max()))
                gap = float(np.max(np.abs(mine - other)))
                departure = max(departure, gap / span if span else gap)
        if not departure <= CLAIM_TOLERANCE:
            raise _contradicted(
                claim,
                state,
                f"it differs by {departure:.2g} of the full model's, and the limit is "
                f"{CLAIM_TOLERANCE:.0e}",
            )
        largest[state.claim] = max(largest.get(state.claim, 0.0), departure)
    return largest


def _contradicted(claim: Claim, state: State, how: str) -> ExplainerDataError:
    when = listed(f"{key} {'on' if on else 'off'}" for key, on in claim.when.items())
    return ExplainerDataError(
        f"The study claims that with {when} a state depends on {listed(claim.depends_on)} alone. "
        f"The sample {state.id} ({_off(state)}) contradicts it: {how}. Correct the claim."
    )


def joined(compiled: Compiled, parts: Sequence[Part], pins: Pins) -> Index:
    """Join the parts of a computation into the study's index.

    A trial's parts may leave states out, which then read as not computed.

    Raises
    ------
    ExplainerDataError
        Parts of two computations, or a job without its part.
    """
    study = compiled.study
    if not parts:
        raise ExplainerDataError(f"There is no part of {study.name}'s index.")
    computed = parts[0].computed
    if any(part.computed != computed or part.study != study.name for part in parts):
        raise ExplainerDataError("The parts of an index come from more than one computation.")
    if computed.study != study.digest:
        raise ExplainerDataError(
            f"{study.source.name} or its base case has changed since the data were computed. "
            "Compute them again."
        )
    trial = computed.by == "trial"
    held = {part.job: part for part in parts}
    absent = [job.name for job in compiled.jobs() if job.name not in held]
    if absent and not trial:
        raise ExplainerDataError(f"The computation lacks {listed(absent)}.")
    check_job = next(job for job in compiled.jobs() if job.mesh_check)
    main = [part for part in parts if part.job != check_job.name]
    checks = held.get(check_job.name)
    if any(part.mesh != pins.mesh.content_hash for part in main) or (
        checks is not None and checks.mesh != pins.check.content_hash
    ):
        raise ExplainerDataError("A part was solved on another mesh than the pinned one.")

    files = [file for part in main for file in part.files]
    numbers = {file.name: number for number, file in enumerate(files)}
    outcomes = {key: each for part in main for key, each in part.states.items()}
    places = {key: each for part in main for key, each in part.places.items()}
    rest = {each for part in main for each in part.rest}
    starts = {key: each for part in main for key, each in part.starts.items()}
    order = {state.id: at for at, state in enumerate(_shown(compiled))}
    states = [
        _record(
            compiled,
            state,
            outcomes,
            places,
            numbers,
            start=starts.get(state.id),
            resting=state.id in rest,
        )
        for state in _shown(compiled)
    ]
    if not trial:
        without = [state.id for state in states if state.why == _NOT_SOLVED]
        if without:
            raise ExplainerDataError(f"The computation gives no result for {listed(without)}.")
    extents: dict[str, tuple[float, float]] = {}
    for part in main:
        for name, (low, high) in part.extents.items():
            a, b = extents.get(name, (low, high))
            extents[name] = (min(a, low), max(b, high))
    texts: list[list[dict[str, Any]]] = []
    points: list[PointRecord] = []
    species: dict[str, None] = {}
    for at, equations in zip(compiled.points, compiled.equations, strict=True):
        text = json.loads(json.dumps([asdict(line) for line in equations]))
        if text not in texts:
            texts.append(text)
        bulk = _bulk_M(substitute(compiled.base, at), study.base_path().parent)
        species |= dict.fromkeys(bulk)
        points.append(PointRecord(at=dict(at), bulk_M=bulk, equations=texts.index(text)))
    marks = {mark.id: mark for lines in compiled.equations for line in lines for mark in line.marks}
    every = _quantities(study, list(species))
    try:
        return Index(
            schema=INDEX_SCHEMA,
            study=study.name,
            computed=computed,
            base=study.base_path().read_text(encoding="utf-8"),
            pins=pins,
            deviations=[f"{each.path} = {each.value}" for each in deviations(compiled.base)],
            parameters=correction_parameters(compiled),
            mesh_check=_mesh_check(compiled, check_job, checks, outcomes),
            band_nm=_band_nm(compiled.base),
            page=list(study.page),
            grid=GridRecord(
                step_nm=study.grid.step_nm,
                r_nm=(0.0, study.grid.steps()[0]),
                z_nm=(study.grid.z_nm[0], study.grid.steps()[1]),
            ),
            quantities=[
                Quantity(
                    name=drawn.name,
                    field=drawn.field,
                    unit=drawn.unit,
                    codes=drawn.codes,
                    over_bulk=drawn.over_bulk,
                    limits=_limits(drawn, every, extents),
                )
                for drawn in every
            ],
            switches=[
                SwitchRecord(
                    key=key,
                    marks=[
                        mark.id
                        for mark in marks.values()
                        if key in (mark.path, mark.on) and mark.kind in ("switch", "factor")
                    ],
                    without=_without(compiled, key, marks.values()),
                )
                for key in study.keys
            ],
            equations=texts,
            factors={
                label: meaning
                for label, meaning in FACTOR_MEANINGS.items()
                if any(mark.label == label for mark in marks.values())
            },
            axes=[[dict(point) for point in axis.points()] for axis in study.axes],
            titles={
                path: _TITLES[path]
                for axis in study.axes
                for path in axis.points()[0]
                if path in _TITLES
            },
            points=points,
            presets={
                name: sum(1 << study.keys.index(key) for key in off)
                for name, off in compiled.presets().items()
            },
            couplings=[
                CouplingRecord(
                    switch=study.keys.index(each.switch),
                    takes=[study.keys.index(key) for key in each.takes],
                    why=each.why,
                )
                for each in study.couplings
            ],
            claims=[
                ClaimRecord(
                    when=claim.when,
                    depends_on=claim.depends_on,
                    why=claim.why,
                    samples=sum(state.sample and state.claim == at for state in compiled.states),
                    largest=rounded(max((part.samples.get(at, 0.0) for part in main), default=0)),
                )
                for at, claim in enumerate(study.claims)
            ],
            archives=[part.archive for part in main if part.archive is not None],
            files=files,
            states=states,
            combinations=[
                [order[compiled.states[number].id] for number in table]
                for table in compiled.combinations
            ],
            profiles={key: each for part in main for key, each in part.profiles.items()},
        )
    except ValidationError as error:
        raise ExplainerDataError(render_problems(study.name, error)) from None


_NOT_SOLVED = "The trial did not solve this state."

_TITLES = {
    "boundary_conditions.bias_V": "voltage",
    "electrolyte.concentration_M": "salt concentration",
}
"""What a reader calls a path that an axis varies; another is called by the path's last key."""


def _in_words(refusal: Refusal) -> str:
    # What a gate refused as a page says it. Any other gate's own text stands alone.
    value = refusal.value
    if refusal.gate == PositivityGate.name:
        return f"The concentration of {_charged(refusal.quantity)} would fall below zero."
    if value is not None and refusal.gate == PackingFractionGate.name:
        return (
            f"The ions would take up {_over(value, PACKING_LIMIT, 1)} of the space at one place, "
            f"and the limit is {PACKING_LIMIT:.0%}."
        )
    if value is not None and refusal.gate == RouteDisagreementError.criterion:
        return (
            "Two ways to compute the current differ by "
            f"{_over(value, ROUTE_AGREEMENT_TOLERANCE, 2)}, and the limit is "
            f"{ROUTE_AGREEMENT_TOLERANCE:.1%}."
        )
    return ""


_MOST_DIGITS = 9


def _over(value: float, limit: float, digits: int) -> str:
    # Per cent, to as many digits as tell the value from the limit that it passes.
    while digits < _MOST_DIGITS and round(100 * value, digits) == round(100 * limit, digits):
        digits += 1
    return f"{value:.{digits}%}"


def _charged(species: str) -> str:
    # Na+ with its charge raised.
    raised = str.maketrans("0123456789+-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻")
    return re.sub(r"\d*[+-]+$", lambda found: found[0].translate(raised), species)


def _band_nm(base: CaseDocument) -> tuple[float, float]:
    # The band that every run on the base's mesh takes, about the middle of the membrane.
    geometry = base.geometry
    if geometry is None or geometry.membrane is None:
        raise InvalidValueError(
            "The base case gives no geometry.membrane, so the heights of a term's current are "
            "not known.",
            case_paths=("geometry.membrane",),
        )
    half = BAND_FRACTION * geometry.membrane.thickness_nm / 2.0
    centre = geometry.membrane.centre_z_nm
    return rounded(centre - half), rounded(centre + half)


def _without(compiled: Compiled, key: str, marks: Iterable[Mark]) -> dict[str, FieldValue]:
    # What a reader writes into a case to have the switch off: a term's name goes from the list.
    if key in compiled.study.terms:
        return {TERMS_PATH: compiled.at(0, [key]).assignments[TERMS_PATH]}
    return {key: next((mark.off for mark in marks if mark.path == key), False)}


def _shown(compiled: Compiled) -> list[State]:
    return [state for state in compiled.states if not state.sample]


def _record(
    compiled: Compiled,
    state: State,
    outcomes: Mapping[str, Outcome],
    places: Mapping[str, tuple[str, int]],
    numbers: Mapping[str, int],
    *,
    start: str | None,
    resting: bool,
) -> StateRecord:
    outcome = outcomes.get(state.id) or Outcome(
        status="not computed", why=state.refused or _NOT_SOLVED
    )
    if outcome.refusal is not None:
        said = _in_words(outcome.refusal)
        outcome = outcome.model_copy(
            update={"refusal": outcome.refusal.model_copy(update={"said": said})}
        )
    keys = compiled.study.keys
    place = places.get(state.id)
    return StateRecord(
        **outcome.model_dump(),
        id=state.id,
        point=state.point,
        off=[at for at, key in enumerate(keys) if not state.settings[key]],
        claim=state.claim,
        start=start,
        rest=resting,
        map=None if place is None else (numbers[place[0]], place[1]),
    )


def _bulk_M(case: CaseDocument, beside: Path) -> dict[str, float]:
    # Each species' bulk by its key among the fields, as a solve's fields record it.
    resolved = resolve(case, base=beside)
    return {
        attribute_name(concentration_field_name(ion.name)): resolved.concentration_M
        for ion in resolved.electrolyte.species
    }


def _limits(
    drawn: _Drawn, every: Sequence[_Drawn], extents: Mapping[str, tuple[float, float]]
) -> tuple[float, float]:
    # One range for the quantities of a field, so that two ions or two components compare.
    if drawn.limits is not None:
        return drawn.limits
    same = [
        extents[each.name] for each in every if each.field == drawn.field and each.name in extents
    ]
    low = min((span[0] for span in same), default=0.0)
    high = max((span[1] for span in same), default=0.0)
    if drawn.codes == "signed":
        high = max(abs(low), abs(high))
        low = -high
    return outwards(low, math.floor), outwards(high, math.ceil)


def _mesh_check(
    compiled: Compiled, job: Job, part: Part | None, outcomes: Mapping[str, Outcome]
) -> MeshCheckRecord:
    states = {} if part is None else dict(part.states)
    moved = [
        abs(each.current_A - other.current_A) / abs(other.current_A)
        for key, each in states.items()
        if each.current_A is not None
        and (other := outcomes.get(key)) is not None
        and other.current_A
        and other.driven
    ]
    return MeshCheckRecord(
        set=dict(compiled.study.mesh_check.set),
        states=states,
        moved=rounded(max(moved)) if moved else None,
        missing=[state.id for state in compiled.solved(job) if state.id not in states],
    )


def results_of(outcomes: Sequence[Ended], *, store: Store) -> dict[str, Outcome]:
    """Return what each state gave, without its maps, to compare with an index."""
    _failures(outcomes)
    return {
        state.id: _solved_outcome(reopen(Path(str(member.directory)), store=store))
        if member.status == "ok"
        else _without_solution(member)
        for state, member, _ in outcomes
    }


@dataclass(frozen=True)
class Confirmation:
    """What solving a few of an index's states again showed.

    Parameters
    ----------
    states
        How many were solved.
    seconds
        The solver's time in all.
    changes
        Each change that makes a new computation worth it; empty where the data still stand.
    """

    states: int
    seconds: float
    changes: list[str]


def confirmation(
    index: Index,
    compiled: Compiled,
    files: Prepared,
    folder: Path,
    *,
    session: Session,
    workers: int,
) -> Confirmation:
    """Solve the study's ``confirm:`` states again on the pinned files and compare them.

    The equations, their controls and the correction parameters are compared too, with no solve.

    Raises
    ------
    ExplainerDataError
        The session's store held a state already. It says nothing of the program as it is now.
    """
    files.verify()
    job = compiled.jobs()[0]
    case = files.case(compiled.base, job)
    chosen = {state.id for state in compiled.chosen(compiled.study.confirm)}
    sweeps = _as_solved(index, compiled, chosen, f"{index.study}-confirm", case)
    outcomes = solved(
        compiled, sweeps, folder, base=case, session=session, workers=workers, retries=0
    )
    held = [each.state.id for each in outcomes if each.member.cached]
    if held:
        raise ExplainerDataError(
            f"The store {session.store.root} held {listed(held)} already, so nothing was solved "
            "for them. Confirm with an empty store."
        )
    results = results_of(
        [each for each in outcomes if each.state.id in chosen], store=session.store
    )
    return Confirmation(
        states=len(results),
        seconds=math.fsum(each.member.seconds for each in outcomes),
        changes=[*program_changes(index, compiled), *compared(index, results)],
    )


def _as_solved(
    index: Index, compiled: Compiled, chosen: Iterable[str], name: str, base: CaseDocument
) -> tuple[StudySweep, ...]:
    # The chosen states and those on the way to them, each from the start that the index names, so
    # that a difference is the program's and not another path's.
    records = {state.id: state for state in index.states}
    states = {state.id: state for state in compiled.states}
    wanted: dict[str, State] = {}
    left = [each for each in chosen if each in states]
    while left:
        each = left.pop()
        if each not in wanted:
            wanted[each] = states[each]
            start = records[each].start if each in records else None
            left += [start] if start in states else []
    parents = {
        each: start
        for each in wanted
        if each in records and (start := records[each].start) is not None and start in wanted
    }
    return (compiled.listed_sweep(list(wanted.values()), name, base=base, parents=parents),)


def computed_now(study: Study, repository: Path, *, date: str, run: str | None = None) -> Computed:
    """Return the record of a computation made now: a workflow's where it has a run, or a trial."""
    return Computed(
        by="trial" if run is None else "workflow",
        run=run,
        version=__version__,
        date=date,
        solver=solver_digest(repository),
        study=study.digest,
    )
