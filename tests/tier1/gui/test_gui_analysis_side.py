"""Analysis's Python side over the solved project, without a browser: the tree, scenes, writes."""

from __future__ import annotations

import dataclasses
import io
import json
import math
import re
import shutil
import threading
from collections.abc import Callable, Iterator
from dataclasses import replace
from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np
import pytest
import yaml
from scipy.interpolate import RegularGridInterpolator

from nanopnp.api.project import Project, ProjectError
from nanopnp.api.project.results import ProjectResults
from nanopnp.api.results import (
    QuantityDifference,
    RunData,
    differences,
    quantity_differences,
)
from nanopnp.core.errors import InvalidValueError
from nanopnp.core.quantities import unit_of
from nanopnp.gui.geometry import lookup_table
from nanopnp.gui.web.analysis import (
    MAP_CELLS,
    AnalysisModel,
    GlobalSweep,
    cut_extremes,
    field_title,
    global_chart,
    group_words,
    probe_quantities,
    swept_units,
)
from nanopnp.gui.web.numbers import MINUS, science
from nanopnp.gui.workbench import scenes
from nanopnp.gui.workbench.follow import TOPICS_OF
from nanopnp.gui.workbench.frame import UNRECORDED, FrameSide
from nanopnp.gui.workbench.history import Step
from nanopnp.gui.workbench.interface import Arrays, Context, Look, Upload
from nanopnp.gui.workbench.opened import Opened
from nanopnp.gui.workbench.states import Workbench, boot
from nanopnp.gui.workbench.suites.analysis import (
    ARROW_HEAD,
    SCENE_TOPICS,
    SCRUB_TOPIC,
    AnalysisSide,
    _along,
    _arrow_top,
    _both,
    _cut_label,
    _floor_of,
    _probe_label,
    _Run,
    _told_apart,
    arrow_segments,
    marks,
    segments,
    streamline_segments,
)
from nanopnp.io.project import _TURNS
from nanopnp.io.results import (
    RESULTS_FILENAME,
    ComparisonNode,
    Cut,
    GlobalGroup,
    MapGroup,
    PointGroup,
    Probe,
    ResultsFile,
    RevolutionNode,
    RunNode,
    SweepNode,
    read_results,
    write_results,
)
from nanopnp.io.runs import RUN_RECORD_FILENAME, held_record
from nanopnp.plot.data import (
    ARROWS_ACROSS,
    DIFFERENCE_CELLS,
    DifferenceGrid,
    axial_cuts,
    cut_samples,
    difference_grid,
    field_arrows,
    field_streamlines,
    in_window,
    map_scale,
    pore_window,
    qoi_rows,
    section_heights_nm,
)
from nanopnp.post.fields import (
    FIELDS_FILENAME,
    FieldDifference,
    SolutionFields,
    field_difference_at,
    field_values,
    fluid_box_nm,
    quantity_name,
)
from nanopnp.post.sections import section_values
from nanopnp.post.streamlines import STREAMLINES_ACROSS
from nanopnp.sweep.collect import read_members
from nanopnp.sweep.plan import PLAN_FILENAME, read_plan, write_plan
from tests.gui.gui_heard import formed, redrawn

Call = Callable[[Context], object]


class Bench:
    def __init__(self, opened: Opened) -> None:
        self.opened = opened
        self.side = AnalysisSide(opened)
        project = opened.project
        assert project is not None
        self.project: Project = project
        self.root = str(project.root)
        self.file = project.root / RESULTS_FILENAME

    def context(self) -> Context:
        return Context(project=self.project)

    def results(self) -> ResultsFile:
        found = read_results(self.project.root)
        assert found is not None
        return found

    def written(self, call: Call) -> Step | None:
        history = self.opened.history()
        assert history is not None
        context = self.context()
        with history.recording(context, None) as recording:
            call(context)
        return recording.kept

    def undo(self) -> Step | None:
        history = self.opened.history()
        assert history is not None
        return history.undo(self.opened, self.context())

    def redo(self) -> Step | None:
        history = self.opened.history()
        assert history is not None
        return history.redo(self.opened, self.context())

    def sweep(self) -> SweepNode:
        return next(node for node in self.results().data if isinstance(node, SweepNode))

    def points(self) -> list[str]:
        sweep = self.project.root / self.sweep().sweep
        return [
            Path(member.directory).relative_to(self.project.root).as_posix()
            for member in read_members(sweep)
            if member.directory is not None
        ]

    def shown_run(self) -> Path:
        return self.project.results.runs_of("shown")[0]


@pytest.fixture(scope="module")
def booted(tmp_path_factory: pytest.TempPathFactory) -> tuple[Opened, bytes]:
    opened = Opened(boot("solved", tmp_path_factory.mktemp("analysis-side")))
    held = Bench(opened)
    held.side.tree(held.context())
    return opened, held.file.read_bytes()


@pytest.fixture
def bench(booted: tuple[Opened, bytes]) -> Iterator[Bench]:
    opened, text = booted
    held = Bench(opened)
    held.file.write_bytes(text)
    opened.histories.clear()
    yield held
    held.file.write_bytes(text)
    opened.histories.clear()


def _ids(results: ResultsFile) -> tuple[set[str], set[str]]:
    return {node.id for node in results.data}, {group.id for group in results.plot_groups}


# -- (b) the defaults ------------------------------------------------------------------------


def test_ver112_b_the_first_tree_read_adds_the_defaults_once_by_what_the_model_declares(
    bench: Bench,
) -> None:
    write_results(bench.project.root, ResultsFile())
    bench.side.tree(bench.context())
    first = bench.file.read_bytes()
    bench.side.tree(bench.context())
    results = bench.results()
    data, groups = _ids(results)
    flow = next(g for g in results.plot_groups if g.id == "u_z")
    shown = next(node for node in results.data if node.id == "shown")
    assert bench.file.read_bytes() == first
    assert results.defaults_written
    assert isinstance(shown, RunNode) and shown.run is None
    assert {"shown", bench.sweep().id} <= data
    assert {"potential", "u_z", "axial", "current-bias"} <= groups
    assert any(g.startswith("c_Na") for g in groups) and any(g.startswith("c_Cl") for g in groups)
    assert isinstance(flow, MapGroup) and flow.layers.arrows == "u_m_s"
    assert [(cut.id, cut.axis, cut.at_nm) for cut in results.cuts] == [("axis", "r", 0.0)]
    assert results.quantities[:2] == ["current_A", "conductance_S"]


def test_ver112_b_a_shown_run_set_before_the_first_read_writes_the_defaults_with_it(
    bench: Bench,
) -> None:
    point = bench.points()[0]
    write_results(bench.project.root, ResultsFile())
    bench.side._writes.show(bench.context(), bench.root, run=point)
    results = bench.results()
    shown = next(node for node in results.data if node.id == "shown")
    assert results.defaults_written
    assert isinstance(shown, RunNode) and shown.run == point
    assert "potential" in _ids(results)[1]


