"""ClyA-AS on the outline that the program draws from the paper's charge frames."""

from __future__ import annotations

import argparse
import logging
import sys
from collections import Counter
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path
from typing import Literal, NamedTuple, cast

import yaml
from pydantic import BaseModel, ConfigDict, Field, model_validator

from nanopnp.api.case import Case
from nanopnp.api.session import Session
from nanopnp.charge.fields import load_document
from nanopnp.charge.pqr import PQRFrame
from nanopnp.cli.export import export_artefact
from nanopnp.core.errors import InvalidValueError, NanopnpError, RuledValueError, listed
from nanopnp.core.hashing import file_hash
from nanopnp.core.stages import MissingExtraError
from nanopnp.density.radii import KERNEL_RADII, resolve_radii
from nanopnp.io.defaults import deviations
from nanopnp.io.store import Store, atomic_write_bytes
from nanopnp.structure.ensemble import PAYLOAD_NAME as ENSEMBLE_PAYLOAD
from nanopnp.structure.ensemble import AlignedEnsemble
from nanopnp.structure.protonated import parent_residue
from nanopnp_dev.comparison.cases import CLYA_AS, Pore
from nanopnp_dev.comparison.quantities import (
    AVERAGES,
    FLOWS,
    MARK_OF,
    POTENTIALS,
    RULES,
    significant,
)
from nanopnp_dev.comparison.record import Record as GatedRecord
from nanopnp_dev.comparison.record import read_record, record_file
from nanopnp_dev.comparison.sets import Key, Run, millivolts
from nanopnp_dev.comparison.shapes import Outcome, Point, Shard, read_shards
from nanopnp_dev.comparison.solve import solve_runs
from nanopnp_dev.comparison.tables import Tables, read_tables
from nanopnp_dev.costs import environment_record
from nanopnp_dev.geometry import LocatedLength
from nanopnp_dev.hole import mean_radius
from nanopnp_dev.paper import (
    BUNDLE_FILE,
    FRAMES,
    STRUCTURE_FILE,
    bundle_frames,
    read_frame,
    reference_case,
)
from nanopnp_dev.reference_files import missing

__all__ = [
    "COLUMNS",
    "RECORD_PATH",
    "RUNS",
    "Beside",
    "Column",
    "HoleRadius",
    "Inputs",
    "Profile",
    "Radii",
    "Record",
    "Solved",
    "beside",
    "figure",
    "main",
    "make_record",
    "markdown",
    "misnamed",
    "own_case",
    "pore",
    "read_own_record",
    "set_beside",
    "solve_column",
    "text",
    "write_hole",
    "write_inputs",
    "write_structure",
]

logger = logging.getLogger("nanopnp_dev.own_outline")

Column = Literal["paper", "own"]
Radius = Literal["outline", "probe", "hole"]

COLUMNS: tuple[Column, ...] = ("paper", "own")
"""Whose fixed charge a column takes: the paper's, as its charge file holds it, or the program's."""

_MODULE = "nanopnp_dev.own_outline"

OWN_STRUCTURE = "clya-as-frames-50-99.pdb"
PROFILE_FILE = "profile.yaml"
CHARGE_FILE = "charge.yaml"
INPUTS_FILE = "inputs.json"
HOLE_FILE = "hole.json"

RECORD_SCHEMA: Literal["nanopnp/own-outline/v0.11"] = "nanopnp/own-outline/v0.11"
RECORD_PATH = Path(__file__).resolve().parents[2] / "docs" / "project" / "clya-own-outline.json"

# The outline that stages 1 to 4 drew from the trajectory of the same atoms (knowledge/04, note 01).
PREDICTED = LocatedLength(value_nm=1.611, z_nm=-1.325)

_OUTER = (-0.2, -0.15, 0.0, 0.15, 0.2)

RUNS: tuple[Run, ...] = (
    Run("full", "default", 0.05, _OUTER),
    Run("full", "default", 0.5, (-0.15, 0.0, 0.05, 0.15)),
    Run("full", "default", 3.0, _OUTER),
)
"""The 14 points of a column, which its NOTE in section 7.4 registers."""


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True)


# --- the structure ---------------------------------------------------------------------------

Residue = tuple[str, int, str]
"""A residue: its chain, its number and its insertion code."""

_TAUTOMERS = {
    frozenset({"HD1"}): "HSD",
    frozenset({"HE2"}): "HSE",
    frozenset({"HD1", "HE2"}): "HSP",
}

