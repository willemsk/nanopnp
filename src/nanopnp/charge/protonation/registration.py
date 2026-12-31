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

TERMINAL_OXYGENS: frozenset[str] = frozenset({"OXT", "OT2", "OC2", "O2", "O''"})
"""The second carboxyl oxygen of a chain's last residue, as force fields and PDB2PQR name it."""

BACKBONE_OXYGENS: frozenset[str] = frozenset({"O", "OT1", "OC1", "O1", "O'"}) | TERMINAL_OXYGENS
"""The backbone oxygens, by the same names."""

BACKBONE: frozenset[str] = frozenset({"N", "CA", "C"}) | BACKBONE_OXYGENS
"""Backbone heavy atoms, by the names of the input and of PDB2PQR's output."""

ANCHORS: frozenset[str] = frozenset({"N", "CA", "C", "CB"})
"""The atoms that a turn about a side-chain bond leaves in place."""

GAMMA: frozenset[str] = frozenset({"CG", "CG1", "CG2", "OG", "OG1", "SG"})
"""The heavy atoms bonded to C-beta, which every turn about the C-alpha to C-beta bond moves.

No other turn PDB2PQR makes moves a terminal oxygen, and alanine and glycine, which hold none of
these atoms, have no side-chain torsion
(``knowledge/07-software-stack/03-charge-and-electrostatics.md``).
"""

CARBOXYLATE_BOND_A = 0.07
CARBOXYLATE_PLANE_A = 0.1
"""How far a carboxylate's two C-O bonds may differ, and an oxygen lie from the plane of the rest.

Over every turn in PDB2PQR's steps of 5 degrees (``DEBUMP_ANGLE_STEP_SIZE``), on ideal geometry with
the bonds given up to 0.02 Å apart, an oxygen within both limits that is also not on the other one
has moved by less than 0.2 Å. The oxygens PDB2PQR adds to 2WCD differ by at most 0.02 Å and lie in
the plane (measured).
"""

BOND_A = 1.9
"""Two heavy atoms of one residue closer than this are bonded; C-S, the longest, is 1.8 Å."""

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
    # Every ensemble atom's name, by ensemble atom index.
    names: list[str]
    # Indices of the heavy atoms of :data:`FLIPPABLE`, which are not held to the tolerance.
    flippable: np.ndarray
    flippable_residue: list[ResidueKey]
    # Each residue's N, C-alpha and side-chain heavy atoms, flippable ones included. N
    # closes a proline's ring.
    side_chain: dict[ResidueKey, list[int]]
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
    flippable_residue: list[ResidueKey] = []
    side_chain: dict[ResidueKey, list[int]] = {}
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
        if _is_side(str(name)):
            side_chain.setdefault(key, []).append(atom)
        if name in FLIPPABLE.get(parent, ()):
            flippable.append(atom)
            flippable_residue.append(key)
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
        names=ensemble.name.tolist(),
        flippable=np.asarray(flippable, dtype=np.intp),
        flippable_residue=flippable_residue,
        side_chain=side_chain,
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


def _covalent_distances(positions: np.ndarray) -> np.ndarray | None:
    # The distances of the pairs one bond apart, then of those two apart, each sorted:
    # what a turn about a bond keeps, whatever the atoms are called. None where the bonds
    # do not join every atom, because nothing would then hold the ones left out.
    import numpy as np
    from scipy.sparse.csgraph import connected_components
    from scipy.spatial.distance import pdist, squareform

    distance = squareform(pdist(positions))
    bonded = (distance < BOND_A) & ~np.eye(len(positions), dtype=bool)
    if connected_components(bonded, directed=False)[0] != 1:
        return None
    two_apart = (bonded.astype(int) @ bonded.astype(int) > 0) & ~bonded
    upper = np.triu(np.ones_like(bonded), k=1)
    return np.concatenate([np.sort(distance[bonded & upper]), np.sort(distance[two_apart & upper])])


