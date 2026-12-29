"""The charge of a structure's residues, its copies, and what each residue's atoms carry."""

from __future__ import annotations

import math
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

from nanopnp.charge.kernel import source_atoms, volume_density
from nanopnp.charge.protonation import PAYLOAD_NAME as PROTONATION_PAYLOAD
from nanopnp.charge.protonation import ProtonationTable
from nanopnp.charge.stage import CHARGE_PAYLOAD, frame_shift_nm, stored_lattice
from nanopnp.core.errors import InvalidValueError
from nanopnp.density.radii import KERNEL_RADII, resolve_protonated_radii, resolve_radii
from nanopnp.io.artefact import Artefact
from nanopnp.plot.data.domain import _payload
from nanopnp.structure.ensemble import PAYLOAD_NAME as ENSEMBLE_PAYLOAD
from nanopnp.structure.ensemble import AlignedEnsemble, EnsembleFormatError, chain_characters

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

    from nanopnp.io.resolved import ResolvedCase


@dataclass(frozen=True)
class ProtonationCharges:
    """Each titratable residue's charge, mean over the frames, in e."""

    label: tuple[str, ...]
    charge_e: np.ndarray


def protonation_charges(artefact: Artefact) -> ProtonationCharges | None:
    """Return the residues' charges, or None without the table."""
    import numpy as np

    path = _payload(artefact, PROTONATION_PAYLOAD)
    if path is None:
        return None
    table = ProtonationTable.read(path)
    charge = np.asarray(table.residue_charge_e, dtype=np.float64)
    if charge.ndim == 2:
        charge = charge.mean(axis=0)
    labels = tuple(
        f"{name}{resid}{chain}"
        for name, resid, chain in zip(
            table.residue_name, table.residue_resid, table.residue_chain, strict=True
        )
    )
    return ProtonationCharges(labels, charge)


STRIP_MIN_CHARGE_E = 0.5
"""A residue is listed among the charged ones when its charge is at least this, in e."""

REACH_WIDTHS = 4.0
"""The distance, in smearing widths, beyond which an atom's density is not summed at a point."""


def chain_letters(chains: Iterable[str]) -> dict[str, str]:
    """Return the one PDB character each chain is written as, which Mol* reads back.

    Chains of one character keep it; where any key is longer (a segment id, ``PROA``), every chain
    takes ``A``, ``B``, … in order of first appearance, as the protonation stage writes its PQR.
    """
    ordered = list(dict.fromkeys(str(chain) for chain in chains))
    try:
        return chain_characters(ordered)
    except EnsembleFormatError:
        return {chain: chain.strip()[:1] or "A" for chain in ordered}


def table_letters(table: ProtonationTable) -> dict[str, str]:
    """Return the chain characters a protonation table's PQR was written with."""
    recorded = table.header.get("chains")
    if isinstance(recorded, Mapping):
        return {str(chain): str(letter) for chain, letter in recorded.items()}
    return chain_letters(table.chain.tolist())


def residue_key(chain: str, resid: int, icode: str) -> str:
    """Return the name a residue goes by on the molecule and on the map, ``<chain>:<resid><icode>``.

    The chain is its one PDB column (:func:`chain_letters`), which is all Mol* reads back; a blank
    chain is ``A``.
    """
    return f"{chain.strip()[:1] or 'A'}:{resid}{icode.strip()[:1]}"