# The one place of the hydrogen that a neutral histidine holds at either nitrogen.
_EITHER = "HD1 or HE2"

_ELEMENTS = frozenset("HCNOS")


class _Place(NamedTuple):
    residue: Residue
    name: str

    def words(self) -> str:
        chain, number, icode = self.residue
        return f"the atom {self.name} of residue {number}{icode} of chain {chain}"


def _tautomers(frame: PQRFrame, source: str) -> dict[Residue, str]:
    held: dict[Residue, set[str]] = {}
    for chain, number, icode, resname, name in _atoms(frame):
        if parent_residue(resname) == "HIS":
            held.setdefault((chain, number, icode), set()).update({name} & {"HD1", "HE2"})
    found = {}
    for (chain, number, icode), names in held.items():
        if frozenset(names) not in _TAUTOMERS:
            raise InvalidValueError(
                f"The histidine {number}{icode} of chain {chain} holds neither HD1 nor HE2, so "
                "nothing says which tautomer it is.",
                file=source,
            )
        found[chain, number, icode] = _TAUTOMERS[frozenset(names)]
    return found


def _atoms(frame: PQRFrame) -> list[tuple[str, int, str, str, str]]:
    columns = (frame.chain, frame.resid, frame.icode, frame.resname, frame.name)
    return list(zip(*(column.tolist() for column in columns), strict=True))


def _places(frame: PQRFrame, tautomers: Mapping[Residue, str], source: str) -> dict[_Place, int]:
    places: dict[_Place, int] = {}
    for index, (chain, number, icode, _, name) in enumerate(_atoms(frame)):
        residue = (chain, number, icode)
        neutral = tautomers.get(residue) in ("HSD", "HSE")
        place = _Place(residue, _EITHER if neutral and name in ("HD1", "HE2") else name)
        if place in places:
            raise InvalidValueError(f"The frame holds {place.words()} twice.", file=source)
        places[place] = index
    return places


def _label(frame: PQRFrame, index: int, resname: str) -> tuple[str, str]:
    # Columns 13 to 27 of a PDB atom record, and the element of its columns 77 and 78.
    name = str(frame.name[index])
    element = name.lstrip("0123456789")[:1]
    if element not in _ELEMENTS or len(name) > 4 or len(resname) > 3:
        raise InvalidValueError(
            f"The atom {name} of {resname} {frame.resid[index]} is not written as an atom of a "
            "protein. Its name must start with H, C, N, O or S, and fit the PDB format's columns."
        )
    column = name if len(name) == 4 else f" {name:<3}"
    chain, number = str(frame.chain[index]), int(frame.resid[index])
    return f"{column} {resname:>3} {chain}{number:4d}{frame.icode[index] or ' '}", element


def write_structure(frames: Sequence[Path], target: Path) -> Path:
    """Write the charge frames as one PDB file of as many models; return its path.

    Every model lists the same atoms in one order, each at its own frame's place and under the name
    that its own frame gives it. Where a histidine's hydrogen changes nitrogen between frames, it
    and its residue keep the first frame's names, because stage 1 reads one set of names.

    Raises
    ------
    InvalidValueError
        If a frame holds other atoms than the first, or an atom that is not a protein's.
    """
    partial = target.with_name(f"{target.name}.partial")
    labels: dict[_Place, tuple[str, str]] = {}
    with partial.open("w", encoding="utf-8", newline="\n") as handle:
        for model, path in enumerate(frames, start=1):
            frame = read_frame(path)
            tautomers = _tautomers(frame, path.name)
            places = _places(frame, tautomers, path.name)
            if model == 1:
                resnames = frame.resname.tolist()
                for place in sorted(places):
                    index = places[place]
                    resname = tautomers.get(place.residue) or parent_residue(resnames[index])
                    labels[place] = _label(frame, index, resname)
            for place in sorted(places.keys() ^ labels.keys()):
                lacks = "lacks" if place in labels else "holds"
                raise InvalidValueError(
                    f"The frame {lacks} {place.words()}, and the first frame "
                    f"{'holds' if place in labels else 'lacks'} it. Every model must hold the same "
                    "atoms.",
                    file=path.name,
                )
            handle.write(f"MODEL     {model:>4}\n")
            for serial, (place, (label, element)) in enumerate(labels.items(), start=1):
                x, y, z = frame.positions_A[places[place]]
                handle.write(
                    f"ATOM  {serial:5d} {label}   {x:8.3f}{y:8.3f}{z:8.3f}  1.00  0.00"
                    f"          {element:>2}\n"
                )
            handle.write("ENDMDL\n")
        handle.write("END\n")
    partial.replace(target)
    return target