def test_ver124_o_a_second_tree_reads_no_manifest_and_no_sweep_until_one_is_written_anew(
    bench: Bench, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A sweep of 1,000 points took 4.6 s to list, whatever had changed since.
    first = bench.side.tree(bench.context())
    read: list[Path] = []
    text = Path.read_text

    def counted(self: Path, *args: Any, **given: Any) -> str:  # noqa: ANN401
        if self.suffix == ".json":
            read.append(self)
        return text(self, *args, **given)

    monkeypatch.setattr(Path, "read_text", counted)
    assert bench.side.tree(bench.context()) == first
    assert {file.name for file in read} <= {"run.json"}, "the entries' own runs alone are checked"
    read.clear()

    manifest = bench.shown_run() / "manifest.json"
    was = manifest.read_bytes()
    body = json.loads(was)
    switch = {"path": "numerics.stabilisation", "value": "supg", "validated_default": "none"}
    body["deviations"] = {"count": 97, "switches": [switch] * 97}
    manifest.write_text(json.dumps(body), encoding="utf-8")
    try:
        again = json.dumps(bench.side.tree(bench.context()))
        assert "97 deviations from the validated model" in again
        assert "97 deviations from the validated model" not in json.dumps(first)
        assert {file for file in read if file.name != "run.json"} == {manifest}
    finally:
        manifest.write_bytes(was)


@pytest.mark.parametrize("by", ["show", "act", "set"])
def test_ver112_b_a_fields_file_is_written_while_another_program_can_save(
    bench: Bench, monkeypatch: pytest.MonkeyPatch, by: str
) -> None:
    # Written under the project's lock, a large run's fields refuse the other program's save.
    point = bench.points()[0]
    write_results(bench.project.root, ResultsFile())
    if by == "set":
        bench.side.tree(bench.context())
        (bench.shown_run() / FIELDS_FILENAME).unlink()
    held: list[int] = []
    read = ProjectResults.fields

    def watched(results: ProjectResults, run: str | Path) -> SolutionFields:
        turn = _TURNS.get(results.root.resolve())
        held.append(0 if turn is None else turn.depth)
        return read(results, run)

    monkeypatch.setattr(ProjectResults, "fields", watched)
    context = bench.context()
    if by == "show":
        bench.side._writes.show(context, bench.root, follow=True)
    elif by == "act":
        bench.side._writes.act(context, bench.root, f"analysis/data:run/{point}", "show")
    else:
        bench.side._writes.set(
            context, bench.root, "analysis/marks:cut/axis", "analysis:marks", "axis", "points"
        )
    assert held and held[0] == 0
    assert bench.results().defaults_written


def test_ver112_b_the_shown_run_is_refused_deletion_and_the_file_unchanged(bench: Bench) -> None:
    before = bench.file.read_bytes()
    with pytest.raises(InvalidValueError, match="shown run"):
        bench.side._writes.act(bench.context(), bench.root, "analysis/data:shown", "delete")
    assert bench.file.read_bytes() == before


# -- (f) the scenes hold the library's numbers -----------------------------------------------


def test_ver112_f_a_maps_values_are_the_fields_nodal_values_in_the_display_unit(
    bench: Bench,
) -> None:
    drawn = bench.side.map(bench.context(), "potential")
    fields = bench.side._read.fields(bench.project, bench.shown_run())
    factor = scenes.display_of("potential", Look())[1]
    expected = np.asarray(field_values(fields, "potential")[2], dtype=np.float64) * factor
    assert np.array_equal(
        np.asarray(drawn.arrays["field.values"]), expected.astype(np.float32), equal_nan=True
    )
    assert drawn.head["title"] == quantity_name("potential")


def test_ver112_f_a_field_is_titled_by_the_runs_names_else_the_catalogues_label() -> None:
    names = {"phi": "psi", "u": "w"}
    assert field_title("potential", names) == "psi"
    assert field_title("phi_V", names) == "psi"
    assert field_title("u_r", names) == "w_r"
    assert field_title("potential", {}) == quantity_name("potential")


def test_ver112_f_a_scene_takes_the_title_its_names_give(bench: Bench) -> None:
    fields = bench.side._read.fields(bench.project, bench.shown_run())
    drawn = scenes.field(fields, "potential", look=bench.context().look, names={"phi": "psi"})
    assert drawn.head["title"] == "psi"


def test_ver112_f_a_lines_values_are_the_librarys_axial_cut(bench: Bench) -> None:
    plot = bench.side._charts.line(bench.context(), "axial")
    fields = bench.side._read.fields(bench.project, bench.shown_run())
    z_nm, (values,) = axial_cuts((fields,), "potential", r_nm=0.0)
    factor = scenes.display_of("potential", Look())[1]
    series = plot["series"][0]
    assert series["x"] == [float(z) for z in z_nm]
    assert series["y"] == [float(v) * factor if math.isfinite(v) else None for v in values]


def test_ver112_f_two_runs_whose_names_tie_are_told_apart_by_their_time(
    bench: Bench,
) -> None:
    runs = [_Run(bench.shown_run(), "s", "s, +50 mV"), _Run(Path("/nowhere"), "s", "s, +50 mV")]
    other = _Run(bench.shown_run(), "s", "s, -50 mV")
    _told_apart([*runs, other])
    at = (bench.shown_run() / RUN_RECORD_FILENAME).stat().st_mtime
    written = datetime.fromtimestamp(at).astimezone().isoformat(timespec="seconds")
    assert runs[0].label == f"s, +50 mV, {written}" != runs[1].label
    assert other.label == "s, -50 mV"


def test_ver112_f_a_maps_arrows_are_the_located_reads_scaled_to_one_cell(bench: Bench) -> None:
    drawn = bench.side.map(bench.context(), "u_z")
    window = tuple(drawn.head["window_nm"])
    fields = bench.side._read.fields(bench.project, bench.shown_run())
    found = field_arrows(fields, "u_m_s", window)
    ends = np.asarray(arrow_segments(fields, "u_m_s", window), dtype=np.float64).reshape(-1, 6, 2)
    size = np.hypot(found.v_r, found.v_z)
    kept = size > 0
    shaft = ends[:, 1] - ends[:, 0]
    middle = 0.5 * (ends[:, 0] + ends[:, 1])
    cell = min(window[1] - window[0], window[3] - window[2]) / ARROWS_ACROSS
    # The segments are float32 at coordinates of tens of nm: 1e-5 nm is their spacing.
    head = np.hypot(*(ends[:, 3] - ends[:, 2]).T)
    assert "arrows" in [layer["id"] for layer in drawn.head["layers"]]
    assert np.allclose(middle, np.stack([found.r_nm[kept], found.z_nm[kept]], axis=1), atol=1e-5)
    assert np.allclose(np.hypot(*shaft.T), cell * size[kept] / size.max(), atol=1e-5)
    assert np.allclose(head, ARROW_HEAD * np.hypot(*shaft.T), atol=1e-5)


def test_ver112_f_two_views_read_at_once_write_an_unwritten_runs_fields_without_a_crash(
    bench: Bench,
) -> None:
    # Two threads restoring a solve in NGSolve at once crash the server's process.
    bench.side._writes.show(bench.context(), bench.root, run=bench.points()[0])
    (bench.shown_run() / FIELDS_FILENAME).unlink(missing_ok=True)
    drawn: dict[str, object] = {}
    readers = [
        threading.Thread(
            target=lambda: drawn.update(map=bench.side.map(bench.context(), "potential"))
        ),
        threading.Thread(
            target=lambda: drawn.update(line=bench.side._charts.line(bench.context(), "axial"))
        ),
    ]
    for reader in readers:
        reader.start()
    for reader in readers:
        reader.join()
    assert set(drawn) == {"map", "line"}
    assert (bench.shown_run() / FIELDS_FILENAME).is_file()


def test_ver112_f_the_quantities_table_is_the_shown_runs_record_in_the_files_order(
    bench: Bench,
) -> None:
    bench.side._writes.act(bench.context(), bench.root, "analysis/quantities:bias_V", "up")
    order = bench.results().quantities
    record = held_record(bench.shown_run())
    assert record is not None and order[-2] == "bias_V"
    table = bench.side._marks.quantities(bench.context())
    assert isinstance(table, dict)
    named = [
        row["quantity"]
        for key in order
        if key in record.quantities
        for row in qoi_rows({key: record.quantities[key]})
    ]
    expected = [
        [row["value"], row["unit"]]
        for key in order
        if key in record.quantities
        for row in qoi_rows({key: record.quantities[key]}, zeros=True)
    ]
    assert [row[1:] for row in table["rows"]] == expected
    assert table["rows"][0][0] == "current"
    # The library keeps the record's key; the table names an ion's current as its curve does.
    assert "currents (Na+)" in named and "currents (Cl-)" in named
    raised = {"currents (Na+)": "Na⁺ current", "currents (Cl-)": "Cl⁻ current"}
    assert [row[0] for row in table["rows"]] == [raised.get(name, name) for name in named]
    # The column sorts and aligns by the numbers that its cells say.
    assert [[None, float(value), None] for value, _ in expected] == table["values"]


def test_ver142_d_a_runs_quantities_read_as_the_numbers_of_two_runs_do(bench: Bench) -> None:
    # A bias of 50 mV beside one of 50.00 would read as known less well, and a hyphen is no minus.
    compared = bench.side._marks.numbers(bench.context(), data="tube-bias")
    assert isinstance(compared, dict)
    told = {row[0]: row[1:3] for row in compared["rows"]}
    assert told["bias"] == ["+50.00", f"{MINUS}50.00"]
    for column, run in enumerate(bench.project.results.runs_of("tube-bias")):
        node = f"analysis/data:run/{run.relative_to(bench.project.root).as_posix()}"
        bench.side._writes.act(bench.context(), bench.root, node, "show")
        table = bench.side._marks.quantities(bench.context())
        form = bench.side.pane(bench.context(), node, "analysis:data")
        assert isinstance(table, dict) and isinstance(form, dict)
        listed = {row[0]: row[1:] for row in table["rows"]}
        lines = {
            row["label"]: row["lines"]
            for section in form["sections"]
            for each in section["tables"]
            if each["id"] == "quantities"
            for row in each["rows"]
        }
        for name in ("bias", "current", "conductance", "Cl\u207b current", "Na\u207a current"):
            number, unit = told[name][column].removeprefix("+"), listed[name][1]
            assert listed[name][0] == number, name
            assert lines[name] == [f"{number}\u202f{unit}"], name


def test_ver112_k_a_probes_row_holds_the_located_read_and_moves_with_its_probe(
    bench: Bench,
) -> None:
    # A column read under another quantity's factor, or a row left at the probe's old place,
    # shows a number the map's own read there does not.
    bench.side._writes.probe(bench.context(), bench.root, r_nm=0.5, z_nm=1.0)
    bench.side._writes.probe(bench.context(), bench.root, r_nm=0.25, z_nm=-2.0, id="p1")
    fields = bench.side._read.fields(bench.project, bench.shown_run())
    held = probe_quantities(fields)
    assert held[0] == "potential" and len(held) >= 3
    table = bench.side._marks.probes(bench.context())
    assert isinstance(table, dict) and len(table["rows"]) == len(bench.results().probes)
    row = next(k for k, probe in enumerate(bench.results().probes) if probe.id == "p1")
    values = table["values"][row]
    assert values[1:3] == [0.25, -2.0]
    located = fields.locate(np.array([0.25]), np.array([-2.0]))
    for at, key in enumerate(held, start=3):
        expected = float(located.read(key)[0]) * scenes.display_of(key, Look())[1]
        assert values[at] == pytest.approx(expected, rel=1e-12)
    assert table["columns"][3].startswith(field_title("potential"))


def test_ver112_k_a_probes_r_and_z_typed_in_its_row_move_that_probe_and_no_other(
    bench: Bench,
) -> None:
    # A row's box sent with another row's key, or its z written as r, moves the wrong probe.
    bench.side._writes.probe(bench.context(), bench.root, r_nm=0.5, z_nm=1.0)
    bench.side._writes.probe(bench.context(), bench.root, r_nm=0.75, z_nm=3.0)
    table = bench.side._marks.probes(bench.context())
    assert isinstance(table, dict)
    ids = [probe.id for probe in bench.results().probes]
    held = len(table["columns"]) - 3
    assert table["keys"] == [f"probe/{ident}" for ident in ids]
    assert table["edits"] == [[None, "r_nm", "z_nm", *[None] * held] for _ in ids]
    assert table["writes"]["edit"] == "analysis/edit"
    assert table["context"] == {"root": bench.root}
    first, second = ids
    bench.side._writes.edit(bench.context(), bench.root, f"probe/{first}", "r_nm", "0.25")
    bench.side._writes.edit(bench.context(), bench.root, f"probe/{first}", "z_nm", "-2")
    probes = {probe.id: (probe.r_nm, probe.z_nm) for probe in bench.results().probes}
    assert probes == {first: (0.25, -2.0), second: (0.75, 3.0)}
    assert bench.side._marks.probes(bench.context())["values"][0][1:3] == [0.25, -2.0]  # type: ignore[index]


def test_ver112_k_a_probes_text_that_is_no_number_is_refused_and_the_file_unchanged(
    bench: Bench,
) -> None:
    bench.side._writes.probe(bench.context(), bench.root, r_nm=0.5, z_nm=1.0)
    before = bench.file.read_bytes()
    with pytest.raises(InvalidValueError, match=r"A probe's r is a finite number in nm, not abc\."):
        bench.side._writes.edit(bench.context(), bench.root, "probe/p1", "r_nm", "abc")
    assert bench.file.read_bytes() == before


def test_ver112_g_a_sweep_with_a_record_that_does_not_read_is_named_and_not_left_out_unsaid(
    bench: Bench,
) -> None:
    member = next((bench.project.root / bench.sweep().sweep / "members").glob("*.json"))
    held = member.read_bytes()
    try:
        member.write_bytes(b"{")
        shown = bench.side._charts.global_(bench.context(), "current-bias")
    finally:
        member.write_bytes(held)
    assert isinstance(shown, dict)
    assert any("is not drawn" in note for note in shown["notes"])


def test_ver112_k_cut_values_are_the_librarys_lowest_and_highest_along_each_cut(
    bench: Bench,
) -> None:
    table = bench.side._marks.cuts(bench.context())
    assert isinstance(table, dict)
    fields = bench.side._read.fields(bench.project, bench.shown_run())
    held = probe_quantities(fields)
    cuts = bench.results().cuts
    assert cuts and len(table["rows"]) == len(cuts) * len(held)
    for k, (cut, key) in enumerate((cut, key) for cut in cuts for key in held):
        low, high = cut_extremes(fields, key, cut.axis, cut.at_nm)
        assert low is not None and high is not None
        factor = scenes.display_of(key, Look())[1]
        assert table["values"][k][1:5] == [low[1] * factor, low[0], high[1] * factor, high[0]]
        assert table["rows"][k][0] == field_title(key)


def test_ver112_k_a_section_average_says_whether_the_solids_are_in_it(bench: Bench) -> None:
    # Through the membrane the potential's average holds the solids and an ion's does not: with
    # nothing said, the two rows read as averages over one area.
    bench.side._writes.cut(bench.context(), bench.root, "z", 0.0)
    bench.side._writes.cut(bench.context(), bench.root, "z", 6.0)
    table = bench.side._marks.cuts(bench.context())
    assert isinstance(table, dict)
    at = table["columns"].index("Averaged over")
    assert table["columns"][at - 1] == "Section average"
    held = probe_quantities(bench.side._read.fields(bench.project, bench.shown_run()))
    said = [row[at] for row in table["rows"]]
    n = len(held)
    along, membrane, reservoir = (
        dict(zip(held, said[k : k + n], strict=True)) for k in range(0, len(said), n)
    )
    assert set(along.values()) == {""}
    assert membrane.pop("potential") == "electrolyte and solids"
    assert set(membrane.values()) == set(reservoir.values()) == {"electrolyte"}


def test_ver112_b_data_lists_the_shown_run_then_each_study_then_the_comparisons(
    bench: Bench,
) -> None:
    # Data grouped by kind would part a study's runs from its sweeps; one listed twice would draw
    # one run as two.
    tree = bench.side.tree(bench.context())
    assert isinstance(tree, dict)
    data = next(branch for branch in tree["branches"] if branch["id"] == "data")
    ids = [node["id"] for node in data["nodes"]]
    [study] = bench.project.items("study")
    comparisons = [
        f"analysis/data:{node.id}" for node in bench.results().data if node.kind == "comparison"
    ]
    assert comparisons
    assert ids == ["analysis/data:shown", f"analysis/data:study/{study}", *comparisons]
    held = data["nodes"][1]["nodes"]
    own = [node for node in held if node["icon"] == "run"]
    [sweep] = [node for node in held if node["icon"] == "sweep"]
    assert len(own) == len(bench.project.runs.newest_first(study))
    assert held.index(own[-1]) < held.index(sweep)
    assert [node["id"] for node in sweep["nodes"]] == [
        f"analysis/data:run/{point}" for point in bench.points()
    ]
    assert not any(node["id"].startswith("analysis/data:kind/") for node in data["nodes"])
    # The study's row says its name: a row under it repeats none, and a name given stays as typed.
    under = [*held, *sweep["nodes"]]
    assert [node["label"] for node in under if study in node["label"]] == []
    assert study in data["nodes"][0]["label"]
    entry = f"{study}, as typed"
    answer = bench.side._writes.act(bench.context(), bench.root, own[0]["id"], "map")
    assert isinstance(answer, dict)
    made = next(node for node in bench.results().data if node.id not in ("shown", "tube-bias"))
    typed = {"field": "label", "value": entry}
    item = f"analysis/data:{made.id}"
    bench.side._writes.set(bench.context(), bench.root, item, "analysis:data", **typed)
    tree = bench.side.tree(bench.context())
    assert isinstance(tree, dict)
    held = tree["branches"][0]["nodes"][1]["nodes"]
    assert [node["label"] for node in held if node["id"] == item] == [entry]


def test_ver142_k_the_tree_offers_its_first_plot_while_no_view_is_open(bench: Bench) -> None:
    # The page draws the words that the tree's read gives it: none left the area blank.
    tree = bench.side.tree(bench.context())
    assert isinstance(tree, dict)
    first = tree["branches"][-1]["nodes"][0]
    assert tree["closed"]["title"] == "No plot open"
    (action,) = tree["closed"]["actions"]
    assert action["label"] == f"Open {first['label']}"
    assert (action["command"], action["args"]) == ("app:show-item", {"item": first["id"]})


def test_with_no_run_open_runs_answers_the_studys_runs_in_study(bench: Bench) -> None:
    # Analysis before any run says where a run starts: an answer naming no suite leaves it shown.
    [study] = bench.project.items("study")
    answer = bench.side._writes.act(bench.context(), bench.root, None, "runs")
    assert answer == {"select": f"study/{study}", "tool": "study:runs", "suite": "study"}


def test_ver112_b_follow_newest_writes_the_shown_run_naming_no_study(bench: Bench) -> None:
    # A shown run tied to one study would stay on it once another study is solved.
    bench.side._writes.show(bench.context(), bench.root, run=bench.points()[1])
    pinned = next(node for node in bench.results().data if node.id == "shown")
    assert isinstance(pinned, RunNode) and pinned.run == bench.points()[1]
    _act(bench, "analysis/data:shown", "follow")(bench.context())
    shown = next(node for node in bench.results().data if node.id == "shown")
    assert shown == RunNode(id="shown")
    assert bench.shown_run() == bench.project.runs.newest_first(pinned.study or "")[0]


def _deviations(bench: Bench) -> dict[str, Any]:
    form = bench.side.pane(bench.context(), "analysis/data:shown", "analysis:data")
    assert isinstance(form, dict)
    notes = [note for section in form["sections"] for note in section.get("notes", [])]
    return next(note for note in notes if note["id"] == "deviations")


def test_a_run_whose_model_changed_says_so_in_the_tree_and_over_whatever_draws_it(
    bench: Bench,
) -> None:
    # A map, a table and a plot of an old run look the changed model's own.
    def marked(nodes: list[dict[str, Any]]) -> dict[str, str | None]:
        found: dict[str, str | None] = {}
        for node in nodes:
            if node["icon"] == "run":
                found[node["id"]] = node.get("stale")
            found |= marked(node.get("nodes", []))
        return found

    def shown() -> tuple[dict[str, str | None], list[str | None], list[str]]:
        context = bench.context()
        tree = bench.side.tree(context)
        assert isinstance(tree, dict)
        reads = bench.side.reads()
        groups = {group.kind: group.id for group in bench.results().plot_groups}
        lines = []
        for read, view in (
            ("map", {"group": groups["map"]}),
            ("line", {"group": groups["line"]}),
            ("quantities", {}),
            ("cuts", {}),
        ):
            drawn = reads[read](context, **view)
            lines.append((drawn.head if isinstance(drawn, Arrays) else drawn)["stale"])
        form = bench.side.pane(context, "analysis/data:shown", "analysis:data")
        assert isinstance(form, dict)
        notes = [note["id"] for section in form["sections"] for note in section["notes"]]
        return marked(tree["branches"][0]["nodes"]), lines, notes

    fresh = shown()
    assert set(fresh[0].values()) == {None} and fresh[1] == [None] * 4
    name = bench.project.items("continuum")[0]
    location = bench.project.path("continuum", name)
    before = location.read_bytes()
    body = yaml.safe_load(before)
    body["geometry"]["reservoir"]["radius_nm"] = 32.0
    location.write_text(yaml.safe_dump(body), encoding="utf-8")
    try:
        said = f"Continuum model {name}: Reservoir radius was 30\u202fnm, now 32\u202fnm."
        marks, lines, notes = shown()
        assert set(marks.values()) == {said}
        assert all(line is not None and line.endswith(said) for line in lines)
        assert "stale" in notes
    finally:
        location.write_bytes(before)
    assert shown() == fresh


def test_ver112_m_a_runs_form_counts_its_deviations_and_lists_them_one_press_away(
    bench: Bench,
) -> None:
    # The whole list heading the form would push the run's numbers below the fold; a toggle saved
    # or recorded would make Ctrl+Z take back a look.
    listed = AnalysisModel(bench.project).deviations(bench.shown_run())
    count = len(listed)
    assert count > 1
    folded = _deviations(bench)
    assert folded["title"] == f"{count} changed settings"
    assert folded.get("list") is None
    assert [action["label"] for action in folded["actions"]] == ["Show list"]
    before = bench.file.read_bytes()
    step = bench.written(
        lambda c: bench.side._writes.set(
            c, bench.root, "analysis/data:shown", "analysis:data", action="deviations"
        )
    )
    unfolded = _deviations(bench)
    assert step is None and bench.file.read_bytes() == before
    assert unfolded["list"] == listed
    assert [action["label"] for action in unfolded["actions"]] == ["Hide list"]
    tree = bench.side.tree(bench.context())
    assert isinstance(tree, dict)
    [shown] = [node for node in tree["branches"][0]["nodes"] if node["id"].endswith(":shown")]
    assert shown["mark"] == "warning" and shown["count"] == count
    assert shown["word"] == f"{count} deviations from the validated model"


# -- (g) global plots and a sweep's one scale ------------------------------------------------


def _global_with_run(bench: Bench) -> dict[str, Any]:
    group = next(g for g in bench.results().plot_groups if isinstance(g, GlobalGroup))
    bench.side._writes.set(
        bench.context(),
        bench.root,
        f"analysis/groups:global/{group.id}",
        "analysis:group",
        action="data:shown",
    )
    plot = bench.side._charts.global_(bench.context(), group.id)
    assert isinstance(plot, dict)
    return plot


def test_ver112_g_a_global_group_joins_a_sweeps_points_in_order_and_marks_each_run_alone(
    bench: Bench,
) -> None:
    plot = _global_with_run(bench)
    sweeps = [s for s in plot["series"] if s["id"].startswith("sweep-")]
    runs = [s for s in plot["series"] if s["id"].startswith("run-")]
    assert len(sweeps) == 1 and len(sweeps[0]["x"]) == 2
    assert sweeps[0]["x"] == sorted(sweeps[0]["x"])
    assert len(runs) == 1 and len(runs[0]["x"]) == 1
    assert plot["picks"][runs[0]["id"]] == [
        bench.shown_run().relative_to(bench.project.root).as_posix()
    ]


def test_ver112_g_a_point_and_a_run_of_one_bias_share_their_place(bench: Bench) -> None:
    plot = _global_with_run(bench)
    sweep = next(s for s in plot["series"] if s["id"].startswith("sweep-"))
    run = next(s for s in plot["series"] if s["id"].startswith("run-"))
    assert run["x"][0] in sweep["x"]
    at = sweep["x"].index(run["x"][0])
    assert math.isclose(sweep["y"][at], run["y"][0], rel_tol=1e-12)


def test_ver112_g_a_map_over_a_sweep_draws_on_the_lowest_and_highest_over_its_points(
    bench: Bench,
) -> None:
    answer = bench.side._writes.act(
        bench.context(), bench.root, f"analysis/data:{bench.sweep().id}", "map"
    )
    assert isinstance(answer, dict)
    group = answer["select"].rpartition("/")[2]
    drawn = bench.side.map(bench.context(), group)
    factor = scenes.display_of("potential", Look())[1]
    values = [
        np.asarray(
            field_values(
                bench.side._read.fields(bench.project, bench.project.root / p), "potential"
            )[2]
        )
        for p in bench.points()
    ]
    bar = drawn.head["bars"]["field"]
    assert bar["low"] == min(float(np.nanmin(v)) for v in values) * factor
    assert bar["high"] == max(float(np.nanmax(v)) for v in values) * factor


# -- (f) two runs, a revolution and a point graph ---------------------------------------------


def _compared(bench: Bench, view: str) -> tuple[SolutionFields, SolutionFields]:
    bench.side._writes.set(
        bench.context(),
        bench.root,
        "analysis/groups:map/tube-bias",
        "analysis:group",
        field="view",
        value=view,
    )
    first, second = bench.project.results.runs_of("tube-bias")
    return bench.side._read.fields(bench.project, first), bench.side._read.fields(
        bench.project, second
    )


def _nodal(fields: SolutionFields, quantity: str = "potential") -> tuple[np.ndarray, np.ndarray]:
    points, _, values = field_values(fields, quantity)
    factor = scenes.display_of(quantity, Look())[1]
    return np.asarray(points)[:, :2] * 1e9, np.asarray(values, dtype=np.float64) * factor


def test_ver112_f_a_mirrored_pair_draws_each_runs_own_values_the_first_at_minus_r_on_one_bar(
    bench: Bench,
) -> None:
    # A pair drawn on the difference's grid, or each on its own bar, reads as equal colours
    # values that differ.
    first, second = _compared(bench, "mirrored")
    drawn = bench.side.map(bench.context(), "tube-bias")
    (p1, v1), (p2, v2) = _nodal(first), _nodal(second)
    points = np.asarray(drawn.arrays["field.points"], dtype=np.float64)
    values = np.asarray(drawn.arrays["field.values"])
    count = len(p1)
    assert np.allclose(points[:count], p1 * [-1.0, 1.0], rtol=1e-6)
    assert np.allclose(points[count:], p2, rtol=1e-6)
    assert np.array_equal(values, np.concatenate([v1, v2]).astype(np.float32), equal_nan=True)
    pooled = np.concatenate([v1, v2])
    finite = pooled[np.isfinite(pooled)]
    scale = map_scale(pooled, (float(finite.min()), float(finite.max())))
    bar = drawn.head["bars"]["field"]
    assert (bar["low"], bar["high"]) == (scale.low, scale.high)
    assert drawn.head["window_nm"][0] == -drawn.head["window_nm"][1] < 0


def test_ver112_f_two_runs_side_by_side_are_each_runs_own_map_on_one_bar(bench: Bench) -> None:
    first, second = _compared(bench, "side_by_side")
    left = bench.side._maps.pair(bench.context(), "tube-bias", side="first")
    right = bench.side._maps.pair(bench.context(), "tube-bias", side="second")
    assert np.array_equal(
        np.asarray(right.arrays["field.values"]),
        _nodal(second)[1].astype(np.float32),
        equal_nan=True,
    )
    assert np.array_equal(
        np.asarray(left.arrays["field.values"]),
        _nodal(first)[1].astype(np.float32),
        equal_nan=True,
    )
    assert left.head["bars"]["field"]["low"] == right.head["bars"]["field"]["low"]
    assert left.head["bars"]["field"]["high"] == right.head["bars"]["field"]["high"]
    tree = bench.side.tree(bench.context())
    groups = next(b for b in tree["branches"] if b["id"] == "groups")["nodes"]
    assert next(n for n in groups if n["id"].endswith("/tube-bias"))["draws"] == "side_by_side"


def test_ver112_f_a_difference_is_the_librarys_field_difference_with_its_outline(
    bench: Bench,
) -> None:
    first, second = _compared(bench, "difference")
    drawn = bench.side.map(bench.context(), "tube-bias")
    grid = difference_grid(first, second, MAP_CELLS)
    found = grid.sample(first, second, "potential")
    factor = scenes.display_of("potential", Look())[1]
    expected = (np.asarray(found.difference) * factor).astype(np.float32)
    assert np.array_equal(np.asarray(drawn.arrays["field.values"]), expected, equal_nan=True)
    layers = {layer["id"]: layer for layer in drawn.head["layers"]}
    assert layers["field"]["kind"] == "grid" and layers["outline"]["shown"]
    r_edges = np.asarray(drawn.arrays["field.r"], dtype=np.float64)
    assert np.allclose(0.5 * (r_edges[:-1] + r_edges[1:]), found.r_nm, rtol=1e-5)
    assert r_edges[-1] == pytest.approx(grid.box_nm[1], rel=1e-6)


@pytest.mark.parametrize("view", ["difference", "relative"])
def test_ver125_d_a_difference_is_drawn_over_the_fluids_overlap_in_the_close_ups_colours(
    bench: Bench, view: str
) -> None:
    # Cut to the close-up, the map stops above and below the pore; coloured by every cell, the
    # reservoirs move the ends that the pore is read by.
    first, second = _compared(bench, view)
    drawn = bench.side.map(bench.context(), "tube-bias")
    low_r, high_r, low_z, high_z = fluid_box_nm(first, second)
    window = drawn.head["window_nm"]
    assert high_r > window[1] and low_z < window[2] and high_z > window[3]
    r_edges, z_edges = (
        np.asarray(drawn.arrays[f"field.{axis}"], dtype=np.float64) for axis in "rz"
    )
    assert [r_edges[0], r_edges[-1]] == pytest.approx([low_r, high_r], rel=1e-6, abs=1e-6)
    assert [z_edges[0], z_edges[-1]] == pytest.approx([low_z, high_z], rel=1e-6)
    # The close-up's spacing over the whole box would take more cells than a map may hold, so the
    # cells beyond the close-up are larger, and those within it are not.
    close = (window[1] - window[0]) * (window[3] - window[2])
    whole = (high_r - low_r) * (high_z - low_z)
    assert MAP_CELLS * whole > 1.1 * DIFFERENCE_CELLS * close
    assert drawn.arrays["field.values"].size <= DIFFERENCE_CELLS
    spacing = np.sqrt(close / MAP_CELLS)
    r, z = (0.5 * (edges[:-1] + edges[1:]) for edges in (r_edges, z_edges))
    for edges, at, near_ends in ((r_edges, r, window[:2]), (z_edges, z, window[2:])):
        inside = (at > near_ends[0]) & (at < near_ends[1])
        assert np.diff(edges)[inside] == pytest.approx(spacing, rel=0.02)
        assert np.diff(edges)[~inside].min() > 1.1 * spacing
    grid_r, grid_z = np.meshgrid(r, z)
    values = np.asarray(drawn.arrays["field.values"], dtype=np.float64)
    near = values[(grid_r < window[1]) & (grid_z > window[2]) & (grid_z < window[3])]
    near, whole = (each[np.isfinite(each)] for each in (near, values))
    # The difference keeps one sign over the close-up: coloured from its lowest value to its
    # highest, a run that changed nothing there and one that changed much look alike.
    assert not near.min() < 0.0 < near.max()
    reach = float(np.percentile(np.abs(near), 99.0))
    bar = drawn.head["bars"]["field"]
    assert (bar["low"], bar["high"]) == pytest.approx((-reach, reach), rel=1e-6)
    assert np.array_equal(drawn.arrays[bar["light"]], lookup_table("diverging_r"))
    beyond = [bool((whole < bar["low"]).any()), bool((whole > bar["high"]).any())]
    assert list(bar["clipped_ends"]) == beyond and any(beyond)


def test_ver125_d_a_difference_is_centred_on_zero_in_both_units_and_keeps_a_typed_range(
    bench: Bench,
) -> None:
    # One centred under Natural alone changes its colours when the units shown change; a typed
    # range widened to the centred one draws other colours than the user asked for.
    _compared(bench, "difference")
    results = bench.results()
    group = next(g for g in results.plot_groups if g.id == "tube-bias")
    assert isinstance(group, MapGroup)
    turned = group.model_copy(update={"quantity": "c_Na+_mol_m3"})
    write_results(
        bench.project.root,
        results.model_copy(
            update={"plot_groups": [turned if g is group else g for g in results.plot_groups]}
        ),
    )
    bars = []
    for units in ("natural", "si"):
        context = replace(bench.context(), look=replace(bench.context().look, units=units))
        drawn = bench.side.map(context, "tube-bias")
        bar = drawn.head["bars"]["field"]
        assert bar["low"] == -bar["high"] < 0.0
        assert np.array_equal(drawn.arrays[bar["light"]], lookup_table("diverging_r"))
        bars.append(bar["high"])
        typed = {"field.low": "0.001", "field.high": "0.002", "field.unit": bar["unit"]}
        kept = bench.side.map(context, "tube-bias", **typed)
        bar = kept.head["bars"]["field"]
        assert (bar["low"], bar["high"]) == (0.001, 0.002)
        assert np.array_equal(kept.arrays[bar["light"]], lookup_table("viridis"))
    assert bars[1] == pytest.approx(1000.0 * bars[0], rel=1e-12)


def _scale_choices(bench: Bench) -> tuple[object, list[str]]:
    item = "analysis/groups:map/tube-bias"
    form = bench.side.pane(bench.context(), item, "analysis:group")
    assert isinstance(form, dict)
    fields = [each for section in form["sections"] for each in section["fields"]]
    [found] = [each for each in fields if each["id"] == "scale"]
    return found["value"], [each["value"] for each in found["choices"]]


@pytest.mark.parametrize("view", ["difference", "relative"])
def test_ver125_d_a_difference_of_a_log_group_is_centred_on_a_symmetric_log(
    bench: Bench, view: str
) -> None:
    # On a log scale every value below zero takes the low end's colour, so a loss as large as a
    # gain is drawn as no change.
    _compared(bench, "mirrored")
    item = "analysis/groups:map/tube-bias"
    _set(bench, item, "group", field="scale", value="log")(bench.context())
    assert _scale_choices(bench) == ("log", ["linear", "log", "symlog"])
    _compared(bench, view)
    assert _scale_choices(bench) == ("symlog", ["linear", "symlog"])
    for asked in ({}, {"field.scale": "log"}):
        head = bench.side.map(bench.context(), "tube-bias", **asked).head
        bar = head["bars"]["field"]
        assert (bar["scale"], list(bar["scales"])) == ("symlog", ["linear", "symlog"])
        assert bar["low"] == -bar["high"] < 0.0
        assert bar["span"][0] == -bar["span"][1]
    # The group keeps its scale, which its other two views draw on.
    _compared(bench, "mirrored")
    assert _scale_choices(bench)[0] == "log"


@pytest.mark.parametrize("view", ["difference", "relative"])
def test_ver114_k_a_difference_draws_its_contours_and_its_first_runs_arrows_and_streamlines(
    bench: Bench, view: str
) -> None:
    # Offered in the form and not drawn, or the second run's lines under the first's name.
    first, _ = _compared(bench, view)
    item = "analysis/groups:map/tube-bias"
    for layer in ("arrows", "streamlines"):
        _set(bench, item, "group", field=f"layers.{layer}", value="u_m_s")(bench.context())
    drawn = bench.side.map(bench.context(), "tube-bias")
    layers = {layer["id"]: layer for layer in drawn.head["layers"]}
    window = tuple(drawn.head["window_nm"])
    top = _arrow_top(first, "u_m_s", window)
    assert np.array_equal(
        np.asarray(drawn.arrays[layers["arrows"]["points"]]),
        arrow_segments(first, "u_m_s", window, top=top).astype(np.float32),
    )
    lines = field_streamlines(first, "u_m_s", window).lines
    assert np.array_equal(
        np.asarray(drawn.arrays[layers["streamlines"]["points"]]),
        streamline_segments(lines, window).astype(np.float32),
    )
    # The map says whose they are, and that they stop at the close-up they are traced over.
    assert "Arrows and streamlines of the first run, only near the pore." in drawn.head["notes"]
    # Every end of a contour line stands where the difference drawn is one of the levels: read
    # by an interpolation of its own on the grid's centres.
    contours = layers["field"]["contours"]
    levels = np.asarray(contours["levels"])
    bar = drawn.head["bars"]["field"]
    low, high = bar["span"]
    assert np.allclose(levels, low + (np.arange(12) + 0.5) * (high - low) / 12)
    points = np.asarray(drawn.arrays[contours["lines"]], dtype=np.float64)
    assert len(points) and len(points) % 2 == 0
    r, z = (np.asarray(drawn.arrays[f"field.{axis}"], dtype=np.float64) for axis in "rz")
    centres = tuple(0.5 * (edges[:-1] + edges[1:]) for edges in (z, r))
    values = np.asarray(drawn.arrays["field.values"], dtype=np.float64)
    at = RegularGridInterpolator(centres, values, bounds_error=False)(points[:, ::-1])
    at = at[np.isfinite(at)]
    assert len(at) > 0.9 * len(points)
    near = np.abs(at[:, None] - levels[None, :]).min(axis=1)
    assert near.max() < 1e-4 * (high - low)
    # A layer the group turns off is not drawn, and a difference offers no mesh.
    _set(bench, item, "group", field="layers.contours", value=False)(bench.context())
    off = bench.side.map(bench.context(), "tube-bias")
    assert off.head["layers"][0]["contours"] is None
    assert "contours.points" not in off.arrays
    form = bench.side.pane(bench.context(), item, "analysis:group")
    assert isinstance(form, dict)
    offered = {each["id"] for section in form["sections"] for each in section["fields"]}
    assert {"layers.contours", "layers.arrows", "layers.streamlines"} <= offered
    assert "mesh" not in offered


NEAR = "only near the pore."
"""What the note on a map's arrows and streamlines ends in."""


def _notes(bench: Bench, group: str, **view: str) -> list[str]:
    return list(bench.side.map(bench.context(), group, **view).head["notes"])  # type: ignore[arg-type]


def test_ver114_k_a_maps_arrows_and_streamlines_end_at_the_close_up_with_no_word_of_it(
    bench: Bench,
) -> None:
    # Unsaid, a difference's are taken for its own flow, and the flow for one that ends there.
    flow, pair = "analysis/groups:map/u_z", "analysis/groups:map/tube-bias"
    for group, item, whose in (("u_z", flow, ":"), ("tube-bias", pair, " of the first run,")):
        if item == pair:
            _compared(bench, "difference")
        said = {
            (arrows, lines): [
                note
                for note in _layered_notes(bench, group, item, arrows, lines)
                if note.endswith(NEAR)
            ]
            for arrows in (None, "u_m_s")
            for lines in (None, "u_m_s")
        }
        assert said == {
            (None, None): [],
            ("u_m_s", None): [f"Arrows{whose} {NEAR}"],
            (None, "u_m_s"): [f"Streamlines{whose} {NEAR}"],
            ("u_m_s", "u_m_s"): [f"Arrows and streamlines{whose} {NEAR}"],
        }
    # A vector that is zero over the close-up, as the velocity of a run with no flow, draws none.
    none = np.empty((0, 2), dtype=np.float32)
    with pytest.MonkeyPatch.context() as patched:
        patched.setattr(segments, "arrow_segments", lambda *_, **__: none)
        drawn = _layered_notes(bench, "tube-bias", pair, "u_m_s", "u_m_s")
    assert [note for note in drawn if note.endswith(NEAR)] == [f"Streamlines{whose} {NEAR}"]
    form = bench.side.pane(bench.context(), pair, "analysis:group")
    assert isinstance(form, dict)
    fields = {each["id"]: each for section in form["sections"] for each in section["fields"]}
    for layer in ("arrows", "streamlines"):
        field = fields[f"layers.{layer}"]
        assert (field["hint"], field["help"]) == ("The first run's.", None)


def _layered_notes(
    bench: Bench, group: str, item: str, arrows: str | None, lines: str | None
) -> list[str]:
    _set(bench, item, "group", field="layers.arrows", value=arrows)(bench.context())
    _set(bench, item, "group", field="layers.streamlines", value=lines)(bench.context())
    return _notes(bench, group)


@pytest.mark.parametrize("view", ["difference", "relative"])
def test_ver125_d_a_difference_says_neither_which_run_is_subtracted_nor_where_its_colours_end(
    bench: Bench, view: str
) -> None:
    # Swapped, the two runs' names turn the sign of every value read off the map.
    _compared(bench, view)
    first, second = (
        bench.side._read.label_of(bench.project, Look(), run)
        for run in bench.project.results.runs_of("tube-bias")
    )
    assert first != second
    drawn = bench.side.map(bench.context(), "tube-bias")
    bar, notes = drawn.head["bars"]["field"], drawn.head["notes"]
    assert f"First: {first}. Second: {second}." in notes
    assert bar["clipped"]
    ends = (
        f"Colour range: ±{bar['high_text']} (99th percentile of |values| near the pore). Values "
        "outside it take the end colour."
    )
    assert ends in notes
    typed = {"field.low": "-1", "field.high": "1"}
    ranged = _notes(bench, "tube-bias", **typed)
    assert f"First: {first}. Second: {second}." in ranged
    assert not [note for note in ranged if "percentile" in note]


@pytest.mark.parametrize(
    ("near", "words"),
    [
        (np.r_[np.zeros(1), np.ones(99)], "99th percentile of |values| near the pore"),
        # map_scale then ends at the largest value, or at 0.5 where nothing differs.
        (np.r_[np.zeros(999), -2.0, np.nan], "largest |value| near the pore"),
        (np.zeros(9), "no value near the pore differs from zero"),
        (np.full(9, np.nan), "no value near the pore differs from zero"),
    ],
)
def test_ver125_d_a_differences_colours_are_said_to_end_at_a_percentile_that_they_do_not(
    near: np.ndarray, words: str
) -> None:
    top = map_scale(near, (0.0, 0.0), centred=True).high
    sizes = np.abs(near[np.isfinite(near)])
    ends = sizes.size > 0 and top == np.percentile(sizes, 99.0)
    assert ("percentile" in words) == ends
    assert scenes._reach_words(near, 99.0) == words


def _marked(
    bench: Bench, group: str = "tube-bias", read: str = "map", **view: str
) -> list[dict[str, Any]]:
    # As the page reads them: by the name the map's own scene gives.
    reads = bench.side.reads()
    drawn = reads[read](bench.context(), group=group, **view)
    assert isinstance(drawn, Arrays)
    found = reads[drawn.head["marks"].removeprefix("analysis/")](
        bench.context(), group=group, **view
    )
    assert isinstance(found, dict)
    probes = found["probes"]
    assert isinstance(probes, list)
    return probes


def test_ver112_f_a_probe_on_a_two_run_map_reads_what_the_map_draws_there(bench: Bench) -> None:
    # Read from one run alone, each map's label shows a value its colours do not: +15 mV on the
    # half drawn at -15 mV.
    place = np.array([0.25, 0.0, 12.0]), np.array([-1.0, 0.5, 0.0])
    probes = [
        Probe(id=f"p{k}", r_nm=float(r), z_nm=float(z))
        for k, (r, z) in enumerate(zip(*place, strict=True))
    ]
    write_results(bench.project.root, bench.results().model_copy(update={"probes": probes}))
    first, second = _compared(bench, "mirrored")
    factor = scenes.display_of("potential", Look())[1]
    one, two = (each.locate(*place).read("potential") * factor for each in (first, second))
    look = bench.context().look

    def values(marked: list[dict[str, Any]]) -> list[float | None]:
        return [each["value"] for each in marked]

    mirrored = _marked(bench)
    assert abs(one[0] - two[0]) > 1.0
    assert [each["r_nm"] for each in mirrored] == [-0.25, 0.25, 0.0, -12.0, 12.0]
    assert values(mirrored) == [one[0], two[0], two[1], one[2], two[2]]
    assert mirrored[0]["text"].endswith(f": {look.text(float(one[0]), 'mV')}")
    left, right = (look.text(float(each[1]), "mV") for each in (one, two))
    assert mirrored[2]["text"].endswith(f": {left} on the left, {right} on the right")
    _compared(bench, "side_by_side")
    assert values(_marked(bench)) == list(one)
    assert values(_marked(bench, read="pair", side="first")) == list(one)
    assert values(_marked(bench, read="pair", side="second")) == list(two)
    # The last probe stands in the membrane, where the difference draws nothing.
    _compared(bench, "difference")
    at = field_difference_at(first, second, "potential", *place).difference * factor
    assert values(_marked(bench)) == [*at[:2], None]
    assert at[:2] == pytest.approx((two - one)[:2], rel=1e-12)
    # A map left open while the group's view is set keeps its drawing, and its marks with it.
    assert values(_marked(bench, read="pair")) == values(mirrored)
    _compared(bench, "relative")
    drawn = difference_grid(first, second, MAP_CELLS).sample(first, second, "potential")
    _, floor = drawn.relative()
    fraction = 100.0 * (two - one) / np.maximum(np.abs(one), floor * factor)
    relative = _marked(bench)
    assert values(relative)[:2] == pytest.approx(list(fraction[:2]), rel=1e-12)
    assert values(relative)[2] is None and "%" in relative[0]["text"]


def _pointed(
    bench: Bench,
    r_nm: float,
    z_nm: float,
    group: str = "tube-bias",
    read: str = "map",
    look: Look | None = None,
    **view: str,
) -> dict[str, Any]:
    # As the page reads it: by the name the map's own scene gives, the point sent as text.
    reads = bench.side.reads()
    context = Context(project=bench.project, look=look or Look())
    drawn = reads[read](context, group=group, **view)
    assert isinstance(drawn, Arrays)
    found = reads[drawn.head["values"].removeprefix("analysis/")](
        context, group=group, r_nm=repr(r_nm), z_nm=repr(z_nm), **view
    )
    assert isinstance(found, dict)
    return found


def _node_by(fields: SolutionFields, r_nm: float, z_nm: float) -> tuple[int, float, float]:
    points = np.asarray(fields.fluid[0]) * 1e9
    index = int(np.argmin(np.hypot(points[:, 0] - r_nm, points[:, 1] - z_nm)))
    return index, float(points[index, 0]), float(points[index, 1])


def test_ver112_f_the_value_under_the_pointer_is_what_each_map_draws_there(bench: Bench) -> None:
    # A node of the mesh that both runs share: its nodal value is no read by the elements' basis.
    first, second = _compared(bench, "mirrored")
    _, r, z = _node_by(first, 0.25, -1.0)
    factor = scenes.display_of("potential", Look())[1]

    def nodal(fields: SolutionFields) -> float:
        points, _, values = field_values(fields, "potential")
        away = np.hypot(np.asarray(points)[:, 0] * 1e9 - r, np.asarray(points)[:, 1] * 1e9 - z)
        assert away.min() < 1e-9
        return float(np.asarray(values)[int(np.argmin(away))]) * factor

    one, two = nodal(first), nodal(second)
    assert r > 0.0 and abs(one - two) > 1.0

    def near(value: float) -> Any:  # noqa: ANN401 - pytest's own approximation
        return pytest.approx(value, abs=1e-9 * max(abs(one), abs(two)))

    left, right = _pointed(bench, -r, z), _pointed(bench, r, z)
    assert (left["value"], right["value"]) == (near(one), near(two))
    assert left["text"] == Look().text(left["value"], "mV") != right["text"]
    _compared(bench, "side_by_side")
    assert _pointed(bench, r, z)["value"] == near(one)
    assert _pointed(bench, r, z, read="pair", side="second")["value"] == near(two)
    # Left of the axis a map of one run draws nothing.
    assert _pointed(bench, -r, z) == {"value": None, "text": "no value here"}
    _compared(bench, "difference")
    assert _pointed(bench, r, z)["value"] == near(two - one)
    # A map left open while the group's view is set keeps its drawing, and its values with it.
    assert _pointed(bench, -r, z, read="pair")["value"] == near(one)
    # In the membrane, outside both fluids, the difference draws nothing.
    assert _pointed(bench, 12.0, 0.0) == {"value": None, "text": "no value here"}
    _compared(bench, "relative")
    largest = difference_grid(first, second, MAP_CELLS).sample(first, second, "potential").largest()
    floor = 1e-3 * largest * factor
    relative = _pointed(bench, r, z)
    assert relative["value"] == pytest.approx(100.0 * (two - one) / max(abs(one), floor), rel=1e-8)
    assert relative["text"] == Look().text(relative["value"], "%")
    with pytest.raises(InvalidValueError, match="finite number"):
        bench.side._marks.value(bench.context(), "tube-bias", "nan", 0.0)


def test_ver112_f_the_value_under_the_pointer_follows_the_scrubber_and_the_units(
    bench: Bench,
) -> None:
    answer = bench.side._writes.act(
        bench.context(), bench.root, f"analysis/data:{bench.sweep().id}", "map"
    )
    assert isinstance(answer, dict)
    group = answer["select"].rpartition("/")[2]
    read = []
    for k, _ in enumerate(bench.points()):
        bench.side._writes.scrub(bench.context(), bench.root, group, k)
        read.append(_pointed(bench, 0.25, -1.0, group)["value"])
    assert len(set(read)) == len(read) > 1
    ion = next(
        g.id
        for g in bench.results().plot_groups
        if isinstance(g, MapGroup) and g.quantity == "c_Na+_mol_m3"
    )
    index, r, z = _node_by(bench.side._read.fields(bench.project, bench.shown_run()), 0.25, -1.0)
    fields = bench.side._read.fields(bench.project, bench.shown_run())
    held = float(np.asarray(field_values(fields, "c_Na+_mol_m3")[2])[index])
    natural = _pointed(bench, r, z, ion)
    si = _pointed(bench, r, z, ion, look=Look(units="si"))
    assert (natural["value"], si["value"]) == pytest.approx((held / 1000.0, held), rel=1e-9)
    assert natural["text"].endswith("M") and si["text"].endswith("mol m⁻³")


def test_ver112_f_a_relative_maps_values_sample_its_grid_once(
    bench: Bench, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The grid's largest value, which the floor counts from, takes a second or two to read.
    _compared(bench, "relative")
    sampled: list[str] = []
    sample = DifferenceGrid.sample

    def counted(grid: DifferenceGrid, *runs: Any) -> FieldDifference:  # noqa: ANN401
        sampled.append(runs[2])
        return sample(grid, *runs)

    monkeypatch.setattr(DifferenceGrid, "sample", counted)
    monkeypatch.setattr("nanopnp.gui.workbench.scenes.maps._LARGEST", [])
    assert _pointed(bench, 0.25, -1.0)["value"] is not None
    assert _pointed(bench, 0.25, 1.0)["value"] is not None
    assert sampled == ["potential"] * 2, "each map drawn once, and no value over the grid"


def test_ver112_f_a_maps_places_are_the_whole_of_its_run_and_the_runs_own_pore(
    bench: Bench,
) -> None:
    # With no place listed, Zoom to offers its prompt alone.
    def windows(drawn: object) -> dict[str, list[float]]:
        assert isinstance(drawn, Arrays)
        return {place["id"]: place["window_nm"] for place in drawn.head["places"]}

    fields = bench.side._read.fields(bench.project, bench.shown_run())
    points = np.asarray(fields.whole[0]) * 1e9
    assert fields.wall_extent_nm is not None
    r, z = fields.wall_extent_nm
    one = windows(bench.side.map(bench.context(), "potential"))
    assert one["whole"] == [0.0, points[:, 0].max(), points[:, 1].min(), points[:, 1].max()]
    _, right, low, high = one["pore"]
    assert r < right < 1.2 * r and z < high < 1.5 * z and low == -high
    _compared(bench, "mirrored")
    both = windows(bench.side._maps.pair(bench.context(), "tube-bias"))
    assert both == {key: [-at[1], *at[1:]] for key, at in one.items()}
    _compared(bench, "difference")
    drawn = bench.side._maps.difference(bench.context(), "tube-bias")
    grid = [np.asarray(drawn.arrays[f"field.{axis}"]) for axis in "rz"]
    ends = [float(end) for axis in grid for end in (axis[0], axis[-1])]
    assert windows(drawn)["whole"] == pytest.approx(ends, rel=1e-6)
    assert windows(drawn)["pore"] == one["pore"]
    # A supplied mesh that names no wall says nowhere where the pore is.
    bare = dataclasses.replace(fields, wall_extent_nm=None)
    assert set(windows(scenes.field(bare, "potential", look=Look()))) == {"whole"}


def test_ver112_f_a_probe_on_a_sweeps_map_reads_the_point_the_scrubber_holds(bench: Bench) -> None:
    probe = Probe(id="p", r_nm=0.25, z_nm=-1.0)
    write_results(bench.project.root, bench.results().model_copy(update={"probes": [probe]}))
    answer = bench.side._writes.act(
        bench.context(), bench.root, f"analysis/data:{bench.sweep().id}", "map"
    )
    assert isinstance(answer, dict)
    group = answer["select"].rpartition("/")[2]
    factor = scenes.display_of("potential", Look())[1]
    read = []
    for k, point in enumerate(bench.points()):
        bench.side._writes.scrub(bench.context(), bench.root, group, k)
        fields = bench.side._read.fields(bench.project, bench.project.root / point)
        located = fields.locate(np.array([0.25]), np.array([-1.0])).read("potential")
        (marked,) = _marked(bench, group)
        assert marked["value"] == float(located[0]) * factor
        read.append(marked["value"])
    assert len(set(read)) == len(read) > 1
    marks = bench.side._marks.marks(bench.context(), group)
    assert isinstance(marks, dict) and SCRUB_TOPIC in marks["topics"]


def test_ver112_h_a_probe_placed_on_the_first_runs_half_stands_at_its_radius(bench: Bench) -> None:
    # Kept at -r, where neither run has a field, it reads no value on any map.
    bench.side._writes.probe(bench.context(), bench.root, r_nm=-0.25, z_nm=-1.0)
    assert (bench.results().probes[-1].r_nm, bench.results().probes[-1].z_nm) == (0.25, -1.0)
    bench.side._writes.edit(bench.context(), bench.root, "probe/p1", "r_nm", "-0.5")
    assert (bench.results().probes[-1].r_nm, bench.results().probes[-1].z_nm) == (0.5, -1.0)


def test_ver112_h_a_cut_along_z_stands_on_both_halves_of_a_mirrored_map_at_its_radius(
    bench: Bench,
) -> None:
    # Kept at -r, where neither run has a field, its line plot is empty; marked once, a mirrored
    # map says the cut reads the second run alone.
    context, root = bench.context(), bench.root
    bench.side._writes.cut(context, root, "r", -0.25)
    bench.side._writes.cut(context, root, "z", -1.0)

    def held(ident: str) -> Cut:
        return next(cut for cut in bench.results().cuts if cut.id == ident)

    assert (held("c1").at_nm, held("c2").at_nm) == (0.25, -1.0)
    _compared(bench, "mirrored")

    def drawn(read: str, **view: str) -> dict[str, tuple[float, bool]]:
        marks = bench.side.reads()[read](bench.context(), group="tube-bias", **view)
        assert isinstance(marks, dict)
        return {cut["id"]: (cut["at_nm"], cut["mirrored"]) for cut in marks["cuts"]}

    assert drawn("pair_marks") == {"axis": (0.0, True), "c1": (0.25, True), "c2": (-1.0, False)}
    assert not any(both for _, both in drawn("pair_marks", side="first").values())
    assert not any(both for _, both in drawn("marks").values())
    # Moved, typed and turned from a cut along r, it is held at |r| too.
    bench.side._writes.cut(context, root, "r", -0.5, id="c1")
    assert held("c1").at_nm == 0.5
    bench.side._writes.edit(context, root, "cut/c1", "at_nm", "-0.75")
    assert held("c1").at_nm == 0.75
    bench.side._writes.edit(context, root, "cut/c2", "axis", "r")
    assert held("c2").at_nm == 1.0
    # One an earlier version stored at -r is read at its radius; a height keeps its sign.
    stored = {"id": "c3", "at_nm": -0.25}
    assert Cut.model_validate({**stored, "axis": "r"}).at_nm == 0.25
    assert Cut.model_validate({**stored, "axis": "z"}).at_nm == -0.25


def test_ver112_h_a_two_point_cuts_end_on_the_first_runs_half_stands_at_its_radius(
    bench: Bench,
) -> None:
    # Held on the axis, an end placed on the mirrored half lands where nobody put it.
    _two_point(bench)
    _compared(bench, "mirrored")
    marks = bench.side.reads()["pair_marks"](bench.context(), group="tube-bias")
    assert isinstance(marks, dict)
    root = marks["context"].pop("root")
    bench.side._writes.ends(bench.context(), root, 1, -0.5, 2.0, **marks["context"])
    ends = next(cut for cut in bench.results().cuts if cut.id == "axis").ends_nm
    assert ends is not None and ends[1] == (0.5, 2.0)
    pair = bench.side._maps.pair(bench.context(), "tube-bias")
    right = np.asarray(ends, dtype=np.float32)
    assert np.array_equal(
        np.asarray(pair.arrays["cut/axis.points"]),
        np.concatenate([right, right * np.array([-1.0, 1.0], dtype=np.float32)]),
    )
    bench.side._writes.edit(bench.context(), bench.root, "cut/axis", "end2_r_nm", "-0.25")
    typed = next(cut for cut in bench.results().cuts if cut.id == "axis").ends_nm
    assert typed is not None and typed[1] == (0.25, 2.0)


def test_ver112_f_a_point_graph_is_the_located_read_at_its_probe_over_each_point(
    bench: Bench,
) -> None:
    results = bench.results()
    sweep = bench.sweep().id
    groups = [
        PointGroup(id="at-p", data=sweep, quantity="potential", probes=["p"]),
        PointGroup(id="speed-p", data=sweep, quantity="speed", probes=["p"]),
    ]
    write_results(
        bench.project.root,
        results.model_copy(
            update={
                "probes": [Probe(id="p", r_nm=0.25, z_nm=-1.0)],
                "plot_groups": [*results.plot_groups, *groups],
            }
        ),
    )
    r, z = np.array([0.25]), np.array([-1.0])
    runs = bench.project.results.runs_of(sweep)
    factor = scenes.display_of("potential", Look())[1]
    located = [
        float(bench.side._read.fields(bench.project, run).locate(r, z).read("potential")[0])
        * factor
        for run in runs
    ]
    defined = [float(v[0]) for v in bench.project.results.values(sweep, "speed", r, z)]
    for group, expected in (("at-p", located), ("speed-p", defined)):
        plot = bench.side._maps.point(bench.context(), group)
        assert isinstance(plot, dict)
        (series,) = plot["series"]
        assert sorted(series["y"]) == pytest.approx(sorted(expected), rel=1e-12)


def test_ver112_d_a_revolutions_map_holds_the_nodes_at_0_and_270_degrees(bench: Bench) -> None:
    results = bench.results()
    write_results(
        bench.project.root,
        results.model_copy(
            update={
                "data": [*results.data, RevolutionNode(id="turned", of="shown")],
                "plot_groups": [
                    *results.plot_groups,
                    MapGroup(id="turned-map", data="turned", quantity="potential"),
                ],
            }
        ),
    )
    drawn = bench.side._maps.revolved(bench.context(), "turned-map")
    points, values = _nodal(bench.side._read.fields(bench.project, bench.shown_run()))
    count = len(points)
    faces = np.asarray(drawn.arrays["faces.points"], dtype=np.float64)
    r, z = points[:, 0], points[:, 1]
    assert np.allclose(faces[:count], np.stack([r, 0 * r, z], axis=1), rtol=1e-6, atol=1e-6)
    assert np.allclose(faces[count:], np.stack([0 * r, -r, z], axis=1), rtol=1e-6, atol=1e-5)
    assert np.array_equal(
        np.asarray(drawn.arrays["faces.values"]),
        np.concatenate([values, values]).astype(np.float32),
        equal_nan=True,
    )
    assert len(drawn.arrays["shell.triangles"]) > 0
    tree = bench.side.tree(bench.context())
    groups = next(b for b in tree["branches"] if b["id"] == "groups")["nodes"]
    assert next(n for n in groups if n["id"].endswith("/turned-map"))["draws"] == "revolved"


def _turned(bench: Bench, quantity: str) -> str:
    results = bench.results()
    write_results(
        bench.project.root,
        results.model_copy(
            update={
                "data": [*results.data, RevolutionNode(id="turned", of="shown")],
                "plot_groups": [
                    *results.plot_groups,
                    MapGroup(id="turned-map", data="turned", quantity=quantity),
                ],
            }
        ),
    )
    return "analysis/groups:map/turned-map"


def test_ver112_d_a_revolution_parts_its_faces_by_the_runs_materials_and_greys_the_unmapped(
    bench: Bench,
) -> None:
    # The run's mesh names each material; a concentration maps the electrolyte alone, so the
    # protein and the membrane are drawn from their own elements, grey, with no value.
    mesh = bench.project.results.mesh(bench.shown_run())
    assert mesh is not None
    item = _turned(bench, "c_Na+_mol_m3")
    drawn = bench.side._maps.revolved(bench.context(), "turned-map")
    parts = {part["id"]: part for part in drawn.head["parts"]}
    assert list(parts) == [*mesh.materials, scenes.BOUNDARY]
    solid = [m for m in mesh.materials if m != "electrolyte"]
    assert [m for m in mesh.materials if parts[m]["values"] is None] == solid
    assert all(parts[m]["colour"] is None for m in solid)
    for index, material in enumerate(mesh.materials):
        if material in solid:
            elements = int(np.sum(np.asarray(mesh.material) == index))
            assert len(drawn.arrays[parts[material]["triangles"]]) == 2 * elements
    assert parts[scenes.BOUNDARY]["opacity"] == pytest.approx(0.7)
    form = bench.side.pane(bench.context(), item, "analysis:group")
    fields = {f["id"]: f for s in form["sections"] for f in s["fields"]}
    assert {f"materials.{m}.colour" for m in solid} | {"boundary.colour"} == {
        key for key in fields if key.endswith(".colour")
    }
    assert fields["materials.electrolyte.opacity"]["value"] == 1.0


def test_ver112_h_turning_a_run_in_3d_adds_its_revolution_and_map_in_one_step_undone(
    bench: Bench,
) -> None:
    before = bench.file.read_bytes()
    answers: list[object] = []
    step = bench.written(
        lambda c: answers.append(
            bench.side._writes.act(c, bench.root, "analysis/data:shown", "revolve")
        )
    )
    assert step is not None
    [answer] = answers
    assert isinstance(answer, dict)
    group = answer["select"].rpartition("/")[2]
    made = next(g for g in bench.results().plot_groups if g.id == group)
    assert isinstance(made, MapGroup)
    node = next(n for n in bench.results().data if n.id == made.data)
    assert isinstance(node, RevolutionNode) and node.of == "shown"
    assert step.label == f"Revolution {node.id} added"
    assert bench.side._maps.revolved(bench.context(), group).head["parts"]
    # A revolution listed among a study's runs reads as a run of its own.
    tree = bench.side.tree(bench.context())
    assert isinstance(tree, dict)
    listed = [each["icon"] for each in tree["branches"][0]["nodes"]]
    assert listed == ["run", "data", "comparison", "revolution"]
    bench.undo()
    assert bench.file.read_bytes() == before


def test_ver112_h_a_materials_opacity_and_colour_are_steps_undone_byte_for_byte(
    bench: Bench,
) -> None:
    item = _turned(bench, "c_Na+_mol_m3")
    before = bench.file.read_bytes()
    for field, value in (
        ("materials.protein.opacity", 0.25),
        ("materials.protein.colour", "#c08040"),
    ):
        step = bench.written(
            lambda c, f=field, v=value: bench.side._writes.set(
                c, bench.root, item, "analysis:group", field=f, value=v
            )
        )
        assert step is not None and step.label == "Plot group turned-map changed"
    protein = next(
        p
        for p in bench.side._maps.revolved(bench.context(), "turned-map").head["parts"]
        if p["id"] == "protein"
    )
    assert (protein["opacity"], protein["colour"]) == (0.25, "#c08040")
    with pytest.raises(InvalidValueError, match="0 ≤ opacity ≤ 1"):
        bench.side._writes.set(
            bench.context(),
            bench.root,
            item,
            "analysis:group",
            field="boundary.opacity",
            value=1.5,
        )
    bench.undo()
    bench.undo()
    assert bench.file.read_bytes() == before


# -- (g) the scrubber ------------------------------------------------------------------------


def test_ver112_g_the_scrubber_moves_the_point_a_sweeps_map_draws_with_no_file_change_or_step(
    bench: Bench,
) -> None:
    answer = bench.side._writes.act(
        bench.context(), bench.root, f"analysis/data:{bench.sweep().id}", "map"
    )
    assert isinstance(answer, dict)
    group = answer["select"].rpartition("/")[2]
    before = bench.file.read_bytes()
    first = bench.side.map(bench.context(), group)
    context = bench.context()
    step = bench.written(lambda c: bench.side._writes.scrub(c, bench.root, group, 1))
    bench.side._writes.scrub(context, bench.root, group, "1")
    second = bench.side.map(bench.context(), group)
    expected = _nodal(
        bench.side._read.fields(bench.project, bench.project.root / bench.points()[1])
    )[1]
    assert step is None and bench.file.read_bytes() == before
    assert context.topics == [SCRUB_TOPIC] and SCRUB_TOPIC in second.head["topics"]
    assert np.array_equal(
        np.asarray(second.arrays["field.values"]), expected.astype(np.float32), equal_nan=True
    )
    assert first.head["bars"]["field"]["low"] == second.head["bars"]["field"]["low"]
    with pytest.raises(InvalidValueError, match="points, 0 to"):
        bench.side._writes.scrub(bench.context(), bench.root, group, len(bench.points()))


def _chooser(head: dict[str, Any], ident: str) -> dict[str, Any]:
    return next(each for each in head["choosers"] if each["id"] == ident)


def test_ver112_l_a_maps_strip_chooses_its_data_as_data_lists_it_and_the_form_names_the_same(
    bench: Bench,
) -> None:
    # A chooser listing other entries than Data, or a choice the form does not follow, draws a
    # run the user did not pick.
    drawn = bench.side.map(bench.context(), "potential")
    data = _chooser(drawn.head, "data")
    values = [choice["value"] for choice in data["choices"]]
    point = f"run/{bench.points()[0]}"
    assert data["value"] == "shown" and values[0] == "shown"
    assert point in values and "tube-bias" in values
    # No study's row stands over its entries, so each says its study: two studies hold like runs.
    [study] = bench.project.items("study")
    listed = [each["label"] for each in data["choices"] if each["value"] != "tube-bias"]
    assert len(listed) > 2 and [each for each in listed if study not in each] == []
    step = bench.written(lambda c: bench.side._writes.choose(c, bench.root, "potential", point))
    group = next(g for g in bench.results().plot_groups if g.id == "potential")
    entry = next(n for n in bench.results().data if n.id == group.data)
    assert step is not None and isinstance(entry, RunNode) and entry.run == bench.points()[0]
    redrawn = bench.side.map(bench.context(), "potential")
    form = bench.side.pane(bench.context(), "analysis/groups:map/potential", "analysis:group")
    fields = {f["id"]: f for s in form["sections"] for f in s["fields"]}
    assert _chooser(redrawn.head, "data")["value"] == group.data == fields["data"]["value"]
    expected = _nodal(
        bench.side._read.fields(bench.project, bench.project.root / bench.points()[0])
    )[1]
    assert np.array_equal(
        np.asarray(redrawn.arrays["field.values"]), expected.astype(np.float32), equal_nan=True
    )


def test_ver112_g_the_scrubber_stands_in_the_strip_and_the_form_each_moving_the_one_point(
    bench: Bench,
) -> None:
    answer = bench.side._writes.act(
        bench.context(), bench.root, f"analysis/data:{bench.sweep().id}", "map"
    )
    assert isinstance(answer, dict)
    item = answer["select"]
    group = item.rpartition("/")[2]
    before = bench.file.read_bytes()
    step = bench.written(
        lambda c: bench.side._writes.set(
            c, bench.root, item, "analysis:group", field="point", value="1"
        )
    )
    head = bench.side.map(bench.context(), group).head
    form = bench.side.pane(bench.context(), item, "analysis:group")
    fields = {f["id"]: f for s in form["sections"] for f in s["fields"]}
    assert step is None and bench.file.read_bytes() == before
    assert _chooser(head, "point")["value"] == fields["point"]["value"] == "1"
    scrub = _chooser(head, "point")
    assert scrub["write"] == "analysis/scrub" and scrub["context"]["group"] == group


def test_ver112_l_a_picked_points_answer_says_the_run_now_shown_by_its_label(
    bench: Bench,
) -> None:
    # A sentence naming the point's key, or the run shown before the pick, tells the user the
    # wrong run is shown.
    run = bench.points()[0]
    answer = bench.side._writes.picked(bench.context(), bench.root, key=run)
    assert isinstance(answer, dict)
    assert (
        answer["said"]
        == f"Shown run: {bench.side._read.label_of(bench.project, Look(), bench.shown_run())}."
    )
    assert answer["select"] == "analysis/data:shown"


def test_ver112_l_two_runs_choose_their_view_in_the_strip(bench: Bench) -> None:
    _compared(bench, "difference")
    head = bench.side.map(bench.context(), "tube-bias").head
    view = _chooser(head, "view")
    assert view["value"] == "difference"
    assert [c["value"] for c in view["choices"]] == [
        "mirrored",
        "side_by_side",
        "difference",
        "relative",
    ]
    bench.side._writes.set(bench.context(), **view["context"], **{view["key"]: "mirrored"})
    assert next(g for g in bench.results().plot_groups if g.id == "tube-bias").view == "mirrored"


def test_ver112_l_a_global_groups_strip_checks_its_sweeps_and_runs(bench: Bench) -> None:
    plot = bench.side._charts.global_(bench.context(), "current-bias")
    assert isinstance(plot, dict)
    data = _chooser(plot, "data")
    sweep = f"data:{bench.sweep().id}"
    assert data["checked"] == [sweep] and sweep in [c["value"] for c in data["choices"]]
    bench.side._writes.set(bench.context(), **data["context"], **{data["key"]: sweep})
    group = next(g for g in bench.results().plot_groups if g.id == "current-bias")
    assert isinstance(group, GlobalGroup) and group.data == []


# -- (h) each write of the tree undone and redone byte for byte ------------------------------


def _set(bench: Bench, item: str, tool: str, **values: object) -> Call:
    return lambda c: bench.side._writes.set(c, bench.root, item, f"analysis:{tool}", **values)


def _act(bench: Bench, node: str, action: str) -> Call:
    return lambda c: bench.side._writes.act(c, bench.root, node, action)


Prepare = Callable[[Bench], object] | None
WRITES: dict[str, tuple[Prepare, Callable[[Bench], Call]]] = {
    "group made": (None, lambda b: _act(b, "analysis/data:shown", "map")),
    "group set": (
        None,
        lambda b: _set(b, "analysis/groups:map/potential", "group", field="scale", value="symlog"),
    ),
    "two runs' view set": (
        None,
        lambda b: _set(b, "analysis/groups:map/tube-bias", "group", field="view", value="mirrored"),
    ),
    "group deleted": (None, lambda b: _act(b, "analysis/groups:map/potential", "delete")),
    "probe placed": (None, lambda b: lambda c: b.side._writes.probe(c, b.root, 0.5, 1.0)),
    "probe moved": (
        lambda b: b.side._writes.probe(b.context(), b.root, 0.5, 1.0),
        lambda b: lambda c: b.side._writes.probe(c, b.root, 0.25, -2.0, id="p1"),
    ),
    "probe's r set in its row": (
        lambda b: b.side._writes.probe(b.context(), b.root, 0.5, 1.0),
        lambda b: lambda c: b.side._writes.edit(c, b.root, "probe/p1", "r_nm", "0.25"),
    ),
    "cut placed": (None, lambda b: lambda c: b.side._writes.cut(c, b.root, "z", 1.5)),
    "cut moved": (None, lambda b: lambda c: b.side._writes.cut(c, b.root, "r", 0.75, id="axis")),
    "cut turned two-point": (
        None,
        lambda b: _set(b, "analysis/marks:cut/axis", "marks", field="axis", value="points"),
    ),
    "cut's end dragged": (
        lambda b: _two_point(b),  # noqa: PLW0108 - defined below
        lambda b: (
            lambda c: b.side._writes.ends(c, b.root, 1, 0.5, 2.0, cut="axis", group="potential")
        ),
    ),
    "quantity checked": (
        None,
        lambda b: _set(
            b, "analysis/quantities:current_A", "quantities", action="quantities:transport_number"
        ),
    ),
    "quantity reordered": (None, lambda b: _act(b, "analysis/quantities:conductance_S", "up")),
    "definition set": (
        lambda b: b.side._writes.act(b.context(), b.root, "analysis/definitions", "add"),
        lambda b: _set(
            b, "analysis/definitions:d1", "definitions", field="expression", value="2.5"
        ),
    ),
    "comparison made": (
        None,
        lambda b: _act(b, f"analysis/data:run/{b.points()[0]}", "compare"),
    ),
    "runs compared": (
        None,
        lambda b: lambda c: b.side._writes.compare_runs(c, b.root, *b.points()[:2]),
    ),
    "label set": (
        None,
        lambda b: _set(
            b, f"analysis/data:{b.sweep().id}", "data", field="label", value="The bias swept"
        ),
    ),
    "data chosen in its strip": (
        None,
        lambda b: lambda c: b.side._writes.choose(c, b.root, "potential", f"run/{b.points()[0]}"),
    ),
    "shown run set": (None, lambda b: lambda c: b.side._writes.show(c, b.root, run=b.points()[1])),
    "follow newest": (
        lambda b: b.side._writes.show(b.context(), b.root, run=b.points()[1]),
        lambda b: _act(b, "analysis/data:shown", "follow"),
    ),
    "set made": (None, lambda b: _act(b, f"analysis/data:run/{b.points()[0]}", "overlay")),
    "set's run checked": (
        lambda b: b.side._writes.act(
            b.context(), b.root, f"analysis/data:run/{b.points()[0]}", "overlay"
        ),
        lambda b: _act(b, "analysis/data:set-1", f"member:{b.points()[1]}"),
    ),
    "section group made": (None, lambda b: _act(b, "analysis/data:shown", "section")),
    "figure's format set": (
        None,
        lambda b: _set(
            b, "analysis/groups:line/axial", "group", field="export.figure", value="svg"
        ),
    ),
    "measured file added": (
        lambda b: _measured(b),  # noqa: PLW0108 - defined below
        lambda b: (
            lambda c: b.side._writes.dataset(
                c, b.root, "current-bias", path=str(b.project.root.parent / "measured.csv")
            )
        ),
    ),
}


@pytest.mark.parametrize("kind", list(WRITES))
def test_ver112_h_each_write_of_the_tree_undone_and_redone_restores_the_file_byte_for_byte(
    bench: Bench, kind: str
) -> None:
    prepare, edit = WRITES[kind]
    if prepare is not None:
        prepare(bench)
        bench.opened.histories.clear()
    before = bench.file.read_bytes()
    step = bench.written(edit(bench))
    after = bench.file.read_bytes()
    assert after != before, f"{kind} changed nothing"
    assert step is not None
    assert bench.undo() == step
    assert bench.file.read_bytes() == before
    assert bench.redo() == step
    assert bench.file.read_bytes() == after


def test_ver153_j_a_comparison_of_two_runs_is_added_once_in_their_order_and_then_selected(
    bench: Bench,
) -> None:
    compare = bench.side.writes()["compare-runs"]
    first, second = bench.points()[:2]
    answers: list[object] = []

    def pressed(*runs: str) -> Step | None:
        return bench.written(
            lambda c: answers.append(compare(c, bench.root, first=runs[0], second=runs[1]))
        )

    made = pressed(second, first)
    assert made is not None
    nodes = [node for node in bench.results().data if isinstance(node, ComparisonNode)]
    assert nodes[-1].runs == (second, first)
    assert made.label == f"Comparison {nodes[-1].id} added"
    held = bench.file.read_bytes()
    # The same pair again, also as a model may write a folder, makes no step and writes nothing.
    assert pressed(second, first) is None
    assert pressed(f"{second}/", f"./{first}") is None
    assert bench.file.read_bytes() == held
    assert len(answers) == 3 and answers[0] == answers[1] == answers[2]
    assert answers[0] == {"select": f"analysis/data:{nodes[-1].id}", "tool": "analysis:data"}
    # The other order is another comparison, whose differences have the other sign.
    assert pressed(first, second) is not None


def test_ver153_j_one_run_twice_and_a_run_deleted_since_are_refused_with_the_file_unchanged(
    bench: Bench,
) -> None:
    held, (first, second) = bench.file.read_bytes(), bench.points()[:2]
    for pair, words in {
        (first, first): "the same run",
        (first, f"{second[:-4]}gone"): "has no run record",
        (first, "../elsewhere"): "not a folder of the project",
        (first, ""): "each by its folder",
    }.items():
        with pytest.raises((InvalidValueError, ProjectError), match=words):
            bench.side._writes.compare_runs(bench.context(), bench.root, *pair)
    assert bench.file.read_bytes() == held


def test_ver112_h_no_action_of_the_tree_asks_first_as_undo_takes_each_back(bench: Bench) -> None:
    bench.side._writes.probe(bench.context(), bench.root, 0.5, 1.0)
    tree = bench.side.tree(bench.context())
    assert isinstance(tree, dict)
    actions = [
        action
        for branch in tree["branches"]
        for node in branch["nodes"]
        for action in node.get("actions", [])
    ]
    assert sum(action["id"] == "delete" for action in actions) > 3
    assert {action.get("confirm") for action in actions} == {None}


def _drawn(bench: Bench) -> dict[str, Call]:
    # What the page may keep open of the results: the tree and each kind of view, and one form.
    side, group = bench.side, "analysis/groups:map/potential"
    return {
        # The page names the tree's topics itself, which are the scenes'.
        "tree": lambda c: {"topics": SCENE_TOPICS, "tree": side.tree(c)},
        "map": lambda c: side.map(c, "potential"),
        "line": lambda c: side._charts.line(c, "axial"),
        "global": lambda c: side._charts.global_(c, "current-bias"),
        "marks": lambda c: side._marks.marks(c, "potential"),
        "quantities": side._marks.quantities,
        "probes": side._marks.probes,
        "cuts": side._marks.cuts,
        "form": formed(side, group, "analysis:group"),
    }


CHANGED: dict[str, set[str]] = {
    "group set": {"map", "form"},
    "group deleted": {"tree"},
    "probe placed": {"tree", "marks", "probes"},
    "cut moved": {"marks", "line", "cuts"},
    "quantity reordered": {"tree", "quantities"},
    "shown run set": {"tree", "map", "line", "quantities"},
    "runs compared": {"tree"},
    "measured file added": {"global"},
    "scrubbed": {"map", "form"},
}
"""The views that change with one write of each kind of node of :data:`WRITES`, and a scrub."""


def test_ver112_h_each_write_names_the_topics_of_every_view_it_changes(bench: Bench) -> None:
    # A write that names too few leaves a plot, a table or the tree on the run or the group before,
    # until the page is loaded again.
    text = bench.file.read_bytes()
    drawn = "analysis/groups:map/potential"
    writes = WRITES | {
        "scrubbed": (
            lambda b: _set(b, drawn, "group", field="data", value=b.sweep().id)(b.context()),
            lambda b: lambda c: b.side._writes.scrub(c, b.root, "potential", 1),
        )
    }
    for kind, changed in CHANGED.items():
        prepare, edit = writes[kind]
        bench.file.write_bytes(text)
        if prepare is not None:
            prepare(bench)
        reads = {name: read for name, read in _drawn(bench).items() if name in changed}
        assert redrawn(bench.context, reads, edit(bench)) == changed, kind


STEPS: dict[str, Callable[[Bench], str]] = {
    "group made": lambda b: "Plot group shown-map1 added",
    "group set": lambda b: "Plot group potential changed",
    "two runs' view set": lambda b: "Plot group tube-bias changed",
    "group deleted": lambda b: "Plot group potential deleted",
    "probe placed": lambda b: "Probe p1 placed",
    "probe moved": lambda b: "Probe p1 moved",
    "probe's r set in its row": lambda b: "Probe p1 moved",
    "cut placed": lambda b: "Cut c1 placed",
    "cut moved": lambda b: "Cut axis moved",
    "cut turned two-point": lambda b: "Cut axis moved",
    "cut's end dragged": lambda b: "Cut axis's end 2 moved",
    "quantity checked": lambda b: "Quantity transport number shown",
    "quantity reordered": lambda b: "Quantity conductance moved up",
    "definition set": lambda b: "Definition d1 changed",
    "comparison made": lambda b: "Comparison comparison-1 added",
    "runs compared": lambda b: "Comparison comparison-1 added",
    "label set": lambda b: f"Sweep {b.sweep().id} changed",
    "data chosen in its strip": lambda b: "Plot group potential changed",
    "shown run set": lambda b: (
        f"Shown run: {b.side._read.label_of(b.project, Look(), b.project.root / b.points()[1])}"
    ),
    "follow newest": lambda b: "Shown run follows the newest",
    "set made": lambda b: "Set set-1 added",
    "set's run checked": lambda b: "Set set-1 changed",
    "section group made": lambda b: "Plot group shown-section1 added",
    "figure's format set": lambda b: "Plot group axial changed",
    "measured file added": lambda b: "Measured file added to plot group current-bias",
}


@pytest.mark.parametrize("kind", list(WRITES))
def test_ver112_h_each_write_of_the_tree_names_its_undo_step_by_what_it_did_to_which_node(
    bench: Bench, kind: str
) -> None:
    # A step named by the file it changed says "Change of the results" for every write of the
    # tree, so the Edit menu cannot tell a probe moved from a group deleted.
    prepare, edit = WRITES[kind]
    if prepare is not None:
        prepare(bench)
        bench.opened.histories.clear()
    expected = STEPS[kind](bench)
    step = bench.written(edit(bench))
    assert step is not None and step.label == expected


# -- VER-114 (k): streamlines, the relative view, a cut between two points -------------------


def test_ver114_k_a_maps_streamlines_are_the_librarys_lines_each_headed_at_its_middle(
    bench: Bench,
) -> None:
    # A layer traced on another window, or its vertices reordered, draws lines the export and
    # the library do not hold.
    bench.side._writes.set(
        bench.context(),
        bench.root,
        "analysis/groups:map/u_z",
        "analysis:group",
        field="layers.streamlines",
        value="u_m_s",
    )
    drawn = bench.side.map(bench.context(), "u_z")
    layer = next(each for each in drawn.head["layers"] if each["id"] == "streamlines")
    assert layer["segments"] and layer["points"] == "streamlines.points"
    window = tuple(drawn.head["window_nm"])
    fields = bench.side._read.fields(bench.project, bench.shown_run())
    lines = field_streamlines(fields, "u_m_s", window).lines
    points = np.asarray(drawn.arrays["streamlines.points"])
    cell = min(window[1] - window[0], window[3] - window[2]) / STREAMLINES_ACROSS
    at = 0
    for line in lines:
        pairs = np.stack([line[:-1], line[1:]], axis=1).reshape(-1, 2).astype(np.float32)
        assert np.array_equal(points[at : at + len(pairs)], pairs)
        at += len(pairs)
        tip, first, again, second = points[at : at + 4].astype(np.float64)
        at += 4
        assert np.array_equal(tip, again) and np.array_equal(
            tip, line[len(line) // 2].astype(np.float32)
        )
        for stroke in (first, second):
            assert abs(np.hypot(*(stroke - tip)) - ARROW_HEAD * cell) < 1e-5
    assert at == len(points)


def test_ver114_k_a_relative_difference_is_the_librarys_in_percent_on_its_floor(
    bench: Bench,
) -> None:
    first, second = _compared(bench, "relative")
    drawn = bench.side.map(bench.context(), "tube-bias")
    grid = difference_grid(first, second, MAP_CELLS)
    found = grid.sample(first, second, "potential")
    fraction, floor = found.relative()
    shown = fraction * 100.0
    assert np.array_equal(
        np.asarray(drawn.arrays["field.values"]), shown.astype(np.float32), equal_nan=True
    )
    near = in_window(shown, found.r_nm, found.z_nm, drawn.head["window_nm"])
    reach = float(np.percentile(np.abs(near[np.isfinite(near)]), 99.0))
    bar = drawn.head["bars"]["field"]
    assert (bar["low"], bar["high"], bar["unit"]) == (-reach, reach, "%")
    factor = scenes.display_of("potential", Look())[1]
    floor_text = bench.context().look.text(floor * factor, "mV")
    assert drawn.head["notes"][0] == (
        f"The difference is divided by the first run's |value|, or by {floor_text} where that is "
        "smaller."
    )
    tree = bench.side.tree(bench.context())
    groups = next(b for b in tree["branches"] if b["id"] == "groups")["nodes"]
    assert next(n for n in groups if n["id"].endswith("/tube-bias"))["draws"] == "difference"
    # A floor typed in the display unit is held in SI and divides where |first| is under it.
    typed = 2.0 * floor * factor
    bench.side._writes.set(
        bench.context(),
        bench.root,
        "analysis/groups:map/tube-bias",
        "analysis:group",
        field="relative_floor",
        value=str(typed),
    )
    group = next(g for g in bench.results().plot_groups if g.id == "tube-bias")
    assert isinstance(group, MapGroup)
    assert group.relative_floor == pytest.approx(typed / factor, rel=1e-12)
    floored = bench.side.map(bench.context(), "tube-bias")
    expected = found.relative(group.relative_floor)[0] * 100.0
    assert np.array_equal(
        np.asarray(floored.arrays["field.values"]), expected.astype(np.float32), equal_nan=True
    )


def _two_point(bench: Bench) -> None:
    bench.side._writes.set(
        bench.context(),
        bench.root,
        "analysis/marks:cut/axis",
        "analysis:marks",
        field="axis",
        value="points",
    )


def test_ver114_k_a_cut_turned_two_point_keeps_its_line_and_its_ends_are_the_maps_grips(
    bench: Bench,
) -> None:
    # A two-point cut sent as a cut mark has no at_nm, which the map's marks refuse.
    _two_point(bench)
    fields = bench.side._read.fields(bench.project, bench.shown_run())
    _, reach_r, _, reach_z = pore_window(fields)
    del reach_r
    cut = next(c for c in bench.results().cuts if c.id == "axis")
    assert cut.axis == "points" and cut.ends_nm == ((0.0, -reach_z), (0.0, reach_z))
    marks = bench.side._marks.marks(bench.context(), "potential")
    assert isinstance(marks, dict)
    assert all(each["id"] != "axis" for each in marks["cuts"])
    assert marks["vertices"]["points"] == [[0.0, -reach_z], [0.0, reach_z]]
    assert marks["vertices"]["closed"] is False and marks["vertices"]["layer"] == "cut/axis"
    assert marks["writes"]["vertex"] == "analysis/ends" and marks["context"]["cut"] == "axis"
    bench.side._writes.ends(
        bench.context(), bench.root, 1, -0.5, 2.0, cut="axis", group="potential"
    )
    moved = next(c for c in bench.results().cuts if c.id == "axis")
    assert moved.ends_nm == ((0.0, -reach_z), (0.0, 2.0))
    drawn = bench.side.map(bench.context(), "potential")
    assert any(layer["id"] == "cut/axis" for layer in drawn.head["layers"])
    assert np.array_equal(
        np.asarray(drawn.arrays["cut/axis.points"]),
        np.asarray(moved.ends_nm, dtype=np.float32),
    )
    before = bench.file.read_bytes()
    with pytest.raises(InvalidValueError, match="between two points"):
        bench.side._writes.cut(bench.context(), bench.root, "z", 1.0, id="axis")
    with pytest.raises(InvalidValueError, match="between two points"):
        bench.side._writes.set(
            bench.context(),
            bench.root,
            "analysis/marks:cut/axis",
            "analysis:marks",
            field="at_nm",
            value="1.0",
        )
    assert bench.file.read_bytes() == before
    bench.side._writes.set(
        bench.context(),
        bench.root,
        "analysis/marks:cut/axis",
        "analysis:marks",
        field="end1_r_nm",
        value="0.25",
    )
    typed = next(c for c in bench.results().cuts if c.id == "axis")
    assert typed.ends_nm == ((0.25, -reach_z), (0.0, 2.0))
    low, high = cut_extremes(fields, "potential", "points", None, typed.ends_nm)
    assert low is not None and high is not None


NAMED = {
    "current_A": "current",
    "conductance_S": "conductance",
    "bias_V": "bias",
    "currents_A.Cl-": "Cl⁻ current",
    "currents_A.Na+": "Na⁺ current",
    "pore_concentrations_M.Na+": "mean Na⁺ concentration in pore",
}
"""How a table names each number that the tube's runs record, an ion's charge raised."""


def test_ver142_d_the_numbers_of_two_runs_are_the_librarys_less_those_that_are_equal(
    bench: Bench, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A value rounded before it is subtracted, or an equal pair among them, would read as a
    # difference that the runs do not have.
    first, second = bench.project.results.runs_of("tube-bias")
    library = quantity_differences(RunData.open(first), RunData.open(second))
    equal = QuantityDifference("conductance_S", 2e-9, 2e-9, 0.0, 0.0)
    unshared = [each for each in library if each.share is None]
    assert unshared, "the two runs record no first value of 0"
    assert unshared[0].key == "clamp_activations", "the first value of 0 is no count"
    from_zero = replace(unshared[0], second=3.0, difference=3.0)
    swapped = {equal.key: equal, from_zero.key: from_zero}
    # The tube's runs record no average, and an ion's number is not always its current.
    mean = QuantityDifference("pore_concentrations_M.Na+", 0.15, 0.5, 0.35, 0.35 / 0.15)
    planted = [*(swapped.get(each.key, each) for each in library), mean]
    monkeypatch.setattr(marks, "quantity_differences", lambda one, two: planted)
    table = bench.side.reads()["numbers"](bench.context(), data="tube-bias", item="", title="")
    assert isinstance(table, dict)
    kept = [each for each in planted if each.first != each.second]
    assert equal in planted and from_zero in kept and len(kept) == len(library) > 2
    names = [NAMED.get(each.key, "") for each in kept if each.key in NAMED]
    assert [row[0] for row in table["rows"] if row[0] in NAMED.values()] == names
    assert len(table["rows"]) == len(kept)
    heads = ["Quantity", "First", "Second", "Difference", "Unit", "Share of first (%)"]
    assert table["columns"] == heads
    for each, row, values in zip(kept, table["rows"], table["values"], strict=True):
        shown = each.key.partition(".")[0]
        unit, factor = Look().display(unit_of(shown))
        assert row[4] == unit
        read = [value / factor for value in values[1:4]]
        assert read == pytest.approx([each.first, each.second, each.difference], rel=1e-12, abs=0)
        # A computed number keeps its trailing zeros: -3.420 stands beside -1.709. A count has none.
        if each.key == from_zero.key:
            assert row[1:4] == ["0", "3", "+3"]
            continue
        for text, number in zip(row[1:4], values[1:4], strict=True):
            digits = re.sub(r"e.*|[^0-9]", "", text).lstrip("0")
            assert number == 0 or len(digits) >= 4, f"{each.key}: {text}"
        if each.share is None:
            assert (values[5], row[5]) == (None, "the first is zero")
        else:
            assert values[5] == pytest.approx(100 * each.share, rel=1e-12, abs=0)


def test_ver114_k_a_comparisons_form_tables_the_librarys_differences_of_its_cases(
    bench: Bench,
) -> None:
    form = bench.side.pane(bench.context(), "analysis/data:tube-bias", "analysis:data")
    assert isinstance(form, dict)
    first, second = bench.project.results.runs_of("tube-bias")
    # Two points of a sweep differ in their bias, and in the name each point's case is given,
    # which is no difference a reader looks for.
    cases = next(
        t for section in form["sections"] for t in section["tables"] if t["id"] == "differences"
    )
    assert "name" in [path for path, *_ in differences(RunData.open(first), RunData.open(second))]
    assert [(row["label"], row["lines"]) for row in cases["rows"]] == [
        ("Bias", ["+50\u202fmV and \u221250\u202fmV"])
    ]
    node = next(each for each in bench.results().data if each.id == "tube-bias")
    unlabelled = node.model_copy(update={"label": None})
    assert (
        bench.side._read.entry_label(bench.project, Look(), unlabelled)
        == "bias +50 or \u221250\u202fmV"
    )
    # Two biases that four figures write alike are still told apart, each way round.
    look = Look()
    assert _both(look, "boundary_conditions.bias_V", 0.1, 0.10001) == [
        "+100\u202fmV",
        "+100.01\u202fmV",
    ]
    assert _both(look, "boundary_conditions.bias_V", 0.1, 0.1) == ["+100\u202fmV"] * 2
    # The comparison opens the table of its numbers, which the form leaves to it.
    tree = bench.side.tree(bench.context())
    assert isinstance(tree, dict)
    drawn = {node["id"]: node.get("draws") for node in tree["branches"][0]["nodes"]}
    assert drawn["analysis/data:tube-bias"] == "numbers"
    assert drawn["analysis/data:shown"] is None


PARTED = re.compile(r"\d[)]? +(?:nm|[mpnk]?[VAS]|m?M|%)(?![\w])")
"""A number whose unit a line can leave behind it."""


def test_ver125_g_a_name_analysis_writes_parts_a_number_from_its_unit(bench: Bench) -> None:
    # A line of the tree, or of a table, would end in a number and the next start with its unit.
    project, look = bench.project, Look()
    results = bench.results()
    names = {
        node.id: bench.side._read.entry_label(
            project, look, node.model_copy(update={"label": None})
        )
        for node in results.data
    }
    names |= {
        f"run {k}": run.label
        for k, run in enumerate(bench.side._read.runs(project, look))
        if run.label
    }
    names |= {
        f"group {group.id}": bench.side._read.group_label(project, look, results, group)
        for group in results.plot_groups
    }
    form = bench.side.pane(bench.context(), "analysis/data:tube-bias", "analysis:data")
    assert isinstance(form, dict)
    names |= {
        f"{table['id']} {row['id']}": line
        for section in form["sections"]
        for table in section["tables"]
        for row in table["rows"]
        for line in row["lines"]
    }
    cuts = {
        "axis": Cut(id="axis", axis="r", at_nm=0.0),
        "wall": Cut(id="wall", axis="z", at_nm=-1.5),
        "ends": Cut(id="ends", axis="points", ends_nm=((0.0, -3.0), (1.0, 3.0))),
    }
    names |= {f"cut {name}": _cut_label(cut) for name, cut in cuts.items()}
    names |= {f"along {name}": _along(cut) for name, cut in cuts.items()}
    names["probe"] = _probe_label(Probe(id="p1", r_nm=0.5, z_nm=-1.0))
    assert "\u202fmV" in names["tube-bias"]
    assert {name: said for name, said in names.items() if PARTED.search(said)} == {}
    assert names["cut axis"] == "Cut axis, r\u00a0=\u00a00\u202fnm"
    assert names["along wall"] == "along r at z\u00a0=\u00a0\u22121.5\u202fnm"


# -- VER-114 (k): the section plot, a set, a measured file and its residuals -----------------


def _section_group(bench: Bench, entry: str = "shown", **values: object) -> str:
    answer = bench.side._writes.act(
        bench.context(), bench.root, f"analysis/data:{entry}", "section"
    )
    assert isinstance(answer, dict)
    for field, value in values.items():
        bench.side._writes.set(
            bench.context(),
            bench.root,
            answer["select"],
            "analysis:group",
            field=field,
            value=value,
        )
    return str(answer["select"]).rpartition("/")[2]


@pytest.mark.parametrize("measure", ["average", "integral"])
def test_ver114_k_a_section_plots_series_are_the_librarys_section_values(
    bench: Bench, measure: str
) -> None:
    # Sections read at other heights, an average left in SI, or an integral and an average
    # swapped each draw numbers the library and the export do not hold.
    group = _section_group(bench, measure=measure)
    plot = bench.side._charts.section(bench.context(), group)
    assert isinstance(plot, dict)
    [series] = plot["series"]
    fields = bench.side._read.fields(bench.project, bench.shown_run())
    found = section_values(fields, "potential", section_heights_nm(fields, "potential"))
    factor = scenes.display_of("potential", Look())[1] if measure == "average" else 1.0
    expected = (found.average if measure == "average" else found.integral) * factor
    assert np.array_equal(np.asarray(series["x"]), found.z_nm)
    y = np.asarray([np.nan if v is None else v for v in series["y"]], dtype=np.float64)
    assert np.isfinite(y).any()
    assert np.allclose(y, expected, rtol=1e-12, atol=0.0, equal_nan=True)
    words = "section average" if measure == "average" else "section integral"
    assert words in plot["panels"][0]["y"]["label"]


def test_ver114_k_a_section_plots_current_is_the_librarys_between_the_faces_alone(
    bench: Bench,
) -> None:
    # The current drawn from a cross-section sum of the sampled density, or at sections beyond
    # a face, would miss the run's current with no word of it.
    group = _section_group(bench, current=True)
    plot = bench.side._charts.section(bench.context(), group)
    assert isinstance(plot, dict)
    current = next(s for s in plot["series"] if s["id"].endswith("current-0"))
    currents = bench.project.results.section_currents(bench.shown_run())
    factor = scenes.display_of("current_A", Look())[1]
    assert current["joined"] is False
    assert np.array_equal(np.asarray(current["x"]), currents.z_nm)
    assert np.allclose(
        np.asarray(current["y"]), np.asarray(currents.total_A) * factor, rtol=1e-12, atol=0.0
    )
    low, high = currents.span_nm
    assert all(low < z < high for z in current["x"])
    assert any("between the membrane's faces" in note for note in plot["notes"])
    record = held_record(bench.shown_run())
    assert record is not None
    departure = currents.departure(record.quantities)
    assert departure is not None and departure < 1e-6
    assert any(science(departure, 2) in note for note in plot["notes"])


def test_ver114_k_a_sets_line_plot_draws_a_series_per_run_each_the_librarys_cut(
    bench: Bench,
) -> None:
    # A set read as one run, or its runs' cuts swapped, overlays curves that are not theirs.
    point = bench.points()[0]
    answer = bench.side._writes.act(
        bench.context(), bench.root, f"analysis/data:run/{point}", "overlay"
    )
    assert isinstance(answer, dict)
    entry = str(answer["select"]).rpartition(":")[2]
    runs = bench.project.results.runs_of(entry)
    assert [r.resolve() for r in runs] == [
        bench.shown_run().resolve(),
        (bench.project.root / point).resolve(),
    ]
    made = bench.side._writes.act(bench.context(), bench.root, f"analysis/data:{entry}", "line")
    assert isinstance(made, dict)
    plot = bench.side._charts.line(bench.context(), str(made["select"]).rpartition("/")[2])
    assert isinstance(plot, dict)
    assert len(plot["series"]) == len(runs) == 2
    cut = next(c for c in bench.results().cuts if c.id == "axis")
    along, values = cut_samples(
        [bench.side._read.fields(bench.project, run) for run in runs], "potential", cut
    )
    factor = scenes.display_of("potential", Look())[1]
    for series, held in zip(plot["series"], values, strict=True):
        assert np.array_equal(np.asarray(series["x"]), along)
        y = np.asarray([np.nan if v is None else v for v in series["y"]], dtype=np.float64)
        assert np.allclose(y, held * factor, rtol=1e-12, atol=0.0, equal_nan=True)


MEASURED_CSV = "bias,current,err\n-60,-40,2\n-50,-30,3\n0,1,1\n50,35,2\n"


def _measured(bench: Bench) -> tuple[Path, str]:
    path = bench.project.root.parent / "measured.csv"
    path.write_text(MEASURED_CSV, encoding="utf-8")
    group = next(g for g in bench.results().plot_groups if isinstance(g, GlobalGroup))
    bench.side._writes.set(
        bench.context(),
        bench.root,
        f"analysis/groups:global/{group.id}",
        "analysis:group",
        field="measured.error_column",
        value="err",
    )
    return path, group.id


def test_ver114_k_a_measured_files_markers_are_its_values_in_display_units_with_error_bars(
    bench: Bench,
) -> None:
    # A file read in its own units, or its error bars left in pA beside values in nA, draws
    # markers at the wrong height, or bars of the wrong length.
    path, group = _measured(bench)
    bench.side._writes.dataset(bench.context(), bench.root, group, path=str(path))
    held = next(g for g in bench.results().plot_groups if g.id == group)
    assert isinstance(held, GlobalGroup)
    measured = bench.project.results.dataset(held.data[-1])
    plot = bench.side._charts.global_(bench.context(), group)
    assert isinstance(plot, dict)
    [series] = [s for s in plot["series"] if s["id"].startswith("dataset-")]
    factor = scenes.display_of("current_A", Look())[1]
    assert series["joined"] is False
    assert np.allclose(series["x"], measured.x * 1e3, rtol=1e-12, atol=0.0)
    assert np.allclose(series["y"], measured.y * factor, rtol=1e-12, atol=0.0)
    assert measured.error is not None
    assert np.allclose(series["errors"], measured.error * factor, rtol=1e-12, atol=0.0)
    assert math.isclose(series["y"][1], -30e-12 * factor, rel_tol=1e-12)


def test_ver114_k_a_measured_file_sent_from_this_computer_is_copied_byte_for_byte_and_drawn(
    bench: Bench,
) -> None:
    # A file sent and read by its name alone would be looked for on the workbench's computer.
    _, group = _measured(bench)
    sent = MEASURED_CSV.encode()
    bench.side._writes.set(
        bench.context(),
        bench.root,
        f"analysis/groups:global/{group}",
        "analysis:group",
        field="measured.file",
        file=Upload("measured-here.csv", len(sent), io.BytesIO(sent)),
    )
    [node] = [node for node in bench.results().data if node.kind == "dataset"]
    held = next(g for g in bench.results().plot_groups if g.id == group)
    assert isinstance(held, GlobalGroup) and held.data[-1] == node.id
    assert (bench.project.root / "inputs" / "measured-here.csv").read_bytes() == sent
    plot = bench.side._charts.global_(bench.context(), group)
    assert isinstance(plot, dict)
    assert [s["errors"] for s in plot["series"] if s["id"].startswith("dataset-")] != [None]


def test_ver114_k_a_global_plots_note_holds_the_librarys_residuals(bench: Bench) -> None:
    # A note computed on the screen's own sampling, or left in SI under a unit of nA, states
    # residuals the library does not hold.
    path, group = _measured(bench)
    bench.side._writes.dataset(bench.context(), bench.root, group, path=str(path))
    plot = bench.side._charts.global_(bench.context(), group)
    assert isinstance(plot, dict)
    [found] = bench.project.results.residuals(group)
    held = found.residuals
    assert held.count == 3 and held.left_out == 1 and held.chi_square is not None
    look = bench.context().look
    unit, factor = scenes.display_of("current_A", Look())
    [note] = [n for n in plot["notes"] if "RMSE" in n]
    for value in (held.rmse, held.mae, held.largest):
        assert look.text(value * factor, unit) in note
    assert f"χ² {look.text(held.chi_square, '')}" in note
    assert "3 points used, 1 outside the simulated range" in note


def test_ver114_k_a_groups_saved_data_is_the_librarys_export_and_its_figure_the_groups_look(
    bench: Bench, tmp_path: Path
) -> None:
    # A page's save drawn from the screen's own numbers, or a look set in the form the save
    # ignores, gives a file the library's export and the command line do not.
    data = bench.side._saving.export(bench.context(), "axial", "data")
    assert data.head["name"] == "axial.csv"
    expected = bench.project.results.export_data("axial", tmp_path / "axial.csv")
    assert np.asarray(data.arrays["file"]).tobytes() == expected.read_bytes()
    item = "analysis/groups:line/axial"
    for field, value in (("export.figure", "png"), ("export.width_mm", "175")):
        bench.side._writes.set(
            bench.context(), bench.root, item, "analysis:group", field=field, value=value
        )
    figure = bench.side._saving.export(bench.context(), "axial", "figure")
    assert figure.head["name"] == "axial.png"
    held = np.asarray(figure.arrays["file"]).tobytes()
    assert held[:8] == b"\x89PNG\r\n\x1a\n"
    width = int.from_bytes(held[16:20], "big")
    assert width == round(175 / 25.4 * 300)
    form = bench.side.pane(bench.context(), item, "analysis:group")
    assert isinstance(form, dict)
    [export] = [section for section in form["sections"] if section.get("title") == "Export"]
    assert [(action["command"], action["args"]) for action in export["actions"]] == [
        ("analysis:save", {"group": "axial", "kind": "figure"}),
        ("analysis:save", {"group": "axial", "kind": "data"}),
        ("analysis:copy-python", {"group": "axial"}),
        ("analysis:open-notebook", {"group": "axial"}),
    ]


def test_ver114_j_a_saved_map_and_its_script_follow_the_charge_colours_setting(
    bench: Bench, tmp_path: Path
) -> None:
    # A save that ignores the look gives a figure whose signs read opposite to the screen's.
    saved = {}
    for positive in ("blue", "red"):
        context = Context(project=bench.project, look=Look(positive=positive))  # type: ignore[arg-type]
        item = "analysis/groups:map/potential"
        bench.side._writes.set(
            context, bench.root, item, "analysis:group", field="export.figure", value="png"
        )
        figure = bench.side._saving.export(context, "potential", "figure")
        saved[positive] = np.asarray(figure.arrays["file"]).tobytes()
        expected = bench.project.results.export_figure(
            "potential",
            tmp_path / f"{positive}.png",
            positive=positive,  # type: ignore[arg-type]
        )
        assert saved[positive] == expected.read_bytes()
        script = bench.side._saving.python(context, "potential")
        assert isinstance(script, dict) and f"POSITIVE = '{positive}'" in script["script"]
    assert saved["blue"] != saved["red"]


def test_ver146_a_plot_group_does_not_open_the_notebook_of_runs_that_has_its_name(
    bench: Bench,
) -> None:
    # The group was made after the notebook, whose runs then opened in place of its figure.
    results = bench.project.results
    node = results.read().data[0]
    [run, *_] = results.runs_of(node.id)
    held = bench.project.root / "notebooks" / "axial.py"
    try:
        results.write_notebook("chosen", [run]).rename(held)
        before = held.read_bytes()
        with pytest.raises(InvalidValueError, match="a notebook of chosen runs"):
            bench.side.notebook(bench.context(), bench.root, "axial")
        assert held.read_bytes() == before
    finally:
        # The module's tests share the project.
        shutil.rmtree(held.parent)


def test_ver115_n_a_revolutions_group_gives_no_script_and_no_notebook(bench: Bench) -> None:
    # Its script would save a flat map of the run, not the 3D view in front.
    _turned(bench, "potential")
    context = bench.context()
    with pytest.raises(InvalidValueError, match="3D revolution"):
        bench.side._saving.python(context, "turned-map")
    with pytest.raises(InvalidValueError, match="3D revolution"):
        bench.side.notebook(context, bench.root, "turned-map")
    assert not (bench.project.root / "notebooks").exists()
    flat = bench.side._saving.python(context, "potential")
    assert isinstance(flat, dict) and flat["script"]


# -- a concentration under SI ----------------------------------------------------------------


def test_ver125_g_a_concentrations_floor_typed_under_si_is_held_as_typed(bench: Bench) -> None:
    # The floor is held in SI: 20 read by the natural factor would be held as 20 000.
    _compared(bench, "relative")
    results = bench.results()
    group = next(g for g in results.plot_groups if g.id == "tube-bias")
    assert isinstance(group, MapGroup)
    turned = group.model_copy(update={"quantity": "c_Na+_mol_m3", "view": "relative"})
    write_results(
        bench.project.root,
        results.model_copy(
            update={"plot_groups": [turned if g is group else g for g in results.plot_groups]}
        ),
    )
    for units, typed, unit in (("si", "20", "mol m\u207b\u00b3"), ("natural", "0.02", "M")):
        context = replace(bench.context(), look=Look(units=units))  # type: ignore[arg-type]
        item = "analysis/groups:map/tube-bias"
        bench.side._writes.set(
            context, bench.root, item, "analysis:group", field="relative_floor", value=typed
        )
        held = next(g for g in bench.results().plot_groups if g.id == "tube-bias")
        assert isinstance(held, MapGroup)
        assert held.relative_floor == pytest.approx(20.0, rel=1e-12)
        form = bench.side.pane(context, item, "analysis:group")
        (box,) = [f for s in form["sections"] for f in s["fields"] if f["id"] == "relative_floor"]
        assert (box["value"], box["unit"]) == (pytest.approx(float(typed), rel=1e-12), unit)


def test_ver125_g_an_analysis_maps_stale_range_gives_way_to_its_groups_own(bench: Bench) -> None:
    # 0 to 0.2 typed in M and drawn over mol m\u207b\u00b3 colours the whole map as its high end.
    results = bench.results()
    group = next(g for g in results.plot_groups if g.id == "potential")
    assert isinstance(group, MapGroup)
    turned = group.model_copy(update={"quantity": "c_Na+_mol_m3", "range": (0.0, 400.0)})
    write_results(
        bench.project.root,
        results.model_copy(
            update={"plot_groups": [turned if g is group else g for g in results.plot_groups]}
        ),
    )
    si = replace(bench.context(), look=Look(units="si"))

    def ends(unit: str) -> tuple[float, float]:
        typed = {"field.low": "0", "field.high": "0.2", "field.unit": unit}
        bar = bench.side.map(si, "potential", **typed).head["bars"]["field"]
        return bar["low"], bar["high"]

    assert ends("M") == (0.0, 400.0)
    # A range typed while the group drew a quantity with no unit is as stale.
    assert ends("") == (0.0, 400.0)
    assert ends("mol m\u207b\u00b3") == (0.0, 0.2)


def test_ver125_g_a_sweeps_line_names_its_concentration_in_the_unit_shown() -> None:
    line = "concentration_M=0.15, ph=7.4"
    rows = [{"assignments": {"electrolyte.concentration_M": 0.15, "charge.ph": 7.4}}]
    assert group_words(Look(), line, rows, {}) == "concentration 0.15\u202fM, pH 7.4"
    assert group_words(Look(units="si"), line, rows, {}) == (
        "concentration 150\u202fmol m\u207b\u00b3, pH 7.4"
    )


def test_ver125_g_a_swept_variable_reads_in_the_unit_its_sweeps_case_declares(
    bench: Bench, tmp_path: Path
) -> None:
    # By its name alone c0 has no unit, and salt_M, in mM, reads a thousand times off.
    plan = read_plan(bench.project.root / bench.sweep().sweep / PLAN_FILENAME)
    definitions = {
        "c0": {"value": 0.15, "unit": "molar"},
        "salt_M": {"value": 150.0, "unit": "millimolar"},
        "v": {"value": 0.05, "unit": "volt"},
    }
    variables: Any = {"definitions": definitions, "expressions": {}}
    write_plan(replace(plan, variables=variables), tmp_path)
    units = swept_units(tmp_path)
    assert units == {"variables.c0": "M", "variables.salt_M": "mM", "variables.v": "V"}
    assert swept_units(tmp_path / "none") == {}

    def drawn(look: Look, swept: str, other: str) -> tuple[str, tuple[float, ...], str]:
        rows = tuple(
            {
                "index": k,
                "status": "ok",
                "assignments": {f"variables.{swept}": x, f"variables.{other}": y},
                "quantities": {"current_A": 1e-9},
            }
            for k, (x, y) in enumerate([(100.0, 0.1), (200.0, 0.1), (100.0, 0.2), (200.0, 0.2)])
        )
        # The sweep's first path by name is the axis.
        chart, _ = global_chart((GlobalSweep("S", rows, (), units),), (), "current_A", look=look)
        # The values swept were typed, so the chart's table adds no zeros to them.
        assert chart.panels[0].x.exact
        return chart.panels[0].x.label, chart.series[0].x, chart.series[0].label

    molar = "mol m\u207b\u00b3"
    si = Look(units="si")
    assert drawn(Look(), "c0", "salt_M") == ("c0 (M)", (100.0, 200.0), "S, salt 0.1\u202fmM")
    assert drawn(si, "c0", "salt_M") == (f"c0 ({molar})", (1e5, 2e5), f"S, salt 0.1\u202f{molar}")
    assert drawn(Look(), "salt_M", "v") == ("salt (mM)", (100.0, 200.0), "S, v 100\u202fmV")
    assert drawn(si, "salt_M", "v") == (f"salt ({molar})", (100.0, 200.0), "S, v 100\u202fmV")


def test_ver125_g_one_variable_in_two_units_is_not_drawn_on_one_axis() -> None:
    # 0.1 M and 100 mM of two studies' c0 would stand a thousand apart on one axis.
    rows = tuple(
        {
            "index": k,
            "status": "ok",
            "assignments": {"variables.c0": x},
            "quantities": {"current_A": 1e-9},
        }
        for k, x in enumerate((1.0, 2.0))
    )
    sweeps = tuple(
        GlobalSweep(label, rows, (), {"variables.c0": unit})
        for label, unit in (("one", "M"), ("two", "mM"))
    )
    chart, _ = global_chart(sweeps, (), "current_A", look=Look())
    assert [each.label for each in chart.series] == ["one"]
    assert chart.notes == ("Not drawn against c0 (M): two.",)
    # Under SI both read in one unit, each by its own factor.
    chart, _ = global_chart(sweeps, (), "current_A", look=Look(units="si"))
    assert [each.x for each in chart.series] == [(1000.0, 2000.0), (1.0, 2.0)]


def test_ver125_g_a_typed_end_leaves_a_groups_logarithmic_scale(bench: Bench) -> None:
    # The page sends no scale the user did not choose: one end typed drew the map linear.
    results = bench.results()
    groups = [
        each.model_copy(update={"scale": "log"}) if each.id == "potential" else each
        for each in results.plot_groups
    ]
    write_results(bench.project.root, results.model_copy(update={"plot_groups": groups}))

    def scale(**typed: str) -> str:
        said = {"field.low": "1", "field.high": "20", "field.unit": "mV", **typed}
        bar = bench.side.map(bench.context(), "potential", **said).head["bars"]["field"]
        return str(bar["scale"])

    assert scale() == "log"
    assert scale(**{"field.scale": "linear"}) == "linear"


def test_ver125_h_a_floor_typed_with_a_unit_is_refused() -> None:
    # Read without its unit it would be divided by the factor of the unit shown.
    for look in (Look(), Look(units="si")):
        with pytest.raises(InvalidValueError, match="It is 20 mol/m"):
            _floor_of(look, "20 mol/m^3", "c_Na+_mol_m3")


# -- a deleted study's runs ----------------------------------------------------------------------


def _first(project: Project, study: str) -> str:
    return project.runs.kept_of(study).runs[0].relative_to(project.root).as_posix()


def test_ver126_g_the_tree_lists_a_deleted_studys_runs_under_it(
    bench: Bench, tmp_path: Path
) -> None:
    # They vanished from the tree with their study, though the disk and the store kept them.
    shutil.copytree(bench.project.root, tmp_path / "project")
    copy = Bench(Opened(Workbench("solved", project=Project.open(tmp_path / "project"))))
    side, frame = copy.side, FrameSide(copy.opened, stop=lambda: None)
    [study] = copy.project.items("study")

    def data() -> list[dict[str, Any]]:
        tree = side.tree(copy.context())
        assert isinstance(tree, dict)
        [branch] = [each for each in tree["branches"] if each["id"] == "data"]
        return list(branch["nodes"])

    def of(nodes: list[dict[str, Any]], title: str) -> dict[str, Any]:
        [found] = [node for node in nodes if node["label"] == title]
        return dict(found)

    before = of(data(), f"Study {study}")
    kept = copy.project.runs.kept_of(study)
    counted = len(kept.runs)
    answer = frame.delete_study(copy.context(), study, copy.root)
    assert answer == {"runs": counted, "sweeps": len(kept.sweeps)} and counted > 1
    after = of(data(), f"Study {study}, deleted")
    assert [node["label"] for node in after["nodes"]] == [n["label"] for n in before["nodes"]]
    # An entry that names one of the runs reads it still, and is no problem.
    side._writes.show(copy.context(), copy.root, run=_first(copy.project, study))
    assert copy.project.results.problems() == ()

    run = _first(copy.project, study)
    form = side.pane(copy.context(), f"analysis/data:run/{run}", "analysis:data")
    assert isinstance(form, dict)
    actions = [each for part in form["sections"] for each in part["actions"]]
    [opens] = [each for each in actions if each["id"] == "runs"]
    assert opens["held"] == f"The study {study} is deleted."
    with pytest.raises(InvalidValueError, match=f"^The study {study} is deleted"):
        side._writes.act(copy.context(), copy.root, f"analysis/data:run/{run}", "runs")

    usage = frame.store(copy.context())
    assert isinstance(usage, dict)
    assert (usage["deleted"], usage["deleted_runs"]) == (1, counted)
    context = copy.context()
    said = frame.clear_deleted(context, copy.root)
    assert isinstance(said, str) and said.startswith(f"deleted {counted} runs of deleted studies")
    assert set(TOPICS_OF["run"]) | {"frame:store", "frame:log", "frame:queue"} <= set(
        context.topics
    )
    assert not [node for node in data() if node["label"].endswith("deleted")]
    usage = frame.store(copy.context())
    assert isinstance(usage, dict)
    assert (usage["deleted"], usage["deleted_runs"], usage["deleted_size"]) == (0, 0, "0 B")
    assert ("frame", "clear-deleted") in UNRECORDED
