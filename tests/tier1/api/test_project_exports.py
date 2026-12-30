"""A plot group's saved numbers are what the library samples, and its figure is sized and signed."""

from __future__ import annotations

import csv
import json
import struct
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Literal, cast

import numpy as np
import pytest
from matplotlib.colors import Normalize
from matplotlib.figure import Figure

from nanopnp.api.project import ACTIONS_RECORD, Project, exports
from nanopnp.api.project.results import ProjectResults
from nanopnp.api.results import RunData
from nanopnp.core.errors import MissingFileError
from nanopnp.core.hashing import canonical
from nanopnp.core.quantities import DISPLAY
from nanopnp.gui.geometry import lookup_table
from nanopnp.gui.web.analysis import map_palette
from nanopnp.io.results import (
    Column,
    ComparisonNode,
    Cut,
    GlobalGroup,
    LineGroup,
    MapGroup,
    MapLayers,
    PointGroup,
    Probe,
    ResultsFile,
    RunNode,
    SectionGroup,
    SetNode,
    SweepNode,
)
from nanopnp.materials.electrolyte import MOLAR_PER_SI
from nanopnp.plot.data import MapScale, cut_samples, pore_window, section_heights_nm
from nanopnp.plot.groups import map_figure
from nanopnp.post.fields import fluid_box_nm
from nanopnp.post.sections import section_values
from nanopnp.sweep.collect import DATASET_FILENAME, read_members
from nanopnp.sweep.run import MEMBERS_DIRNAME, MemberResult
from tests.tier1.api.test_project_results import _Solved, solved

__all__ = ["solved"]

QUANTITIES = ["potential", "c_Na+_mol_m3"]


@pytest.fixture(scope="module")
def grouped(solved: _Solved) -> Project:
    # The solved project with a sweep over its two runs, whose members carry their quantities as
    # a sweep writes them, a measured file, and a group of each kind.
    project = Project.open(solved.root)
    runs = [solved.relative(solved.first), solved.relative(solved.second)]
    sweep = project.root / "sweeps" / "bias"
    rows = []
    for index, run in enumerate(runs):
        member = MemberResult(
            index=index,
            point_id=f"p{index}",
            assignments={"boundary_conditions.bias_V": [0.0, -0.02][index]},
            wave=0,
            status="ok",
            quantities=RunData.open(project.root / run).record.quantities,
            directory=str(project.root / run),
        )
        member.write(sweep / MEMBERS_DIRNAME)
        rows.append(member.row())
    (sweep / DATASET_FILENAME).write_bytes(canonical({"schema": "test", "rows": rows}) + b"\n")
    project.results.write(
        ResultsFile(
            data=[
                RunNode(id="one", run=runs[0]),
                SetNode(id="both", runs=runs),
                SweepNode(id="bias", sweep="sweeps/bias"),
                ComparisonNode(id="pair", runs=(runs[0], runs[1])),
            ],
            probes=[Probe(id="p1", r_nm=0.0, z_nm=0.0), Probe(id="p2", r_nm=1.0, z_nm=-1.0)],
            cuts=[Cut(id="c1", axis="r", at_nm=0.5)],
            plot_groups=[
                LineGroup(id="line", data="both", cut="c1", quantities=QUANTITIES),
                SectionGroup(id="section", data="one", quantities=QUANTITIES, current=True),
                PointGroup(id="point", data="bias", quantity="potential", probes=["p1", "p2"]),
                MapGroup(id="map", data="one", quantity="potential"),
                MapGroup(id="logged", data="one", quantity="c_Na+_mol_m3", scale="log"),
                MapGroup(id="swept", data="bias", quantity="potential"),
                MapGroup(
                    id="flow",
                    data="one",
                    quantity="u_z",
                    layers=MapLayers(arrows="u_m_s", streamlines="u_m_s"),
                ),
                *(
                    MapGroup(id=f"pair-{view}", data="pair", quantity="potential", view=view)
                    for view in ("mirrored", "side_by_side", "difference", "relative")
                ),
            ],
        )
    )
    measured = solved.root.parent / "iv.csv"
    measured.write_text("V,I\n-0.01,1e-10\n", encoding="utf-8")
    project.results.add_dataset(
        measured,
        x=Column(column="V", key="bias_V", unit="V"),
        y=Column(column="I", key="current_A", unit="A"),
        id="iv",
    )
    held = project.results.read()
    project.results.write(
        held.model_copy(
            update={
                "plot_groups": [
                    *held.plot_groups,
                    GlobalGroup(id="global", data=["bias", "one", "iv"], quantities=["current_A"]),
                ]
            }
        )
    )
    return project


