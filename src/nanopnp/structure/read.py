"""Reading a structure and its ensemble into one MDAnalysis universe (IF-04, FR-03)."""

from __future__ import annotations

import logging
import math
import struct
import traceback
import warnings
import zlib
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal

import gemmi
import MDAnalysis as mda  # noqa: N813 - the alias the library documents
from MDAnalysis.coordinates.DCD import DCDReader
from MDAnalysis.coordinates.memory import MemoryReader
from MDAnalysis.exceptions import SelectionError

from nanopnp.core.errors import EXIT_GATE, NanopnpError
from nanopnp.io.resolved import parse_chain_groups

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

logger = logging.getLogger(__name__)

ANGSTROM_NM = 0.1

PS_NS = 1e-3

STRUCTURE_SUFFIXES: dict[str, Literal["pdb", "mmcif"]] = {
    ".pdb": "pdb",
    ".ent": "pdb",
    ".cif": "mmcif",
    ".mmcif": "mmcif",
}

TRAJECTORY_FORMATS: dict[str, str] = {
    ".dcd": "DCD",
    ".xtc": "XTC",
    ".trr": "TRR",
    ".nc": "NCDF",
    ".ncdf": "NCDF",
}

HISTIDINES: frozenset[str] = frozenset({"HSD", "HSE", "HSP", "HID", "HIE", "HIP"})

WRAP_BOUND_NM = 1.0

COVERAGE_FRACTION = 0.5


class StructureInputError(NanopnpError):
    """A structure, trajectory or frame selection was refused."""

    exit_code = EXIT_GATE


def structure_format(path: Path) -> Literal["pdb", "mmcif"]:
    """Return which reader a structure file takes, from its extension.

    Raises
    ------
    StructureInputError
        If the extension is not a structure format, optionally gzipped.
    """
    suffixes = [suffix.lower() for suffix in path.suffixes]
    if suffixes and suffixes[-1] == ".gz":
        suffixes = suffixes[:-1]
    found = STRUCTURE_SUFFIXES.get(suffixes[-1]) if suffixes else None
    if found is None:
        accepted = ", ".join(f"{suffix}[.gz]" for suffix in STRUCTURE_SUFFIXES)
        raise StructureInputError(
            f"structure.source.path {path.name!r} is not a structure file this stage reads. The "
            f"accepted extensions are {accepted}.",
            case_paths=("structure.source.path",),
            rule=("IF-04",),
        )
    return found


def trajectory_format(path: Path) -> str:
    """Return the MDAnalysis format a trajectory file is read as, from its extension."""
    found = TRAJECTORY_FORMATS.get(path.suffix.lower())
    if found is None:
        raise StructureInputError(
            f"structure.ensemble.trajectory {path.name!r} is not a trajectory this stage reads. "
            f"The accepted extensions are {', '.join(TRAJECTORY_FORMATS)}.",
            case_paths=("structure.ensemble.trajectory",),
            rule=("IF-04",),
        )
    return found


def _require_file(path: Path, key: str) -> None:
    if not path.is_file():
        raise StructureInputError(
            f"{key} {str(path)!r} does not exist or is not a file.", case_paths=(key,)
        )


@contextmanager
def opened_universe(source: Path, trajectory: Path | None = None) -> Iterator[mda.Universe]:
    """Hold :func:`load_universe`'s universe open, and close its file at the end.

    The current frame's coordinates stay readable afterwards; no other frame does.
    """
    universe = load_universe(source, trajectory)
    try:
        yield universe
    finally:
        universe.trajectory.close()


