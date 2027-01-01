"""Study's Python side over the solved project, without a browser: writes, runs, plans, follows."""

from __future__ import annotations

import contextlib
import json
import os
import shutil
import threading
import time
from collections import Counter
from collections.abc import Callable, Iterable, Iterator
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from datetime import UTC, datetime
from io import BytesIO
from pathlib import Path
from types import SimpleNamespace
from typing import Any, cast

import pytest
import yaml

from nanopnp.api.project import Project
from nanopnp.api.project.runs import ProjectRuns, Staleness
from nanopnp.api.project.runs import read as project_runs
from nanopnp.api.results import (
    RunData,
    differences,
    manifest_differences,
    quantity_differences,
)
from nanopnp.api.solver import Failed, Rung, Stage, Started
from nanopnp.core import paths
from nanopnp.core.errors import (
    EXIT_CASE,
    EXIT_CONVERGENCE,
    EXIT_GATE,
    InvalidValueError,
    NanopnpError,
    Refusal,
)
from nanopnp.core.hashing import decode_floats
from nanopnp.core.plugins import WORKBENCH_PLUGINS
from nanopnp.core.quantities import recorded_name, unit_of
from nanopnp.core.stages import STAGE_WORDS, walk_order
from nanopnp.gui.run_model import RunModel
from nanopnp.gui.web import study as study_logic
from nanopnp.gui.web.analysis import row_name
from nanopnp.gui.web.blocked import blocked_by
from nanopnp.gui.web.fields import label_of, output_label, plain
from nanopnp.gui.web.library import what_it_is
from nanopnp.gui.web.numbers import typeset
from nanopnp.gui.web.physics import PhysicsModel
from nanopnp.gui.web.queue import Entry, Queue
from nanopnp.gui.web.runs import (
    RUNG_COLUMNS,
    convergence_chart,
    rung_rows,
    sweep_file,
    sweep_label,
    write_sweep,
)
from nanopnp.gui.web.study import (
    NOT_KNOWN,
    NOTHING_NEW,
    AxisRow,
    Listed,
    QueuePlaces,
    StudyModel,
    SweepRows,
    case_rows,
    listed_runs,
    listed_sweeps,
    queue_places,
    record_quantities,
    text_of,
    written_axes,
)
from nanopnp.gui.web.study import model as study_model
from nanopnp.gui.web.study import plans as study_plans
from nanopnp.gui.web.study import runs as study_runs
from nanopnp.gui.web.turn import TURN, Turn
from nanopnp.gui.web.when import written_at
from nanopnp.gui.workbench import outdated
from nanopnp.gui.workbench.app import register_own
from nanopnp.gui.workbench.follow import TOPICS_OF
from nanopnp.gui.workbench.forms import FormField, FormSection, ServedForm
from nanopnp.gui.workbench.frame import FrameSide
from nanopnp.gui.workbench.interface import Context, Look, Upload
from nanopnp.gui.workbench.opened import Opened
from nanopnp.gui.workbench.outdated import STALE_TOPIC
from nanopnp.gui.workbench.states import SHARED, Workbench, boot
from nanopnp.gui.workbench.suites.analysis import AnalysisSide, _Run, _told_apart
from nanopnp.gui.workbench.suites.served import Exposing
from nanopnp.gui.workbench.suites.study import (
    NEW_NAME,
    NEW_UNIT,
    NEW_VALUE,
    NOT_CHECKED,
    PLAN_TOPIC,
    POLL_S,
    RUN_TOPIC,
    StudySide,
    run_state,
    study_label,
)
from nanopnp.gui.workbench.suites.study import read as study_read
from nanopnp.gui.workbench.suites.study.words import _field, _typed
from nanopnp.io.case_paths import case_fields, value_at
from nanopnp.io.manifest import MANIFEST_FILENAME
from nanopnp.io.project import PROJECT_FILENAME, SWEEPS_FOLDER
from nanopnp.io.runs import RUN_RECORD_FILENAME, read_record, record_stamp, write_record
from nanopnp.io.stamps import Pauses, Stamped
from nanopnp.physics.registry import TERMS_PATH, declaration
from nanopnp.pipeline.checks import options_at
from nanopnp.sweep import cluster
from nanopnp.sweep.document import Axis, load_sweep
from nanopnp.sweep.estimate import StageTimes, estimate, words
from nanopnp.sweep.forecast import forecast
from nanopnp.sweep.plan import PLAN_FILENAME, SweepPlan, build_plan, read_plan, write_plan
from nanopnp.sweep.run import MEMBERS_DIRNAME, MemberResult
from tests import TESTS
from tests.gui.gui_heard import Call, formed, redrawn
from tests.gui.gui_server import fixture_project, until
from tests.tier1.pipeline.test_extensions import _added, _declared, isolated  # noqa: F401

BIAS = "boundary_conditions.bias_V"
LATER = 10.0 * POLL_S
"""A moment on :func:`time.monotonic`'s scale after which every call the side delayed is due."""


class Bench:
    def __init__(self, opened: Opened) -> None:
        self.opened = opened
        self.side = StudySide(opened)
        project = opened.project
        assert project is not None
        self.project: Project = project
        self.name = project.items("study")[0]
        self.item = f"study/{self.name}"
        self.root = str(project.root)

    def context(self) -> Context:
        return Context(project=self.project)

    def pane(self, tool: str) -> dict[str, Any]:
        form = self.side.pane(self.context(), self.item, f"study:{tool}")
        assert isinstance(form, dict)
        return form

    def set(self, tool: str, **values: Any) -> object:  # noqa: ANN401 - a form's value
        return self.side.set(self.context(), self.root, self.item, f"study:{tool}", **values)

    def body(self) -> dict[str, Any]:
        loaded = yaml.safe_load(self.project.path("study", self.name).read_text(encoding="utf-8"))
        assert isinstance(loaded, dict)
        return loaded

    def model(self) -> StudyModel:
        return StudyModel(self.project, self.name, self.opened.bench.queue)

    def entry(
        self,
        status: str = "waiting",
        *,
        counted: bool = True,
        sweep: str = "",
        index: int | None = None,
    ) -> Entry:
        queue = self.opened.bench.queue
        entry = queue.add(f"{self.name} run", run=RunModel())
        entry.study = self.name
        entry.point = index is not None
        entry.counted = counted and index is None
        entry.sweep, entry.index = sweep, index
        if status != "waiting":
            queue.set(entry, status)  # type: ignore[arg-type]
        return entry

    def runs(self) -> dict[str, dict[str, Any]]:
        """Return the rows of *Runs* by their keys, each with what the table says of it."""
        table = self.side._shown.runs(self.context(), self.item)
        assert isinstance(table, dict)
        parts = ("rows", "values", "tips", "outdated", "levels", "opens")
        rows = {
            key: {part: table[part][index] for part in parts}
            for index, key in enumerate(table["keys"])
        }
        return rows | {"picked": table["picked"]}

    def fold(self, sweep: str, *, open: bool) -> None:
        self.side._writes.fold(self.context(), self.root, self.name, f"sweep:{sweep}", open)

    def due(self) -> tuple[str, ...]:
        return self.opened.run_due(now=_far())

    def queue_labels(self) -> dict[int, str]:
        sent = FrameSide(self.opened, lambda: None).queue(self.context())
        assert isinstance(sent, dict)
        return {each["number"]: each["label"] for each in sent["entries"]}


def _iso(at: float) -> str:
    return datetime.fromtimestamp(at).astimezone().isoformat(timespec="seconds")


def _far() -> float:
    return time.monotonic() + LATER


@pytest.fixture(autouse=True)
def _waits_for_the_plan(monkeypatch: pytest.MonkeyPatch) -> None:
    # A read answers without a sweep's plan where it is slow: a test of that sets its own wait.
    monkeypatch.setattr(study_plans, "WAIT_S", 60.0)


@pytest.fixture(scope="module")
def booted(tmp_path_factory: pytest.TempPathFactory) -> Opened:
    return Opened(boot("solved", tmp_path_factory.mktemp("study-side")))


@pytest.fixture
def bench(booted: Opened) -> Iterator[Bench]:
    held = Bench(booted)
    files = [held.project.path("study", held.name), sweep_file(held.project, held.name)]
    # By their bytes: text written on Windows ends its lines with CRLF, which moves a plan's hash.
    kept = [path.read_bytes() if path.is_file() else None for path in files]
    queue = booted.bench.queue
    entries = list(queue.entries)
    yield held
    for path, before in zip(files, kept, strict=True):
        if before is None:
            path.unlink(missing_ok=True)
        else:
            path.write_bytes(before)
    queue.entries[:] = entries
    held.side.kept.clear()
    booted.run_due(now=_far())
    study_logic.forget(held.model())


def _fields(form: dict[str, Any]) -> dict[str, dict[str, Any]]:
    found: dict[str, dict[str, Any]] = {}
    for section in form["sections"]:
        found |= {field["id"]: field for field in section["fields"]}
        for table in section["tables"]:
            for row in table["rows"]:
                found |= {field["id"]: field for field in row["fields"]}
    return found


def _rows(form: dict[str, Any], table: str) -> dict[str, dict[str, Any]]:
    [found] = [each for s in form["sections"] for each in s["tables"] if each["id"] == table]
    return {row["id"]: row for row in found["rows"]}


def test_study_side_a_value_typed_is_the_studys_override_and_its_reset_removes_it(
    bench: Bench,
) -> None:
    before = bench.body()
    assert BIAS not in str(before)
    bench.set("setup", field=BIAS, value=0.1)
    assert bench.body()["boundary_conditions"]["bias_V"] == 0.1
    field = _fields(bench.pane("setup"))[BIAS]
    assert field["value"] == 0.1
    assert field["changed"] == "override"
    assert field["resets"] is True
    bench.set("setup", field=BIAS, reset=True)
    assert bench.body() == before
    assert _fields(bench.pane("setup"))[BIAS]["value"] == 0.05


def test_study_side_an_output_switched_on_and_a_chosen_solver_stand_in_the_studys_file(
    bench: Bench,
) -> None:
    outputs = _fields(bench.pane("setup"))["outputs"]
    assert outputs["value"] == ["current"]
    assert [each["value"] for each in outputs["choices"]] == list(options_at("outputs") or ())
    bench.set("setup", field="outputs", value=["mesh_error", "current"])
    assert bench.body()["outputs"] == ["current", "mesh_error"]
    bench.set("setup", field="outputs", value=["mesh_error"])
    assert bench.body()["outputs"] == ["mesh_error"]
    bench.set("setup", field="more", value="numerics.linear.solver")
    chosen = _fields(bench.pane("setup"))["more-value"]
    assert chosen["kind"] == "choice"
    assert [each["value"] for each in chosen["choices"]] == ["superlu", "umfpack"]
    bench.set("setup", field="more-value", value="superlu")
    assert bench.body()["numerics"]["linear"]["solver"] == "superlu"


def test_ver127_a_studys_list_of_terms_is_typed_and_written_as_a_list(bench: Bench) -> None:
    # Offered as a choice of one term, every value of it is refused.
    terms = [term.name for term in declaration("epnp-ns").terms if term.name != "Advection"]
    bench.set("setup", field="physics.model", value="epnp-ns")
    for typed in (json.dumps(terms, ensure_ascii=False), ", ".join(terms)):
        bench.set("setup", field="more", value="physics.terms")
        assert _fields(bench.pane("setup"))["more-value"]["kind"] == "text"
        bench.set("setup", field="more-value", value=typed)
        assert bench.body()["physics"]["terms"] == terms
        shown = _fields(bench.pane("setup"))["physics.terms"]
        assert (shown["kind"], shown["value"]) == ("text", ", ".join(terms))
        bench.set("setup", field="physics.terms", reset=True)


def test_study_side_a_variable_keeps_its_unit_in_the_studys_file(bench: Bench) -> None:
    # A variable written without its unit is dimensionless, and refused at a field with one.
    bench.set("setup", field=NEW_NAME, value="gap")
    bench.set("setup", field=NEW_VALUE, value="12")
    bench.set("setup", field=NEW_UNIT, value="angstrom")
    bench.set("setup", action="add-variable")
    assert bench.body()["variables"] == {"gap": {"value": 12.0, "unit": "angstrom"}}
    assert _rows(bench.pane("setup"), "variables")["variables.gap"]["lines"] == ["12 \u00c5"]


def test_study_side_a_variables_unknown_unit_is_refused_and_held_nowhere(bench: Bench) -> None:
    # Held in its box, the unit would refuse the variable only once it is added.
    unknown = "furlongs_per_fortnight_squared"
    before = bench.project.path("study", bench.name).read_bytes()
    with pytest.raises(InvalidValueError, match=unknown):
        bench.set("setup", field=NEW_UNIT, value=unknown)
    assert _fields(bench.pane("setup"))[NEW_UNIT]["value"] is None
    assert bench.project.path("study", bench.name).read_bytes() == before


def test_study_side_overview_names_the_models_and_each_physics_value_with_who_sets_it(
    bench: Bench,
) -> None:
    form = bench.pane("overview")
    models = _rows(form, "models")
    study_models = bench.body()["models"]
    assert {kind: row["lines"] for kind, row in models.items()} == {
        kind: [Path(str(path)).stem] for kind, path in study_models.items()
    }
    rows = study_logic.physics_rows(bench.model())
    assert rows
    shown = _rows(form, "physics")
    assert list(shown) == [path for path, *_ in rows]
    look = bench.context().look
    for path, label, value, owner in rows:
        if isinstance(value, int | float) and not isinstance(value, bool):
            unit = unit_of(path.rpartition(".")[2])
            text = look.text(float(value), "" if unit is None else unit.pint, exact=True)
        else:
            text = text_of(value)
        assert shown[path]["label"] == label.partition(",")[0]
        assert shown[path]["lines"] == [f"{text}, set by {owner}"]
    assert shown[BIAS]["lines"][0].startswith("50\N{NARROW NO-BREAK SPACE}mV")


def test_study_side_a_models_row_leads_to_that_model_and_its_first_tool(bench: Bench) -> None:
    stems = {kind: Path(str(path)).stem for kind, path in bench.body()["models"].items()}
    assert stems
    for kind, name in stems.items():
        answer = bench.set("overview", action=f"open:{kind}")
        assert answer == {"select": f"{kind}/{name}", "tool": study_logic.first_tool(kind)}, kind
    assert study_logic.first_tool("physics") == "physics:equations"


def test_study_side_case_lists_the_values_set_and_with_the_whole_case_every_value(
    bench: Bench,
) -> None:
    # A default listed among the values set reads as a value a file holds.
    model = bench.model()
    case = model.case()
    assert case is not None

    def listed() -> list[tuple[str, str | None]]:
        table = bench.side._shown.case(bench.context(), bench.item)
        assert isinstance(table, dict)
        return [(cells[0], top) for cells, top in zip(table["rows"], table["groups"], strict=True)]

    heads = {}
    for whole in (False, True):
        bench.set("overview", field="whole", value=whole)
        paths = [path for path, _, _ in case_rows(model, case, whole=whole)]
        assert listed() == [
            (path, path.partition(".")[0] if "." in path else None) for path in paths
        ]
        heads[whole] = paths
    assert set(heads[False]) < set(heads[True])


def test_study_side_setup_lists_each_value_once_under_its_label_and_says_where_no_limit_is_set(
    bench: Bench,
) -> None:
    rows = _rows(bench.pane("setup"), "values")
    values = bench.project.studies.values(bench.name)
    assert list(rows) == [value.path for value in values]
    unbounded = [value.path for value in values if value.low is None and value.high is None]
    assert unbounded
    for value in values:
        row = rows[value.path]
        assert row["label"] == study_label(value.path)
        assert row["lines"][0].startswith(value.name)
        assert [field["id"] for field in row["fields"]] == [value.path]
        assert ("No limit set." in row["lines"][0]) == (value.path in unbounded)


def test_study_side_the_map_of_one_study_is_its_column_with_a_part_a_solve_and_an_output(
    bench: Bench,
) -> None:
    bench.set("setup", field="outputs", value=["current", "mesh_error"])
    found = bench.side._shown.map(bench.context(), bench.name)
    assert isinstance(found, dict)
    stages = ("molecular", "continuum", "charge", "physics", "setup", "runs", "results")
    assert [cell["id"] for cell in found["cells"]] == [f"{stage}@{bench.name}" for stage in stages]
    [setup] = [cell for cell in found["cells"] if cell["stage"] == "setup"]
    outputs = [output_label(word) for word in ("current", "mesh_error")]
    assert [tool["title"] for tool in setup["tools"]] == ["Study setup", "Sweep", "Solve", *outputs]


def test_study_side_points_holds_a_row_a_planned_point_with_its_values_wave_and_state(
    bench: Bench,
) -> None:
    source = sweep_file(bench.project, bench.name)
    plan = build_plan(load_sweep(source), source=source, check_meshes=False)
    table = bench.side._shown.points(bench.context(), bench.item)
    assert isinstance(table, dict)
    wave, start, state = (table["columns"].index(name) for name in ("Wave", "Start", "State"))
    assert len(table["rows"]) == len(plan.points) == 2
    for point, cells in zip(plan.points, table["rows"], strict=True):
        text = [cell["text"] if isinstance(cell, dict) else cell for cell in cells]
        values = [text_of(value) for value in point.assignments.values()]
        assert text[1 : 1 + len(values)] == values
        assert text[wave] == str(point.wave + 1)
        parent = point.parent
        assert text[start] == ("from scratch" if parent is None else f"from point {parent + 1}")
        assert text[state]


def test_study_side_an_axis_removed_holds_run_sweep_with_its_reason(bench: Bench) -> None:
    # The last axis takes the sweep's file with it, and a sweep of none would run nothing.
    source = sweep_file(bench.project, bench.name)
    assert len(load_sweep(source).axes) == 1
    assert _actions(bench.pane("sweep"))["sweep"]["held"] is None
    bench.set("sweep", action="remove-axis:0")
    assert not source.is_file()
    assert _actions(bench.pane("sweep"))["sweep"]["held"] == "Add an axis to sweep."


def test_study_side_a_runs_numbers_rungs_and_samples_are_its_records_and_a_picked_points_its_own(
    bench: Bench,
) -> None:
    # Rungs or samples left on the newest run show another solve as the picked one's.
    model = bench.model()
    (record,) = model.records()
    look = bench.context().look
    columns = {"bias_V": 2, "current_A": 3, "conductance_S": 4}
    written = {
        columns[name]: look.text(value, pint)
        for name, value, pint in record_quantities(record)
        if name in columns
    }
    cells = bench.runs()[f"record:{record.name}"]["rows"]
    assert {column: cells[column] for column in columns.values()} == written

    def shown() -> tuple[list[list[str]], int]:
        rungs = bench.side._shown.rungs(bench.context(), bench.item)
        plot = bench.side._shown.convergence(bench.context(), bench.item)
        assert isinstance(rungs, dict) and isinstance(plot, dict)
        return rungs["rows"], len(plot["table"]["rows"])

    def recorded(run: Path) -> tuple[list[list[str]], int]:
        found = study_logic.replayed(model, run)
        assert found is not None
        fields = [column["field"] for column in RUNG_COLUMNS if column["field"] != "note"]
        chart = convergence_chart(found)
        shared = all(each.x == chart.series[0].x for each in chart.series)
        samples = [len(each.x) for each in chart.series]
        lines = [[line[name] for name in fields] for line in rung_rows(found)]
        return lines, samples[0] if shared else sum(samples)

    assert shown() == recorded(record)
    sweep = _on_disk(bench)
    point = bench.project.runs.sweep_points(bench.project.root / SWEEPS_FOLDER / sweep)[0]
    assert point.run is not None
    bench.side._writes.pick(bench.context(), bench.root, bench.name, f"point:{sweep}:{point.index}")
    assert shown() == recorded(point.run) != recorded(record)


def test_study_side_lists_each_run_once_an_ended_entry_as_its_record(bench: Bench) -> None:
    model = bench.model()
    queue = bench.opened.bench.queue
    records = model.records()
    assert len(records) == 1
    waiting = bench.entry()
    rows = listed_runs(model, queue)
    assert [row.key for row in rows] == [
        f"entry:{waiting.number}",
        f"record:{records[0].name}",
    ]
    written = (records[0] / RUN_RECORD_FILENAME).stat().st_mtime
    assert [row.name for row in rows] == [
        f"Run 2, {_iso(waiting.queued)}",
        f"Run 1, {_iso(written)}",
    ]
    assert bench.queue_labels()[waiting.number] == f"{bench.name} run 2"
    table = bench.side._shown.runs(bench.context(), bench.item)
    assert isinstance(table, dict)
    assert table["columns"] == ["Run", "State", "Bias", "Current", "Conductance"]
    keys = [row.key for row in rows]
    assert table["keys"][:2] == keys and not {"entry", "record"} & {
        key.partition(":")[0] for key in table["keys"][2:]
    }
    assert [cells[0] for cells in table["rows"][:2]] == [row.name for row in rows]
    assert table["tips"][:2] == [None, f"Identifier {records[0].name[:12]}"]
    # An ended entry whose run wrote the record is that record's row alone.
    assert waiting.run is not None
    waiting.run.directory = records[0]
    queue.set(waiting, "done")
    assert [row.key for row in listed_runs(model, queue)] == [f"record:{records[0].name}"]
    states = bench.side.states(bench.context(), bench.item)
    assert isinstance(states, dict)
    assert states["study:runs"] == {"state": "built", "word": "solved"}
    bench.side._writes.pick(bench.context(), bench.root, bench.name, f"entry:{waiting.number}")
    picked = bench.side._read.picked(model)
    assert picked is not None
    assert picked.key == f"record:{records[0].name}"


def test_ver142_a_a_runs_time_is_one_text_in_study_and_in_analysis(bench: Bench) -> None:
    at = 1_798_466_650
    [record] = bench.model().records()
    file = record / RUN_RECORD_FILENAME
    stamp = file.stat()
    os.utime(file, (at, at))
    try:
        [run] = [row for row in listed_runs(bench.model(), bench.opened.bench.queue) if row.record]
        analysis = AnalysisSide(bench.opened)
        analysis._writes.show(bench.context(), bench.root, run=str(record))
        form = analysis.pane(bench.context(), "analysis/data:shown", "analysis:data")
        assert isinstance(form, dict)
        [written] = [
            row["lines"]
            for section in form["sections"]
            for table in section.get("tables", [])
            for row in table["rows"]
            if row["label"] == "Written"
        ]
        tied = [_Run(record, "s", "s, +50 mV"), _Run(Path("/nowhere"), "s", "s, +50 mV")]
        _told_apart(tied)
    finally:
        os.utime(file, ns=(stamp.st_atime_ns, stamp.st_mtime_ns))
    assert run.name == f"Run 1, {_iso(at)}"
    assert written == [_iso(at)]
    assert tied[0].label == f"s, +50 mV, {_iso(at)}"