def _csv(path: Path) -> tuple[str, dict[str, list[str]]]:
    with path.open(encoding="utf-8", newline="") as handle:
        first = handle.readline()
        rows = list(csv.reader(handle))
    header, body = rows[0], rows[1:]
    return first, {name: [row[k] for row in body] for k, name in enumerate(header)}


def _npz(path: Path) -> tuple[dict[str, object], dict[str, np.ndarray]]:
    with np.load(path) as held:
        arrays = {name: held[name] for name in held.files}
    return json.loads(str(arrays.pop("header"))), arrays


def _floats(values: list[str] | np.ndarray) -> np.ndarray:
    return np.asarray([float(value) for value in values], dtype=np.float64)


def _both(project: Project, group: str, tmp_path: Path) -> list[dict[str, np.ndarray]]:
    # The CSV's columns and the NPZ's arrays, each as arrays: the two formats hold one table.
    _, columns = _csv(project.results.export_data(group, tmp_path / f"{group}.csv"))
    _, arrays = _npz(project.results.export_data(group, tmp_path / f"{group}.npz"))
    assert list(columns) == list(arrays)
    return [
        {name: np.asarray(values) for name, values in columns.items()},
        {name: np.asarray(values) for name, values in arrays.items()},
    ]


def _column(table: dict[str, np.ndarray], name: str, where: np.ndarray) -> np.ndarray:
    return _floats(table[name][where])


def test_ver140_d_an_exported_project_carries_the_record_of_actions_byte_for_byte(
    tmp_path: Path,
) -> None:
    project = Project.create(tmp_path / "project")
    assert not (project.export(tmp_path / "none") / ACTIONS_RECORD).parent.exists()
    record = project.root / ACTIONS_RECORD
    record.parent.mkdir()
    record.write_bytes(b'{"action": "read_window"}\n{"half": \r\n')
    copy = project.export(tmp_path / "copy")
    assert (copy / ACTIONS_RECORD).read_bytes() == record.read_bytes()
    assert Project.open(copy).problems() == ()


@pytest.mark.skipif(sys.platform == "win32", reason="a link needs a privilege there")
@pytest.mark.parametrize("folder", [False, True], ids=["the-file", "its-folder"])
def test_ver140_d_an_exported_project_carries_no_file_that_its_record_links_to(
    tmp_path: Path, folder: bool
) -> None:
    project = Project.create(tmp_path / "project")
    kept = tmp_path / "kept" / "actions.jsonl"
    kept.parent.mkdir()
    kept.write_text("the user's own\n", encoding="utf-8")
    record = project.root / ACTIONS_RECORD
    if folder:
        record.parent.symlink_to(kept.parent, target_is_directory=True)
    else:
        record.parent.mkdir()
        record.symlink_to(kept)
    copy = project.export(tmp_path / "copy")
    assert not (copy / ACTIONS_RECORD).parent.exists()


def test_ver114_i_a_line_groups_csv_and_npz_hold_the_cut_the_library_samples(
    grouped: Project, tmp_path: Path, solved: _Solved
) -> None:
    # A saved cut read off the screen's display units, or one run's series under the other's
    # name, differs from the library's samples in SI.
    runs = [solved.first, solved.second]
    fields = [grouped.results.fields(run) for run in runs]
    cut = Cut(id="c1", axis="r", at_nm=0.5)
    for table in _both(grouped, "line", tmp_path):
        for quantity in QUANTITIES:
            along, values = cut_samples(fields, quantity, cut)
            for run, held in zip(runs, values, strict=True):
                rows = (table["run"] == solved.relative(run)) & (table["quantity"] == quantity)
                np.testing.assert_array_equal(_column(table, "along_nm", rows), along)
                np.testing.assert_array_equal(_column(table, "value", rows), held)


def test_ver114_i_a_section_groups_csv_and_npz_hold_the_libraries_section_averages(
    grouped: Project, tmp_path: Path, solved: _Solved
) -> None:
    fields = grouped.results.fields(solved.first)
    for table in _both(grouped, "section", tmp_path):
        for quantity in QUANTITIES:
            found = section_values(fields, quantity, section_heights_nm(fields, quantity))
            rows = table["quantity"] == quantity
            np.testing.assert_array_equal(_column(table, "z_nm", rows), found.z_nm)
            np.testing.assert_array_equal(_column(table, "value", rows), found.average)