def load_universe(source: Path, trajectory: Path | None = None) -> mda.Universe:
    """Read a structure, and optionally a trajectory, into one universe.

    The universe holds its file open, which Windows then neither deletes nor replaces, and a
    reference cycle keeps it so until Python next collects garbage: :func:`opened_universe`
    closes it. No file that is refused stays open.

    Raises
    ------
    StructureInputError
        If a file is missing, unsupported or damaged, or the trajectory holds no frame or does
        not hold the structure's atoms.
    """
    _require_file(source, "structure.source.path")
    kind = structure_format(source)
    if trajectory is not None:
        _require_file(trajectory, "structure.ensemble.trajectory")
        chosen = trajectory_format(trajectory)
    with warnings.catch_warnings():
        # Defaulted-record warnings are noise; the ones that matter are re-checked in select.
        warnings.simplefilter("ignore")
        try:
            if kind == "mmcif":
                universe = _universe_from_mmcif(source)
            else:
                _check_pdb_models(source)
                universe = mda.Universe(str(source), topology_format="PDB", format="PDB")
        except (ValueError, OSError, IndexError, RuntimeError, EOFError, zlib.error) as error:
            # A reader that failed as it was made is held, its file open, by the traceback alone.
            traceback.clear_frames(error.__traceback__)
            raise _unreadable(source, error) from error
        if trajectory is not None:
            # The structure's own reader, which the trajectory's replaces.
            universe.trajectory.close()
            try:
                _load_trajectory(universe, trajectory, chosen)
            except ValueError as error:
                # MDAnalysis raises a bare ValueError on an atom-count mismatch; name both files.
                raise StructureInputError(
                    f"structure.ensemble.trajectory {trajectory.name!r} cannot be read against "
                    f"structure.source.path {source.name!r}, which holds {len(universe.atoms)} "
                    f"atoms: {error}",
                    case_paths=("structure.ensemble.trajectory", "structure.source.path"),
                ) from error
            except (OSError, TypeError) as error:
                # MDAnalysis raises a bare OSError for a file holding no frame, and SciPy a
                # TypeError for a file that is no NetCDF.
                raise _unreadable_trajectory(trajectory, str(error)) from error
    return universe


def _load_trajectory(universe: mda.Universe, path: Path, chosen: str) -> None:
    if chosen == "TRR":
        _check_trr_header(path)
    try:
        universe.load_new(str(path), format=chosen)
    except BaseException as error:
        # The universe already holds a reader refused for its atoms; the traceback alone holds one
        # that failed as it was made.
        universe.trajectory.close()
        traceback.clear_frames(error.__traceback__)
        raise


def _check_trr_header(path: Path) -> None:
    # MDAnalysis never closes a TRR file whose first header it cannot read, so that header is read
    # here first, and refused in MDAnalysis's own words.
    with path.open("rb") as handle:
        head = handle.read(92)
    wrong = ""
    if len(head) < 8:
        wrong = "integer"
    elif len(head) < 24 or struct.unpack_from(">2i", head, 4) != (13, 12):
        # The lengths of GROMACS's version text, with and without its end mark.
        wrong = "string"
    elif len(head) < 76:
        wrong = "integer"
    else:
        box, *_, positions, velocities, forces, atoms = struct.unpack_from(">9i", head, 32)
        # The bytes of one number, from the first block present: the box's 9, or 3 an atom.
        block = positions or velocities or forces
        size = int(box / 9) if box else int(block / (3 * atoms)) if atoms else 0
        if size not in (4, 8):
            wrong = "header"
        elif len(head) < 76 + 2 * size:
            wrong = "float" if size == 4 else "double"
    if wrong:
        raise _unreadable_trajectory(path, f"XDR read error = {wrong}")


def _unreadable_trajectory(path: Path, why: str) -> StructureInputError:
    return StructureInputError(
        f"structure.ensemble.trajectory {path.name!r} holds no frame or cannot be read: {why}",
        case_paths=("structure.ensemble.trajectory",),
    )


def _unreadable(path: Path, error: Exception) -> StructureInputError:
    # The readers' own errors seldom name a cause, so the likely ones are said first.
    refusal = _system_refusal(path) if isinstance(error, OSError) else None
    if refusal is not None:
        why = f"{refusal.strerror}."
    else:
        why = (
            "it is empty, cut short or damaged, or it does not hold exactly one structure. Check "
            "the file, or fetch it again."
        )
        if isinstance(error, ValueError) and not isinstance(error, UnicodeError):
            # The mmCIF reader names the line and what is wrong there, the PDB reader the bad value.
            why = f"{why} Its reader says: {str(error).replace(str(path), path.name)}"
    return StructureInputError(
        f"{path.name} does not read as a structure: {why}", case_paths=("structure.source.path",)
    )


def _system_refusal(path: Path) -> OSError | None:
    # The mmCIF reader gives every failure the C library's last error number, which an earlier,
    # unrelated call may have left, so the system is asked again for this file.
    try:
        with path.open("rb") as handle:
            while handle.read(1 << 20):
                pass
    except OSError as error:
        return error
    return None