def _same_side_chain(
    ensemble_names: Sequence[str],
    ensemble_A: np.ndarray,
    pqr_names: Sequence[str],
    pqr_A: np.ndarray,
) -> bool:
    import numpy as np

    if Counter(map(_element, ensemble_names)) != Counter(map(_element, pqr_names)):
        return False
    before, after = _covalent_distances(ensemble_A), _covalent_distances(pqr_A)
    if before is None or after is None or before.shape != after.shape:
        return False
    return bool(np.all(np.abs(before - after) <= REGISTRATION_TOLERANCE_A))


def _is_carboxylate(
    calpha: np.ndarray, carbon: np.ndarray, first: np.ndarray, second: np.ndarray
) -> bool:
    import numpy as np

    bonds = np.linalg.norm(first - carbon), np.linalg.norm(second - carbon)
    normal = np.cross(calpha - carbon, first - carbon)
    level = abs((second - carbon) @ normal) < CARBOXYLATE_PLANE_A * np.linalg.norm(normal)
    # A turn can lay one oxygen on the other, in the plane and at its bond length.
    return bool(
        np.linalg.norm(second - first) > BOND_A
        and abs(bonds[0] - bonds[1]) <= CARBOXYLATE_BOND_A
        and level
    )


def _is_side(name: str) -> bool:
    return name in ("N", "CA") or name not in BACKBONE


def _turned_side_chains(
    frame: PQRFrame,
    positions: np.ndarray,
    own: Mapping[ResidueKey, Sequence[int]],
    target_A: np.ndarray,
    reference: _Reference,
    failed: np.ndarray,
) -> np.ndarray:
    # PDB2PQR's debumping turns a side chain about its own bonds to clear a clash with a
    # hydrogen it added, which moves atoms beyond C-beta and, in a chain's last residue,
    # the terminal oxygen. Returns which of the failed rows a turn explains.
    import numpy as np

    rows: dict[ResidueKey, dict[str, int]] = {}
    for row in failed.tolist():
        rows.setdefault(reference.heavy_residue[row], {})[reference.heavy_name[row]] = row
    held: dict[ResidueKey, set[str]] = {}
    for key, name in zip(reference.heavy_residue, reference.heavy_name, strict=True):
        if key in rows:
            held.setdefault(key, set()).add(name)
    turned = np.zeros(len(reference.heavy), dtype=bool)
    for key, found in rows.items():
        moved = found.keys() - TERMINAL_OXYGENS
        if not moved or moved & (BACKBONE | ANCHORS) or not held[key] >= ANCHORS:
            continue
        side = [atom for atom in own.get(key, ()) if _is_side(str(frame.name[atom]))]
        before = reference.side_chain[key]
        if _same_side_chain(
            [reference.names[atom] for atom in before],
            target_A[before],
            [str(frame.name[atom]) for atom in side],
            positions[side],
        ):
            turned[list(found.values())] = True
    return turned


def _dragged_oxygens(
    frame: PQRFrame,
    positions: np.ndarray,
    own: Mapping[ResidueKey, Sequence[int]],
    target_A: np.ndarray,
    reference: _Reference,
    turned: np.ndarray,
) -> list[ResidueKey]:
    # Each residue whose terminal oxygen a turn took out of the carboxylate. Where the
    # ensemble holds that oxygen it is among the turned rows. One the PQR adds has no
    # position to be compared with, so it is held to the shape of a carboxylate, but only
    # where the gamma atoms do not show that nothing turned it: PDB2PQR places it by the
    # structure's own backbone, whose geometry need not be ideal. They are compared by name,
    # because a turn can lay a rebuilt gamma atom where the ensemble holds the other one.
    import numpy as np

    held: Counter[ResidueKey] = Counter()
    gamma: dict[ResidueKey, dict[str, int]] = {}
    for key, name, atom in zip(
        reference.heavy_residue, reference.heavy_name, reference.heavy.tolist(), strict=True
    ):
        held[key] += name in BACKBONE_OXYGENS
        if name in GAMMA:
            gamma.setdefault(key, {})[name] = atom
    dragged = [
        reference.heavy_residue[row]
        for row in turned.nonzero()[0].tolist()
        if reference.heavy_name[row] in TERMINAL_OXYGENS
    ]
    for key in reference.calpha:
        at = {str(frame.name[atom]): positions[atom] for atom in own.get(key, ())}
        oxygens = [at[name] for name in at if name in BACKBONE_OXYGENS]
        given = gamma.get(key, {})
        in_place = bool(given) and all(
            name in at and np.linalg.norm(at[name] - target_A[atom]) <= REGISTRATION_TOLERANCE_A
            for name, atom in given.items()
        )
        if (
            len(oxygens) == 2
            and held[key] < 2
            and not GAMMA.isdisjoint(at)
            and not in_place
            and {"CA", "C"} <= at.keys()
            and not _is_carboxylate(at["CA"], at["C"], *oxygens)
        ):
            dragged.append(key)
    return dragged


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
    # The residues whose side chain PDB2PQR turned, how many heavy atoms that moved
    # past the tolerance, and the farthest of them from every heavy atom of the PQR.
    turned: tuple[ResidueKey, ...] = ()
    turned_atoms: int = 0
    turned_A: float = 0.0


