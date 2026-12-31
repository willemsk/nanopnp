"""VER-156 — the reference files say what they hold (VAL-07, VAL-08, VAL-10, VAL-16, VAL-17)."""

from __future__ import annotations

import math
import shutil
from collections.abc import Sequence
from pathlib import Path

import numpy as np
import pytest
import yaml

from nanopnp.charge.fields import load_field
from nanopnp.core.constants import ELEMENTARY_CHARGE
from nanopnp.core.errors import InvalidValueError
from nanopnp.core.hashing import file_hash
from nanopnp.geometry.profile import load_profile
from nanopnp.mesh.reference import REFERENCE_PROFILE
from nanopnp.post.pore import innermost
from nanopnp_dev import reference_files
from nanopnp_dev.paper import FRAMES
from nanopnp_dev.reference_files import (
    BULK_SOURCE,
    CHARGE_FILE,
    LIMITS,
    MAPS,
    MARGIN_NM,
    PLANE_LIMIT,
    PORE_FILE,
    PORE_SOURCE,
    PROFILE_FILE,
    PROFILE_MAPS_FILE,
    PROFILE_SOURCE,
    TABLES,
    WALL_SOURCE,
    judge,
    main,
    make_charge,
    make_tables,
    missing,
)
from nanopnp_dev.reference_index import (
    CURRENT_COLUMNS,
    INDEX_FILE,
    MEASURED_FILE,
    PORE_COLUMNS,
    WALL_COLUMNS,
    Column,
    ReferenceFile,
    Source,
    column_names,
    read,
    read_index,
    write_entries,
)

NAME = "currents.csv"
ROW = "150,-50,-80,-60,-20,1.6,1.2,0.4,-0.25,5"


def commit_table(
    folder: Path, name: str, columns: Sequence[Column], rows: Sequence[str], *comments: str
) -> Path:
    """Write a table and its entry of the folder's index, and return the folder."""
    header = "% " + ",".join(column_names(columns))
    (folder / name).write_text("\n".join([*comments, header, *rows]) + "\n", encoding="utf-8")
    digest = file_hash(folder / name)
    write_entries(folder, [_entry(name, digest, columns)])
    return folder


def _entry(name: str, digest: str, columns: Sequence[Column]) -> ReferenceFile:
    return ReferenceFile(
        name=name,
        holds="invented numbers",
        made="written by the test",
        sources=(Source(path=f"figure_data/{name}", sha256=digest),),
        sha256=digest,
        model="none",
        taken_over="nothing",
        weight="none",
        columns=tuple(columns),
    )


@pytest.fixture
def folder(tmp_path: Path) -> Path:
    return commit_table(tmp_path, NAME, CURRENT_COLUMNS, [ROW], "% Model,none")


def _edit_index(folder: Path, column: int, **changes: object) -> None:
    path = folder / INDEX_FILE
    index = yaml.safe_load(path.read_text(encoding="utf-8"))
    held = index["files"][0]["columns"][column]
    for key, value in changes.items():
        if value is None:
            del held[key]
        else:
            held[key] = value
    path.write_text(yaml.safe_dump(index), encoding="utf-8")


def test_ver156_a_table_reads_in_our_unit_and_sign(folder: Path) -> None:
    values = read(NAME, folder).values
    assert values["concentration_M"][0] == pytest.approx(0.15)
    assert values["bias_V"][0] == pytest.approx(-0.05)
    assert values["current_A"][0] == pytest.approx(-80e-12)
    assert values["conductance_S"][0] == pytest.approx(1.6e-9)
    assert values["eof_m3_s"][0] == pytest.approx(-0.25e-18)
    assert values["water_conductance_m3_Vs"][0] == pytest.approx(5e-18)


def test_ver156_a_sign_against_ours_turns_the_column(folder: Path) -> None:
    _edit_index(folder, 2, sign=-1)
    assert read(NAME, folder).values["current_A"][0] == pytest.approx(80e-12)