def test_ver114_i_a_point_groups_csv_and_npz_hold_each_probe_read_at_each_point(
    grouped: Project, tmp_path: Path, solved: _Solved
) -> None:
    # Each probe's value at each point, at the bias the point recorded: a probe's values paired
    # with another point's run, or the assigned bias, miss.
    r, z = np.array([0.0, 1.0]), np.array([0.0, -1.0])
    for table in _both(grouped, "point", tmp_path):
        for run in (solved.first, solved.second):
            read = grouped.results.fields(run).locate(r, z).read("potential")
            bias = RunData.open(run).record.quantities["bias_V"]
            for k, probe in enumerate(("p1", "p2")):
                rows = (table["run"] == solved.relative(run)) & (table["probe"] == probe)
                np.testing.assert_array_equal(_column(table, "value", rows), [read[k]])
                np.testing.assert_array_equal(_column(table, "bias_V", rows), [bias])


def test_ver114_i_a_global_groups_csv_and_npz_hold_the_records_and_the_measured_points(
    grouped: Project, tmp_path: Path, solved: _Solved
) -> None:
    members = {m.directory: m for m in read_members(grouped.root / "sweeps" / "bias")}
    for table in _both(grouped, "global", tmp_path):
        for run in (solved.first, solved.second):
            recorded = RunData.open(run).record.quantities
            rows = (table["source"] == "bias") & (table["run"] == solved.relative(run))
            assert str(run) in members
            np.testing.assert_array_equal(_column(table, "value", rows), [recorded["current_A"]])
            np.testing.assert_array_equal(_column(table, "bias_V", rows), [recorded["bias_V"]])
        rows = table["source"] == "iv"
        np.testing.assert_array_equal(_column(table, "bias_V", rows), [-0.01])
        np.testing.assert_array_equal(_column(table, "value", rows), [1e-10])


def test_ver114_i_a_maps_vtu_reads_back_its_runs_nodes_cells_and_values(
    grouped: Project, tmp_path: Path, solved: _Solved
) -> None:
    import meshio

    from nanopnp.post.fields import field_values

    points, cells, values = field_values(grouped.results.fields(solved.first), "potential")
    path = grouped.results.export_data("map", tmp_path / "map.vtu")
    found = meshio.read(path)
    np.testing.assert_array_equal(found.points[:, :2], points / 1e-9)
    np.testing.assert_array_equal(found.points[:, 2], 0.0)
    [block] = found.cells
    np.testing.assert_array_equal(block.data, cells)
    np.testing.assert_array_equal(found.point_data["values"], values)
    header, arrays = _npz(grouped.results.export_data("map", tmp_path / "map.npz"))
    np.testing.assert_array_equal(arrays["values"], values)
    assert header["units"] == "SI"


