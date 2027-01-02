"""ClyA-AS on the outline that the program draws from the paper's charge frames."""

from __future__ import annotations

import argparse
import logging
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Literal, NamedTuple, cast

import yaml
from pydantic import BaseModel, ConfigDict

from nanopnp.api.case import Case
from nanopnp.api.session import Session
from nanopnp.charge.fields import load_document
from nanopnp.charge.pqr import PQRFrame
from nanopnp.cli.export import export_artefact
from nanopnp.core.errors import InvalidValueError, NanopnpError, listed
from nanopnp.io.defaults import deviations
from nanopnp.io.store import Store, atomic_write_bytes
from nanopnp.structure.protonated import parent_residue
from nanopnp_dev.comparison.cases import CLYA_AS, Pore
from nanopnp_dev.comparison.sets import Run
from nanopnp_dev.comparison.solve import solve_runs
from nanopnp_dev.costs import environment_record
from nanopnp_dev.geometry import LocatedLength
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
    "RUNS",
    "Column",
    "Inputs",
    "Profile",
    "main",
    "misnamed",
    "own_case",
    "pore",
    "write_inputs",
    "write_structure",
]

logger = logging.getLogger("nanopnp_dev.own_outline")

Column = Literal["paper", "own"]

COLUMNS: tuple[Column, ...] = ("paper", "own")
"""Whose fixed charge a column takes: the paper's, as its charge file holds it, or the program's."""

_MODULE = "nanopnp_dev.own_outline"

OWN_STRUCTURE = "clya-as-frames-50-99.pdb"
PROFILE_FILE = "profile.yaml"
CHARGE_FILE = "charge.yaml"
INPUTS_FILE = "inputs.json"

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


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog=f"python -m {_MODULE}")
    legs = parser.add_subparsers(dest="leg", required=True)
    for name, words in (
        ("structure", "check the fetched frames, and write them as one structure"),
        ("register", "register the frames' own charges to that structure"),
        ("inputs", "run stages 1 to 7, and export the outline and the charge"),
        ("solve", "solve a column"),
    ):
        leg = legs.add_parser(name, help=words)
        leg.add_argument("--made", type=Path, required=True, help="the folder of what is made")
        if name in ("structure", "register"):
            leg.add_argument("--archive", type=Path, required=True)
        if name in ("register", "inputs"):
            leg.add_argument("--store", type=Path, required=True)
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


def main(argv: Sequence[str] | None = None) -> int:
    """Run a leg of ClyA-AS on the program's own outline, and return its exit code."""
    args = _parser().parse_args(argv)
    made: Path = args.made
    try:
        if args.leg == "structure":
            return _structure(args.archive, made)
        if args.leg == "register":
            frames = [args.archive / "frames" / name for name in FRAMES]
            words = _registered(frames, made / OWN_STRUCTURE, made, Store(args.store))
            sys.stdout.write(f"{words}\n")
        elif args.leg == "inputs":
            _inputs(made, args.store)
        else:
            path = solve_runs(
                _solves(args.column),
                RUNS,
                made,
                pore=pore(args.column, made),
                size_scale=args.size_scale,
            )
            sys.stdout.write(f"wrote {path}\n")
    except NanopnpError as error:
        logger.error("%s", error)
        return 1
    return 0


if __name__ == "__main__":  # pragma: no cover - the module is run as a script
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    sys.exit(main())
