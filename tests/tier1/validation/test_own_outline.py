"""VER-163: the structure written from the charge frames, HOLE's text, and the record."""

from __future__ import annotations

import json
import math
from collections.abc import Sequence
from pathlib import Path

import numpy as np
import pytest
from pydantic import ValidationError

from nanopnp.core.errors import InvalidValueError
from nanopnp.structure.read import load_universe, select
from nanopnp_dev import hole
from nanopnp_dev.comparison.cases import CLYA_AS
from nanopnp_dev.comparison.record import read_record, record_file
from nanopnp_dev.comparison.tables import read_tables
from nanopnp_dev.geometry import LocatedLength
from nanopnp_dev.own_outline import (
    COLUMNS,
    RECORD_PATH,
    RECORD_SCHEMA,
    RUNS,
    HoleRadius,
    Inputs,
    Profile,
    Radii,
    Record,
    Renamed,
    Solved,
    beside,
    make_record,
    misnamed,
    read_own_record,
    set_beside,
    text,
    write_structure,
)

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


# HOLE 2.3.2's own text on prepared 2WCD: started in the pore, and where it left it by its wall.
SPHERE = """
 highest radius point found:
  at point   {x:7.3f} {y:7.3f} {z:7.3f}
  closest atom surface   {radius:6.3f}   R00 ATM A  784
  2nd closest surface    15.556   R00 ATM A  672
  found on step  248
 current point:
  at point   -0.161   0.164 -11.000
  closest atom surface   15.555   R00 ATM A  784
  2nd closest surface    15.557   R00 ATM A  672
  found on step  932
  no. of rejections          397
 stored as     0
"""
START = {"x": -0.164, "y": 0.165, "z": -11.0, "radius": 15.556}
ABOVE = {"x": -0.166, "y": 0.166, "z": -10.5, "radius": 15.558}
BELOW = {"x": -0.162, "y": 0.164, "z": -11.5, "radius": 15.571}
OUTSIDE = {"x": -1.620, "y": -37.062, "z": 48.0, "radius": 40.625}
# The lowest and the highest height of the pore, in nm.
PORE = (-1.95, 12.3)


def _text(*spheres: dict[str, float], ending: str = " HOLE: normal completion") -> str:
    return "".join(SPHERE.format(**sphere) for sphere in spheres) + ending


def test_ver163_fr08_the_radius_the_height_and_the_centre_are_read_from_holes_text() -> None:
    # HOLE climbs from its start and then descends, in angstroms, and prints a second point a plane.
    found = hole.read_spheres(_text(START, ABOVE, BELOW), *PORE)
    np.testing.assert_allclose(found.z_nm, [-1.15, -1.10, -1.05], atol=1e-12)
    np.testing.assert_allclose(found.radius_nm, [1.5571, 1.5556, 1.5558], atol=1e-12)
    with pytest.raises(hole.HoleError, match=r"At z = 4\.80 nm .* stands 3\.71 nm off the axis"):
        hole.read_spheres(_text(START, OUTSIDE), *PORE)
    with pytest.raises(hole.HoleError, match="did not complete"):
        hole.read_spheres(_text(START, ending=" ERROR in HOLE setup (s/r HOLSET)"), *PORE)


def test_ver163_a_sphere_off_the_axis_is_refused_inside_the_pore_and_not_below_or_above_it() -> (
    None
):
    # In open water no wall holds HOLE's sphere, so its drift there says nothing of the pore.
    below, above = OUTSIDE | {"z": -20.0}, OUTSIDE | {"z": 124.0}
    found = hole.read_spheres(_text(START, ABOVE, below, above), *PORE)
    np.testing.assert_allclose(found.z_nm, [-2.0, -1.10, -1.05, 12.4], atol=1e-12)
    # Each end of the pore is still inside it.
    for z_nm in PORE:
        with pytest.raises(hole.HoleError, match="off the axis"):
            hole.read_spheres(_text(START, OUTSIDE | {"z": 10 * z_nm}), *PORE)
    with pytest.raises(hole.HoleError, match="found no sphere in the pore"):
        hole.read_spheres(_text(below, above), *PORE)


