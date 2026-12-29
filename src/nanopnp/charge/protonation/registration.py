"""A supplied PQR laid on its stage-1 frame: the rigid motion, its gate and what differs."""

from __future__ import annotations

import dataclasses
import math
from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING

from nanopnp.charge.pqr import PQRFrame, is_hydrogen
from nanopnp.charge.protonation.base import (
    COORDINATE_DECIMALS,
    MINIMUM_CALPHA,
    Q_NET_TOLERANCE_E,
    REGISTRATION_TOLERANCE_A,
    ProtonationError,
    _residue_label,
)
from nanopnp.core.hashing import Canonicalisable
from nanopnp.structure.ensemble import AlignedEnsemble
from nanopnp.structure.protonated import parent_residue

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

ACID_GROUPS: frozenset[str] = frozenset({"COO", "C-", "CYS", "TYR"})
"""PROPKA group types that carry -1 at a pH at or above their pKa."""

BASE_GROUPS: frozenset[str] = frozenset({"HIS", "LYS", "ARG", "N+"})
"""PROPKA group types that carry +1 at a pH below their pKa."""

FLIPPABLE: Mapping[str, frozenset[str]] = {
    "ASN": frozenset({"OD1", "ND2"}),
    "GLN": frozenset({"OE1", "NE2"}),
    "HIS": frozenset({"ND1", "CD2", "CE1", "NE2"}),
}
"""The heavy atoms PDB2PQR's hydrogen-bond optimisation may flip, by parent residue.

A flip turns an amide or an imidazole ring through 180 degrees about the bond to
it, and the group is not symmetric about that bond, so a flipped atom lands
0.13-0.40 Å from every atom it was given: on 2WCD at pH 7.5, 140 heavy atoms, in
44 asparagines, 92 glutamines and one histidine, and no other atom moved
(``knowledge/07-software-stack/03-charge-and-electrostatics.md``, measured). They are not held to
the registration tolerance; the rest of each residue fixes where it is.
"""

WATER_RESIDUES: frozenset[str] = frozenset(
    {"HOH", "WAT", "H2O", "DOD", "SOL", "TIP3", "TP3M", "SPC"}
)
"""Water residue names, on neither side of a registration and never given to PDB2PQR.

``--drop-water`` removes only ``HOH`` and ``WAT`` (``aa.WAT.water_residue_names``,
PDB2PQR 3.7.1), so the frame PDB leaves the rest out itself rather than hand
PDB2PQR a ``SOL`` it cannot parameterise or :func:`frame_pdb` a ``TIP3`` its
columns cannot hold. ``TP3M`` is the name ``--ffout=CHARMM`` gives a water it keeps.
"""


def _describe_atom(atom: object) -> str:
    residue = getattr(atom, "residue", None)
    return (
        f"{getattr(atom, 'name', '?')} of {getattr(residue, 'name', '?')} "
        f"{getattr(atom, 'res_seq', '?')} of chain {getattr(atom, 'chain_id', '?')!r}"
    )


ResidueKey = tuple[str, int, str]
"""A residue's identity: chain key, number and insertion code."""


def _residue_keys(frame: PQRFrame) -> list[ResidueKey]:
    return list(zip(frame.chain.tolist(), frame.resid.tolist(), frame.icode.tolist(), strict=True))


def _rechain(frame: PQRFrame, keys: Mapping[str, str]) -> PQRFrame:
    import numpy as np

    chain = np.array([keys.get(value, value) for value in frame.chain.tolist()], dtype=str)
    return dataclasses.replace(frame, chain=chain)


def _tautomer(atoms: set[str]) -> str:
    delta, epsilon = "HD1" in atoms, "HE2" in atoms
    if delta and epsilon:
        return "HSP"
    if delta:
        return "HSD"
    if epsilon:
        return "HSE"
    return ""


def _group_state(group_type: str, pka: float, ph: float) -> float | None:
    if group_type in ACID_GROUPS:
        return -1.0 if ph >= pka else 0.0
    if group_type in BASE_GROUPS:
        return 1.0 if ph < pka else 0.0
    return None