class ResidueCopies:
    """Which residues are copies of one another: the chains at one position of the ring's units.

    Under Cn, n ≥ 2, stage 1 checked that the chains at one position of their units hold
    the same residue at a shared number, so a residue is named once, under its first unit's
    chain, or under the first unit's that holds it where :meth:`among` names the residues
    present. Under C1, without stage 1, or where the header's units cannot be read so, each
    chain's residue stands alone.
    """

    def __init__(self, groups: Mapping[str, tuple[str, ...]] | None = None) -> None:
        self._members: dict[str, tuple[str, ...]] = dict(groups or {})
        self._group: dict[str, str] = {
            member: first for first, members in self._members.items() for member in members
        }
        self._first: dict[str, str] = {}

    def among(self, present: Iterable[str]) -> ResidueCopies:
        """Return these copies, each residue named by its first copy among the keys ``present``."""
        held = set(present)
        named = ResidueCopies(self._members)
        for key in held:
            base = self._base(key)
            if base not in named._first:
                named._first[base] = next(copy for copy in self.copies(base) if copy in held)
        return named

    def _base(self, key: str) -> str:
        chain, _, rest = key.partition(":")
        return f"{self._group.get(chain, chain)}:{rest}"

    @classmethod
    def of(
        cls, structure: Artefact | None, letters: Mapping[str, str] | None = None
    ) -> ResidueCopies:
        """Return the copies stage 1's header names, the chains named by ``letters``.

        Parameters
        ----------
        letters
            Each chain's PDB character; by default :func:`chain_letters` of the header's chains.
        """
        header = structure.summary if structure is not None else {}
        n, units = header.get("n"), header.get("chains_cyclic_order")
        if not (isinstance(n, int) and n >= 2 and isinstance(units, list) and len(units) == n):
            return cls()
        chains = [str(unit).split("+") for unit in units]
        if len({len(unit) for unit in chains}) != 1:
            return cls()
        if letters is None:
            listed = header.get("chains_file_order")
            letters = chain_letters(
                listed if isinstance(listed, list) else [c for unit in chains for c in unit]
            )
        named = [
            [letters.get(chain, chain.strip()[:1] or "A") for chain in unit] for unit in chains
        ]
        flat = [letter for unit in named for letter in unit]
        if len(set(flat)) != len(flat):
            return cls()
        return cls(
            {
                named[0][position]: tuple(unit[position] for unit in named)
                for position in range(len(named[0]))
            }
        )

    def group(self, key: str) -> str:
        """Return the key a residue is named by: its first present copy's, else its first unit's."""
        base = self._base(key)
        return self._first.get(base, base)

    def copies(self, key: str) -> tuple[str, ...]:
        """Return the keys of every copy of a residue, its first unit's first."""
        chain, _, rest = self._base(key).partition(":")
        return tuple(f"{member}:{rest}" for member in self._members.get(chain, (chain,)))


@dataclass(frozen=True)
class ChargeProbe:
    """The deposit's charge density at a point and the residues adding most of it.

    Each row is a residue's key, its signed density in e nm^-3 and its share: its magnitude over
    the sum of every residue's, None where that sum is zero. The rows and *Others* sum to the
    density.
    """

    r_nm: float
    z_nm: float
    density_e_nm3: float
    rows: tuple[tuple[str, float, float | None], ...]
    others_e_nm3: float
    others_share: float | None


