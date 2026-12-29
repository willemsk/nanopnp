"""The charges and radii of every frame, assembled into one table, and its export as a PQR."""

from __future__ import annotations

from collections import Counter
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import TYPE_CHECKING

from nanopnp.charge.pqr import PQRFrame, is_hydrogen, write_pqr
from nanopnp.charge.protonation.base import COORDINATE_DECIMALS, pqr_frames
from nanopnp.charge.protonation.registration import (
    _chain_differences,
    _gate,
    _group_state,
    _residue_keys,
    _tautomer,
    _unapplied,
)
from nanopnp.core.errors import UnknownNameError
from nanopnp.core.hashing import Canonicalisable
from nanopnp.density.radii import RadiusSet, radius_set_digest
from nanopnp.io.resolved import ResolvedEdit
from nanopnp.structure.ensemble import chain_characters
from nanopnp.structure.protonated import ProtonationTable, parent_residue

if TYPE_CHECKING:  # pragma: no cover - annotations only
    pass

RADIUS_SET = "pdb2pqr_charmm"
"""The stage-2 radius set the PQR's radii are compared with under CHARMM."""


def _table_radius(radius_set: RadiusSet, resname: str, name: str) -> float:
    try:
        return radius_set.radius_A(resname, name)
    except UnknownNameError:
        parent = parent_residue(resname)
        if parent == resname:
            raise
        return radius_set.radius_A(parent, name)


def _radii(
    frames: Sequence[PQRFrame],
    tautomers: Sequence[Sequence[str]],
    residues: Sequence[tuple[str, int, str, str]],
) -> dict[str, Canonicalisable]:
    radius_set = RadiusSet.load(RADIUS_SET)
    index_of = {key[:3]: i for i, key in enumerate(residues)}
    counts: Counter[tuple[str, str, float]] = Counter()
    for frame, tautomer in zip(frames, tautomers, strict=True):
        for name, resname, key, radius in zip(
            frame.name.tolist(),
            frame.resname.tolist(),
            _residue_keys(frame),
            frame.radius_A.tolist(),
            strict=True,
        ):
            lookup = tautomer[index_of[key]] or str(resname)
            counts[(lookup, str(name), float(radius))] += 1
    compared = differing = heavy_differing = unresolved = heavy_unresolved = 0
    worst: dict[str, Canonicalisable] | None = None
    worst_difference = 0.0
    unresolved_names: list[str] = []
    for (resname, name, radius), count in sorted(counts.items()):
        try:
            table = _table_radius(radius_set, resname, name)
        except UnknownNameError:
            unresolved += count
            heavy_unresolved += 0 if is_hydrogen(name) else count
            if len(unresolved_names) < 10:
                unresolved_names.append(f"{resname} {name}")
            continue
        compared += count
        difference = abs(radius - table)
        if difference <= 0.5e-4:
            continue
        differing += count
        heavy_differing += 0 if is_hydrogen(name) else count
        if worst is None or difference > worst_difference:
            worst_difference = difference
            worst = {
                "residue": resname,
                "atom": name,
                "pqr_A": radius,
                "table_A": table,
                "difference_A": difference,
            }
    return {
        "set": RADIUS_SET,
        "sha256": radius_set_digest(RADIUS_SET),
        "compared": compared,
        "differing": differing,
        "heavy_differing": heavy_differing,
        "unresolved": unresolved,
        "heavy_unresolved": heavy_unresolved,
        "unresolved_examples": unresolved_names,
        "worst": worst,
    }


