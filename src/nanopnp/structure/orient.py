"""Structure preparation: the pore axis onto z, the named end *cis*, a centroid placed (FR-37)."""

from __future__ import annotations

import hashlib
import json
import logging
import math
import os
import warnings
from collections.abc import Mapping
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path
from types import ModuleType
from typing import TYPE_CHECKING, Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from nanopnp.core.errors import ComputedValueError, InvalidValueError, worded
from nanopnp.core.stages import MissingExtraError
from nanopnp.io.resolved import parse_chain_groups, parse_chains
from nanopnp.structure import cavity
from nanopnp.structure.axis import ORIENTATION_LIMIT_DEG, SymmetryGateError
from nanopnp.structure.ensemble import chain_characters

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

__all__ = [
    "DEGENERACY",
    "MEMBRANE_OFF_NM",
    "OFF_AXIS_WARNING_NM",
    "Placement",
    "PoreAtoms",
    "PreparationRecord",
    "SourceFile",
    "angles_of_axis",
    "axis_of_angles",
    "chain_group",
    "orient_pore",
    "placement",
    "prepared_pore",
    "protein_chains",
    "read_pore",
    "renamed_chains",
]

logger = logging.getLogger(__name__)

DEGENERACY = 0.25
"""The largest ratio of the closest eigenvalue gap to the spread for which an axis is distinct."""

END_FRACTION = 0.2
"""The fraction of the C-alpha heights at each end whose mean radius tells the wider end."""

OFF_AXIS_WARNING_NM = 0.1
"""The registration centroid's distance from the axis, in nm, above which a warning is logged."""

MEMBRANE_OFF_NM = 0.01
"""How far the registration centroid may lie from the membrane's centre, in nm, before a warning."""

LEVEL_AXIS = 1e-3
"""The z of a unit axis below which it lies level, and crosses no plane of one height."""

_ANGSTROM_PER_NM = 10.0


class SourceFile(BaseModel):
    """The structure file a preparation read."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    name: str = Field(description="The file's name, without its directory.")
    sha256: str = Field(description="The SHA-256 of the file's bytes, as read, gzip included.")


class PreparationRecord(BaseModel):
    """What ``orient_pore`` chose and found, written beside the file it wrote."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    source: SourceFile
    chains: str
    cis_end: Literal["wider", "narrower"]
    registration_residues: tuple[int, int] | None
    centroid_z_nm: float = Field(
        description="The height of the registration centroid in the prepared file, in nm."
    )
    height: Literal["typed", "file"] = Field(
        default="typed",
        description="Where that height comes from: it was given, or the source file's own height "
        "was kept.",
    )
    axis: tuple[float, float, float] = Field(
        description="The unit axis used, in the source file's frame, signed to point to cis."
    )
    tilt_deg: float = Field(
        description="The angle in degrees, 0 to 90, between the axis line and the file's z, "
        "before the structure is oriented."
    )
    method: Literal["covariance", "channel", "typed"] = Field(
        description="How the axis was found: the C-alpha covariance, the channel's cavity, or "
        "the axis the caller gave."
    )
    off_axis_nm: float = Field(
        description="How far the registration centroid lies from the axis line used, in nm; the "
        "pore axis sits that far from r = 0 once the structure is placed."
    )
    warnings: tuple[str, ...] = Field(
        default=(),
        description="What the preparation went on despite: the channel's straightness where "
        "over its limit, and a triangulation of joggled input; empty when nothing was.",
    )
    chain_names: dict[str, str] = Field(
        default_factory=dict,
        description="The source file's name of each chain, by the one character that names it in "
        "the prepared file, a chain that was not kept included; empty where the source's names "
        "stand.",
    )

    def off_membrane_nm(self, centre_z_nm: float) -> float | None:
        """Return how far the registration centroid lies above the membrane's centre, in nm.

        None where the record names no registration residues, where the height is the source
        file's, which those residues did not set, or where the offset is within
        ``MEMBRANE_OFF_NM``.
        """
        if self.registration_residues is None or self.height == "file":
            return None
        off = self.centroid_z_nm - centre_z_nm
        return None if abs(off) <= MEMBRANE_OFF_NM else off


