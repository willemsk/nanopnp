"""A structure's atoms as PDB text, which the 3D view reads."""

from __future__ import annotations

from collections.abc import Sequence
from typing import TYPE_CHECKING

from nanopnp.charge.pqr import PQRFrame
from nanopnp.charge.protonation import ProtonationTable
from nanopnp.plot.data import chain_letters, residue_key

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np


def _chain_id(chain: str, letters: dict[str, str] | None = None) -> str:
    # The one column of a PDB chain, as a residue's key names it.
    letter = (letters or {}).get(chain, chain)
    return residue_key(letter, 0, "").partition(":")[0]


# Atoms as PDB text, which Mol* reads; the positions are in Å.
def _pdb_text(
    positions_nm: np.ndarray,
    name: Sequence[str],
    resname: Sequence[str],
    chain: Sequence[str],
    resid: Sequence[int],
    icode: Sequence[str],
) -> str:
    lines = []
    letters = chain_letters(str(c) for c in chain)
    for row in range(len(name)):
        x, y, z = (float(v) * 10.0 for v in positions_nm[row])
        atom = str(name[row]).strip()
        number = int(resid[row])
        # The four columns hold -999 to 9999, which the protonation stage keeps to; only a number
        # past them wraps (a negative one wrapped here would be named otherwise by Mol*).
        if not -999 <= number <= 9999:
            number %= 10000
        lines.append(
            f"ATOM  {(row + 1) % 100000:5d} {atom:<4s} {str(resname[row]).strip():>3s} "
            f"{_chain_id(str(chain[row]), letters)}{number:4d}"
            f"{str(icode[row]).strip()[:1] or ' '}   {x:8.3f}{y:8.3f}{z:8.3f}"
            f"  1.00  0.00          {atom[:1]:>2s}"
        )
    return "\n".join([*lines, "END"]) + "\n"


def pqr_pdb(frame: PQRFrame) -> str:
    """Return a PQR file's atoms as PDB text, which Mol* reads."""
    return _pdb_text(
        frame.positions_A / 10.0,
        frame.name.tolist(),
        frame.resname.tolist(),
        frame.chain.tolist(),
        frame.resid.tolist(),
        frame.icode.tolist(),
    )


def has_backbone(table: ProtonationTable | None, pqr: PQRFrame | None = None) -> bool:
    """Say whether the atoms hold a protein backbone, an alpha carbon, which a cartoon draws."""
    if table is not None:
        names = table.name[: int(table.frame_offsets[1])].tolist()
    elif pqr is not None:
        names = pqr.name.tolist()
    else:
        return False
    return any(str(name).strip() == "CA" for name in names)


def first_frame_pdb(table: ProtonationTable) -> str:
    """Return the first frame of a protonation table as PDB text, which Mol* reads."""
    stop = int(table.frame_offsets[1])
    return _pdb_text(
        table.positions_nm[:stop],
        table.name[:stop].tolist(),
        table.resname[:stop].tolist(),
        table.chain[:stop].tolist(),
        table.resid[:stop].tolist(),
        table.icode[:stop].tolist(),
    )