class Renamed(NamedTuple):
    """An atom's name in a structure, and the name that a frame gives the atom in its place."""

    structure: str
    frame: str


def misnamed(frame: Path, structure: Path) -> dict[tuple[str, int], tuple[Renamed, ...]]:
    """Return the residues, by chain and number, that a frame orders otherwise than a structure.

    A trajectory takes its names from the structure and its coordinates by position, so each such
    residue's atoms stand there under wrong names.

    Raises
    ------
    InvalidValueError
        If the two do not hold the same residues in the same order.
    """
    named = [
        (line[21], int(line[22:26]), line[12:16].strip())
        for line in structure.read_text(encoding="utf-8").splitlines()
        if line.startswith(("ATOM", "HETATM"))
    ]
    held = [(chain, number, name) for chain, number, _, _, name in _atoms(read_frame(frame))]
    if [atom[:2] for atom in named] != [atom[:2] for atom in held]:
        raise InvalidValueError(
            f"The structure {structure.name} does not hold the frame's residues in the frame's "
            "order, so the places of their atoms say nothing.",
            file=frame.name,
        )
    found: dict[tuple[str, int], list[Renamed]] = {}
    for (chain, number, ours), (_, _, theirs) in zip(named, held, strict=True):
        if ours != theirs:
            found.setdefault((chain, number), []).append(Renamed(ours, theirs))
    return {residue: tuple(names) for residue, names in found.items()}


def _order_lines(frames: Sequence[Path], structure: Path) -> list[str]:
    by_residue: dict[tuple[str, int], dict[str, tuple[Renamed, ...]]] = {}
    for path in frames:
        for residue, names in misnamed(path, structure).items():
            by_residue.setdefault(residue, {})[path.name] = names
    if not by_residue:
        return [f"Each of the {len(frames)} frames orders its atoms as {structure.name} does."]
    lines = []
    for (chain, number), where in sorted(by_residue.items()):
        lines.append(
            f"Residue {number} of chain {chain} is ordered otherwise than in {structure.name} in "
            f"{len(where)} of the {len(frames)} frames: {listed(list(where))}."
        )
        for names in dict.fromkeys(where.values()):
            count = sum(held == names for held in where.values())
            pairs = [f"its {ours} is the frame's {theirs}" for ours, theirs in names]
            lines.append(f"  in {count} of them, {listed(pairs)}")
    return lines


# --- the inputs ------------------------------------------------------------------------------


class Profile(_Strict):
    """A radius along the pore's height."""

    z_nm: tuple[float, ...]
    radius_nm: tuple[float, ...]

    def narrowest(self) -> LocatedLength:
        """Return the smallest radius with its height."""
        radius, z = min(zip(self.radius_nm, self.z_nm, strict=True))
        return LocatedLength(value_nm=radius, z_nm=z)


class Inputs(_Strict):
    """What stages 1 to 7 made of the frames, without an atom's place or a vertex.

    Parameters
    ----------
    hashes
        The content hash of each stage's artefact.
    deviations
        Each switch that the structure's case sets away from the validated default.
    outline, probe
        The radius of the outline, and that of the largest sphere on the axis, as a mean of the
        frames.
    """

    commit: str
    hashes: dict[str, str]
    deviations: dict[str, object]
    net_charge_e: float
    outline: Profile
    probe: Profile


def own_case(structure: Path, *, pqr: Path | None = None) -> Case:
    """Return the case that draws its outline from the written structure.

    Parameters
    ----------
    pqr
        A supplied charge, registered to the structure; without one, stage 7 makes its own.
    """
    document = reference_case(structure)
    document |= {
        "name": "clya-as-own-outline",
        "inputs": {} if pqr is None else {"pqr": {"path": str(pqr.resolve()), "format": "pqr"}},
        "structure": {
            "source": {"path": str(structure.resolve()), "variant": "ClyA-AS"},
            "ensemble": {"frames": {"count": len(FRAMES)}},
            "symmetry": {"point_group": "C12"},
        },
        "geometry": {"density": {"atoms": "as_loaded"}, "membrane": {"centre_z_nm": 0.0}},
    }
    if pqr is None:
        del document["inputs"]
    return Case.loads(yaml.safe_dump(document, sort_keys=False))


def _progress(fraction: float, message: str) -> None:
    logger.info("%5.1f %% %s", 100 * fraction, message)


