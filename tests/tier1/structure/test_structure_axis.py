"""VER-48: the Cₙ axis by permutation and the channel's axis, on synthetic assemblies."""

from __future__ import annotations

import hashlib
import json
import logging
import math
import re
from collections.abc import Sequence
from pathlib import Path
from typing import Literal

import numpy as np
import pytest

from nanopnp.core.errors import InvalidValueError, refusal_of
from nanopnp.gui.web.checks import Said, said
from nanopnp.gui.workbench.interface import Look
from nanopnp.structure import cavity
from nanopnp.structure.axis import (
    DISPLACEMENT_BUDGET_NM,
    AxisRecord,
    SymmetryGateError,
    check_z_axis,
    detect_axis,
    frame_rotation,
    gate_axis,
    kabsch,
    measure_axis,
    z_displacement,
)
from tests import TESTS

logger = logging.getLogger(__name__)

ATOMS_PER_CHAIN = 285


def _rotation(axis: np.ndarray, angle: float) -> np.ndarray:
    k = np.asarray(axis, dtype=np.float64) / np.linalg.norm(axis)
    skew = np.array([[0.0, -k[2], k[1]], [k[2], 0.0, -k[0]], [-k[1], k[0], 0.0]])
    return np.eye(3) + math.sin(angle) * skew + (1.0 - math.cos(angle)) * (skew @ skew)


def _protomer(n: int, rng: np.random.Generator, *, isotropic: bool) -> np.ndarray:
    rho = rng.uniform(2.0, 5.0, ATOMS_PER_CHAIN)
    half_wedge = 0.8 * math.pi / n
    phi = rng.uniform(-half_wedge, half_wedge, ATOMS_PER_CHAIN)
    z = rng.uniform(-4.4, 4.4, ATOMS_PER_CHAIN)
    if isotropic:
        z = z - z.mean()
        z *= math.sqrt(np.mean(rho**2) / 2.0 / np.mean(z**2))
    return np.column_stack([rho * np.cos(phi), rho * np.sin(phi), z])


def _assembly(n: int, protomer: np.ndarray) -> np.ndarray:
    return np.stack(
        [protomer @ _rotation(np.array([0, 0, 1.0]), 2 * math.pi * k / n).T for k in range(n)]
    )


def _move(chains: np.ndarray, rotation: np.ndarray, shift: np.ndarray) -> np.ndarray:
    return np.asarray(chains @ rotation.T + shift, dtype=np.float64)


TILT = _rotation(np.array([1.0, 2.0, 0.0]), math.radians(35.0))

OFFSET_NM = np.array([3.0, -1.5, 40.0])


def _line_distance(record: AxisRecord, axis: np.ndarray, point: np.ndarray) -> float:
    offset = point - record.centroid_nm
    return float(np.linalg.norm(offset - (offset @ record.axis) * record.axis))


# FR-02
@pytest.mark.parametrize("n", [7, 8, 12])
def test_ver48_exact_cn_assembly_recovers_its_axis(n: int) -> None:
    rng = np.random.default_rng(48)
    chains = _move(_assembly(n, _protomer(n, rng, isotropic=False)), TILT, OFFSET_NM)
    shuffled = chains[rng.permutation(n)]
    true_axis = TILT @ np.array([0.0, 0.0, 1.0])

    record = measure_axis(shuffled, n)

    assert np.linalg.norm(np.cross(record.axis, true_axis)) <= 1e-9
    assert record.axis @ true_axis > 0.0, "the axis is signed to the file's +z"
    assert _line_distance(record, true_axis, OFFSET_NM) <= 1e-9
    assert abs(record.angle_deg - 360.0 / n) <= 1e-9
    assert record.spacing_error_deg <= 1e-9
    assert abs(record.tilt_deg - 35.0) <= 1e-9
    logger.info(
        "C%d: axis error %.2e deg, offset %.2e nm",
        n,
        math.degrees(math.asin(min(1.0, float(np.linalg.norm(np.cross(record.axis, true_axis)))))),
        _line_distance(record, true_axis, OFFSET_NM),
    )