def _check_pdb_models(path: Path) -> None:
    # MDAnalysis takes the names from model 1 and each later model's coordinates by position.
    first: list[str] = []
    counts: list[int] = []
    model, atom = 1, 0
    with mda.lib.util.openany(str(path), mode="rt") as handle:
        for line in handle:
            if line.startswith(("ATOM", "HETATM")):
                identity = line[12:27]
                if model == 1:
                    first.append(identity)
                elif first[atom : atom + 1] != [identity]:
                    raise StructureInputError(
                        f"In {path.name!r}, the atom {atom + 1} of model {model} is not the atom "
                        f"{atom + 1} of model 1. The models of an ensemble must hold the same "
                        "atoms in the same order."
                    )
                atom += 1
            elif line.startswith("ENDMDL"):
                counts.append(atom)
                model, atom = model + 1, 0
    if atom:
        # The file ends inside a model, or holds one structure and no model.
        counts.append(atom)
    for number, held in enumerate(counts, start=1):
        if held != len(first):
            raise StructureInputError(
                f"In {path.name!r}, the model {number} holds {held} atoms and the model 1 "
                f"holds {len(first)}. The models of an ensemble must hold the same atoms."
            )


def _universe_from_mmcif(path: Path) -> mda.Universe:
    import numpy as np

    block = gemmi.cif.read(str(path)).sole_block()
    if not block.find_values("_atom_site.type_symbol"):
        raise StructureInputError(
            f"{path.name!r} has no _atom_site.type_symbol column. Every selected atom must "
            "carry its element in the file.",
            rule=("§5.2",),
        )
    structure = gemmi.make_structure_from_block(block)
    if len(structure) == 0:
        raise StructureInputError(f"{path.name!r} holds no model.")

    def atoms_of(model: Any) -> list[tuple[Any, Any, Any]]:  # noqa: ANN401 - gemmi is untyped
        return [(chain, residue, atom) for chain in model for residue in chain for atom in residue]

    def identity(atoms: list[tuple[Any, Any, Any]]) -> list[tuple[str, str, str, str]]:
        return [
            (chain.name, str(residue.seqid), residue.name, atom.name)
            for chain, residue, atom in atoms
        ]

    first = atoms_of(structure[0])
    first_identity = identity(first)
    names, elements, altlocs, chains = [], [], [], []
    residues: list[tuple[str, int, str, str]] = []
    resindex: list[int] = []
    for chain, residue, atom in first:
        key = (chain.name, residue.seqid.num, residue.seqid.icode.strip(), residue.name)
        if not residues or residues[-1] != key:
            residues.append(key)
        resindex.append(len(residues) - 1)
        names.append(atom.name)
        elements.append("" if atom.element.name == "X" else atom.element.name)
        altlocs.append("" if atom.altloc == "\0" else atom.altloc)
        chains.append(chain.name)
    frames = []
    for index, model in enumerate(structure):
        atoms = first if index == 0 else atoms_of(model)
        if len(atoms) != len(first):
            raise StructureInputError(
                f"In {path.name!r}, the model {index + 1} holds {len(atoms)} atoms and the "
                f"model 1 holds {len(first)}. The models of an ensemble must hold the same "
                "atoms."
            )
        # Equal counts are not the same atoms: another chain order would mis-assign coordinates.
        found = first_identity if index == 0 else identity(atoms)
        if found != first_identity:
            mismatch = next(
                position
                for position, pair in enumerate(zip(found, first_identity, strict=True))
                if pair[0] != pair[1]
            )
            raise StructureInputError(
                f"In {path.name!r}, the atom {mismatch + 1} of model {index + 1} is not the atom "
                f"{mismatch + 1} of model 1. The models of an ensemble must hold the same atoms "
                "in the same order."
            )
        frames.append([[atom.pos.x, atom.pos.y, atom.pos.z] for _, _, atom in atoms])

    universe = mda.Universe.empty(
        len(first),
        n_residues=len(residues),
        n_segments=1,
        atom_resindex=np.asarray(resindex),
        residue_segindex=np.zeros(len(residues), dtype=int),
        trajectory=True,
    )
    universe.add_TopologyAttr("names", names)
    universe.add_TopologyAttr("elements", elements)
    universe.add_TopologyAttr("altLocs", altlocs)
    universe.add_TopologyAttr("chainIDs", chains)
    universe.add_TopologyAttr("resnames", [residue[3] for residue in residues])
    universe.add_TopologyAttr("resids", [residue[1] for residue in residues])
    universe.add_TopologyAttr("icodes", [residue[2] for residue in residues])
    universe.add_TopologyAttr("segids", [""])
    universe.load_new(np.asarray(frames, dtype=np.float32), format=MemoryReader)
    return universe


