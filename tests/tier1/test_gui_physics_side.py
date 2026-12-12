"""Physics' Python side over the charged tube's project, without a browser: forms, writes, reads."""

from __future__ import annotations

import json
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

import pytest
import yaml

from nanopnp.api.project import Project
from nanopnp.gui.web import physics
from nanopnp.gui.web.physics import MODEL, NAMES, PERMITTIVITIES, SPECIES, PhysicsModel
from nanopnp.gui.web.screens import SUITES
from nanopnp.gui.web.states import boot
from nanopnp.gui.workbench.interface import Arrays, Context
from nanopnp.gui.workbench.opened import Opened
from nanopnp.gui.workbench.suites import SIDES
from nanopnp.gui.workbench.suites.physics import TOPIC, PhysicsSide
from nanopnp.io.switches import SWITCHES
from nanopnp.physics.registry import declaration

TOOLS = next(suite for suite in SUITES if suite.id == "physics").tools
ROWS = (PERMITTIVITIES, NAMES)
"""The paths whose value is a table: each key is a row of its own field."""
GROUND = "boundary_conditions.ground"
REFUSED_PAIR = (("numerics.log_variables", True), ("physics.dielectric_gradient_forces", True))
"""Two switches the model's own records refuse together: saved, and the shown study's problem."""


class Bench:
    def __init__(self, opened: Opened) -> None:
        self.opened = opened
        self.side = PhysicsSide(opened)
        project = opened.project
        assert project is not None
        self.project: Project = project
        self.name = project.items("physics")[0]
        self.item = f"physics/{self.name}"
        self.root = str(project.root)

    def context(self) -> Context:
        return Context(project=self.project)

    def pane(self, tool: str) -> dict[str, Any]:
        form = self.side.pane(self.context(), self.item, f"physics:{tool}")
        assert isinstance(form, dict)
        return form

    def set(self, tool: str, **values: Any) -> Context:  # noqa: ANN401 - a form's value
        context = self.context()
        self.side.set(context, self.root, self.item, f"physics:{tool}", **values)
        return context

    def body(self) -> dict[str, Any]:
        loaded = yaml.safe_load(self.project.path("physics", self.name).read_text(encoding="utf-8"))
        assert isinstance(loaded, dict)
        return loaded

    def model(self) -> PhysicsModel:
        return PhysicsModel(self.project, self.name, self.opened.bench.queue)


@pytest.fixture(scope="module")
def booted(tmp_path_factory: pytest.TempPathFactory) -> Opened:
    return Opened(boot("charged-tube", tmp_path_factory.mktemp("side")))


@pytest.fixture
def bench(booted: Opened) -> Iterator[Bench]:
    held = Bench(booted)
    location = held.project.path("physics", held.name)
    text = location.read_text(encoding="utf-8")
    yield held
    location.write_text(text, encoding="utf-8")
    held.model().forget()


def _fields(form: dict[str, Any]) -> list[dict[str, Any]]:
    found = []
    for section in form["sections"]:
        found += section["fields"]
        for table in section["tables"]:
            for row in table["rows"]:
                found += row["fields"]
    return found