class ResidueCharges:
    """Each charged atom of a deposit, by residue: where it sits in (r, z) and what it carries.

    The atoms are the deposit's own, in the model frame, so a residue's markers fall where its
    charge is on the map, and a point on the map names the residues whose charge is there. A
    residue is named once with its copies (:class:`ResidueCopies`).
    """

    @classmethod
    def of(
        cls,
        protonation: Artefact,
        charge: Artefact,
        resolved: ResolvedCase,
        structure: Artefact | None = None,
    ) -> ResidueCharges | None:
        """Return the charges of a walk's stage-7 deposit, or None where it deposits none."""
        if CHARGE_PAYLOAD not in charge.payload or stored_lattice(charge) is None:
            return None
        table = ProtonationTable.read(Path(protonation.payload[PROTONATION_PAYLOAD]))
        return cls(table, resolved, ResidueCopies.of(structure, table_letters(table)))

    def __init__(
        self,
        table: ProtonationTable,
        resolved: ResolvedCase,
        copies: ResidueCopies | None = None,
    ) -> None:
        import numpy as np

        atoms = source_atoms(
            table,
            sharpness=resolved.smearing.sharpness,
            shift_z_nm=frame_shift_nm(resolved),
        )
        self._r, self._z = atoms.r_nm, atoms.z_nm
        self._width, self._weight = atoms.width_nm, atoms.weight_e
        letters = table_letters(table)
        held = (
            residue_key(letters[str(c)], int(r), str(i))
            for c, r, i in zip(
                table.residue_chain.tolist(),
                table.residue_resid.tolist(),
                table.residue_icode.tolist(),
                strict=True,
            )
        )
        self._copies = (copies if copies is not None else ResidueCopies()).among(held)
        # Every charged atom of every frame (an ensemble is tens of frames of tens of thousands of
        # atoms), keyed through plain lists and grouped in one pass in order of first appearance,
        # which the list's order follows.
        chain, resid, icode = table.chain.tolist(), table.resid.tolist(), table.icode.tolist()
        resname = table.resname.tolist()
        rows = atoms.atom.tolist()
        own = [residue_key(letters[str(chain[i])], int(resid[i]), str(icode[i])) for i in rows]
        self._keys: list[str] = [self._copies.group(key) for key in own]
        self._names = [str(resname[i]).strip() for i in rows]
        grouped: dict[str, list[int]] = {}
        present: dict[str, dict[str, None]] = {}
        for position, key in enumerate(self._keys):
            grouped.setdefault(key, []).append(position)
            present.setdefault(key, {})[own[position]] = None
        self._rows: dict[str, np.ndarray] = {
            key: np.array(found, dtype=np.intp) for key, found in grouped.items()
        }
        self._present: dict[str, tuple[str, ...]] = {
            key: tuple(member for member in self._copies.copies(key) if member in present[key])
            or tuple(present[key])
            for key in grouped
        }

    def __contains__(self, key: object) -> bool:
        """Say whether a residue key names a residue, or a copy of one, that carries charge."""
        return isinstance(key, str) and self._copies.group(key) in self._rows

    def group(self, key: str) -> str:
        """Return the key a residue is listed by, its copies together."""
        return self._copies.group(key)

    def copies(self, key: str) -> tuple[str, ...]:
        """Return the keys of a residue's copies that carry charge, its first unit's first."""
        return self._present.get(self._copies.group(key), ())

    def name(self, key: str) -> str:
        """Return the residue name of a charged residue, as ``ASP``; "" for a key not listed."""
        rows = self._rows.get(self._copies.group(key))
        return "" if rows is None else self._names[int(rows[0])]

    def residues(self) -> list[tuple[str, str, float, int]]:
        """Return ``(key, name, charge_e, copies)`` of each strongly charged residue, named once.

        ``charge_e`` is one copy's: the residue's atoms of every frame and every copy, summed and
        divided by its copies.
        """
        found = []
        for key, rows in self._rows.items():
            count = len(self._present[key])
            charge = float(self._weight[rows].sum()) / count
            if abs(charge) >= STRIP_MIN_CHARGE_E:
                found.append((key, self._names[int(rows[0])], charge, count))
        return found

    def markers(self, key: str) -> list[tuple[float, float, float]]:
        """Return the ``(r_nm, z_nm, q_e)`` of each charged atom of a residue, every copy's."""
        return [
            (float(self._r[i]), float(self._z[i]), float(self._weight[i]))
            for i in self._rows[self._copies.group(key)]
        ]

    def at(self, r_nm: float, z_nm: float, n: int = 5) -> list[tuple[str, float]]:
        """Return the ``n`` residues adding most charge density at a point, as ``(key, e/nm^3)``.

        A residue's density is its copies' sum.
        """
        return [(key, density) for key, density, _ in self.probe(r_nm, z_nm, n).rows]

    def probe(self, r_nm: float, z_nm: float, n: int = 5) -> ChargeProbe:
        """Return the charge density at a point and the ``n`` residues adding most of it.

        The density sums every charged atom within :data:`REACH_WIDTHS` widths of the point; the
        rest of the residues are summed as *Others*. A point at negative r reads as at ``|r|``.
        """
        import numpy as np

        radius = abs(r_nm)
        reach = REACH_WIDTHS * self._width
        near = np.flatnonzero((np.abs(self._z - z_nm) < reach) & (np.abs(self._r - radius) < reach))
        densities = volume_density(
            np.array(radius), np.array(z_nm), self._r[near], self._z[near], self._width[near]
        )
        totals: dict[str, float] = {}
        for i, density in zip(near, np.atleast_1d(densities), strict=True):
            key = self._keys[i]
            totals[key] = totals.get(key, 0.0) + float(self._weight[i]) * float(density)
        ranked = sorted(totals.items(), key=lambda item: -abs(item[1]))
        magnitude = math.fsum(abs(value) for value in totals.values())

        def share(value: float) -> float | None:
            return abs(value) / magnitude if magnitude > 0.0 else None

        shown, rest = ranked[:n], [value for _, value in ranked[n:]]
        return ChargeProbe(
            r_nm=r_nm,
            z_nm=z_nm,
            density_e_nm3=math.fsum(totals.values()),
            rows=tuple((key, value, share(value)) for key, value in shown),
            others_e_nm3=math.fsum(rest),
            others_share=(math.fsum(abs(value) for value in rest) / magnitude)
            if magnitude > 0.0
            else None,
        )


