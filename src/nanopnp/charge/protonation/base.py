"""What a protonation is keyed by, and the frames of a PQR and of a PDB."""

from __future__ import annotations

import dataclasses
from collections.abc import Iterator, Mapping
from importlib import metadata
from typing import TYPE_CHECKING

from nanopnp.charge.pqr import PQRFrame
from nanopnp.core.errors import EXIT_GATE, ComputedValueError, NanopnpError
from nanopnp.core.hashing import Canonicalisable
from nanopnp.io.resolved import ResolvedEdit, ResolvedProtonation
from nanopnp.structure.ensemble import AlignedEnsemble
from nanopnp.structure.protonated import PARENT_RESIDUE, ProtonationTable, parent_residue

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

    from nanopnp.io.resolved import ResolvedCase

FIXED_FLAGS: tuple[str, ...] = ("--drop-water", "--keep-chain")
"""PHY-16 step 3's flags that no case key sets."""

REGISTRATION_TOLERANCE_A = 0.01
"""How far a supplied heavy atom may lie from its stage-1 atom, in Å (section 5.3.1 NOTE).

About ten times the rounding of a PQR's coordinate columns plus stage 1's float32
spacing, and a hundredth of the shortest heavy-atom bond.
"""

COORDINATE_DECIMALS = 3
"""The payload's coordinates lie on the 0.001 Å lattice a PQR prints, so an export reads back."""

Q_NET_TOLERANCE_E = 1e-6
"""How far ``Q_net`` may lie from an integer, in e (PHY-16 step 3)."""

CARBOXYLATE_NAMES: tuple[tuple[str, str], ...] = (("OC1", "OC2"), ("O1", "O2"))
"""The two oxygens of a chain's last residue as GROMACS names them, the backbone's own first.

PDB2PQR drops these and builds the pair anew, so each frame is written with ``O`` and ``OXT``
(``knowledge/07-software-stack/03-charge-and-electrostatics.md``).
"""

MINIMUM_CALPHA = 3
"""C-alpha pairs a registration needs: three points fix a rigid motion."""


class ProtonationError(NanopnpError):
    """A protonation gate failed, naming the frame and the residue or atom."""

    exit_code = EXIT_GATE


def pdb2pqr_arguments(settings: ResolvedProtonation) -> tuple[str, ...]:
    """Return the flags PDB2PQR is run with, without the two paths."""
    flags = [f"--ff={settings.forcefield}", f"--ffout={settings.forcefield}"]
    if settings.titration != "none":
        flags += [f"--with-ph={settings.ph!r}", f"--titration-state-method={settings.titration}"]
    return (*flags, *FIXED_FLAGS)


def protonation_parameters(settings: ResolvedProtonation) -> dict[str, Canonicalisable]:
    """Return the produced artefact's key parameters, with the edits only where there are some."""
    parameters = _frame_parameters(settings)
    if settings.edits:
        parameters["edits"] = _edits_parameter(settings)
    return parameters


def _parent_parameters(resolved: ResolvedCase) -> dict[str, Canonicalisable]:
    if resolved.pqr is not None:
        return supplied_parameters()
    return protonation_parameters(dataclasses.replace(resolved.protonation, edits=()))


def _edits_parameter(settings: ResolvedProtonation) -> list[Canonicalisable]:
    return [[edit.parent, edit.resid, edit.icode, edit.kind, edit.value] for edit in settings.edits]


def _pins(settings: ResolvedProtonation) -> tuple[ResolvedEdit, ...]:
    return tuple(edit for edit in settings.edits if edit.kind == "state")


def _frame_parameters(settings: ResolvedProtonation) -> dict[str, Canonicalisable]:
    parameters = _base_parameters(settings)
    pins = _pins(settings)
    if pins:
        parameters["pins"] = [[pin.parent, pin.resid, pin.icode, pin.value] for pin in pins]
    return parameters


def _base_parameters(settings: ResolvedProtonation) -> dict[str, Canonicalisable]:
    return {
        "source": "pdb2pqr",
        "ph": settings.ph,
        "forcefield": settings.forcefield,
        "titration": settings.titration,
        "arguments": list(pdb2pqr_arguments(settings)),
        "normalisation": dict(sorted(PARENT_RESIDUE.items())),
        "coordinate_decimals": COORDINATE_DECIMALS,
        "gates": _gate_parameters(),
    }


def supplied_parameters() -> dict[str, Canonicalisable]:
    """Return a supplied artefact's key parameters."""
    return {
        "source": "inputs.pqr",
        "normalisation": dict(sorted(PARENT_RESIDUE.items())),
        "coordinate_decimals": COORDINATE_DECIMALS,
        "gates": _gate_parameters(),
    }


def _gate_parameters() -> dict[str, Canonicalisable]:
    return {
        "registration_tolerance_A": REGISTRATION_TOLERANCE_A,
        "q_net_tolerance_e": Q_NET_TOLERANCE_E,
        "minimum_calpha": MINIMUM_CALPHA,
    }