@dataclass(frozen=True)
class AtomTable:
    """The selected atoms, in file order."""

    element: np.ndarray
    name: np.ndarray
    resname: np.ndarray
    resid: np.ndarray
    icode: np.ndarray
    chain: np.ndarray

    def __len__(self) -> int:
        return len(self.name)


@dataclass(frozen=True)
class Selection:
    """The atoms stage 1 carries, and the C-alpha sets it fits on."""

    group: mda.AtomGroup
    atoms: AtomTable
    chain_key: str
    chains: tuple[str, ...]
    fit_index: np.ndarray
    common_index: np.ndarray
    groups: tuple[tuple[str, ...], ...] | None = None

    @property
    def units(self) -> tuple[str, ...]:
        """Each row of ``common_index`` named: a chain, or a group's chains joined by ``+``."""
        if self.groups is None:
            return self.chains
        return tuple("+".join(group) for group in self.groups)


def chain_keys(group: mda.AtomGroup) -> tuple[list[str], str]:
    """Return each atom's chain, by ``chainID`` or by ``segid`` where it is blank, and which."""
    chain_ids = [str(value).strip() for value in group.chainIDs]
    segids = [str(value).strip() for value in group.segids]
    blank = [not value for value in chain_ids]
    if not any(blank):
        return chain_ids, "chainID"
    if all(blank):
        return segids, "segid"
    keys = [
        segid if missing else chain
        for chain, segid, missing in zip(chain_ids, segids, blank, strict=True)
    ]
    return keys, "chainID, segid where blank"