@dataclass(frozen=True)
class _Reference:
    # Every residue but water, in order: its key and its parent name.
    residues: dict[ResidueKey, str]
    # Indices of those residues' heavy atoms in the ensemble's atom table.
    heavy: np.ndarray
    heavy_residue: list[ResidueKey]
    heavy_name: list[str]
    # Indices of the heavy atoms of :data:`FLIPPABLE`, which are not held to the tolerance.
    flippable: np.ndarray
    # Each residue's one C-alpha, as an ensemble atom index.
    calpha: dict[ResidueKey, int]
    # Heavy atoms by residue and element, in each residue holding :data:`FLIPPABLE` atoms.
    flippable_elements: Counter[tuple[ResidueKey, str]]

    @property
    def flippable_residues(self) -> set[ResidueKey]:
        return {key for key, _ in self.flippable_elements}


def _reference(ensemble: AlignedEnsemble) -> _Reference:
    import numpy as np

    residues: dict[ResidueKey, str] = {}
    heavy: list[int] = []
    heavy_residue: list[ResidueKey] = []
    heavy_name: list[str] = []
    flippable: list[int] = []
    flippable_elements: Counter[tuple[ResidueKey, str]] = Counter()
    calphas: dict[ResidueKey, list[int]] = {}
    for atom, (chain, resid, icode, resname, name, element) in enumerate(
        zip(
            ensemble.chain.tolist(),
            ensemble.resid.tolist(),
            ensemble.icode.tolist(),
            ensemble.resname.tolist(),
            ensemble.name.tolist(),
            ensemble.element.tolist(),
            strict=True,
        )
    ):
        if resname in WATER_RESIDUES:
            continue
        key = (str(chain), int(resid), str(icode).strip())
        parent = residues.setdefault(key, parent_residue(str(resname)))
        if str(element).strip().upper() == "H":
            continue
        if parent in FLIPPABLE:
            flippable_elements[(key, _element(str(name)))] += 1
        if name in FLIPPABLE.get(parent, ()):
            flippable.append(atom)
            continue
        heavy.append(atom)
        heavy_residue.append(key)
        heavy_name.append(str(name))
        if name == "CA":
            calphas.setdefault(key, []).append(atom)
    return _Reference(
        residues=residues,
        heavy=np.asarray(heavy, dtype=np.intp),
        heavy_residue=heavy_residue,
        heavy_name=heavy_name,
        flippable=np.asarray(flippable, dtype=np.intp),
        calpha={key: atoms[0] for key, atoms in calphas.items() if len(atoms) == 1},
        flippable_elements=flippable_elements,
    )


def _element(name: str) -> str:
    return name.lstrip("0123456789")[:1].upper()


def _residue_mismatch(frame: PQRFrame, reference: _Reference) -> str | None:
    found = {
        (chain, resid, icode): parent_residue(name)
        for chain, resid, icode, name in frame.residues()
        if name not in WATER_RESIDUES
    }
    for (chain, resid, icode), name in reference.residues.items():
        other = found.get((chain, resid, icode))
        if other is None:
            return f"it lacks the ensemble's {_residue_label(name, resid, icode, chain)}"
        if other != name:
            return (
                f"it names {_residue_label(other, resid, icode, chain)} what the ensemble names "
                f"{name}"
            )
    for (chain, resid, icode), name in found.items():
        if (chain, resid, icode) not in reference.residues:
            return (
                f"it holds {_residue_label(name, resid, icode, chain)}, which the ensemble does not"
            )
    return None