def test_ver156_an_integral_whose_header_is_no_comment_reads_in_our_unit(tmp_path: Path) -> None:
    row = "1,1,1,1,1,1,150,0,1.3E-25,2.0E-23,1.0E-23,-3.204353268E-19"
    path = tmp_path / NAME
    path.write_text(
        "\n".join(["% Table,none", ",".join(column_names(WALL_COLUMNS)), row]) + "\n",
        encoding="utf-8",
    )
    write_entries(tmp_path, [_entry(NAME, file_hash(path), WALL_COLUMNS)])
    values = read(NAME, tmp_path).values
    assert values["volume_nm3"][0] == pytest.approx(130.0)
    assert values["charge_e"][0] == pytest.approx(-2.0)


def test_ver156_a_changed_byte_is_refused(folder: Path) -> None:
    path = folder / NAME
    path.write_bytes(path.read_bytes().replace(b"-80", b"-81"))
    with pytest.raises(InvalidValueError, match="SHA-256"):
        read(NAME, folder)


def test_ver156_another_header_is_refused(folder: Path) -> None:
    # The two ions' currents swapped in the header alone, under a digest that is up to date.
    path = folder / NAME
    text = path.read_text(encoding="utf-8")
    swapped = text.replace("current_cation", "x").replace("current_anion", "current_cation")
    path.write_text(swapped.replace("x (pA)", "current_anion (pA)"), encoding="utf-8")
    write_entries(folder, [_entry(NAME, file_hash(path), CURRENT_COLUMNS)])
    with pytest.raises(InvalidValueError, match="another name"):
        read(NAME, folder)


@pytest.mark.parametrize("key", ["unit", "sign"])
def test_ver156_a_column_with_no_unit_or_no_sign_is_refused(folder: Path, key: str) -> None:
    _edit_index(folder, 2, **{key: None})
    with pytest.raises(InvalidValueError, match=rf"files\.0\.columns\.2\.{key}"):
        read(NAME, folder)


def test_ver156_an_entry_set_again_replaces_the_one_of_its_name(folder: Path) -> None:
    commit_table(folder, "other.csv", CURRENT_COLUMNS, [ROW])
    commit_table(folder, NAME, CURRENT_COLUMNS, [ROW.replace("-80", "-90")])
    assert [entry.name for entry in read_index(folder).files] == [NAME, "other.csv"]
    assert read(NAME, folder).values["current_A"][0] == pytest.approx(-90e-12)


SALTS_MM = (*MAPS, 1000)
BIASES_MV = (-100, 0, 100)


def _potential(r_nm: np.ndarray, z_nm: np.ndarray, salt_mM: float) -> np.ndarray:
    # Bilinear in r and z, so that a map holds it exactly between its nodes.
    return np.asarray(-1e-3 * (1.0 + salt_mM / 1000.0) * (5.0 + r_nm) * (1.0 + 0.1 * z_nm))


def _mean_V(limit_nm: np.ndarray, z_nm: np.ndarray, salt_mM: float) -> np.ndarray:
    # ∫ (5 + r) r dr / ∫ r dr = 5 + 2R/3.
    return _potential(2.0 * limit_nm / 3.0, z_nm, salt_mM)


def _walls_nm(z_nm: np.ndarray) -> np.ndarray:
    vertices = load_profile(REFERENCE_PROFILE).as_array()
    return innermost(np.stack([vertices, np.roll(vertices, -1, axis=0)], axis=1), z_nm)