def renamed_chains(chains: str, names: Mapping[str, str]) -> str:
    """Return ``source.chains`` with each chain that ``names`` holds called by its value there.

    The groups stay as they are, and so does a chain that ``names`` lacks; ``all`` stays ``all``.
    """
    groups = parse_chain_groups(chains)
    if groups is None or not names:
        return chains
    return ",".join("+".join(names.get(chain, chain) for chain in group) for group in groups)


def axis_of_angles(tilt_deg: float, azimuth_deg: float) -> tuple[float, float, float]:
    """Return the unit axis tilted ``tilt_deg`` from z, its projection ``azimuth_deg`` from x."""
    tilt, azimuth = math.radians(tilt_deg), math.radians(azimuth_deg)
    return (
        math.sin(tilt) * math.cos(azimuth),
        math.sin(tilt) * math.sin(azimuth),
        math.cos(tilt),
    )


def angles_of_axis(axis: tuple[float, float, float]) -> tuple[float, float]:
    """Return the tilt, 0 to 90 degrees, and the azimuth of the line along ``axis``.

    The line is taken along whichever sense has ``z >= 0``, so the tilt is that of
    ``PreparationRecord.tilt_deg``; an axis along z has azimuth 0.
    """
    x, y, z = axis
    if z < 0:
        x, y, z = -x, -y, -z
    tilt = math.degrees(math.acos(max(-1.0, min(1.0, z / math.sqrt(x * x + y * y + z * z)))))
    # A flipped (0, 0, -1) holds -0.0 twice, and atan2(-0.0, -0.0) is -pi.
    azimuth = 0.0 if x == 0 and y == 0 else math.degrees(math.atan2(y, x))
    return tilt, azimuth


