"""An explainer's data made: its files pinned, its states solved, and both exported to an index."""

from __future__ import annotations

import gzip
import hashlib
import io
import json
import logging
import math
import tarfile
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import asdict, dataclass, field
from itertools import batched
from pathlib import Path
from typing import TYPE_CHECKING, Any, Final

from pydantic import ValidationError

from nanopnp.api.case import Case
from nanopnp.api.session import Session
from nanopnp.api.sweep import run_plan
from nanopnp.core.errors import InvalidValueError, listed
from nanopnp.core.public import __version__
from nanopnp.io.case import CaseDocument, dump_case, render_problems
from nanopnp.io.case_paths import substitute
from nanopnp.io.defaults import deviations
from nanopnp.io.vocabulary import concentration_field_name
from nanopnp.mesh.ingest import deployed_mesh
from nanopnp.numerics.measures import AXISYMMETRIC
from nanopnp.pipeline.case import resolve
from nanopnp.post.export import attribute_name, fields_of
from nanopnp.post.fields import field_unit
from nanopnp.post.indicator import axial_indicator, fluid_elements
from nanopnp.post.qoi import ROUTE_AGREEMENT_TOLERANCE, term_loads
from nanopnp.post.sections import lumen_currents
from nanopnp.sweep.plan import build_plan, write_plan
from nanopnp.sweep.run import MemberResult
from nanopnp.validation.explainer_index import (
    INDEX_SCHEMA,
    PART_SCHEMA,
    ClaimRecord,
    Codes,
    Computed,
    ExplainerDataError,
    FilePin,
    GridRecord,
    Index,
    MapFile,
    MeshCheckRecord,
    MeshPin,
    Outcome,
    OverlayRecord,
    Part,
    Pins,
    PointRecord,
    Profile,
    Quantity,
    Refusal,
    Scale,
    StateRecord,
    SwitchRecord,
    correction_parameters,
    encoded,
    file_pin,
    outwards,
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
    from nanopnp.post.fields import SolutionFields
    from nanopnp.validation.runs import ReopenedRun

__all__ = [
    "Prepared",
    "computed_now",
    "exported",
    "joined",
    "prepared",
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

PROFILE_HEIGHTS = 41

_REST = 1.0e-12
"""A speed below this share of the velocity's scale is round-off, so the water is at rest."""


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


def solved(
    sweeps: Iterable[StudySweep], folder: Path, *, session: Session, workers: int = 1
) -> list[tuple[State, MemberResult]]:
    """Solve sweeps one after another, and return each state with its member's record."""
    found: list[tuple[State, MemberResult]] = []
    for sweep in sweeps:
        directory = folder / sweep.name
        directory.mkdir(parents=True, exist_ok=True)
        base = dump_case(sweep.base, directory / "base.case.yaml")
        document = sweep.document(base.resolve(), workers)
        (directory / "sweep.yaml").write_text(dumped(document), encoding="utf-8")
        plan = build_plan(document)
        write_plan(plan, directory)
        members = run_plan(plan, directory, session=session, workers=workers)
        found += [(sweep.state(plan.point(each.index).assignments), each) for each in members]
    return found


@dataclass(frozen=True)
class _Values:
    # One state's quantities on the grid, in the units of the page, with what they span.
    values: dict[str, np.ndarray]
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
    rest = True
    for drawn in _quantities(study, fields.species):
        if drawn.field == _VELOCITY and not flows:
            continue
        read = located.read(drawn.name)
        if drawn.field == _VELOCITY:
            read = np.where(np.abs(read) < floor, 0.0, read)
            rest = rest and not np.any(np.nan_to_num(read))
        values[drawn.name] = read * drawn.factor
    return _Values(values, rest)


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


def _profile(run: ReopenedRun, driven: bool) -> Profile:
    import numpy as np

    data = deployed_mesh(run.resolved, run.mesh, solved=True).data
    low, high = fluid_elements(run.solution.space.mesh).wall_nm
    heights = np.linspace(low, high, PROFILE_HEIGHTS + 2)[1:-1]
    order = _order(run)
    found = lumen_currents(
        run.solution, AXISYMMETRIC.at_order(order), data, heights, order=order, by_term=True
    )
    departure = found.departure(run.quantities) if driven else None
    if departure is not None and departure > ROUTE_AGREEMENT_TOLERANCE:
        raise ExplainerDataError(
            f"The current through a section of the lumen departs from that of the run "
            f"{run.directory} by {departure:.2g} of the largest species current. The "
            f"limit is {ROUTE_AGREEMENT_TOLERANCE:.0e}."
        )

    def row(values: np.ndarray) -> list[float]:
        return [rounded(float(value)) for value in values]

    return Profile(
        z_nm=row(found.z_nm),
        half_nm=row(found.half_nm),
        currents_A={name: row(values) for name, values in found.currents_A.items()},
        terms_A={
            name: {part: row(values) for part, values in parts.items()}
            for name, parts in (found.terms_A or {}).items()
        },
    )


def _failures(outcomes: Sequence[tuple[State, MemberResult]]) -> None:
    # A failure that no gate explains is no result, and all of them are named at once.
    unexplained = [
        f"{state.id} ({_off(state)}): {member.error}"
        for state, member in outcomes
        if member.status != "ok" and member.refusal is None
    ]
    if unexplained:
        raise ExplainerDataError(
            "No gate explains why these states have no solution, so they are not exported:\n  "
            + "\n  ".join(unexplained)
        )


def _off(state: State) -> str:
    off = [key for key, on in state.settings.items() if not on]
    return f"point {state.point}, " + (f"without {listed(off)}" if off else "every switch on")


def _refused(member: MemberResult) -> Outcome:
    record = dict(member.refusal or {})
    value = record["value"]
    record["value"] = value if value is not None and math.isfinite(value) else None
    return Outcome(status="refused", refusal=Refusal(**record))


def exported(
    compiled: Compiled,
    job: Job,
    outcomes: Sequence[tuple[State, MemberResult]],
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
        A failure that no gate explains, a sample that contradicts its claim, or a mesh check
        solved on the mesh of the states it checks.
    """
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
    for state, member in outcomes:
        if member.status != "ok":
            records[state.id] = _refused(member)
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
            profiles[state.id] = _profile(run, outcome.driven)
        logger.info("exported %s (%s)", state.id, _off(state))
    mesh = _one_mesh(job, meshes, pins)
    folder.mkdir(parents=True, exist_ok=True)
    files, places = _files(study, [state for state, _ in outcomes if state.id in values], values)
    archive = _archived(files, folder) if files else None
    part = Part(
        schema=PART_SCHEMA,
        study=study.name,
        computed=computed,
        job=job.name,
        mesh=mesh,
        states={state.id: records[state.id] for state, _ in outcomes if not state.sample},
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
    study: Study, states: Sequence[State], values: Mapping[str, _Values]
) -> tuple[list[_File], dict[str, tuple[str, int]]]:
    groups: dict[tuple[tuple[str, ...], bool], list[str]] = {}
    for state in states:
        read = values[state.id]
        # Water at rest and an undriven pore have ranges of their own, which another state's
        # would blur or be blurred by.
        groups.setdefault((tuple(read.values), read.rest), []).append(state.id)
    files: list[_File] = []
    places: dict[str, tuple[str, int]] = {}
    codes = {
        drawn.name: drawn.codes
        for drawn in _quantities(
            study, sorted({name for each in values.values() for name in each.values})
        )
    }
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
    outcomes: Sequence[tuple[State, MemberResult]],
    records: Mapping[str, Outcome],
    values: Mapping[str, _Values],
) -> dict[int, float]:
    # The largest departure of each claim's samples from the state that stands for them.
    import numpy as np

    largest: dict[int, float] = {}
    for state, _ in outcomes:
        if not state.sample or state.claim is None:
            continue
        off = [key for key, on in state.settings.items() if not on]
        stands, full = compiled.at(state.point, off), compiled.at(state.point)
        claim = compiled.study.claims[state.claim]
        found, expected = records[state.id], records[stands.id]
        if found.status != expected.status:
            raise _contradicted(
                claim, state, f"it is {found.status}, and the state it equals is {expected.status}"
            )
        departure = 0.0
        if found.status == "solved":
            scale = max(
                (abs(each) for each in (records.get(full.id) or expected).currents_A.values()),
                default=0.0,
            )
            for name, current in found.currents_A.items():
                gap = abs(current - expected.currents_A[name])
                departure = max(departure, gap / scale if scale else gap)
            reference = values.get(full.id, values[stands.id]).values
            for name in {*values[state.id].values, *values[stands.id].values}:
                mine, other = (
                    np.nan_to_num(values[each].values.get(name, np.zeros(1)))
                    for each in (state.id, stands.id)
                )
                wide = np.nan_to_num(reference.get(name, np.zeros(1)))
                span = float(wide.max() - wide.min())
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
            f"{study.source.name} has changed since its data were computed. Compute them again."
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
    order = {state.id: at for at, state in enumerate(_shown(compiled))}
    states = [
        _record(compiled, state, outcomes, places, numbers, resting=state.id in rest)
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
                )
                for key in study.keys
            ],
            equations=texts,
            axes=[[dict(point) for point in axis.points()] for axis in study.axes],
            points=points,
            presets={
                name: sum(1 << study.keys.index(key) for key in off)
                for name, off in compiled.presets().items()
            },
            overlays=[OverlayRecord(**each.model_dump()) for each in study.states],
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


def _shown(compiled: Compiled) -> list[State]:
    return [state for state in compiled.states if not state.sample]


def _record(
    compiled: Compiled,
    state: State,
    outcomes: Mapping[str, Outcome],
    places: Mapping[str, tuple[str, int]],
    numbers: Mapping[str, int],
    *,
    resting: bool,
) -> StateRecord:
    outcome = outcomes.get(state.id) or Outcome(
        status="not computed", why=state.refused or _NOT_SOLVED
    )
    keys = compiled.study.keys
    place = places.get(state.id)
    return StateRecord(
        **outcome.model_dump(),
        id=state.id,
        point=state.point,
        off=[at for at, key in enumerate(keys) if not state.settings[key]],
        overlays=list(state.overlays),
        claim=state.claim,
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


def results_of(
    outcomes: Sequence[tuple[State, MemberResult]], *, store: Store
) -> dict[str, Outcome]:
    """Return what each state gave, without its maps, to compare with an index."""
    _failures(outcomes)
    return {
        state.id: _solved_outcome(reopen(Path(str(member.directory)), store=store))
        if member.status == "ok"
        else _refused(member)
        for state, member in outcomes
    }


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
