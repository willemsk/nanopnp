from __future__ import annotations

import math
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from nanopnp.charge.dielectric import _inside
from nanopnp.charge.fields import ChargeFieldError
from nanopnp.charge.kernel import volume_density
from nanopnp.density.radii import resolve_protonated_radii, resolve_radii
from nanopnp.gui.geometry import ProfileEditor
from nanopnp.gui.web.molview import Isosurfaces, first_frame_pdb, overlaid, scene, wedge_planes
from nanopnp.io.case import Density
from nanopnp.plot.data import (
    REACH_WIDTHS,
    DensityAtoms,
    ResidueAtoms,
    ResidueCharges,
    ResidueCopies,
    charge_volumes,
    inside_outline,
)
from nanopnp.plot.data import residues as residues_part
from nanopnp.structure.ensemble import PAYLOAD_NAME as ENSEMBLE_PAYLOAD
from nanopnp.structure.ensemble import AlignedEnsemble
from nanopnp.structure.protonated import ProtonationTable

SHARPNESS = 0.5

# One residue per chain: GLU 12 carries -1 e on OE1, LYS 30 +1 e on NZ; the CA atoms are neutral.
# Each chain's copy sits at its own azimuth and at a slightly different (r, z), so a sum over the
# copies is not a multiple of one copy's value.
_ATOMS = (
    ("GLU", 12, "CA", 0.0, 2.6, 0.8),
    ("GLU", 12, "OE1", -1.0, 3.0, 1.0),
    ("LYS", 30, "CA", 0.0, 4.4, -1.2),
    ("LYS", 30, "NZ", 1.0, 4.0, -1.0),
)
_NUDGE = {0: (0.0, 0.0), 1: (0.05, 0.02), 2: (-0.04, -0.03)}


def _table(
    chains: tuple[str, ...],
    *,
    frames: int = 2,
    header: dict | None = None,
    atoms: tuple[tuple[str, int, str, float, float, float], ...] = _ATOMS,
) -> ProtonationTable:
    rows = []
    for frame in range(frames):
        for unit, chain in enumerate(chains):
            phi = 2.0 * math.pi * unit / len(chains) + 0.1 * frame
            dr, dz = _NUDGE[unit % 3]
            for resname, resid, name, charge, r, z in atoms:
                rr, zz = r + dr + 0.01 * frame, z + dz - 0.01 * frame
                rows.append(
                    (
                        chain,
                        resid,
                        resname,
                        name,
                        charge,
                        rr * math.cos(phi),
                        rr * math.sin(phi),
                        zz,
                    )
                )
    per_frame = len(rows) // frames
    residues = list(dict.fromkeys((c, resid, resname) for c, resid, resname, *_ in rows))
    return ProtonationTable(
        frame_offsets=np.arange(frames + 1) * per_frame,
        positions_nm=np.array([row[5:] for row in rows], dtype=np.float64),
        charge_e=np.array([row[4] for row in rows], dtype=np.float64),
        radius_nm=np.full(len(rows), 0.15),
        name=np.array([row[3] for row in rows]),
        resname=np.array([row[2] for row in rows]),
        chain=np.array([row[0] for row in rows]),
        resid=np.array([row[1] for row in rows]),
        icode=np.array([""] * len(rows)),
        residue_chain=np.array([c for c, _, _ in residues]),
        residue_resid=np.array([r for _, r, _ in residues]),
        residue_icode=np.array([""] * len(residues)),
        residue_name=np.array([n for _, _, n in residues]),
        residue_charge_e=np.zeros((frames, len(residues))),
        tautomer=np.full((frames, len(residues)), ""),
        expected_charge_e=np.zeros((frames, len(residues))),
        unapplied=np.zeros((frames, len(residues)), dtype=bool),
        group_residue=np.zeros(0, dtype=int),
        group_type=np.zeros(0),
        group_label=np.zeros(0),
        group_pka=np.zeros((frames, 0)),
        header=header or {},
    )