def _versions() -> dict[str, Canonicalisable]:
    found: dict[str, Canonicalisable] = {}
    for distribution in ("pdb2pqr", "propka"):
        try:
            found[distribution] = metadata.version(distribution)
        except metadata.PackageNotFoundError:
            found[distribution] = None
    return found


def _residue_label(name: str, resid: int, icode: str, chain: str) -> str:
    return f"{name} {resid}{icode} of chain {chain!r}"


def _angstrom(values_nm: np.ndarray, decimals: int, *, lattice: bool) -> np.ndarray:
    import numpy as np

    values = np.asarray(values_nm, dtype=np.float64)
    found = np.round(values * 10.0, decimals)
    wrong = found * 0.1 != values
    if not wrong.any():
        return found
    if lattice:
        raise ComputedValueError(
            f"{int(wrong.sum())} coordinates are not on the 0.001 Å lattice a PQR file prints."
        )
    target = values[wrong]
    start = target * 10.0
    result = np.full_like(start, np.nan)
    up, down = start.copy(), start.copy()
    for candidate in (start, *_neighbours(up, down)):
        hit = np.isnan(result) & (candidate * 0.1 == target)
        result[hit] = candidate[hit]
    if np.isnan(result).any():  # pragma: no cover - the original value is always a neighbour
        raise ComputedValueError(
            "A value has no ångström reading that converts back to it exactly."
        )
    found[wrong] = result
    return found


def _neighbours(up: np.ndarray, down: np.ndarray, steps: int = 4) -> Iterator[np.ndarray]:
    import numpy as np

    for _ in range(steps):
        up = np.nextafter(up, np.inf)
        down = np.nextafter(down, -np.inf)
        yield up
        yield down


def pqr_frames(table: ProtonationTable) -> tuple[PQRFrame, ...]:
    """Return the frames in angstrom, each value the one that reads back to this table."""
    positions_A = _angstrom(table.positions_nm, COORDINATE_DECIMALS, lattice=True)
    radius_A = _angstrom(table.radius_nm, 4, lattice=False)
    frames = []
    for frame in range(table.frames):
        atoms = table.frame_slice(frame)
        frames.append(
            PQRFrame(
                name=table.name[atoms],
                resname=table.resname[atoms],
                chain=table.chain[atoms],
                resid=table.resid[atoms],
                icode=table.icode[atoms],
                positions_A=positions_A[atoms],
                charge_e=table.charge_e[atoms],
                radius_A=radius_A[atoms],
            )
        )
    return tuple(frames)


def _pdb_names(ensemble: AlignedEnsemble, heavy: np.ndarray) -> list[str]:
    # Only a residue with a backbone is renamed: a ligand may hold an O1 and an O2 of its own.
    names = [str(ensemble.name[index]) for index in heavy.tolist()]
    residues: dict[tuple[str, int, str], dict[str, int]] = {}
    for row, index in enumerate(heavy.tolist()):
        key = str(ensemble.chain[index]), int(ensemble.resid[index]), str(ensemble.icode[index])
        residues.setdefault(key, {})[names[row]] = row
    for rows in residues.values():
        if not rows.keys() >= {"N", "CA", "C"} or rows.keys() & {"O", "OXT"}:
            continue
        for first, second in CARBOXYLATE_NAMES:
            if first in rows and second in rows:
                names[rows[first]], names[rows[second]] = "O", "OXT"
    return names


def frame_pdb(
    ensemble: AlignedEnsemble,
    frame: int,
    heavy: np.ndarray,
    chains: Mapping[str, str],
) -> bytes:
    """Return the PDB that PDB2PQR is given for one frame, heavy atoms only."""
    lines: list[str] = []
    positions = ensemble.positions_nm[frame] * 10.0
    written = zip(heavy.tolist(), _pdb_names(ensemble, heavy), strict=True)
    for serial, (index, name) in enumerate(written, start=1):
        resname = parent_residue(str(ensemble.resname[index]))
        resid = int(ensemble.resid[index])
        chain = chains[str(ensemble.chain[index])]
        x, y, z = (float(value) for value in positions[index])
        if len(resname) > 3 or not -999 <= resid <= 9999:
            raise ProtonationError(
                f"In frame {frame}, the residue {resname} {resid} of chain "
                f"{str(ensemble.chain[index])!r} does not fit the PDB columns PDB2PQR reads."
            )
        if not all(-999.999 <= value <= 9999.999 for value in (x, y, z)):
            raise ProtonationError(
                f"In frame {frame}, the atom {name} of {resname} {resid} lies at ({x:.3f}, "
                f"{y:.3f}, {z:.3f}) Å, outside the PDB coordinate columns."
            )
        field = name if len(name) >= 4 else f" {name:<3}"
        lines.append(
            f"ATOM  {serial % 100000:5d} {field:<4} {resname:<3} {chain:1}{resid:4d}"
            f"{str(ensemble.icode[index])[:1]:1}   {x:8.3f}{y:8.3f}{z:8.3f}{1.0:6.2f}{0.0:6.2f}"
            f"          {str(ensemble.element[index]).upper():>2}"
        )
    lines.append("END")
    return ("\n".join(lines) + "\n").encode("ascii")