def write_inputs(structure: Path, out: Path, store: Store) -> Inputs:
    """Run stages 1 to 7 on the structure, and export what the columns' cases take."""
    case = own_case(structure)
    result = Session(store, write=False).run(case, upto="charge", progress=_progress)
    out.mkdir(parents=True, exist_ok=True)
    export_artefact("contour", result.artefacts["contour"], out / PROFILE_FILE)
    export_artefact("charge", result.artefacts["charge"], out / CHARGE_FILE)
    gate = cast(Mapping[str, object], result.artefacts["contour"].summary["gate"])
    radii = cast(Mapping[str, list[float]], gate["radius_profile"])
    crossed = [place for place, value in enumerate(radii["lumen_nm"]) if value == value]
    z = tuple(radii["z_nm"][place] for place in crossed)
    made = Inputs(
        commit=str(environment_record()["commit"]),
        hashes={name: artefact.hash for name, artefact in result.artefacts.items()},
        deviations={one.path: one.value for one in deviations(case)},
        net_charge_e=cast(float, load_document(out / CHARGE_FILE).q_net_e),
        outline=Profile(z_nm=z, radius_nm=tuple(radii["lumen_nm"][place] for place in crossed)),
        probe=Profile(z_nm=z, radius_nm=tuple(radii["probe_nm"][place] for place in crossed)),
    )
    atomic_write_bytes(out / INPUTS_FILE, (made.model_dump_json(indent=1) + "\n").encode())
    return made


def _registered(frames: Sequence[Path], structure: Path, out: Path, store: Store) -> str:
    bundle = bundle_frames(frames, out / BUNDLE_FILE)
    result = Session(store, write=False).run(
        own_case(structure, pqr=bundle), upto="protonation", progress=_progress
    )
    held = cast(Mapping[str, object], result.artefacts["protonation"].summary["registration"])
    found = ", ".join(f"{name.replace('_', ' ')} {value}" for name, value in held.items())
    return f"All {len(frames)} frames registered to the written structure: {found}."


# --- the solves ------------------------------------------------------------------------------


def pore(column: Column, made: Path) -> Pore:
    """Return the inputs of a column, from the folder that :func:`write_inputs` filled."""
    return Pore(
        name=f"clya-as-own-outline-{column}",
        folder=CLYA_AS.folder,
        charge=CLYA_AS.charge if column == "paper" else made / CHARGE_FILE,
        profile=made / PROFILE_FILE,
    )


def _solves(column: Column) -> str:
    return f"own-outline-{column}"


class MadeFrom(_Strict):
    """The hash of each stage's artefact that a leg took its inputs from."""

    hashes: dict[str, str]


_TAKES: Mapping[Column, tuple[str, ...]] = {"paper": ("contour",), "own": ("contour", "charge")}


def _made_from_file(column: Column, made: Path) -> Path:
    return made / f"{_solves(column)}-inputs.json"


def _read_inputs(made: Path) -> Inputs:
    return Inputs.model_validate_json((made / INPUTS_FILE).read_bytes())


def solve_column(column: Column, made: Path, *, size_scale: float = 1.0) -> Path:
    """Solve a column's 14 points, and say beside their file which inputs they took."""
    # Read before the solves, so that inputs made again while they run are seen.
    hashes = _read_inputs(made).hashes
    took = MadeFrom(hashes={stage: hashes[stage] for stage in _TAKES[column]})
    path = solve_runs(_solves(column), RUNS, made, pore=pore(column, made), size_scale=size_scale)
    atomic_write_bytes(
        _made_from_file(column, made), (took.model_dump_json(indent=1) + "\n").encode()
    )
    return path


def _check_made_from(hashes: Mapping[str, str], inputs: Inputs, leg: str, made: Path) -> None:
    other = [stage for stage, found in hashes.items() if inputs.hashes.get(stage) != found]
    if other or not hashes:
        why = f"took another {listed(other)}" if other else "does not say which inputs it took"
        raise InvalidValueError(
            f"The leg {leg} {why}, so its results do not belong to the inputs in this folder. Run "
            "it again.",
            file=str(made / INPUTS_FILE),
        )


# --- HOLE ------------------------------------------------------------------------------------


class HoleRadius(_Strict):
    """HOLE's radius as a mean of the frames, and how it was made.

    Parameters
    ----------
    hashes
        The hash of each stage's artefact that gave the atoms, or the heights.
    program_sha256
        The digest of the program that ran.
    starts_nm
        The height that each frame's run started from.
    """

    commit: str
    hashes: dict[str, str]
    program_sha256: str
    starts_nm: tuple[float, ...]
    radius: Profile