def _assemble(
    frames: Sequence[PQRFrame],
    pka: Sequence[Sequence[Mapping[str, Canonicalisable]]] | None,
    *,
    ph: float,
    header: Mapping[str, Canonicalisable],
    compare_radii: bool = True,
    pins: Sequence[ResolvedEdit] = (),
) -> tuple[ProtonationTable, dict[str, Canonicalisable]]:
    import numpy as np

    residues = frames[0].residues()
    index_of = {key[:3]: i for i, key in enumerate(residues)}
    count = len(residues)
    shape = (len(frames), count)
    residue_charge = np.zeros(shape)
    tautomer = np.full(shape, "", dtype="<U3")
    expected = np.full(shape, np.nan)
    # Keyed on the label as well as the type: a C-terminal ASP or GLU carries
    # two COO groups, its side chain's and the terminus's, which PROPKA types alike.
    groups: dict[tuple[int, str, str], int] = {}
    group_values: list[dict[int, float]] = []
    q_net: list[float] = []
    for number, frame in enumerate(frames):
        q_net.append(_gate(frame, number))
        owner = np.array([index_of[key] for key in _residue_keys(frame)], dtype=np.intp)
        residue_charge[number] = np.bincount(owner, weights=frame.charge_e, minlength=count)
        atoms: list[set[str]] = [set() for _ in residues]
        for residue, name in zip(owner.tolist(), frame.name.tolist(), strict=True):
            atoms[residue].add(name)
        for residue, (_, _, _, name) in enumerate(residues):
            if parent_residue(name) == "HIS":
                tautomer[number, residue] = _tautomer(atoms[residue])
        values: dict[int, float] = {}
        for row in pka[number] if pka is not None else ():
            residue = index_of.get((str(row["chain"]), int(str(row["resid"])), str(row["icode"])))
            value = row.get("pka")
            if residue is None or value is None:
                continue
            group_type = str(row["group_type"])
            label = str(row.get("group_label", ""))
            values[groups.setdefault((residue, group_type, label), len(groups))] = float(str(value))
            state = _group_state(group_type, float(str(value)), ph)
            if state is not None:
                previous = expected[number, residue]
                expected[number, residue] = (0.0 if np.isnan(previous) else previous) + state
        group_values.append(values)
    group_pka = np.full((len(frames), len(groups)), np.nan)
    for number, values in enumerate(group_values):
        for group, value in values.items():
            group_pka[number, group] = value
    for residue, (_, resid, icode, name) in enumerate(residues):
        if any(
            (pin.parent, pin.resid, pin.icode) == (parent_residue(name), resid, icode)
            for pin in pins
        ):
            # The state was set by the case, not by PROPKA's pKa, so there is no expectation.
            expected[:, residue] = np.nan
    unapplied = ~np.isnan(expected) & (np.abs(residue_charge - np.nan_to_num(expected)) > 0.5)
    offsets = np.cumsum([0, *(frame.atoms for frame in frames)]).astype(np.int64)
    positions_A = np.round(
        np.concatenate([frame.positions_A for frame in frames]), COORDINATE_DECIMALS
    )
    ordered = sorted(groups, key=groups.__getitem__)
    table = ProtonationTable(
        frame_offsets=offsets,
        positions_nm=positions_A * 0.1,
        charge_e=np.concatenate([frame.charge_e for frame in frames]),
        radius_nm=np.concatenate([frame.radius_A for frame in frames]) * 0.1,
        name=np.concatenate([frame.name for frame in frames]).astype(str),
        resname=np.concatenate([frame.resname for frame in frames]).astype(str),
        chain=np.concatenate([frame.chain for frame in frames]).astype(str),
        resid=np.concatenate([frame.resid for frame in frames]).astype(np.int64),
        icode=np.concatenate([frame.icode for frame in frames]).astype(str),
        residue_chain=np.array([key[0] for key in residues], dtype=str),
        residue_resid=np.array([key[1] for key in residues], dtype=np.int64),
        residue_icode=np.array([key[2] for key in residues], dtype=str),
        residue_name=np.array([key[3] for key in residues], dtype=str),
        residue_charge_e=residue_charge,
        tautomer=tautomer,
        expected_charge_e=expected,
        unapplied=unapplied,
        group_residue=np.array([group[0] for group in ordered], dtype=np.int64),
        group_type=np.array([group[1] for group in ordered], dtype=str),
        group_label=np.array([group[2] for group in ordered], dtype=str),
        group_pka=group_pka,
        header=dict(header),
    )
    record: dict[str, Canonicalisable] = {
        # Integers, as the gate has just shown each to be to 1e-6 e; the
        # residual a sum of four-decimal charges leaves in binary is recorded
        # beside them rather than in them.
        "q_net_e": [round(value) for value in q_net],
        "q_net_residual_e": max(abs(value - round(value)) for value in q_net),
        "atoms": [frame.atoms for frame in frames],
        "residues": count,
        "unapplied": _unapplied(residues, residue_charge, expected, unapplied),
        "chain_differences": _chain_differences(residues, residue_charge),
        "radii": (
            _radii(frames, tautomer.tolist(), residues)
            if compare_radii
            else {
                "set": RADIUS_SET,
                "status": (
                    f"not compared: the PQR's radii are {header.get('forcefield')}'s, and the "
                    "stage-2 table is CHARMM's (D14)"
                ),
            }
        ),
    }
    return table, record


def export_pqr(payload: Path, path: Path) -> Path:
    """Write a stored protonation table as a PQR file, one MODEL per frame, in angstrom."""
    table = ProtonationTable.read(payload)
    recorded = table.header.get("chains")
    chains = (
        {str(key): str(letter) for key, letter in recorded.items()}
        if isinstance(recorded, Mapping)
        else chain_characters(table.chain.tolist())
    )
    return write_pqr(path, pqr_frames(table), chains=chains)