def _notes(form: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {note["id"]: note for section in form["sections"] for note in section["notes"]}


def _expected(model: PhysicsModel, path: str) -> object:
    shown = model.shown(path)
    if path == SPECIES:
        return model.ions()
    if isinstance(shown, bool):
        return shown
    if isinstance(shown, int | float):
        return shown
    return None if shown is None else str(shown)


def test_physics_side_every_tool_path_is_one_field_of_its_form_holding_the_models_value(
    bench: Bench,
) -> None:
    model = bench.model()
    resolved = model.resolved()
    assert resolved is not None
    idealised = resolved.document.geometry.pore is not None
    for tool in TOOLS:
        fields = _fields(bench.pane(tool.id))
        ids = [field["id"] for field in fields]
        by_id = {field["id"]: field for field in fields}
        for path in (*tool.fields, *tool.parts, *tool.conditional):
            if path in tool.conditional and not idealised:
                # A wall charge is read beside an idealised pore alone.
                assert path not in ids, path
                continue
            if path in ROWS:
                rows = [each for each in ids if each.startswith(f"{path}.")]
                assert rows, path
                assert len(rows) == len(set(rows)), path
                held = model.shown(path)
                for row in rows:
                    key = row.removeprefix(f"{path}.")
                    want = held.get(key) if isinstance(held, dict) else None
                    assert by_id[row]["value"] == want, row
                continue
            assert ids.count(path) == 1, (tool.id, path)
            assert by_id[path]["value"] == _expected(model, path), (tool.id, path)


def test_physics_side_a_set_value_is_in_the_models_file_and_a_reset_removes_it(
    bench: Bench,
) -> None:
    named = bench.set("conditions", field=GROUND, value="trans")
    assert bench.body()["boundary_conditions"]["ground"] == "trans"
    assert {TOPIC, "frame:changes", "frame:problems"} <= set(named.topics)
    (field,) = [each for each in _fields(bench.pane("conditions")) if each["id"] == GROUND]
    assert (field["value"], field["changed"], field["resets"]) == ("trans", "value", True)
    bench.set("conditions", field=GROUND, reset=True)
    assert "ground" not in bench.body().get("boundary_conditions", {})
    (field,) = [each for each in _fields(bench.pane("conditions")) if each["id"] == GROUND]
    assert (field["value"], field["changed"], field["resets"]) == ("cis", None, False)


def test_physics_side_a_change_of_model_then_undo_leaves_the_file_as_it_was(bench: Bench) -> None:
    before = bench.body()
    bench.set("equations", field=MODEL, value="pnp")
    assert bench.body()["physics"]["model"] == "pnp"
    note = _notes(bench.pane("equations"))["chosen"]
    assert [action["id"] for action in note["actions"]] == ["undo", "dismiss"]
    bench.set("equations", action="undo")
    assert bench.body() == before
    assert "chosen" not in _notes(bench.pane("equations"))


def test_physics_side_with_pnp_each_switch_the_model_holds_is_held(bench: Bench) -> None:
    bench.set("equations", field=MODEL, value="pnp")
    honoured = declaration("pnp").switches
    fields = {field["id"]: field for field in _fields(bench.pane("equations"))}
    model = bench.model()
    for record in SWITCHES:
        fixed = honoured[record.name]
        if len(fixed) == 1 and bool(model.shown(record.path)) == fixed[0]:
            assert fields[record.path]["held"], record.path


def test_physics_side_a_refused_pair_of_switches_is_the_notes_problem_and_stays_in_the_file(
    bench: Bench,
) -> None:
    for path, value in REFUSED_PAIR:
        bench.set("equations", field=path, value=value)
    body = bench.body()
    for path, value in REFUSED_PAIR:
        section, leaf = path.split(".")
        assert body[section][leaf] is value, path
    form = bench.pane("equations")
    assert _notes(form)["problem"]["tone"] == "error"
    model = bench.model()
    found = model.problem()
    assert found is not None
    path = model.card(found).path
    assert path in dict(REFUSED_PAIR)
    refused = [(field["id"], field["tone"]) for field in _fields(form) if field["refusal"]]
    assert refused == [(path, "blocks")]

    # The study refuses its model: the map draws the region alone, with no boundary's role.
    scene = bench.side.conditions(bench.context(), bench.name)
    assert isinstance(scene, Arrays)
    layers = scene.head["layers"]
    assert any(layer["kind"] == "regions" for layer in layers)
    assert not any(layer["id"].startswith("role-") for layer in layers)


def test_physics_side_each_read_resolves_the_shown_case_once(
    bench: Bench, monkeypatch: pytest.MonkeyPatch
) -> None:
    calls: list[Path | None] = []
    original = physics.resolve

    def counted(*args: Any, **kwargs: Any) -> Any:  # noqa: ANN401 - resolve's own
        calls.append(kwargs.get("base"))
        return original(*args, **kwargs)

    monkeypatch.setattr(physics, "resolve", counted)
    context, name = bench.context(), bench.name
    reads: dict[str, Callable[[], object]] = {
        **{f"pane {tool.id}": lambda t=tool.id: bench.pane(t) for tool in TOOLS},
        "equations": lambda: bench.side.equations(context, name),
        "electrolyte": lambda: bench.side.electrolyte(context, name),
        "conditions": lambda: bench.side.conditions(context, name),
        "names": lambda: bench.side.names(context, name),
    }
    for read, call in reads.items():
        calls.clear()
        call()
        assert len(calls) == 1, read


def _exposed_rows(opened: Opened, kind: str) -> list[dict[str, Any]]:
    side = SIDES[kind](opened)
    project = opened.project
    assert project is not None
    item = f"{kind}/{project.items(kind)[0]}"
    form = side.pane(Context(project=project), item, f"{kind}:exposed")
    assert isinstance(form, dict)
    return [
        row
        for section in form["sections"]
        for table in section["tables"]
        if table["id"] == "exposed"
        for row in table["rows"]
    ]


def _stop_asks_first(opened: Opened, kind: str) -> None:
    rows = _exposed_rows(opened, kind)
    assert rows, kind
    for row in rows:
        (stop,) = (each for each in row["actions"] if each["label"] == "Stop exposing")
        assert stop["confirm"], (kind, row["id"])


def test_physics_side_stop_exposing_asks_first_in_physics(booted: Opened) -> None:
    # A press that stops exposing at once takes the value out of every study's list unasked.
    _stop_asks_first(booted, "physics")


def test_physics_side_stop_exposing_asks_first_in_continuum(booted: Opened) -> None:
    _stop_asks_first(booted, "continuum")


def test_physics_side_stop_exposing_asks_first_in_molecular(booted: Opened) -> None:
    _stop_asks_first(booted, "molecular")


def test_physics_side_an_exposed_value_with_no_range_reads_no_limit_set(booted: Opened) -> None:
    # "any" read as a value a user may type, not as an end left unset.
    row = next(
        row for row in _exposed_rows(booted, "physics") if row["id"] == "boundary_conditions.bias_V"
    )
    ends = [field for field in row["fields"] if field["id"].endswith((":low", ":high"))]
    assert [(field["value"], field["hint"]) for field in ends] == [
        (None, "no limit set"),
        (None, "no limit set"),
    ]
    side = PhysicsSide(booted)
    scene = side.exposed(Context(project=booted.project), booted.project.items("physics")[0])
    assert isinstance(scene, dict)
    assert any("no limit set" in json.dumps(row) for row in scene["rows"])