def test_ver142_a_a_sweep_is_named_by_its_time_in_the_same_form(bench: Bench) -> None:
    [sweep] = listed_sweeps(bench.model(), bench.opened.bench.queue)
    assert sweep.named({}).endswith(f", {_iso(sweep.at)}")


@pytest.mark.skipif(not hasattr(time, "tzset"), reason="this system sets no zone of a process")
def test_ver142_a_a_time_carries_the_offset_in_force_on_each_side_of_summer_time(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("TZ", "Europe/Brussels")
    time.tzset()
    try:
        assert written_at(1_768_485_845.9) == "2026-01-15T15:04:05+01:00"
        assert written_at(1_784_120_645.0) == "2026-07-15T15:04:05+02:00"
        summer = datetime(2026, 7, 15, 13, 4, 5, tzinfo=UTC)
        assert written_at(summer) == "2026-07-15T15:04:05+02:00"
    finally:
        monkeypatch.undo()
        time.tzset()


def _ends_after(
    monkeypatch: pytest.MonkeyPatch, owner: object, name: str, end: Callable[[], None]
) -> None:
    # The queue's thread ends the run at one place of a read: once ``name`` has answered.
    real = getattr(owner, name)

    def answered(*args: Any, **given: Any) -> object:  # noqa: ANN401 - any call's own
        found = real(*args, **given)
        end()
        return found

    monkeypatch.setattr(owner, name, answered)


def test_study_side_a_run_that_ends_while_runs_is_read_is_not_said_to_have_no_record(
    bench: Bench, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    # The records were listed before the run wrote its own and its state read after it ended, so
    # that Runs said "no record" of a run that was solved.
    model, queue = bench.model(), bench.opened.bench.queue
    (record,) = model.records()
    kept = record.rename(tmp_path / record.name)
    entry = bench.entry("running")

    def end() -> None:
        if not entry.ended:
            kept.rename(record)
            assert entry.run is not None
            entry.run.directory = record
            queue.set(entry, "done")

    try:
        with monkeypatch.context() as patched:
            _ends_after(patched, ProjectRuns, "of", end)
            (row,) = listed_runs(model, queue)
        assert entry.ended
        assert (row.key, row.number) == (f"entry:{entry.number}", entry.number)
        assert run_state(row) == ("building", "running")
        (row,) = listed_runs(model, queue)
        assert (row.key, run_state(row)) == (f"record:{record.name}", ("built", "solved"))
    finally:
        end()


def test_study_side_the_count_of_runs_never_lacks_the_newest_that_it_says_is_solved(
    bench: Bench, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    # The records were counted before the run ended and the newest run named after it.
    (record,) = bench.model().records()
    kept = record.rename(tmp_path / record.name)
    entry = bench.entry("running")

    def end() -> None:
        if not entry.ended:
            kept.rename(record)
            assert entry.run is not None
            entry.run.directory = record
            bench.opened.bench.queue.set(entry, "done")

    def said() -> str:
        return str(_notes(bench.pane("overview"))["runs"]["lines"][0])

    try:
        with monkeypatch.context() as patched:
            _ends_after(patched, StudyModel, "records", end)
            assert said() == "0 runs recorded, none solved. The newest: running."
        assert entry.ended
        assert said().startswith("1 run recorded, 1 solved. The newest: solved")
    finally:
        end()


def test_study_side_a_point_that_ends_while_its_sweep_is_read_is_not_said_to_be_not_run(
    bench: Bench, swept: tuple[str, SweepPlan], monkeypatch: pytest.MonkeyPatch
) -> None:
    # The sweep's folder was read before the point wrote its file and its entry after it ended.
    sweep, plan = swept
    queue = bench.opened.bench.queue
    entry = bench.entry("running", sweep=sweep, index=0)

    def end() -> None:
        if not entry.ended:
            _member(bench, sweep, plan, 0, "ok", quantities={"bias_V": -0.1, "current_A": -2e-9})
            queue.set(entry, "done")

    def word() -> str:
        found = next(s for s in listed_sweeps(bench.model(), queue) if s.folder == sweep)
        return found.points[0].word

    with monkeypatch.context() as patched:
        # A point is labelled between the read of its file and that of its entry.
        _ends_after(patched, study_runs, "sweep_label", end)
        assert word() == "running"
    assert entry.ended
    assert word() == "solved"


def test_study_side_a_run_that_ends_as_it_is_followed_is_looked_at_once_more(
    bench: Bench, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The last look took the run's state before it ended and stopped after it, naming no change.
    queue = bench.opened.bench.queue
    entry = bench.entry("running")
    bench.side._acts.follow(bench.model())
    with monkeypatch.context() as patched:
        _ends_after(patched, bench.side._acts, "_signature", lambda: queue.set(entry, "failed"))
        assert RUN_TOPIC not in bench.due()
    assert RUN_TOPIC in bench.due()
    assert RUN_TOPIC not in bench.due()


def test_study_side_cancel_ends_the_queues_own_entry(bench: Bench) -> None:
    # A row of Runs holds a copy of the entry: a copy dropped would leave the run waiting.
    queue = bench.opened.bench.queue
    entry = bench.entry()
    bench.side._writes.pick(bench.context(), bench.root, bench.name, f"entry:{entry.number}")
    bench.set("runs", action="cancel")
    assert entry.word == "stopped"
    copied = queue.snapshot()[-1]
    for move in (lambda: queue.drop(copied), lambda: queue.set(copied, "done")):
        with pytest.raises(InvalidValueError, match="is a copy"):
            move()


def test_study_side_lists_two_runs_of_an_unchanged_study_as_the_last_ones_record(
    bench: Bench,
) -> None:
    # The older run took the shared record, and the newest read as one that wrote none.
    model = bench.model()
    queue = bench.opened.bench.queue
    record = model.records()[0]
    runs = [bench.entry(), bench.entry()]
    for entry in runs:
        assert entry.run is not None
        entry.run.directory = record
        queue.set(entry, "done")
    (row,) = listed_runs(model, queue)
    assert (row.key, row.number) == (f"record:{record.name}", runs[-1].number)
    states = bench.side.states(bench.context(), bench.item)
    assert isinstance(states, dict)
    assert states["study:runs"] == {"state": "built", "word": "solved"}
    # The first run's line in the queue still leads to its record, beside a newer run of another.
    newer = bench.entry()
    bench.side._read.held(model).picked = f"entry:{runs[0].number}"
    picked = bench.side._read.picked(model)
    assert picked is not None and picked.record == record
    places = queue_places(bench.project, queue)
    assert [places[entry.number] for entry in (*runs, newer)] == [1, 1, 2]


def test_study_side_an_edited_axis_keeps_every_figure_of_the_values_it_held(bench: Bench) -> None:
    # Another value is another point, whose earlier solve is not read again.
    bench.set("sweep", field="axis:0", value="0.12345678, 0.05")
    shown = _fields(bench.pane("sweep"))["axis:0"]["value"]
    bench.set("sweep", field="axis:0", value=f"{shown}, 0.2")
    (axis,) = load_sweep(sweep_file(bench.project, bench.name)).axes
    assert [step[BIAS] for step in axis.points()] == [0.12345678, 0.05, 0.2]


def test_study_side_an_edited_sweep_keeps_its_name_and_workers_and_none_unread_is_replaced(
    bench: Bench,
) -> None:
    location = sweep_file(bench.project, bench.name)
    held = yaml.safe_load(location.read_text(encoding="utf-8"))
    location.write_text(yaml.safe_dump({**held, "name": "mine", "workers": 3}), encoding="utf-8")
    bench.set("sweep", field="axis:0", value="0.1, 0.05")
    edited = load_sweep(location)
    assert (edited.name, edited.workers) == ("mine", 3)
    # Its results are the study's, by the file it varies and not by its name.
    plan = build_plan(edited, source=location, check_meshes=False)
    folder = bench.project.session().store.sweep_directory(plan.name, plan.hash)
    write_plan(plan, folder)
    listed = bench.project.runs.sweeps(bench.name)
    shutil.rmtree(folder)
    assert folder in listed
    # One over another case is not turned to the study unsaid.
    other = location.read_text(encoding="utf-8").replace("../studies/", "../cases/")
    location.write_text(other, encoding="utf-8")
    with pytest.raises(InvalidValueError, match="not the study"):
        bench.set("sweep", field="axis:0", value="0.1")
    assert location.read_text(encoding="utf-8") == other
    location.write_text(other.replace("../cases/", "../studies/"), encoding="utf-8")
    torn = "# measured on Monday\n" + location.read_text(encoding="utf-8") + "  oops: [\n"
    location.write_text(torn, encoding="utf-8")
    with pytest.raises(InvalidValueError, match="not valid YAML"):
        bench.set("sweep", field="sweep-add", value="electrolyte.concentration_M")
    assert location.read_text(encoding="utf-8") == torn


@pytest.mark.parametrize("mode", ["every", "stepped"])
def test_study_side_an_axis_of_models_names_their_files_in_either_mode(
    bench: Bench, mode: str
) -> None:
    sweep_file(bench.project, bench.name).unlink()
    bench.set("sweep", field="sweep-mode", value=mode)
    bench.set("sweep", field="sweep-add", value="models.physics")
    bench.set("sweep", field="axis:0", value=bench.project.items("physics")[0])
    assert study_logic.planned(bench.model()).refusal is None


def _axis_of(bench: Bench) -> dict[str, Any]:
    # The one axis of the study's sweep, as its file writes it.
    text = sweep_file(bench.project, bench.name).read_text(encoding="utf-8")
    (axis,) = yaml.safe_load(text)["axes"]
    assert isinstance(axis, dict)
    return axis


def _axis_lines(bench: Bench) -> list[str]:
    tables = (table for section in bench.pane("sweep")["sections"] for table in section["tables"])
    (row,) = next(table["rows"] for table in tables if table["id"] == "axes")
    return list(row["lines"])


def _crossed(bench: Bench, values: str = "-0.15, 0.15", path: str = BIAS) -> None:
    # A sweep of one axis over ``path``, its rows crossed.
    sweep_file(bench.project, bench.name).unlink(missing_ok=True)
    bench.set("sweep", field="sweep-mode", value="every")
    bench.set("sweep", field="sweep-add", value=path)
    bench.set("sweep", field="axis:0", value=values)


def _refused(bench: Bench, match: str, **values: Any) -> None:  # noqa: ANN401 - a form's value
    location = sweep_file(bench.project, bench.name)
    before = location.read_bytes()
    with pytest.raises(InvalidValueError, match=match):
        bench.set("sweep", **values)
    assert location.read_bytes() == before


def test_ver123_j_a_recipe_stands_in_the_file_and_its_row_lists_the_librarys_values(
    bench: Bench,
) -> None:
    _crossed(bench)
    bench.set("sweep", field="axis-form:0", value="linear")
    assert _axis_of(bench)["generate"] == {
        "kind": "linear",
        "start": -0.15,
        "stop": 0.15,
        "count": 2,
    }
    bench.set("sweep", field="axis-start:0", value="-100 mV")
    bench.set("sweep", field="axis-stop:0", value=0.2)
    bench.set("sweep", field="axis-count:0", value=4)
    assert _axis_of(bench) == {
        "name": "bias_V",
        "path": BIAS,
        "generate": {"kind": "linear", "start": -0.1, "stop": 0.2, "count": 4},
    }
    (axis,) = load_sweep(sweep_file(bench.project, bench.name)).axes
    values = [point[BIAS] for point in axis.points()]
    assert values == [-0.1, 0.0, 0.1, 0.2]
    assert _axis_lines(bench) == [f"Values: {study_logic.text_of(values)} V"]
    bench.set("sweep", field="axis-form:0", value="symmetric")
    assert _axis_of(bench)["generate"] == {
        "kind": "symmetric",
        "max": 0.2,
        "count": 2,
        "zero": True,
    }
    bench.set("sweep", field="axis-form:0", value="typed")
    assert _axis_of(bench)["values"] == [-0.2, -0.1, 0.0, 0.1, 0.2]
    # One value starts the steps around it, for a row just added.
    _crossed(bench, "0.1")
    bench.set("sweep", field="axis-form:0", value="log")
    recipe = _axis_of(bench)["generate"]
    assert (recipe["start"], recipe["stop"], recipe["count"]) == (0.05, 0.15, 2)


@pytest.mark.parametrize(
    ("mode", "columns", "fields", "section"),
    [
        (
            "every",
            ["Axis", "Steps"],
            {
                "axis-form:0": ("Steps of bias", "choice", "typed"),
                "axis:0": ("Values", "text", "-0.05, 0.05"),
                "axis-origin:0": ("Origin", "choice", "-0.05"),
            },
            None,
        ),
        (
            "stepped",
            [],
            {"axis:0": ("Values of bias", "text", "-0.05, 0.05")},
            "Points from a CSV",
        ),
        (
            "sampled",
            ["Axis", "Scale"],
            {
                "range-scale:0": ("Scale", "choice", "linear"),
                "range-min:0": ("Minimum", "number", -0.05),
                "range-max:0": ("Maximum", "number", 0.05),
            },
            "Sample",
        ),
    ],
)
def test_ver123_m_each_way_of_combining_rows_is_written_in_its_form_and_gives_its_fields(
    bench: Bench,
    mode: str,
    columns: list[str],
    fields: dict[str, tuple[str, str, object]],
    section: str | None,
) -> None:
    # The project's own sweep is a stepped list of the bias.
    if mode != "stepped":
        bench.set("sweep", field="sweep-mode", value=mode)
    form = bench.pane("sweep")
    (table,) = (each for part in form["sections"] for each in part["tables"])
    (row,) = table["rows"]
    given = {each["id"]: (each["label"], each["kind"], each["value"]) for each in row["fields"]}
    titles = [part["title"] for part in form["sections"]]
    (axis,) = load_sweep(sweep_file(bench.project, bench.name)).axes
    written = {"every": axis.values, "stepped": axis.assignments, "sampled": axis.sample}[mode]
    points = bench.side._shown.points(bench.context(), bench.item)
    assert isinstance(points, dict)
    assert written is not None
    assert table["columns"] == columns
    assert list(given) == list(fields)
    assert given == fields
    assert titles == [
        "Sweep",
        *([section] if section else []),
        "New axis",
        "Plan",
        "Cluster script",
    ]
    if mode == "sampled":
        assert _actions(form)["new-seed"]["held"] is None
    assert len(points["rows"]) == len(axis.points()) == (8 if mode == "sampled" else 2)


def test_ver123_m_symmetric_steps_start_from_the_values_held_and_list_their_own(
    bench: Bench,
) -> None:
    bench.set("sweep", field="sweep-mode", value="every")
    bench.set("sweep", field="axis-form:0", value="symmetric")
    (row,) = _rows(bench.pane("sweep"), "axes").values()
    first = {each["id"]: (each["label"], each["kind"], each["value"]) for each in row["fields"]}
    said = [row["lines"]]
    for field, value in (("axis-max:0", "0.15"), ("axis-count:0", "3")):
        bench.set("sweep", field=field, value=value)
        said.append(_axis_lines(bench))
    points = bench.side._shown.points(bench.context(), bench.item)
    assert isinstance(points, dict)
    assert first == {
        "axis-form:0": ("Steps of bias", "choice", "symmetric"),
        "axis-max:0": ("Largest", "number", 0.05),
        "axis-count:0": ("Count each side", "number", 1),
        "axis-zero:0": ("With 0", "toggle", False),
        "axis-origin:0": ("Origin", "choice", "0.05"),
    }
    assert said == [
        ["Values: \u22120.05, 0.05 V"],
        ["Values: \u22120.15, 0.15 V"],
        ["Values: \u22120.15, \u22120.1, \u22120.05, 0.05, 0.1, 0.15 V"],
    ]
    assert len(points["rows"]) == 6


def test_ver123_j_an_origin_stands_only_where_it_was_chosen_and_follows_its_value(
    bench: Bench,
) -> None:
    def shown() -> object:
        return _fields(bench.pane("sweep"))["axis-origin:0"]["value"]

    _crossed(bench)
    bench.set("sweep", field="axis-form:0", value="linear")
    bench.set("sweep", field="axis-count:0", value=7)
    # Worked out from the recipe, and not written, so that it moves with the recipe.
    assert shown() == "0.0" and "origin" not in _axis_of(bench)
    bench.set("sweep", field="axis-origin:0", value="-0.15")
    assert shown() == "-0.15" and _axis_of(bench)["origin"] == 0
    bench.set("sweep", field="axis-origin:0", value="0.05")
    assert shown() == "0.05" and _axis_of(bench)["origin"] == 4
    # 13 values hold 0.05 at another place, and 2 values do not hold it.
    bench.set("sweep", field="axis-count:0", value=13)
    assert shown() == "0.05" and _axis_of(bench)["origin"] == 8
    bench.set("sweep", field="axis-count:0", value=2)
    assert "origin" not in _axis_of(bench)
    bench.set("sweep", field="axis-form:0", value="typed")
    bench.set("sweep", field="axis-origin:0", value="0.15")
    bench.set("sweep", field="axis:0", value="-0.2, -0.15, 0.15")
    assert shown() == "0.15" and _axis_of(bench)["origin"] == 2
    bench.set("sweep", field="axis-origin:0", reset=True)
    assert "origin" not in _axis_of(bench)


def test_ver123_j_a_recipe_its_row_cannot_give_is_refused_in_words_and_writes_nothing(
    bench: Bench,
) -> None:
    _crossed(bench)
    signs = "Logarithmic steps need two ends of one sign, neither 0"
    _refused(bench, signs, field="axis-form:0", value="log")
    bench.set("sweep", field="axis-form:0", value="linear")
    _refused(bench, "Set count >= 2", field="axis-count:0", value=1)
    _refused(bench, "Enter a whole number", field="axis-count:0", value=2.5)
    # Made and planned, a mistyped count would keep the form from coming back to be corrected.
    _refused(bench, "at most 10,000", field="axis-count:0", value=1_000_000)
    _refused(bench, "Enter a number", field="axis-start:0", value=None)
    _crossed(bench, bench.project.items("physics")[0], "models.physics")
    for form in ("linear", "log", "symmetric"):
        _refused(bench, "Steps are made of numbers", field="axis-form:0", value=form)


def test_ver123_j_a_sample_stands_with_its_ranges_and_a_new_seed_changes_the_seed_alone(
    bench: Bench,
) -> None:
    _crossed(bench, "0.05, 0.2, 0.1")
    bench.set("sweep", field="sweep-add", value="electrolyte.concentration_M")
    fixed = float(value_at(bench.model().case() or {}, "electrolyte.concentration_M"))
    bench.set("sweep", field="sweep-mode", value="sampled")
    ranges = {
        BIAS: {"min": 0.05, "max": 0.2},
        "electrolyte.concentration_M": {"min": 0.5 * fixed, "max": 1.5 * fixed},
    }
    first = {"method": "latin_hypercube", "count": 8, "seed": 1, "ranges": ranges}
    assert _axis_of(bench) == {"name": "sample", "sample": first}
    bench.set("sweep", action="new-seed")
    assert _axis_of(bench) == {"name": "sample", "sample": {**first, "seed": 2}}
    bench.set("sweep", field="sample-method", value="sobol")
    bench.set("sweep", field="sample-count", value=4)
    bench.set("sweep", field="range-scale:1", value="log")
    bench.set("sweep", field="range-max:0", value="300 mV")
    held = _axis_of(bench)["sample"]
    assert (held["method"], held["count"], held["seed"]) == ("sobol", 4, 2)
    assert list(held["ranges"]) == list(ranges)
    assert held["ranges"][BIAS] == {"min": 0.05, "max": 0.3}
    assert held["ranges"]["electrolyte.concentration_M"]["scale"] == "log"
    assert study_logic.planned(bench.model()).refusal is None
    # Left for a list it keeps its points, and left for every combination each range's ends.
    (axis,) = load_sweep(sweep_file(bench.project, bench.name)).axes
    text = sweep_file(bench.project, bench.name).read_text(encoding="utf-8")
    bench.set("sweep", field="sweep-mode", value="stepped")
    assert _axis_of(bench)["assignments"] == [dict(point) for point in axis.points()]
    sweep_file(bench.project, bench.name).write_text(text, encoding="utf-8")
    bench.set("sweep", field="sweep-mode", value="every")
    crossed = load_sweep(sweep_file(bench.project, bench.name)).axes
    assert [axis.values for axis in crossed] == [[0.05, 0.3], [0.5 * fixed, 1.5 * fixed]]


def test_ver123_j_a_sample_takes_no_row_or_range_it_cannot_draw(bench: Bench) -> None:
    _crossed(bench, bench.project.items("physics")[0], "models.physics")
    named = "Physics model takes other values, so remove its axis first"
    _refused(bench, named, field="sweep-mode", value="sampled")
    _crossed(bench, "0.0, 0.1")
    bench.set("sweep", field="sweep-mode", value="sampled")
    fields = _fields(bench.pane("sweep"))
    offered = [choice["value"] for choice in fields["sweep-add"]["choices"]]
    assert "electrolyte.concentration_M" in offered
    assert not [path for path in offered if path.startswith("models.")]
    _refused(bench, "takes other values", field="sweep-add", value="models.physics")
    needs = "A logarithmic range needs a minimum above 0"
    _refused(bench, needs, field="range-scale:0", value="log")
    bench.set("sweep", field="range-min:0", value=0.05)
    bench.set("sweep", field="range-scale:0", value="log")
    _refused(bench, needs, field="range-min:0", value=0.0)
    _refused(bench, "Set minimum < maximum", field="range-min:0", value=0.2)
    _refused(bench, "whole number of 1 or more", field="sample-count", value=0)
    _refused(bench, "at most 10,000", field="sample-count", value=1_000_000)


def test_ver123_j_a_sweep_in_another_form_is_said_so_and_no_write_changes_it(bench: Bench) -> None:
    location = sweep_file(bench.project, bench.name)
    held = yaml.safe_load(location.read_text(encoding="utf-8"))
    ranges = {"electrolyte.concentration_M": {"min": 0.1, "max": 1.0}}
    sample = {"method": "sobol", "count": 2, "seed": 1, "ranges": ranges}
    axes = [{"name": "bias", "path": BIAS, "values": [0.1]}, {"name": "drawn", "sample": sample}]
    location.write_text(yaml.safe_dump({**held, "axes": axes}), encoding="utf-8")
    assert "a form that cannot be shown" in _notes(bench.pane("sweep"))["form"]["lines"][0]
    for write in (
        {"field": "sweep-mode", "value": "sampled"},
        {"field": "sweep-add", "value": "models.physics"},
        {"field": "axis-form:0", "value": "linear"},
        {"action": "new-seed"},
        {"action": "remove-axis:0"},
    ):
        _refused(bench, "a form that cannot be shown", **write)


CONCENTRATION = "electrolyte.concentration_M"
ROWS = [{BIAS: 0.05, CONCENTRATION: 0.5}, {BIAS: 0.1, CONCENTRATION: 0.5}]


def _csv(path: Path, rows: list[dict[str, float]]) -> Path:
    lines = [",".join(rows[0]), *(",".join(str(value) for value in row.values()) for row in rows)]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


@pytest.fixture
def listed(bench: Bench) -> Iterator[Path]:
    # A sweep left with no axis, to be a stepped list, and a CSV in the project's inputs.
    sweep_file(bench.project, bench.name).unlink(missing_ok=True)
    bench.set("sweep", field="sweep-mode", value="stepped")
    path = _csv(bench.project.root / "inputs" / "points.csv", ROWS)
    yield path
    path.unlink(missing_ok=True)


def _linked(bench: Bench, path: Path) -> None:
    bench.set("sweep", field="points-linked", value=True)
    bench.set("sweep", field="points-file", value=str(path))


def test_ver123_j_a_csv_is_linked_where_it_lies_or_its_rows_copied_in(
    bench: Bench, listed: Path, tmp_path: Path
) -> None:
    bench.set("sweep", field="points-file", value=str(listed))
    assert _axis_of(bench) == {"name": "steps", "assignments": ROWS}
    _linked(bench, listed)
    assert _axis_of(bench) == {"name": "steps", "csv": "../inputs/points.csv"}
    said = _axis_lines(bench)
    assert said[0] == "Linked: ../inputs/points.csv" and said[1].startswith("2 points, ")
    # Its points are the CSV's to change.
    _refused(bench, "Copy them into the sweep first", field="sweep-mode", value="every")
    _refused(bench, "Copy them into the sweep first", field="sweep-add", value="models.physics")
    outside = _csv(tmp_path / "far" / "away.csv", ROWS)
    bench.set("sweep", field="points-file", value=str(outside))
    assert _axis_of(bench) == {"name": "steps", "csv": str(outside.resolve())}
    # Sent from the user's computer, a linked file is the project's copy.
    data = outside.read_bytes()
    bench.set("sweep", field="points-file", file=Upload("sent.csv", len(data), BytesIO(data)))
    assert _axis_of(bench)["csv"] == "../inputs/sent.csv"
    (listed.parent / "sent.csv").unlink()
    _linked(bench, listed)
    bench.set("sweep", action="copy-points")
    assert _axis_of(bench) == {"name": "steps", "assignments": ROWS}
    chosen = _csv(tmp_path / "models.csv", ROWS)
    chosen.write_text("models.physics\ncharged-tube\n", encoding="utf-8")
    _refused(bench, "chooses a model", field="points-file", value=str(chosen))


def test_ver123_j_a_projects_first_sweep_links_a_csv_of_its_inputs(
    bench: Bench, listed: Path
) -> None:
    # A new project has no sweeps folder, through which the system finds no ../inputs.
    folder = bench.project.root / SWEEPS_FOLDER
    aside = folder.rename(folder.with_name("aside"))
    try:
        _linked(bench, listed)
        assert _axis_of(bench)["csv"] == "../inputs/points.csv"
    finally:
        shutil.rmtree(folder, ignore_errors=True)
        aside.rename(folder)


def test_ver123_j_a_refused_upload_leaves_no_copy_that_blocks_the_corrected_file(
    bench: Bench, listed: Path
) -> None:
    def send(text: str) -> None:
        data = text.encode()
        bench.set("sweep", field="points-file", file=Upload("sent.csv", len(data), BytesIO(data)))

    _linked(bench, listed)
    with pytest.raises(InvalidValueError, match="chooses a model"):
        send("models.physics\ncharged-tube\n")
    copy = listed.parent / "sent.csv"
    assert not copy.exists()
    send(f"{BIAS}\n0.1\n")
    assert _axis_of(bench)["csv"] == "../inputs/sent.csv"
    # A file that stood there before is never the one removed.
    bench.set("sweep", action="remove-axis:0")
    bench.set("sweep", field="sweep-mode", value="every")
    with pytest.raises(InvalidValueError, match="stepped list"):
        send(f"{BIAS}\n0.1\n")
    assert copy.exists()
    copy.unlink()


def test_ver123_j_a_linked_csv_is_replaced_by_a_link_after_the_workbench_starts_again(
    bench: Bench, listed: Path, tmp_path: Path
) -> None:
    def keeps() -> object:
        return _fields(bench.pane("sweep"))["points-linked"]["value"]

    assert keeps() is False
    _linked(bench, listed)
    # What a new server holds of the study: nothing.
    bench.side.kept.clear()
    assert keeps() is True
    other = _csv(tmp_path / "other.csv", ROWS)
    bench.set("sweep", field="points-file", value=str(other))
    assert _axis_of(bench)["csv"] == str(other.resolve())
    bench.set("sweep", field="points-linked", value=False)
    bench.set("sweep", field="points-file", value=str(listed))
    assert _axis_of(bench)["assignments"] == ROWS


def test_ver123_j_points_from_a_csv_stands_folded_until_a_csv_is_linked(
    bench: Bench, listed: Path
) -> None:
    def folded() -> object:
        (section,) = (
            each
            for each in bench.pane("sweep")["sections"]
            if each.get("title") == "Points from a CSV"
        )
        assert section["folds"] is True
        return section.get("folded", False)

    assert folded() is True
    _linked(bench, listed)
    assert folded() is False
    bench.set("sweep", action="copy-points")
    assert folded() is True


def test_ver123_j_a_linked_csv_gone_is_named_with_its_reason_and_can_be_replaced_or_removed(
    bench: Bench, listed: Path, tmp_path: Path
) -> None:
    # A sweep whose CSV is gone read as one with no axis, and no write of the form could mend it.
    _linked(bench, listed)
    listed.unlink()
    study_logic.forget(bench.model())
    linked, reason = _axis_lines(bench)
    assert linked == "Linked: ../inputs/points.csv"
    assert reason == (
        "The CSV of points inputs/points.csv is not there. Put it back, or name another file."
    )
    form = bench.pane("sweep")
    assert _notes(form)["plan"]["lines"] == [
        "The CSV of points cannot be read. See the row of its axis for the reason."
    ]
    actions = _actions(form)
    assert "cannot be read" in str(actions["sweep"]["held"])
    assert "cannot be read" in str(actions["copy-points"]["held"])
    _refused(bench, "is not there", action="copy-points")
    bench.set("sweep", field="points-file", value=str(_csv(tmp_path / "other.csv", ROWS)))
    assert _axis_of(bench)["csv"] == str((tmp_path / "other.csv").resolve())
    assert study_logic.planned(bench.model()).refusal is None
    (tmp_path / "other.csv").unlink()
    bench.set("sweep", action="remove-axis:0")
    assert not sweep_file(bench.project, bench.name).exists()


def test_ver123_j_a_sweep_that_does_not_load_shows_the_loaders_words(bench: Bench) -> None:
    location = sweep_file(bench.project, bench.name)
    held = yaml.safe_load(location.read_text(encoding="utf-8"))
    axes = [{"name": "bias", "path": BIAS, "values": [0.1], "assignments": [{BIAS: 0.1}]}]
    location.write_text(yaml.safe_dump({**held, "axes": axes}), encoding="utf-8")
    form = bench.pane("sweep")
    assert "is written in one form" in _notes(form)["refused"]["lines"][0]
    assert "cannot be loaded" in _fields(form)["sweep-add"]["held"]
    assert "cannot be loaded" in _actions(form)["sweep"]["held"]
    _refused(bench, "is written in one form", field="sweep-add", value="models.physics")


def test_ver123_k_a_linked_csv_written_again_plans_the_sweep_again(
    bench: Bench, listed: Path
) -> None:
    _linked(bench, listed)
    before = study_logic.planned(bench.model()).plan
    assert before is not None and len(before.points) == 2
    _csv(listed, [*ROWS, {BIAS: 0.15, CONCENTRATION: 0.5}])
    after = study_logic.planned(bench.model()).plan
    assert after is not None and len(after.points) == 3


@pytest.mark.skipif(os.name == "nt", reason="Windows keeps no time of a change of permissions")
def test_ver123_k_a_linked_csv_that_could_not_be_read_is_read_once_it_can_be(
    bench: Bench, listed: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _linked(bench, listed)
    listed.chmod(0o200)
    with monkeypatch.context() as patched:
        # The superuser, whom a container's tests may run as, reads it whatever its permissions.
        real = Path.read_bytes

        def denied(path: Path) -> bytes:
            if path.name == listed.name:
                raise PermissionError(13, "Permission denied")
            return real(path)

        patched.setattr(Path, "read_bytes", denied)
        assert "Permission denied" in str(study_logic.planned(bench.model()).refusal)
    before = listed.stat().st_ctime_ns

    def permitted() -> bool:
        listed.chmod(0o600)
        return listed.stat().st_ctime_ns != before

    until(permitted, "a later time of the change")
    assert study_logic.planned(bench.model()).refusal is None


def _plan_said(bench: Bench) -> list[str]:
    return list(_notes(bench.pane("sweep"))["plan"]["lines"])


def test_ver123_k_plan_holds_the_librarys_estimate_at_the_settings_count(
    bench: Bench, monkeypatch: pytest.MonkeyPatch
) -> None:
    settings = bench.opened.settings.with_user("solves_at_once", 2)
    monkeypatch.setattr(bench.opened, "settings", settings)
    bench.set("sweep", field="axis:0", value="0.05, 0.1, 0.17")
    found = study_logic.planned(bench.model())
    assert found.plan is not None and found.forecast is not None
    times = bench.project.runs.stage_times(bench.name)
    sentence = words(
        estimate(found.plan, found.forecast, times, workers=2),
        at="parallel solves",
        of="this study",
    )
    assert "at 2 parallel solves, from " in sentence
    said = _plan_said(bench)
    assert sentence in said
    assert [line for line in said if line.startswith("Parallel solves: 2")]


def test_ver123_k_plan_says_there_is_no_estimate_before_the_studys_first_run(bench: Bench) -> None:
    copy = bench.project.studies.clone(bench.name, "unrun")
    try:
        bench.name, bench.item = "unrun", "study/unrun"
        # Values of its own: the store holds the solves of the values of the study it is a copy of.
        bench.set("sweep", field="axis:0", value="0.17, 0.18")
        assert "No estimate yet: run the study once." in _plan_said(bench)
    finally:
        sweep_file(bench.project, "unrun").unlink()
        copy.unlink()


def test_ver123_k_plan_holds_the_plans_own_warnings(bench: Bench) -> None:
    _crossed(bench, "0.05, 0.2")
    bench.set("sweep", field="sweep-mode", value="sampled")
    bench.set("sweep", field="sample-method", value="sobol")
    bench.set("sweep", field="sample-count", value=6)
    plan = study_logic.planned(bench.model()).plan
    assert plan is not None
    assert [line for line in plan.warnings if "power of 2" in line]
    assert set(plan.warnings) <= set(_plan_said(bench))


def test_ver123_k_points_names_where_each_point_starts(bench: Bench) -> None:
    _crossed(bench, "0.05, 0.1, 0.15")
    bench.set("sweep", field="axis-origin:0", value="0.1")
    plan = study_logic.planned(bench.model()).plan
    assert plan is not None
    table = bench.side._shown.points(bench.context(), bench.name)
    assert isinstance(table, dict)
    starts = [row[table["columns"].index("Start")] for row in table["rows"]]
    parents = [point.parent for point in plan.points]
    assert parents.count(None) == 1 and len(parents) == 3
    assert starts == [
        "from scratch" if parent is None else f"from point {parent + 1}" for parent in parents
    ]


@pytest.mark.parametrize("scheduler", ["slurm", "shell"])
def test_ver123_l_the_cluster_script_is_the_librarys_beside_the_plan(
    bench: Bench, scheduler: str
) -> None:
    bench.set("sweep", field="axis:0", value="0.05, 0.1, 0.17")
    bench.set("sweep", field="script-scheduler", value=scheduler)
    assert "script" not in _notes(bench.pane("sweep"))
    bench.set("sweep", action="write-script")
    plan = study_logic.planned(bench.model()).plan
    assert plan is not None
    root = bench.project.root
    folder = bench.project.session().store.sweep_directory(plan.name, plan.hash)
    where = {"store": root / "store", "runs": root / "runs", "workdir": root}
    texts = (
        # A point of this study takes seconds, so the limit is the library's own.
        cluster.slurm(plan, folder / PLAN_FILENAME, out=folder / "submit.sh", **where)
        if scheduler == "slurm"
        else cluster.shell(plan, folder / PLAN_FILENAME, out=folder / "run.sh", workers=1, **where)
    )
    assert {path: path.read_text(encoding="utf-8") for path in texts} == texts
    assert read_plan(folder / PLAN_FILENAME).hash == plan.hash
    said = _notes(bench.pane("sweep"))["script"]["lines"][0]
    assert all(path.name in said for path in texts)
    shutil.rmtree(folder)


def test_ver123_l_a_slurm_jobs_limit_holds_a_full_ladder_on_one_thread(
    bench: Bench, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Timed here at 8 threads or from a neighbour, a point would be ended at a limit it outruns.
    bench.set("sweep", field="axis:0", value="0.17, 0.18")
    settings = bench.opened.settings.with_user("threads_per_solve", 8)
    monkeypatch.setattr(bench.opened, "settings", settings)
    times = StageTimes(seconds={}, warm=(60.0,), cold=(1800.0,), runs=2)
    timed = replace(times, seconds=dict.fromkeys(walk_order(), (0.0,)))
    monkeypatch.setattr(ProjectRuns, "stage_times", lambda *_args, **_given: timed)
    study_plans._TIMES.drop(bench.model())
    bench.set("sweep", action="write-script")
    study_plans._TIMES.drop(bench.model())
    plan = study_logic.planned(bench.model()).plan
    assert plan is not None
    folder = bench.project.session().store.sweep_directory(plan.name, plan.hash)
    text = (folder / "submit.member.sbatch").read_text(encoding="utf-8")
    shutil.rmtree(folder)
    assert "#SBATCH --time=08:00:00\n" in text


def test_ver123_l_the_cluster_script_is_held_with_its_reason(
    bench: Bench, monkeypatch: pytest.MonkeyPatch
) -> None:
    def refuse(*_args: object, **_given: object) -> dict[Path, str]:
        return cluster.slurm(plan, Path("p"), store=Path(), workdir=Path("a b"), out=Path("s.sh"))

    plan = study_logic.planned(bench.model()).plan
    assert plan is not None
    with monkeypatch.context() as patched:
        patched.setattr(study_read, "cluster_script", refuse)
        held = _actions(bench.pane("sweep"))["write-script"]["held"]
        assert "it holds a space" in held
    bench.set("sweep", action="remove-axis:0")
    assert _actions(bench.pane("sweep"))["write-script"]["held"] == "Add an axis to sweep."
    with pytest.raises(InvalidValueError, match="Add an axis"):
        bench.set("sweep", action="write-script")


def test_study_side_names_a_run_by_one_place_in_its_queue_line_and_in_runs(bench: Bench) -> None:
    # A sweep's point is not counted, and a run ended before its record keeps its place.
    model = bench.model()
    queue = bench.opened.bench.queue
    first = bench.entry()
    point = bench.entry(sweep="swept", index=0)
    point.label = sweep_label(bench.name, 0, 2)
    second = bench.entry()
    queue.set(first, "failed", "refused")
    rows = listed_runs(model, queue)
    assert [(row.key, row.place) for row in rows] == [
        (f"entry:{second.number}", 3),
        (f"entry:{first.number}", 2),
        (rows[-1].key, 1),
    ]
    labels = bench.queue_labels()
    assert labels[first.number] == f"{bench.name} run 2"
    assert labels[second.number] == f"{bench.name} run 3"
    assert labels[point.number] == point.label


@pytest.fixture
def swept(bench: Bench) -> Iterator[tuple[str, SweepPlan]]:
    # A sweep of five biases on disk, planned and none of it run, by its folder's name.
    axis = Axis(name="bias", path=BIAS, values=[-0.1, -0.05, 0.0, 0.05, 0.1], origin=2)
    source = write_sweep(bench.project, bench.name, [axis])
    plan = build_plan(load_sweep(source), source=source, check_meshes=False)
    folder = bench.project.session().store.sweep_directory(plan.name, plan.hash)
    write_plan(plan, folder)
    yield folder.name, plan
    shutil.rmtree(folder)


def _member(
    bench: Bench,
    sweep: str,
    plan: SweepPlan,
    index: int,
    status: str,
    **held: Any,  # noqa: ANN401 - a member's parts
) -> None:
    point = plan.points[index]
    MemberResult(index, point.point_id, dict(point.assignments), point.wave, status, **held).write(
        bench.project.root / SWEEPS_FOLDER / sweep / MEMBERS_DIRNAME
    )


def _on_disk(bench: Bench) -> str:
    # The folder name of the one sweep the state holds, both of its points solved.
    (folder,) = bench.project.runs.sweeps(bench.name)
    return folder.name


def test_ver121_d_a_sweep_on_disk_is_one_row_after_the_runs_that_opens_to_its_points(
    bench: Bench,
) -> None:
    # After a restart the queue holds nothing, and a sweep's results were in no list of runs.
    sweep = _on_disk(bench)
    (record,) = bench.model().records()
    points = bench.project.runs.sweep_points(bench.project.root / SWEEPS_FOLDER / sweep)
    shut = bench.runs()
    assert shut.pop("picked") == [f"record:{record.name}"]
    assert list(shut) == [f"record:{record.name}", f"sweep:{sweep}"]
    row = shut[f"sweep:{sweep}"]
    assert row["rows"][0].startswith("Sweep over bias, ")
    assert row["rows"][1:] == ["2 solved", "", "", ""]
    assert (row["levels"], row["opens"]) == (0, False)
    bench.fold(sweep, open=True)
    rows = bench.runs()
    keys = [f"point:{sweep}:{point.index}" for point in points]
    assert list(rows)[:4] == [f"record:{record.name}", f"sweep:{sweep}", *keys]
    assert rows[f"sweep:{sweep}"]["opens"] is True
    units = {"bias_V": "volt", "current_A": "ampere", "conductance_S": "siemens"}
    for key, point in zip(keys, points, strict=True):
        assert point.quantities is not None
        numbers = [float(str(point.quantities[name])) for name in units]
        text = [Look().text(x, u) for x, u in zip(numbers, units.values(), strict=True)]
        assert rows[key]["rows"] == [f"Point {point.index + 1} of 2", "solved", *text]
        assert rows[key]["values"][2:] == pytest.approx(numbers, rel=1e-12)
        assert (rows[key]["levels"], rows[key]["opens"]) == (1, None)
    # A point picked stays the pick while its sweep is shut, and its sweep's row carries the mark.
    bench.side._writes.pick(bench.context(), bench.root, bench.name, keys[1])
    assert bench.runs()["picked"] == [keys[1]]
    bench.fold(sweep, open=False)
    rows = bench.runs()
    assert rows.pop("picked") == [f"sweep:{sweep}"]
    assert list(rows) == list(shut)
    picked = bench.side._read.picked(bench.model())
    assert isinstance(picked, Listed) and picked.key == keys[1]
    assert picked.record == points[1].run


def test_ver121_d_a_point_is_said_by_its_entry_until_that_ends_and_then_by_its_file(
    bench: Bench, swept: tuple[str, SweepPlan]
) -> None:
    # A point dropped while it waited has an earlier solve's results, which "stopped" would hide.
    sweep, plan = swept
    queue = bench.opened.bench.queue
    solved = {"bias_V": -0.05, "current_A": -1.02e-9}
    _member(bench, sweep, plan, 0, "ok", quantities=solved)
    _member(bench, sweep, plan, 1, "failed", exit_class=EXIT_GATE)
    _member(bench, sweep, plan, 2, "cancelled")
    torn = bench.project.root / SWEEPS_FOLDER / sweep / MEMBERS_DIRNAME / "000003.json"
    torn.write_text("[1, 2", encoding="utf-8")
    bench.fold(sweep, open=True)

    def words() -> list[str]:
        rows = bench.runs()
        return [rows[f"point:{sweep}:{index}"]["rows"][1] for index in range(5)]

    assert words() == ["solved", "blocked", "stopped", "no record", "not run"]
    row = bench.runs()[f"sweep:{sweep}"]["rows"]
    assert row[1] == "1 solved, 1 blocked, 1 stopped, 1 not run, 1 no record"
    entries = [bench.entry(sweep=sweep, index=index) for index in range(5)]
    assert words() == ["waiting"] * 5
    queue.set(entries[1], "running")
    assert words()[:2] == ["waiting", "running"]
    assert bench.runs()[f"sweep:{sweep}"]["rows"][1] == "1 running, 4 waiting"
    # Queued last, it stands before the state's own sweep.
    assert list(bench.runs())[1] == f"sweep:{sweep}"
    for entry in entries:
        queue.drop(entry)
    queue.set(entries[1], "failed", "fault")
    assert words() == ["solved", "failed", "stopped", "stopped", "stopped"]
    held = bench.runs()[f"point:{sweep}:0"]
    assert held["values"][2:4] == pytest.approx([-0.05, -1.02e-9], rel=1e-12)
    # A sweep of the folder's name in another study's queue lines is not this one's.
    other = bench.entry(sweep=sweep, index=4)
    other.study = "another"
    assert words()[4] == "stopped"


def test_ver121_d_a_queue_line_of_a_point_opens_its_sweep_and_picks_its_row(
    bench: Bench, swept: tuple[str, SweepPlan]
) -> None:
    # A line that led to the newest run instead showed another point's solve as this one's.
    sweep, _ = swept
    queue = bench.opened.bench.queue
    run = bench.entry()
    first, last = (bench.entry(sweep=sweep, index=3) for _ in range(2))
    last.label = sweep_label(bench.name, 3, 5)
    rebuild = bench.entry(counted=False)
    labels = bench.queue_labels()
    assert labels[run.number] == f"{bench.name} run 2"
    assert labels[last.number] == last.label
    for entry in (first, last):
        bench.side.kept.clear()
        bench.side._writes.shown(
            bench.context(), bench.root, bench.item, "study:runs", entry=entry.number
        )
        rows = bench.runs()
        assert rows.pop("picked") == [f"point:{sweep}:3"]
        assert rows[f"point:{sweep}:3"]["rows"][0] == "Point 4 of 5"
        assert f"entry:{rebuild.number}" not in rows
        # The state's own sweep stays shut.
        assert f"point:{_on_disk_beside(bench, sweep)}:0" not in rows
    queue.drop(first)
    queue.set(last, "running")
    assert last.run is not None
    picked = bench.side._read.picked(bench.model())
    assert isinstance(picked, Listed) and picked.entry is not None
    assert picked.entry.number == last.number
    states = bench.side.states(bench.context(), bench.item)
    assert isinstance(states, dict)
    assert states["study:runs"] == {"state": "building", "word": "waiting"}


def _on_disk_beside(bench: Bench, sweep: str) -> str:
    return next(f.name for f in bench.project.runs.sweeps(bench.name) if f.name != sweep)


def test_ver121_d_a_point_two_sweeps_share_is_marked_out_of_date_under_each(
    bench: Bench, swept: tuple[str, SweepPlan], monkeypatch: pytest.MonkeyPatch
) -> None:
    # The two points share their run's folder: a mark kept by folder reached one row alone.
    monkeypatch.setattr(outdated, "READ_S", 60.0)
    sweep, plan = swept
    first = _on_disk_beside(bench, sweep)
    run = bench.project.runs.sweep_points(bench.project.root / SWEEPS_FOLDER / first)[0].run
    _member(bench, sweep, plan, 1, "ok", directory=str(run))
    for each in (first, sweep):
        bench.fold(each, open=True)
    both = [f"point:{first}:0", f"point:{sweep}:1"]
    column = 1
    assert [bench.runs()[key]["outdated"] for key in both] == [None, None]
    with _edited(bench, radius_nm=32.0):
        rows = bench.runs()
        assert [rows[key]["outdated"] for key in both] == [column, column]
        assert all(rows[key]["rows"][1] == "solved, out of date" for key in both)


def test_ver121_d_a_sweep_whose_plan_no_longer_reads_is_one_row_that_says_so(
    bench: Bench, swept: tuple[str, SweepPlan]
) -> None:
    # One sweep of an earlier release must not take the study's list of runs with it.
    sweep, _ = swept
    path = bench.project.root / SWEEPS_FOLDER / sweep / PLAN_FILENAME
    held = json.loads(path.read_text(encoding="utf-8"))
    path.write_text(json.dumps(held | {"hash": "0"}), encoding="utf-8")
    bench.fold(sweep, open=True)
    row = bench.runs()[f"sweep:{sweep}"]
    assert (row["rows"][1], row["opens"]) == ("unreadable", None)
    assert "Re-plan it" in row["tips"] and bench.root not in row["tips"]


def _picked_sweep(bench: Bench, sweep: str) -> dict[str, dict[str, Any]]:
    # The actions of the sweep's form, each by its verb.
    bench.side._writes.pick(bench.context(), bench.root, bench.name, f"sweep:{sweep}")
    actions = _actions(bench.pane("runs"))
    return {each.removesuffix(f":{sweep}"): action for each, action in actions.items()}


def _queued_points(bench: Bench, sweep: str, after: int) -> list[Entry]:
    entries = bench.opened.bench.queue.entries
    return [entry for entry in entries if entry.sweep == sweep and entry.number > after]


def test_ver121_f_cancel_sweep_ends_its_own_entries_alone(
    bench: Bench, swept: tuple[str, SweepPlan]
) -> None:
    # Cancel all stops every run of every study; a run beside the sweep must live on.
    sweep, _ = swept
    queue = bench.opened.bench.queue
    assert "cancel-sweep" not in _picked_sweep(bench, sweep)
    run, other = bench.entry(), bench.entry(sweep="another", index=0)
    mine = [bench.entry(sweep=sweep, index=index) for index in range(3)]
    stopped: list[int] = []
    queue.set(mine[0], "running")
    mine[0].cancel = lambda: stopped.append(mine[0].number)
    action = _picked_sweep(bench, sweep)["cancel-sweep"]
    assert action["confirm"] == (
        "Cancel this sweep? 2 waiting points are dropped and 1 running one stopped. "
        "Solved points keep their results."
    )
    bench.set("runs", action=f"cancel-sweep:{sweep}")
    assert stopped == [mine[0].number]
    assert [entry.word for entry in mine] == ["running", "stopped", "stopped"]
    assert (run.word, other.word) == ("waiting", "waiting")
    queue.set(mine[0], "failed", "dropped")
    with pytest.raises(InvalidValueError, match="no points left to stop"):
        bench.set("runs", action=f"cancel-sweep:{sweep}")


def test_ver121_f_retry_failed_and_run_the_rest_queue_their_own_points_by_wave(
    bench: Bench, swept: tuple[str, SweepPlan]
) -> None:
    # The queue is empty, as after a restart. A solved point queued again wastes its solve, and a
    # point started before its neighbour of the wave before starts cold.
    sweep, plan = swept
    queue = bench.opened.bench.queue
    queue.entries.clear()
    queue.limit = 0
    waves = [point.wave for point in plan.points]
    assert waves == [0, 1, 1, 2, 2]
    # In the plan's order: solved, broken off, refused, stopped, never run.
    _member(bench, sweep, plan, 0, "ok")
    _member(bench, sweep, plan, 1, "failed", exit_class=EXIT_CONVERGENCE)
    _member(bench, sweep, plan, 2, "failed", exit_class=EXIT_CASE)
    _member(bench, sweep, plan, 3, "cancelled")
    try:
        actions = _picked_sweep(bench, sweep)
        assert actions["retry-failed"]["label"] == "Retry failed (2 points)"
        assert actions["run-rest"]["label"] == "Run the rest (2 points)"
        bench.set("runs", action=f"run-rest:{sweep}")
        rest = _queued_points(bench, sweep, 0)
        assert [entry.index for entry in rest] == [3, 4]
        # Both are of one wave, so neither waits for the other.
        assert [entry.after for entry in rest] == [(), ()]
        assert _picked_sweep(bench, sweep)["run-rest"]["held"] == "No points left to run."
        with pytest.raises(InvalidValueError, match="No points left to run"):
            bench.set("runs", action=f"run-rest:{sweep}")
        bench.set("runs", action=f"retry-failed:{sweep}")
        failed = _queued_points(bench, sweep, rest[-1].number)
        assert [entry.index for entry in failed] == [1, 2]
        assert _picked_sweep(bench, sweep)["retry-failed"]["held"] == "No points failed."
        # Stopped now, all four are left to run: the later wave after the entries of the earlier.
        bench.set("runs", action=f"cancel-sweep:{sweep}")
        last = queue.entries[-1].number
        bench.set("runs", action=f"run-rest:{sweep}")
        again = _queued_points(bench, sweep, last)
        assert [entry.index for entry in again] == [1, 2, 3, 4]
        assert [entry.after for entry in again] == [(), (), tuple(again[:2]), tuple(again[:2])]
        # A point is queued again from its newest entry alone.
        for entry in (*rest, *failed):
            assert entry.again is None
            with pytest.raises(InvalidValueError, match="cannot be queued again"):
                queue.retry(entry)
        queue.drop(again[0])
        queue.retry(again[0])
        retried = _queued_points(bench, sweep, again[-1].number)
        assert [(entry.index, entry.sweep, entry.point) for entry in retried] == [(1, sweep, True)]
    finally:
        queue.stop()
        queue.limit = 1


def test_ver121_f_run_the_rest_waits_for_a_point_of_an_earlier_wave_queued_before(
    bench: Bench, swept: tuple[str, SweepPlan]
) -> None:
    # With two solves at once, a point started beside the root it starts from starts cold.
    sweep, plan = swept
    queue = bench.opened.bench.queue
    queue.entries.clear()
    queue.limit = 0
    _member(bench, sweep, plan, 0, "failed", exit_class=EXIT_CONVERGENCE)
    try:
        bench.set("runs", action=f"retry-failed:{sweep}")
        (root,) = _queued_points(bench, sweep, 0)
        bench.set("runs", action=f"run-rest:{sweep}")
        rest = _queued_points(bench, sweep, root.number)
        assert [entry.index for entry in (root, *rest)] == [0, 1, 2, 3, 4]
        assert [entry.after for entry in rest[:2]] == [(root,), (root,)]
        assert [entry.after for entry in rest[2:]] == [(root, *rest[:2])] * 2
    finally:
        queue.stop()
        queue.limit = 1


def _leaves(value: object, at: str = "") -> Iterator[tuple[str, object]]:
    # A manifest's values by their paths, a list of blocks by the index of each.
    if isinstance(value, dict) and value:
        for key, each in value.items():
            yield from _leaves(each, f"{at}.{key}" if at else key)
    elif isinstance(value, list) and any(isinstance(each, dict) for each in value):
        for index, each in enumerate(value):
            yield from _leaves(each, f"{at}.{index}")
    else:
        yield at, value


def test_ver121_g_manifest_lists_every_value_the_picked_run_wrote_its_deviations_first(
    bench: Bench,
) -> None:
    # A value left out of the list is one a reader cannot tell the run was made with.
    (record,) = bench.model().records()
    document = decode_floats(json.loads((record / MANIFEST_FILENAME).read_text(encoding="utf-8")))
    assert isinstance(document, dict)
    table = bench.side._shown.manifest(bench.context(), bench.item)
    assert isinstance(table, dict)
    rows = list(zip(table["groups"], *zip(*table["rows"], strict=True), strict=True))
    switches = document["deviations"]["switches"]
    first = "Deviations from the validated default"
    assert rows[: len(switches)] == [
        (first, each["path"], f"{each['value']}, validated default {each['validated_default']}")
        for each in switches
    ]
    assert table["notes"] == [] and len(switches) > 0
    titles = {
        "inputs": "Inputs",
        "solver": "Solver",
        "stabilisation": "Stabilisation",
        "materials": "Materials",
        "charge": "Charge",
        "geometry_and_mesh": "Geometry and mesh",
        "environment": "Versions and machine",
    }
    for group, title in titles.items():
        listed = [(path, value) for named, path, value in rows if named == title]
        held = dict(_leaves(document[group]))
        assert [path for path, _ in listed] == list(held)
        for path, value in listed:
            assert "(NUM-" not in value and "{" not in value and bench.root not in value, path
        numbers = {path: each for path, each in held.items() if type(each) is float}
        for path, text in listed:
            if path in numbers:
                assert text == typeset(f"{numbers[path]:.6g}")
    itself = {path: value for named, path, value in rows if named == "Record"}
    assert itself["hash"] == document["hash"]


def test_ver121_g_differences_lists_what_the_librarys_reads_say_differs_and_no_equal_number(
    bench: Bench,
) -> None:
    # A number equal in both runs listed among those that differ sends a reader after nothing.
    (record,) = bench.model().records()
    sweep = _on_disk(bench)
    point = bench.project.runs.sweep_points(bench.project.root / SWEEPS_FOLDER / sweep)[0]
    assert point.run is not None

    def read() -> dict[str, Any]:
        table = bench.side._shown.differences(bench.context(), bench.item)
        assert isinstance(table, dict)
        return table

    assert read()["notes"] == ["Choose a second run under Diff with."]
    diff = _actions(bench.pane("runs"))["diff"]
    assert diff["held"] == "Choose a run under Diff with."
    offered = {each["value"] for each in _fields(bench.pane("runs"))["diff-with"]["choices"]}
    assert offered == {f"point:{sweep}:0", f"point:{sweep}:1"}
    bench.set("runs", field="diff-with", value=f"point:{sweep}:0")
    diff = _actions(bench.pane("runs"))["diff"]
    assert (diff["held"], diff["command"]) == (None, "study:show-differences")
    table = read()
    one, two = RunData.open(record), RunData.open(point.run)
    numbers = quantity_differences(one, two)
    moved = [each for each in numbers if each.first != each.second]
    assert 0 < len(moved) < len(numbers)
    listed: dict[str, list[list[str]]] = {}
    for title, cells in zip(table["groups"], table["rows"], strict=True):
        listed.setdefault(title, []).append(cells)
    assert [cells[0] for cells in listed["Case"]] == [each[0] for each in differences(one, two)]
    assert [cells[0] for cells in listed["Manifest"]] == [
        each[0] for each in manifest_differences(one, two)
    ]
    # A number is named as Analysis names it, and its key is the row's tooltip.
    names = [cells[0] for cells in listed["Numbers"]]
    assert names == [row_name(recorded_name(each.key)) for each in moved]
    assert {"current", "Na⁺ current"} <= set(names)
    tips = [None] * (len(table["rows"]) - len(moved)) + [each.key for each in moved]
    assert table["tips"] == tips
    look = Look()
    volts = [look.text(bias, "volt", exact=True) for bias in (0.05, -0.05)]
    assert next(cells for cells in listed["Case"] if cells[0] == BIAS)[1:] == volts
    (current,) = (each for each in moved if each.key == "current_A")
    amperes = [look.text(value, "ampere") for value in (current.first, current.second)]
    assert ["current", *amperes] in listed["Numbers"]
    # Two values that differ are never written in the same words.
    assert all(cells[1] != cells[2] for cells in (*listed["Case"], *listed["Numbers"]))
    assert not any("{" in cell or bench.root in cell for cells in table["rows"] for cell in cells)
    assert table["notes"] == []
    assert table["columns"] == ["Value", "Run 1", "Point 1 of 2"]


def test_ver121_g_a_run_and_its_copy_differ_in_nothing_and_a_number_one_records_is_said(
    bench: Bench,
) -> None:
    (record,) = bench.model().records()
    copy = record.with_name("copy")
    shutil.copytree(record, copy)
    try:
        bench.side._writes.pick(bench.context(), bench.root, bench.name, f"record:{record.name}")
        bench.set("runs", field="diff-with", value="record:copy")
        table = bench.side._shown.differences(bench.context(), bench.item)
        assert isinstance(table, dict)
        assert (table["rows"], table["notes"]) == ([], ["The two runs do not differ."])
        held = read_record(copy)
        numbers = {k: v for k, v in held.quantities.items() if k != "conductance_S"}
        write_record(copy, held.model_copy(update={"quantities": numbers}))
        table = bench.side._shown.differences(bench.context(), bench.item)
        assert isinstance(table, dict)
        assert table["rows"] == []
        assert "Only numbers that both runs recorded are compared." in table["notes"]
    finally:
        shutil.rmtree(copy)


def test_study_side_counts_the_queues_places_again_only_where_a_studys_runs_moved(
    bench: Bench, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A queue read each pump tick must not read every record, nor keep a place gone stale.
    queue = bench.opened.bench.queue
    counted: list[str] = []
    listing = study_runs.listed_runs

    def counting(model: StudyModel, held: Queue) -> list[Listed]:
        counted.append(model.name)
        return listing(model, held)

    monkeypatch.setattr(study_runs, "listed_runs", counting)
    places = QueuePlaces()
    first = bench.entry()
    assert places(bench.project, queue) == {first.number: 2}
    assert places(bench.project, queue) == {first.number: 2}
    assert len(counted) == 1
    queue.set(first, "running")
    assert places(bench.project, queue) == {first.number: 2}
    assert len(counted) == 2
    second = bench.entry()
    assert places(bench.project, queue) == {first.number: 2, second.number: 3}
    assert len(counted) == 3
    record = bench.model().records()[0] / RUN_RECORD_FILENAME
    stamp = record.stat()
    # Two seconds: NTFS keeps 100 ns ticks and FAT 2 s steps, so a smaller step can round away.
    os.utime(record, ns=(stamp.st_atime_ns, stamp.st_mtime_ns + 2_000_000_000))
    try:
        assert places(bench.project, queue) == study_logic.queue_places(bench.project, queue)
        assert len(counted) == 5
    finally:
        os.utime(record, ns=(stamp.st_atime_ns, stamp.st_mtime_ns))


def test_study_side_lists_a_run_ended_with_no_record_and_keeps_it_picked(bench: Bench) -> None:
    # Its queue line opens it, not the newest record, and the tree does not call the study solved.
    model = bench.model()
    queue = bench.opened.bench.queue
    refused = bench.entry()
    queue.set(refused, "failed", "refused")
    bench.side._writes.shown(
        bench.context(), bench.root, bench.item, "study:runs", entry=refused.number
    )
    picked = bench.side._read.picked(model)
    assert picked is not None
    assert picked.key == f"entry:{refused.number}"
    table = bench.side._shown.runs(bench.context(), bench.item)
    assert isinstance(table, dict)
    assert table["picked"] == [f"entry:{refused.number}"]
    assert table["rows"][0][1] == "blocked"
    states = bench.side.states(bench.context(), bench.item)
    assert isinstance(states, dict)
    assert states["study:runs"] == {
        "state": "blocked",
        "word": "blocked",
        "tip": "The run wrote no record. See the log for the reason.",
    }
    stopped = bench.entry()
    queue.drop(stopped)
    states = bench.side.states(bench.context(), bench.item)
    assert isinstance(states, dict)
    assert states["study:runs"] == {"state": "blocked", "word": "stopped"}


THICKNESS = "geometry.membrane.thickness_nm"
SAID = "Membrane thickness is \u22125\u202fnm. It must be > 0 nm."


@contextlib.contextmanager
def _thin(bench: Bench) -> Iterator[None]:
    # The continuum model's membrane given a thickness no run takes, and set back after.
    location = bench.project.path("continuum", bench.name)
    before = location.read_bytes()
    body = yaml.safe_load(before)
    body["geometry"].setdefault("membrane", {})["thickness_nm"] = -5
    location.write_text(yaml.safe_dump(body), encoding="utf-8")
    try:
        yield
    finally:
        location.write_bytes(before)


def _actions(form: dict[str, Any]) -> dict[str, dict[str, Any]]:
    found = {each["id"]: each for section in form["sections"] for each in section["actions"]}
    for section in form["sections"]:
        for note in section["notes"]:
            found |= {each["id"]: each for each in note["actions"]}
    return found


def _notes(form: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {note["id"]: note for section in form["sections"] for note in section["notes"]}


def test_study_side_run_study_is_held_with_its_reason_and_field_while_a_check_refuses_the_study(
    bench: Bench,
) -> None:
    # A run started all the same solves nothing and leaves a blocked row that names no value.
    queue = bench.opened.bench.queue
    refused = bench.entry()
    refused.again = lambda: None
    queue.set(refused, "failed", "refused")
    runs = _actions(bench.pane("runs"))
    assert runs["run"]["held"] is None and "to-field" not in runs
    with _thin(bench):
        asked = len(queue.entries)
        for tool in ("overview", "runs"):
            form = bench.pane(tool)
            actions = _actions(form)
            assert actions["run"]["held"] == "Correct Membrane thickness first."
            problem = _notes(form)["problem"]
            assert (problem["lines"], problem["verdict"]) == ([SAID], True)
            link = actions["to-field"]
            assert (link["command"], link["args"]) == (
                "app:show-field",
                {"item": f"continuum/{bench.name}", "path": THICKNESS},
            )
        with pytest.raises(InvalidValueError, match="Membrane thickness is"):
            bench.set("runs", action="run")
        # The queue's Retry is a run of the study too.
        frame = FrameSide(bench.opened, lambda: None)
        with pytest.raises(InvalidValueError, match="Correct Membrane thickness first"):
            frame.retry(bench.context(), refused.number)
        assert len(queue.entries) == asked and refused.again is not None


def test_study_side_a_sweep_is_held_only_where_its_own_points_are_refused(bench: Bench) -> None:
    # Held for the study's value, a sweep that sets that value at each point could not be run.
    with _thin(bench):
        for mode_values, held in (({THICKNESS: [2.0, 3.0]}, None), ({BIAS: [0.05, 0.1]}, "first")):
            rows = tuple(AxisRow(path, tuple(values)) for path, values in mode_values.items())
            axes = written_axes(SweepRows("every", rows), study_logic.axis_paths(bench.model()))
            write_sweep(bench.project, bench.name, axes)
            form = bench.pane("sweep")
            reason = _actions(form)["sweep"]["held"]
            if held is None:
                assert reason is None and "problem" not in _notes(form)
            else:
                assert reason == "Correct Membrane thickness first."
                assert "to-field" in _actions(form)


def test_ver142_f_a_refused_runs_mark_says_the_reason_that_its_form_says(bench: Bench) -> None:
    # A mark whose tooltip says "blocked" alone gives no reason on the tree or on the map.
    entry = bench.entry("running")
    said = f"{THICKNESS} is -5.0. It is a length. It must be finite and positive."
    assert entry.run is not None
    entry.run.consume([Failed(Refusal("CaseValidationError", said, (THICKNESS,), None, EXIT_CASE))])
    bench.opened.bench.queue.set(entry, "failed", "refused")
    states = bench.side.states(bench.context(), bench.item)
    assert isinstance(states, dict)
    assert states["study:runs"] == {"state": "blocked", "word": "blocked", "tip": SAID}
    assert SAID in _notes(bench.pane("runs"))["picked"]["lines"]
    # A tool that builds nothing has no word, so its row draws no mark.
    assert states["study:overview"] == {"state": "none", "word": ""}


def test_study_side_a_run_a_check_refused_is_blocked_in_every_place_and_says_its_reason(
    bench: Bench,
) -> None:
    # "failed" in the tree and the log beside "Blocked" in the queue reads as two different ends.
    queue = bench.opened.bench.queue
    entry = bench.entry("running")
    said = f"{THICKNESS} is -5.0. It is a length. It must be finite and positive."
    refusal = Refusal("CaseValidationError", said, (THICKNESS,), None, EXIT_CASE)
    assert entry.run is not None
    entry.run.consume([Failed(refusal)])
    queue.set(entry, "failed", "refused")
    bench.side._writes.shown(
        bench.context(), bench.root, bench.item, "study:runs", entry=entry.number
    )
    form = bench.pane("runs")
    lines = _notes(form)["picked"]["lines"]
    assert lines[:2] == [
        "State: blocked.",
        SAID,
    ]
    assert _actions(form)["to-field"]["args"]["path"] == THICKNESS
    assert queue.lines[-1].text == f"blocked {entry.label}"
    assert "blocked" in queue.status_line() and "failed" not in queue.status_line()
    broken, dropped = bench.entry("running"), bench.entry()
    queue.set(broken, "failed", "fault")
    assert queue.lines[-1].text == f"failed {broken.label}"
    queue.drop(dropped)
    assert queue.lines[-1].text == f"stopped {dropped.label}"
    assert entry.run.log[-1].startswith("blocked (")


def test_ver125_a_a_refusal_of_two_lines_is_said_by_the_one_that_holds_its_value(
    bench: Bench,
) -> None:
    # The first line said in its place would send the user to correct a value that is right.
    message = (
        "2 problems in the case document\n"
        "  numerics.mesh.size_scale is 1.0. It is given twice.\n"
        f"  {THICKNESS} is -0.0025. It must be larger than physics.model asks."
    )
    refusal = Refusal("CaseValidationError", message, (THICKNESS,), None, EXIT_CASE)
    model = bench.model()
    assert blocked_by(model, refusal, Look(figures=2)).reason == (
        "Membrane thickness is \u22122.5\u202fpm. It must be larger than Model asks."
    )


@contextlib.contextmanager
def _edited(bench: Bench, **values: Any) -> Iterator[None]:  # noqa: ANN401 - a field's value
    # The continuum model's reservoir and mesh set anew, and set back to its bytes after.
    location = bench.project.path("continuum", bench.name)
    before = location.read_bytes()
    body = yaml.safe_load(before)
    for name, value in values.items():
        block = body["geometry"]["reservoir"] if name == "radius_nm" else body["numerics"]["mesh"]
        block[name] = value
    location.write_text(yaml.safe_dump(body), encoding="utf-8")
    try:
        yield
    finally:
        location.write_bytes(before)


def test_study_side_a_run_solved_before_its_model_changed_reads_out_of_date_in_every_list(
    bench: Bench,
) -> None:
    # A solved mark kept beside a changed model shows an old result as the model's own.
    def shown() -> tuple[dict[str, Any], str, str, str]:
        states = bench.side.states(bench.context(), bench.item)
        table = bench.side._shown.runs(bench.context(), bench.item)
        assert isinstance(states, dict) and isinstance(table, dict)
        lines = " ".join(_notes(bench.pane("overview"))["runs"]["lines"])
        return states["study:runs"], table["rows"][0][1], table["tips"][0], lines

    fresh = shown()
    assert fresh[0]["state"] == "built" and fresh[1] == "solved"
    said = f"Continuum model {bench.name}: Reservoir radius was 30\u202fnm, now 32\u202fnm"
    with _edited(bench, radius_nm=32.0, size_scale=0.12):
        state, cell, tip, overview = shown()
        assert (state["state"], state["word"]) == ("stale", "out of date")
        assert state["tip"] == f"{said}, and 1 more change"
        assert cell == "solved, out of date"
        listed = bench.side._shown.runs(bench.context(), bench.item)
        assert isinstance(listed, dict)
        assert listed["outdated"][0] == listed["columns"].index("State")
        assert tip.startswith(f"Out of date. {said}")
        assert "The newest: solved, out of date." in overview and said in overview
        # The run keeps its own values.
        table = bench.side._shown.runs(bench.context(), bench.item)
        assert isinstance(table, dict) and table["rows"][0][2:] != ["", "", ""]
    # A model that no longer loads is said shortly: the refusal holds its file's whole path.
    with _edited(bench, radius_nm="wide"):
        tip = shown()[0]["tip"]
        assert tip == f"Continuum model {bench.name} is blocked (see Problems)"
    # The change undone clears it, with no answer kept from before.
    assert shown() == fresh


def test_study_side_a_long_list_is_given_what_is_known_and_the_rest_is_read_by_the_watch(
    bench: Bench, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Each record takes milliseconds to read: a list of a sweep's points would wait on them all.
    runs = bench.model().records()
    asked: list[Path] = []
    each_staleness = ProjectRuns.each_staleness

    def counted(
        self: ProjectRuns,
        runs: Iterable[Path],
        **read: Any,  # noqa: ANN401
    ) -> Iterator[tuple[Path, Staleness | None]]:
        for run, found in each_staleness(self, runs, **read):
            asked.append(run)
            yield run, found

    monkeypatch.setattr(ProjectRuns, "each_staleness", counted)
    monkeypatch.setattr(outdated, "READ_S", -1.0)
    held = outdated.Outdated(bench.opened.later, lambda: bench.project)
    with _edited(bench, radius_nm=32.0):
        assert held.of(bench.project, runs) == {} and asked == []
        assert STALE_TOPIC in bench.due()
        found = held.of(bench.project, runs)
        assert all(found[run].stale for run in runs) and len(asked) == len(runs)
        # Nothing moved: no record is read again, and no page is told.
        assert STALE_TOPIC not in bench.due() and len(asked) == len(runs)
        # The project file also holds the item shown, which each selection writes.
        project = bench.project.root / PROJECT_FILENAME
        before = project.read_bytes()
        project.write_bytes(before + b"\n")
        try:
            assert STALE_TOPIC not in bench.due() and len(asked) == len(runs)
        finally:
            project.write_bytes(before)
    assert STALE_TOPIC in bench.due()
    assert not any(each.stale for each in held.of(bench.project, runs).values())


@pytest.fixture
def many(bench: Bench, monkeypatch: pytest.MonkeyPatch) -> Iterator[Counter[Path]]:
    # A hundred copies of the state's run, and how often the text of each run.json was read. The
    # out-of-date answers, whose own reads are one a run, are left aside.
    run = bench.model().records()[0]
    copies = [run.with_name(f"copy-{index:03d}") for index in range(100)]
    for copy in copies:
        shutil.copytree(run, copy)
    seen: Counter[Path] = Counter()
    read_text = Path.read_text

    def counted(self: Path, *args: Any, **kwargs: Any) -> str:  # noqa: ANN401 - read_text's own
        if self.name == RUN_RECORD_FILENAME:
            seen[self.parent] += 1
        return read_text(self, *args, **kwargs)

    monkeypatch.setattr(study_model, "_RECORDS", Stamped(record_stamp))
    monkeypatch.setattr(project_runs, "_RECORDED", Stamped(project_runs._run_stamp))
    monkeypatch.setattr(bench.opened, "outdated", SimpleNamespace(of=lambda *_: {}))
    monkeypatch.setattr(Path, "read_text", counted)
    yield seen
    for copy in copies:
        shutil.rmtree(copy)


def test_ver121_e_a_record_is_read_once_for_every_read_of_runs_until_it_is_written_again(
    bench: Bench, many: Counter[Path]
) -> None:
    # A long list that reads every record at each queue tick holds the window up.
    context, item = bench.context(), bench.item
    folder = bench.model().records()[0].parent
    reads: dict[str, Callable[[], object]] = {
        "runs": lambda: bench.side._shown.runs(context, item),
        "form": lambda: bench.pane("runs"),
        "state": lambda: bench.side.states(context, item),
        "convergence": lambda: bench.side._shown.convergence(context, item),
        "rungs": lambda: bench.side._shown.rungs(context, item),
    }
    for name, read in reads.items():
        for _ in range(2):
            read()
        own = {run: count for run, count in many.items() if run.parent == folder}
        assert len(own) == 101 and set(own.values()) == {1}, name
        assert set(many.values()) == {1}, name
    record = folder / "copy-007" / RUN_RECORD_FILENAME
    stamp = record.stat()
    # Two seconds, the coarsest step a file system keeps a time to.
    os.utime(record, ns=(stamp.st_atime_ns, stamp.st_mtime_ns + 2_000_000_000))
    for _ in range(2):
        bench.side._shown.runs(context, item)
    assert [run.name for run, count in many.items() if count == 2] == ["copy-007"]
    assert sum(many.values()) == len(many) + 1


def test_ver121_e_one_out_of_date_answer_reads_its_own_runs_record_alone(
    bench: Bench, many: Counter[Path]
) -> None:
    run = bench.model().records()[50]
    bench.side._shown.runs(bench.context(), bench.item)
    many.clear()
    assert not bench.project.runs.staleness(run, read=study_logic.record_of).stale
    assert many == {run: 1}


def test_ver124_p_the_watch_reads_nothing_while_a_read_works_and_reads_after_it(
    bench: Bench,
) -> None:
    # The pump runs the watch: waiting there for the turn, it held a solve's progress up.
    runs = bench.model().records()
    held = outdated.Outdated(bench.opened.later, lambda: bench.project)
    held.of(bench.project, runs)
    while STALE_TOPIC in bench.due():
        pass
    before = held.of(bench.project, runs)
    working, done = threading.Event(), threading.Event()

    def read() -> None:
        with TURN.taken():
            working.set()
            done.wait(60.0)

    with ThreadPoolExecutor(1) as pool, _edited(bench, radius_nm=33.0):
        pool.submit(read)
        assert working.wait(60.0)
        assert STALE_TOPIC not in bench.due(), "the watch read a run beside the read that works"
        assert held._kept[bench.project.root][runs[0]].answer == before[runs[0]]
        done.set()
        until(lambda: STALE_TOPIC in bench.due(), "the watch after the read")
        assert all(each.stale for each in held.of(bench.project, runs).values())


def test_ver124_l_a_shared_file_saved_between_two_runs_makes_the_second_read_again(
    bench: Bench, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The second's answer was made of the content kept from before the save, under the file's new
    # stamp: the run read as current for good.
    shared = tmp_path / "shared" / "own.yaml"
    shared.parent.mkdir()
    shared.write_text("a: 1\n", encoding="utf-8")
    runs = [tmp_path / f"run-{count}" for count in (1, 2)]
    manifest = {"inputs": {"files": {"electrolyte.parameters": {"path": str(shared)}}}}
    for run in runs:
        run.mkdir()
        (run / MANIFEST_FILENAME).write_text(json.dumps(manifest), encoding="utf-8")
    asked: list[Path] = []

    def saved_between(
        _: ProjectRuns, given: Iterable[Path], **_read: object
    ) -> Iterator[tuple[Path, Staleness]]:
        for run in given:
            asked.append(run)
            yield run, Staleness()
            if len(asked) == 1:
                shared.write_text("a: 12\n", encoding="utf-8")

    monkeypatch.setattr(ProjectRuns, "each_staleness", saved_between)
    monkeypatch.setattr(outdated, "READ_S", 60.0)
    held = outdated.Outdated(bench.opened.later, lambda: bench.project)
    held.of(bench.project, runs)
    assert asked == runs
    held.of(bench.project, runs)
    assert asked == [*runs, *runs]
    held.of(bench.project, runs)
    assert asked == [*runs, *runs]


def test_ver124_l_a_record_that_did_not_open_is_read_again_after_a_pause_that_doubles(
    bench: Bench, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A record that a passing fault kept shut stayed out of every list until it was written again.
    now = [0.0]
    monkeypatch.setattr(study_model, "_UNREAD", Pauses(lambda: now[0]))
    run = tmp_path / "run"
    shutil.copytree(bench.model().records()[0], run)
    record = run / RUN_RECORD_FILENAME
    whole, stamp = record.read_bytes(), record.stat()

    def written(content: bytes, seconds: int = 0) -> None:
        with record.open("r+b") as file:
            file.write(content.ljust(len(whole)))
        os.utime(record, ns=(stamp.st_atime_ns, stamp.st_mtime_ns + seconds * 1_000_000_000))

    opened: list[float] = []

    def counted(directory: Path) -> object:
        opened.append(now[0])
        return read_record(directory)

    monkeypatch.setattr(study_model, "read_record", counted)
    written(b"{")
    for tenth in range(2000):
        now[0] = tenth / 10
        assert study_logic.record_of(run) is None
    assert opened == [0.0, 1.0, 3.0, 7.0, 15.0, 31.0, 63.0, 123.0, 183.0]
    # Whole again under the same stamp: read once the pause has passed, and not before.
    written(whole)
    now[0] = 242.9
    assert study_logic.record_of(run) is None
    now[0] = 243.0
    assert study_logic.record_of(run) == read_record(run)
    study_logic.record_of(run)
    assert opened[-2:] == [183.0, 243.0]
    # One written anew is read at once, whatever is left of its pause.
    written(b"{", 2)
    assert study_logic.record_of(run) is None
    written(whole, 4)
    assert study_logic.record_of(run) == read_record(run)


def test_ver124_l_a_run_that_could_not_be_compared_keeps_its_answer_and_is_read_again(
    bench: Bench, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A run whose files refused once read as current for good.
    now = [0.0]
    run = bench.model().records()[0]
    each_staleness = ProjectRuns.each_staleness
    asked: list[float] = []
    refuses = [False]

    def once(
        self: ProjectRuns,
        runs: Iterable[Path],
        **read: Any,  # noqa: ANN401
    ) -> Iterator[tuple[Path, Staleness | None]]:
        for each, found in each_staleness(self, runs, **read):
            asked.append(now[0])
            yield each, None if refuses[0] else found

    monkeypatch.setattr(ProjectRuns, "each_staleness", once)
    monkeypatch.setattr(outdated, "READ_S", 60.0)
    held = outdated.Outdated(bench.opened.later, lambda: bench.project, clock=lambda: now[0])

    def answer() -> Staleness:
        return held.of(bench.project, (run,))[run]

    assert not answer().stale
    with _edited(bench, radius_nm=32.0):
        first = answer()
        assert first.stale and len(asked) == 2
        with _edited(bench, radius_nm=33.0):
            refuses[0] = True
            assert answer() == first and len(asked) == 3
            refuses[0] = False
            now[0] = 0.9
            assert answer() == first and len(asked) == 3
            now[0] = 1.0
            assert STALE_TOPIC in bench.due()
            assert answer().changes[0][-1] == 33.0 and asked[3:] == [1.0]
        # A model that did not read is read again too, its refusal shown meanwhile.
        with _edited(bench, radius_nm="wide"):
            assert answer().refused and len(asked) == 5
            assert answer().refused and len(asked) == 5
            now[0] = 2.0
            assert answer().refused and len(asked) == 6


def test_study_side_a_run_is_read_again_where_a_file_beside_the_projects_folders_moves(
    bench: Bench, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A parameter set in the project's folder and not in `inputs/` was watched by nothing, so its
    # runs read as current until the window was opened again.
    own = bench.project.root / "sets" / "own.yaml"
    own.parent.mkdir()
    own.write_text("a: 1\n", encoding="utf-8")
    before = tmp_path / "before the move" / "sets" / "own.yaml"
    asked: list[Path] = []

    def counted(
        _: ProjectRuns, runs: Iterable[Path], **_read: object
    ) -> Iterator[tuple[Path, Staleness]]:
        for run in runs:
            asked.append(run)
            yield run, Staleness()

    monkeypatch.setattr(ProjectRuns, "each_staleness", counted)
    held = outdated.Outdated(bench.opened.later, lambda: bench.project)
    try:
        for count, recorded in enumerate((own, before), start=1):
            run = tmp_path / f"run-{count}"
            run.mkdir()
            files = {"electrolyte.parameters": {"path": str(recorded), "sha256": ""}}
            manifest = json.dumps({"inputs": {"files": files}})
            (run / MANIFEST_FILENAME).write_text(manifest, encoding="utf-8")
            for text in ("a: 12\n", "a: 123\n"):
                held.of(bench.project, (run,))
                held.of(bench.project, (run,))
                own.write_text(text, encoding="utf-8")
                held.of(bench.project, (run,))
            assert asked == [run] * 3
            asked.clear()
    finally:
        shutil.rmtree(own.parent)


def test_study_side_plans_the_sweep_once_until_a_file_an_ended_entry_or_a_showing_moves(
    bench: Bench, monkeypatch: pytest.MonkeyPatch
) -> None:
    made: list[str] = []
    checked, forecasted = study_plans._checked, study_plans._forecasted

    def check(*given: Any) -> Any:  # noqa: ANN401 - a Planned
        made.append("plan")
        return checked(*given)

    def foresee(*given: Any) -> Any:  # noqa: ANN401 - a Planned
        made.append("forecast")
        return forecasted(*given)

    monkeypatch.setattr(study_plans, "_checked", check)
    monkeypatch.setattr(study_plans, "_forecasted", foresee)
    study_logic.forget(bench.model())
    bench.pane("sweep")
    bench.side._shown.points(bench.context(), bench.name)
    assert made == ["plan", "forecast"]
    made.clear()
    location = sweep_file(bench.project, bench.name)
    location.write_text(location.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    bench.side._shown.points(bench.context(), bench.name)
    assert made == ["plan", "forecast"]
    made.clear()
    # An entry's end may fill the store, which moves no point.
    bench.entry("done")
    bench.pane("sweep")
    assert made == ["forecast"]
    made.clear()
    bench.side._writes.shown(bench.context(), bench.root, bench.item, "study:sweep")
    bench.pane("sweep")
    assert made == ["plan", "forecast"]


def test_ver124_n_reads_of_one_plan_at_once_work_it_out_once(
    bench: Bench, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A saved layout's *Points*, its form and its script each planned a sample of 5,000 points.
    made: list[str] = []
    asked: list[int] = []
    texts, checked = study_plans._texts, study_plans._checked

    def stamped(model: StudyModel) -> tuple[str, ...]:
        asked.append(1)
        return texts(model)

    def slow(model: StudyModel, *given: Any) -> Any:  # noqa: ANN401 - a Planned
        # Until each read has looked for a kept plan.
        until(lambda: len(asked) >= 3, "every read asking")
        made.append(model.name)
        return checked(model, *given)

    monkeypatch.setattr(study_plans, "_texts", stamped)
    monkeypatch.setattr(study_plans, "_checked", slow)
    model = bench.model()
    study_logic.forget(model)
    with ThreadPoolExecutor(3) as pool:
        found = list(pool.map(lambda _: study_logic.planned(model), range(3)))
    assert made == [bench.name]
    assert found[0].plan is not None and all(each is found[0] for each in found)


def test_ver124_n_a_plan_is_worked_out_again_once_the_model_its_fork_follows_changes(
    bench: Bench,
) -> None:
    # The fork's own file stands, so that a plan kept by the study's three files alone was the old.
    folder = bench.project.path("continuum", bench.name).parent
    own, parent = folder / f"{bench.name}.yaml", folder / "followed.yaml"
    before, was = own.read_bytes(), own.read_text(encoding="utf-8")
    parent.write_text(was.replace(f"name: {bench.name}", "name: followed", 1), encoding="utf-8")
    body = yaml.safe_load(was)
    head = {key: body[key] for key in ("schema", "name", "version") if key in body}
    fork = {**head, "variant_of": {"model": parent.name, "linked": True}}
    try:
        own.write_text(yaml.safe_dump(fork, sort_keys=False), encoding="utf-8")
        first = study_logic.planned(bench.model())
        assert first.plan is not None, first.refusal
        assert study_logic.planned(bench.model()) is first
        text = parent.read_text(encoding="utf-8")
        parent.write_text(text.replace("size_scale: ", "size_scale: 1", 1), encoding="utf-8")
        assert parent.read_text(encoding="utf-8") != text
        again = study_logic.planned(bench.model())
        assert again is not first
        assert again.plan is not None and again.plan.hash != first.plan.hash
    finally:
        own.write_bytes(before)
        parent.unlink()


def test_ver124_n_a_plan_is_worked_out_again_once_its_installed_correction_file_changes(
    bench: Bench, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The case names the file by its name alone, so that no stamp of the plan's was the file's.
    folder = tmp_path / "corrections"
    shutil.copytree(paths.CORRECTIONS_DIR, folder)
    monkeypatch.setattr(paths, "CORRECTIONS_DIR", folder)
    case = bench.model().case()
    assert case is not None
    fits = folder / f"{case.electrolyte.parameters}.yaml"
    assert fits.is_file()
    first = study_logic.planned(bench.model())
    assert first.plan is not None and study_logic.planned(bench.model()) is first
    moved = fits.stat().st_mtime + 2.0
    os.utime(fits, (moved, moved))
    again = study_logic.planned(bench.model())
    assert again is not first and again.plan is not None
    study_logic.forget(bench.model())


def test_ver124_n_a_plan_is_worked_out_beside_the_other_reads_and_makes_way_for_them(
    bench: Bench, monkeypatch: pytest.MonkeyPatch
) -> None:
    held: list[bool] = []
    ways: list[int] = []

    def counted(_: Turn) -> None:
        held.append(TURN.held)
        ways.append(1)

    monkeypatch.setattr(Turn, "make_way", counted)
    model = bench.model()
    study_logic.forget(model)
    with TURN.taken():
        found = study_logic.planned(model)
    assert found.plan is not None
    assert len(ways) == 2 * len(found.plan.points), "once a point to plan it, once to forecast it"
    assert not any(held)


class Held:
    """A sweep's check or forecast held until it is let go, and what the server says meanwhile."""

    def __init__(self, bench: Bench, monkeypatch: pytest.MonkeyPatch, what: str) -> None:
        self._bench = bench
        self.go = threading.Event()
        self.ended: list[object] = []
        self.began: list[object] = []
        work = getattr(study_plans, what)

        def held(model: StudyModel, given: Any, step: Callable[[], None]) -> Any:  # noqa: ANN401
            self.began.append(given)
            assert self.go.wait(60.0)
            try:
                return work(model, given, step)
            finally:
                self.ended.append(given)

        monkeypatch.setattr(study_plans, what, held)
        monkeypatch.setattr(study_plans, "WAIT_S", 0.0)
        study_logic.forget(bench.model())

    def points(self) -> dict[str, Any]:
        table = self._bench.side._shown.points(self._bench.context(), self._bench.name)
        assert isinstance(table, dict)
        return table

    def told(self) -> None:
        """Wait for the topic that says there is more to know."""
        said: list[str] = []
        until(lambda: said.extend(self._bench.due()) or PLAN_TOPIC in said, "the plan's topic")

    def whole(self) -> dict[str, Any]:
        """Let the work go, and read the table on each topic named until it is whole."""
        self.go.set()
        while NOT_KNOWN in _builds(found := self.points()):
            self.told()
        return found


def _builds(table: dict[str, Any]) -> list[str]:
    column = table["columns"].index("Builds")
    return [cells[column] for cells in table["rows"]]


def test_ver124_r_points_holds_its_rows_before_what_they_build_is_known(
    bench: Bench, monkeypatch: pytest.MonkeyPatch
) -> None:
    # "nothing new" says that a point builds nothing, and a refusal that the sweep cannot run.
    held = Held(bench, monkeypatch, "_checked")
    first, form = held.points(), bench.pane("sweep")
    assert _builds(first) == [NOT_KNOWN] * 2
    assert "Checking the points…" in first["notes"]
    assert _notes(form)["plan"]["lines"][1:3] == [
        "Checking the points…",
        "Working out what the sweep builds and how long it takes…",
    ]
    said = " ".join(_notes(form)["plan"]["lines"])
    assert not any(word in said for word in ("Stages to build:", "none", "About", "min", " 0 "))
    assert {note["tone"] for note in _notes(form).values()} == {"info"}
    actions = _actions(form)
    assert actions["sweep"]["held"] == actions["write-script"]["held"] == NOT_CHECKED
    last = held.whole()
    source = sweep_file(bench.project, bench.name)
    store = bench.project.session().store
    plan = build_plan(load_sweep(source), source=source, check_meshes=False)
    known = [bool(stages) for stages in forecast(plan, store=store).points]
    assert [each != NOTHING_NEW for each in _builds(last)] == known
    column = first["columns"].index("Builds")
    assert last["columns"] == first["columns"]
    for before, after in zip(first["rows"], last["rows"], strict=True):
        assert before[:column] == after[:column]
        assert before[column + 1 :] == after[column + 1 :]
    until(lambda: "Stages to build:" in " ".join(_plan_said(bench)), "the form filled")
    assert _actions(bench.pane("sweep"))["sweep"]["held"] is None


def test_ver142_g_a_point_whose_stages_are_all_stored_builds_nothing_new(
    bench: Bench, monkeypatch: pytest.MonkeyPatch
) -> None:
    # An empty cell read as a value left out.
    held = Held(bench, monkeypatch, "_forecasted")
    source = sweep_file(bench.project, bench.name)
    plan = build_plan(load_sweep(source), source=source, check_meshes=False)
    known = forecast(plan, store=bench.project.session().store)
    stored = replace(known, points=((), *known.points[1:]))
    monkeypatch.setattr(study_plans, "forecast", lambda *_args, **_kept: stored)
    assert NOTHING_NEW not in _builds(held.points())
    builds = _builds(held.whole())
    assert builds[0] == NOTHING_NEW
    assert [each == NOTHING_NEW for each in builds[1:]] == [not each for each in known.points[1:]]


def test_ver124_r_a_checked_sweep_may_run_before_what_it_builds_is_known(
    bench: Bench, monkeypatch: pytest.MonkeyPatch
) -> None:
    held = Held(bench, monkeypatch, "_forecasted")
    # Read until the forecast begins, and not on the plan's topic: a check that ends before the
    # first read returns is known to it, and names none.
    until(lambda: bool(held.points()) and bool(held.began), "the points checked")
    form = bench.pane("sweep")
    assert _builds(held.points()) == [NOT_KNOWN] * 2
    assert "Checking the points…" not in _notes(form)["plan"]["lines"]
    assert _actions(form)["sweep"]["held"] is None
    held.go.set()


@pytest.mark.parametrize("action", ["sweep", "write-script"])
@pytest.mark.parametrize("passes", [True, False])
def test_ver124_r_no_sweep_is_queued_or_scripted_before_its_points_are_checked(
    bench: Bench, monkeypatch: pytest.MonkeyPatch, action: str, passes: bool
) -> None:
    # The form's rows stand before the check, and a page may hold a button of an older form.
    held = Held(bench, monkeypatch, "_checked")
    if not passes:
        # Listed as a point, and refused by its check: the corrections are fitted at 298.15 K.
        warm = Axis(name="warm", path="electrolyte.temperature_K", values=[298.15, 310.0])
        write_sweep(bench.project, bench.name, [warm])
    queue = bench.opened.bench.queue
    before = len(queue.entries)
    folder = bench.project.root / "store" / "sweeps"
    files = set(folder.rglob("*"))
    assert _builds(held.points()) == [NOT_KNOWN] * 2
    with ThreadPoolExecutor(1) as pool:
        written = pool.submit(bench.set, "sweep", action=action)
        until(lambda: bool(held.began), "the check")
        assert not written.done()
        assert (len(queue.entries), set(folder.rglob("*"))) == (before, files)
        held.go.set()
        if passes:
            assert written.result(60.0) is True
        else:
            with pytest.raises(InvalidValueError):
                written.result(60.0)
    if action == "sweep":
        assert len(queue.entries) == before + (2 if passes else 0)
    if not passes:
        assert set(folder.rglob("*")) == files
        refused = _notes(bench.pane("sweep"))["refused"]
        assert refused["title"] == "Sweep refused"


def test_ver124_r_a_late_answer_for_an_older_seed_or_file_fills_no_newer_table(
    bench: Bench, monkeypatch: pytest.MonkeyPatch
) -> None:
    _crossed(bench, "0.05, 0.2, 0.1")
    bench.set("sweep", field="sweep-mode", value="sampled")
    held = Held(bench, monkeypatch, "_checked")
    tables = [held.points()]
    until(lambda: len(held.began) == 1, "the first seed's check")
    bench.set("sweep", action="new-seed")
    tables.append(held.points())
    until(lambda: len(held.began) == 2, "the second seed's check")
    model_file = bench.project.path("continuum", bench.name)
    before, was = model_file.read_bytes(), model_file.read_text(encoding="utf-8")
    try:
        model_file.write_text(was.replace("size_scale: ", "size_scale: 1", 1), encoding="utf-8")
        assert model_file.read_text(encoding="utf-8") != was
        # The two older checks end while the newest table waits for its own.
        tables.append(held.points())
        last = held.whole()
        found = study_logic.planned(bench.model())
        source = sweep_file(bench.project, bench.name)
        plan = build_plan(load_sweep(source), source=source, check_meshes=False)
        assert found.plan is not None and found.plan.hash == plan.hash
        assert len(held.began) == 3
        assert all(NOT_KNOWN in _builds(table) for table in tables)
        assert tables[0]["rows"] != tables[1]["rows"]
        assert [row[:2] for row in last["rows"]] == [row[:2] for row in tables[2]["rows"]]
    finally:
        model_file.write_bytes(before)


def test_ver124_r_a_file_that_moves_under_the_check_gives_its_answer_up(
    bench: Bench, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Edited and not read again: an answer made of the older file is kept for neither.
    held = Held(bench, monkeypatch, "_checked")
    held.points()
    until(lambda: bool(held.began), "the check")
    location = sweep_file(bench.project, bench.name)
    before = location.read_bytes()
    location.write_bytes(before + b"\n")
    held.go.set()
    held.told()
    location.write_bytes(before)
    held.whole()
    assert len(held.began) == 2


def test_ver124_r_a_small_sweep_is_answered_whole_and_names_no_topic(bench: Bench) -> None:
    # Its waiting state, shown for some tenths of a second, would flicker.
    study_logic.forget(bench.model())
    table = bench.side._shown.points(bench.context(), bench.name)
    assert isinstance(table, dict)
    assert NOT_KNOWN not in _builds(table)
    assert not any("…" in line for line in (*table["notes"], *_plan_said(bench)))
    assert PLAN_TOPIC not in bench.due()


def test_ver124_r_the_last_forecast_stands_while_an_entrys_end_is_looked_at(
    bench: Bench, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A sweep that runs ends a point every few seconds: its table would never be whole again.
    whole = study_logic.planned(bench.model(), 0, 0)
    assert whole.forecast is not None
    held = Held(bench, monkeypatch, "_forecasted")
    held.go.set()
    assert study_logic.planned(bench.model(), 0, 0).forecast == whole.forecast
    held.go.clear()

    def now(ended: int, cleaned: int) -> Any:  # noqa: ANN401 - a Planned
        return study_logic.planned_so_far(bench.model(), ended, cleaned, told=lambda: None)

    assert now(1, 0).forecast == whole.forecast and not now(1, 0).forecasting
    # A store cleaned has what the last forecast reused no more.
    assert now(1, 1).forecast is None and now(1, 1).forecasting
    held.go.set()


def test_ver124_r_a_tool_shown_again_keeps_its_table_while_the_plan_is_made_again(
    bench: Bench, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Emptied at each showing, a large sweep's table would say for half a minute that it waits.
    held = Held(bench, monkeypatch, "_checked")
    whole = held.whole()
    held.go.clear()
    bench.side._writes.shown(bench.context(), bench.root, bench.item, "study:sweep")
    assert held.points() == whole
    until(lambda: len(held.began) == 2, "the plan made again")
    # A run waits for the check that the showing asked for all the same.
    with ThreadPoolExecutor(1) as pool:
        queued = pool.submit(bench.set, "sweep", action="write-script")
        assert not queued.done()
        held.go.set()
        assert queued.result(60.0) is True


def test_ver124_q_the_project_map_forms_each_studys_case_once(
    bench: Bench, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Of a study with no run it says whether it can run, why not, and what its run would build.
    formed: list[StudyModel] = []
    build = StudyModel._built_case

    def counted(self: StudyModel) -> Any:  # noqa: ANN401 - a case or its refusal
        formed.append(self)
        return build(self)

    monkeypatch.setattr(StudyModel, "_built_case", counted)
    monkeypatch.setattr(ProjectRuns, "of", lambda *_, **__: ())
    bench.side._shown.map(bench.context())
    assert formed and len({id(model) for model in formed}) == len(formed)


def test_study_side_follows_a_running_entrys_newton_steps_and_names_nothing_once_it_ended(
    bench: Bench,
) -> None:
    ended = bench.entry("done")
    bench.side._writes.shown(bench.context(), bench.root, bench.item, "study:runs")
    assert bench.due() == ()
    waiting = bench.entry()
    queue = bench.opened.bench.queue
    queue.set(waiting, "running")
    assert waiting.run is not None
    convergence = waiting.run.convergence
    convergence.rung("4-ramp", stage=4, index=0, total=2, reporting=True, tolerance=1e-6)
    bench.side._writes.shown(
        bench.context(), bench.root, bench.item, "study:runs", entry=waiting.number
    )
    for iteration in range(3):
        convergence.step(iteration, 1e-3, 1e-2, 1.0, 1, False)
        assert bench.due() == (RUN_TOPIC,), iteration
    assert bench.due() == ()
    queue.set(waiting, "done")
    assert bench.due() == (RUN_TOPIC,)
    convergence.step(3, 1e-4, 1e-3, 1.0, 1, False)
    # An ended entry is no longer looked at: nothing is due.
    assert bench.due() == ()
    assert ended.ended


def test_study_side_run_study_queues_the_run_picks_it_and_follows_it(bench: Bench) -> None:
    queue = bench.opened.bench.queue
    queue.limit = 0
    context = bench.context()
    bench.side.set(context, bench.root, bench.item, "study:overview", action="run")
    entry = queue.entries[-1]
    assert entry.study == bench.name
    assert entry.status == "waiting"
    assert "frame:queue" in context.topics
    picked = bench.side._read.picked(bench.model())
    assert picked is not None
    assert picked.key == f"entry:{entry.number}"
    states = bench.side.states(bench.context(), bench.item)
    assert isinstance(states, dict)
    assert states["study:runs"] == {"state": "building", "word": "waiting"}
    queue.drop(entry)
    assert bench.due() == (RUN_TOPIC,)


def test_study_side_charge_maps_cell_asks_only_where_the_pairing_differs(bench: Bench) -> None:
    def charge() -> dict[str, Any]:
        found = bench.side._shown.map(bench.context(), bench.name)
        assert isinstance(found, dict)
        cells: list[dict[str, Any]] = found["cells"]
        return next(cell for cell in cells if cell["stage"] == "charge")

    assert charge()["question"] == ""
    continuum = bench.project.items("continuum")[0]
    molecular = bench.project.items("molecular")[0]
    # A second molecular model, which the project keeps: the module's last test makes it.
    bench.project.models.derive("molecular", molecular, "other", {})
    try:
        bench.project.models.set_built_with(continuum, "other")
        assert "other" in charge()["question"]
        opened = {"select": f"continuum/{continuum}", "tool": "meso:charge"}
        # Opened with no pair asked for, it changes nothing.
        assert bench.side._writes.open(bench.context(), bench.root, bench.name) == opened
        assert bench.project.models.molecular_for(continuum) == "other"
        assert bench.side._writes.open(bench.context(), bench.root, bench.name, pair=True) == opened
        assert bench.project.models.molecular_for(continuum) == molecular
        assert charge()["question"] == ""
    finally:
        bench.project.models.set_built_with(continuum, None)


def test_study_side_a_change_to_a_text_with_a_space_is_worded_and_a_refusal_sent_to_problems(
    bench: Bench,
) -> None:
    # A new input in a folder such as `My pores` read as a model's refusal, though none refused it.
    look = bench.context().look
    path = "electrolyte.parameters"
    change = ("physics", "salty", path, None, "../../inputs/My pores/salt.yaml")
    said = outdated.stale_words(Staleness(changes=(change,)), look)  # type: ignore[arg-type]
    assert said.startswith("Physics model salty: ") and "My pores/salt.yaml" in said
    refused = Staleness(changes=(change,), refused=(change,))  # type: ignore[arg-type]
    assert outdated.stale_words(refused, look) == "Physics model salty is blocked (see Problems)"


def _problems_of(bench: Bench) -> list[dict[str, Any]]:
    listed = FrameSide(bench.opened, lambda: None).problems(bench.context())
    assert isinstance(listed, list)
    return [each for each in listed if each["item"] == bench.item]


@contextlib.contextmanager
def _study_sets(bench: Bench, path: str, value: object) -> Iterator[None]:
    # The study's file edited by hand to hold a value, and set back to its bytes after.
    location = bench.project.path("study", bench.name)
    before = location.read_bytes()
    body = yaml.safe_load(before)
    *blocks, last = path.split(".")
    at = body
    for block in blocks:
        at = at.setdefault(block, {})
    at[last] = value
    location.write_text(yaml.safe_dump(body, sort_keys=False), encoding="utf-8")
    try:
        yield
    finally:
        location.write_bytes(before)


@pytest.mark.parametrize(
    ("path", "value", "typed", "label"),
    [
        (BIAS, "wide", 0.1, "Bias"),
        (THICKNESS, [1], 3.0, "Membrane thickness"),
        ("numerics.bogus", 3, None, "Bogus"),
        ("geometry", 5, None, "Geometry"),
        ("numerics.continuation", "bogus", "none", "Continuation"),
    ],
)
def test_study_side_a_value_the_study_sets_that_forms_no_case_is_corrected_where_its_link_goes(
    bench: Bench, path: str, value: object, typed: object, label: str
) -> None:
    # The link went to a table that was empty while the value it named was refused.
    original = bench.body()
    with _study_sets(bench, path, value):
        assert bench.model().case() is None
        form = bench.pane("setup")
        note = _notes(form)["problem"]
        link = _actions(form)["to-field"]
        assert link["args"] == {"item": bench.item, "path": path, "tool": "study:setup"}
        assert link["label"] == f"Go to {label_of(path)}" and label in link["label"]
        # The problems list leads there too, and not to the form of a model whose value is right.
        [problem] = _problems_of(bench)
        assert (problem["target"], problem["tool"]) == (bench.item, "study:setup")
        fields = _fields(form)
        shown = fields[path]
        assert shown["resets"] and shown["held"] is None
        assert shown["refusal"] == note["lines"][0]
        assert str(value).strip("[]") in str(shown["value"])
        # Another value the study sets is not written before the refused one is changed.
        others = {name for name in fields if "." in name and name != path}
        if "numerics.continuation" in others and "continuation" in original.get("numerics", {}):
            assert fields["numerics.continuation"]["held"].startswith("Correct ")
        if typed is not None:
            bench.set("setup", field=path, value=typed)
            assert bench.model().case() is not None
            assert _fields(bench.pane("setup"))[path]["value"] == typed
    with _study_sets(bench, path, value):
        bench.set("setup", field=path, reset=True)
        assert bench.model().case() is not None
        node: Any = bench.body()
        for part in path.split("."):
            node = node.get(part) if isinstance(node, dict) else None
        assert node is None


def test_study_side_an_output_the_study_misnames_goes_as_another_is_pressed(bench: Bench) -> None:
    # The outputs were listed only once the study formed a case, which this one keeps it from.
    with _study_sets(bench, "outputs", ["current", "bogus"]):
        form = bench.pane("setup")
        assert _actions(form)["to-field"]["args"]["path"] == "outputs"
        assert "bogus" in _notes(form)["problem"]["lines"][0]
        assert _fields(form)["outputs"]["value"] == ["current"]
        with pytest.raises(InvalidValueError, match="no output bogus"):
            bench.set("setup", field="outputs", value=["current", "bogus"])
        bench.set("setup", field="outputs", value=["current", "eof_rate"])
        assert bench.body()["outputs"] == ["current", "eof_rate"]
        assert bench.model().case() is not None


@pytest.mark.parametrize(
    ("thickness", "said"),
    [(-5, "It must be > 0 nm."), ("wide", "thickness is \u201cwide\u201d in the file")],
)
def test_study_side_a_model_outside_the_project_is_named_and_no_model_of_its_name_is_linked(
    bench: Bench, tmp_path: Path, thickness: object, said: str
) -> None:
    # Matched by its name alone, the link opened the project's own model, whose value is right.
    own = bench.project.path("continuum", bench.name)
    outside = tmp_path / own.name
    body = yaml.safe_load(own.read_text(encoding="utf-8"))
    body["geometry"].setdefault("membrane", {})["thickness_nm"] = thickness
    for kind, name in (body.get("inputs") or {}).items():
        if isinstance(name, dict) and "path" in name:
            body["inputs"][kind]["path"] = str((own.parent / name["path"]).resolve())
    outside.write_text(yaml.safe_dump(body), encoding="utf-8")
    with _study_sets(bench, "models.continuum", str(outside)):
        form = bench.pane("overview")
        [line] = _notes(form)["problem"]["lines"]
        assert said in line and str(outside) in line
        assert "is not in this project. Correct it in that file." in line
        assert "to-field" not in _actions(form)
        assert _actions(form)["run"]["held"] == "Correct Membrane thickness first."
        # Nor is the project's model shown, opened or chosen for it.
        [row] = [
            row
            for section in form["sections"]
            for table in section["tables"]
            for row in table["rows"]
            if row["id"] == "continuum"
        ]
        assert row["lines"] == [str(outside)] and row["actions"][0]["held"]
        drawn = bench.side._shown.map(bench.context(), bench.name)
        assert isinstance(drawn, dict)
        cells = {cell["stage"]: cell for cell in drawn["cells"]}
        named = cells["continuum"]
        assert (named["title"], named["item"]) == (outside.name, None)
        assert named["line"] == "a file outside the project"
        assert cells["charge"]["line"] == "no continuum model of the project"
        [row] = [
            row
            for section in bench.pane("setup")["sections"]
            for table in section["tables"]
            for row in table["rows"]
            if row["id"] == "models.continuum"
        ]
        assert row["lines"] == [f"{outside}, outside this project"]
    # The project's own model under another place's spelling is still linked.
    elsewhere = f"../models/../models/continuum/{own.name}"
    with _thin(bench), _study_sets(bench, "models.continuum", elsewhere):
        link = _actions(bench.pane("overview"))["to-field"]
        assert link["args"]["item"] == f"continuum/{bench.name}"


@pytest.mark.parametrize(
    ("message", "said"),
    [
        (
            "geometry.membrane.thickness_nm is -5.0. It is a length. It must be finite and "
            "positive.",
            "Membrane thickness is \u22125 nm. It must be > 0 nm.",
        ),
        (
            "electrolyte.concentration_M is 0.0. It must be finite and positive.",
            "Concentration is 0 M. It must be > 0 M.",
        ),
        (
            "numerics.mesh.wall_h_nm is -1.0. It must be `auto`, or an element size in nm that is "
            "finite and positive.",
            "Wall is \u22121 nm. It must be auto or > 0 nm.",
        ),
        # A value no form shows has its unit in its key.
        (
            "charge.smearing.grid_spacing_nm is 0.0. It must be finite and positive.",
            "Smearing grid spacing is 0 nm. It must be > 0 nm.",
        ),
        (
            "charge.smearing.sharpness is 0.0. It must be finite and positive.",
            "Smearing sharpness is 0. It must be > 0.",
        ),
        # A number that is not finite is not told to be above zero, which it may be.
        (
            "geometry.reservoir.radius_nm is inf. It is a length. It must be finite and positive.",
            "Reservoir radius is inf. It is a length. It must be finite and positive.",
        ),
    ],
)
def test_a_positive_numbers_refusal_says_its_bound_once_in_the_fields_unit(
    message: str, said: str
) -> None:
    assert plain(message, Look()) == said


@pytest.mark.parametrize(
    ("message", "said"),
    [
        (
            "The expression '2 * -1e-3 + x' names x, and x is -1e-3.",
            "The expression '2 * -1e-3 + x' names x, and x is \u221210\u207b\u00b3.",
        ),
        (
            "The runs' value \"-0.5\" and the study's -0.5 differ.",
            "The runs' value \"-0.5\" and the study's \u22120.5 differ.",
        ),
        ("Give `--axis=-1,0,0`, not -2.", "Give `--axis=-1,0,0`, not \u22122."),
        # A path in backticks is still the name of a value.
        ("Set `electrolyte.concentration_M` above -1.", "Set Concentration above \u22121."),
    ],
)
def test_ver125_a_a_message_quotes_what_was_typed_as_it_was_typed(message: str, said: str) -> None:
    # A quoted expression with a true minus sign and a raised power does not paste back.
    assert plain(message, Look()) == said


def test_ver125_a_a_message_names_each_value_by_its_label_and_no_other_word() -> None:
    # A path left in a message names nothing on the screen; a label put over a file's name or an
    # ordinary word makes the message false.
    paths = [each.path for each in case_fields()]
    labels = [label_of(path) for path in paths]
    assert len(set(labels)) == len(labels)
    first = "electrolyte.concentration_M"
    for path, label in zip(paths, labels, strict=True):
        if "." not in path:
            continue
        assert plain(f"{path} is refused.", Look()) == f"{label} is refused."
        assert plain(f"Set {path}: none, or `{path}`.", Look()) == f"Set {label}: none, or {label}."
        assert plain(f"{path} and {first} differ.", Look()) == f"{label} and Concentration differ."
    listed = "electrolyte.species.1.z and physics.solid_permittivities.membrane are given."
    assert plain(listed, Look()) == (
        "Charge number of ion 2 and Solid permittivities, membrane are given."
    )
    # A block a refusal is about reads as the input's name, as its values do.
    asked = "Supply the charges through inputs.pqr."
    assert plain(asked, Look(), ("inputs.pqr",)) == "Supply the charges through PQR."
    for kept in (
        "The file models/physics.model.yaml and physics.model.bak are read by numpy.linalg.",
        "The schema holds a name, and the outputs of a run: name one.",
        "outputs: one is not known.",
    ):
        assert plain(kept, Look()) == kept
    said = "2 problems were found.\n  outputs: one is not known.\nname is empty."
    assert plain(said, Look(), ("outputs", "name")) == (
        "2 problems were found.\n  Outputs: one is not known.\nName is empty."
    )


SI = Look(units="si")
CONCENTRATION = "electrolyte.concentration_M"
CHARGE_EDIT = "charge.edits.0.charge_change_e"


@pytest.mark.parametrize(
    ("message", "paths", "said"),
    [
        (
            f"{CONCENTRATION} is -0.001. It must be finite and positive.",
            (CONCENTRATION,),
            "Concentration is \u22121\u202fmol m⁻³. It must be 0\u202fmol m⁻³.",
        ),
        ("5 K is not in M.", (CONCENTRATION,), "5 K is not in mol m⁻³."),
        # A bias is SI already, and so is a length beside a concentration.
        (f"{BIAS} is 0.1 beside 0.5 nm.", (BIAS,), "Bias is 0.1 beside 0.5 nm."),
        ("Q_net = -12.0 e is off.", (), "Q_net = \u22121.92\u202faC is off."),
        # The box of a charge edit keeps e, so a refusal of what was typed there does too.
        ("5 K is not in e.", (CHARGE_EDIT,), "5 K is not in e."),
        (
            "electrolyte.trans_concentration_M is 0.2, equal to the cis value 0.2 M.",
            (),
            "Trans concentration is 200\u202fmol m⁻³, equal to the cis value 200\u202fmol m⁻³.",
        ),
    ],
)
def test_ver125_f_a_message_under_si_states_no_number_in_the_unit_left(
    message: str, paths: tuple[str, ...], said: str
) -> None:
    assert plain(message, SI, paths) == said.replace("must be 0", "must be > 0")


def test_ver125_f_a_study_says_a_concentration_under_si_in_the_unit_its_box_shows(
    bench: Bench,
) -> None:
    # A line or a point left in M beside a box in mol m⁻³ is read a thousand times too small.
    physics = Path(str(bench.body()["models"]["physics"])).stem
    file = bench.project.path("physics", physics)
    before = file.read_bytes()

    def said(look: Look) -> tuple[list[str], list[str], object, list[object], tuple[str, ...]]:
        context = Context(project=bench.project, look=look)
        setup, sweep = (
            cast("dict[str, Any]", bench.side.pane(context, bench.item, f"study:{tool}"))
            for tool in ("setup", "sweep")
        )
        points = cast("dict[str, Any]", bench.side._shown.points(context, bench.item))
        listed = cast(
            "dict[str, Any]",
            Exposing("physics").table(context, PhysicsModel(bench.project, physics), ()),
        )
        (row,) = (each for each in listed["rows"] if each[1] == "salt")
        return (
            _rows(setup, "values")[CONCENTRATION]["lines"],
            _rows(sweep, "axes")["axis-0"]["lines"],
            points["columns"][1],
            [each[1] for each in points["rows"]],
            tuple(row[2:]),
        )

    try:
        bench.project.models.set_exposed(
            "physics", physics, CONCENTRATION, True, label="salt", span=(0.01, 3.0)
        )
        _crossed(bench, "0.05, 0.15", CONCENTRATION)
        bench.set("sweep", field="axis-form:0", value="linear")
        natural, si = said(Look()), said(SI)
    finally:
        file.write_bytes(before)
    assert natural == (
        ["salt, from the physics model. Range: 0.01 to 3."],
        ["Values: 0.05, 0.15 M"],
        "salt (M)",
        ["0.05", "0.15"],
        ("1", "M", "0.01 to 3"),
    )
    assert si == (
        ["salt, from the physics model. Range: 10 to 3000."],
        ["Values: 50, 150 mol m⁻³"],
        "salt (mol m⁻³)",
        ["50", "150"],
        ("1000", "mol m⁻³", "10 to 3000"),
    )


TUBE = "charged-tube"
OWN = ("setup", "runs", "results")
"""The stages of a study that every one of its models reaches."""


@pytest.fixture(scope="module")
def shared(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return fixture_project(tmp_path_factory, SHARED)


class Mapped:
    """The state ``shared`` with the own suites' sides registered, as the server registers them."""

    def __init__(self, root: Path) -> None:
        self.project = Project.open(root)
        self.opened = Opened(Workbench("shared", project=self.project))

    def register(self, static: Path) -> None:
        for name in ("molecular", "meso", "continuum", "physics", "study"):
            folder = static / "plugins" / name
            folder.mkdir(parents=True)
            (folder / "plugin.json").write_text('{"api": 1}', encoding="utf-8")
        register_own(static, self.opened)

    def context(self) -> Context:
        return Context(project=self.project)

    def scene(self, **view: str) -> dict[str, Any]:
        found = _read("study", "map")(self.context(), **view)
        assert isinstance(found, dict)
        return found

    def cells(self, **view: str) -> dict[str, dict[str, Any]]:
        listed = self.scene(**view)["cells"]
        found = {cell["id"]: cell for cell in listed}
        assert len(found) == len(listed)
        return found


def _read(plugin: str, name: str) -> Callable[..., object]:
    served = WORKBENCH_PLUGINS.find(plugin)
    assert served is not None
    return served.reads[name]


@pytest.fixture
def mapped(shared: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Mapped]:
    monkeypatch.setenv("NANOPNP_CONFIG", str(tmp_path / "config"))
    monkeypatch.setenv("NANOPNP_LIBRARY", str(tmp_path / "library"))
    root = tmp_path / "project"
    shutil.copytree(shared, root)
    with WORKBENCH_PLUGINS.scoped():
        held = Mapped(root)
        held.register(tmp_path / "static")
        yield held


def _reached(*studies: str, stages: tuple[str, ...] = OWN) -> set[str]:
    return {f"{stage}@{study}" for stage in stages for study in studies}


def test_ver120_d_the_map_has_a_column_a_study_and_shared_neighbours_span_theirs(
    mapped: Mapped,
) -> None:
    scene, cells = mapped.scene(), mapped.cells()
    assert [column["study"] for column in scene["columns"]] == [TUBE, "second", "third"]
    assert [stage["id"] for stage in scene["stages"]] == [
        "molecular",
        "continuum",
        "charge",
        "physics",
        "setup",
        "runs",
        "results",
    ]
    placed = {
        id_: (cell["title"], cell["first"], cell["span"], cell["link"], cell["fork"])
        for id_, cell in cells.items()
        if cell["change"]
    }
    # The first and the second study name one physics model; the first and the third, apart, one
    # molecular model and one continuum model.
    assert placed == {
        f"molecular@{TUBE}": (TUBE, 0, 1, 2, False),
        "molecular@second": ("blank", 1, 1, None, False),
        "molecular@third": (TUBE, 2, 1, 2, False),
        f"continuum@{TUBE}": (TUBE, 0, 1, 2, False),
        "continuum@second": ("cylinder-2nm", 1, 1, None, False),
        "continuum@third": (TUBE, 2, 1, 2, False),
        f"physics@{TUBE}": (TUBE, 0, 2, None, False),
        "physics@third": ("nacl-fork", 2, 1, None, True),
    }
    own = {id_: (cell["first"], cell["span"]) for id_, cell in cells.items() if not cell["change"]}
    assert own == {
        f"{stage}@{study}": (at, 1)
        for stage in ("charge", *OWN)
        for at, study in enumerate((TUBE, "second", "third"))
    }
    frame = {f"frame:{each}" for each in ("queue", "project", "settings", "store")}
    assert set(scene["topics"]) == {"study:study", "study:stale", "analysis:results", *frame}
    # One study's map is its column alone, a model marked by every study of the project's.
    alone = mapped.scene(study="second")
    assert [column["study"] for column in alone["columns"]] == ["second"]
    assert {cell["id"]: cell["link"] for cell in alone["cells"]} == {
        "molecular@second": None,
        "continuum@second": None,
        "physics@second": 3,
        **dict.fromkeys(_reached("second", stages=("charge", *OWN))),
    }


def test_ver120_d_each_cell_says_what_its_reads_say(mapped: Mapped) -> None:
    context, project = mapped.context(), mapped.project
    cells = mapped.cells()
    seen: set[str] = set()
    for cell in cells.values():
        for tool in cell["tools"]:
            if not tool["tool"]:
                assert tool["field"] in {"numerics.continuation", "outputs"}
                continue
            suite = tool["tool"].partition(":")[0]
            if suite == "physics":
                # Physics builds nothing: it serves no state, and its tools show none.
                assert (tool["state"], tool["word"]) == ("none", "")
                continue
            served = _read(suite, "states")(context, item=tool["item"])
            assert isinstance(served, dict)
            held = served[tool["tool"]]
            assert (tool["state"], tool["word"]) == (held["state"], held["word"]), tool
            seen.add(tool["state"])
        if cell["change"]:
            path = project.path(cell["stage"], cell["title"])
            assert cell["line"] == what_it_is(project, cell["stage"], path, context.look)
    assert len(seen) > 1, "states that differ"
    assert [tool["tool"] for tool in cells[f"continuum@{TUBE}"]["tools"]] == [
        "meso:density",
        "meso:outline",
        "continuum:region",
        "continuum:mesh",
        "continuum:exposed",
    ]
    runs = cells[f"runs@{TUBE}"]
    assert len(project.runs.of(TUBE)) == 1
    assert runs["line"] == "1 run"
    assert (runs["state"], runs["word"]) == ("built", "solved")
    assert (cells["runs@second"]["state"], cells["runs@second"]["line"]) == ("empty", "")


def test_ver120_d_a_model_reaches_the_cells_listed_by_hand(mapped: Mapped) -> None:
    cells = mapped.cells()
    tube = _reached(TUBE, "third", stages=("charge", *OWN))
    wanted = {
        # A molecular model reaches no charge map under a model that draws its own pore.
        f"molecular@{TUBE}": tube,
        "molecular@second": _reached("second"),
        "molecular@third": tube,
        f"continuum@{TUBE}": tube,
        "continuum@second": _reached("second", stages=("charge", *OWN)),
        "continuum@third": tube,
        # A fork follows its source, so its study is reached too.
        f"physics@{TUBE}": {"physics@third"} | _reached(TUBE, "second", "third"),
        "physics@third": _reached("third"),
    }
    found = {id_: set(cell["downstream"]) for id_, cell in cells.items() if cell["downstream"]}
    assert found == wanted

    # A continuum model with no value is built on the molecular model of the study naming it.
    mapped.project.models.new("continuum", "bare")
    mapped.project.studies.set_value("third", "models.continuum", "bare")
    cells = mapped.cells()
    assert cells["continuum@third"]["line"].startswith(f"built on {TUBE}")
    assert set(cells[f"molecular@{TUBE}"]["downstream"]) == tube | {"continuum@third"}
    assert set(cells["molecular@third"]["downstream"]) == tube | {"continuum@third"}
    # A model whose file does not read hides nothing that another one is reached by.
    mapped.project.path("continuum", "cylinder-2nm").write_text("geometry: [\n", "utf-8")
    assert "continuum@third" in mapped.cells()[f"molecular@{TUBE}"]["downstream"]


def test_ver120_d_the_charge_maps_cell_asks_where_the_pairing_differs(mapped: Mapped) -> None:
    assert {cell["question"] for cell in mapped.cells().values()} == {""}
    mapped.project.models.set_built_with(TUBE, "blank")
    asked = {id_: cell["question"] for id_, cell in mapped.cells().items() if cell["question"]}
    assert set(asked) == {f"charge@{TUBE}", "charge@third"}
    assert all(TUBE in question for question in asked.values())
    # The map kept is another pair's: its state is no study's until the pair is made.
    shown = {mapped.cells()[id_]["tools"][0]["state"] for id_ in asked}
    assert shown == {"none"} == {mapped.cells()[id_]["state"] for id_ in asked}


SALT = "electrolyte.concentration_M"


def _before(mapped: Mapped, study: str = TUBE) -> dict[str, Any]:
    found = mapped.scene(study=study)["before"]
    assert isinstance(found, dict)
    return found | {"lines": dict(found["lines"]), "physics": dict(found["physics"])}


def _in_words(stages: tuple[str, ...]) -> str:
    words = [STAGE_WORDS[stage] for stage in stages]
    return words[0] if len(words) == 1 else f"{', '.join(words[:-1])} and {words[-1]}"


def test_ver121_h_before_the_run_says_what_preflight_gives_and_overviews_physics(
    mapped: Mapped,
) -> None:
    project, context = mapped.project, mapped.context()
    assert mapped.scene()["before"] is None
    fresh = _before(mapped)
    assert (fresh["title"], fresh["verdict"], fresh["tone"]) == (
        "Before the run",
        "Ready to run",
        "ok",
    )
    assert fresh["link"] is None
    project.studies.set_value(TUBE, BIAS, 0.02)
    project.studies.set_value(TUBE, "outputs", ["transport_numbers", "current"])
    project.models.set_value("physics", TUBE, "electrolyte.corrections.viscosity.model", "none")
    wanted = project.studies.preflight(TUBE)
    said = _before(mapped)
    assert said["lines"]["Builds"] == _in_words(wanted.builds)
    assert said["lines"]["Reuses"] == _in_words(wanted.reuses)
    assert wanted.timed is not None
    assert said["lines"]["Last time"] == context.look.text(wanted.timed[0], "s")
    assert said["lines"]["Outputs"] == "Transport numbers and Current"
    assert said["lines"]["Threads"] == str(mapped.opened.settings.value("threads_per_solve"))
    assert [link["field"] for link in said["own"]] == list(wanted.own)
    assert {(link["item"], link["tool"]) for link in said["own"]} == {
        (f"study/{TUBE}", "study:setup")
    }
    assert "Bias: 20\u202fmV" in [link["title"] for link in said["own"]]

    form = _read("study", "pane")(context, item=f"study/{TUBE}", tool="study:overview")
    assert isinstance(form, dict)
    [table] = [t for s in form["sections"] for t in s["tables"] if t["id"] == "physics"]
    listed = {row["label"]: row["lines"][0].partition(", set by ")[0] for row in table["rows"]}
    corrections = {name: said["physics"].pop(name) for name in CORRECTIONS}
    assert said["physics"] == listed
    held = project.studies.case(TUBE).electrolyte.corrections
    assert corrections["Viscosity"] == "off"
    for name in CORRECTIONS[:-1]:
        choice = getattr(held, name.lower())
        parts = [part for part, on in (("bulk", choice.concentration), ("wall", choice.wall)) if on]
        written = f"{choice.model}, {' and '.join(parts) or 'no part'}"
        assert corrections[name] == ("off" if choice.model == "none" else written), name
    steric = held.steric.model
    assert corrections["Steric flux"] == ("off" if steric == "none" else steric)


@pytest.mark.usefixtures("isolated")
def test_ver129_e_a_composed_model_is_told_by_the_terms_it_leaves_out_and_adds(
    mapped: Mapped,
) -> None:
    # A run of a composed model named by its base alone reads as a run of the registered model.
    _declared().term(_added("Extra drift"))
    project = mapped.project
    model = str(project.models.physics_case(TUBE).physics.model)
    own = [term.name for term in declaration(model).terms]
    project.studies.set_value(TUBE, "numerics.continuation", "none")
    assert "Terms" not in _before(mapped)["physics"]
    plain_line = what_it_is(project, "physics", project.path("physics", TUBE), Look())
    project.models.set_value(
        "physics", TUBE, TERMS_PATH, [*(name for name in own if name != "Advection"), "Extra drift"]
    )
    assert _before(mapped)["physics"]["Terms"] == "without Advection; with Extra drift"
    title, _, rest = plain_line.partition(", ")
    composed_line = what_it_is(project, "physics", project.path("physics", TUBE), Look())
    assert composed_line == f"{title}, without Advection, with Extra drift, {rest}"
    project.models.set_value("physics", TUBE, TERMS_PATH, own)
    assert "Terms" not in _before(mapped)["physics"], "a list of its base's own terms"


CORRECTIONS = ("Diffusivity", "Mobility", "Viscosity", "Permittivity", "Density", "Steric flux")


def test_ver121_h_before_a_refused_run_stands_its_refusal_alone(mapped: Mapped) -> None:
    file = mapped.project.path("study", TUBE)
    kept = file.read_text("utf-8")
    body = yaml.safe_load(kept)
    body.setdefault("boundary_conditions", {})["bias_V"] = "wide"
    file.write_text(yaml.safe_dump(body, sort_keys=False), "utf-8")
    refused = _before(mapped)
    assert refused["tone"] == "error"
    assert "wide" in refused["verdict"]
    assert (refused["link"]["title"], refused["link"]["field"]) == ("Go to Bias", BIAS)
    assert (refused["link"]["item"], refused["link"]["tool"]) == (f"study/{TUBE}", "study:setup")
    assert (refused["lines"], refused["own"], refused["physics"]) == ({}, [], {})

    # A stage may refuse a study that the check of its case passes: one run has one mesh.
    file.write_text(kept, "utf-8")
    mapped.project.studies.set_value(TUBE, "outputs", ["mesh_error"])
    assert StudyModel(mapped.project, TUBE, Queue()).run_refusal() is None
    with pytest.raises(NanopnpError) as raised:
        mapped.project.studies.preflight(TUBE)
    late = _before(mapped)
    assert (late["verdict"], late["tone"]) == (plain(str(raised.value), Look()), "error")
    assert late["link"] is None
    assert (late["lines"], late["own"], late["physics"]) == ({}, [], {})
    # With nothing built yet it is refused too, not told it is ready for a solve it would lose.
    mapped.project.studies.set_value("second", "outputs", ["mesh_error"])
    unbuilt = _before(mapped, "second")
    assert (unbuilt["verdict"], unbuilt["tone"]) == (late["verdict"], "error")


def test_ver121_h_a_study_solved_as_it_stands_has_nothing_to_build_and_no_time_is_said(
    bench: Bench,
) -> None:
    assert bench.project.studies.preflight(bench.name).builds == ()
    scene = bench.side._shown.map(bench.context(), bench.name)
    assert isinstance(scene, dict)
    lines = dict(scene["before"]["lines"])
    assert lines["Builds"] == "Nothing. All stages are stored."
    assert "Last time" not in lines


def test_ver121_h_a_store_cleaned_leaves_every_stage_to_build(mapped: Mapped) -> None:
    # Kept from before the clean-up, the summary promised a run that reuses what is gone.
    first = mapped.project.studies.preflight(TUBE)
    assert _before(mapped)["lines"]["Reuses"] == _in_words(first.reuses)
    context = mapped.context()
    frame = FrameSide(mapped.opened, lambda: None)
    frame.clean_store(context, everything=True, root=str(mapped.project.root))
    assert "frame:store" in context.topics
    after = _before(mapped)["lines"]
    stages = mapped.project.studies.preflight(TUBE).builds
    assert set(stages) == {*first.builds, *first.reuses}
    assert after["Builds"] == _in_words(stages)
    assert after["Reuses"] == "nothing"


def test_ver121_h_a_run_made_outside_the_workbench_is_the_next_reads_last_time(
    mapped: Mapped, tmp_path: Path
) -> None:
    # Kept from before the run, the summary said that no run had built these stages.
    project = mapped.project
    [run] = project.runs.of(TUBE)
    away = shutil.move(run, tmp_path / run.name)
    project.studies.set_value(TUBE, BIAS, 0.02)
    assert _before(mapped)["lines"]["Last time"].startswith("unknown")
    shutil.move(away, run)
    timed = project.studies.preflight(TUBE).timed
    assert timed is not None
    assert _before(mapped)["lines"]["Last time"] == mapped.context().look.text(timed[0], "s")
    # The server's follower names a topic of the map's for such a run, one of *Runs*' own, which
    # would list the run only at a later read, and one of each form's.
    assert set(TOPICS_OF["run"]) & set(mapped.scene()["topics"])
    context = mapped.context()
    side = StudySide(mapped.opened)
    listed = side._shown.runs(context, TUBE)
    assert isinstance(listed, dict)
    assert "analysis:results" in listed["topics"]
    tools = side.tools(context)
    assert isinstance(tools, list)
    assert all("analysis:results" in tool["topics"] for tool in tools)


def test_ver121_h_run_all_not_run_queues_each_study_with_no_run_once(mapped: Mapped) -> None:
    project, queue = mapped.project, mapped.opened.bench.queue
    queue.limit = 0
    root = str(project.root)
    project.studies.clone("second", "fourth")
    broken = yaml.safe_load(project.path("study", "third").read_text("utf-8"))
    broken.setdefault("boundary_conditions", {})["bias_V"] = "wide"
    project.path("study", "third").write_text(yaml.safe_dump(broken), "utf-8")
    # Its case passes the check, and a stage refuses it: queued, it would end blocked.
    project.studies.clone(TUBE, "late")
    project.studies.set_value("late", "outputs", ["mesh_error"])
    press = WORKBENCH_PLUGINS.find("study")
    assert press is not None

    scene = mapped.scene()
    assert (scene["unrun"], scene["unrun_held"]) == (2, "")
    assert press.writes["run-unrun"](mapped.context(), root=root) == 2
    assert [entry.study for entry in queue.entries] == ["second", "fourth"]
    scene = mapped.scene()
    held = "Every study without a run is blocked, queued or running."
    assert (scene["unrun"], scene["unrun_held"]) == (0, held)
    with pytest.raises(InvalidValueError, match="blocked, queued or running"):
        press.writes["run-unrun"](mapped.context(), root=root)
    assert [entry.study for entry in queue.entries] == ["second", "fourth"]
    # One stopped before it ran is not run yet.
    queue.drop(queue.entries[0])
    assert mapped.scene()["unrun"] == 1
    for study in ("second", "third", "fourth", "late"):
        shutil.copytree(project.root / "runs" / TUBE, project.root / "runs" / study)
    assert mapped.scene()["unrun_held"] == "Every study has a run."


def _run_nodes(nodes: list[dict[str, Any]]) -> Iterator[dict[str, Any]]:
    for node in nodes:
        if node["icon"] == "run":
            yield node
        yield from _run_nodes(node.get("nodes", []))


def test_ver120_h_a_run_is_out_of_date_wherever_it_is_listed_until_the_change_is_undone(
    mapped: Mapped, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Each list waits for every answer: the ones left to the watch have a test of their own.
    monkeypatch.setattr(outdated, "READ_S", 60.0)
    project, context = mapped.project, mapped.context()
    side, analysis = StudySide(mapped.opened), AnalysisSide(mapped.opened)
    item = f"study/{TUBE}"

    def said() -> dict[str, Any]:
        states = side.states(context, item)
        table = side._shown.runs(context, item)
        tree = analysis.tree(context)
        assert isinstance(states, dict)
        assert isinstance(table, dict)
        assert isinstance(tree, dict)
        cell = mapped.cells()[f"runs@{TUBE}"]
        nodes = list(_run_nodes(tree["branches"][0]["nodes"]))
        run = f"data/run/{project.runs.of(TUBE)[0].relative_to(project.root).as_posix()}"
        shown = next(node["id"] for node in nodes if node["id"].endswith(run.partition("/")[2]))
        return {
            "row": tuple(states["study:runs"].get(each, "") for each in ("state", "word", "tip")),
            "cell": (cell["state"], cell["word"], cell["tip"]),
            "line": cell["line"],
            "table": (table["rows"][0][1], table["tips"][0]),
            "overview": _notes(side.pane(context, item, "study:overview"))["runs"],
            "picked": _notes(side.pane(context, item, "study:runs"))["picked"],
            "marks": {node.get("stale") for node in nodes},
            "result": _notes(analysis.pane(context, shown, "analysis:data")).get("stale"),
        }

    fresh = said()
    assert fresh["row"] == fresh["cell"] == ("built", "solved", "")
    assert fresh["line"] == "1 run"
    assert fresh["table"][0] == "solved"
    assert fresh["overview"]["tone"] == fresh["picked"]["tone"] == "info"
    assert fresh["marks"] == {None}
    assert fresh["result"] is None

    recorded = project.studies.case(TUBE).electrolyte.concentration_M
    assert recorded is not None
    project.models.set_value("physics", TUBE, SALT, 2.0)
    change = f"Physics model {TUBE}: Concentration was {recorded:g}\u202fM, now 2\u202fM"
    late = said()
    for name in ("row", "cell"):
        assert late[name] == ("stale", "out of date", change), name
    # The line counts the study's own runs alone, not the sweep's points, which are out of date too.
    assert late["line"] == "1 run, 1 out of date"
    assert late["table"][0] == "solved, out of date"
    assert late["table"][1].startswith(f"Out of date. {change}.")
    for name in ("overview", "picked"):
        assert late[name]["tone"] == "warning"
        assert "solved, out of date." in " ".join(late[name]["lines"])
        assert f"{change}." in late[name]["lines"]
    # The study's own run and its sweep's two points were solved over the model alike.
    assert late["marks"] == {f"{change}."}
    assert late["result"]["lines"] == [f"{change}."]

    project.models.set_value("physics", TUBE, SALT, recorded)
    assert said() == fresh


def test_ver120_h_the_first_change_is_named_and_the_rest_are_counted() -> None:
    look = Look()
    one = ("physics", "nacl", SALT, 1.0, 2.0)
    other = ("continuum", "tube", "numerics.mesh.size_scale", 1.0, 0.12)
    first = "Physics model nacl: Concentration was 1\u202fM, now 2\u202fM"

    def said(*changes: Any, sets: tuple[str, ...] = (), missing: tuple[str, ...] = ()) -> str:  # noqa: ANN401 - a change of any value
        return outdated.stale_words(Staleness(changes, sets, missing), look)

    assert said(one) == first
    assert said(one, other) == f"{first}, and 1 more change"
    assert said(one, other, sets=("data/a.yaml",), missing=("molecular/gone",)) == (
        f"{first}, and 3 more changes"
    )
    assert said(missing=("molecular/gone",)) == "Molecular model gone is no longer in the project"
    assert said(sets=("data/a.yaml",)) == "Parameter set data/a.yaml changed"
    # A switch reads on or off, and the equations by their title, as every other list says them.
    switch = ("physics", "nacl", "physics.corrections.steric", True, False)
    assert said(switch).endswith(" was on, now off")


def test_ver121_each_write_names_the_topics_of_every_view_it_changes(bench: Bench) -> None:
    # A write that names too few leaves the charts, the points or *Case* on the run or the value
    # before, until the page is loaded again.
    side, root, name, item = bench.side, bench.root, bench.name, bench.item
    sweep = _on_disk(bench)
    views: dict[str, Call] = {
        "runs": lambda c: side._shown.runs(c, item),
        "case": lambda c: side._shown.case(c, item),
        "points": lambda c: side._shown.points(c, item),
        "convergence": lambda c: side._shown.convergence(c, item),
        "rungs": lambda c: side._shown.rungs(c, item),
        "manifest": lambda c: side._shown.manifest(c, item),
        "differences": lambda c: side._shown.differences(c, item),
    }

    def setting(tool: str, **values: Any) -> Call:  # noqa: ANN401 - a form's value
        return lambda c: side.set(c, root, item, f"study:{tool}", **values)

    point = f"point:{sweep}:0"
    (record,) = bench.model().records()
    ended = bench.entry("failed")
    side._writes.pick(bench.context(), root, name, f"record:{record.name}")
    writes: tuple[tuple[str, str, Call, set[str]], ...] = (
        ("diff", "runs", setting("runs", field="diff-with", value=point), {"form", "differences"}),
        (
            "open",
            "runs",
            lambda c: side._writes.fold(c, root, name, f"sweep:{sweep}", True),
            {"runs"},
        ),
        (
            "queue's line",
            "runs",
            lambda c: side._writes.shown(c, root, item, "study:runs", entry=ended.number),
            {"form", "runs", "convergence", "rungs", "manifest"},
        ),
        (
            "pick",
            "runs",
            lambda c: side._writes.pick(c, root, name, f"point:{sweep}:1"),
            {"form", "runs", "manifest", "differences"},
        ),
        ("whole", "overview", setting("overview", field="whole", value=True), {"form", "case"}),
        ("value", "setup", setting("setup", field=BIAS, value=0.07), {"form", "case"}),
    )
    for write, tool, call, changed in writes:
        reads = {"form": formed(side, item, f"study:{tool}"), **views}
        assert redrawn(bench.context, reads, call) >= changed, write


def test_ver121_k_the_steps_of_a_run_and_the_counts_of_a_sweep_are_kept_from_a_screen_reader(
    bench: Bench,
) -> None:
    # A note that is not quiet is read aloud at every Newton step and every point's end.
    entry = bench.entry("running")
    assert entry.run is not None
    entry.run.consume(
        [
            Started(case="case.yaml", store=None),
            Stage(name="solve", index=8, total=10),
            Rung(name="bias", stage=8, index=6, total=20, reporting=True, tolerance=1e-8),
        ]
    )
    (record,) = bench.model().records()
    for key in (f"entry:{entry.number}", f"record:{record.name}", f"sweep:{_on_disk(bench)}"):
        bench.side._writes.pick(bench.context(), bench.root, bench.name, key)
        notes = _notes(bench.pane("runs"))
        assert notes["progress"]["lines"], key
        assert (notes["picked"]["quiet"], notes["progress"]["quiet"]) == (False, True), key


def test_ver112_l_show_result_and_a_queue_lines_result_name_the_folder_of_their_own_run(
    bench: Bench,
) -> None:
    # A button that named the newest run would show another run's numbers under the one picked.
    project = bench.project
    root = Path(bench.root)
    sweep = _on_disk(bench)
    (record,) = bench.model().records()
    points = project.runs.sweep_points(project.root / SWEEPS_FOLDER / sweep)
    folders = {f"record:{record.name}": record}
    folders |= {f"point:{sweep}:{p.index}": p.run for p in points if p.run is not None}
    assert len(set(folders.values())) == 3
    for key, folder in folders.items():
        bench.side._writes.pick(bench.context(), bench.root, bench.name, key)
        shown = _actions(bench.pane("runs"))["show-result"]
        assert (shown["command"], shown["args"]) == (
            "analysis:show-run",
            {"run": folder.relative_to(root).as_posix()},
        )
    ended = {}
    for key, folder in folders.items():
        entry = bench.entry()
        assert entry.run is not None
        entry.run.directory = folder
        ended[entry.number] = (key, folder.relative_to(root).as_posix())
        bench.opened.bench.queue.set(entry, "done")
    build = bench.opened.bench.queue.add("a build", run=RunModel())
    assert build.run is not None
    build.run.directory = record
    bench.opened.bench.queue.set(build, "done")
    sent = FrameSide(bench.opened, lambda: None).queue(bench.context())
    assert isinstance(sent, dict)
    results = {each["number"]: each["result"] for each in sent["entries"]}
    assert {number: results[number] for number in ended} == {n: r for n, (_, r) in ended.items()}
    assert results[build.number] == ""


def _si_boxes(bench: Bench, tool: str) -> dict[str, dict[str, Any]]:
    context = Context(project=bench.project, look=SI)
    return _fields(cast("dict[str, Any]", bench.side.pane(context, bench.item, f"study:{tool}")))


def _si_set(bench: Bench, tool: str, field: str, value: object) -> None:
    context = Context(project=bench.project, look=SI)
    bench.side.set(context, bench.root, bench.item, f"study:{tool}", field=field, value=value)


def _typed_back(box: dict[str, Any]) -> str:
    # What the page sends of a box typed back as it shows: its unit after each bare number.
    parts = str(box["value"]).split(", ") if box["kind"] == "text" else [f"{box['value']:.15g}"]
    return ", ".join(f"{part} {box['reads']}" for part in parts)


def test_ver125_h_a_studys_value_in_si_is_typed_back_exactly_and_an_expression_kept(
    bench: Bench,
) -> None:
    for held in (0.07, 0.123456, 0.15):
        bench.set("setup", field=CONCENTRATION, value=held)
        box = _si_boxes(bench, "setup")[CONCENTRATION]
        shown = (box["value"], box["unit"], box["reads"])
        assert shown == (float(f"{held * 1000:.12g}"), "mol m\u207b\u00b3", "mol/m^3")
        _si_set(bench, "setup", CONCENTRATION, _typed_back(box))
        assert bench.body()["electrolyte"]["concentration_M"] == held
    with pytest.raises(InvalidValueError, match="is shown in mol m"):
        _si_set(bench, "setup", CONCENTRATION, 150)
    # An expression of a variable the file does not define: the study is blocked, its form opens.
    location = bench.project.path("study", bench.name)
    before = location.read_bytes()
    body = bench.body()
    body["electrolyte"]["concentration_M"] = "2 * salt"
    location.write_text(yaml.safe_dump(body), encoding="utf-8")
    try:
        box = _si_boxes(bench, "setup")[CONCENTRATION]
    finally:
        location.write_bytes(before)
    assert (box["value"], box["unit"]) == ("2 * salt", "mol m\u207b\u00b3")


def test_ver125_h_an_axis_of_concentrations_lists_and_takes_mol_per_cubic_metre(
    bench: Bench,
) -> None:
    unit, reads = "mol m\u207b\u00b3", "mol/m^3"
    _crossed(bench, "0.07, 0.123456", CONCENTRATION)
    box = _si_boxes(bench, "sweep")["axis:0"]
    assert (box["value"], box["unit"], box["reads"]) == ("70, 123.456", unit, reads)
    _si_set(bench, "sweep", "axis:0", _typed_back(box))
    assert _axis_of(bench)["values"] == [0.07, 0.123456]
    _si_set(bench, "sweep", "axis:0", "150 mol/m^3, 300 mol/m^3")
    assert _axis_of(bench)["values"] == [0.15, 0.3]
    assert _fields(bench.pane("sweep"))["axis:0"]["reads"] is None
    # The steps' and a sample's ends too, and neither the count nor *With 0*.
    bench.set("sweep", field="axis-form:0", value="linear")
    before = _axis_of(bench)
    boxes = _si_boxes(bench, "sweep")
    for field, value in (("axis-start:0", 150.0), ("axis-stop:0", 300.0)):
        shown = boxes[field]
        assert (shown["value"], shown["unit"], shown["reads"]) == (value, unit, reads)
        _si_set(bench, "sweep", field, _typed_back(shown))
    assert _axis_of(bench) == before
    assert (boxes["axis-count:0"]["unit"], boxes["axis-count:0"]["value"]) == (None, 2)
    with pytest.raises(InvalidValueError, match="is shown in mol m"):
        _si_set(bench, "sweep", "axis-start:0", 100)
    bench.set("sweep", field="axis-form:0", value="symmetric")
    boxes = _si_boxes(bench, "sweep")
    assert (boxes["axis-max:0"]["value"], boxes["axis-max:0"]["unit"]) == (300.0, unit)
    assert boxes["axis-zero:0"]["unit"] is None
    _crossed(bench, "0.07, 0.123456", CONCENTRATION)
    bench.set("sweep", field="sweep-mode", value="sampled")
    ranged = _axis_of(bench)
    boxes = _si_boxes(bench, "sweep")
    for field, value in (("range-min:0", 70.0), ("range-max:0", 123.456)):
        shown = boxes[field]
        assert (shown["value"], shown["unit"], shown["reads"]) == (value, unit, reads)
        _si_set(bench, "sweep", field, _typed_back(shown))
    assert _axis_of(bench) == ranged


def test_ver125_h_an_axis_over_a_variable_reads_in_the_unit_the_variable_declares(
    bench: Bench,
) -> None:
    # Its name says nothing of its unit: 150 typed for c0, in M, was stored as 150 M.
    location = bench.project.path("study", bench.name)
    body = bench.body()
    body["variables"] = {
        "c0": {"value": 0.15, "unit": "molar"},
        "salt_M": {"value": 150.0, "unit": "millimolar"},
    }
    location.write_text(yaml.safe_dump(body), encoding="utf-8")
    _crossed(bench, "0.15", "variables.c0")
    assert _fields(bench.pane("sweep"))["axis:0"]["unit"] == "M"
    box = _si_boxes(bench, "sweep")["axis:0"]
    assert (box["value"], box["unit"], box["reads"]) == ("150", "mol m\u207b\u00b3", "mol/m^3")
    _si_set(bench, "sweep", "axis:0", "150 mol/m^3, 300 mM")
    assert _axis_of(bench)["values"] == [0.15, 0.3]
    _si_set(bench, "sweep", "axis-form:0", "linear")
    _si_set(bench, "sweep", "axis-stop:0", "450 mol/m^3")
    assert _axis_of(bench)["generate"]["stop"] == 0.45
    with pytest.raises(InvalidValueError, match="is shown in mol m"):
        _si_set(bench, "sweep", "axis-stop:0", 450)
    points = cast(
        "dict[str, Any]",
        bench.side._shown.points(Context(project=bench.project, look=SI), bench.item),
    )
    assert points["columns"][1] == "Variable c0 (mol m\u207b\u00b3)"
    assert [row[1] for row in points["rows"]] == ["150", "450"]
    _crossed(bench, "150", "variables.salt_M")
    box = _si_boxes(bench, "sweep")["axis:0"]
    assert (box["value"], box["unit"], box["reads"]) == ("150", "mol m\u207b\u00b3", "mol/m^3")
    # Stored in the unit declared, exactly: 123.456 mol m\u207b\u00b3 is 123.456 mM.
    _si_set(bench, "sweep", "axis:0", "123.456 mol/m^3, 0.3 M")
    assert _axis_of(bench)["values"] == [123.456, 300]
    assert _fields(bench.pane("sweep"))["axis:0"]["unit"] == "mM"
    form: Any = bench.side.pane(Context(project=bench.project, look=SI), bench.item, "study:setup")
    (table,) = [t for s in form["sections"] for t in s["tables"] if t["id"] == "variables"]
    said = {row["label"]: row["lines"] for row in table["rows"]}
    assert said == {name: ["150 mol m\u207b\u00b3"] for name in ("c0", "salt_M")}


def test_ver125_h_a_number_only_yaml_reads_is_refused_where_the_box_shows_another_unit(
    bench: Bench,
) -> None:
    # The page writes no unit after 1_000, which YAML reads as 1000: it was stored as 1000 M.
    _crossed(bench, "0.05, 0.15", CONCENTRATION)
    before = _axis_of(bench)
    for tool, field, text in (
        ("sweep", "axis:0", "1_000, 300 mol/m^3"),
        ("setup", CONCENTRATION, "1_000"),
    ):
        with pytest.raises(InvalidValueError, match="_000 is not a unit"):
            _si_set(bench, tool, field, text)
    assert _axis_of(bench) == before
    bench.set("sweep", field="axis:0", value="1_0, 0.3")
    assert _axis_of(bench)["values"] == [10, 0.3]


def test_ver125_f_a_refused_range_or_step_of_a_sweep_states_its_ends_as_the_boxes_do(
    bench: Bench,
) -> None:
    # The boxes hold 50 and 10: a refusal of 0.05 and 0.01 is of no number the user typed.
    _crossed(bench, "0.05, 0.15", CONCENTRATION)
    unit = "\u202fmol m\u207b\u00b3"
    bench.set("sweep", field="axis-form:0", value="linear")
    with pytest.raises(InvalidValueError, match=f"are both 50{unit}, so nothing varies"):
        _si_set(bench, "sweep", "axis-stop:0", "50 mol/m^3")
    with pytest.raises(InvalidValueError, match=r"are both 0\.05\sM, so nothing varies"):
        bench.set("sweep", field="axis-stop:0", value="0.05")
    bench.set("sweep", field="sweep-mode", value="sampled")
    with pytest.raises(InvalidValueError, match=f"minimum is 50{unit} and the maximum 10{unit}"):
        _si_set(bench, "sweep", "range-max:0", "10 mol/m^3")
    # A file written by hand: both numbers after the one path.
    file = sweep_file(bench.project, bench.name)
    body = yaml.safe_load(file.read_text(encoding="utf-8"))
    body["axes"][0]["sample"]["ranges"][CONCENTRATION] = {"min": 5, "max": 1}
    file.write_text(yaml.safe_dump(body), encoding="utf-8")
    study_logic.forget(bench.model())
    form: Any = bench.side.pane(Context(project=bench.project, look=SI), bench.item, "study:sweep")
    (note,) = [n for s in form["sections"] for n in s["notes"] if n["id"] == "refused"]
    assert f"Concentration is 5000{unit} to 1000{unit}. " in " ".join(note["lines"])


ANALYTE = "geometry.analyte.charge_e"


@pytest.mark.parametrize(
    ("path", "value", "shown"),
    [(ANALYTE, -12.0, ("aC", "aC")), (CHARGE_EDIT, -1, ("e", None))],
)
def test_ver125_h_an_analytes_charge_reads_in_aC_and_a_charge_edits_stays_in_e(
    path: str,
    value: float,
    shown: tuple[str, str | None],
) -> None:
    # A whole number of elementary charges cannot be typed exactly in coulombs.
    fields = [_field(path, "Charge", value)]
    form = ServedForm(sections=[FormSection(fields=fields)])
    assert form.shown_in(Look()) == form
    (section,) = form.shown_in(SI).model_dump(mode="json")["sections"]
    (box,) = section["fields"]
    assert (box["unit"], box["reads"]) == shown
    assert "keeps_unit" not in box
    typed = f"{box['value']:.15g} {box['reads'] or ''}"
    assert _typed(path, typed, SI) == pytest.approx(value, rel=1e-12, abs=0.0)
    if path == CHARGE_EDIT:
        assert box["value"] == value
        assert _typed(path, value, SI) == value


def test_ver125_h_a_list_with_a_bracket_is_one_expression_and_stays_as_written() -> None:
    # Its commas part a function's arguments, one of which is no concentration.
    for text in ("max(v, 2, 3)", "2 * v", "none"):
        field = FormField(id="x", label="X", kind="text", value=text, unit="M", lists=True)
        (section,) = ServedForm(sections=[FormSection(fields=[field])]).shown_in(SI).sections
        assert section.fields[0].value == text


def test_ver125_h_every_box_of_a_concentration_in_the_recorded_forms_turns_to_si() -> None:
    # Found by its case path: a box served without its unit would stay in M and say nothing.
    answers = TESTS.parent / "web" / "tests" / "answers" / "project"
    seen: dict[str, set[str]] = {}
    for location in sorted(answers.glob("*/*-form-*.json")):
        form = ServedForm.model_validate_json(location.read_text(encoding="utf-8"))
        turned = form.shown_in(SI)
        assert form.shown_in(Look()) == form
        natural, si = (_fields(each.model_dump(mode="json")) for each in (form, turned))
        for key, box in natural.items():
            path = key.removeprefix("exposed:").removesuffix(":low").removesuffix(":high")
            if study_logic.path_symbol(path) != "M" or key.endswith(":name"):
                assert si[key] == box or box["unit"] in ("M", "e"), key
                continue
            seen.setdefault(location.parent.name, set()).add(path)
            assert (box["unit"], box["reads"]) == ("M", None), (location.name, key)
            assert (si[key]["unit"], si[key]["reads"]) == ("mol m\u207b\u00b3", "mol/m^3")
            if study_logic.is_number(box["value"]):
                assert si[key]["value"] == pytest.approx(1000 * box["value"], rel=1e-14)
    assert set(seen) == {"charged-tube", "refused", "shared", "uncharged"}
    assert all(CONCENTRATION in paths for paths in seen.values()), seen
