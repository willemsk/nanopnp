"""Study's Python side over the solved project, without a browser: writes, runs, plans, follows."""

from __future__ import annotations

import time
from collections.abc import Iterator
from datetime import datetime
from typing import Any

import pytest
import yaml

from nanopnp.api.project import Project
from nanopnp.gui.run_model import RunModel
from nanopnp.gui.web import study as study_logic
from nanopnp.gui.web.queue import Entry
from nanopnp.gui.web.runs import sweep_file, sweep_label
from nanopnp.gui.web.states import boot
from nanopnp.gui.web.study import StudyModel, listed_runs
from nanopnp.gui.workbench.frame import FrameSide
from nanopnp.gui.workbench.interface import Context
from nanopnp.gui.workbench.opened import Opened
from nanopnp.gui.workbench.suites.study import (
    NEW_NAME,
    NEW_UNIT,
    NEW_VALUE,
    POLL_S,
    RUN_TOPIC,
    StudySide,
)
from nanopnp.io.runs import RUN_RECORD_FILENAME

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

    def entry(self, status: str = "waiting", *, counted: bool = True) -> Entry:
        queue = self.opened.bench.queue
        entry = queue.add(f"{self.name} run", run=RunModel())
        entry.study = self.name
        entry.counted = counted
        if status != "waiting":
            queue.set(entry, status)  # type: ignore[arg-type]
        return entry

    def due(self) -> tuple[str, ...]:
        return self.opened.run_due(now=_far())

    def queue_labels(self) -> dict[int, str]:
        sent = FrameSide(self.opened, lambda: None).queue(self.context())
        assert isinstance(sent, dict)
        return {each["number"]: each["label"] for each in sent["entries"]}


def _far() -> float:
    return time.monotonic() + LATER


@pytest.fixture(scope="module")
def booted(tmp_path_factory: pytest.TempPathFactory) -> Opened:
    return Opened(boot("solved", tmp_path_factory.mktemp("study-side")))


@pytest.fixture
def bench(booted: Opened) -> Iterator[Bench]:
    held = Bench(booted)
    files = [held.project.path("study", held.name), sweep_file(held.project, held.name)]
    texts = [path.read_text(encoding="utf-8") if path.is_file() else None for path in files]
    queue = booted.bench.queue
    entries = list(queue.entries)
    yield held
    for path, text in zip(files, texts, strict=True):
        if text is None:
            path.unlink(missing_ok=True)
        else:
            path.write_text(text, encoding="utf-8")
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
    bench.set("setup", action="output:mesh_error")
    assert bench.body()["outputs"] == ["current", "mesh_error"]
    bench.set("setup", field="more", value="numerics.linear.solver")
    chosen = _fields(bench.pane("setup"))["more-value"]
    assert chosen["kind"] == "choice"
    assert [each["value"] for each in chosen["choices"]] == ["superlu", "umfpack"]
    bench.set("setup", field="more-value", value="superlu")
    assert bench.body()["numerics"]["linear"]["solver"] == "superlu"


def test_study_side_a_variable_keeps_its_unit_in_the_studys_file(bench: Bench) -> None:
    # A variable written without its unit is dimensionless, and refused at a field with one.
    bench.set("setup", field=NEW_NAME, value="gap")
    bench.set("setup", field=NEW_VALUE, value="12")
    bench.set("setup", field=NEW_UNIT, value="angstrom")
    bench.set("setup", action="add-variable")
    assert bench.body()["variables"] == {"gap": {"value": 12.0, "unit": "angstrom"}}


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
    written = datetime.fromtimestamp((records[0] / RUN_RECORD_FILENAME).stat().st_mtime)
    queued = datetime.fromtimestamp(waiting.queued)
    assert [row.name for row in rows] == [
        f"Run 2, {queued.day} {queued:%b %H:%M}",
        f"Run 1, {written.day} {written:%b %H:%M}",
    ]
    assert bench.queue_labels()[waiting.number] == f"{bench.name} run 2"
    table = bench.side.runs(bench.context(), bench.item)
    assert isinstance(table, dict)
    assert table["columns"] == ["Run", "State", "Bias", "Current", "Conductance"]
    assert [cells[0] for cells in table["rows"]] == [row.name for row in rows]
    assert table["tips"] == [None, f"Identifier {records[0].name[:12]}"]
    # An ended entry whose run wrote the record is that record's row alone.
    assert waiting.run is not None
    waiting.run.directory = records[0]
    queue.set(waiting, "done")
    assert [row.key for row in listed_runs(model, queue)] == [f"record:{records[0].name}"]
    states = bench.side.states(bench.context(), bench.item)
    assert isinstance(states, dict)
    assert states["study:runs"] == {"state": "built", "word": "solved"}
    bench.side.pick(bench.context(), bench.root, bench.name, f"entry:{waiting.number}")
    picked = bench.side.picked(model)
    assert picked is not None
    assert picked.key == f"record:{records[0].name}"