def test_ver163_a_frame_that_hole_leaves_by_the_wall_starts_again_twice_and_no_more(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # HOLE gives a radius and no error where it has left the pore, and a mean would hide it.
    heights = np.arange(-30, 200) * hole.SAMPLE_NM
    started: list[float] = []
    good: set[float] = {9.0}

    def run(_executable: Path, folder: Path, start_nm: float) -> str:
        assert (folder / "atoms.pdb").read_text().count("ATOM") == 3
        assert (folder / "radii.rad").read_text().count("VDWR") == 2
        started.append(round(start_nm, 9))
        return _text(START, ABOVE) if started[-1] in good else _text(START, OUTSIDE)

    monkeypatch.setattr(hole, "_run", run)
    atoms, radii = np.zeros((2, 3, 3)), np.array([0.2, 0.17, 0.2])
    mean, starts = hole.mean_radius(atoms, radii, heights, -1.1, tmp_path / "hole")
    assert started == [-1.1, 2.0, 9.0] * 2
    np.testing.assert_allclose(starts, [9.0, 9.0])
    reached = np.isfinite(mean)
    np.testing.assert_allclose(heights[reached], [-1.1, -1.05])
    np.testing.assert_allclose(mean[reached], [1.5556, 1.5558])
    started.clear()
    good.clear()
    with pytest.raises(hole.HoleError, match="Frame 1 of 2"):
        hole.mean_radius(atoms, radii, heights, -1.1, tmp_path / "hole")
    assert started == [-1.1, 2.0, 9.0]


@pytest.fixture(scope="module")
def made() -> Record:
    """Return a record whose two columns are the gated leg's own results."""
    gated = read_record(record_file(CLYA_AS))
    points = gated.points()
    column = {
        key: Solved(outcome=points[key].outcome, values=points[key].values)
        for run in RUNS
        for key in run.solves()
    }
    narrow = LocatedLength(value_nm=1.6, z_nm=-1.3)
    return Record(
        schema=RECORD_SCHEMA,
        commits={"gated": gated.commit},
        machine={},
        frames=1,
        hashes={},
        deviations={"geometry.density.atoms": "as_loaded"},
        net_charge_e=-72.0,
        seconds=dict.fromkeys(COLUMNS, 1.0),
        hole_sha256="0",
        starts_nm=(-1.3,),
        narrowest={"outline": narrow, "probe": narrow, "hole": narrow},
        radii=Radii(z_nm=(0.0, 1.0), outline_nm=(2, 2), probe_nm=(2, 2), hole_nm=(2, None)),
        points=beside(dict.fromkeys(COLUMNS, column), points, read_tables(CLYA_AS.folder)),
    )


def test_ver163_val16_each_point_stands_beside_the_values_of_its_own_salt_and_bias(
    made: Record,
) -> None:
    point = next(one for one in made.points if (one.concentration_M, one.bias_V) == (0.5, 0.05))
    # The paper's row at 0.5 M and +50 mV, and the measured current there.
    assert point.published["current_A"] == pytest.approx(243.086e-12, rel=1e-5)
    assert point.measured["measured_A"] == pytest.approx(249.97e-12)
    assert point.gated["current_A"] == point.columns["own"].values["current_A"]
    column = {
        key: Solved(outcome="solved") for run in RUNS[1:] for key in run.solves()
    }  # one salt short
    with pytest.raises(InvalidValueError, match=r"0\.05 M .* is missing"):
        beside(dict.fromkeys(COLUMNS, column), {}, read_tables(CLYA_AS.folder))


def test_ver163_the_record_reads_back_and_takes_no_coordinate_and_no_vertex(
    made: Record, tmp_path: Path
) -> None:
    path = tmp_path / "record.json"
    path.write_text(text(made), encoding="utf-8")
    assert read_own_record(path) == made
    for place in ("radii", "points", None):
        for name in ("vertices", "positions_nm"):
            document = json.loads(text(made))
            held = document if place is None else document[place]
            (held[0] if place == "points" else held)[name] = [[1.0, 2.0]]
            with pytest.raises(ValidationError, match=name):
                Record.model_validate(document)


def test_ver163_results_made_from_another_outline_are_not_recorded(tmp_path: Path) -> None:
    # Inputs made again on a later commit would stand beside the currents of the outline before.
    line = Profile(z_nm=(0.0, 1.0), radius_nm=(2.0, 2.0))
    hashes = {"structure": "s", "contour": "c", "charge": "q"}
    inputs = Inputs(
        commit="abc", hashes=hashes, deviations={}, net_charge_e=-72.0, outline=line, probe=line
    )
    (tmp_path / "inputs.json").write_text(inputs.model_dump_json(), encoding="utf-8")

    def measured(contour: str) -> None:
        found = HoleRadius(
            commit="abc",
            hashes={"structure": "s", "contour": contour},
            program_sha256="0",
            starts_nm=(0.0,),
            radius=line,
        )
        (tmp_path / "hole.json").write_text(found.model_dump_json(), encoding="utf-8")

    def solved(column: str, held: dict[str, str] | None) -> None:
        shard = {
            "schema": "nanopnp/comparison-shard/v0.11",
            "shard": f"own-outline-{column}",
            "commit": "abc",
            "machine": {},
            "size_scale": 1.0,
            "rtol": 1e-6,
            "element_order": 2,
            "seconds": 1.0,
            "rows": [],
        }
        (tmp_path / f"own-outline-{column}.json").write_text(json.dumps(shard), encoding="utf-8")
        if held is not None:
            path = tmp_path / f"own-outline-{column}-inputs.json"
            path.write_text(json.dumps({"hashes": held}), encoding="utf-8")

    measured("before")
    with pytest.raises(InvalidValueError, match="leg hole took another contour"):
        make_record(tmp_path)
    measured("c")
    solved("paper", {"contour": "c"})
    solved("own", None)
    with pytest.raises(InvalidValueError, match="column own does not say which inputs"):
        make_record(tmp_path)
    solved("own", {"contour": "c", "charge": "before"})
    with pytest.raises(InvalidValueError, match="column own took another charge"):
        make_record(tmp_path)
    # What belongs together is taken, and then found to hold no point.
    solved("own", {"contour": "c", "charge": "q"})
    with pytest.raises(InvalidValueError, match="is missing"):
        make_record(tmp_path)


def test_ver163_val16_the_committed_record_stands_beside_the_committed_values() -> None:
    """A record left behind by a new run of the gated leg, or edited by hand, is found here.

    The leg ``gated`` of the tool sets it beside the new run again.
    """
    record = read_own_record()
    assert text(record).encode() == RECORD_PATH.read_bytes()
    gated = read_record(record_file(CLYA_AS))
    keys = [key for run in RUNS for key in run.solves()]
    columns = {
        column: dict(zip(keys, (one.columns[column] for one in record.points), strict=True))
        for column in COLUMNS
    }
    assert record.points == beside(columns, gated.points(), read_tables(CLYA_AS.folder))
    assert record.commits["gated"] == gated.commit

    first = record.points[0]
    behind = record.model_copy(
        update={
            "points": (first.model_copy(update={"gated": {}}), *record.points[1:]),
            "commits": {**record.commits, "gated": "before"},
        }
    )
    assert text(set_beside(behind, gated)) == text(record)
