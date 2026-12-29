"""VER-48: stage 1 on real files: readers, refusals, frames, the artefact and the walk."""

from __future__ import annotations

import dataclasses
import errno
import gc
import gzip
import json
import logging
import math
import os
import subprocess
import sys
import warnings
from collections.abc import Sequence
from pathlib import Path
from typing import TYPE_CHECKING

import gemmi
import MDAnalysis as mda  # noqa: N813 - the alias the library documents
import numpy as np
import pytest
from MDAnalysis.coordinates.memory import MemoryReader

from nanopnp import Case, Session
from nanopnp.io.artefact import CASE_SCHEMA
from nanopnp.io.case import CaseValidationError
from nanopnp.io.store import Store
from nanopnp.pipeline.case import (
    load_case,
    resolve,
)
from nanopnp.pipeline.run import UnknownStageError, selected_stages
from nanopnp.structure.axis import SymmetryGateError, measure_axis, minimal_rotation
from nanopnp.structure.ensemble import AlignedEnsemble
from nanopnp.structure.orient import prepared_pore, protein_chains
from nanopnp.structure.read import (
    StructureInputError,
    check_chains_whole,
    frame_times,
    load_universe,
    opened_universe,
    positions_nm,
    select,
    select_frames,
)
from tests import REPOSITORY, TESTS

if TYPE_CHECKING:
    from conftest import Prepared2WCD

logger = logging.getLogger(__name__)

STRUCTURES = TESTS / "data" / "structures"
PDB = STRUCTURES / "2wcd.pdb.gz"
CIF = STRUCTURES / "2wcd.cif.gz"
DODECAMER = "A,B,C,D,E,F,G,H,I,J,K,L"


def _case(tmp_path: Path, structure: str, *, name: str = "structure") -> Path:
    text = (
        f"schema: {CASE_SCHEMA}\n"
        f"name: {name}\n"
        f"structure:\n{structure}"
        "electrolyte:\n"
        "  species: [{name: Na+, z: +1}, {name: Cl-, z: -1}]\n"
        "  concentration_M: 0.1\n"
        "  parameters: willems2020_nacl\n"
        "boundary_conditions: {bias_V: 0.1}\n"
        "physics: {model: epnp-ns, solid_permittivities: {membrane: 3.2}}\n"
    )
    path = tmp_path / f"{name}.case.yaml"
    path.write_text(text, encoding="utf-8")
    return path


def _block(
    path: Path,
    *,
    chains: str = "all",
    point_group: str = "C12",
    axis: str = "auto",
    trajectory: Path | None = None,
    frames: str = "",
    selection: str = "protein",
    variant: str | None = None,
) -> str:
    label = "" if variant is None else f", variant: '{variant}'"
    lines = [
        f"  source: {{path: {path}, chains: '{chains}', selection: '{selection}'{label}}}\n",
        f"  symmetry: {{point_group: {point_group}, axis: {axis}}}\n",
    ]
    if trajectory is not None or frames:
        ensemble = [f"trajectory: {trajectory}"] if trajectory is not None else []
        if frames:
            ensemble.append(f"frames: {{{frames}}}")
        lines.append(f"  ensemble: {{{', '.join(ensemble)}}}\n")
    return "".join(lines)


def _rotation(axis: np.ndarray, angle: float) -> np.ndarray:
    k = np.asarray(axis, dtype=np.float64) / np.linalg.norm(axis)
    skew = np.array([[0.0, -k[2], k[1]], [k[2], 0.0, -k[0]], [-k[1], k[0], 0.0]])
    return np.eye(3) + math.sin(angle) * skew + (1.0 - math.cos(angle)) * (skew @ skew)


def _write(group: mda.AtomGroup, frames_angstrom: np.ndarray, path: Path) -> Path:
    universe = mda.Merge(group)
    universe.load_new(np.asarray(frames_angstrom, dtype=np.float32), format=MemoryReader)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        if path.suffix == ".pdb":
            universe.atoms.write(str(path))
        else:
            with mda.Writer(str(path), universe.atoms.n_atoms) as writer:
                for _ in universe.trajectory:
                    writer.write(universe.atoms)
    return path


@pytest.fixture(scope="module")
def prepared(prepared_2wcd: Prepared2WCD) -> Path:
    return prepared_2wcd.path


def _run(case: Path, store: Path) -> AlignedEnsemble:
    result = Session(Store(store), write=False).run(Case.load(case), upto="structure")
    artefact = result.artefacts["structure"]
    return AlignedEnsemble.read(artefact.payload["ensemble"])


def test_ver48_relabelling_the_variant_is_a_cache_hit_and_the_manifest_keeps_the_label(
    prepared: Path, tmp_path: Path
) -> None:
    store = Store(tmp_path / "store")
    first = Session(store, write=False).run(
        Case.load(_case(tmp_path, _block(prepared, variant="ClyA-AS"), name="first")),
        upto="structure",
    )
    second = Session(store, write=False).run(
        Case.load(_case(tmp_path, _block(prepared, variant="ClyA-AS-relabelled"), name="second")),
        upto="structure",
    )
    assert not first.stages[-1].cached
    assert second.stages[-1].cached
    assert first.artefacts["structure"].hash == second.artefacts["structure"].hash
    assert "variant" not in first.artefacts["structure"].summary
    assert "variant: 'ClyA-AS'" in first.manifest.case_text
    assert "variant: 'ClyA-AS-relabelled'" in second.manifest.case_text