def _lost_flippable(
    frame: PQRFrame, keys: Sequence[ResidueKey], candidates: np.ndarray, reference: _Reference
) -> str | None:
    # The flippable atoms are not compared, but a flip moves them and never removes
    # them or changes their element. Counted by element, because a terminal oxygen
    # PDB2PQR adds would otherwise stand in for a lost N.
    residues = reference.flippable_residues
    held = Counter(
        (keys[int(atom)], _element(str(frame.name[atom])))
        for atom in candidates
        if keys[int(atom)] in residues
    )
    for (key, element), count in reference.flippable_elements.items():
        if held[(key, element)] < count:
            chain, resid, icode = key
            return (
                f"it holds {held[(key, element)]} {element} atoms of "
                f"{_residue_label(reference.residues[key], resid, icode, chain)} and the "
                f"ensemble {count}; a flip moves heavy atoms and never removes them"
            )
    return None


def _check(
    frame: PQRFrame,
    positions: np.ndarray,
    keys: Sequence[ResidueKey],
    candidates: np.ndarray,
    target_A: np.ndarray,
    reference: _Reference,
    *,
    supplied: bool,
) -> tuple[float, str | None, tuple[ResidueKey, ...]]:
    # The worst residual, the failure if any, and the residues whose side chain turned.
    import numpy as np
    from scipy.spatial import cKDTree

    if not len(candidates):
        return float("inf"), "it holds no heavy atom", ()
    fixed = target_A[reference.heavy]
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
    own: dict[ResidueKey, list[int]] = {}
    for atom in candidates.tolist():
        own.setdefault(keys[atom], []).append(atom)
    turned = _turned_side_chains(frame, positions, own, target_A, reference, np.flatnonzero(~ok))
    unexplained = np.flatnonzero(~ok & ~turned)
    if unexplained.size:
        first = int(unexplained[0])
        key = reference.heavy_residue[first]
        atoms = own.get(key, [])
        gap = (
            float(np.linalg.norm(positions[atoms] - fixed[first], axis=1).min())
            if atoms
            else float("inf")
        )
        chain, resid, icode = key
        failure = (
            f"{unexplained.size} of the ensemble's {len(fixed)} heavy atoms lie farther than "
            f"{REGISTRATION_TOLERANCE_A} Å from every heavy atom of their residue in the PQR; "
            f"the first is {reference.heavy_name[first]} of "
            f"{_residue_label(reference.residues[key], resid, icode, chain)}, {gap:.4f} Å "
            "from the nearest"
        )
        side = [atom for atom in atoms if _is_side(str(frame.name[atom]))]
        failed = {
            reference.heavy_name[row]
            for row in unexplained.tolist()
            if reference.heavy_residue[row] == key
        }
        if len(side) > len(reference.side_chain.get(key, ())) and failed.isdisjoint(
            (BACKBONE | ANCHORS) - TERMINAL_OXYGENS
        ):
            failure += (
                ". The structure lacks atoms of that side chain, and the PQR holds it completed "
                "and turned. Complete the side chain in the structure"
            )
        return worst, failure, ()
    dragged = _dragged_oxygens(frame, positions, own, target_A, reference, turned)
    if dragged:
        chain, resid, icode = key = dragged[0]
        failure = (
            f"the terminal oxygen of {_residue_label(reference.residues[key], resid, icode, chain)}"
            " does not lie in the plane of its carboxylate, at the length of its bond. PDB2PQR "
            "turns that oxygen with the side chain of a chain's last residue, to clear a clash "
            "with an atom it adds. Complete that side chain in the structure and turn it away "
            "from its neighbours, or "
            + ("put the oxygen back in place in the PQR" if supplied else "change charge.ph")
        )
        return worst, failure, ()
    matched = matched[~turned]
    if len(np.unique(matched)) != len(matched):
        return worst, "two heavy atoms of the ensemble match one heavy atom of the PQR", ()
    lost = _lost_flippable(frame, keys, candidates, reference)
    if lost is not None:
        return worst, lost, ()
    residues = (reference.heavy_residue[row] for row in np.flatnonzero(turned).tolist())
    return worst, None, tuple(dict.fromkeys(residues))