def select(  # noqa: C901
    universe: mda.Universe, *, selection: str, chains: str, n: int, channel: bool = False
) -> Selection:
    """Select the pore's atoms and check the oligomeric state.

    Parameters
    ----------
    chains
        ``all``, a comma-separated list of chains, or of groups of chains joined by ``+``, each
        group one repeating unit of the ring.
    channel
        Whether the channel gives the axis: the chains are then taken whatever their number,
        coverage or residue names, and every C-alpha is one row of ``common_index``.

    Raises
    ------
    StructureInputError
        On a refused atom, chain or group count, chain coverage or residue-name disagreement.
    """
    import numpy as np

    try:
        group = universe.select_atoms(selection)
    except SelectionError as error:
        raise StructureInputError(
            f"structure.source.selection {selection!r} is not an MDAnalysis selection: {error}",
            case_paths=("structure.source.selection",),
        ) from error
    if len(group) == 0:
        raise StructureInputError(
            f"structure.source.selection {selection!r} selects no atom.",
            case_paths=("structure.source.selection",),
        )
    keys, chain_key = chain_keys(group)
    listed_groups = parse_chain_groups(chains)
    listed = None if listed_groups is None else tuple(c for group in listed_groups for c in group)
    grouped = (
        not channel and listed_groups is not None and any(len(group) > 1 for group in listed_groups)
    )
    present = tuple(dict.fromkeys(keys))
    if listed is not None:
        missing = [chain for chain in listed if chain not in present]
        if missing:
            raise StructureInputError(
                f"structure.source.chains lists {', '.join(missing)}, which the selection does "
                f"not contain. It holds the chains {', '.join(present)} by {chain_key}.",
                case_paths=("structure.source.chains",),
                rule=("FR-03",),
            )
        mask = np.isin(np.asarray(keys), np.asarray(listed))
        group = group[mask]
        keys = [key for key, kept in zip(keys, mask, strict=True) if kept]
        present = tuple(chain for chain in present if chain in listed)
    # Element and altloc refusals apply only to the chains kept (§5.2 NOTE on stage 1).
    if not hasattr(group, "elements"):
        raise StructureInputError(
            f"No atom of structure.source.selection {selection!r} carries an element in the "
            "file. Every selected atom must carry one, in the PDB element columns or the mmCIF "
            "type_symbol. A guessed element is how a C-alpha becomes calcium.",
            case_paths=("structure.source.selection",),
            rule=("§5.2",),
        )
    elements = [str(value).strip() for value in group.elements]
    for index, element in enumerate(elements):
        if not element:
            raise StructureInputError(
                f"The atom {_describe(group[index])} carries no element in the file. Every "
                "selected atom must carry one, in the PDB element columns or the mmCIF "
                "type_symbol. A guessed element is how a C-alpha becomes calcium.",
                rule=("§5.2",),
            )
    if hasattr(group, "altLocs"):
        for index, altloc in enumerate(group.altLocs):
            if str(altloc).strip():
                raise StructureInputError(
                    f"The atom {_describe(group[index])} has the alternate location "
                    f"{str(altloc)!r}. Choosing between alternate locations is structure "
                    "preparation, which the pipeline does not do. "
                    "Select one location, or prepare the file.",
                    rule=("§5.2",),
                )

    # A unit is one row of the permutation: a chain, or under groups the chains of one group in
    # the order listed, which names the position each chain holds in its unit.
    if grouped:
        assert listed_groups is not None
        units = listed_groups
        sizes = {len(group) for group in units}
        if len(sizes) > 1:
            raise StructureInputError(
                f"structure.source.chains {chains!r} has groups of unequal size. Each group is "
                "one repeating unit of the ring.",
                case_paths=("structure.source.chains",),
                rule=("FR-03",),
            )
        if len(units) != n:
            raise StructureInputError(
                f"C{n} expects {n} groups, and structure.source.chains lists {len(units)} "
                f"({', '.join('+'.join(group) for group in units)}). C{n} has {n} units. List the "
                "units of one assembly, or correct "
                "structure.symmetry.point_group.",
                case_paths=("structure.symmetry.point_group", "structure.source.chains"),
                rule=("FR-03",),
            )
    else:
        units = tuple((chain,) for chain in present)
        if not channel and len(present) != n:
            raise StructureInputError(
                f"C{n} expects {n} chains, and the selection holds {len(present)} "
                f"({', '.join(present)}) by {chain_key}. C{n} has {n} units. List the "
                "chains of one assembly in structure.source.chains, or correct "
                "structure.symmetry.point_group.",
                case_paths=("structure.symmetry.point_group", "structure.source.chains"),
                rule=("FR-03",),
            )

    key_array = np.asarray(keys)
    names = np.asarray([str(value) for value in group.names])
    element_array = np.asarray(elements)
    resnames = np.asarray([str(value) for value in group.resnames])
    resids = np.asarray(group.resids, dtype=np.int64)
    icodes = (
        np.asarray([str(value).strip() for value in group.icodes])
        if hasattr(group, "icodes")
        else np.full(len(group), "")
    )
    is_ca = (names == "CA") & (element_array == "C")

    per_chain: dict[str, dict[tuple[int, str], int]] = {}
    residue_names: dict[str, dict[tuple[int, str], str]] = {}
    for index in range(len(group)):
        chain = str(key_array[index])
        residue = (int(resids[index]), str(icodes[index]))
        name = str(resnames[index])
        residue_names.setdefault(chain, {})[residue] = "HIS" if name in HISTIDINES else name
        if is_ca[index]:
            seen = per_chain.setdefault(chain, {})
            if residue in seen:
                raise StructureInputError(
                    f"The chain {chain} carries two C-alpha at residue {residue[0]}{residue[1]}, "
                    f"the atoms {seen[residue] + 1} and {index + 1} of the selection. One "
                    "replaces the other in silence."
                )
            seen[residue] = index

    rows: list[list[int]] = [[] for _ in units]
    if channel:
        rows = [[int(index) for index in np.flatnonzero(is_ca)]]
    for position in range(0 if channel else len(units[0])):
        members = [unit[position] for unit in units]
        where = f" at position {position + 1} of its group" if grouped else ""
        counts = {chain: len(per_chain.get(chain, {})) for chain in members}
        most = max(counts.values())
        for chain in members:
            if counts[chain] < COVERAGE_FRACTION * most:
                raise StructureInputError(
                    f"The chain {chain} carries {counts[chain]} C-alpha, under half the {most} "
                    f"of the most complete chain{where}. A truncated chain biases the axis and "
                    "the density.",
                    rule=("FR-03", "§5.2"),
                )
        reference = members[0]
        for chain in members[1:]:
            for residue, name in residue_names[chain].items():
                expected = residue_names[reference].get(residue)
                if expected is not None and expected != name:
                    raise StructureInputError(
                        f"The chain {chain} has {name} at residue {residue[0]}{residue[1]} where "
                        f"chain {reference} has {expected}{where}. The chains of a C{n} assembly "
                        "agree in residue name wherever they share a residue number.",
                        rule=("FR-03",),
                    )
        shared = sorted(set.intersection(*(set(per_chain.get(chain, {})) for chain in members)))
        for row, chain in zip(rows, members, strict=True):
            row.extend(per_chain[chain][residue] for residue in shared)

    if len(rows[0]) < 3:
        raise StructureInputError(
            f"The {n} {'groups' if grouped else 'chains'} share {len(rows[0])} C-alpha, and a "
            "superposition needs at least 3."
        )
    common_index = np.asarray(rows, dtype=np.int64)
    table = AtomTable(
        element=element_array,
        name=names,
        resname=resnames,
        resid=resids,
        icode=icodes,
        chain=key_array,
    )
    return Selection(
        group=group,
        atoms=table,
        chain_key=chain_key,
        chains=present,
        fit_index=np.flatnonzero(is_ca),
        common_index=common_index,
        groups=units if grouped else None,
    )