def test_ver48_the_deposited_2wcd_frame_is_refused_by_the_orientation_gate(
    tmp_path: Path,
) -> None:
    case = _case(tmp_path, _block(PDB, chains=DODECAMER))
    with pytest.raises(SymmetryGateError, match=r"Orientation gate: the detected axis is 22\.9"):
        Session(Store(tmp_path / "store"), write=False).run(Case.load(case), upto="structure")


def test_ver48_2wcd_runs_as_stage_one(
    prepared: Path, prepared_2wcd: Prepared2WCD, tmp_path: Path
) -> None:
    case = _case(tmp_path, _block(prepared))
    result = Session(Store(tmp_path / "store"), write=False).run(Case.load(case), upto="structure")
    artefact = result.artefacts["structure"]
    summary = artefact.summary
    ensemble = AlignedEnsemble.read(artefact.payload["ensemble"])

    assert summary["n"] == 12
    assert summary["chain_key"] == "chainID"
    assert summary["common_ca"] == 285
    assert summary["chains_cyclic_order"][0] == "A"
    record = summary["axis"]["file_frame"]
    assert abs(record["tilt_deg"] - prepared_2wcd.tilt_deg) <= 1e-6
    assert abs(record["angle_deg"] - 30.0) <= 0.01
    logger.info(
        "2WCD A-L: angle %.4f deg, worst spacing %.3f deg, permutation RMSD %.4f nm, tilt %.4f deg",
        record["angle_deg"],
        record["spacing_error_deg"],
        record["rmsd_nm"],
        record["tilt_deg"],
    )

    mean = ensemble.positions_nm.astype(np.float64).mean(axis=0)
    chains = []
    for chain in summary["chains_file_order"]:
        mask = (ensemble.chain == chain) & (ensemble.name == "CA")
        by_resid = dict(zip(ensemble.resid[mask].tolist(), mean[mask], strict=True))
        chains.append([by_resid[resid] for resid in range(8, 293)])
    again = measure_axis(np.asarray(chains), 12)
    assert np.linalg.norm(np.cross(again.axis, [0.0, 0.0, 1.0])) <= 1e-6
    assert np.hypot(*again.foot_nm[:2]) <= 1e-6
    first = ensemble.positions_nm[0].astype(np.float64)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        source = mda.Universe(str(prepared)).select_atoms("protein").positions / 10.0
    axis = np.asarray(record["axis"])
    assert np.max(np.abs(first[:, 2] - source @ axis)) <= 2e-5


def test_ver48_2wcd_pdb_and_mmcif_agree() -> None:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        from_pdb = select(load_universe(PDB), selection="protein", chains=DODECAMER, n=12)
        from_cif = select(load_universe(CIF), selection="protein", chains=DODECAMER, n=12)
    for field in ("element", "name", "resname", "resid", "icode", "chain"):
        assert np.array_equal(getattr(from_pdb.atoms, field), getattr(from_cif.atoms, field)), field
    assert np.array_equal(from_pdb.common_index, from_cif.common_index)
    difference = np.max(
        np.abs(positions_nm(from_pdb.group, [0]) - positions_nm(from_cif.group, [0]))
    )
    assert difference <= 5e-5


def _models(*models: Sequence[tuple[str, str, float]]) -> str:
    lines = []
    for number, atoms in enumerate(models, start=1):
        lines.append(f"MODEL     {number:4d}")
        for serial, (name, chain, x) in enumerate(atoms, start=1):
            lines.append(
                f"ATOM  {serial:5d}  {name:<3s} ALA {chain}   1    {x:8.3f}{0.0:8.3f}{0.0:8.3f}"
                f"  1.00  0.00          {name[0]:>2s}"
            )
        lines.append("ENDMDL")
    return "\n".join([*lines, "END", ""])


FIRST_MODEL = (("N", "A", 1.0), ("CA", "A", 2.0), ("N", "B", 3.0), ("CA", "B", 4.0))


@pytest.mark.parametrize(
    ("second", "named"),
    [
        ((*FIRST_MODEL[2:], *FIRST_MODEL[:2]), "atom 1 of model 2"),
        ((FIRST_MODEL[1], FIRST_MODEL[0], *FIRST_MODEL[2:]), "atom 1 of model 2"),
        (FIRST_MODEL[:3], "model 2 holds 3 atoms"),
        ((*FIRST_MODEL, ("C", "B", 5.0)), "atom 5 of model 2"),
    ],
    ids=["chains", "atoms", "fewer", "more"],
)
def test_ver48_a_pdb_model_of_other_atoms_is_refused(
    tmp_path: Path, second: Sequence[tuple[str, str, float]], named: str
) -> None:
    """Coordinates are read by position, so a reordered model moved atoms onto others."""
    path = tmp_path / "ensemble.pdb"
    path.write_text(_models(FIRST_MODEL, FIRST_MODEL), encoding="utf-8")
    assert len(load_universe(path).trajectory) == 2
    path.write_text(_models(FIRST_MODEL, second), encoding="utf-8")
    with pytest.raises(StructureInputError, match=named):
        load_universe(path)