def write_hole(executable: Path, made: Path, store: Store) -> HoleRadius:
    """Run HOLE on the frames as stage 1 aligned them, and write its mean radius."""
    import numpy as np

    inputs = _read_inputs(made)
    case = own_case(made / OWN_STRUCTURE)
    result = Session(store, write=False).run(case, upto="structure", progress=_progress)
    artefact = result.artefacts["structure"]
    if artefact.hash != inputs.hashes["structure"]:
        raise InvalidValueError(
            "The aligned frames are not those that the outline was drawn from. Run the leg "
            "inputs again.",
            file=str(made / INPUTS_FILE),
        )
    atoms = AlignedEnsemble.read(artefact.payload[ENSEMBLE_PAYLOAD])
    radii = resolve_radii(
        KERNEL_RADII["gaussian_vdw"],
        resname=atoms.resname,
        atom=atoms.name,
        chain=atoms.chain,
        resid=atoms.resid,
        icode=atoms.icode,
    )
    z_nm = np.asarray(inputs.probe.z_nm)
    start = inputs.probe.narrowest().z_nm
    mean, starts = mean_radius(atoms.positions_nm, radii.radii_nm, z_nm, start, executable)
    reached = np.isfinite(mean)
    found = HoleRadius(
        commit=str(environment_record()["commit"]),
        hashes={stage: inputs.hashes[stage] for stage in ("structure", "contour")},
        program_sha256=file_hash(executable),
        starts_nm=starts,
        radius=Profile(z_nm=z_nm[reached].tolist(), radius_nm=mean[reached].tolist()),
    )
    atomic_write_bytes(made / HOLE_FILE, (found.model_dump_json(indent=1) + "\n").encode())
    return found


# --- the record ------------------------------------------------------------------------------


class Solved(_Strict):
    """A column's result at one point."""

    outcome: Outcome
    reason: str | None = None
    elements: int | None = None
    values: dict[str, float] = Field(default_factory=dict)


class Beside(_Strict):
    """One point: each column beside the gated leg's, the published and the measured values.

    Parameters
    ----------
    columns
        The results on the program's own outline, by whose fixed charge they take.
    gated
        The same model's on the reference model's outline, with the paper's charge.
    """

    concentration_M: float
    bias_V: float
    columns: dict[Column, Solved]
    gated: dict[str, float]
    published: dict[str, float]
    measured: dict[str, float]


class Radii(_Strict):
    """The pore's radius at each height, by the outline, by our probe and by HOLE."""

    z_nm: tuple[float, ...]
    outline_nm: tuple[float, ...]
    probe_nm: tuple[float, ...]
    hole_nm: tuple[float | None, ...]

    @model_validator(mode="after")
    def _as_long(self) -> Radii:
        if {len(self.outline_nm), len(self.probe_nm), len(self.hole_nm)} != {len(self.z_nm)}:
            raise RuledValueError("Each radius must have one value at each height.")
        return self


class Record(_Strict):
    """The record of ClyA-AS on the program's own outline: results and radii alone.

    Parameters
    ----------
    commits
        The commit that each part was made on, and that of the gated leg's record. The record of
        2 January 2027 names none for HOLE, whose file did not hold it yet.
    hashes
        The content hash of each stage's artefact, from which the columns' inputs were exported.
    deviations
        Each switch that the outline's case sets away from the validated default.
    net_charge_e
        The fixed charge that the program makes from the frames.
    starts_nm
        The height that each frame's run of HOLE started from.
    """

    schema_id: Literal["nanopnp/own-outline/v0.11"] = Field(alias="schema")
    commits: dict[str, str]
    machine: dict[str, object]
    frames: int
    hashes: dict[str, str]
    deviations: dict[str, object]
    net_charge_e: float
    seconds: dict[Column, float]
    hole_sha256: str
    starts_nm: tuple[float, ...]
    narrowest: dict[Radius, LocatedLength]
    radii: Radii
    points: tuple[Beside, ...]