def _structure(units: list[str], n: int, *, payload: dict | None = None) -> SimpleNamespace:
    chains = [c for unit in units for c in unit.split("+")]
    return SimpleNamespace(
        summary={"n": n, "chains_cyclic_order": units, "chains_file_order": chains},
        payload=payload or {},
    )


def _resolved(shift_nm: float = 0.0, **density: object) -> SimpleNamespace:
    return SimpleNamespace(
        name="meso",
        smearing=SimpleNamespace(sharpness=SHARPNESS),
        generates_mesh=shift_nm != 0.0,
        membrane=SimpleNamespace(centre_z_nm=shift_nm),
        density=Density(**density),
    )


def _charges(table: ProtonationTable, structure: SimpleNamespace | None) -> ResidueCharges:
    copies = ResidueCopies.of(structure)  # type: ignore[arg-type]
    return ResidueCharges(table, _resolved(), copies)  # type: ignore[arg-type]


def test_ver60_a_points_residues_take_one_call_of_the_kernel(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # A call an atom made the pick at a point wait on Python's loop; the values stand as before.
    table = _table(("A", "B", "C"))
    copies = ResidueCopies.of(_structure(["A", "B", "C"], 3))  # type: ignore[arg-type]
    charges = ResidueCharges(table, _resolved(0.7), copies)  # type: ignore[arg-type]
    before = charges.at(3.0, 0.3)
    calls: list[int] = []

    def counted(*args: object) -> np.ndarray:
        calls.append(1)
        return volume_density(*args)  # type: ignore[arg-type]

    monkeypatch.setattr(residues_part, "volume_density", counted)
    after = charges.at(3.0, 0.3)
    assert len(calls) == 1
    assert after == before
    assert before


def test_ver60_a_point_names_a_cn_residue_once_its_value_the_copies_sum() -> None:
    table = _table(("A", "B", "C"))
    shift = 0.7
    copies = ResidueCopies.of(_structure(["A", "B", "C"], 3))  # type: ignore[arg-type]
    charges = ResidueCharges(table, _resolved(shift), copies)  # type: ignore[arg-type]
    rows = np.flatnonzero(table.charge_e != 0.0)
    positions = table.positions_nm[rows]
    # The map is in the model frame, stage 1's shifted down by the membrane's centre.
    r_i, z_i = np.hypot(positions[:, 0], positions[:, 1]), positions[:, 2] - shift
    glu = rows[table.resname[rows] == "GLU"]
    for r, z in ((3.0, 1.0 - shift), (3.1, 0.9 - shift)):
        found = dict(charges.at(r, z))
        assert next(key for key, _ in charges.at(r, z)) == "A:12"
        assert set(found) <= {"A:12", "A:30"}
        # The third route: every copy's q / frames times the closed-form kernel, summed by hand.
        expected = sum(
            float(table.charge_e[i])
            / table.frames
            * float(
                volume_density(
                    np.array(r), np.array(z), r_i[rows == i][0], z_i[rows == i][0], SHARPNESS * 0.15
                )
            )
            for i in glu
        )
        assert found["A:12"] == pytest.approx(expected, rel=1e-12)
    assert charges.residues() == [
        ("A:12", "GLU", pytest.approx(-1.0, rel=1e-12), 3),
        ("A:30", "LYS", pytest.approx(1.0, rel=1e-12), 3),
    ]
    assert len(charges.markers("B:12")) == 3 * table.frames
    assert charges.markers("B:12") == charges.markers("A:12")
    assert sorted(z for _, z, _ in charges.markers("A:12")) == pytest.approx(
        sorted(z_i[np.isin(rows, glu)]), abs=1e-12
    )
    # The outlines are in stage 1's frame, and so are the atoms an edit is read against.
    assert np.array_equal(ResidueAtoms(table).z_nm, table.positions_nm[:, 2])
    assert charges.copies("C:12") == ("A:12", "B:12", "C:12")
    assert "C:30" in charges


def _direct(table: ProtonationTable, r: float, z: float) -> tuple[float, float]:
    # Every charged atom's q / frames times the closed-form kernel, and the bound on those the
    # probe's reach leaves out.
    width = SHARPNESS * 0.15
    rows = np.flatnonzero(table.charge_e != 0.0)
    positions = table.positions_nm[rows]
    r_i, z_i = np.hypot(positions[:, 0], positions[:, 1]), positions[:, 2]
    q = table.charge_e[rows] / table.frames
    density = float(np.sum(q * volume_density(np.array(abs(r)), np.array(z), r_i, z_i, width)))
    far = (np.abs(r_i - abs(r)) >= REACH_WIDTHS * width) | (np.abs(z_i - z) >= REACH_WIDTHS * width)
    bound = float(np.sum(np.abs(q[far]))) * math.pi**-1.5 * width**-3 * math.exp(-16.0)
    return density, bound


def test_ver117_probe_rows_and_others_sum_to_the_density_of_every_atom() -> None:
    table = _table(("A", "B", "C"))
    charges = _charges(table, None)
    probe = charges.probe(3.0, 1.0, n=2)
    assert len(probe.rows) == 2
    assert probe.others_e_nm3 != 0.0, "the third copy of GLU 12 must fall to Others"
    summed = math.fsum([value for _, value, _ in probe.rows] + [probe.others_e_nm3])
    assert summed == pytest.approx(probe.density_e_nm3, rel=1e-12)
    density, bound = _direct(table, 3.0, 1.0)
    assert abs(probe.density_e_nm3 - density) <= bound


def test_ver117_probe_ranks_by_size_and_at_gives_its_first_rows() -> None:
    charges = _charges(_table(("A", "B", "C")), None)
    probe = charges.probe(3.02, 0.99, n=3)
    sizes = [abs(value) for _, value, _ in probe.rows]
    assert sizes == sorted(sizes, reverse=True)
    assert charges.at(3.02, 0.99, n=2) == [(key, value) for key, value, _ in probe.rows[:2]]


def test_ver117_probe_shares_stay_within_one_where_charges_cancel() -> None:
    atoms = (("GLU", 12, "OE1", -1.0, 3.0, 1.0), ("LYS", 30, "NZ", 1.0, 3.0, 1.05))
    table = _table(("A",), frames=1, atoms=atoms)
    probe = _charges(table, None).probe(3.0, 1.025)
    shares = [share for _, _, share in probe.rows]
    magnitude = math.fsum(abs(value) for _, value, _ in probe.rows)
    assert abs(probe.density_e_nm3) < 0.05 * magnitude, "the two residues must nearly cancel"
    assert all(share is not None and 0.0 <= share <= 1.0 for share in shares)
    assert probe.others_share is not None
    assert math.fsum([*shares, probe.others_share]) == pytest.approx(1.0, abs=1e-12)  # type: ignore[list-item]
    density, bound = _direct(table, 3.0, 1.025)
    assert abs(probe.density_e_nm3 - density) <= bound


def test_ver117_probe_at_negative_r_reads_as_at_r() -> None:
    charges = _charges(_table(("A", "B", "C")), None)
    mirrored, probe = charges.probe(-3.0, 1.0), charges.probe(3.0, 1.0)
    assert mirrored.rows == probe.rows
    assert mirrored.density_e_nm3 == probe.density_e_nm3
    assert mirrored.r_nm == -3.0


def test_ver60_under_c1_each_chains_residue_stands_alone() -> None:
    table = _table(("A", "B", "C"))
    for structure in (None, _structure(["A", "B", "C"], 1)):
        charges = _charges(table, structure)
        assert {key for key, *_ in charges.residues()} == {
            f"{c}:{n}" for c in "ABC" for n in (12, 30)
        }
        assert {copies for *_, copies in charges.residues()} == {1}
        assert len(charges.markers("B:12")) == table.frames


def test_ver60_segment_chains_are_named_as_the_pqr_writes_them() -> None:
    chains = ("PROA", "PROB", "PROC")
    letters = {"PROA": "A", "PROB": "B", "PROC": "C"}
    table = _table(chains, header={"chains": letters})
    alone = _charges(table, _structure(list(chains), 1))
    assert {key for key, *_ in alone.residues()} == {f"{c}:{n}" for c in "ABC" for n in (12, 30)}
    together = ResidueCharges(
        table,
        _resolved(),  # type: ignore[arg-type]
        ResidueCopies.of(_structure(list(chains), 3), letters),  # type: ignore[arg-type]
    )
    assert [(key, copies) for key, _, _, copies in together.residues()] == [
        ("A:12", 3),
        ("A:30", 3),
    ]
    # The molecule Mol* reads names the chains by the same characters.
    written = {line[21] for line in first_frame_pdb(table).splitlines() if line.startswith("ATOM")}
    assert written == {"A", "B", "C"}


def test_ver60_hetero_units_group_by_their_position_in_the_unit() -> None:
    copies = ResidueCopies.of(_structure(["A+B", "C+D", "E+F"], 3))  # type: ignore[arg-type]
    assert copies.group("D:7") == "B:7"
    assert copies.copies("E:7") == ("A:7", "C:7", "E:7")
    # Units that number other than n are not read as copies.
    assert ResidueCopies.of(_structure(["A", "B"], 3)).group("B:7") == "B:7"  # type: ignore[arg-type]


def _lacking(table: ProtonationTable, missing: set[tuple[str, int]]) -> ProtonationTable:
    # The table less the residues ``missing`` names, each as (chain, resid), in every frame.
    kept = np.array(
        [(str(c), int(r)) not in missing for c, r in zip(table.chain, table.resid, strict=True)]
    )
    held = np.array(
        [
            (str(c), int(r)) not in missing
            for c, r in zip(table.residue_chain, table.residue_resid, strict=True)
        ]
    )
    per_frame = int(kept[table.frame_slice(0)].sum())
    arrays = {key: getattr(table, key) for key in ProtonationTable.ARRAYS}
    for key in ("positions_nm", "charge_e", "radius_nm", "name", "resname", "chain", "resid"):
        arrays[key] = arrays[key][kept]
    arrays["icode"] = arrays["icode"][kept]
    for key in ("residue_chain", "residue_resid", "residue_icode", "residue_name"):
        arrays[key] = arrays[key][held]
    for key in ("residue_charge_e", "tautomer", "expected_charge_e", "unapplied"):
        arrays[key] = arrays[key][:, held]
    arrays["frame_offsets"] = np.arange(table.frames + 1) * per_frame
    return ProtonationTable(**arrays, header={})


def test_ver60_a_residue_its_first_unit_lacks_is_named_by_its_first_present_copy(
    tmp_path: Path,
) -> None:
    # Hetero units A+B, C+D, E+F: GLU 12 is missing from A, LYS 30 from B and D.
    units = ["A+B", "C+D", "E+F"]
    table = _lacking(_table(tuple("ABCDEF"), frames=1), {("A", 12), ("B", 30), ("D", 30)})
    copies = ResidueCopies.of(_structure(units, 3))  # type: ignore[arg-type]
    charges = ResidueCharges(table, _resolved(), copies)  # type: ignore[arg-type]
    atoms = ResidueAtoms(table, copies)
    expected = {"C:12", "B:12", "A:30", "F:30"}

    assert {key for key, *_ in charges.residues()} == expected
    assert charges.group("A:12") == "C:12"
    assert charges.group("B:30") == "F:30"
    assert charges.copies("E:12") == ("C:12", "E:12")
    assert {atoms.group(key) for key in ("A:12", "C:12", "B:12", "D:30", "A:30")} == expected
    assert atoms.copies("F:30") == ("F:30",)
    assert len(atoms.markers("E:12")) == 2 * 2
    ensemble = AlignedEnsemble(
        positions_nm=table.positions_nm.reshape(1, -1, 3).astype(np.float32),
        element=np.array([str(n)[0] for n in table.name]),
        name=table.name,
        resname=table.resname,
        resid=table.resid,
        icode=table.icode,
        chain=table.chain,
        header={},
    )
    structure = _structure(
        units, 3, payload={ENSEMBLE_PAYLOAD: ensemble.write(tmp_path / "ensemble.npz")}
    )
    protonation = SimpleNamespace(payload={"protonation": table.write(tmp_path / "table.npz")})
    for mode in ("protonated", "as_loaded"):
        density = DensityAtoms.of(
            _resolved(atoms=mode, sharpness=DENSITY_SHARPNESS),  # type: ignore[arg-type]
            structure,  # type: ignore[arg-type]
            protonation,  # type: ignore[arg-type]
        )
        assert {key for key, _ in density.nearest(3.0, 0.0, n=10)} == expected


_SQUARE = np.array([(1.0, -2.0), (5.0, -2.0), (5.0, 2.0), (1.0, 2.0)])


def _in_triangle(points: np.ndarray, a: tuple, b: tuple, c: tuple) -> np.ndarray:
    def side(p: np.ndarray, q: tuple, r: tuple) -> np.ndarray:
        return (p[:, 0] - r[0]) * (q[1] - r[1]) - (q[0] - r[0]) * (p[:, 1] - r[1])

    d1, d2, d3 = side(points, a, b), side(points, b, c), side(points, c, a)
    return ~(((d1 < 0) | (d2 < 0) | (d3 < 0)) & ((d1 > 0) | (d2 > 0) | (d3 > 0)))


def _scattered(count: int) -> ProtonationTable:
    rng = np.random.default_rng(7)
    r = rng.uniform(0.0, 8.0, count)
    z = rng.uniform(-3.0, 3.0, count)
    phi = rng.uniform(0.0, 2.0 * math.pi, count)
    table = _table(("A",), frames=1)
    names = np.array([f"C{i % 9}" for i in range(count)])
    return ProtonationTable(
        **{
            **{key: getattr(table, key) for key in ProtonationTable.ARRAYS},
            "frame_offsets": np.array([0, count]),
            "positions_nm": np.column_stack([r * np.cos(phi), r * np.sin(phi), z]),
            "charge_e": rng.choice([-0.5, 0.25], count),
            "radius_nm": np.full(count, 0.15),
            "name": names,
            "resname": np.array(["ALA"] * count),
            "chain": np.array(["A"] * count),
            "resid": np.arange(count) // 4,
            "icode": np.array([""] * count),
        },
        header={},
    )


def test_ver60_an_edit_moves_exactly_the_atoms_its_cut_holds_each_way() -> None:
    table = _scattered(4000)
    atoms = ResidueAtoms(table)
    points = np.column_stack([atoms.r_nm, atoms.z_nm])
    key = np.array([f"A:{n}" for n in table.resid.tolist()])

    def tally(moved: dict) -> tuple[dict, dict]:
        return (
            {k: c.atoms for k, c in moved.items()},
            {k: c.charge_e for k, c in moved.items()},
        )

    def expected(mask: np.ndarray) -> tuple:
        atoms_k: dict[str, float] = {}
        charge_k: dict[str, float] = {}
        for k, q in zip(key[mask].tolist(), table.charge_e[mask].tolist(), strict=True):
            atoms_k[k] = atoms_k.get(k, 0.0) + 1.0
            charge_k[k] = charge_k.get(k, 0.0) + q
        return pytest.approx(atoms_k, rel=1e-12), pytest.approx(charge_k, rel=1e-12)

    inward = _SQUARE.copy()
    inward[2] = (3.0, 2.0)
    cut = _in_triangle(points, (5.0, -2.0), (5.0, 2.0), (3.0, 2.0))
    assert cut.any()
    moved = atoms.moved(_SQUARE, inward)
    assert tally(moved.out) == expected(cut)
    assert moved.in_ == {}

    outward = _SQUARE.copy()
    outward[2] = (7.0, 2.0)
    added = _in_triangle(points, (5.0, -2.0), (7.0, 2.0), (5.0, 2.0))
    assert added.any()
    moved = atoms.moved(_SQUARE, outward)
    assert moved.out == {}
    assert tally(moved.in_) == expected(added)

    assert atoms.moved(_SQUARE, _SQUARE.copy()) == type(moved)({}, {})

    editor = ProfileEditor.from_seed([tuple(v) for v in _SQUARE], digest="0" * 64, name="seed")
    editor.move(2, 3.0, 2.0)
    assert np.array_equal(np.array(editor.start), _SQUARE)
    assert tally(atoms.moved(np.array(editor.start), np.array(editor.vertices)).out) == (
        expected(cut)
    )


def test_ver60_moved_atoms_count_per_copy_and_per_frame() -> None:
    table = _table(("A", "B", "C"))
    atoms = ResidueAtoms(table, ResidueCopies.of(_structure(["A", "B", "C"], 3)))  # type: ignore[arg-type]
    # A cut holding every GLU atom and no LYS atom: two atoms of -1 e per copy and per frame.
    before = np.array([(0.0, -5.0), (10.0, -5.0), (10.0, 5.0), (0.0, 5.0)])
    after = np.array([(0.0, -5.0), (10.0, -5.0), (10.0, 0.0), (0.0, 0.0)])
    moved = atoms.moved(before, after)
    assert set(moved.out) == {"A:12"}
    assert moved.out["A:12"].atoms == pytest.approx(2.0, rel=1e-12)
    assert moved.out["A:12"].charge_e == pytest.approx(-1.0, rel=1e-12)
    assert len(atoms.markers("C:12")) == 2 * 3 * table.frames


def test_ver60_inside_outline_is_the_solid_fractions_even_odd_test() -> None:
    loop = np.array([(1.0, -2.0), (5.0, -2.0), (3.0, 0.5), (5.0, 2.0), (1.0, 2.0)])
    r = np.linspace(0.0, 6.0, 61)
    z = np.linspace(-3.0, 3.0, 61)
    rr, zz = np.meshgrid(r, z)
    assert np.array_equal(
        inside_outline(loop, rr.ravel(), zz.ravel()).reshape(rr.shape), _inside(loop, r, z)
    )


DENSITY_SHARPNESS = 0.8


def _density_atoms(tmp_path: Path, mode: str) -> tuple[DensityAtoms, ProtonationTable]:
    table = _table(("A", "B", "C"), frames=2)
    first = table.frame_slice(0)
    ensemble = AlignedEnsemble(
        positions_nm=table.positions_nm.reshape(table.frames, -1, 3).astype(np.float32),
        element=np.array([str(n)[0] for n in table.name[first]]),
        name=table.name[first],
        resname=table.resname[first],
        resid=table.resid[first],
        icode=table.icode[first],
        chain=table.chain[first],
        header={},
    )
    path = ensemble.write(tmp_path / "ensemble.npz")
    protonation = tmp_path / "table.npz"
    table.write(protonation)
    structure = _structure(["A", "B", "C"], 1, payload={ENSEMBLE_PAYLOAD: path})
    return (
        DensityAtoms.of(
            _resolved(atoms=mode, sharpness=DENSITY_SHARPNESS),  # type: ignore[arg-type]
            structure,  # type: ignore[arg-type]
            SimpleNamespace(payload={"protonation": protonation}),  # type: ignore[arg-type]
        ),
        table,
    )


@pytest.mark.parametrize("mode", ["protonated", "as_loaded"])
def test_ver60_a_point_on_an_atom_ranks_its_residue_first(tmp_path: Path, mode: str) -> None:
    atoms, table = _density_atoms(tmp_path, mode)
    # Stage 2's widths: geometry.density.sharpness times the CHARMM radii, as density/stage.py
    # takes them, and not the charge's sharpness times the PQR radii.
    if mode == "protonated":
        radii = resolve_protonated_radii("pdb2pqr_charmm", table).radii_nm
    else:
        first = table.frame_slice(0)
        radii = np.tile(
            resolve_radii(
                "pdb2pqr_charmm",
                resname=table.resname[first],
                atom=table.name[first],
                chain=table.chain[first],
                resid=table.resid[first],
                icode=table.icode[first],
            ).radii_nm,
            table.frames,
        )
    assert np.array_equal(atoms.width_nm, DENSITY_SHARPNESS * radii)
    assert not np.allclose(atoms.width_nm, SHARPNESS * table.radius_nm)
    positions = table.positions_nm
    for i in range(len(positions)):
        r, z = float(np.hypot(*positions[i, :2])), float(positions[i, 2])
        key, distance = atoms.nearest(r, z)[0]
        assert key == f"{table.chain[i]}:{table.resid[i]}"
        # Stage 1 stores its positions in float32.
        assert distance < 1e-5


def _three_atoms() -> ProtonationTable:
    # Three atoms in two frames, the second moved across z.
    table = _table(("A",), frames=1)
    positions = np.array(
        [
            (2.0, 0.5, 1.0),
            (-1.0, 2.5, -0.5),
            (0.3, -0.2, 0.2),
            (2.05, 0.6, 1.0),
            (-1.1, 2.45, -0.5),
            (0.25, -0.15, 0.2),
        ]
    )
    return ProtonationTable(
        **{
            **{key: getattr(table, key) for key in ProtonationTable.ARRAYS},
            "frame_offsets": np.array([0, 3, 6]),
            "positions_nm": positions,
            "charge_e": np.array([1.0, -1.0, 0.5] * 2),
            # Stage 7's widths are 0.15, 0.5 and 0.6 nm: the first is widened to the smoothing.
            "radius_nm": np.array([0.3, 1.0, 1.2] * 2),
            "name": np.array(["OE1", "NZ", "OD1"] * 2),
            "resname": np.array(["GLU", "LYS", "ASP"] * 2),
            "chain": np.array(["A"] * 6),
            "resid": np.array([1, 2, 3] * 2),
            "icode": np.array([""] * 6),
        },
        header={},
    )


def test_ver60_the_overlays_mean_about_the_axis_is_its_3d_charges() -> None:
    table = _three_atoms()
    smoothing = 0.4
    widths = np.maximum(SHARPNESS * table.radius_nm, smoothing)
    assert widths.min() == smoothing
    spacing = widths.min() / 4.0
    # A membrane's shift moves the model frame, and the overlay stays in stage 1's.
    resolved = _resolved(0.7)
    volumes = charge_volumes(table, resolved, spacing_nm=spacing, smoothing_nm=smoothing)  # type: ignore[arg-type]
    x, y, z = volumes.axes_nm()
    assert volumes.full.shape == volumes.revolved.shape == (x.size, y.size, z.size)
    weight = table.charge_e / table.frames

    # Each widened Gaussian at every node, within its reach, summed by hand.
    xx, yy, zz = np.meshgrid(x, y, z, indexing="ij")
    by_hand = np.zeros(xx.shape)
    for i, (x_i, y_i, z_i) in enumerate(table.positions_nm):
        squared = ((xx - x_i) ** 2 + (yy - y_i) ** 2 + (zz - z_i) ** 2) / widths[i] ** 2
        by_hand += np.where(
            squared <= REACH_WIDTHS**2,
            weight[i] * math.pi**-1.5 * widths[i] ** -3 * np.exp(-squared),
            0.0,
        )
    peak = np.abs(by_hand).max()
    np.testing.assert_allclose(volumes.full, by_hand, rtol=1e-12, atol=1e-12 * peak)
    nodes = np.array([(x[60], y[50], z[30]), (x[47], y[47], z[27]), (x[37], y[72], z[20])])
    assert volumes.full_at(nodes) == pytest.approx(
        [volumes.full[60, 50, 30], volumes.full[47, 47, 27], volumes.full[37, 72, 20]], rel=1e-12
    )

    # The closed form of each widened Gaussian's mean about the axis, summed within its reach.
    r_i = np.hypot(table.positions_nm[:, 0], table.positions_nm[:, 1])
    z_i = table.positions_nm[:, 2]
    rr = np.hypot(xx, yy)
    expected = np.zeros(rr.shape)
    for i in range(len(weight)):
        inside = (rr - r_i[i]) ** 2 + (zz - z_i[i]) ** 2 <= (REACH_WIDTHS * widths[i]) ** 2
        expected += np.where(
            inside, weight[i] * volume_density(rr, zz, r_i[i], z_i[i], widths[i]), 0.0
        )
    scale = np.abs(expected).max()
    np.testing.assert_allclose(volumes.revolved, expected, rtol=1e-12, atol=1e-12 * scale)

    # The mean of the 3D sum over the azimuth, a periodic trapezoid, is the revolved value.
    phi = 2.0 * math.pi * np.arange(360) / 360
    centre = x.size // 2
    for ix, iz in (
        (centre + 20, 30),
        (centre + 21, 30),
        (centre + 26, 20),
        (centre + 3, 27),
        (centre + 5, 22),
    ):
        radius, height = float(x[ix]), float(z[iz])
        ring = np.column_stack([radius * np.cos(phi), radius * np.sin(phi), np.full(360, height)])
        mean = float(volumes.full_at(ring).mean())
        assert abs(mean) > 1e-3 * scale
        assert mean == pytest.approx(float(volumes.revolved[ix, centre, iz]), rel=1e-6)

    # Each grid holds the charge per frame; the reach cuts off 5.2e-7 of each 3D Gaussian.
    cell = spacing**3
    net = float(weight.sum())
    assert float(volumes.full.sum()) * cell == pytest.approx(net, rel=1e-6)
    assert float(volumes.revolved.sum()) * cell == pytest.approx(net, rel=1e-6)

    with pytest.raises(ChargeFieldError, match="does not resolve the narrowest kernel"):
        charge_volumes(table, resolved, spacing_nm=0.21, smoothing_nm=smoothing)  # type: ignore[arg-type]


def _kept(clip: dict[str, object]) -> np.ndarray:
    # The viewer drops the half a clip plane's normal points into; `invert` keeps it instead.
    params = clip["params"]
    assert isinstance(params, dict)
    normal = np.asarray(params["normal"], dtype=float)
    return normal if params.get("invert") else -normal


@pytest.mark.parametrize("chains", [2, 7, 12])
def test_ver107_d_one_subunits_wedge_keeps_its_chain_and_drops_its_neighbours(chains: int) -> None:
    centre_deg, half_deg = 37.0, 180.0 / chains
    wedge = wedge_planes(centre_deg - half_deg, centre_deg)
    document = scene(None, structure_url="s.pdb", components=[])
    volume = Isosurfaces(url="v.dx", level=1.0, positive="#0000ff", negative="#ff0000")
    drawn = overlaid(document, [volume], wedge=wedge)
    surfaces = drawn["root"]["children"][-1]["children"][0]["children"][0]["children"]

    def at(azimuth_deg: float) -> np.ndarray:
        return np.array(
            [math.cos(math.radians(azimuth_deg)), math.sin(math.radians(azimuth_deg)), 0]
        )

    for surface in surfaces:
        clips = [child for child in surface["children"] if child["kind"] == "clip"]
        assert len(clips) == 2
        kept = [_kept(clip) for clip in clips]
        assert all(float(k @ at(centre_deg)) > 0 for k in kept)
        assert all(float(k @ at(centre_deg + 0.9 * half_deg)) > 0 for k in kept)
        assert all(float(k @ at(centre_deg - 0.9 * half_deg)) > 0 for k in kept)
        assert any(float(k @ at(centre_deg + 1.1 * half_deg)) < 0 for k in kept)
        assert any(float(k @ at(centre_deg - 1.1 * half_deg)) < 0 for k in kept)
