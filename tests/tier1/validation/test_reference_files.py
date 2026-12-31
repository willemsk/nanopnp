"""VER-156 — the reference files say what they hold (VAL-07, VAL-08, VAL-10, VAL-16, VAL-17)."""

from __future__ import annotations

import json
import math
import shutil
from collections.abc import Sequence
from pathlib import Path

import numpy as np
import pytest
import yaml

from nanopnp import Case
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
    PROFILE_LIMIT_V,
    PROFILE_MAPS_FILE,
    PROFILE_SOURCE,
    RECORD_FILE,
    TABLES,
    WALL_FILE,
    WALL_SOURCE,
    check_case,
    judge,
    main,
    make_charge,
    make_tables,
    missing,
    stamped,
)
from nanopnp_dev.reference_index import (
    CURRENT_COLUMNS,
    FOLDER,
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
from tests import REPOSITORY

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
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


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
            _put(
                folder / source, "% Data", "% Collected by: Florian", names, "150,50,80,1,1.6,0.02"
            )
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


def test_ver156_the_tables_keep_the_authors_rows_and_name_the_collector_in_full(
    archive: Path, tmp_path: Path
) -> None:
    out = tmp_path / "made"
    assert _tables(archive, out) == 0
    names = {entry.name for entry in read_index(out).files}
    assert names == {*TABLES, PROFILE_FILE, PROFILE_MAPS_FILE}
    for name, (source, _) in TABLES.items():
        kept = (archive / source).read_bytes()
        if name == MEASURED_FILE:
            kept = kept.replace(b": Florian\n", b": Florian L. R. Lucas\n")
        assert (out / name).read_bytes() == kept
        assert len(read(name, out).values) == len(TABLES[name][1])
    model = read(MEASURED_FILE, out).entry.model
    assert "Florian L. R. Lucas" in model and "Kherim Willems" in model
    entry = read(PORE_FILE, out).entry
    assert entry.model == "none.mph, COMSOL 5.4"
    assert entry.sources[0].sha256 == file_hash(archive / PORE_SOURCE)


@pytest.mark.parametrize(
    "line",
    [
        "",
        "% Collected by: A Name\n",
        "% Collected by: A Name\r\n",
        "% Collected by: Florian\r\n",
        "% Collected by: Florian\n" * 2,
    ],
)
def test_ver156_a_measured_table_whose_collector_is_not_the_one_we_name_is_refused(
    archive: Path, tmp_path: Path, line: str
) -> None:
    path = archive / TABLES[MEASURED_FILE][0]
    text = path.read_text(encoding="utf-8")
    changed = text.replace("% Collected by: Florian\n", line)
    assert changed != text
    path.write_text(changed, encoding="utf-8", newline="\n")
    with pytest.raises(InvalidValueError, match="not exactly one line"):
        make_tables(archive, tmp_path / "made")
    assert not (tmp_path / "made" / MEASURED_FILE).exists()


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


def test_ver156_a_finished_solve_stands_for_no_other_charge_file(tmp_path: Path) -> None:
    # The case names the file by its path alone: taken up again after the file was made anew, the
    # earlier solve's numbers would be recorded beside the new file's digest.
    charge = tmp_path / "charge.yaml"
    charge.write_text("one", encoding="utf-8")
    case = check_case(tmp_path / "frames.pqr", charge)
    before = stamped(case, [charge], "abc")
    assert stamped(case, [charge], "abc") == before != stamped(case, [charge], "def")
    assert Case.loads(before).dumps() == case.dumps()
    charge.write_text("two", encoding="utf-8")
    assert stamped(case, [charge], "abc") != before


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


def test_ver156_each_committed_file_has_the_digest_that_its_index_states() -> None:
    entries = read_index().files
    kept = {path.name for path in FOLDER.iterdir()} - {INDEX_FILE, "README.md"}
    assert {entry.name for entry in entries} == kept
    assert [entry.name for entry in entries if file_hash(FOLDER / entry.name) != entry.sha256] == []


# Read by hand from the author's own files at 150 mM and -100 mV: the columns after the salt and
# the bias, or for the pore's integrals its volume, the two ions and their charge.
CURRENT_ROWS = {
    "currents-epnp-ns.csv": (-142.33572466213758, -124.34763105654805, -0.9020560958103232),
    "currents-pnp-ns.csv": (-199.03020013206114, -169.49620984127625, -1.089173044087262),
    "currents-no-concentration.csv": (
        -170.2984699504832,
        -146.96853086978064,
        -0.8698330875294733,
    ),
    "currents-no-wall.csv": (-164.982293813867, -146.87575952759923, -1.2143153973878686),
    "currents-no-steric.csv": (-143.74910324697734, -121.92756112317525, -0.8475744985179156),
}
PORE_ROWS = {
    PORE_FILE: (3.8402638890682003e-25, 9.825060444343484e-23, 2.0113140210473932e-23),
    WALL_FILE: (1.2952393152926088e-25, 5.0708130188606495e-23, 4.7731638257203764e-24),
}
# scd_ions of the pore, of its wall's layer and of the rest; the last file is not committed.
CHARGES_C = (7.539119247697713e-18, 4.4320505208140195e-18, 3.1070687268836823e-18)


def _row(name: str) -> dict[str, float]:
    values = read(name).values
    at = np.isclose(values["concentration_M"], 0.15) & np.isclose(values["bias_V"], -0.1)
    if "steric_correction" in values:
        at &= values["steric_correction"] == 1.0
    (row,) = np.flatnonzero(at)
    return {key: float(column[row]) for key, column in values.items()}


@pytest.mark.parametrize("name", CURRENT_ROWS)
def test_ver156_a_row_of_each_table_of_currents_is_the_authors(name: str) -> None:
    current, cation, water = CURRENT_ROWS[name]
    row = _row(name)
    assert row["current_A"] == pytest.approx(current * 1e-12, rel=1e-14)
    assert row["cation_current_A"] == pytest.approx(cation * 1e-12, rel=1e-14)
    assert row["eof_m3_s"] == pytest.approx(water * 1e-18, rel=1e-14)


def test_ver156_the_measured_currents_credit_who_collected_and_who_analysed_them() -> None:
    head = (FOLDER / MEASURED_FILE).read_text(encoding="utf-8").splitlines()[1:3]
    assert head == ["% Collected by: Florian L. R. Lucas", "% Analyzed by: Kherim Willems"]


def test_ver156_a_row_of_the_measured_currents_is_the_authors() -> None:
    row = _row(MEASURED_FILE)
    assert row["measured_A"] == pytest.approx(-141.1493225e-12, rel=1e-14)
    assert row["sd_A"] == pytest.approx(3.622722127e-12, rel=1e-14)


@pytest.mark.parametrize("name", PORE_ROWS)
def test_ver156_a_row_of_the_pores_integrals_is_the_authors(name: str) -> None:
    volume, cation, anion = PORE_ROWS[name]
    row = _row(name)
    assert row["volume_nm3"] == pytest.approx(volume * 1e27, rel=1e-14)
    assert row["cation_mol"] == pytest.approx(cation, rel=1e-14)
    assert row["anion_mol"] == pytest.approx(anion, rel=1e-14)


def test_ver156_the_charge_in_the_middle_is_the_pores_less_its_wall_layers() -> None:
    whole, layer = _row(PORE_FILE)["charge_e"], _row(WALL_FILE)["charge_e"]
    pore_C, layer_C, middle_C = CHARGES_C
    assert whole == pytest.approx(pore_C / ELEMENTARY_CHARGE, rel=1e-14)
    assert layer == pytest.approx(layer_C / ELEMENTARY_CHARGE, rel=1e-14)
    assert whole - layer == pytest.approx(middle_C / ELEMENTARY_CHARGE, rel=1e-12)


def test_ver156_the_averaged_potential_has_the_authors_value_at_the_authors_height() -> None:
    values = read(PROFILE_FILE).values
    at = np.isclose(values["concentration_M"], 0.15) & np.isclose(values["z_nm"], -1.036)
    assert values["potential_V"][at] == pytest.approx([-0.058706941317597114], rel=1e-14)


def test_ver156_our_average_of_each_map_is_the_references_own_at_every_height() -> None:
    # OPN-01 rests on this: a profile taken for another salt's, or a map's radius misread, shows.
    own, maps = read(PROFILE_FILE).values, read(PROFILE_MAPS_FILE).values
    assert set(np.round(1e3 * maps["concentration_M"])) == set(MAPS)
    for salt in MAPS:
        ours = np.isclose(maps["concentration_M"], 1e-3 * salt)
        theirs = np.isclose(own["concentration_M"], 1e-3 * salt)
        np.testing.assert_allclose(maps["z_nm"][ours], own["z_nm"][theirs], atol=1e-9)
        gap = np.abs(maps["potential_V"][ours] - own["potential_V"][theirs])
        assert gap.size == 378
        assert np.max(gap) < PROFILE_LIMIT_V == 5e-4, salt


def test_opn01_the_reference_at_150_mM_gives_the_tables_peaks_and_the_texts_means() -> None:
    # Two quantities of one profile: a peak read as a mean, or a mean as a peak, is off by 11 mV
    # or more. The thesis parts the constriction from the lumen at 1.6 nm.
    values = read(PROFILE_FILE).values
    at = np.isclose(values["concentration_M"], 0.15)
    z_nm, potential_mV = values["z_nm"][at], 1e3 * values["potential_V"][at]
    narrow = z_nm < 1.6
    lumen = potential_mV[(z_nm > 4.0) & (z_nm < 6.0)].min()
    constriction = potential_mV[narrow].min()
    assert lumen == potential_mV[~narrow].min()
    assert lumen == pytest.approx(-29.23, abs=5e-3)
    assert constriction == pytest.approx(-58.71, abs=5e-3)
    # The table prints -29 and -57 mV, which the reference's own output meets within 2 mV.
    assert [lumen, constriction] == pytest.approx([-29.0, -57.0], abs=2.0)

    # The text prints -14 and -47 mV, met within half its last digit, and at this salt alone.
    def means(salt_M: float) -> list[float]:
        held = np.isclose(values["concentration_M"], salt_M)
        z, v = values["z_nm"][held], 1e3 * values["potential_V"][held]
        parts = (z > 1.6, z < 1.6)
        return [float(np.trapezoid(v[part], z[part]) / np.ptp(z[part])) for part in parts]

    printed = pytest.approx([-14.0, -47.0], abs=0.5)
    assert [salt for salt in np.unique(values["concentration_M"]) if means(salt) == printed] == [
        pytest.approx(0.15)
    ]


def test_val16_every_limit_of_the_charge_files_record_is_met() -> None:
    path = REPOSITORY / "docs" / "project" / RECORD_FILE
    record = json.loads(path.read_text(encoding="utf-8"))
    judged = {row["quantity"]: row for row in record["rows"]}
    assert set(LIMITS) < set(judged)
    assert len(judged) == len(LIMITS) + 13
    for name, row in judged.items():
        limit, relative = LIMITS.get(name, (PLANE_LIMIT, True))
        assert (row["limit"], row["relative"]) == (limit, relative)
        # Below a height, the charge is judged against the whole.
        whole = judged["charge_e"]["frames"] if name.startswith("charge_") else row["frames"]
        moved = abs(row["charge_file"] - row["frames"]) / (abs(whole) if relative else 1.0)
        assert moved == pytest.approx(row["difference"], rel=1e-9, abs=1e-15)
        assert moved < limit, name
        assert row["passes"] is True
    assert record["passes"] is True
    assert record["machine"]["dirty"] is False
    files = {name: file_hash(FOLDER / name) for name in record["charge_file"]}
    assert files == record["charge_file"]
    assert CHARGE_FILE in files