def _register(
    frame: PQRFrame, target_A: np.ndarray, reference: _Reference, *, may_move: bool
) -> _Registration:
    import numpy as np

    keys = _residue_keys(frame)
    heavy = np.array([not is_hydrogen(name) for name in frame.name.tolist()], dtype=bool)
    candidates = np.flatnonzero(heavy)
    added = len(candidates) - len(reference.heavy) - len(reference.flippable)

    def result(
        positions: np.ndarray,
        was_moved: bool,
        worst: float,
        failure: str | None,
        turned: tuple[ResidueKey, ...],
    ) -> _Registration:
        # A turned side chain's flippable atoms are counted with the turn, not as flips.
        compared = reference.flippable[
            np.array([key not in turned for key in reference.flippable_residue], dtype=bool)
        ]
        side = [atom for key in turned for atom in reference.side_chain[key]]
        flipped = _nearest_A(positions, candidates, target_A[compared])
        moved = _nearest_A(positions, candidates, target_A[side])
        return _Registration(
            positions,
            was_moved,
            worst,
            float(flipped.max(initial=0.0)),
            int((flipped > REGISTRATION_TOLERANCE_A).sum()),
            added,
            failure,
            turned,
            int((moved > REGISTRATION_TOLERANCE_A).sum()),
            float(moved[moved > REGISTRATION_TOLERANCE_A].max(initial=0.0)),
        )

    positions = frame.positions_A
    worst, failure, turned = _check(
        frame, positions, keys, candidates, target_A, reference, supplied=may_move
    )
    if failure is None or not may_move:
        return result(positions, False, worst, failure, turned)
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
        short = (
            f"it shares {len(pairs)} C-alpha atoms with the ensemble, one per residue, and a "
            f"superposition needs {MINIMUM_CALPHA}"
        )
        return result(positions, False, worst, short, ())
    ensemble_atoms = np.array([pair[0] for pair in pairs], dtype=np.intp)
    pqr_atoms = np.array([pair[1] for pair in pairs], dtype=np.intp)
    rotation, shift = _kabsch(positions[pqr_atoms], target_A[ensemble_atoms])
    positions = np.round(positions @ rotation.T + shift, COORDINATE_DECIMALS)
    worst, failure, turned = _check(
        frame, positions, keys, candidates, target_A, reference, supplied=may_move
    )
    return result(positions, True, worst, failure, turned)


def _nearest_A(positions: np.ndarray, candidates: np.ndarray, atoms_A: np.ndarray) -> np.ndarray:
    # The distance from each given atom to the nearest heavy atom of the PQR.
    import numpy as np
    from scipy.spatial import cKDTree

    if not len(atoms_A) or not len(candidates):
        return np.zeros(0)
    distance: np.ndarray = cKDTree(positions[candidates]).query(atoms_A, k=1)[0]
    return distance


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


def _turned_residues(
    registrations: Sequence[_Registration], reference: _Reference
) -> list[dict[str, Canonicalisable]]:
    frames: dict[ResidueKey, list[int]] = {}
    for index, registration in enumerate(registrations):
        for key in registration.turned:
            frames.setdefault(key, []).append(index)
    return [
        {
            "chain": chain,
            "residue": f"{reference.residues[chain, resid, icode]} {resid}{icode}",
            "frames": found,
        }
        for (chain, resid, icode), found in sorted(frames.items())
    ]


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