def inside_outline(loop: np.ndarray, r_nm: np.ndarray, z_nm: np.ndarray) -> np.ndarray:
    """Return whether each point ``(r_nm[i], z_nm[i])`` lies inside a closed ``(n, 2)`` loop.

    The even-odd rule, an edge counted where ``z0 <= z < z1`` and it crosses below ``r``, as the
    solid fraction's own test: a point on an edge facing larger ``r``, or on a lower edge, is
    inside.
    """
    import numpy as np

    points = np.asarray(loop, dtype=np.float64)
    r = np.asarray(r_nm, dtype=np.float64)
    z = np.asarray(z_nm, dtype=np.float64)
    inside = np.zeros(r.shape, dtype=bool)
    for start, end in zip(points, np.roll(points, -1, axis=0), strict=True):
        low, high = min(start[1], end[1]), max(start[1], end[1])
        crossing = (low <= z) & (z < high)
        if not bool(crossing.any()):
            continue
        at = start[0] + (z[crossing] - start[1]) * (end[0] - start[0]) / (end[1] - start[1])
        inside[crossing] ^= at < r[crossing]
    return inside


@dataclass(frozen=True)
class Count:
    """A residue's atoms an edit moves and their charge, each per copy and per frame."""

    atoms: float
    charge_e: float


@dataclass(frozen=True)
class Moved:
    """The residues whose atoms an edit moves, each way, keyed as :class:`ResidueCopies` names them.

    Parameters
    ----------
    out
        Atoms inside the outline the edit started from and outside the edit: into the water.
    in_
        Atoms outside the outline the edit started from and inside the edit: into the protein.
    """

    out: dict[str, Count]
    in_: dict[str, Count]


class ResidueAtoms:
    """Every atom of the protonation table, every frame, in stage 1's frame reduced to (r, z).

    The outlines, built or supplied, are in stage 1's frame, so an atom's side of an outline is
    read without the model frame's shift.
    """

    @classmethod
    def of(cls, protonation: Artefact, structure: Artefact | None = None) -> ResidueAtoms:
        """Return the atoms of a protonation artefact, named with stage 1's copies."""
        table = ProtonationTable.read(Path(protonation.payload[PROTONATION_PAYLOAD]))
        return cls(table, ResidueCopies.of(structure, table_letters(table)))

    def __init__(self, table: ProtonationTable, copies: ResidueCopies | None = None) -> None:
        import numpy as np

        positions = np.asarray(table.positions_nm, dtype=np.float64)
        self._r = np.hypot(positions[:, 0], positions[:, 1])
        self._z = positions[:, 2].copy()
        self._charge = np.asarray(table.charge_e, dtype=np.float64)
        self._frames = table.frames
        letters = table_letters(table)
        chain, resid, icode = table.chain.tolist(), table.resid.tolist(), table.icode.tolist()
        own = [
            residue_key(letters[str(c)], int(r), str(i))
            for c, r, i in zip(chain, resid, icode, strict=True)
        ]
        self._copies = (copies if copies is not None else ResidueCopies()).among(own)
        keys = [self._copies.group(key) for key in own]
        index = {key: number for number, key in enumerate(dict.fromkeys(keys))}
        self._keys = list(index)
        self._key_of = np.array([index[key] for key in keys], dtype=np.intp)
        present: dict[str, dict[str, None]] = {}
        self._names: dict[str, str] = {}
        for key, member, name in zip(keys, own, table.resname.tolist(), strict=True):
            present.setdefault(key, {})[member] = None
            self._names.setdefault(key, str(name).strip())
        self._present = {key: tuple(members) for key, members in present.items()}
        self._count = np.array([len(present[key]) for key in self._keys], dtype=np.float64)

    @property
    def r_nm(self) -> np.ndarray:
        """Return every atom's distance from the axis, in nm."""
        return self._r

    def group(self, key: str) -> str:
        """Return the key a residue is named by, its copies together."""
        return self._copies.group(key)

    def copies(self, key: str) -> tuple[str, ...]:
        """Return the keys of a residue's copies the table holds, its first unit's first."""
        return self._present.get(self._copies.group(key), ())

    def name(self, key: str) -> str:
        """Return a residue's name as the table writes it, or empty where it holds none."""
        return self._names.get(self._copies.group(key), "")

    @property
    def z_nm(self) -> np.ndarray:
        """Return every atom's height in stage 1's frame, in nm."""
        return self._z

    def moved(self, before: np.ndarray, after: np.ndarray) -> Moved:
        """Return the residues whose atoms ``after`` puts across ``before``, each way."""
        import numpy as np

        was = inside_outline(before, self._r, self._z)
        now = inside_outline(after, self._r, self._z)
        found = []
        for mask in (was & ~now, ~was & now):
            atoms = np.bincount(self._key_of[mask], minlength=len(self._keys)).astype(np.float64)
            charge = np.bincount(
                self._key_of[mask], weights=self._charge[mask], minlength=len(self._keys)
            )
            scale = self._frames * self._count
            found.append(
                {
                    self._keys[k]: Count(float(atoms[k] / scale[k]), float(charge[k] / scale[k]))
                    for k in np.flatnonzero(atoms)
                }
            )
        return Moved(found[0], found[1])

    def markers(self, key: str) -> list[tuple[float, float, float]]:
        """Return the ``(r_nm, z_nm, q_e)`` of a residue's atoms, every copy's and frame's."""
        import numpy as np

        group = self._copies.group(key)
        if group not in self._keys:
            return []
        rows = np.flatnonzero(self._key_of == self._keys.index(group))
        return [(float(self._r[i]), float(self._z[i]), float(self._charge[i])) for i in rows]