def _kabsch(moving: np.ndarray, fixed: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    import numpy as np

    centre_moving, centre_fixed = moving.mean(axis=0), fixed.mean(axis=0)
    covariance = (moving - centre_moving).T @ (fixed - centre_fixed)
    u, _, vt = np.linalg.svd(covariance)
    sign = 1.0 if np.linalg.det(vt.T @ u.T) >= 0.0 else -1.0
    rotation = vt.T @ np.diag([1.0, 1.0, sign]) @ u.T
    return rotation, centre_fixed - rotation @ centre_moving


@dataclass(frozen=True)
class _Registration:
    positions_A: np.ndarray
    moved: bool
    # The largest distance from a compared heavy atom to its match.
    worst_A: float
    # The largest distance from a :data:`FLIPPABLE` atom to the nearest heavy atom.
    flipped_A: float
    # How many :data:`FLIPPABLE` atoms lie farther than the tolerance from every heavy atom.
    flipped: int
    added_heavy: int
    failure: str | None


def _register(
    frame: PQRFrame, target_A: np.ndarray, reference: _Reference, *, may_move: bool
) -> _Registration:
    import numpy as np
    from scipy.spatial import cKDTree

    keys = _residue_keys(frame)
    heavy = np.array([not is_hydrogen(name) for name in frame.name.tolist()], dtype=bool)
    candidates = np.flatnonzero(heavy)
    fixed = target_A[reference.heavy]
    added = len(candidates) - len(fixed) - len(reference.flippable)

    def flipped(positions: np.ndarray) -> tuple[float, int]:
        if not len(reference.flippable) or not len(candidates):
            return 0.0, 0
        distance, _ = cKDTree(positions[candidates]).query(target_A[reference.flippable], k=1)
        return float(distance.max()), int((distance > REGISTRATION_TOLERANCE_A).sum())

    def check(positions: np.ndarray) -> tuple[float, str | None]:
        if not len(candidates):
            return float("inf"), "it holds no heavy atom"
        distance, nearest = cKDTree(positions[candidates]).query(fixed, k=1)
        nearest = np.minimum(nearest, len(candidates) - 1)
        matched = candidates[nearest]
        ok = (distance <= REGISTRATION_TOLERANCE_A) & np.array(
            [
                keys[int(atom)] == key
                for atom, key in zip(matched, reference.heavy_residue, strict=True)
            ],
            dtype=bool,
        )
        worst = float(distance[ok].max()) if ok.any() else float("inf")
        if not ok.all():
            first = int(np.flatnonzero(~ok)[0])
            key = reference.heavy_residue[first]
            own = [int(atom) for atom in candidates if keys[int(atom)] == key]
            gap = (
                float(np.linalg.norm(positions[own] - fixed[first], axis=1).min())
                if own
                else float("inf")
            )
            chain, resid, icode = key
            return worst, (
                f"{int((~ok).sum())} of the ensemble's {len(fixed)} heavy atoms lie farther than "
                f"{REGISTRATION_TOLERANCE_A} Å from every heavy atom of their residue in the PQR; "
                f"the first is {reference.heavy_name[first]} of "
                f"{_residue_label(reference.residues[key], resid, icode, chain)}, {gap:.4f} Å "
                "from the nearest"
            )
        if len(np.unique(matched)) != len(matched):
            return worst, "two heavy atoms of the ensemble match one heavy atom of the PQR"
        # The flippable atoms are not compared, but a flip moves them and never
        # removes them or changes their element. Counted by element, because a
        # terminal oxygen PDB2PQR adds would otherwise stand in for a lost N.
        residues = reference.flippable_residues
        held = Counter(
            (keys[int(atom)], _element(str(frame.name[atom])))
            for atom in candidates
            if keys[int(atom)] in residues
        )
        for (key, element), count in reference.flippable_elements.items():
            if held[(key, element)] < count:
                chain, resid, icode = key
                return worst, (
                    f"it holds {held[(key, element)]} {element} atoms of "
                    f"{_residue_label(reference.residues[key], resid, icode, chain)} and the "
                    f"ensemble {count}; a flip moves heavy atoms and never removes them"
                )
        return worst, None

    positions = frame.positions_A
    worst, failure = check(positions)
    if failure is None or not may_move:
        return _Registration(positions, False, worst, *flipped(positions), added, failure)
    calpha: dict[ResidueKey, list[int]] = {}
    for atom in candidates.tolist():
        if frame.name[atom] == "CA":
            calpha.setdefault(keys[atom], []).append(atom)
    pairs = [
        (reference.calpha[key], atoms[0])
        for key, atoms in calpha.items()
        if len(atoms) == 1 and key in reference.calpha
    ]
    if len(pairs) < MINIMUM_CALPHA:
        return _Registration(
            positions,
            False,
            worst,
            *flipped(positions),
            added,
            f"it shares {len(pairs)} C-alpha atoms with the ensemble, one per residue, and a "
            f"superposition needs {MINIMUM_CALPHA}",
        )
    ensemble_atoms = np.array([pair[0] for pair in pairs], dtype=np.intp)
    pqr_atoms = np.array([pair[1] for pair in pairs], dtype=np.intp)
    rotation, shift = _kabsch(positions[pqr_atoms], target_A[ensemble_atoms])
    positions = np.round(positions @ rotation.T + shift, COORDINATE_DECIMALS)
    worst, failure = check(positions)
    return _Registration(positions, True, worst, *flipped(positions), added, failure)


def _gate(frame: PQRFrame, index: int) -> float:
    import numpy as np

    bad = np.flatnonzero((frame.charge_e != 0.0) & ~(frame.radius_A > 0.0))
    if bad.size:
        atom = int(bad[0])
        residue = _residue_label(
            str(frame.resname[atom]),
            int(frame.resid[atom]),
            str(frame.icode[atom]),
            str(frame.chain[atom]),
        )
        raise ProtonationError(
            f"In frame {index}, {bad.size} charged atoms have a radius that is not positive. "
            f"The first is {frame.name[atom]} of {residue}"
            f", charge {float(frame.charge_e[atom])} e and radius {float(frame.radius_A[atom])} Å. "
            "Its kernel width w = 0.5 R is then not positive.",
            rule=("PHY-16", "§5.3.1"),
        )
    q_net = math.fsum(frame.charge_e.tolist())
    if not abs(q_net - round(q_net)) <= Q_NET_TOLERANCE_E:
        raise ProtonationError(
            f"In frame {index}, Q_net = {q_net!r} e is {abs(q_net - round(q_net)):.3g} e from "
            f"an integer, more than {Q_NET_TOLERANCE_E} e. An atom carries a "
            "charge its force field does not give it.",
            rule=("PHY-16",),
        )
    return q_net


def _chain_differences(
    residues: Sequence[tuple[str, int, str, str]], charges: np.ndarray
) -> list[dict[str, Canonicalisable]]:
    sequences: dict[str, list[tuple[int, str, str]]] = {}
    positions: dict[str, dict[tuple[int, str], int]] = {}
    for index, (chain, resid, icode, name) in enumerate(residues):
        sequences.setdefault(chain, []).append((resid, icode, parent_residue(name)))
        positions.setdefault(chain, {})[(resid, icode)] = index
    groups: dict[tuple[tuple[int, str, str], ...], list[str]] = {}
    for chain, sequence in sequences.items():
        groups.setdefault(tuple(sequence), []).append(chain)
    found: list[dict[str, Canonicalisable]] = []
    for shared, chains in groups.items():
        if len(chains) < 2:
            continue
        for resid, icode, name in shared:
            columns = [positions[chain][(resid, icode)] for chain in chains]
            frames = [
                frame
                for frame in range(charges.shape[0])
                if len({round(float(charges[frame, column])) for column in columns}) > 1
            ]
            if not frames:
                continue
            first = frames[0]
            found.append(
                {
                    "residue": f"{name} {resid}{icode}",
                    "frames": frames,
                    "charges_e": {
                        chain: round(float(charges[first, column]))
                        for chain, column in zip(chains, columns, strict=True)
                    },
                }
            )
    return found


def _unapplied(
    residues: Sequence[tuple[str, int, str, str]],
    charges: np.ndarray,
    expected: np.ndarray,
    unapplied: np.ndarray,
) -> list[dict[str, Canonicalisable]]:
    import numpy as np

    found: list[dict[str, Canonicalisable]] = []
    for column in np.flatnonzero(unapplied.any(axis=0)).tolist():
        chain, resid, icode, name = residues[column]
        frames = np.flatnonzero(unapplied[:, column]).tolist()
        first = frames[0]
        found.append(
            {
                "chain": chain,
                "residue": f"{name} {resid}{icode}",
                "frames": len(frames),
                "first_frame": first,
                "applied_e": round(float(charges[first, column])),
                "expected_e": round(float(expected[first, column])),
            }
        )
    return found
