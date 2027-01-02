"""VER-163: the structure written from the charge frames, HOLE's text, and the record."""

from __future__ import annotations

import math
from collections.abc import Sequence
from pathlib import Path

import numpy as np
import pytest

from nanopnp.core.errors import InvalidValueError
from nanopnp.structure.read import load_universe, select
from nanopnp_dev.own_outline import RUNS, Renamed, misnamed, write_structure

Atoms = dict[str, tuple[float, float, float]]
Residues = Sequence[tuple[str, Atoms]]

# One protomer's three residues, each atom by its name and its place from the protomer's, in Å. The
# histidine is in the order and the tautomer of the first frame.
ALANINE: Atoms = {
    "N": (0, 0, 0),
    "CA": (1.4, 0, 0),
    "HB1": (2.1, 1.0, 0.5),
    "1HB": (2.2, -1.0, 0.5),
}
SERINE: Atoms = {"N": (0, 0, 4), "CA": (1.4, 0, 4), "OG": (2.1, 1.2, 4)}
HISTIDINE: Atoms = {
    "N": (0, 0, 8),
    "CA": (1.4, 0, 8),
    "CG": (2.6, 0.9, 8),
    "ND1": (2.5, 2.2, 8.5),
    "CD2": (3.9, 0.5, 7.6),
    "NE2": (4.5, 1.7, 7.9),
    "HE2": (5.5, 1.9, 7.7),
}
# The second frame's: another order, and the hydrogen at the other nitrogen.
TURNED: Atoms = {name: HISTIDINE[name] for name in ("N", "CA", "ND1", "CG", "NE2", "CD2")}
TURNED["HD1"] = (1.8, 2.9, 9.0)


def _place(protomer: int, at: tuple[float, float, float], frame: int) -> tuple[float, float, float]:
    angle = 2 * math.pi * protomer / 12
    x, y = 40.0 + at[0] + 0.125 * frame, at[1]
    return (
        round(x * math.cos(angle) - y * math.sin(angle), 3),
        round(x * math.sin(angle) + y * math.cos(angle), 3),
        round(at[2] - 0.25 * frame, 3),
    )


def _write(path: Path, residues: Residues, frame: int, *, charges: bool = True) -> Path:
    """Write twelve protomers as PDB2PQR writes them, every chain under one letter."""
    lines = []
    for protomer in range(12):
        for number, (resname, atoms) in enumerate(residues, start=290):
            for name, at in atoms.items():
                x, y, z = _place(protomer, at, frame)
                chain = "X" if charges else chr(ord("A") + protomer)
                column = name if len(name) == 4 else f" {name:<3}"
                line = f"ATOM  {len(lines) + 1:5d} {column} {resname} {chain}{number:4d}    "
                lines.append(f"{line}{x:8.3f}{y:8.3f}{z:8.3f}{'  0.1000 1.5000' * charges}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


FIRST: Residues = (("ALA", ALANINE), ("SER", SERINE), ("HSE", HISTIDINE))
SECOND: Residues = (("ALA", ALANINE), ("SER", SERINE), ("HSD", TURNED))


def test_ver163_val16_each_atom_of_the_structure_stands_at_its_own_frames_place(
    tmp_path: Path,
) -> None:
    # Names of one frame over the coordinates of another put a carbon where a nitrogen is.
    frames = [_write(tmp_path / "1.pqr", FIRST, 0), _write(tmp_path / "2.pqr", SECOND, 1)]
    universe = load_universe(write_structure(frames, tmp_path / "own.pdb"))
    chosen = select(universe, selection="protein", chains="all", n=12)
    assert len(universe.trajectory) == 2
    assert len(chosen.atoms) == 12 * (len(ALANINE) + len(SERINE) + len(HISTIDINE))
    assert set(chosen.atoms.element[chosen.atoms.name == "CA"]) == {"C"}
    assert set(chosen.atoms.element[chosen.atoms.name == "1HB"]) == {"H"}
    for frame, (_, _, (_, histidine)) in enumerate((FIRST, SECOND)):
        universe.trajectory[frame]
        positions = chosen.group.positions
        # The hydrogen that the tautomers share keeps the first frame's name, and its residue too.
        held = {"HE2" if name == "HD1" else name: at for name, at in histidine.items()}
        expected = {290: ALANINE, 291: SERINE, 292: held}
        for index in range(len(chosen.atoms)):
            number, name = int(chosen.atoms.resid[index]), str(chosen.atoms.name[index])
            protomer = ord(str(chosen.atoms.chain[index])) - ord("A")
            place = _place(protomer, expected[number][name], frame)
            # Half of the last digit that the file holds.
            np.testing.assert_allclose(positions[index], place, atol=5e-4)
            if number == 292:
                assert chosen.atoms.resname[index] == "HSE"


def test_ver163_a_frame_without_one_of_the_atoms_is_refused(tmp_path: Path) -> None:
    short = {name: at for name, at in SERINE.items() if name != "OG"}
    lacking: Residues = (FIRST[0], ("SER", short), FIRST[2])
    frames = [_write(tmp_path / "1.pqr", FIRST, 0), _write(tmp_path / "2.pqr", lacking, 1)]
    with pytest.raises(InvalidValueError, match="lacks the atom OG of residue 291 of chain A"):
        write_structure(frames, tmp_path / "own.pdb")
    assert not (tmp_path / "own.pdb").exists()


def test_ver163_the_order_check_names_the_residue_whose_atoms_stand_under_wrong_names(
    tmp_path: Path,
) -> None:
    structure = _write(tmp_path / "named.pdb", FIRST, 0, charges=False)
    assert misnamed(_write(tmp_path / "1.pqr", FIRST, 0), structure) == {}
    found = misnamed(_write(tmp_path / "2.pqr", SECOND, 1), structure)
    assert set(found) == {(chr(ord("A") + protomer), 292) for protomer in range(12)}
    assert found["C", 292] == (
        Renamed("CG", "ND1"),
        Renamed("ND1", "CG"),
        Renamed("CD2", "NE2"),
        Renamed("NE2", "CD2"),
        Renamed("HE2", "HD1"),
    )


def test_val16_a_column_is_solved_at_the_points_that_its_note_registers() -> None:
    at = {(key.concentration_M, round(1e3 * key.bias_V)) for run in RUNS for key in run.solves()}
    ends = [(salt, bias) for salt in (0.05, 3.0) for bias in (-200, -150, 0, 150, 200)]
    assert at == {*ends, *((0.5, bias) for bias in (-150, 0, 50, 150))}
    assert len(at) == 14