class DensityAtoms:
    """Stage 2's atoms and kernel widths, as the density stage smears them, by residue."""

    @classmethod
    def of(
        cls,
        resolved: ResolvedCase,
        structure: Artefact,
        protonation: Artefact | None = None,
    ) -> DensityAtoms:
        """Return the atoms ``geometry.density.atoms`` names: the protonation table's, or stage 1's.

        Raises
        ------
        InvalidValueError
            If the case carries no density block, or names the protonated atoms without a table.
        """
        import numpy as np

        spec = resolved.density
        if spec is None:
            raise InvalidValueError(
                f"The case {resolved.name!r} carries no density block. Add geometry.density.",
                case_paths=("geometry.density",),
            )
        if spec.atoms == "protonated":
            if protonation is None:
                raise InvalidValueError(
                    "The density smears the protonated atoms, and none are built.",
                    case_paths=("geometry.density.atoms",),
                )
            table = ProtonationTable.read(Path(protonation.payload[PROTONATION_PAYLOAD]))
            letters = table_letters(table)
            radii = resolve_protonated_radii(KERNEL_RADII[spec.kernel], table).radii_nm
            positions = np.asarray(table.positions_nm, dtype=np.float64)
            chain, resid, icode = table.chain, table.resid, table.icode
        else:
            ensemble = AlignedEnsemble.read(structure.payload[ENSEMBLE_PAYLOAD])
            letters = chain_letters(ensemble.chain.tolist())
            radii = resolve_radii(
                KERNEL_RADII[spec.kernel],
                resname=ensemble.resname,
                atom=ensemble.name,
                chain=ensemble.chain,
                resid=ensemble.resid,
                icode=ensemble.icode,
            ).radii_nm
            frames = ensemble.frames
            positions = np.asarray(ensemble.positions_nm, dtype=np.float64).reshape(-1, 3)
            radii = np.tile(np.asarray(radii, dtype=np.float64), frames)
            chain, resid, icode = (
                np.tile(column, frames)
                for column in (ensemble.chain, ensemble.resid, ensemble.icode)
            )
        own = [
            residue_key(letters[str(c)], int(r), str(i))
            for c, r, i in zip(chain.tolist(), resid.tolist(), icode.tolist(), strict=True)
        ]
        copies = ResidueCopies.of(structure, letters).among(own)
        keys = [copies.group(key) for key in own]
        return cls(
            np.hypot(positions[:, 0], positions[:, 1]),
            positions[:, 2],
            spec.sharpness * np.asarray(radii, dtype=np.float64),
            keys,
        )

    def __init__(
        self, r_nm: np.ndarray, z_nm: np.ndarray, width_nm: np.ndarray, keys: Sequence[str]
    ) -> None:
        import numpy as np

        self._r, self._z, self._width = r_nm, z_nm, width_nm
        index = {key: number for number, key in enumerate(dict.fromkeys(keys))}
        self._keys = list(index)
        self._key_of = np.array([index[key] for key in keys], dtype=np.intp)

    @property
    def width_nm(self) -> np.ndarray:
        """Return every atom's kernel width, in nm, in the order stage 2 deposits them."""
        return self._width

    def nearest(self, r_nm: float, z_nm: float, n: int = 5) -> list[tuple[str, float]]:
        """Return the ``n`` residues nearest a point, as ``(key, distance in kernel widths)``.

        Stage 2's density is a union of its atoms, not a sum, so a point is named by the atoms
        whose kernel reaches it first: each residue's least ``|(r, z) - (r_i, z_i)| / w_i``.
        """
        import numpy as np

        scaled = np.hypot(self._r - r_nm, self._z - z_nm) / self._width
        least = np.full(len(self._keys), np.inf)
        np.minimum.at(least, self._key_of, scaled)
        order = np.argsort(least, kind="stable")[:n]
        return [(self._keys[k], float(least[k])) for k in order if np.isfinite(least[k])]