def _put(path: Path, *lines: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _profile_rows(salt_mM: float, bias_mV: float) -> list[str]:
    # From the trans side to the cis side: the ends outside the pore, its heights between them.
    inside = np.linspace(-1.85, 12.2, 40)
    values = _mean_V(_walls_nm(inside) - MARGIN_NM, inside, salt_mM)
    rows = ["-250,NaN", f"-240,{1e-3 * bias_mV!r}"]
    rows += [f"{float(z)!r},{float(v)!r}" for z, v in zip(inside, values, strict=True)]
    return [*rows, "240,1e-6"]


@pytest.fixture(scope="module")
def whole(tmp_path_factory: pytest.TempPathFactory) -> Path:
    # The author's folder in small, with invented numbers.
    folder = tmp_path_factory.mktemp("archive")
    head = ["% Model,none.mph", "% Version,COMSOL 5.4", '% Date,"a day, a time"']
    for source, columns in TABLES.values():
        if columns is CURRENT_COLUMNS:
            _put(folder / source, *head, "% " + ",".join(column_names(columns)), ROW)
        elif columns not in (PORE_COLUMNS, WALL_COLUMNS):
            names = "% " + ",".join(column_names(columns))
            _put(folder / source, "% Data", "% Collected by: A Name", names, "150,50,80,1,1.6,0.02")
    pore, wall, bulk = [], [], []
    for salt in SALTS_MM:
        for bias in BIASES_MV:
            start = f"1,1,1,1,1,1,{salt},{bias}"
            pore.append(f"{start},3.0E-25,3E-23,2E-23,1,1,1,1,1,-6E-19")
            wall.append(f"{start},1.0E-25,1E-23,1E-23,-4E-19")
            bulk.append(f"{start},2.0E-25,2E-23,1E-23,-2E-19")
    classical = "0,0,0,0,0,0,5,0"
    pore.append(f"{classical},3.0E-25,3E-23,2E-23,1,1,1,1,1,-6E-19")
    wall.append(f"{classical},1.0E-25,1E-23,1E-23,-4E-19")
    bulk.append(f"{classical},2.0E-25,2E-23,1E-23,-2E-19")
    for source, columns, rows in (
        (PORE_SOURCE, PORE_COLUMNS, pore),
        (WALL_SOURCE, WALL_COLUMNS, wall),
        (BULK_SOURCE, WALL_COLUMNS, bulk),
    ):
        _put(folder / source, *head, ",".join(column_names(columns)), *rows)
    profiles = [row for salt in SALTS_MM for bias in BIASES_MV for row in _profile_rows(salt, bias)]
    _put(folder / PROFILE_SOURCE, *head, "% r,Height", *profiles)
    r_nm, z_nm = np.arange(0, 9) * 0.75, -5.0 + 0.5 * np.arange(41)
    for salt, source in MAPS.items():
        rows = [
            f"{r!r},{z!r},{float(_potential(r, z, salt))!r}"
            for z in z_nm.tolist()
            for r in r_nm.tolist()
        ]
        _put(folder / source, *head, "% r,z,V (V)", *rows)
    return folder


@pytest.fixture
def archive(whole: Path, tmp_path: Path) -> Path:
    return Path(shutil.copytree(whole, tmp_path / "archive"))


def _tables(archive: Path, out: Path, *more: str) -> int:
    return main(["tables", "--archive", str(archive), "--out", str(out), *more])


def test_ver156_the_tables_keep_the_authors_rows_and_name_no_colleague(
    archive: Path, tmp_path: Path
) -> None:
    out = tmp_path / "made"
    assert _tables(archive, out) == 0
    names = {entry.name for entry in read_index(out).files}
    assert names == {*TABLES, PROFILE_FILE, PROFILE_MAPS_FILE}
    for name, (source, _) in TABLES.items():
        kept = (archive / source).read_bytes()
        if name == MEASURED_FILE:
            kept = kept.replace(b"% Collected by: A Name\n", b"")
        assert (out / name).read_bytes() == kept
        assert len(read(name, out).values) == len(TABLES[name][1])
    entry = read(PORE_FILE, out).entry
    assert entry.model == "none.mph, COMSOL 5.4"
    assert entry.sources[0].sha256 == file_hash(archive / PORE_SOURCE)


def test_ver156_our_average_of_a_map_is_its_closed_form_with_and_without_the_margin(
    archive: Path, tmp_path: Path
) -> None:
    out = tmp_path / "made"
    assert make_tables(archive, out)
    values = read(PROFILE_MAPS_FILE, out).values
    own = read(PROFILE_FILE, out).values
    assert set(np.round(1e3 * own["concentration_M"])) == set(SALTS_MM)
    for salt in MAPS:
        at = np.isclose(values["concentration_M"], 1e-3 * salt)
        z_nm = values["z_nm"][at]
        assert len(z_nm) == 40
        walls = _walls_nm(z_nm)
        for name, margin in (("potential_V", MARGIN_NM), ("potential_to_wall_V", 0.0)):
            exact = _mean_V(walls - margin, z_nm, salt)
            np.testing.assert_allclose(values[name][at], exact, rtol=1e-12)


def test_ver156_a_map_that_the_references_average_does_not_match_fails_the_leg(
    archive: Path, tmp_path: Path
) -> None:
    # Two maps under each other's name: each average is smooth and plausible by itself.
    first, last = archive / MAPS[5], archive / MAPS[5000]
    held = first.read_bytes()
    first.write_bytes(last.read_bytes())
    last.write_bytes(held)
    assert _tables(archive, tmp_path / "made") == 1


def test_ver156_profiles_out_of_the_pore_tables_order_are_refused(
    archive: Path, tmp_path: Path
) -> None:
    path = archive / PROFILE_SOURCE
    head, rows = [], []
    for line in path.read_text(encoding="utf-8").splitlines():
        (head if line.startswith("%") else rows).append(line)
    each = len(rows) // (len(SALTS_MM) * len(BIASES_MV))
    _put(path, *head, *rows[each : 2 * each], *rows[:each], *rows[2 * each :])
    with pytest.raises(InvalidValueError, match="not in the order"):
        make_tables(archive, tmp_path / "made")


def test_ver156_the_middle_of_the_pore_is_the_pore_less_the_layer_at_its_wall(
    archive: Path, tmp_path: Path
) -> None:
    path = archive / BULK_SOURCE
    text = path.read_text(encoding="utf-8")
    path.write_text(text.replace("-2E-19", "-2.0000001E-19", 1), encoding="utf-8")
    with pytest.raises(InvalidValueError, match="scd_ions at row 1"):
        make_tables(archive, tmp_path / "made")


def test_ver156_a_table_left_out_is_in_neither_the_folder_nor_the_index(
    archive: Path, tmp_path: Path
) -> None:
    out = tmp_path / "made"
    assert _tables(archive, out, "--without", MEASURED_FILE) == 0
    assert not (out / MEASURED_FILE).exists()
    assert MEASURED_FILE not in {entry.name for entry in read_index(out).files}


def _frames(folder: Path, atoms: int = 2) -> Path:
    # Twelve protomers of one residue pair, their chains unnamed as in the author's frames, each
    # frame turned about the axis and lifted a little.
    folder.mkdir()
    for number, name in enumerate(FRAMES):
        lines = []
        for protomer in range(12):
            angle = 2.0 * math.pi * protomer / 12 + 0.01 * number
            for index in range(atoms):
                radius, z = 40.0 + 5.0 * index, 10.0 * index + 0.01 * number
                x, y = radius * math.cos(angle), radius * math.sin(angle)
                lines.append(
                    f"ATOM  {len(lines) + 1:5d}  CA  ALA X{index + 1:4d}    "
                    f"{x:8.3f}{y:8.3f}{z:8.3f} {-1.0 if index else 0.5:7.4f} 1.7000"
                )
        (folder / name).write_text("\n".join(lines) + "\n", encoding="utf-8")
    return folder


def test_ver156_the_charge_file_holds_the_frames_mean_charge_where_they_hold_it(
    tmp_path: Path,
) -> None:
    out = tmp_path / "made"
    header = make_charge(_frames(tmp_path / "frames"), out, q_net_e=-6.0)
    field = load_field(header)
    assert field.grid.spacing_nm == pytest.approx((0.02, 0.02))
    assert field.planar_integral_C() == pytest.approx(-6.0 * ELEMENTARY_CHARGE, rel=1e-6)
    # +6 e at r = 4.0 nm and z near 0, -12 e at r = 4.5 nm and z near 1 nm.
    z_nm, r_nm = field.grid.z_nm, field.grid.r_nm
    below = field.grid.integral(z_weight=(z_nm < 0.5).astype(float)) / ELEMENTARY_CHARGE
    assert below == pytest.approx(6.0, rel=1e-5)
    moment = field.grid.integral(weights={"r": field.grid.trapezium_weights("r") * r_nm})
    assert moment / ELEMENTARY_CHARGE == pytest.approx(6.0 * 4.0 - 12.0 * 4.5, rel=1e-3)
    height = field.grid.integral(z_weight=z_nm) / ELEMENTARY_CHARGE
    lift = float(np.mean(0.001 * np.arange(50)))
    assert height == pytest.approx(-12.0 * 1.0 - 6.0 * lift, rel=1e-4)
    entries = {entry.name: entry for entry in read_index(out).files}
    assert entries[CHARGE_FILE].sha256 == file_hash(header)
    sources = entries[CHARGE_FILE].sources
    assert [Path(source.path).name for source in sources] == list(FRAMES)


def test_ver156_frames_of_another_charge_are_refused(tmp_path: Path) -> None:
    with pytest.raises(InvalidValueError, match="must carry -72 e"):
        make_charge(_frames(tmp_path / "frames"), tmp_path / "made")


def test_ver156_a_short_or_missing_file_of_the_archive_is_named(
    archive: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    lengths = dict.fromkeys(reference_files.COUNTS, 1)
    lengths |= dict.fromkeys((PORE_SOURCE, WALL_SOURCE, BULK_SOURCE), 19)
    lengths |= {PROFILE_SOURCE: 18 * 43, **dict.fromkeys(MAPS.values(), 9 * 41)}
    monkeypatch.setattr(reference_files, "COUNTS", lengths)
    assert missing(archive, "tables") == []
    path = archive / MAPS[50]
    path.write_text(path.read_text(encoding="utf-8").rsplit("\n", 2)[0] + "\n", encoding="utf-8")
    (archive / WALL_SOURCE).unlink()
    assert missing(archive, "tables") == [
        f"{WALL_SOURCE} is not there.",
        f"{MAPS[50]} has 368 rows, and must have 369.",
    ]
    monkeypatch.setattr(reference_files, "FRAME_ATOMS", 24)
    frames = _frames(archive / "frames")
    (frames / FRAMES[3]).unlink()
    assert missing(archive, "check") == [f"frames/{FRAMES[3]} is not there."]


def test_ver156_the_record_judges_each_quantity_by_its_own_limit() -> None:
    frames = dict.fromkeys(LIMITS, 2.0)
    within = {
        name: 2.0 - 0.9 * limit * (2.0 if relative else 1.0)
        for name, (limit, relative) in LIMITS.items()
    }
    beyond = {
        name: 2.0 + 1.1 * limit * (2.0 if relative else 1.0)
        for name, (limit, relative) in LIMITS.items()
    }
    # Below a height that has almost no charge under it, the bound is a share of the whole.
    below, near, far = [-72.0, 0.01], [-72.0, 0.01 + 0.07], [-72.0, 0.01 + 0.08]
    assert pytest.approx(0.072) == 72.0 * PLANE_LIMIT
    assert all(row["passes"] for row in judge(frames, within, [1.0], below, near))
    assert [row["passes"] for row in judge(frames, beyond, [1.0], below, far)] == [
        *(False for _ in LIMITS),
        True,
        False,
    ]
    nothing = dict.fromkeys(LIMITS, math.nan)
    assert not any(row["passes"] for row in judge(frames, nothing, [], [-72.0], [math.nan]))