def _describe(atom: Any) -> str:  # noqa: ANN401 - an MDAnalysis Atom, which is untyped
    chain = str(getattr(atom, "chainID", "")).strip() or str(getattr(atom, "segid", "")).strip()
    return (
        f"{int(atom.index) + 1} ({atom.name} {atom.resname} {int(atom.resid)}"
        f"{', chain ' + chain if chain else ''})"
    )


@dataclass(frozen=True)
class FrameWindow:
    """The frames of the ensemble, as selected and as their file records them."""

    indices: tuple[int, ...]
    times_ns: tuple[float, ...]
    interval_ns: float
    available: int

    def summary(self) -> dict[str, Any]:
        """Return the window as plain data."""
        return {
            "indices": list(self.indices),
            "times_ns": list(self.times_ns),
            "interval_ns": self.interval_ns,
            "available": self.available,
        }


def select_frames(
    times_ns: Sequence[float],
    interval_ns: float,
    *,
    last_ns: float | None = None,
    count: int | None = None,
) -> FrameWindow:
    """Choose the ensemble's frames by ``last_ns`` and ``count``.

    Raises
    ------
    StructureInputError
        If ``last_ns`` exceeds the recorded span, or ``count`` exceeds the window.
    """
    available = len(times_ns)
    window = list(range(available))
    if last_ns is not None:
        span = times_ns[-1] - times_ns[0]
        if not last_ns <= span + interval_ns:
            raise StructureInputError(
                f"structure.ensemble.frames.last_ns is {last_ns:g} ns, but the file records "
                f"{available} frames spanning {span:.6g} ns at an interval of {interval_ns:.6g} "
                "ns. A file written without a timestep reads as 1 ps or 0 ps per frame. The "
                "window is then the whole trajectory, in silence. "
                "Write the timestep into the file, or set last_ns within its span.",
                case_paths=("structure.ensemble.frames.last_ns",),
                rule=("§5.2",),
            )
        start = times_ns[-1] - last_ns
        # Slack for float32 dt accumulated as frame * dt (a DCD stores it so); a thousandth of
        # an interval never admits a neighbouring frame and covers ~1.6e4 frames of drift.
        slack = 1e-9 * max(1.0, abs(times_ns[-1])) + 1e-3 * interval_ns
        window = [index for index in window if times_ns[index] >= start - slack]
    if count is not None:
        if count > len(window):
            raise StructureInputError(
                f"structure.ensemble.frames.count is {count}, and the window holds "
                f"{len(window)} frames.",
                case_paths=("structure.ensemble.frames.count",),
                rule=("§5.2",),
            )
        stride = len(window) // count
        last = len(window) - 1
        window = [window[last - stride * (count - 1 - k)] for k in range(count)]
    return FrameWindow(
        indices=tuple(window),
        times_ns=tuple(float(times_ns[index]) for index in window),
        interval_ns=interval_ns,
        available=available,
    )