@pytest.mark.parametrize("view", ["difference", "relative"])
def test_ver125_d_a_saved_difference_holds_the_fluids_overlap_in_the_close_ups_colours(
    grouped: Project,
    tmp_path: Path,
    solved: _Solved,
    monkeypatch: pytest.MonkeyPatch,
    view: str,
) -> None:
    # Cut to the close-up, the data lack the reservoirs the map draws; coloured by every cell,
    # the saved figure and the map show one difference in two colours.
    first, second = (grouped.results.fields(run) for run in (solved.first, solved.second))
    low_r, high_r, low_z, high_z = fluid_box_nm(first, second)
    _, arrays = _npz(grouped.results.export_data(f"pair-{view}", tmp_path / f"pair-{view}.npz"))
    r, z = arrays["r_nm"], arrays["z_nm"]
    window = pore_window(first, second)
    assert high_r > window[1] and low_z < window[2] and high_z > window[3]
    # The cells have more than one size, so an integral over them needs the edges.
    r_edges, z_edges = arrays["r_edges_nm"], arrays["z_edges_nm"]
    assert [r_edges[0], r_edges[-1]] == pytest.approx([low_r, high_r], abs=1e-9)
    assert [z_edges[0], z_edges[-1]] == pytest.approx([low_z, high_z], abs=1e-9)
    np.testing.assert_allclose(0.5 * (r_edges[:-1] + r_edges[1:]), r, atol=1e-12)
    np.testing.assert_allclose(0.5 * (z_edges[:-1] + z_edges[1:]), z, atol=1e-12)
    spacing = np.sqrt((window[1] - window[0]) * (window[3] - window[2]) / 250_000)
    assert r_edges[1] - r_edges[0] == pytest.approx(spacing, rel=0.02)
    limits: list[tuple[float, float]] = []
    colours: list[object] = []

    def drawn(*args: object, **given: object) -> object:
        limits.append(cast("MapScale", given["scale"]).ends)
        colours.append(given["cmap"])
        return map_figure(*args, **given)  # type: ignore[arg-type]

    monkeypatch.setattr(exports, "map_figure", drawn)
    grouped.results.export_figure(f"pair-{view}", tmp_path / f"pair-{view}.png")
    factor = DISPLAY["potential"].per_SI
    shown = arrays["relative"] * 100.0 if view == "relative" else arrays["difference"] * factor
    grid_r, grid_z = np.meshgrid(r, z)
    near = shown[(grid_r < window[1]) & (grid_z > window[2]) & (grid_z < window[3])]
    reach = float(np.percentile(np.abs(near[np.isfinite(near)]), 99.0))
    assert limits == [pytest.approx((-reach, reach), rel=1e-12)]
    assert colours == ["RdBu"]
    # A range typed on the group is kept, with no middle colour at a value that is not zero.
    held = grouped.results.read()
    typed = [
        each.model_copy(update={"range": (0.001, 0.002)}) if each.id == f"pair-{view}" else each
        for each in held.plot_groups
    ]
    grouped.results.write(held.model_copy(update={"plot_groups": typed}))
    grouped.results.export_figure(f"pair-{view}", tmp_path / f"pair-{view}.png")
    grouped.results.write(held)
    per = 100.0 if view == "relative" else factor
    assert limits[1] == pytest.approx((0.001 * per, 0.002 * per), rel=1e-12)
    assert colours[1] == "viridis"


def _hue(colour: Sequence[float]) -> str:
    return "blue" if colour[2] > colour[0] else "red"


@pytest.mark.parametrize("named", [None, "diverging", "diverging_r"])
@pytest.mark.parametrize("positive", ["blue", "red"])
def test_ver114_j_a_saved_signed_map_gives_a_positive_value_the_screens_colour(
    grouped: Project, positive: Literal["blue", "red"], named: str | None
) -> None:
    # Drawn the other way round, a saved potential or difference reads with its sign reversed.
    held = grouped.results.read()
    chosen = [
        each.model_copy(update={"colour_map": named}) if each.id == "pair-difference" else each
        for each in held.plot_groups
    ]
    grouped.results.write(held.model_copy(update={"plot_groups": chosen}))
    try:
        figure = grouped.results.figure("pair-difference", positive=positive)
    finally:
        grouped.results.write(held)
    drawn = figure.axes[0].collections[0].get_cmap()
    screen = lookup_table(map_palette(True, named, positive))
    assert [_hue(drawn(0.0)), _hue(drawn(1.0))] == [_hue(screen[0]), _hue(screen[-1])]
    if named is None:
        assert _hue(drawn(1.0)) == positive


def _norm(figure: Figure) -> Normalize:
    return cast("Normalize", figure.axes[0].collections[0].norm)


def test_ver114_j_a_saved_map_takes_its_groups_scale_and_a_sweeps_one_range(
    grouped: Project, solved: _Solved
) -> None:
    # Drawn linear, or each point on its own range, a saved map shows other colours than the
    # screen's, and two points of one sweep cannot be compared.
    values = grouped.results.data("logged")["values"]
    logged = _norm(grouped.results.figure("logged"))
    low, high = float(values.min()) * MOLAR_PER_SI, float(values.max()) * MOLAR_PER_SI
    assert (logged.vmin, logged.vmax) == pytest.approx((low, high), rel=1e-12)
    middle = float(np.sqrt(low * high))
    # A value at or below the low end takes its colour, and is not left clear.
    np.testing.assert_allclose(logged(np.array([low, middle, high, -1.0])), [0.0, 0.5, 1.0, 0.0])

    factor = DISPLAY["potential"].per_SI
    every = [
        grouped.results.data("map" if point == 0 else "swept", point=point)["values"] * factor
        for point in (0, 1)
    ]
    whole = (min(float(v.min()) for v in every), max(float(v.max()) for v in every))
    assert whole != (float(every[0].min()), float(every[0].max()))
    for point in (0, 1):
        norm = _norm(grouped.results.figure("swept", point=point))
        assert (norm.vmin, norm.vmax) == pytest.approx(whole, rel=1e-12), point