def beside(
    columns: Mapping[Column, Mapping[Key, Solved]], gated: Mapping[Key, Point], tables: Tables
) -> tuple[Beside, ...]:
    """Return each point of the two columns beside the other values that are known there.

    Raises
    ------
    InvalidValueError
        If a column lacks a point, or a solve failed otherwise than by a refusal.
    """
    found = []
    for key in (key for run in RUNS for key in run.solves()):
        at: dict[Column, Solved] = {}
        for column in COLUMNS:
            solved = columns[column].get(key)
            if solved is None or solved.outcome == "failed":
                why = "is missing" if solved is None else f"failed: {solved.reason}"
                raise InvalidValueError(
                    f"The {key.words()}, with the charge of the column {column}, {why}."
                )
            at[column] = solved
        found.append(
            Beside(
                concentration_M=key.concentration_M,
                bias_V=key.bias_V,
                columns=at,
                gated=gated[key].values,
                published={
                    **tables.flows["full"].get(key.at, {}),
                    **tables.averages.get(key.at, {}),
                },
                measured=dict(tables.measured.get(key.at, {})),
            )
        )
    return tuple(found)


def _column(shard: Shard) -> dict[Key, Solved]:
    points = [row.point() for row in shard.rows]
    return {
        point.key: Solved(
            outcome=point.outcome,
            reason=point.reason,
            elements=point.elements,
            values={name: significant(value, 8) for name, value in point.values.items()},
        )
        for point in points
    }


def _rounded(radius_nm: Iterable[float]) -> tuple[float, ...]:
    return tuple(round(float(value), 5) for value in radius_nm)


def make_record(made: Path) -> Record:
    """Return the record of what the legs left in a folder.

    Raises
    ------
    InvalidValueError
        If a column was not solved, or if a leg took other inputs than the folder holds.
    """
    inputs = _read_inputs(made)
    hole = HoleRadius.model_validate_json((made / HOLE_FILE).read_bytes())
    _check_made_from(hole.hashes, inputs, "hole", made)
    shards = read_shards(made, [_solves(column) for column in COLUMNS])
    lacking = [column for column in COLUMNS if _solves(column) not in shards]
    if lacking:
        raise InvalidValueError(f"The folder holds no solves of the column {listed(lacking)}.")
    for column in COLUMNS:
        path = _made_from_file(column, made)
        took = MadeFrom.model_validate_json(path.read_bytes()).hashes if path.is_file() else {}
        _check_made_from(took, inputs, f"solve of the column {column}", made)
    held = {column: shards[_solves(column)] for column in COLUMNS}
    gated = read_record(record_file(CLYA_AS))
    at = dict(zip(hole.radius.z_nm, hole.radius.radius_nm, strict=True))
    radius = {"outline": inputs.outline, "probe": inputs.probe, "hole": hole.radius}
    return Record(
        schema=RECORD_SCHEMA,
        commits={
            "inputs": inputs.commit,
            "hole": hole.commit,
            **{_solves(column): shard.commit for column, shard in held.items()},
            "gated": gated.commit,
        },
        machine=held["own"].machine,
        frames=len(hole.starts_nm),
        hashes=inputs.hashes,
        deviations=inputs.deviations,
        net_charge_e=significant(inputs.net_charge_e, 8),
        seconds={column: round(shard.seconds, 1) for column, shard in held.items()},
        hole_sha256=hole.program_sha256,
        starts_nm=_rounded(hole.starts_nm),
        narrowest={
            cast(Radius, name): LocatedLength(
                value_nm=round(found.value_nm, 5), z_nm=round(found.z_nm, 5)
            )
            for name, found in ((name, profile.narrowest()) for name, profile in radius.items())
        },
        radii=Radii(
            z_nm=_rounded(inputs.outline.z_nm),
            outline_nm=_rounded(inputs.outline.radius_nm),
            probe_nm=_rounded(inputs.probe.radius_nm),
            hole_nm=tuple(None if z not in at else round(at[z], 5) for z in inputs.outline.z_nm),
        ),
        points=beside(
            {column: _column(shard) for column, shard in held.items()},
            gated.points(),
            read_tables(CLYA_AS.folder),
        ),
    )


def set_beside(record: Record, gated: GatedRecord) -> Record:
    """Return the record with its columns beside another record of the gated leg."""
    keys = [key for run in RUNS for key in run.solves()]
    columns = {
        column: dict(zip(keys, (one.columns[column] for one in record.points), strict=True))
        for column in COLUMNS
    }
    points = beside(columns, gated.points(), read_tables(CLYA_AS.folder))
    commits = {**record.commits, "gated": gated.commit}
    return record.model_copy(update={"points": points, "commits": commits})


def text(record: Record) -> str:
    """Return the record's file, one point to a line."""
    head = record.model_dump_json(by_alias=True, exclude={"points"})
    points = ",\n".join(point.model_dump_json(exclude_none=True) for point in record.points)
    return f'{head[:-1]},"points":[\n{points}\n]}}\n'