def _dcd_header_times(trajectory: DCDReader) -> tuple[float, ...] | None:
    # A DCD header fixes every frame's time, which the reader sets as this expression. It is read
    # from a private attribute, so a reader that no longer has it is decoded frame by frame.
    try:
        header = trajectory._file.header
        offset = header["istart"] / header["nsavc"]
    except (AttributeError, KeyError, TypeError, ZeroDivisionError):
        return None
    return tuple(
        float((frame + offset) * trajectory.dt) * PS_NS for frame in range(len(trajectory))
    )


def frame_times(universe: mda.Universe) -> tuple[tuple[float, ...], float]:
    """Return every frame's recorded time and the reader's interval, in nanoseconds."""
    trajectory = universe.trajectory
    with warnings.catch_warnings():
        # The "no dt information" warning repeats what the recorded interval already says.
        warnings.simplefilter("ignore")
        times = _dcd_header_times(trajectory) if isinstance(trajectory, DCDReader) else None
        if times is None:
            times = tuple(float(step.time) * PS_NS for step in trajectory)
        interval = float(trajectory.dt) * PS_NS
    return times, (0.0 if math.isnan(interval) else interval)


def positions_nm(group: mda.AtomGroup, indices: Sequence[int]) -> np.ndarray:
    """Return ``(frames, atoms, 3)`` positions of ``group`` at ``indices``, in nm."""
    import numpy as np

    trajectory = group.universe.trajectory
    # Filled in place: a list of frames plus its stack held the ensemble twice.
    positions = np.empty((len(indices), len(group), 3), dtype=np.float64)
    with warnings.catch_warnings():
        # Re-reading a PDB frame repeats reader notices that do not bear on the coordinates.
        warnings.simplefilter("ignore")
        for frame, index in enumerate(indices):
            trajectory[index]
            # Widened to float64 before scaling.
            positions[frame] = group.positions
            positions[frame] *= ANGSTROM_NM
    return positions


def check_chains_whole(selection: Selection, positions: np.ndarray, frames: Sequence[int]) -> None:
    """Refuse a chain split across the periodic box in any of the frames.

    Raises
    ------
    StructureInputError
        If two C-alpha of one chain at consecutive residue numbers, neither with an insertion
        code and none inserted between them, lie further apart than ``WRAP_BOUND_NM`` in a frame.
    """
    import numpy as np

    table = selection.atoms
    carbons = selection.fit_index
    by_residue = {
        (str(table.chain[index]), int(table.resid[index])): position
        for position, index in enumerate(carbons)
        if not str(table.icode[index])
    }
    # Residues 52A to 52F lie between 52 and 53 in the chain, so that pair is not bonded.
    inserted = {
        (str(table.chain[index]), int(table.resid[index]))
        for index in carbons
        if str(table.icode[index])
    }
    pairs = [
        (key, (key[0], key[1] + 1))
        for key in by_residue
        if (key[0], key[1] + 1) in by_residue and key not in inserted
    ]
    if not pairs:
        return
    first = np.asarray([carbons[by_residue[a]] for a, _ in pairs])
    second = np.asarray([carbons[by_residue[b]] for _, b in pairs])
    gaps = np.linalg.norm(positions[:, first] - positions[:, second], axis=2)
    if not np.all(gaps <= WRAP_BOUND_NM):
        frame, pair = np.argwhere(~(gaps <= WRAP_BOUND_NM))[0]
        (chain, residue), _ = pairs[int(pair)]
        raise StructureInputError(
            f"The chain {chain} is split across the periodic box in frame {frames[int(frame)]}: "
            f"the C-alpha of residues {residue} and {residue + 1} lie {gaps[frame, pair]:.3f} nm "
            "apart. A peptide bond is 0.38 nm, and a wrapped pair is a box length. Make the "
            "molecule whole before reading it.",
            rule=("§5.2",),
        )
