"""A study's files pinned, its states solved, and what each state's solve gave."""

from __future__ import annotations

import math
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, replace
from pathlib import Path
from typing import TYPE_CHECKING, Any, Final, NamedTuple

from pydantic import ValidationError

from nanopnp.api.case import Case
from nanopnp.api.session import Session
from nanopnp.api.sweep import run_plan
from nanopnp.core.errors import EXIT_CONVERGENCE, InvalidValueError, listed
from nanopnp.io.case import CaseDocument, dump_case, render_problems
from nanopnp.mesh.ingest import deployed_mesh
from nanopnp.numerics.measures import AXISYMMETRIC
from nanopnp.post.fields import FIELD_ALIASES, field_unit
from nanopnp.post.indicator import axial_indicator, fluid_elements
from nanopnp.post.qoi import ROUTE_AGREEMENT_TOLERANCE, term_loads
from nanopnp.post.sections import lumen_currents
from nanopnp.sweep.collect import read_members
from nanopnp.sweep.plan import PLAN_FILENAME, SweepPlan, build_plan, read_plan, write_plan
from nanopnp.sweep.run import MemberResult
from nanopnp.validation.explainer_index import (
    Codes,
    ExplainerDataError,
    FilePin,
    MeshPin,
    Outcome,
    Pins,
    Profile,
    Refusal,
    file_pin,
    rounded,
)
from nanopnp.validation.explainers import (
    Compiled,
    Job,
    MapField,
    State,
    Study,
    StudySweep,
    dumped,
    pinned,
)

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

    from nanopnp.post.fields import SolutionFields
    from nanopnp.validation.runs import ReopenedRun

SUM_TOLERANCE: Final = 1.0e-8
"""How far the terms' currents may miss the species' own, relative to the largest: round-off."""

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