def read_own_record(path: Path = RECORD_PATH) -> Record:
    """Read the committed record."""
    return Record.model_validate_json(path.read_bytes())


def markdown(record: Record) -> str:
    """Return each column's and the gated leg's difference to the paper as a Markdown table."""
    names = {"paper": "own outline, paper's charge", "own": "own outline, own charge"}
    lines = [
        f"| c (M) | bias | quantity | paper | gated leg | {names['paper']} | {names['own']} |",
        "|---|---|---|---|---|---|---|",
    ]
    for point in record.points:
        kept = [name for name in (*FLOWS, *AVERAGES, *POTENTIALS) if name in point.published]
        for name in kept:
            paper = point.published[name]
            ours = [point.gated, *(point.columns[column].values for column in COLUMNS)]
            shown = [
                "refused" if name not in values else _gap(name, values[name], paper)
                for values in ours
            ]
            lines.append(
                f"| {point.concentration_M:g} | {millivolts(point.bias_V)} | {name} | "
                f"{paper:.4g} | {' | '.join(shown)} |"
            )
    return "\n".join(lines) + "\n"


def _gap(name: str, ours: float, paper: float) -> str:
    if RULES[MARK_OF[name]].kind == "relative":
        return f"{100 * (ours / paper - 1):+.2f} %"
    return f"{ours - paper:+.3g}"


_LEGS: tuple[tuple[str, str, str], ...] = (
    ("reference outline, paper's charge", "o", "0.35"),
    ("own outline, paper's charge", "s", "C0"),
    ("own outline, own charge", "^", "C1"),
)


def figure(record: Record, path: Path) -> Path:
    """Draw each column's current and water flow beside the paper's, and the three radii."""
    try:
        from matplotlib import rc_context
        from matplotlib.figure import Figure
    except ImportError as error:  # pragma: no cover - the plot extra is installed in development
        raise MissingExtraError(
            "The figure needs Matplotlib: install the 'plot' extra.", name="matplotlib"
        ) from error

    points = [point for point in record.points if point.bias_V != 0.0]
    ticks = [f"{point.concentration_M:g} M\n{millivolts(point.bias_V)}" for point in points]
    with rc_context({"svg.hashsalt": RECORD_SCHEMA, "font.size": 8}):
        drawn = Figure(figsize=(10, 6.5), layout="constrained")
        grid = drawn.add_gridspec(2, 3)
        for row, (name, words) in enumerate((("current_A", "current"), ("eof_m3_s", "water flow"))):
            ax = drawn.add_subplot(grid[row, :2])
            for label, marker, colour in _LEGS:
                place = [one[0] for one in _LEGS].index(label)
                found = []
                for x, point in enumerate(points):
                    values = point.gated if not place else point.columns[COLUMNS[place - 1]].values
                    if name in values:
                        gap = 100 * (values[name] / point.published[name] - 1)
                        found.append((x + 0.15 * (place - 1), gap))
                ax.plot(*zip(*found, strict=True), marker, ms=4, color=colour, label=label)
            if name == "current_A":
                measured = [(x, point) for x, point in enumerate(points) if point.measured]
                for place, (x, point) in enumerate(measured):
                    ours, paper = point.measured["measured_A"], point.published[name]
                    ax.errorbar(
                        x + 0.3,
                        100 * (ours / paper - 1),
                        abs(100 * point.measured["sd_A"] / paper),
                        fmt="x",
                        ms=4,
                        lw=0.8,
                        color="C3",
                        label=None if place else "measured",
                    )
                drawn.legend(*ax.get_legend_handles_labels(), loc="outside upper center", ncols=4)
            ax.axhline(0.0, color="0.5", lw=0.6)
            ax.set_xticks(range(len(points)), ticks)
            ax.set_ylabel(f"{words} over the paper's, less one (%)")
        ax = drawn.add_subplot(grid[:, 2])
        radii = record.radii
        curves: tuple[tuple[str, tuple[float | None, ...], str], ...] = (
            ("the outline", radii.outline_nm, "-"),
            ("our probe", radii.probe_nm, "--"),
            ("HOLE", radii.hole_nm, ":"),
        )
        for label, radius, style in curves:
            kept = [(r, z) for r, z in zip(radius, radii.z_nm, strict=True) if r is not None]
            ax.plot(*zip(*kept, strict=True), style, lw=1.2, label=label)
        ax.set_xlabel("radius (nm)")
        ax.set_ylabel("height z (nm)")
        ax.legend()
        path.parent.mkdir(parents=True, exist_ok=True)
        drawn.savefig(path, metadata={"Date": None})
    return path