_ATOMS = _models(FIRST_MODEL)
# Python 3.12 and 3.13 write the present time into the header by default, so two pytest-xdist
# workers can pack different bytes.
_PACKED = gzip.compress(_ATOMS.encode() * 50, mtime=0)

_DAMAGED = [
    ("empty.pdb", b""),
    ("empty.pdb.gz", b""),
    ("empty.cif", b""),
    ("empty.cif.gz", b""),
    ("words.pdb", b"no structure\n"),
    ("bytes.pdb", bytes(range(256))),
    ("cut.pdb", _ATOMS[: _ATOMS.index("ATOM      2") + 35].encode()),
    ("cut.pdb.gz", _PACKED[: len(_PACKED) // 2]),
    ("altered.pdb.gz", _PACKED[:-6] + b"\x00\x00" + _PACKED[-4:]),
    ("unpacked.cif.gz", b"data_a\n"),
    ("two.cif", b"data_a\n_a.b 1\ndata_b\n_a.b 1\n"),
    ("words.cif", b"no structure\n"),
]


@pytest.mark.parametrize(("name", "content"), _DAMAGED, ids=[name for name, _ in _DAMAGED])
def test_ver48_a_damaged_structure_is_refused_by_name_and_not_by_its_readers_own_error(
    tmp_path: Path, name: str, content: bytes
) -> None:
    # Each reader raises an error of its own for these, which ended stage 1 and *Prepare
    # structure* with no word of the file.
    path = tmp_path / name
    path.write_bytes(content)
    with pytest.raises(StructureInputError) as refused:
        load_universe(path)
    said = str(refused.value)
    assert said.startswith(
        f"{name} does not read as a structure: it is empty, cut short or damaged"
    )
    assert str(tmp_path) not in said
    assert refused.value.case_paths == ("structure.source.path",)


def test_ver48_a_structure_with_one_bad_value_is_refused_with_its_readers_words(
    tmp_path: Path,
) -> None:
    # Said to be empty, cut short or damaged alone, a file with one bad value left it to be found.
    path = tmp_path / "typed.pdb"
    path.write_text(_ATOMS.replace("1.000", "1.0a0", 1), encoding="utf-8")
    with pytest.raises(StructureInputError, match=r"Its reader says: .*1\.0a0"):
        load_universe(path)


def test_ver48_a_damaged_structure_is_not_refused_for_another_calls_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The mmCIF reader takes the C library's last error number, which an unrelated call had left:
    # an empty file was refused as "Inappropriate ioctl for device", with its folder.
    path = tmp_path / "damaged.cif"
    path.write_bytes(b"")

    def left_over(name: str) -> None:
        raise OSError(errno.ENOTTY, f"Failed to read: {name}: {os.strerror(errno.ENOTTY)}")

    monkeypatch.setattr(gemmi.cif, "read", left_over)
    with pytest.raises(StructureInputError, match="it is empty, cut short or damaged") as refused:
        load_universe(path)
    assert os.strerror(errno.ENOTTY) not in str(refused.value)
    assert str(tmp_path) not in str(refused.value)


def test_ver48_a_structure_the_system_does_not_open_is_refused_with_the_systems_reason(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Said to be damaged, a file that is out of reach was fetched again in vain.
    path = tmp_path / "gone.cif"
    path.write_bytes(b"data_a\n")
    read = gemmi.cif.read

    def gone(name: str) -> object:
        path.unlink()
        return read(name)

    monkeypatch.setattr(gemmi.cif, "read", gone)
    with pytest.raises(StructureInputError) as refused:
        load_universe(path)
    reason = os.strerror(errno.ENOENT)
    assert str(refused.value) == f"gone.cif does not read as a structure: {reason}."


def test_ver48_stage_one_and_the_preparation_refuse_a_damaged_structure_by_name(
    tmp_path: Path,
) -> None:
    path = tmp_path / "cut.pdb.gz"
    path.write_bytes(_PACKED[: len(_PACKED) // 2])
    words = r"cut\.pdb\.gz does not read as a structure"
    with pytest.raises(StructureInputError, match=words):
        _run(_case(tmp_path, _block(path, chains=DODECAMER)), tmp_path / "store")
    with pytest.raises(StructureInputError, match=words):
        prepared_pore(path, directory=tmp_path / "prepared", cis_end="wider")
    assert not list(tmp_path.glob("prepared/*"))


def _held_open(path: Path) -> bool:
    # Linux lists what a process holds open; Windows does not delete such a file.
    listed = Path("/proc/self/fd")
    if listed.is_dir():
        for each in listed.iterdir():
            try:
                if str(each.readlink()) == str(path):
                    return True
            except OSError:  # the listing's own, closed since
                continue
        return False
    try:
        path.unlink()
    except PermissionError:
        return True
    return False


@pytest.mark.parametrize(
    ("name", "said"),
    [
        ("read.pdb", ""),
        ("read.pdb.gz", ""),
        ("typed.pdb", "does not read as a structure"),
        ("other.dcd", "don't have the same number of atoms"),
        ("other.xtc", "don't have the same number of atoms"),
        ("other.trr", "don't have the same number of atoms"),
        ("other.nc", r"Supplied n_atoms \(\d+\) != natom from ncdf"),
        ("words.xtc", "XDR read error = magic"),
        ("words.trr", "XDR read error = string"),
        ("words.nc", "not a valid NetCDF 3 file"),
        ("empty.trr", "XDR read error = integer"),
    ],
)
def test_ver48_a_structure_read_or_refused_is_not_held_open(
    tmp_path: Path, name: str, said: str
) -> None:
    # MDAnalysis closed it only once Python next collected garbage. On Windows, until then, a
    # first study of a sent file ended in a PermissionError, and an input was not replaced. A TRR
    # file whose header it cannot read it never closes.
    path = tmp_path / name
    source, trajectory = path, None
    text = _ATOMS.replace("1.000", "1.0a0", 1) if name.startswith("typed") else _ATOMS
    if ".pdb" not in name:
        source, trajectory = tmp_path / "read.pdb", path
    source.write_bytes(gzip.compress(text.encode()) if name.endswith(".gz") else text.encode())
    if name.startswith("other"):
        with opened_universe(source) as universe:
            _write(universe.atoms[:1], np.zeros((3, 1, 3)), path)
    elif trajectory is not None:
        path.write_bytes(b"no trajectory\n" * 40 if name.startswith("words") else b"")
    gc.collect()
    gc.disable()
    try:
        if said:
            with (
                pytest.raises(StructureInputError, match=said) as caught,
                opened_universe(source, trajectory),
            ):
                pass
            # Asked while the refusal is at hand, as a folder's clean-up asks it.
            # Each file once: off Linux, asking deletes it, and a structure alone is both.
            assert not [each for each in {path, source} if _held_open(each)], caught.value
        else:
            assert protein_chains(path) == ("A", "B")
            assert not _held_open(path)
    finally:
        gc.enable()


@pytest.fixture(scope="module")
def two_chains(
    dodecamer_2wcd: mda.AtomGroup, tmp_path_factory: pytest.TempPathFactory
) -> tuple[Path, np.ndarray]:
    group = dodecamer_2wcd.select_atoms("chainID A B")
    rng = np.random.default_rng(3)
    frames = np.stack(
        [group.positions + rng.normal(0.0, 0.5, group.positions.shape) for _ in range(3)]
    )
    directory = tmp_path_factory.mktemp("formats")
    return _write(group, frames, directory / "ab.pdb"), frames


@pytest.mark.parametrize(
    ("suffix", "tolerance_nm"),
    # DCD and NetCDF are exact; TRR and XTC round as recorded in
    # knowledge/07-software-stack/index.md (trajectory formats).
    [(".dcd", 0.0), (".xtc", 5e-4 + 3.1e-6), (".trr", 3.1e-6), (".nc", 0.0), (".ncdf", 0.0)],
)
def test_ver48_each_trajectory_format_reads(
    two_chains: tuple[Path, np.ndarray], suffix: str, tolerance_nm: float, tmp_path: Path
) -> None:
    topology, frames = two_chains
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        group = mda.Universe(str(topology)).atoms
    path = _write(group, frames, tmp_path / f"ab{suffix}")
    with opened_universe(topology, path) as universe:
        read = positions_nm(universe.atoms, range(3))
    assert read.shape == (3, len(group), 3)
    written_nm = frames.astype(np.float32).astype(np.float64) * 0.1
    assert np.max(np.abs(read - written_nm)) <= tolerance_nm
    assert 2.0 * math.ldexp(1.0, -23) * 13.0 == pytest.approx(3.1e-6, abs=1e-8)
    assert not _held_open(path)


def test_ver48_frame_selection_and_the_time_gate(
    two_chains: tuple[Path, np.ndarray], tmp_path: Path
) -> None:
    times = [0.005 * k for k in range(1000)]
    window = select_frames(times, 0.005, last_ns=5.0, count=50)
    assert window.indices == tuple(range(19, 1000, 20))
    assert window.times_ns[1] - window.times_ns[0] == pytest.approx(0.1)
    # "Within 1 ns of the last" includes the frame exactly 1 ns before it.
    assert select_frames(times, 0.005, last_ns=1.0).indices == tuple(range(799, 1000))
    assert select_frames(times, 0.005, count=3).indices == (333, 666, 999)

    topology, frames = two_chains
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        group = mda.Universe(str(topology)).atoms
    dcd = _write(group, frames, tmp_path / "untimed.dcd")
    recorded, interval = frame_times(load_universe(topology, dcd))
    assert recorded == pytest.approx((0.0, 0.001, 0.002))
    assert interval == pytest.approx(0.001)
    with pytest.raises(StructureInputError, match=r"spanning 0\.002 ns at an interval of 0\.001"):
        select_frames(recorded, interval, last_ns=5.0)
    with pytest.raises(StructureInputError, match=r"count is 4, and the window holds 3"):
        select_frames(recorded, interval, count=4)


@pytest.mark.parametrize("dt_ps", [0.5, 1.0, 2.0, 2.5, 10.0, 20.0])
def test_ver48_the_last_ns_window_does_not_depend_on_the_float32_timestep(
    dt_ps: float, tmp_path: Path
) -> None:
    frames = 1001
    universe = mda.Universe.empty(4, trajectory=True)
    universe.load_new(
        np.random.default_rng(0).random((frames, 4, 3)).astype(np.float32), format=MemoryReader
    )
    topology, trajectory = tmp_path / "t.pdb", tmp_path / "t.dcd"
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        universe.atoms.write(str(topology))
        with mda.Writer(str(trajectory), 4, dt=dt_ps) as writer:
            for step in universe.trajectory:
                step.dt = dt_ps
                writer.write(universe.atoms)
        read = load_universe(topology, trajectory)
    times, interval = frame_times(read)
    span_ns = (frames - 1) * dt_ps / 1000.0
    for fraction in (0.1, 0.25, 0.5):
        window = select_frames(times, interval, last_ns=span_ns * fraction)
        assert len(window.indices) == round((frames - 1) * fraction) + 1


def test_ver48_artefact_round_trip_and_export(prepared: Path, tmp_path: Path) -> None:
    case = _case(tmp_path, _block(prepared))
    store = Store(tmp_path / "store")
    result = Session(store, write=False).run(Case.load(case), upto="structure")
    artefact = result.artefacts["structure"]
    path = artefact.payload["ensemble"]
    ensemble = AlignedEnsemble.read(path)
    assert ensemble.digest() == artefact.summary["payload_digest"]
    copy = ensemble.write(tmp_path / "copy.npz")
    again = AlignedEnsemble.read(copy)
    assert again.digest() == ensemble.digest()
    assert not artefact.hand_substituted

    script = (
        "from nanopnp.core.stages import create\n"
        "from nanopnp.io.artefact import StageInputs\n"
        "from nanopnp.pipeline.case import load_case, resolve\n"
        f"print(create('structure').key(StageInputs(resolved=resolve(load_case({str(case)!r})))).hash)\n"
    )
    other = subprocess.run(
        [sys.executable, "-c", script], capture_output=True, text=True, check=True
    )
    assert other.stdout.strip() == artefact.hash

    assert Session(store, write=False).run(Case.load(case), upto="structure").stages[-1].cached
    stored = store.get(artefact.schema, artefact.hash)
    assert stored is not None
    edited = AlignedEnsemble(
        positions_nm=ensemble.positions_nm + np.float32(0.001),
        element=ensemble.element,
        name=ensemble.name,
        resname=ensemble.resname,
        resid=ensemble.resid,
        icode=ensemble.icode,
        chain=ensemble.chain,
        header=ensemble.header,
    )
    edited.write(stored.payload["ensemble"])
    assert store.get(artefact.schema, artefact.hash).hand_substituted  # type: ignore[union-attr]

    pdb, dcd = ensemble.export(tmp_path / "export")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        reloaded = mda.Universe(str(pdb), str(dcd))
    assert len(reloaded.trajectory) == ensemble.frames
    assert np.array_equal(reloaded.atoms.names, ensemble.name)
    assert np.max(np.abs(reloaded.atoms.positions / 10.0 - ensemble.positions_nm[0])) <= 1e-5
    assert json.loads(json.dumps(dict(ensemble.header)))["n"] == 12


@pytest.mark.parametrize(
    "chains",
    [["PROA", "PROA", "PROB", "PROB"], ["AA", "AA", "BB", "BB", "C", "C"]],
    ids=["segids", "mixed-length"],
)
def test_ver48_an_export_keeps_chains_distinct_whatever_their_keys(
    chains: list[str], tmp_path: Path
) -> None:
    atoms = len(chains)
    ensemble = AlignedEnsemble(
        positions_nm=np.random.default_rng(1).random((2, atoms, 3)).astype(np.float32),
        element=np.array(["C"] * atoms),
        name=np.array(["CA"] * atoms),
        resname=np.array(["ALA"] * atoms),
        resid=np.array([1, 2] * (atoms // 2)),
        icode=np.array([""] * atoms),
        chain=np.array(chains),
        header={},
    )
    pdb, _ = ensemble.export(tmp_path, stem="x")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        written = mda.Universe(str(pdb)).atoms
    ids = [str(value) for value in written.chainIDs]
    assert len(set(ids)) == len(set(chains)), ids
    assert [ids[i] == ids[0] for i in range(atoms)] == [chain == chains[0] for chain in chains]
    if chains[0] == "PROA":
        assert [str(value) for value in written.segids] == chains
    letters = ["A", "A", "B", "B", "C", "C"][:atoms]
    plain = dataclasses.replace(ensemble, chain=np.array(letters))
    pdb_plain, _ = plain.export(tmp_path, stem="plain")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        assert [str(v) for v in mda.Universe(str(pdb_plain)).atoms.chainIDs] == letters


def test_ver48_insertion_codes_survive_the_artefact_and_its_export(tmp_path: Path) -> None:
    ensemble = AlignedEnsemble(
        positions_nm=np.arange(12, dtype=np.float32).reshape(1, 4, 3),
        element=np.array(["N", "C", "N", "C"]),
        name=np.array(["N", "CA", "N", "CA"]),
        resname=np.array(["GLY", "GLY", "ALA", "ALA"]),
        resid=np.array([27, 27, 27, 27]),
        icode=np.array(["", "", "A", "A"]),
        chain=np.array(["A", "A", "A", "A"]),
        header={"n": 1},
    )
    again = AlignedEnsemble.read(ensemble.write(tmp_path / "icodes.npz"))
    assert again.icode.tolist() == ["", "", "A", "A"]
    assert again.digest() == ensemble.digest()

    pdb, _ = again.export(tmp_path / "export")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        residues = mda.Universe(str(pdb)).residues
    assert [(int(r.resid), str(r.icode).strip(), str(r.resname)) for r in residues] == [
        (27, "", "GLY"),
        (27, "A", "ALA"),
    ]


# FR-01
def test_ver48_rigid_move_superposes_to_zero(prepared: Path, tmp_path: Path) -> None:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        group = mda.Universe(str(prepared)).atoms
    rng = np.random.default_rng(7)
    frames = [group.positions]
    for _ in range(3):
        rotation = _rotation(rng.normal(size=3), rng.uniform(0.2, 2.5))
        frames.append(group.positions @ rotation.T + rng.uniform(-40.0, 40.0, 3))
    dcd = _write(group, np.stack(frames), tmp_path / "moved.dcd")
    case = _case(tmp_path, _block(prepared, trajectory=dcd))
    result = Session(Store(tmp_path / "store"), write=False).run(Case.load(case), upto="structure")
    summary = result.artefacts["structure"].summary
    rmsd = summary["superposition"]["rmsd_nm"]
    logger.info("superposition RMSD per frame: %s nm", rmsd)
    assert len(rmsd) == 4
    assert max(rmsd) <= 1e-5
    assert max(summary["drift_deg"]) <= 1e-3


def test_ver48_walk_rules(prepared: Path, tmp_path: Path) -> None:
    case = _case(tmp_path, _block(prepared))
    store = Store(tmp_path / "store")
    assert "region" in selected_stages(resolve(load_case(case)), None)
    assert selected_stages(resolve(load_case(case)), "solve")[-5:] == (
        "region",
        "mesh",
        "charge",
        "materials",
        "solve",
    )
    assert Session(store, write=False).run(Case.load(case), upto="case").stages[-1].name == "case"
    ran = Session(store, write=False).run(Case.load(case), upto="structure")
    assert [record.name for record in ran.stages] == ["case", "structure"]
    assert "structure" in ran.manifest.geometry_and_mesh
    assert set(ran.manifest.inputs["files"]) >= {"structure"}  # type: ignore[arg-type]

    plain = REPOSITORY / "examples" / "01-quickstart" / "quickstart.case.yaml"
    with pytest.raises(UnknownStageError, match=r"has no structure: section"):
        Session(store, write=False).run(Case.load(plain), upto="structure")


def test_ver48_a_sweep_over_a_structure_case_plans(prepared: Path, tmp_path: Path) -> None:
    from nanopnp.sweep.plan import plan_from_document

    case = _case(tmp_path, _block(prepared))
    sweep = tmp_path / "sweep.yaml"
    sweep.write_text(
        "schema: nanopnp/sweep/v0.5\n"
        "name: structure-sweep\n"
        f"base: {case}\n"
        "axes:\n"
        "  - {name: bias, path: boundary_conditions.bias_V, values: [0.05, 0.1]}\n",
        encoding="utf-8",
    )
    plan = plan_from_document(sweep)
    assert len(plan.points) == 2
    assert plan.warnings == ()


def test_ver48_axis_z_on_the_prepared_copy_is_refused_by_the_budget(
    prepared: Path, tmp_path: Path
) -> None:
    case = _case(tmp_path, _block(prepared, axis="z"))
    with pytest.raises(SymmetryGateError, match=r"Axis z displacement gate: .* \(tilt 4\.000"):
        Session(Store(tmp_path / "store"), write=False).run(Case.load(case), upto="structure")


def test_ver48_minimal_rotation_is_the_identity_on_z() -> None:
    assert np.array_equal(minimal_rotation(np.array([0.0, 0.0, 1.0])), np.eye(3))


# QR-12
def test_ver48_a_chain_wrapped_across_the_box_in_one_frame_is_refused(
    two_chains: tuple[Path, np.ndarray], tmp_path: Path
) -> None:
    topology, frames = two_chains
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        group = mda.Universe(str(topology)).atoms
    universe = load_universe(topology, _write(group, frames, tmp_path / "whole.dcd"))
    chosen = select(universe, selection="protein", chains="all", n=2)
    whole = positions_nm(chosen.group, range(3))
    check_chains_whole(chosen, whole, range(3))

    moved = frames.copy()
    pair_start = int(chosen.fit_index[10])
    moved[2, pair_start:] += np.array([0.0, 0.0, 100.0])
    dcd = _write(group, moved, tmp_path / "wrapped.dcd")
    wrapped = load_universe(topology, dcd)
    chosen = select(wrapped, selection="protein", chains="all", n=2)
    with pytest.raises(
        StructureInputError,
        match=r"chain A is split .* in frame 2: .* residues 17 and 18 lie 9\.\d{3} nm",
    ):
        check_chains_whole(chosen, positions_nm(chosen.group, range(3)), range(3))


# QR-12
def test_ver48_a_pair_across_an_inserted_residue_is_not_a_bonded_pair(
    two_chains: tuple[Path, np.ndarray],
) -> None:
    topology, _ = two_chains
    chosen = select(load_universe(topology), selection="protein", chains="all", n=2)
    positions = positions_nm(chosen.group, [0])
    positions[0, int(chosen.fit_index[10]) :] += np.array([0.0, 0.0, 10.0])
    with pytest.raises(StructureInputError, match="residues 17 and 18 lie"):
        check_chains_whole(chosen, positions, [0])

    resid, icode = chosen.atoms.resid.copy(), chosen.atoms.icode.copy()
    resid[chosen.fit_index[20]], icode[chosen.fit_index[20]] = 17, "A"
    inserted = dataclasses.replace(
        chosen, atoms=dataclasses.replace(chosen.atoms, resid=resid, icode=icode)
    )
    check_chains_whole(inserted, positions, [0])


# QR-12
def test_ver48_a_selection_without_consecutive_residues_has_nothing_to_check(
    two_chains: tuple[Path, np.ndarray],
) -> None:
    topology, _ = two_chains
    chosen = select(load_universe(topology), selection="protein", chains="all", n=2)
    lone = dataclasses.replace(chosen, fit_index=chosen.fit_index[:1])
    check_chains_whole(lone, positions_nm(chosen.group, [0]), [0])


# QR-12
def test_ver48_the_deposited_2wcd_has_no_pair_near_the_wrap_bound() -> None:
    universe = load_universe(PDB)
    chosen = select(universe, selection="protein", chains=DODECAMER, n=12)
    positions = positions_nm(chosen.group, [0])
    check_chains_whole(chosen, positions, [0])
    carbons = {
        (str(chosen.atoms.chain[i]), int(chosen.atoms.resid[i])): int(i)
        for i in chosen.fit_index
        if not str(chosen.atoms.icode[i])
    }
    gaps = [
        float(
            np.linalg.norm(positions[0, carbons[key]] - positions[0, carbons[key[0], key[1] + 1]])
        )
        for key in carbons
        if (key[0], key[1] + 1) in carbons
    ]
    assert len(gaps) == 3408
    assert max(gaps) == pytest.approx(0.3856, abs=1e-4)


def test_ver48_a_dcd_reports_its_frame_times_without_decoding_a_frame(
    two_chains: tuple[Path, np.ndarray], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    topology, frames = two_chains
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        group = mda.Universe(str(topology)).atoms
        path = tmp_path / "timed.dcd"
        merged = mda.Merge(group)
        merged.load_new(np.asarray(frames, dtype=np.float32), format=MemoryReader)
        with mda.Writer(str(path), merged.atoms.n_atoms, dt=2.5, istart=2, nsavc=2) as writer:
            for step in merged.trajectory:
                step.dt = 2.5
                writer.write(merged.atoms)
        universe = load_universe(topology, path)
        decoded = tuple(float(step.time) * 1e-3 for step in universe.trajectory)

    def refuse(*args: object, **kwargs: object) -> None:
        raise AssertionError("a frame was decoded")

    reader = type(universe.trajectory)
    for name in ("_read_next_timestep", "_read_frame", "_read_frame_with_aux"):
        monkeypatch.setattr(reader, name, refuse)
    times, interval = frame_times(universe)

    assert times == decoded
    assert interval == pytest.approx(2.5e-3)


def test_ver48_a_dcd_reader_without_its_header_is_decoded_for_its_frame_times(
    two_chains: tuple[Path, np.ndarray], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    topology, frames = two_chains
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        group = mda.Universe(str(topology)).atoms
        dcd = _write(group, frames, tmp_path / "plain.dcd")
        universe = load_universe(topology, dcd)
        decoded = tuple(float(step.time) * 1e-3 for step in universe.trajectory)
        real = universe.trajectory._file

        class Headerless:
            asked = False

            def __getattr__(self, name: str) -> object:
                # Only the first read fails: the reader decodes frames through the same header.
                if name == "header" and not self.asked:
                    self.asked = True
                    raise AttributeError(name)
                return getattr(real, name)

            def __len__(self) -> int:
                return len(real)

        monkeypatch.setattr(universe.trajectory, "_file", Headerless())
        times, _ = frame_times(universe)

    assert times == decoded


def test_ver48_structure_beside_a_supplied_mesh_is_refused(tmp_path: Path) -> None:
    case = _case(tmp_path, _block(PDB, chains=DODECAMER))
    text = case.read_text().replace(
        "structure:\n", "inputs:\n  mesh: {path: pore.msh, format: msh41}\nstructure:\n", 1
    )
    case.write_text(text)
    with pytest.raises(CaseValidationError, match=r"structure: section and supplies inputs.mesh"):
        resolve(load_case(case))


CHANNEL_DISPLACEMENT_2WCD_NM = 0.00732
"""The channel's axis of the prepared 2WCD against its ring axis (§5.2 NOTE on stage 1)."""

CHANNEL_STRAIGHTNESS_2WCD_NM = 0.01477
"""The farthest of 2WCD's plane centres from its channel's line, half the warning's limit."""


def test_ver48_2wcd_channel_axis_agrees_with_its_ring_axis(
    prepared: Path, structure_2wcd: Path, tmp_path: Path
) -> None:
    # A channel's axis taken from a void of the wall, or signed or placed wrongly, leaves the
    # ring's axis by nanometres; the recorded distance is what the budget for `z` rests on.
    from nanopnp.structure.axis import z_displacement

    ring_case = _case(tmp_path, _block(prepared), name="ring")
    ring = Session(Store(structure_2wcd), write=False).run(Case.load(ring_case), upto="structure")
    assert ring.stages[-1].cached
    ring_axis = ring.artefacts["structure"].summary["axis"]
    assert ring_axis["method"] == "permutation"

    case = _case(tmp_path, _block(prepared, axis="cavity"), name="cavity")
    cavity = _run(case, tmp_path / "store")
    axis = cavity.header["axis"]
    assert axis["method"] == "channel"
    assert cavity.header["gates"]["coverage"]["measured"] == 1.0

    rotation = np.asarray(ring_axis["rotation"])
    direction = rotation @ np.asarray(axis["file_frame"]["axis"])
    point = rotation @ (
        np.asarray(axis["file_frame"]["centroid_nm"]) - np.asarray(ring_axis["foot_nm"])
    )
    aligned = AlignedEnsemble.read(ring.artefacts["structure"].payload["ensemble"])
    heights = aligned.positions_nm.mean(axis=0)[aligned.name == "CA"][:, 2]
    found = z_displacement(direction, point, (float(heights.min()), float(heights.max())))
    logger.info(
        "2WCD channel against ring: %.5f nm (tilt %.4f deg, offset %.5f nm); straightness %.5f nm",
        found.displacement_nm,
        found.tilt_deg,
        found.offset_nm,
        axis["file_frame"]["straightness_nm"],
    )
    assert abs(found.displacement_nm - CHANNEL_DISPLACEMENT_2WCD_NM) <= 1e-4
    assert abs(found.tilt_deg - 0.0418) <= 1e-3
    assert abs(found.offset_nm - 0.00946) <= 1e-4
    frame = axis["file_frame"]
    assert (frame["planes"], frame["centres"], frame["iterations"]) == (28, 28, 3)
    assert abs(frame["straightness_nm"] - CHANNEL_STRAIGHTNESS_2WCD_NM) <= 1e-4
    assert "warnings" not in cavity.header, "2WCD's channel is straight: no warning, no digest move"

    monomer = _case(tmp_path, _block(prepared, point_group="C1"), name="monomer")
    routed = _run(monomer, tmp_path / "store")
    assert routed.header["axis"]["method"] == "channel"
    assert routed.header["axis"]["file_frame"] == axis["file_frame"]
    assert np.array_equal(routed.positions_nm, cavity.positions_nm)


def test_ver48_the_channel_revision_keys_only_the_channel(
    prepared: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A channel case stored before its axis moved would be a cache hit on the old axis, and a
    # ring case re-keyed by the channel's revision would run again for nothing.
    from nanopnp.io.artefact import StructureArtefact
    from nanopnp.structure import cavity, stage

    ring = {
        "ring-auto": _block(prepared),
        "ring-z": _block(prepared, axis="z"),
    }
    channel = {
        "channel-cavity": _block(prepared, axis="cavity"),
        "channel-c1": _block(prepared, point_group="C1"),
        "channel-c1-z": _block(prepared, point_group="C1", axis="z"),
    }

    def keys() -> dict[str, tuple[dict[str, object], str]]:
        found = {}
        for name, block in {**ring, **channel}.items():
            structure = resolve(load_case(_case(tmp_path, block, name=name))).structure
            assert structure is not None
            parameters = stage.structure_parameters(structure)
            found[name] = (parameters, StructureArtefact(parameters=parameters).hash)
        return found

    before = keys()
    for name in ring:
        assert "channel_axis_revision" not in before[name][0], name
    for name in channel:
        assert before[name][0]["channel_axis_revision"] == cavity.CHANNEL_AXIS_REVISION, name

    monkeypatch.setattr(stage, "CHANNEL_AXIS_REVISION", cavity.CHANNEL_AXIS_REVISION + 1)
    after = keys()
    for name in ring:
        assert after[name][1] == before[name][1], name
    for name in channel:
        assert after[name][1] != before[name][1], name