def test_ver114_j_the_numbers_of_one_point_of_a_sweep_need_no_other_points_fields(
    grouped: Project, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    # Worked out with the numbers, the scale read every point, and failed where another's were gone.
    whole = grouped.results.data("swept", point=0)

    def gone(*_: object) -> tuple[float, float]:
        raise MissingFileError("the fields of another point are gone")

    monkeypatch.setattr(ProjectResults, "scale_of", gone)
    found = grouped.results.data("swept", point=0)
    assert all(np.array_equal(found[name], values) for name, values in whole.items())
    assert grouped.results.export_data("swept", tmp_path / "point.npz").is_file()
    assert len(exports.drawn_runs(grouped.results, "swept")) == 1


@pytest.mark.parametrize("view", ["difference", "relative"])
def test_ver125_d_a_difference_saved_with_a_log_scale_is_centred_on_a_symmetric_log(
    grouped: Project, view: str
) -> None:
    # A log scale holds no zero: every loss would take one colour, the low end's.
    held = grouped.results.read()
    logged = [
        each.model_copy(update={"scale": "log"}) if each.id == f"pair-{view}" else each
        for each in held.plot_groups
    ]
    linear = _norm(grouped.results.figure(f"pair-{view}"))
    grouped.results.write(held.model_copy(update={"plot_groups": logged}))
    try:
        norm = _norm(grouped.results.figure(f"pair-{view}"))
    finally:
        grouped.results.write(held)
    assert (norm.vmin, norm.vmax) == (linear.vmin, linear.vmax)
    top = float(linear.vmax or 0.0)
    width = 1e-3 * top
    # The stated form, sign(v) log10(1 + |v|/w), its ends at the bar's.
    at = np.array([-top, -width, 0.0, width, top])
    spread = np.sign(at) * np.log10(1.0 + np.abs(at) / width) / np.log10(1.0 + top / width)
    np.testing.assert_allclose(norm(at), 0.5 + 0.5 * spread, atol=1e-12)
    np.testing.assert_allclose(norm.inverse(norm(at)), at, atol=1e-9 * top)


def _png_width(path: Path) -> int:
    head = path.read_bytes()[:24]
    assert head[:8] == b"\x89PNG\r\n\x1a\n" and head[12:16] == b"IHDR"
    return int(struct.unpack(">I", head[16:20])[0])


@pytest.mark.parametrize(("width_mm", "dpi"), [(85, 300), (85, 600), (175, 300), (175, 600)])
def test_ver114_j_a_pngs_pixels_are_its_width_in_inches_at_its_dpi(
    grouped: Project, tmp_path: Path, width_mm: int, dpi: int
) -> None:
    # A figure saved with a tight box, or sized in another unit, misses a journal's column.
    path = grouped.results.export_figure("line", tmp_path / "line.png", width_mm=width_mm, dpi=dpi)
    assert _png_width(path) == round(width_mm / 25.4 * dpi)


@pytest.mark.parametrize("suffix", [".png", ".svg", ".pdf"])
def test_ver114_j_each_format_names_every_drawn_runs_manifest_hash(
    grouped: Project, tmp_path: Path, solved: _Solved, suffix: str
) -> None:
    # A figure that cannot be traced to its runs is no result (FR-25).
    path = grouped.results.export_figure("line", tmp_path / f"line{suffix}")
    held = path.read_bytes()
    for run in (solved.first, solved.second):
        assert RunData.open(run).record.manifest.encode() in held


GROUPS = (
    "line",
    "section",
    "point",
    "global",
    "map",
    "logged",
    "swept",
    "flow",
    "pair-mirrored",
    "pair-side_by_side",
    "pair-difference",
    "pair-relative",
)


@pytest.mark.parametrize("group", GROUPS)
def test_each_kind_of_group_draws_a_figure_and_saves_its_numbers(
    grouped: Project, tmp_path: Path, group: str
) -> None:
    # A smoke test of every kind and view: each draws, and its numbers are saved.
    figure = grouped.results.export_figure(group, tmp_path / f"{group}.png")
    assert figure.stat().st_size > 1000
    data = grouped.results.export_data(group, tmp_path / f"{group}.npz")
    assert data.is_file()