def _covariance(calpha: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    import numpy as np

    values, vectors = np.linalg.eigh(np.cov(calpha.T))
    return np.asarray(values), np.asarray(vectors)


def _distinct_axis(values: np.ndarray, vectors: np.ndarray) -> np.ndarray | None:
    import numpy as np

    # A ring of n >= 3 like chains leaves the covariance unchanged under the 2 pi / n turn,
    # so two eigenvalues are equal and the axis is the eigenvector of the third.
    low, high = values[1] - values[0], values[2] - values[1]
    spread = values[2] - values[0]
    if spread <= 0.0 or min(low, high) / spread > DEGENERACY:
        return None
    axis = vectors[:, 2] if low < high else vectors[:, 0]
    return np.asarray(axis)


def _channel_line(
    heavy: np.ndarray, vectors: np.ndarray, values: np.ndarray
) -> tuple[np.ndarray, np.ndarray, tuple[str, ...]]:
    # The channel's line, in the file's ångströms, from the start whose planes' centres lie
    # straightest among those that converge and cover the structure, with its warnings: the
    # straightness where even that start is over the limit, and a joggled triangulation. The
    # orientation gate does not apply, since the file is not oriented yet.
    import numpy as np

    atoms_nm = heavy / _ANGSTROM_PER_NM
    start = atoms_nm.mean(axis=0)
    best: cavity.ChannelRecord | None = None
    tried = []
    for index in range(3):
        try:
            record = cavity.channel_axis(
                atoms_nm, start_axis=vectors[:, index], start_point_nm=start
            )
        except SymmetryGateError as error:
            tried.append(f"start {index}: {error}")
            continue
        passes = record.converged and record.coverage >= cavity.COVERAGE_FRACTION
        tried.append(
            f"start {index}: converged {record.converged}, coverage {record.coverage:.2f}, "
            f"straightness {record.straightness_nm:.3f} nm"
        )
        if passes and (best is None or record.straightness_nm < best.straightness_nm):
            best = record
    if best is None:
        raise ComputedValueError(
            "The C-alpha covariance has the eigenvalues "
            f"{worded(np.round(values / 100.0, 3).tolist())} nm², and none stands apart from the "
            "other two. The channel's axis found from each of the three covariance axes fails the "
            f"convergence or the coverage gate ({', '.join(tried)}). Give the axis."
        )
    return (
        np.asarray(best.axis),
        np.asarray(best.centroid_nm) * _ANGSTROM_PER_NM,
        tuple(
            note
            for note in (cavity.straightness_warning(best), cavity.joggle_warning(best))
            if note is not None
        ),
    )


def _signed(calpha: np.ndarray, axis: np.ndarray, cis_end: str) -> np.ndarray:
    import numpy as np

    centred = calpha - calpha.mean(axis=0)
    height = centred @ axis
    radius = np.linalg.norm(centred - np.outer(height, axis), axis=1)
    top = float(radius[height > np.quantile(height, 1.0 - END_FRACTION)].mean())
    bottom = float(radius[height < np.quantile(height, END_FRACTION)].mean())
    logger.info(
        "mean C-alpha radius %.2f nm at +axis, %.2f nm at -axis",
        top / _ANGSTROM_PER_NM,
        bottom / _ANGSTROM_PER_NM,
    )
    top_is_cis = (top > bottom) == (cis_end == "wider")
    return axis if top_is_cis else -axis


def _onto_z(axis: np.ndarray) -> np.ndarray:
    # Rodrigues' formula; a vector already on -z turns by pi about x.
    import numpy as np

    z = np.array([0.0, 0.0, 1.0])
    cross = np.cross(axis, z)
    sine, cosine = float(np.linalg.norm(cross)), float(axis @ z)
    if sine < 1e-12:
        return np.eye(3) if cosine > 0 else np.diag([1.0, -1.0, -1.0])
    k = cross / sine
    skew = np.array([[0.0, -k[2], k[1]], [k[2], 0.0, -k[0]], [-k[1], k[0], 0.0]])
    return np.asarray(np.eye(3) + sine * skew + (1.0 - cosine) * (skew @ skew))


@dataclass(frozen=True)
class PoreAtoms:
    """The kept protein of a structure file, read once for a preparation and its placement.

    Positions are in ångströms in the file's frame, as float64 copies of the file's float32;
    ``group`` is the MDAnalysis group they were read from. ``chain_ids`` holds the character of
    each atom's chain in a prepared file, and ``chain_names`` is the
    :class:`PreparationRecord`'s.
    """

    source: Path
    chains: str
    chain_key: str
    positions_a: np.ndarray
    calpha_a: np.ndarray
    calpha_resids: np.ndarray
    group: Any
    chain_ids: tuple[str, ...]
    chain_names: Mapping[str, str]

    @cached_property
    def heavy_a(self) -> np.ndarray:
        """Return the non-hydrogen positions, in Å, read from the file's elements on first use.

        Raises
        ------
        MDAnalysis.exceptions.NoDataError
            If the file records no element of its atoms.
        """
        import numpy as np

        # Read only where the channel's axis is sought, so that a file with no element column
        # still prepares with a typed or a covariance axis.
        elements = np.char.upper(np.asarray(self.group.elements, dtype=str))
        heavy = self.positions_a[~np.isin(elements, sorted(cavity.HYDROGENS))]
        heavy.setflags(write=False)
        return np.asarray(heavy)


@dataclass(frozen=True)
class Placement:
    """Where a preparation puts a structure: ``x @ rotation.T + shift_a``, in ångströms.

    The remaining fields are those of the :class:`PreparationRecord` the preparation writes,
    which :meth:`record` completes with the source file.
    """

    rotation: np.ndarray
    shift_a: np.ndarray
    chains: str
    cis_end: Literal["wider", "narrower"]
    registration_residues: tuple[int, int] | None
    centroid_z_nm: float
    axis: tuple[float, float, float]
    tilt_deg: float
    method: Literal["covariance", "channel", "typed"]
    off_axis_nm: float
    warnings: tuple[str, ...]
    chain_names: Mapping[str, str]
    height: Literal["typed", "file"]

    @property
    def upright(self) -> bool:
        """Whether the file already stands as stage 1 asks: its axis within the limit of z."""
        return self.tilt_deg <= ORIENTATION_LIMIT_DEG

    def record(self, source: SourceFile) -> PreparationRecord:
        """Return the record a preparation of ``source`` writes for this placement."""
        return PreparationRecord(
            source=source,
            chains=self.chains,
            cis_end=self.cis_end,
            registration_residues=self.registration_residues,
            centroid_z_nm=self.centroid_z_nm,
            height=self.height,
            axis=self.axis,
            tilt_deg=self.tilt_deg,
            method=self.method,
            off_axis_nm=self.off_axis_nm,
            warnings=self.warnings,
            chain_names=dict(self.chain_names),
        )


def _structure_reader(caller: str) -> ModuleType:
    try:
        import MDAnalysis  # noqa: F401 - imported for its error only

        from nanopnp.structure import read
    except ImportError as error:
        missing = error.name or "MDAnalysis"
        raise MissingExtraError(
            f"{caller} reads a structure with MDAnalysis and needs the 'structure' extra. "
            f"Importing {missing!r} failed. Install the extras with `uv sync --all-extras`.",
            name=missing,
        ) from error
    return read


def _checked_choices(cis_end: str, axis: tuple[float, float, float] | None) -> np.ndarray | None:
    # The end's word and the typed axis, unit length, checked before any file is read.
    import numpy as np

    if cis_end not in ("wider", "narrower"):
        raise InvalidValueError(f"cis_end is {cis_end!r}. Set it to 'wider' or 'narrower'.")
    if axis is None:
        return None
    typed = np.asarray(axis, dtype=np.float64)
    length = float(np.linalg.norm(typed)) if typed.shape == (3,) else float("nan")
    if not 0.0 < length < float("inf"):
        raise InvalidValueError(
            f"The axis is {worded(axis)}. Give three finite numbers, not all zero."
        )
    return np.asarray(typed / length)


def _checked_height(centroid_z_nm: float | None, keep_height: bool) -> None:
    if keep_height and centroid_z_nm is not None:
        raise InvalidValueError(
            f"The height of the file is to be kept, and the centroid's height is given as "
            f"{centroid_z_nm:g} nm too. Give one of the two."
        )


def read_pore(source: str | Path, chains: str = "all") -> PoreAtoms:
    """Read the protein a preparation keeps of a structure file: the chains named, or all.

    Raises
    ------
    MissingExtraError
        MDAnalysis is not installed; the message names the ``structure`` extra.
    InvalidValueError
        A chain is not in the file, or the chains kept hold fewer than 3 C-alpha.
    EnsembleFormatError
        A chain kept has a name longer than one character, and the file holds more protein
        chains than a PDB file has characters for.
    """
    read = _structure_reader("read_pore")
    import numpy as np

    path = Path(source)
    # The first model alone is read, whose coordinates outlast the file's reader.
    with read.opened_universe(path) as universe:
        protein = universe.select_atoms("protein")
    keys, chain_key = read.chain_keys(protein)
    present = tuple(dict.fromkeys(keys))
    listed = parse_chains(chains)
    if listed is not None:
        missing_chains = [chain for chain in listed if chain not in present]
        if missing_chains:
            raise InvalidValueError(
                f"The chains {', '.join(missing_chains)} are not in {path.name}. Its "
                f"protein holds the chains {', '.join(present)} by {chain_key}."
            )
        chosen = np.isin(np.asarray(keys), np.asarray(listed))
        protein = protein[chosen]
        keys = [key for key, kept in zip(keys, chosen, strict=True) if kept]
    calpha_atoms = protein.select_atoms("name CA")
    if len(calpha_atoms) < 3:
        raise InvalidValueError(
            f"The chains kept hold {len(calpha_atoms)} C-alpha atoms. An axis needs at least 3."
        )
    arrays = (
        protein.positions.astype(np.float64),
        calpha_atoms.positions.astype(np.float64),
        np.asarray(calpha_atoms.resids, dtype=np.int64),
    )
    for array in arrays:
        array.setflags(write=False)
    # A PDB file's chain column holds one character, so longer names, as the copies in a
    # biological assembly have, are each given one. Every chain of the file is named, so that a
    # chain left out can still be told by its character.
    stand = all(len(key) == 1 for key in set(keys))
    characters = {key: key for key in present} if stand else chain_characters(present)
    return PoreAtoms(
        path,
        chains,
        chain_key,
        *arrays,
        group=protein,
        chain_ids=tuple(characters[key] for key in keys),
        chain_names={} if stand else {characters[key]: key for key in present},
    )


def placement(
    atoms: PoreAtoms,
    *,
    cis_end: Literal["wider", "narrower"],
    registration_residues: tuple[int, int] | None = None,
    centroid_z_nm: float | None = None,
    keep_height: bool = False,
    axis: tuple[float, float, float] | None = None,
) -> Placement:
    """Return where a preparation puts ``atoms``: the axis, the turn onto z and the shift.

    Nothing is written. The choices are ``orient_pore``'s, which writes the atoms so placed. The
    result's ``centroid_z_nm`` is the height that the choices give, kept or typed.

    Raises
    ------
    InvalidValueError
        ``cis_end`` is neither of its two words, the axis is a zero vector, no kept C-alpha
        lies in the registration residues, a height is given beside ``keep_height``, or the
        height is kept and the axis lies level in the file.
    ComputedValueError
        No axis can be estimated: none of the three covariance axes gives a channel that
        converges and covers the structure.
    """
    import numpy as np

    typed = _checked_choices(cis_end, axis)
    _checked_height(centroid_z_nm, keep_height)
    calpha = atoms.calpha_a
    method: Literal["covariance", "channel", "typed"]
    point = calpha.mean(axis=0)
    notes: list[str] = []
    if typed is not None:
        found, method = typed, "typed"
    else:
        values, vectors = _covariance(calpha)
        distinct = _distinct_axis(values, vectors)
        if distinct is not None:
            found, method = distinct, "covariance"
        else:
            found, point, warned = _channel_line(atoms.heavy_a, vectors, values)
            method = "channel"
            for note in warned:
                logger.warning("%s", note)
                notes.append(note)
    axis_used = _signed(calpha, found, cis_end)
    tilt = float(np.degrees(np.arccos(min(1.0, abs(float(axis_used[2]))))))
    logger.info(
        "pore axis %s by %s, %.2f° from the file's z", np.round(axis_used, 4).tolist(), method, tilt
    )

    anchor = calpha
    if registration_residues is not None:
        first, last = registration_residues
        anchor = calpha[(atoms.calpha_resids >= first) & (atoms.calpha_resids <= last)]
        if len(anchor) == 0:
            raise InvalidValueError(f"No kept C-alpha lies in the residues {first} to {last}.")
    centroid = anchor.mean(axis=0)
    offset = centroid - point
    off_axis = float(np.linalg.norm(offset - (offset @ axis_used) * axis_used)) / _ANGSTROM_PER_NM
    if off_axis > OFF_AXIS_WARNING_NM:
        logger.warning(
            "The registration centroid is %.2f nm off the pore axis, so the pore axis sits "
            "that far from r = 0. A chain perhaps lacks some of the registration residues.",
            off_axis,
        )
    if keep_height:
        # The axis, through the kept C-alphas' centroid c, crosses the file's plane z = 0 at
        # X = c - (c_z / a_z) a. That point is put at z' = a.x' = 0, whichever end is cis.
        level = calpha.mean(axis=0)
        if abs(float(axis_used[2])) < LEVEL_AXIS:
            raise InvalidValueError(
                "The pore axis lies at right angles to the file's z, so the file gives it no "
                "height to keep. Give the centroid's height."
            )
        crossing = level - (level[2] / axis_used[2]) * axis_used
        height_nm = float((centroid - crossing) @ axis_used) / _ANGSTROM_PER_NM
    else:
        height_nm = centroid_z_nm or 0.0
    rotation = _onto_z(axis_used)
    target = np.array([0.0, 0.0, height_nm * _ANGSTROM_PER_NM])
    return Placement(
        rotation=rotation,
        shift_a=target - rotation @ centroid,
        chains=atoms.chains,
        cis_end=cis_end,
        registration_residues=registration_residues,
        centroid_z_nm=height_nm,
        height="file" if keep_height else "typed",
        axis=(float(axis_used[0]), float(axis_used[1]), float(axis_used[2])),
        tilt_deg=tilt,
        method=method,
        off_axis_nm=off_axis,
        warnings=tuple(notes),
        chain_names=atoms.chain_names,
    )


def orient_pore(
    source: str | Path,
    *,
    chains: str = "all",
    cis_end: Literal["wider", "narrower"],
    registration_residues: tuple[int, int] | None = None,
    centroid_z_nm: float | None = None,
    keep_height: bool = False,
    axis: tuple[float, float, float] | None = None,
    out: str | Path,
) -> Path:
    """Write a structure's protein chains with the pore axis on z and the named end *cis*.

    The axis is the one given, else the C-alpha covariance's where one eigenvalue stands apart
    from the other two, else the channel's, found from the heavy atoms' empty space; it needs only
    to fall inside stage 1's gate, which then finds the axis itself. The structure is centred
    laterally on the registration residues' centroid, which lies on the axis for a full ring; a
    warning is logged where it is more than :data:`OFF_AXIS_WARNING_NM` off, as when a chain
    lacks some of those residues. A :class:`PreparationRecord` is written beside ``out``, at
    ``out.with_suffix(".prepare.json")``. The file is :func:`read_pore`'s atoms moved by
    :func:`placement`. Where a chain kept has a name longer than one character, each chain is
    written under one character, and the record's ``chain_names`` says which. Returns ``out``.

    Parameters
    ----------
    source
        A PDB or mmCIF file, optionally gzipped.
    chains
        The chains kept, comma-separated, or ``all``.
    cis_end
        Which end of the pore, by the mean C-alpha radius of its last fifth, faces *cis* (+z).
    registration_residues
        The ``(first, last)`` residues whose C-alpha centroid is placed on the axis at
        ``centroid_z_nm``; every kept C-alpha when ``None``.
    centroid_z_nm
        The height of that centroid; 0 when ``None`` and the height is not kept.
    keep_height
        Whether the file's own height is kept: z = 0 is then the point where the pore axis,
        through the kept C-alpha centroid, crosses the file's plane z = 0. A file whose z = 0 is
        the membrane's centre, as OPM's is, keeps the membrane's place so.
    axis
        The pore axis in the file's frame, any length and sign; the sign is set by ``cis_end``.
        It passes through the kept C-alpha centroid. Estimated when ``None``.
    out
        The PDB file written.

    Raises
    ------
    MissingExtraError
        MDAnalysis is not installed; the message names the ``structure`` extra.
    InvalidValueError
        ``cis_end`` is neither of its two words, a chain is not in the file, too few C-alpha are
        selected, the axis is a zero vector, no kept C-alpha lies in the registration
        residues, a height is given beside ``keep_height``, or the height is kept and the axis
        lies level in the file.
    EnsembleFormatError
        A chain kept has a name longer than one character, and the file holds more protein
        chains than a PDB file has characters for.
    ComputedValueError
        No axis can be estimated: none of the three covariance axes gives a channel that
        converges and covers the structure.
    """
    _structure_reader("orient_pore")
    _checked_choices(cis_end, axis)
    _checked_height(centroid_z_nm, keep_height)
    atoms = read_pore(source, chains)
    placed = placement(
        atoms,
        cis_end=cis_end,
        registration_residues=registration_residues,
        centroid_z_nm=centroid_z_nm,
        keep_height=keep_height,
        axis=axis,
    )
    protein = atoms.group
    read_positions = protein.positions.copy()
    read_chain_ids = protein.chainIDs.copy()
    protein.positions = (atoms.positions_a @ placed.rotation.T + placed.shift_a).astype("float32")
    protein.chainIDs = list(atoms.chain_ids)
    destination = Path(out)
    try:
        with warnings.catch_warnings():
            # The writer warns of the defaults it fills in; none of it concerns the coordinates.
            warnings.simplefilter("ignore")
            protein.write(str(destination))
    finally:
        protein.positions = read_positions
        protein.chainIDs = read_chain_ids
    record = placed.record(
        SourceFile(
            name=Path(source).name, sha256=hashlib.sha256(Path(source).read_bytes()).hexdigest()
        )
    )
    destination.with_suffix(".prepare.json").write_text(
        record.model_dump_json(indent=2) + "\n", encoding="utf-8"
    )
    logger.info("wrote %s: %d atoms", destination, len(protein))
    return destination


def protein_chains(source: str | Path) -> tuple[str, ...]:
    """Return the chains of a structure file's protein, in file order, as ``chains`` names them.

    A chain is its chain identifier, or its segment identifier where the chain column is blank.
    """
    read = _structure_reader("protein_chains")
    with read.opened_universe(Path(source)) as universe:
        keys, _ = read.chain_keys(universe.select_atoms("protein"))
    return tuple(dict.fromkeys(keys))


def chain_group(source: str | Path) -> str:
    """Return the point group C*n* of a structure file's *n* protein chains.

    It is the group of a ring of like chains, which the user corrects where the file holds others.

    Raises
    ------
    StructureInputError
        If the file is absent, is no structure file by its suffix, or does not read as one.
    InvalidValueError
        If the file holds no protein chain.
    """
    chains = protein_chains(source)
    if not chains:
        raise InvalidValueError(
            f"{Path(source).name} holds no protein chain: a molecular model is a protein's chains."
        )
    return f"C{len(chains)}"


def prepared_pore(
    source: str | Path,
    *,
    directory: str | Path,
    chains: str = "all",
    cis_end: Literal["wider", "narrower"],
    registration_residues: tuple[int, int] | None = None,
    centroid_z_nm: float | None = None,
    keep_height: bool = False,
    axis: tuple[float, float, float] | None = None,
) -> Path:
    """Return ``orient_pore``'s file for these choices, written under ``directory`` once.

    The file is named by a digest of the source file's bytes, the choices and the code of this
    module, of the channel's axis, of the reader and of the chains' characters, so a changed
    source or preparation is a new file; it is written whole or not at all, with its
    ``.prepare.json`` beside it.
    """
    origin = Path(source)
    choices = {
        "chains": chains,
        "cis_end": cis_end,
        "registration_residues": registration_residues,
        "centroid_z_nm": centroid_z_nm if keep_height else centroid_z_nm or 0.0,
        "keep_height": keep_height,
        "axis": None if axis is None else [float(value) for value in axis],
    }
    digest = hashlib.sha256(origin.read_bytes())
    digest.update(json.dumps(choices, sort_keys=True).encode())
    here = Path(__file__)
    for code in (here, *(here.with_name(name) for name in ("cavity.py", "read.py", "ensemble.py"))):
        digest.update(code.read_bytes())
    prepared = Path(directory) / f"{origin.name.split('.')[0]}-{digest.hexdigest()[:12]}.pdb"
    if not prepared.is_file():
        prepared.parent.mkdir(parents=True, exist_ok=True)
        staged = prepared.with_name(f".{prepared.stem}.{os.getpid()}.partial.pdb")
        staged_record = staged.with_suffix(".prepare.json")
        try:
            orient_pore(
                origin,
                chains=chains,
                cis_end=cis_end,
                registration_residues=registration_residues,
                centroid_z_nm=centroid_z_nm,
                keep_height=keep_height,
                axis=axis,
                out=staged,
            )
            # The record goes first: the file's presence marks a whole pair.
            staged_record.replace(prepared.with_suffix(".prepare.json"))
            staged.replace(prepared)
        finally:
            staged.unlink(missing_ok=True)
            staged_record.unlink(missing_ok=True)
    return prepared