# --- the command ----------------------------------------------------------------------------


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog=f"python -m {_MODULE}")
    legs = parser.add_subparsers(dest="leg", required=True)
    for name, words in (
        ("structure", "check the fetched frames, and write them as one structure"),
        ("register", "register the frames' own charges to that structure"),
        ("inputs", "run stages 1 to 7, and export the outline and the charge"),
        ("hole", "run HOLE on the frames as stage 1 aligned them"),
        ("solve", "solve a column"),
        ("record", "write the record and its figure where they are committed"),
        ("gated", "set the committed record beside the gated leg's present one"),
    ):
        leg = legs.add_parser(name, help=words)
        if name != "gated":
            leg.add_argument("--made", type=Path, required=True, help="the folder of what is made")
        if name in ("structure", "register"):
            leg.add_argument("--archive", type=Path, required=True)
        if name in ("register", "inputs", "hole"):
            leg.add_argument("--store", type=Path, required=True)
        if name == "hole":
            leg.add_argument("--executable", type=Path, required=True)
        if name == "solve":
            leg.add_argument("--column", choices=COLUMNS, required=True)
            leg.add_argument("--size-scale", type=float, default=1.0)
    return parser


def _structure(archive: Path, made: Path) -> int:
    named = archive / STRUCTURE_FILE
    problems = missing(archive, "check")
    if not named.is_file():
        problems.append(f"{STRUCTURE_FILE} is not there.")
    if problems:
        sys.stdout.writelines(f"{words}\n" for words in problems)
        return 1
    made.mkdir(parents=True, exist_ok=True)
    frames = [archive / "frames" / name for name in FRAMES]
    sys.stdout.write(f"wrote {write_structure(frames, made / OWN_STRUCTURE)}\n")
    sys.stdout.writelines(f"{line}\n" for line in _order_lines(frames, named))
    return 0


def _inputs(made: Path, store: Path) -> None:
    found = write_inputs(made / OWN_STRUCTURE, made, Store(store))
    ours = found.outline.narrowest()
    sys.stdout.write(
        f"The outline is narrowest at z = {ours.z_nm:.3f} nm, {ours.value_nm:.4f} nm. Predicted: "
        f"{PREDICTED.value_nm:g} nm at {PREDICTED.z_nm:g} nm, within 0.001 nm.\n"
        f"The program's own charge is {found.net_charge_e:.4f} e.\n"
    )


def _hole(executable: Path, made: Path, store: Path) -> None:
    found = write_hole(executable, made, Store(store))
    theirs = found.radius.narrowest()
    counts = Counter(found.starts_nm)
    starts = [f"{count} from z = {start:.3f} nm" for start, count in counts.items()]
    sys.stdout.write(
        f"HOLE's mean radius is narrowest at z = {theirs.z_nm:.3f} nm, {theirs.value_nm:.4f} nm. "
        f"Frames started: {listed(starts)}.\n"
    )


def _write_record(record: Record) -> None:
    atomic_write_bytes(RECORD_PATH, text(record).encode())
    sys.stdout.write(markdown(record))
    sys.stdout.write(f"wrote {RECORD_PATH} and {figure(record, RECORD_PATH.with_suffix('.svg'))}\n")


def main(argv: Sequence[str] | None = None) -> int:
    """Run a leg of ClyA-AS on the program's own outline, and return its exit code."""
    args = _parser().parse_args(argv)
    try:
        if args.leg == "gated":
            _write_record(set_beside(read_own_record(), read_record(record_file(CLYA_AS))))
            return 0
        made: Path = args.made
        if args.leg == "structure":
            return _structure(args.archive, made)
        if args.leg == "register":
            frames = [args.archive / "frames" / name for name in FRAMES]
            words = _registered(frames, made / OWN_STRUCTURE, made, Store(args.store))
            sys.stdout.write(f"{words}\n")
        elif args.leg == "inputs":
            _inputs(made, args.store)
        elif args.leg == "hole":
            _hole(args.executable, made, args.store)
        elif args.leg == "record":
            _write_record(make_record(made))
        else:
            path = solve_column(args.column, made, size_scale=args.size_scale)
            sys.stdout.write(f"wrote {path}\n")
    except NanopnpError as error:
        logger.error("%s", error)
        return 1
    return 0


if __name__ == "__main__":  # pragma: no cover - the module is run as a script
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    sys.exit(main())