def test_study_side_names_a_run_by_one_place_in_its_queue_line_and_in_runs(bench: Bench) -> None:
    # A sweep's point is not counted, and a run ended before its record keeps its place.
    model = bench.model()
    queue = bench.opened.bench.queue
    first = bench.entry()
    point = bench.entry(counted=False)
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


def test_study_side_lists_a_run_ended_with_no_record_and_keeps_it_picked(bench: Bench) -> None:
    # Its queue line opens it, not the newest record, and the tree does not call the study solved.
    model = bench.model()
    queue = bench.opened.bench.queue
    refused = bench.entry()
    queue.set(refused, "failed", "refused")
    bench.side.shown(bench.context(), bench.root, bench.item, "study:runs", entry=refused.number)
    picked = bench.side.picked(model)
    assert picked is not None
    assert picked.key == f"entry:{refused.number}"
    table = bench.side.runs(bench.context(), bench.item)
    assert isinstance(table, dict)
    assert table["picked"] == [f"entry:{refused.number}"]
    assert table["rows"][0][1] == "failed, a check refused it"
    states = bench.side.states(bench.context(), bench.item)
    assert isinstance(states, dict)
    assert states["study:runs"] == {"state": "blocked", "word": "failed"}
    stopped = bench.entry()
    queue.drop(stopped)
    states = bench.side.states(bench.context(), bench.item)
    assert isinstance(states, dict)
    assert states["study:runs"] == {"state": "blocked", "word": "stopped"}


def test_study_side_plans_the_sweep_once_until_a_file_an_ended_entry_or_a_showing_moves(
    bench: Bench, monkeypatch: pytest.MonkeyPatch
) -> None:
    made = []
    plan = study_logic._plan

    def counted(model: StudyModel) -> Any:  # noqa: ANN401 - a Planned
        made.append(model.name)
        return plan(model)

    monkeypatch.setattr(study_logic, "_plan", counted)
    study_logic.forget(bench.model())
    bench.pane("sweep")
    bench.side.points(bench.context(), bench.name)
    assert len(made) == 1
    location = sweep_file(bench.project, bench.name)
    location.write_text(location.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    bench.side.points(bench.context(), bench.name)
    assert len(made) == 2
    bench.entry("done")
    bench.pane("sweep")
    assert len(made) == 3
    bench.side.shown(bench.context(), bench.root, bench.item, "study:sweep")
    bench.pane("sweep")
    assert len(made) == 4


def test_study_side_follows_a_running_entrys_newton_steps_and_names_nothing_once_it_ended(
    bench: Bench,
) -> None:
    ended = bench.entry("done")
    bench.side.shown(bench.context(), bench.root, bench.item, "study:runs")
    assert bench.due() == ()
    waiting = bench.entry()
    queue = bench.opened.bench.queue
    queue.set(waiting, "running")
    assert waiting.run is not None
    convergence = waiting.run.convergence
    convergence.rung("4-ramp", stage=4, index=0, total=2, reporting=True, tolerance=1e-6)
    bench.side.shown(bench.context(), bench.root, bench.item, "study:runs", entry=waiting.number)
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
    picked = bench.side.picked(bench.model())
    assert picked is not None
    assert picked.key == f"entry:{entry.number}"
    states = bench.side.states(bench.context(), bench.item)
    assert isinstance(states, dict)
    assert states["study:runs"] == {"state": "building", "word": "waiting"}
    queue.drop(entry)
    assert bench.due() == (RUN_TOPIC,)


def test_study_side_charge_maps_box_asks_only_where_the_pairing_differs(bench: Bench) -> None:
    def charge() -> dict[str, Any]:
        found = bench.side.graph(bench.context(), bench.name)
        assert isinstance(found, dict)
        return next(box for box in found["boxes"] if box["id"] == "charge")

    assert charge()["question"] == ""
    continuum = bench.project.items("continuum")[0]
    molecular = bench.project.items("molecular")[0]
    # A second molecular model, which the project keeps: the module's last test makes it.
    bench.project.models.derive("molecular", molecular, "other", {})
    try:
        bench.project.models.set_built_with(continuum, "other")
        assert "other" in charge()["question"]
        answer = bench.side.open(bench.context(), bench.root, bench.name, "charge")
        assert answer == {"select": f"continuum/{continuum}", "tool": "meso:charge"}
        assert bench.project.models.molecular_for(continuum) == molecular
        assert charge()["question"] == ""
    finally:
        bench.project.models.set_built_with(continuum, None)