def _principal_axis_nearest(
    points: np.ndarray, target: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    centroid = points.mean(axis=0)
    _, vectors = np.linalg.eigh(np.cov((points - centroid).T))
    best = vectors[:, int(np.argmax(np.abs(vectors.T @ target)))]
    return (best if best @ target >= 0 else -best), centroid


def test_ver48_permutation_meets_the_budget_where_principal_axes_do_not() -> None:
    n = 12
    rng = np.random.default_rng(20260925)
    ideal = _assembly(n, _protomer(n, rng, isotropic=True))
    noisy = ideal + rng.normal(0.0, 0.02, ideal.shape)
    moved = _move(noisy, TILT, OFFSET_NM)

    record = measure_axis(moved, n)
    axis = TILT.T @ record.axis
    point = TILT.T @ (record.centroid_nm - OFFSET_NM)
    extent = (float(noisy[..., 2].min()), float(noisy[..., 2].max()))
    permutation = z_displacement(axis, point, extent)

    flat = moved.reshape(-1, 3)
    principal, centroid = _principal_axis_nearest(flat, TILT @ np.array([0.0, 0.0, 1.0]))
    principal_axes = z_displacement(TILT.T @ principal, TILT.T @ (centroid - OFFSET_NM), extent)

    logger.info(
        "sigma 0.02 nm: permutation %.4f nm (tilt %.4f deg, offset %.4f nm); principal axes "
        "%.4f nm (tilt %.3f deg)",
        permutation.displacement_nm,
        permutation.tilt_deg,
        permutation.offset_nm,
        principal_axes.displacement_nm,
        principal_axes.tilt_deg,
    )
    assert permutation.displacement_nm <= DISPLACEMENT_BUDGET_NM
    assert principal_axes.displacement_nm > DISPLACEMENT_BUDGET_NM


def _six_by_two() -> np.ndarray:
    rng = np.random.default_rng(6)
    base = _protomer(12, rng, isotropic=False)
    upper = base + np.array([0.0, 0.0, 2.5])
    lower = base - np.array([0.0, 0.0, 2.5])
    pair = [upper, lower]
    turn = _rotation(np.array([0.0, 0.0, 1.0]), math.pi / 3)
    return np.stack([pair[k % 2] @ np.linalg.matrix_power(turn, k // 2).T for k in range(12)])


def _dihedral() -> np.ndarray:
    rng = np.random.default_rng(12)
    base = _protomer(12, rng, isotropic=False) + np.array([0.0, 0.0, 1.5])
    z = np.array([0.0, 0.0, 1.0])
    chains = []
    for k in range(12):
        azimuth = 2 * math.pi * k / 12
        chain = base @ _rotation(z, azimuth).T
        if k % 2:
            chain = (
                chain @ _rotation(np.array([math.cos(azimuth), math.sin(azimuth), 0.0]), math.pi).T
            )
        chains.append(chain)
    return np.stack(chains)


def _unturned_ring() -> np.ndarray:
    rng = np.random.default_rng(12)
    base = _protomer(12, rng, isotropic=False)
    centre = base.mean(axis=0)
    z = np.array([0.0, 0.0, 1.0])
    return np.stack(
        [
            (base - centre) @ _rotation(z, 0.25 * 2 * math.pi * k / 12).T
            + _rotation(z, 2 * math.pi * k / 12) @ centre
            for k in range(12)
        ]
    )


def _cn(n: int, rotation: np.ndarray | None = None, shift: np.ndarray | None = None) -> np.ndarray:
    chains = _assembly(n, _protomer(n, np.random.default_rng(n), isotropic=False))
    return _move(
        chains,
        np.eye(3) if rotation is None else rotation,
        np.zeros(3) if shift is None else shift,
    )


# QR-12
@pytest.mark.parametrize(
    ("build", "n", "measured", "low", "high"),
    [
        # A 6 x 2 arrangement has azimuth gaps of 0 and 60 degrees, far outside 7.5 degrees.
        pytest.param(
            _six_by_two,
            12,
            r"Azimuthal spacing gate: .* It is (\d+\.\d+) degrees from the nominal",
            7.5,
            360.0,
            id="six-by-two-spacing",
        ),
        pytest.param(
            _dihedral,
            12,
            r"Azimuthal spacing gate: .* It is (\d+\.\d+) degrees from the nominal",
            7.5,
            360.0,
            id="dihedral-spacing",
        ),
        pytest.param(
            _unturned_ring,
            12,
            r"Rotation-angle gate: .* turn of (\d+\.\d+) degrees",
            27.0,
            29.0,
            id="unturned-ring-angle",
        ),
        pytest.param(
            lambda: _cn(12, _rotation(np.array([1.0, 0.0, 0.0]), math.radians(30.0))),
            12,
            r"Orientation gate: the detected axis is (\d+\.\d+) degrees from the file's z",
            29.995,
            30.005,
            id="tilted-30-orientation",
        ),
    ],
)
def test_ver48_gates_fire(build: object, n: int, measured: str, low: float, high: float) -> None:
    chains = build()  # type: ignore[operator]
    with pytest.raises(SymmetryGateError) as raised:
        detect_axis(chains, n)
    message = str(raised.value)
    logger.info("%s", message)
    found = re.search(measured, message)
    assert found is not None, message
    if low or high:
        assert low <= float(found.group(1)) <= high, message


def test_ver48_axis_z_beyond_the_budget_is_refused() -> None:
    outside = _cn(12, shift=np.array([0.02, 0.0, 0.0]))
    record = detect_axis(outside, 12)
    extent = (float(outside[..., 2].min()), float(outside[..., 2].max()))
    with pytest.raises(SymmetryGateError) as raised:
        check_z_axis(record, extent)
    message = str(raised.value)
    assert "displacement gate" in message
    assert "0.0200 nm" in message
    assert "tilt 0.000 degrees" in message
    assert "offset 0.0200 nm" in message

    inside = _cn(12, shift=np.array([0.0, 0.005, 0.0]))
    found = check_z_axis(detect_axis(inside, 12), extent)
    assert abs(found.displacement_nm - 0.005) <= 1e-12


# FR-01
def test_ver48_kabsch_matches_mdanalysis() -> None:
    from MDAnalysis.analysis.align import rotation_matrix

    rng = np.random.default_rng(1)
    reference = rng.normal(0.0, 2.0, (285, 3))
    rotation = _rotation(rng.normal(size=3), 1.234)
    mobile = (reference - reference.mean(axis=0)) @ rotation.T + np.array([4.0, -2.0, 9.0])
    mobile += rng.normal(0.0, 0.05, mobile.shape)

    fit = kabsch(mobile, reference)
    theirs, _ = rotation_matrix(mobile - mobile.mean(axis=0), reference - reference.mean(axis=0))

    assert np.max(np.abs(fit.rotation - np.asarray(theirs))) <= 1e-12
    assert np.linalg.det(fit.rotation) == pytest.approx(1.0, abs=1e-12)


def test_ver48_kabsch_never_returns_a_reflection() -> None:
    rng = np.random.default_rng(2)
    reference = rng.normal(size=(50, 3))
    mirrored = reference * np.array([1.0, 1.0, -1.0])
    assert np.linalg.det(kabsch(mirrored, reference).rotation) == pytest.approx(1.0, abs=1e-12)


def test_ver48_the_frame_puts_the_axis_on_z_and_keeps_the_axial_coordinate() -> None:
    rotation = _rotation(np.array([1.0, -1.0, 0.0]), math.radians(6.0))
    chains = _cn(12, rotation, np.array([0.7, -0.4, 3.0]))[
        np.array([3, 0, 7, 1, 11, 2, 5, 4, 6, 10, 9, 8])
    ]
    record = detect_axis(chains, 12)
    q = frame_rotation(record, chains[0].mean(axis=0))
    moved = (chains - record.foot_nm) @ q.T

    assert np.allclose(q @ record.axis, [0.0, 0.0, 1.0], atol=1e-14)
    assert np.allclose(moved[..., 2], chains @ record.axis, atol=1e-12)
    first = moved[0].mean(axis=0)
    assert abs(first[1]) <= 1e-12
    assert first[0] > 0.0
    again = detect_axis(moved, 12)
    assert np.linalg.norm(np.cross(again.axis, [0.0, 0.0, 1.0])) <= 1e-12
    assert np.hypot(*again.foot_nm[:2]) <= 1e-12
    phi = np.degrees(np.arctan2(moved[..., 1].mean(axis=1), moved[..., 0].mean(axis=1)))
    assert np.allclose(np.mod(np.diff(phi[list(record.order)]), 360.0), 30.0, atol=1e-9)


RING_CENTRE_A = (5.0, -3.0, 12.0)


def _ring_atoms(*, n: int = 8, residues: int = 40, turned_deg: float = 160.0) -> list[str]:
    # A C_n ring of C-alpha, wider at its +z end, then turned about (1, 1, 0) and moved off the
    # origin.
    height = np.linspace(-60.0, 60.0, residues)
    radius = 30.0 + 0.25 * height
    wobble = 0.3 * np.sin(np.arange(residues))
    tilt = _rotation(np.array([1.0, 1.0, 0.0]), math.radians(turned_deg))
    lines = []
    for chain in range(n):
        phi = 2.0 * math.pi * chain / n + wobble
        ring = np.column_stack([radius * np.cos(phi), radius * np.sin(phi), height])
        for residue, (x, y, z) in enumerate(ring @ tilt.T + RING_CENTRE_A, start=1):
            serial = chain * residues + residue
            lines.append(
                f"ATOM  {serial:5d}  CA  ALA {chr(65 + chain)}{residue:4d}    "
                f"{x:8.3f}{y:8.3f}{z:8.3f}  1.00  0.00           C"
            )
    return lines


def _tilted_ring_pdb(path: Path, *, n: int = 8, residues: int = 40) -> None:
    # Turned 160 degrees, so the file's +z points at the narrow end.
    path.write_text("\n".join([*_ring_atoms(n=n, residues=residues), "END", ""]))


def opm_pdb(turned_deg: float = 2.0) -> bytes:
    # A file as OPM writes one: the pore placed in its membrane, whose centre is z = 0, then a
    # water, and the membrane's two planes drawn in atoms of the residue DUM.
    others = [
        "HETATM  321  O   HOH A 100      44.203  -1.000  48.078  1.00 54.78      A    O  ",
        "HETATM  322  N   DUM   322      48.000  10.000 -15.400                          ",
        "HETATM  323  O   DUM   323      48.000  10.000  15.400                          ",
    ]
    remark = f"{'REMARK      1/2 of bilayer thickness:   15.4':80}"
    text = "\n".join([remark, *_ring_atoms(turned_deg=turned_deg), *others, ""])
    return text.encode("ascii")


def assembly_cif(path: Path, names: Sequence[str], *, residues: int = 40) -> Path:
    # The tilted ring as an mmCIF file whose chains carry the names given, as the file of a
    # biological assembly names its copies.
    import gemmi

    ring = path.with_suffix(".pdb")
    _tilted_ring_pdb(ring, n=len(names), residues=residues)
    structure = gemmi.read_structure(str(ring))
    ring.unlink()
    for chain, name in zip(structure[0], names, strict=True):
        chain.name = name
    structure.setup_entities()
    structure.make_mmcif_document().write_file(str(path))
    return path


@pytest.mark.parametrize("cis_end", ["wider", "narrower"])
def test_orient_pore_puts_a_tilted_ring_on_z_with_the_named_end_cis(
    cis_end: str, tmp_path: Path
) -> None:
    # FR-37: a sign lost would put the wrong mouth cis, and stage 1's gate would not see it.
    pytest.importorskip("MDAnalysis")
    import MDAnalysis as mda  # noqa: N813 - the alias the library documents

    from nanopnp.structure import orient_pore

    source = tmp_path / "ring.pdb"
    _tilted_ring_pdb(source)
    kwargs = {"cis_end": cis_end, "registration_residues": (5, 30), "centroid_z_nm": 5.655}
    first = orient_pore(source, **kwargs, out=tmp_path / "first.pdb")  # type: ignore[arg-type]
    second = orient_pore(source, **kwargs, out=tmp_path / "second.pdb")  # type: ignore[arg-type]
    assert first.read_bytes() == second.read_bytes()

    calpha = mda.Universe(str(first)).select_atoms("name CA")
    positions = calpha.positions.astype(np.float64) / 10.0
    _, vectors = np.linalg.eigh(np.cov(positions.T))
    axis = vectors[:, 2]
    assert math.degrees(math.acos(min(1.0, abs(axis[2])))) < 0.5
    radius = np.hypot(positions[:, 0], positions[:, 1])
    top = radius[positions[:, 2] > np.quantile(positions[:, 2], 0.8)].mean()
    bottom = radius[positions[:, 2] < np.quantile(positions[:, 2], 0.2)].mean()
    assert (top > bottom) == (cis_end == "wider")
    anchor = calpha.select_atoms("resid 5:30").positions.astype(np.float64).mean(axis=0) / 10.0
    np.testing.assert_allclose(anchor, [0.0, 0.0, 5.655], atol=1e-3)


def test_orient_pore_takes_a_typed_axis_as_given_and_refuses_a_zero_one(tmp_path: Path) -> None:
    # A typed axis the estimate overrode, or a zero vector normalised to nan, would orient the
    # pore about the wrong line without a word.
    pytest.importorskip("MDAnalysis")
    import MDAnalysis as mda  # noqa: N813 - the alias the library documents

    from nanopnp.structure import orient_pore

    source = tmp_path / "ring.pdb"
    _tilted_ring_pdb(source)
    ring_axis = _rotation(np.array([1.0, 1.0, 0.0]), math.radians(160.0)) @ [0.0, 0.0, 1.0]
    out = orient_pore(source, cis_end="wider", axis=tuple(3.0 * ring_axis), out=tmp_path / "o.pdb")  # type: ignore[arg-type]

    record = json.loads(out.with_suffix(".prepare.json").read_text())
    assert record["method"] == "typed"
    np.testing.assert_allclose(np.abs(record["axis"]), np.abs(ring_axis), atol=1e-12)
    assert np.linalg.norm(record["axis"]) == pytest.approx(1.0, abs=1e-12)
    positions = mda.Universe(str(out)).select_atoms("name CA").positions.astype(np.float64)
    _, vectors = np.linalg.eigh(np.cov(positions.T))
    assert math.degrees(math.acos(min(1.0, abs(vectors[2, 2])))) < 0.5
    with pytest.raises(InvalidValueError, match="not all zero"):
        orient_pore(source, cis_end="wider", axis=(0.0, 0.0, 0.0), out=tmp_path / "z.pdb")


def test_orient_pore_takes_the_channel_where_no_covariance_axis_stands_apart(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A refusal would leave such a pore unpreparable, and a covariance axis taken from an even
    # spread would turn the pore about a line through its wall.
    pytest.importorskip("MDAnalysis")
    import MDAnalysis as mda  # noqa: N813 - the alias the library documents

    from nanopnp.structure import orient, orient_pore

    # Two clusters far outside the wall give the covariance three evenly spaced eigenvalues.
    rng = np.random.default_rng(516)
    wall = _wall(8, half_nm=2.5, per_chain=150)
    groups = [wall[150 * k : 150 * (k + 1)] for k in range(8)]
    groups += [np.array([9.0, 0.0, 0.0]) + rng.normal(0.0, 0.2, (25, 3))]
    groups += [np.array([0.0, 9.0, 0.0]) + rng.normal(0.0, 0.2, (12, 3))]
    tilt = _rotation(np.array([1.0, 2.0, 0.0]), math.radians(20.0))
    lines = []
    for chain, group in enumerate(groups):
        for residue, (x, y, z) in enumerate(10.0 * (group @ tilt.T + [0.3, -0.2, 1.0]), start=1):
            serial = len(lines) + 1
            lines.append(
                f"ATOM  {serial:5d}  CA  ALA {chr(65 + chain)}{residue:4d}    "
                f"{x:8.3f}{y:8.3f}{z:8.3f}  1.00  0.00           C"
            )
    source = tmp_path / "wall.pdb"
    source.write_text("\n".join([*lines, "END", ""]))
    calpha = np.array([[float(line[30 + 8 * k : 38 + 8 * k]) for k in range(3)] for line in lines])
    assert orient._distinct_axis(*orient._covariance(calpha)) is None

    # The starts along the two covariance axes across the wall never settle; three iterations
    # show it without the fifty that take a minute.
    monkeypatch.setattr(cavity, "MAX_ITERATIONS", 3)
    out = orient_pore(source, cis_end="wider", out=tmp_path / "oriented.pdb")

    record = json.loads(out.with_suffix(".prepare.json").read_text())
    assert record["method"] == "channel"
    assert abs(record["tilt_deg"] - 20.0) < 0.5
    placed = mda.Universe(str(out)).atoms.positions.astype(np.float64)[: 8 * 150] / 10.0
    assert cavity.channel_axis(placed).tilt_deg < 0.5


def test_prepared_pore_is_keyed_by_the_source_and_the_choices(tmp_path: Path) -> None:
    # A stale prepared file would silently feed an old orientation to every stage after it.
    pytest.importorskip("MDAnalysis")
    from nanopnp.structure import prepared_pore

    source = tmp_path / "ring.pdb"
    _tilted_ring_pdb(source)
    choices = {"cis_end": "wider", "registration_residues": (5, 30), "centroid_z_nm": 5.655}
    first = prepared_pore(source, directory=tmp_path / "kept", **choices)  # type: ignore[arg-type]
    written = first.stat().st_mtime_ns
    assert prepared_pore(source, directory=tmp_path / "kept", **choices) == first  # type: ignore[arg-type]
    assert first.stat().st_mtime_ns == written
    other = prepared_pore(source, directory=tmp_path / "kept", **{**choices, "cis_end": "narrower"})  # type: ignore[arg-type]
    assert other != first
    _tilted_ring_pdb(source, residues=41)
    assert prepared_pore(source, directory=tmp_path / "kept", **choices) not in (first, other)  # type: ignore[arg-type]
    assert sorted(path.name for path in (tmp_path / "kept").iterdir()) == sorted(
        name
        for path in (tmp_path / "kept").glob("ring-*.pdb")
        for name in (path.name, path.with_suffix(".prepare.json").name)
    )


COPIES = ("A", "A-2", "B", "B-2", "C", "C-2", "D", "D-2", "E")


def test_ver116_a_prepare_keeps_every_chain_of_an_assembly_under_one_character(
    tmp_path: Path,
) -> None:
    # A PDB file's chain column holds one character: copies written under their own names read
    # back as one chain, and stage 1 finds no ring.
    pytest.importorskip("MDAnalysis")
    from nanopnp.structure.orient import (
        PreparationRecord,
        orient_pore,
        protein_chains,
        renamed_chains,
    )

    def record_of(written: Path) -> PreparationRecord:
        beside = written.with_suffix(".prepare.json")
        return PreparationRecord.model_validate_json(beside.read_text(encoding="utf-8"))

    source = assembly_cif(tmp_path / "assembly.cif", COPIES)
    assert protein_chains(source) == COPIES
    whole = orient_pore(source, cis_end="wider", out=tmp_path / "whole.pdb")
    names = record_of(whole).chain_names
    assert protein_chains(whole) == tuple("ABCDEFGHI")
    assert tuple(names[each] for each in protein_chains(whole)) == COPIES
    assert renamed_chains("A+B,C+Z", names) == "A+A-2,B+Z"
    assert renamed_chains("all", names) == "all"

    # A chain left out keeps its character in the map, so that it can be asked for again. Two
    # chains of a ring show no axis of their own.
    axis = record_of(whole).axis
    part = orient_pore(
        source, chains="B-2,B", cis_end="wider", axis=axis, out=tmp_path / "part.pdb"
    )
    assert protein_chains(part) == ("C", "D")
    assert record_of(part).chain_names == names

    # Names of one character stand, whatever the chains left out are called.
    plain = orient_pore(
        source, chains="B,C", cis_end="wider", axis=axis, out=tmp_path / "plain.pdb"
    )
    assert protein_chains(plain) == ("B", "C")
    assert record_of(plain).chain_names == {}

    # A record written before the map was kept still reads.
    older = json.loads(plain.with_suffix(".prepare.json").read_text(encoding="utf-8"))
    del older["chain_names"]
    assert PreparationRecord.model_validate(older).chain_names == {}


GROUP_UNITS = 8

GROUPED = "A+B,C+D,E+F,G+H,I+J,K+L,M+N,O+P"


def _grouped_ring(*, odd_residue: bool = False) -> tuple[object, np.ndarray]:
    # Eight units of two unlike chains: 30 ALA, then 20 GLY at the same residue numbers. The
    # file lists the second chain of every other unit first, and the units out of ring order.
    pytest.importorskip("MDAnalysis")
    import MDAnalysis as mda  # noqa: N813 - the alias the library documents
    from MDAnalysis.coordinates.memory import MemoryReader

    rng = np.random.default_rng(516)
    half_wedge = 0.4 * math.pi / GROUP_UNITS
    shapes = []
    for count, low, high in ((30, 2.0, 3.5), (20, 3.5, 5.0)):
        rho = rng.uniform(low, high, count)
        phi = rng.uniform(-half_wedge, half_wedge, count)
        shapes.append(
            np.column_stack([rho * np.cos(phi), rho * np.sin(phi), rng.uniform(-4.0, 4.0, count)])
        )
    z = np.array([0.0, 0.0, 1.0])
    letters = "ABCDEFGHIJKLMNOP"
    blocks: list[tuple[str, str, np.ndarray]] = []
    for unit in rng.permutation(GROUP_UNITS):
        turn = _rotation(z, 2 * math.pi * unit / GROUP_UNITS).T
        pair = [
            (letters[2 * unit], "ALA", shapes[0] @ turn),
            (letters[2 * unit + 1], "GLY", shapes[1] @ turn),
        ]
        blocks.extend(pair[::-1] if unit % 2 else pair)
    chains, resnames, resids = [], [], []
    for chain, resname, points in blocks:
        chains.extend([chain] * len(points))
        resnames.extend([resname] * len(points))
        resids.extend(range(1, len(points) + 1))
    if odd_residue:
        resnames[next(i for i, chain in enumerate(chains) if chain == "F") + 4] = "SER"
    exact = _move(np.concatenate([points for _, _, points in blocks]), TILT, OFFSET_NM)
    universe = mda.Universe.empty(
        len(chains),
        n_residues=len(chains),
        n_segments=1,
        atom_resindex=np.arange(len(chains)),
        residue_segindex=np.zeros(len(chains), dtype=int),
        trajectory=True,
    )
    universe.add_TopologyAttr("names", ["CA"] * len(chains))
    universe.add_TopologyAttr("elements", ["C"] * len(chains))
    universe.add_TopologyAttr("chainIDs", chains)
    universe.add_TopologyAttr("resnames", resnames)
    universe.add_TopologyAttr("resids", resids)
    universe.add_TopologyAttr("segids", [""])
    universe.load_new(np.asarray(exact[None] * 10.0, dtype=np.float32), format=MemoryReader)
    return universe, exact


# FR-03
def test_ver48_chain_groups_superpose_as_one_ring() -> None:
    # A unit joined in file order, or checked chain against chain, would refuse PlyAB's pairs
    # or superpose an A on a B.
    from nanopnp.io.case import CaseValidationError
    from nanopnp.pipeline.case import loads_case, resolve
    from nanopnp.structure.read import StructureInputError, select

    universe, exact = _grouped_ring()
    chosen = select(universe, selection="all", chains=GROUPED, n=GROUP_UNITS)
    assert chosen.common_index.shape == (GROUP_UNITS, 50)
    assert chosen.units[0] == "A+B"

    record = measure_axis(exact[chosen.common_index], GROUP_UNITS)
    true_axis = TILT @ np.array([0.0, 0.0, 1.0])
    assert np.linalg.norm(np.cross(record.axis, true_axis)) <= 1e-9
    assert _line_distance(record, true_axis, OFFSET_NM) <= 1e-9
    assert record.spacing_error_deg <= 1e-9

    odd, _ = _grouped_ring(odd_residue=True)
    with pytest.raises(StructureInputError, match="chain F has SER at residue 5 where chain B"):
        select(odd, selection="all", chains=GROUPED, n=GROUP_UNITS)

    def refused(chains: str, point_group: str = "C8") -> str:
        text = (
            "schema: nanopnp/case/v0.10\nname: groups\n"
            f"structure:\n  source: {{path: ring.pdb, chains: '{chains}'}}\n"
            f"  symmetry: {{point_group: {point_group}}}\n"
            "electrolyte:\n  species: [{name: Na+, z: +1}, {name: Cl-, z: -1}]\n"
            "  concentration_M: 0.1\n  parameters: willems2020_nacl\n"
            "boundary_conditions: {bias_V: 0.1}\n"
            "physics: {model: epnp-ns, solid_permittivities: {membrane: 3.2}}\n"
        )
        with pytest.raises(CaseValidationError) as raised:
            resolve(loads_case(text))
        return str(raised.value)

    assert "lists A more than once" in refused(GROUPED.replace("C+D", "C+A"))
    assert "groups of unequal size" in refused(GROUPED.replace("C+D", "C"))
    assert "lists 7 groups" in refused(GROUPED.removesuffix(",O+P"))


def _wall(n: int, bend_nm: float = 0.0, half_nm: float = 4.4, per_chain: int = 600) -> np.ndarray:
    # A wall dense enough to line a channel: 600 atoms a chain between 2.0 and 2.8 nm of a
    # centre line, which a bend carries aside by ``bend_nm`` at either end. A tenth of them lie
    # in each end plane, a flat rim: many tetrahedra there fix no centre, and the diagram keeps
    # the open space on the axis only where its edges run on past them.
    rng = np.random.default_rng(516 + n)
    rho = rng.uniform(2.0, 2.8, per_chain)
    half_wedge = 0.8 * math.pi / n
    phi = rng.uniform(-half_wedge, half_wedge, per_chain)
    z = rng.uniform(-half_nm, half_nm, per_chain)
    closing = per_chain // 10
    z[:closing], z[closing : 2 * closing] = -half_nm, half_nm
    chains = _assembly(n, np.column_stack([rho * np.cos(phi), rho * np.sin(phi), z]))
    atoms = chains.reshape(-1, 3).copy()
    atoms[:, 0] += bend_nm * (atoms[:, 2] / half_nm) ** 2
    return np.asarray(atoms, dtype=np.float64)


# FR-02
@pytest.mark.parametrize("tilt_deg", [8.0, 35.0])
@pytest.mark.parametrize("n", [7, 8, 12])
def test_ver48_the_channel_axis_recovers_a_known_axis(n: int, tilt_deg: float) -> None:
    # One void picked where its n images tie, or a centre taken from the wall, puts the axis off.
    tilt = _rotation(np.array([1.0, 2.0, 0.0]), math.radians(tilt_deg))
    atoms = _wall(n) @ tilt.T + OFFSET_NM
    true_axis = tilt @ np.array([0.0, 0.0, 1.0])

    record = cavity.channel_axis(atoms)

    assert math.asin(min(1.0, float(np.linalg.norm(np.cross(record.axis, true_axis))))) <= 1e-6
    assert record.axis @ true_axis > 0.0
    offset = OFFSET_NM - record.centroid_nm
    assert np.linalg.norm(offset - (offset @ record.axis) * record.axis) <= 1e-6
    assert record.converged
    assert record.iterations < cavity.MAX_ITERATIONS
    assert record.coverage >= 0.9
    assert record.straightness_nm <= 1e-6
    assert abs(record.tilt_deg - tilt_deg) <= 1e-4
    again = cavity.channel_axis(atoms, start_axis=record.axis, start_point_nm=record.centroid_nm)
    assert again.iterations == 1, "the axis is the iteration's fixed point"
    assert np.max(np.abs(again.axis - record.axis)) <= 1e-9
    logger.info(
        "C%d at %g degrees: %d iterations, straightness %.1e nm",
        n,
        tilt_deg,
        record.iterations,
        record.straightness_nm,
    )


def _assert_on_axis(
    record: cavity.ChannelRecord, true_axis: np.ndarray, point: np.ndarray, label: str
) -> None:
    angle = math.asin(min(1.0, float(np.linalg.norm(np.cross(record.axis, true_axis)))))
    assert angle <= 1e-6, f"{label}: the axis is {math.degrees(angle):.3g} degrees off"
    assert record.axis @ true_axis > 0.0, label
    offset = point - record.centroid_nm
    aside = float(np.linalg.norm(offset - (offset @ record.axis) * record.axis))
    assert aside <= 1e-6, f"{label}: the line passes {aside:.3g} nm aside"
    assert record.converged, label
    assert record.straightness_nm <= 1e-6, f"{label}: straightness {record.straightness_nm:.3g} nm"


@pytest.mark.parametrize("relative", [1e-14, 1e-12, 1e-10])
@pytest.mark.parametrize("n", [7, 8])
def test_ver48_the_channel_axis_is_not_locked_by_rounding(n: int, relative: float) -> None:
    # Rounding of the atoms must not hold the axis at a second line: where a rim's atoms lie in
    # one plane, an edge of the diagram dropped there empties the axis in the end slice.
    tilt = _rotation(np.array([1.0, 0.0, 0.0]), math.radians(12.0))
    wall = _wall(n) @ tilt.T
    true_axis = tilt @ np.array([0.0, 0.0, 1.0])
    for seed in range(4):
        rng = np.random.default_rng(seed)
        atoms = wall * (1.0 + relative * rng.standard_normal(wall.shape))
        record = cavity.channel_axis(atoms)
        _assert_on_axis(record, true_axis, np.zeros(3), f"C{n}, {relative:g}, seed {seed}")


def test_ver48_a_refused_triangulation_is_joggled(monkeypatch: pytest.MonkeyPatch) -> None:
    # Atoms Qhull refuses for precision must be triangulated again, not refused as flat.
    import scipy.spatial

    real = scipy.spatial.Delaunay
    asked: list[str | None] = []

    def refusing(points: np.ndarray, qhull_options: str | None = None) -> object:
        asked.append(qhull_options)
        if qhull_options is None:
            raise scipy.spatial.QhullError("QH6417 qhull precision error (qh_merge_twisted)")
        return real(points, qhull_options=qhull_options)

    wall = _wall(8) @ TILT.T + OFFSET_NM
    assert not cavity.channel_axis(wall).joggled
    monkeypatch.setattr(scipy.spatial, "Delaunay", refusing)
    record = cavity.channel_axis(wall)
    _assert_on_axis(record, TILT @ np.array([0.0, 0.0, 1.0]), OFFSET_NM, "joggled")
    assert asked == [None, cavity.JOGGLE_OPTIONS]
    assert record.joggled


@pytest.mark.parametrize("tilt_deg", [0.0, 35.0])
def test_ver48_a_ray_of_the_diagram_starts_along_a_true_edge(tilt_deg: float) -> None:
    # A flat tetrahedron's own fourth atom lies in its faces' plane: a ray signed by it takes
    # its direction from rounding, or no length, and its true half is missing from the diagram.
    from scipy.spatial import cKDTree

    atoms = _wall(8) @ _rotation(np.array([1.0, 0.0, 0.0]), math.radians(tilt_deg)).T
    voids = cavity._voids(atoms)
    ray = voids.edges[:, 1] >= len(voids.simplices)
    start = voids.centres[voids.edges[ray, 0]]
    along = voids.centres[voids.edges[ray, 1]] - start
    length = np.linalg.norm(along, axis=1)
    assert np.count_nonzero(ray) > 2000
    assert length.min() > 0.0, f"{np.count_nonzero(length == 0.0)} rays have no length"
    points = start + 1e-3 * along / length[:, None]
    clearance = np.linalg.norm(points - atoms[voids.edge_atom[ray]], axis=1)
    nearest, _ = cKDTree(atoms).query(points)
    off = np.abs(nearest - clearance) > 1e-6 * np.maximum(1.0, clearance)
    assert not off.any(), f"{np.count_nonzero(off)} rays leave the diagram within 0.001 nm"


def test_ver48_a_channel_candidate_has_no_atom_nearer_than_its_clearance() -> None:
    # A ray run on past its edge's true end must leave no candidate there: its clearance would
    # be a distance to atoms that are not its nearest, and a false widest space of its plane.
    from scipy.spatial import cKDTree

    # Three atoms on the unit circle about z and a fourth at z = 3: the edge along z from the
    # circle's centre ends at z = 4/3, where the fourth is as near as the three. The ray runs
    # on to z = 3 and the planes cut it every 0.5 nm from z = 0.
    turn = np.radians([0.0, 120.0, 240.0])
    circle = np.column_stack([np.cos(turn), np.sin(turn), np.zeros(3)])
    atoms = np.vstack([circle, [0.0, 0.0, 3.0]])
    voids = cavity._Voids(
        atoms=atoms,
        tree=cKDTree(atoms),
        simplices=np.array([[0, 1, 2, 3]]),
        centres=np.array([[0.0, 0.0, 0.0], [0.0, 0.0, 3.0]]),
        edges=np.array([[0, 1]]),
        edge_atom=np.array([0]),
        reach_nm=10.0,
        joggled=False,
    )
    sections = cavity._sections(voids, np.array([0.0, 0.0, 1.0]), atoms.mean(axis=0))
    assert len(sections) == 7
    kept = sorted(float(point[2]) for section in sections for point in section.points)
    assert kept == pytest.approx([0.0, 0.5, 1.0], abs=1e-12)


def test_ver48_the_channel_takes_one_chain_whatever_its_kind() -> None:
    from nanopnp.structure.read import select

    universe, _ = _grouped_ring()
    for atom in universe.atoms:
        atom.residue.resname = "ALA"
    universe.add_TopologyAttr("chainIDs", ["A"] * len(universe.atoms))
    universe.add_TopologyAttr("resids", list(range(1, len(universe.atoms) + 1)))
    chosen = select(universe, selection="all", chains="all", n=7, channel=True)
    assert chosen.common_index.shape == (1, len(universe.atoms))


# QR-12
def test_ver48_the_channel_axis_gates_fire(monkeypatch: pytest.MonkeyPatch) -> None:
    def refused(build: object) -> str:
        with pytest.raises(SymmetryGateError) as raised:
            build()  # type: ignore[operator]
        logger.info("%s", raised.value)
        return str(raised.value)

    rng = np.random.default_rng(3)
    grid = np.stack(np.meshgrid(*[np.arange(-1.6, 1.6, 0.2)] * 3), axis=-1).reshape(-1, 3)
    ball = grid[np.linalg.norm(grid, axis=1) <= 1.5] + rng.normal(0.0, 0.005, (1, 3))
    ball = ball + rng.normal(0.0, 0.005, ball.shape)
    message = refused(lambda: cavity.detect_channel(ball))
    assert re.search(r"Channel coverage gate: 0 of the \d+ planes", message), message

    bent = cavity.detect_channel(_wall(8, bend_nm=2.0))
    assert bent.straightness_nm > cavity.STRAIGHTNESS_NM
    message = cavity.straightness_warning(bent)
    assert message is not None
    found = re.search(
        r"channel straightness: a plane's centre lies (\d+\.\d+) nm from the axis, "
        r"over the 0\.030 nm limit",
        message,
    )
    assert found is not None, message
    assert 0.3 <= float(found.group(1)) <= 2.0
    assert cavity.straightness_warning(cavity.detect_channel(_wall(8))) is None

    tilted = _wall(8) @ _rotation(np.array([1.0, 0.0, 0.0]), math.radians(12.0)).T
    message = refused(lambda: cavity.detect_channel(tilted))
    found = re.search(r"Orientation gate: the channel's axis is (\d+\.\d+) degrees", message)
    assert found is not None, message
    assert 11.995 <= float(found.group(1)) <= 12.005

    upright = _wall(12)
    extent = (float(upright[:, 2].min()), float(upright[:, 2].max()))
    aside = cavity.detect_channel(upright + np.array([0.02, 0.0, 0.0]))
    message = refused(lambda: cavity.check_z_channel(aside, extent))
    assert "displacement gate" in message
    assert "0.0200 nm" in message
    inside = cavity.detect_channel(upright + np.array([0.0, 0.005, 0.0]))
    assert abs(cavity.check_z_channel(inside, extent).displacement_nm - 0.005) <= 1e-9

    monkeypatch.setattr(cavity, "MAX_ITERATIONS", 1)
    message = refused(lambda: cavity.detect_channel(_wall(7) @ TILT.T))
    assert "Channel convergence gate: after 1 iterations" in message, message


@pytest.mark.parametrize("tilt_deg", [0.5, 1.0, 15.0, 35.0, 60.0, 89.5, 90.0])
@pytest.mark.parametrize("azimuth_deg", [-179.5, -90.0, -30.0, 0.0, 45.0, 120.0, 179.5])
def test_a_typed_axis_reads_back_its_angles_from_either_sense(
    tilt_deg: float, azimuth_deg: float
) -> None:
    # A wrong sign or quadrant here writes another axis into the case a walk orients by.
    from nanopnp.structure.orient import angles_of_axis, axis_of_angles

    axis = axis_of_angles(tilt_deg, azimuth_deg)
    assert math.isclose(math.hypot(*axis), 1.0, rel_tol=1e-15)
    for sense in (axis, (-axis[0], -axis[1], -axis[2])):
        tilt, azimuth = angles_of_axis(sense)
        assert tilt == pytest.approx(tilt_deg, abs=1e-9)
        assert azimuth == pytest.approx(azimuth_deg, abs=1e-9)


def test_the_axis_tilt_is_the_preparation_records_and_z_has_no_azimuth() -> None:
    from nanopnp.structure.orient import angles_of_axis

    # Both senses of z, the flipped one holding -0.0 twice, where atan2 gives -180 degrees.
    assert angles_of_axis((0.0, 0.0, -1.0)) == (0.0, 0.0)
    assert angles_of_axis((0.0, 0.0, 1.0)) == (0.0, 0.0)
    rng = np.random.default_rng(7)
    for vector in rng.normal(size=(50, 3)):
        unit = vector / np.linalg.norm(vector)
        tilt, _ = angles_of_axis((float(unit[0]), float(unit[1]), float(unit[2])))
        # orient_pore's tilt_deg, on the unit axis.
        expected = float(np.degrees(np.arccos(min(1.0, abs(float(unit[2]))))))
        assert tilt == pytest.approx(expected, abs=1e-9)
        assert 0.0 <= tilt <= 90.0


def test_the_membrane_offset_warns_only_beyond_its_tolerance() -> None:
    from nanopnp.structure.orient import MEMBRANE_OFF_NM, PreparationRecord, SourceFile

    def record(centroid_z_nm: float, residues: tuple[int, int] | None) -> PreparationRecord:
        return PreparationRecord(
            source=SourceFile(name="pore.pdb", sha256="0" * 64),
            chains="all",
            cis_end="wider",
            registration_residues=residues,
            centroid_z_nm=centroid_z_nm,
            axis=(0.0, 0.0, 1.0),
            tilt_deg=0.0,
            method="typed",
            off_axis_nm=0.0,
        )

    assert record(MEMBRANE_OFF_NM, (10, 20)).off_membrane_nm(0.0) is None
    assert record(-MEMBRANE_OFF_NM, (10, 20)).off_membrane_nm(0.0) is None
    assert record(0.25, (10, 20)).off_membrane_nm(0.0) == 0.25
    assert record(-0.25, (10, 20)).off_membrane_nm(0.0) == -0.25
    assert record(3.0, (10, 20)).off_membrane_nm(1.0) == 2.0
    # A height kept from the file was not set by the registration residues.
    kept = record(3.0, (10, 20)).model_copy(update={"height": "file"})
    assert kept.off_membrane_nm(0.0) is None
    # No registration residues: the centroid is not the pore's, so nothing to compare.
    assert record(3.0, None).off_membrane_nm(0.0) is None


def _stopped(build: object) -> SymmetryGateError:
    with pytest.raises(SymmetryGateError) as raised:
        build()  # type: ignore[operator]
    return raised.value


def _worded(error: SymmetryGateError) -> Said | None:
    return said(refusal_of(error), Look().text)


def test_ver48_each_structure_check_carries_its_criterion_and_numbers_and_is_worded(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    spacing = measure_axis(_six_by_two(), 12)
    angle = measure_axis(_unturned_ring(), 12)
    tilted = measure_axis(_cn(12, _rotation(np.array([1.0, 0.0, 0.0]), math.radians(30.0))), 12)
    outside = _cn(12, shift=np.array([0.02, 0.0, 0.0]))
    extent = (float(outside[..., 2].min()), float(outside[..., 2].max()))
    aside = detect_axis(outside, 12)
    plane = np.array([[0.0, 0.0, 0.0], [1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [1.0, 1.0, 0.0]])
    rng = np.random.default_rng(3)
    grid = np.stack(np.meshgrid(*[np.arange(-1.6, 1.6, 0.2)] * 3), axis=-1).reshape(-1, 3)
    ball = grid[np.linalg.norm(grid, axis=1) <= 1.5] + rng.normal(0.0, 0.005, (1, 3))
    stopped = {
        "azimuthal spacing": _stopped(lambda: gate_axis(spacing)),
        "rotation angle": _stopped(lambda: gate_axis(angle)),
        "orientation": _stopped(lambda: gate_axis(tilted)),
        "axis displacement": _stopped(lambda: check_z_axis(aside, extent)),
        "channel": _stopped(lambda: cavity.detect_channel(plane)),
        "channel coverage": _stopped(lambda: cavity.detect_channel(ball)),
    }
    monkeypatch.setattr(cavity, "MAX_ITERATIONS", 1)
    stopped["channel convergence"] = _stopped(lambda: cavity.detect_channel(_wall(7) @ TILT.T))
    numbers = {name: dict(error.numbers) for name, error in stopped.items()}
    worded = {name: _worded(error) for name, error in stopped.items()}
    displaced = z_displacement(aside.axis, aside.centroid_nm, extent).displacement_nm

    assert [error.criterion for error in stopped.values()] == list(stopped)
    assert numbers["azimuthal spacing"]["error_deg"] == spacing.spacing_error_deg
    assert numbers["rotation angle"]["angle_deg"] == angle.angle_deg
    assert numbers["orientation"]["tilt_deg"] == tilted.tilt_deg
    assert numbers["axis displacement"]["displacement_nm"] == displaced
    assert numbers["channel"]["atoms"] == len(plane)
    assert numbers["channel coverage"]["planes_open"] == 0
    assert numbers["channel convergence"]["iterations"] == 1
    assert all(each is not None and each.title and len(each.lines) == 2 for each in worded.values())


DEPOSITED_2WCD = TESTS / "data" / "structures" / "2wcd.pdb.gz"


def _placement_against_the_written_file(
    source: Path, out: Path, chains: str, **choices: object
) -> None:
    import MDAnalysis as mda  # noqa: N813 - the alias the library documents

    from nanopnp.structure.orient import (
        PreparationRecord,
        SourceFile,
        orient_pore,
        placement,
        read_pore,
    )

    atoms = read_pore(source, chains)
    placed = placement(atoms, **choices)  # type: ignore[arg-type]
    written = orient_pore(source, chains=chains, out=out, **choices)  # type: ignore[arg-type]
    moved = atoms.positions_a @ placed.rotation.T + placed.shift_a
    on_file = mda.Universe(str(written)).atoms.positions.astype(np.float64)
    assert on_file.shape == moved.shape
    # Half the PDB's print unit, and the float32 the coordinate is stored in as written and as
    # read: a value on the print's half unit is rounded once more by each.
    spacing = float(np.spacing(np.float32(np.abs(moved).max())))
    np.testing.assert_allclose(on_file, moved, rtol=0.0, atol=5e-4 + 2.0 * spacing)
    record = PreparationRecord.model_validate_json(
        written.with_suffix(".prepare.json").read_text(encoding="utf-8")
    )
    source_file = SourceFile(
        name=source.name, sha256=hashlib.sha256(source.read_bytes()).hexdigest()
    )
    assert placed.record(source_file) == record
    # The atoms read stay as read, so a cached read places the same file again.
    np.testing.assert_array_equal(atoms.group.positions.astype(np.float64), atoms.positions_a)


@pytest.mark.parametrize("typed", [False, True], ids=["estimated", "typed"])
def test_ver116_a_placement_moves_the_atoms_as_orient_pore_writes_them(
    typed: bool, tmp_path: Path
) -> None:
    # VER-116 (a): Prepare draws its draft by placement's transform, so a transform that drifts
    # from the written file would show a pore the save does not make.
    pytest.importorskip("MDAnalysis")
    source = tmp_path / "ring.pdb"
    _tilted_ring_pdb(source)
    ring_axis = _rotation(np.array([1.0, 1.0, 0.0]), math.radians(160.0)) @ [0.0, 0.0, 1.0]
    tipped = _rotation(np.array([0.0, 1.0, 0.0]), math.radians(4.0)) @ ring_axis
    _placement_against_the_written_file(
        source,
        tmp_path / "out.pdb",
        "all",
        cis_end="narrower",
        registration_residues=(5, 30),
        centroid_z_nm=2.5,
        axis=tuple(2.0 * tipped) if typed else None,
    )


@pytest.mark.parametrize("cis_end", ["wider", "narrower"])
@pytest.mark.parametrize("registration", [None, (5, 12)], ids=["every-calpha", "registered"])
def test_ver116_a_a_kept_height_leaves_the_files_plane_z_0_where_the_axis_crosses_it(
    cis_end: Literal["wider", "narrower"], registration: tuple[int, int] | None, tmp_path: Path
) -> None:
    # OPM's z = 0 is the membrane's centre: a pore turned upright about another point, or
    # flipped about its own centroid, would stand off its membrane with nothing said.
    mda = pytest.importorskip("MDAnalysis")
    from nanopnp.structure.orient import PreparationRecord, orient_pore, placement, read_pore

    source = tmp_path / "2wcd.opm.pdb"
    source.write_bytes(opm_pdb(turned_deg=20.0))
    axis = _rotation(np.array([1.0, 1.0, 0.0]), math.radians(20.0)) @ [0.0, 0.0, 1.0]
    centre = np.asarray(RING_CENTRE_A)
    crossing = centre - centre[2] / axis[2] * axis
    placed = placement(
        read_pore(source), cis_end=cis_end, registration_residues=registration, keep_height=True
    )
    assert abs((placed.rotation @ crossing + placed.shift_a)[2]) < 0.01

    out = orient_pore(
        source,
        cis_end=cis_end,
        registration_residues=registration,
        keep_height=True,
        out=tmp_path / "out.pdb",
    )
    written = mda.Universe(str(out)).atoms
    # The ring's centre lies up the file's z, at the wider end's side of its plane z = 0.
    above = 12.0 / axis[2] * (1.0 if cis_end == "wider" else -1.0)
    assert abs(written.positions[:, 2].mean() - above) < 0.01
    record = PreparationRecord.model_validate_json(
        out.with_suffix(".prepare.json").read_text(encoding="utf-8")
    )
    first, last = registration or (1, 40)
    anchor = written.positions[(written.resids >= first) & (written.resids <= last), 2].mean()
    assert record.height == "file"
    assert abs(10.0 * record.centroid_z_nm - anchor) < 0.01


def test_ver116_a_a_height_is_kept_or_typed_and_never_both(tmp_path: Path) -> None:
    pytest.importorskip("MDAnalysis")
    from nanopnp.structure.orient import (
        PreparationRecord,
        orient_pore,
        placement,
        prepared_pore,
        read_pore,
    )

    source = tmp_path / "2wcd.opm.pdb"
    source.write_bytes(opm_pdb())
    out = tmp_path / "out.pdb"
    # A height of 0 is a height given: left unread, it would be lost without a word.
    with pytest.raises(InvalidValueError, match="Give one of the two"):
        orient_pore(source, cis_end="wider", centroid_z_nm=0.0, keep_height=True, out=out)
    with pytest.raises(InvalidValueError, match="right angles"):
        placement(read_pore(source), cis_end="wider", keep_height=True, axis=(1.0, 0.0, 0.0))
    assert not out.exists()

    kept = prepared_pore(source, directory=tmp_path / "kept", cis_end="wider", keep_height=True)
    record = json.loads(kept.with_suffix(".prepare.json").read_text(encoding="utf-8"))
    typed = prepared_pore(
        source,
        directory=tmp_path / "kept",
        cis_end="wider",
        centroid_z_nm=record["centroid_z_nm"],
    )
    # Two files, since their records say another thing of the height.
    assert typed != kept
    assert typed.read_bytes() == kept.read_bytes()
    unsaid = prepared_pore(source, directory=tmp_path / "kept", cis_end="wider")
    zero = prepared_pore(source, directory=tmp_path / "kept", cis_end="wider", centroid_z_nm=0.0)
    assert unsaid == zero

    # A record written before a height could be kept reads as one whose height was typed.
    del record["height"], record["chain_names"]
    assert PreparationRecord.model_validate(record).height == "typed"


@pytest.mark.parametrize("typed", [False, True], ids=["estimated", "typed"])
def test_ver116_a_placement_of_the_deposited_2wcd_dodecamer(typed: bool, tmp_path: Path) -> None:
    # VER-116 (a) on chains A to L of the deposited file: a real pore, read through gzip.
    pytest.importorskip("MDAnalysis")
    _placement_against_the_written_file(
        DEPOSITED_2WCD,
        tmp_path / "2wcd.pdb",
        "A,B,C,D,E,F,G,H,I,J,K,L",
        cis_end="wider",
        registration_residues=(164, 186),
        centroid_z_nm=0.0,
        axis=(0.05, -0.03, 1.0) if typed else None,
    )
