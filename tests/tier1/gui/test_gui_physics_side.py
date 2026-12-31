"""Physics' Python side over the charged tube's project, without a browser: forms, writes, reads."""

from __future__ import annotations

import math
import shutil
from collections.abc import Callable, Iterator
from dataclasses import replace
from functools import partial
from pathlib import Path
from typing import Any

import pytest
import yaml

from nanopnp.api.project import Project
from nanopnp.core.errors import InvalidValueError, listed
from nanopnp.core.paths import correction_file
from nanopnp.gui.web.fields import FIELDS, label_of
from nanopnp.gui.web.physics import (
    MODEL,
    NAMES,
    PARAMETERS,
    PERMITTIVITIES,
    SPECIES,
    PhysicsModel,
)
from nanopnp.gui.web.physics import model as physics_model
from nanopnp.gui.web.plane import electrolyte_chart
from nanopnp.gui.web.screens import SUITES
from nanopnp.gui.web.study import StudyModel, value_run
from nanopnp.gui.workbench.frame import FrameSide
from nanopnp.gui.workbench.history import Step
from nanopnp.gui.workbench.interface import Arrays, Context, Look
from nanopnp.gui.workbench.opened import Opened
from nanopnp.gui.workbench.states import boot
from nanopnp.gui.workbench.suites.physics import TOPIC, PhysicsSide
from nanopnp.io.defaults import VALIDATED_CORRECTIONS
from nanopnp.io.switches import SWITCHES
from nanopnp.materials.corrections import load_corrections
from nanopnp.physics.registry import (
    MODELS,
    TERMS_PATH,
    composes,
    controls,
    declaration,
    terms_in_force,
)
from nanopnp.physics.terms import written
from nanopnp.plot.data import mesh_of
from tests.gui.gui_heard import Call, formed, redrawn
from tests.tier1.pipeline.test_extensions import (
    PACKAGE,
    VERSION,
    _added,
    _declared,
    isolated,  # noqa: F401
)

TOOLS = next(suite for suite in SUITES if suite.id == "physics").tools
ROWS = (PERMITTIVITIES, NAMES)
"""The paths whose value is a table: each key is a row of its own field."""
GROUND = "boundary_conditions.ground"
REFUSED_PAIR = (("numerics.log_variables", True), ("physics.dielectric_gradient_forces", True))
"""Two switches the model's own records refuse together: saved, and the shown study's problem."""
MOVED = tuple(record.path for record in SWITCHES if record.terms)
"""The switches of terms, each set at its equation and not in the form."""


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

    def recorded(self, tool: str, **values: Any) -> Step | None:  # noqa: ANN401 - a form's value
        history = self.opened.history()
        assert history is not None
        context = self.context()
        with history.recording(context, {"item": self.item, **values}) as recording:
            self.side.set(context, self.root, self.item, f"physics:{tool}", **values)
        return recording.kept

    def undo(self) -> Step | None:
        history = self.opened.history()
        assert history is not None
        return history.undo(self.opened, self.context())

    def redo(self) -> Step | None:
        history = self.opened.history()
        assert history is not None
        return history.redo(self.opened, self.context())

    def leaf(self, path: str) -> object:
        cursor: Any = self.body()
        for part in path.split("."):
            if not isinstance(cursor, dict) or part not in cursor:
                return None
            cursor = cursor[part]
        return cursor


@pytest.fixture(scope="module")
def booted(tmp_path_factory: pytest.TempPathFactory) -> Opened:
    return Opened(boot("charged-tube", tmp_path_factory.mktemp("side")))


@pytest.fixture
def bench(booted: Opened) -> Iterator[Bench]:
    held = Bench(booted)
    location = held.project.path("physics", held.name)
    # By its bytes: text written on Windows ends its lines with CRLF, and a save ends them with LF.
    before = location.read_bytes()
    inputs = held.project.root / "inputs"
    kept = {path: path.read_bytes() for path in inputs.iterdir()}
    yield held
    location.write_bytes(before)
    held.model().forget()
    # A set cloned or added, or a text saved, is put back: the module shares the project.
    for path in inputs.iterdir():
        if path not in kept:
            path.unlink()
    for path, data in kept.items():
        path.write_bytes(data)
    history = booted.history()
    assert history is not None
    history.clear()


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
    base, _, part = path.rpartition(".")
    if part in ("concentration", "wall") and model.shown(f"{base}.model") == "none":
        # Beside none no part applies: each is drawn off, whatever the file holds.
        return False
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
            if path in (TERMS_PATH, *MOVED):
                # The chips of the equations' view are its control, so no field shows it.
                assert path not in ids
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


def test_ver116_p_a_permittivity_typed_as_text_stands_in_the_file_as_a_number(
    bench: Bench,
) -> None:
    # A number box sends the text typed; the solids' table once refused every such text.
    protein = f"{PERMITTIVITIES}.protein"
    bench.set("conditions", field=protein, value="4")
    written = bench.body()["physics"]["solid_permittivities"]
    assert written["protein"] == 4.0
    assert isinstance(written["protein"], float)
    kept = bench.project.path("physics", bench.name).read_bytes()
    # The schema's refusal of the value, not the text's.
    with pytest.raises(InvalidValueError, match="Value > 0"):
        bench.set("conditions", field=protein, value="-2")
    assert bench.project.path("physics", bench.name).read_bytes() == kept


def test_physics_side_a_change_of_model_then_undo_leaves_the_file_as_it_was(bench: Bench) -> None:
    before = bench.body()
    bench.set("equations", field=MODEL, value="pnp")
    assert bench.body()["physics"]["model"] == "pnp"
    note = _notes(bench.pane("equations"))["chosen"]
    assert [action["id"] for action in note["actions"]] == ["undo", "dismiss"]
    bench.set("equations", action="undo")
    assert bench.body() == before
    assert "chosen" not in _notes(bench.pane("equations"))


def test_physics_side_another_model_is_written_as_the_library_chooses_it_and_undone_byte_for_byte(
    bench: Bench, tmp_path: Path
) -> None:
    before = bench.project.path("physics", bench.name).read_bytes()
    copy = tmp_path / "copy"
    shutil.copytree(bench.root, copy, ignore=shutil.ignore_patterns("store", "runs"))
    project = Project.open(copy)
    earlier = project.models.choose_physics(bench.name, "pnp")
    assert MODEL in earlier
    bench.set("equations", field=MODEL, value="pnp")
    expected = yaml.safe_load(project.path("physics", bench.name).read_text(encoding="utf-8"))
    assert bench.body() == expected
    bench.set("equations", action="undo")
    assert bench.project.path("physics", bench.name).read_bytes() == before


def test_ver129_a_with_pnp_each_switch_the_model_holds_is_fixed_with_its_reason(
    bench: Bench,
) -> None:
    bench.set("equations", field=MODEL, value="pnp")
    honoured = declaration("pnp").switches
    chips = _switches(_scene(bench))
    model = bench.model()
    held = [r for r in SWITCHES if r.terms and len(honoured[r.name]) == 1]
    assert held
    for record in held:
        assert bool(model.shown(record.path)) == honoured[record.name][0], record.path
        block, chip = chips[record.path]
        assert (block, chip["state"], chip["write"]) == ("Momentum", "fixed", None), record.path
        assert chip["why"] and not chip["switch"]["on"], record.path


def test_physics_side_a_word_in_the_continuum_models_file_is_said_as_what_the_value_takes(
    bench: Bench,
) -> None:
    # The library's words offer an expression and an override; what is needed is a length.
    location = bench.project.path("continuum", bench.project.items("continuum")[0])
    before = location.read_bytes()
    body = yaml.safe_load(before)
    body["geometry"]["reservoir"]["radius_nm"] = "wide"
    location.write_text(yaml.safe_dump(body), encoding="utf-8")
    try:
        note = _notes(bench.pane("equations"))["problem"]
    finally:
        location.write_bytes(before)
    (line, *rest) = note["lines"]
    assert "“wide”" in line and "a length in nm" in line and rest == []
    # With no link the note names a value that no field of this form holds.
    assert note["title"] == "Study blocked"
    (link,) = note["actions"]
    assert link["label"] == "Go to Reservoir radius"
    assert link["command"] == "app:show-field"
    item = f"continuum/{location.stem}"
    assert link["args"] == {"item": item, "path": "geometry.reservoir.radius_nm"}


def test_ver125_f_a_word_in_place_of_a_concentration_is_told_the_unit_shown(bench: Bench) -> None:
    # Told to type a concentration in M beside a box in mol m⁻³, the user types a thousandth.
    location = bench.project.path("physics", bench.name)
    before = location.read_bytes()
    body = yaml.safe_load(before)
    body["electrolyte"]["concentration_M"] = "wide"
    location.write_text(yaml.safe_dump(body), encoding="utf-8")
    said = {}
    try:
        for look in (Look(), Look(units="si")):
            context = Context(project=bench.project, look=look)
            form: Any = bench.side.pane(context, bench.item, "physics:electrolyte")
            fields = {each["id"]: each for part in form["sections"] for each in part["fields"]}
            said[look.units] = fields["electrolyte.concentration_M"]["refusal"]
    finally:
        location.write_bytes(before)
    assert "Enter a concentration in M to replace it." in said["natural"]
    assert said["si"] == said["natural"].replace("in M to", "in mol m⁻³ to")


def test_physics_side_a_value_of_a_model_outside_the_project_is_said_with_its_file(
    bench: Bench, tmp_path: Path
) -> None:
    # Named by its path alone, the value has no form here and nothing says where to correct it.
    own = bench.project.path("continuum", bench.project.items("continuum")[0])
    outside = tmp_path / own.name
    body = yaml.safe_load(own.read_bytes())
    body["geometry"].setdefault("membrane", {})["thickness_nm"] = -5
    outside.write_text(yaml.safe_dump(body), encoding="utf-8")
    location = _study_file(bench)
    before = location.read_bytes()
    study = yaml.safe_load(before)
    study["models"]["continuum"] = str(outside)
    location.write_text(yaml.safe_dump(study), encoding="utf-8")
    try:
        note = _notes(bench.pane("equations"))["problem"]
    finally:
        location.write_bytes(before)
    (line,) = note["lines"]
    assert "It must be > 0 nm." in line and str(outside) in line and not note.get("actions")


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


def test_physics_side_the_problems_list_names_the_refused_pairs_field_and_the_model_it_is_in(
    bench: Bench,
) -> None:
    for path, value in REFUSED_PAIR:
        bench.set("equations", field=path, value=value)
    listed = FrameSide(bench.opened, lambda: None).problems(bench.context())
    first = {name: listed[0][name] for name in ("path", "label", "suite", "target")}
    assert first["path"] in dict(REFUSED_PAIR)
    assert first == {
        "path": first["path"],
        "label": FIELDS[first["path"]].label,
        "suite": "physics",
        "target": bench.item,
    }


def test_physics_side_each_read_resolves_the_shown_case_once(
    bench: Bench, monkeypatch: pytest.MonkeyPatch
) -> None:
    calls: list[Path | None] = []
    original = physics_model.resolve

    def counted(*args: Any, **kwargs: Any) -> Any:  # noqa: ANN401 - resolve's own
        calls.append(kwargs.get("base"))
        return original(*args, **kwargs)

    monkeypatch.setattr(physics_model, "resolve", counted)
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


SHIPPED = "willems2020_nacl"
CORRECTIONS = "electrolyte.corrections"
COPY = "../../inputs/willems2020_nacl-copy.yaml"
"""The path by which the model names the first clone of the shipped set."""


def _model_of(name: str) -> str:
    return f"{CORRECTIONS}.{name}.model"


def _sections(form: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {section["title"]: section for section in form["sections"] if section["title"]}


def _table(form: dict[str, Any], table_id: str) -> dict[str, Any]:
    (found,) = [
        table
        for section in form["sections"]
        for table in section["tables"]
        if table["id"] == table_id
    ]
    return found


def test_ver118_g_a_clone_copies_the_set_but_its_name_and_moves_its_corrections_in_one_step(
    bench: Bench,
) -> None:
    # A clone that left a correction on the shipped name would read base values from one file
    # and fits from another.
    named = {_model_of("diffusivity"): SHIPPED, _model_of("viscosity"): SHIPPED}
    bench.project.models.set_values("physics", bench.name, named)
    before = bench.project.path("physics", bench.name).read_bytes()
    step = bench.recorded("electrolyte", action="clone")
    copy = bench.project.root / "inputs" / "willems2020_nacl-copy.yaml"
    source = correction_file(SHIPPED).read_bytes().splitlines(keepends=True)
    cloned = copy.read_bytes().splitlines(keepends=True)
    differing = [k for k, (a, b) in enumerate(zip(source, cloned, strict=True)) if a != b]
    assert len(differing) == 1
    assert cloned[differing[0]] == b"name: willems2020_nacl-copy\n"
    assert source[differing[0]].startswith(b"name: ")
    assert bench.leaf("electrolyte.parameters") == COPY
    assert bench.leaf(_model_of("diffusivity")) == COPY
    assert bench.leaf(_model_of("viscosity")) == COPY
    assert load_corrections(copy).name == "willems2020_nacl-copy"
    assert step is not None
    assert list(step.files) == [bench.project.path("physics", bench.name)]
    assert bench.undo() == step
    assert bench.project.path("physics", bench.name).read_bytes() == before
    assert copy.is_file()


def test_ver118_g_a_second_clone_takes_the_next_free_name(bench: Bench) -> None:
    bench.set("electrolyte", action="clone")
    bench.set("electrolyte", field="electrolyte.parameters", reset=True)
    bench.set("electrolyte", action="clone")
    assert bench.leaf("electrolyte.parameters") == "../../inputs/willems2020_nacl-copy-2.yaml"


def test_ver118_g_a_saved_text_stands_byte_for_byte_and_is_one_step_undone_byte_for_byte(
    bench: Bench,
) -> None:
    bench.set("electrolyte", action="clone")
    copy = bench.project.root / "inputs" / "willems2020_nacl-copy.yaml"
    before = copy.read_bytes()
    (text,) = [f for f in _fields(bench.pane("electrolyte")) if f["id"] == "parameters-text"]
    assert text["kind"] == "code"
    assert text["value"].encode("utf-8") == before
    edited = before.decode("utf-8").replace("temperature_K: 298.15", "temperature_K: 300.0")
    edited += "# edited in the workbench\n"
    step = bench.recorded("electrolyte", field="parameters-text", value=edited)
    assert copy.read_bytes() == edited.encode("utf-8")
    assert load_corrections(copy).temperature_K == 300.0
    assert step is not None
    assert list(step.files) == [copy]
    assert bench.undo() == step
    assert copy.read_bytes() == before
    assert bench.redo() == step
    assert copy.read_bytes() == edited.encode("utf-8")


@pytest.mark.parametrize(
    ("change", "words"),
    [
        (("temperature_K: 298.15", "temperature_K: hot"), "temperature_K"),
        (("species:", "species: ["), "not YAML"),
    ],
)
def test_ver118_g_a_text_the_reader_refuses_leaves_the_file(
    bench: Bench, change: tuple[str, str], words: str
) -> None:
    bench.set("electrolyte", action="clone")
    copy = bench.project.root / "inputs" / "willems2020_nacl-copy.yaml"
    before = copy.read_bytes()
    refused = before.decode("utf-8").replace(*change)
    with pytest.raises(InvalidValueError, match=words):
        bench.set("electrolyte", field="parameters-text", value=refused)
    assert copy.read_bytes() == before


def test_ver118_g_the_sets_choice_lists_the_projects_own_by_its_stem(bench: Bench) -> None:
    bench.set("electrolyte", action="clone")
    (chosen,) = [
        f for f in _fields(bench.pane("electrolyte")) if f["id"] == "electrolyte.parameters"
    ]
    assert {choice["value"]: choice["label"] for choice in chosen["choices"]} == {
        SHIPPED: "willems2020 nacl",
        COPY: "willems2020_nacl-copy",
    }
    (model,) = [f for f in _fields(bench.pane("electrolyte")) if f["id"] == _model_of("mobility")]
    assert COPY in [choice["value"] for choice in model["choices"]]


def test_ver118_g_a_set_added_from_a_file_is_copied_into_the_inputs_and_chosen(
    bench: Bench, tmp_path: Path
) -> None:
    own = tmp_path / "mine.yaml"
    own.write_bytes(correction_file(SHIPPED).read_bytes())
    bench.set("electrolyte", field="parameters-file", value=str(own))
    assert (bench.project.root / "inputs" / "mine.yaml").read_bytes() == own.read_bytes()
    assert bench.leaf("electrolyte.parameters") == "../../inputs/mine.yaml"
    other = tmp_path / "other.yaml"
    other.write_text("schema: nanopnp/corrections/v0.5\n", encoding="utf-8")
    with pytest.raises(InvalidValueError):
        bench.set("electrolyte", field="parameters-file", value=str(other))
    assert not (bench.project.root / "inputs" / "other.yaml").exists()


def test_ver118_h_the_sets_summary_holds_the_files_values_in_the_servers_text(
    bench: Bench,
) -> None:
    # A set gives its numbers, so none is written with zeros the file does not hold.
    text = partial(Look().text, exact=True)
    document = load_corrections(SHIPPED)
    table = _table(bench.pane("electrolyte"), "parameter-set")
    assert (table["folds"], table["folded"]) == (True, True)
    rows = {row["id"]: row["lines"] for row in table["rows"]}
    sodium = document.species["Na+"]
    assert rows["species-Na+"] == [
        "z = +1",
        f"D\u2070 = {text(sodium.diffusivity.D0, 'm\u00b2/s')}",
        f"\u03bc\u2070 = {text(sodium.mobility.mu0, 'm\u00b2/(V s)')}",
        f"Steric diameter = {text(sodium.steric_diameter_nm, 'nm')}",
    ]
    assert rows["species-Cl-"][0] == "z = \u22121"
    solvent = document.solvent
    assert rows["solvent"] == [
        f"\u03b7\u2070 = {text(solvent.viscosity.eta0, 'Pa s')}",
        f"\u03c1\u2070 = {text(solvent.density.rho0, 'kg/m\u00b3')}",
        f"\u03b5\u1d63\u2070 = {text(solvent.permittivity.eps_r0, '')}",
        f"Steric diameter = {text(solvent.water_steric_diameter_nm, 'nm')}",
    ]
    assert rows["temperature"] == [text(document.temperature_K, "K")]
    low, high = document.concentration_validity_M
    assert rows["range"] == [f"{text(low, 'M')} to {text(high, 'M')}"]
    assert rows["solids"] == [
        f"protein {text(document.dielectrics.protein, '')}",
        f"membrane {text(document.dielectrics.membrane, '')}",
    ]


def test_ver118_h_each_preset_sets_every_correction_the_model_reads_in_one_step(
    bench: Bench,
) -> None:
    bench.set("equations", field=MODEL, value="pnp")
    step = bench.recorded("electrolyte", action="preset:all")
    assert step is not None
    read = ("diffusivity", "mobility", "permittivity")
    for name in read:
        assert bench.leaf(_model_of(name)) == SHIPPED, name
    # pnp reads neither the viscosity's nor the density's correction: neither is set.
    for name in ("viscosity", "density"):
        assert bench.leaf(_model_of(name)) is None, name
    assert bench.leaf(f"{CORRECTIONS}.steric.model") == "borukhov"
    step = bench.recorded("electrolyte", action="preset:none")
    assert step is not None
    for name in (*read, "steric"):
        assert bench.leaf(_model_of(name)) in (None, "none"), name


def test_ver119_d_a_correction_switched_off_on_a_fork_is_off_where_its_source_has_it_on(
    bench: Bench,
) -> None:
    # A default written by leaving the value out would read the source's correction again.
    models, name = bench.project.models, "plain"
    corrected = (*(_model_of(each) for each in ("diffusivity", "viscosity")), PARAMETERS)
    models.choose_physics(bench.name, "epnp-ns")
    models.set_values("physics", bench.name, dict.fromkeys(corrected, SHIPPED))
    temperature = "electrolyte.temperature_K"
    models.set_value("physics", bench.name, temperature, 310.0)
    models.fork("physics", bench.name, name)
    fork = Bench(bench.opened)
    fork.name, fork.item = name, f"physics/{name}"
    try:
        fork.set("electrolyte", action="preset:none")
        for each in ("diffusivity", "viscosity"):
            assert fork.model().own(_model_of(each)) == "none", each
        fork.set("electrolyte", field=temperature, reset=True)
        assert fork.model().own(temperature) == 298.15

        trans = "electrolyte.trans_concentration_M"
        models.set_value("physics", bench.name, trans, 0.5)
        fork.set("equations", field=MODEL, value="poisson")
        assert fork.model().own(trans) is None
        fork.set("equations", action="undo")
        assert fork.model().own(trans) == 0.5
    finally:
        fork.model().forget()
        models.delete("physics", name)


def test_ver120_g_a_physics_forks_own_value_follows_its_source_once_reset(bench: Bench) -> None:
    models, name = bench.project.models, "plain"
    temperature = "electrolyte.temperature_K"
    given = {"protein": 20.0, "membrane": 3.0}
    models.choose_physics(bench.name, "epnp-ns")
    models.set_values(
        "physics",
        bench.name,
        {
            temperature: 310.0,
            PERMITTIVITIES: given,
            NAMES: {"phi": "V"},
            _model_of("steric"): "none",
        },
    )
    models.fork("physics", bench.name, name)
    fork = Bench(bench.opened)
    fork.name, fork.item = name, f"physics/{name}"
    follows = fork.body()
    try:
        fork.set("electrolyte", field=temperature, value=320.0)
        fork.set("electrolyte", field=temperature, reset=True)
        assert fork.model().own(temperature) == 310.0
        fork.set("equations", field="numerics.elements.phi", value="3")
        fork.set("equations", field="numerics.elements.phi", reset=True)
        fork.set("conditions", field=f"{PERMITTIVITIES}.membrane", value=4.0)
        assert fork.model().own(PERMITTIVITIES) == {**given, "membrane": 4.0}
        fork.set("conditions", field=f"{PERMITTIVITIES}.membrane", reset=True)
        fork.set("names", field=f"{NAMES}.phi", value="U")
        fork.set("names", field=f"{NAMES}.phi", reset=True)
        assert fork.body() == follows, "every value is the source's again"
    finally:
        fork.model().forget()
        models.delete("physics", name)


def test_ver126_b_a_correction_switched_off_is_marked_and_its_reset_sets_the_validated_one(
    bench: Bench,
) -> None:
    # *No corrections* leaves the keys out, and a form offered no reset where a model holds no
    # value, so the six stood off with no mark and no way back.
    bench.project.models.choose_physics(bench.name, "epnp-ns")

    def fields() -> dict[str, dict[str, Any]]:
        drawn = _fields(bench.pane("electrolyte"))
        return {each["id"]: each for each in drawn if each["id"] in VALIDATED_CORRECTIONS}

    bench.set("electrolyte", action="preset:none")
    assert fields().keys() == VALIDATED_CORRECTIONS.keys()
    for path, field in fields().items():
        shown = (field["value"], field["changed"], field["resets"], field["default"])
        assert shown == ("none", "value", True, VALIDATED_CORRECTIONS[path]), path
        bench.set("electrolyte", field=path, reset=True)
        assert bench.leaf(path) == VALIDATED_CORRECTIONS[path]
        assert fields()[path]["changed"] is None, path
        # The value set by hand, which the schema calls its default, is as marked.
        bench.set("electrolyte", field=path, value="none")
        assert fields()[path]["changed"] == "value", path
        bench.set("electrolyte", field=path, reset=True)
        assert bench.leaf(path) == VALIDATED_CORRECTIONS[path]


def test_ver118_h_the_presets_are_held_where_the_model_reads_no_correction(bench: Bench) -> None:
    assert bench.model().shown(MODEL) == "pnp-ns"
    actions = {
        action["id"]: action
        for section in bench.pane("electrolyte")["sections"]
        for action in section["actions"]
    }
    assert actions["preset:all"]["held"]
    assert actions["preset:none"]["held"]
    before = bench.body()
    with pytest.raises(InvalidValueError, match="uses no correction"):
        bench.set("electrolyte", action="preset:all")
    assert bench.body() == before


def test_ver118_i_under_pnp_ns_exactly_the_unread_sections_fold_each_with_one_note(
    bench: Bench,
) -> None:
    assert bench.model().shown(MODEL) == "pnp-ns"
    sections = _sections(bench.pane("electrolyte"))
    folded = {title for title, section in sections.items() if section["folded"]}
    assert folded == {"Corrections", "Steric flux", "Wall distance"}
    for title in folded:
        notes = sections[title]["notes"]
        assert len(notes) == 1, title
        assert notes[0]["lines"] == [
            "pnp-ns uses none of these values. Choose another model in Equations."
        ]
    assert not sections["Parameter set"]["folds"]
    assert not sections["Electrolyte"]["folds"]
    # The diameters are read with the steric model: held with it.
    by_id = {field["id"]: field for field in sections["Steric flux"]["fields"]}
    for path in STERIC_DIAMETERS:
        assert by_id[path]["held"], path


STERIC_DIAMETERS = (
    "electrolyte.corrections.steric.a_ion_nm",
    "electrolyte.corrections.steric.a_water_nm",
)


def test_ver118_i_a_section_the_model_reads_in_part_stays_open(bench: Bench) -> None:
    bench.set("equations", field=MODEL, value="pnp")
    # pnp leaves the flow's element orders unread, but reads the others beside them.
    equations = _sections(bench.pane("equations"))
    assert not equations["Elements and stabilisation"]["folds"]
    electrolyte = _sections(bench.pane("electrolyte"))
    assert not electrolyte["Corrections"]["folds"]


def test_ver118_i_a_part_beside_none_reads_off_and_held(bench: Bench) -> None:
    bench.set("equations", field=MODEL, value="epnp-ns")
    by_id = {field["id"]: field for field in _fields(bench.pane("electrolyte"))}
    for part in ("concentration", "wall"):
        field = by_id[f"{CORRECTIONS}.density.{part}"]
        assert field["value"] is False, part
        assert field["held"] == "The correction is none, so no part of it applies.", part


def _series(bench: Bench) -> list[dict[str, Any]]:
    scene = bench.side.electrolyte(bench.context(), bench.name)
    assert isinstance(scene, dict)
    series: list[dict[str, Any]] = scene["series"]
    return series


def test_ver118_i_the_charts_curves_of_a_correction_not_applied_are_muted(bench: Bench) -> None:
    bench.set("equations", field=MODEL, value="epnp-ns")
    bench.set("electrolyte", field=_model_of("diffusivity"), value=SHIPPED)
    upper = {each["id"]: each for each in _series(bench) if each["panel"] == 0}
    assert set(upper) == {
        f"curve-0-{name}"
        for name in (
            "viscosity",
            "density",
            "permittivity",
            "diffusivity:Na+",
            "diffusivity:Cl-",
            "mobility:Na+",
            "mobility:Cl-",
        )
    }
    for key, series in upper.items():
        applied = key.startswith("curve-0-diffusivity")
        assert series["muted"] is not applied, key
        assert series["label"].endswith(", not applied") is not applied, key


def test_physics_side_the_charts_table_holds_the_librarys_chart_a_row_a_point(bench: Bench) -> None:
    bench.set("equations", field=MODEL, value="epnp-ns")
    bench.set("electrolyte", field=_model_of("diffusivity"), value=SHIPPED)
    scene = bench.side.electrolyte(bench.context(), bench.name)
    assert isinstance(scene, dict)
    resolved = bench.model().resolved()
    assert resolved is not None
    chart = electrolyte_chart(resolved.electrolyte, resolved.concentration_M, look=Look())
    if all(each.x == chart.series[0].x for each in chart.series):
        expected = [
            [x, *(each.y[k] for each in chart.series)] for k, x in enumerate(chart.series[0].x)
        ]
    else:
        expected = [
            [None, x, y] for each in chart.series for x, y in zip(each.x, each.y, strict=True)
        ]
    rows = [[cell["value"] for cell in row] for row in scene["table"]["rows"]]
    assert len(rows) == len(expected)
    for row, want in zip(rows, expected, strict=True):
        for value, wanted in zip(row, want, strict=True):
            if wanted is None or not math.isfinite(wanted):
                assert value is None
            else:
                assert value == pytest.approx(wanted, rel=1e-12, abs=0.0)


def test_ver118_i_the_wall_graph_draws_equal_curves_once_and_none_that_is_one(
    bench: Bench,
) -> None:
    # Under pnp-ns every correction is drawn from the set, muted: the ions share one wall
    # function, the viscosity has its own, and the density and permittivity have none.
    lower = [each for each in _series(bench) if each["panel"] == 1]
    labels = sorted(each["label"] for each in lower)
    assert len(lower) == 2
    ions = next(label for label in labels if "Diffusivity" in label)
    for name in (
        "Diffusivity, Na\u207a",
        "Diffusivity, Cl\u207b",
        "Mobility, Na\u207a",
        "Mobility, Cl\u207b",
    ):
        assert name in ions, name
    assert any(label.startswith("Viscosity") for label in labels)
    assert not any("Density" in label or "Permittivity" in label for label in labels)
    assert all(each["muted"] for each in lower)


SOLIDS = "physics.solid_permittivities"
BIAS = "boundary_conditions.bias_V"
PICKS = {
    "cis": GROUND,
    "trans": BIAS,
    "wall": "boundary_conditions.walls.ion_flux",
    "membrane": "boundary_conditions.walls.slip",
    "solid:membrane": f"{SOLIDS}.membrane",
    "solid:protein": f"{SOLIDS}.protein",
    "axis": None,
    "interface": None,
}
"""What each part of the charged tube's Conditions map answers when picked: the field it sets."""


def _pick(bench: Bench, part: str | None, context: Context | None = None) -> object:
    return bench.side.pick(context or bench.context(), bench.root, bench.name, part)


@pytest.mark.parametrize("part", list(PICKS))
def test_ver118_j_a_conditions_pick_answers_the_field_its_part_sets(
    bench: Bench, part: str
) -> None:
    # The charged tube grounds cis and lines its pore with a wall that is no idealised pore's.
    _pick(bench, None)
    field = PICKS[part]
    expected = None if field is None else {"item": bench.item, "field": field}
    assert _pick(bench, part) == expected


def test_ver118_j_a_solid_picked_presses_its_row_and_no_boundary(bench: Bench) -> None:
    _pick(bench, None)
    _pick(bench, "solid:membrane")
    form = bench.pane("conditions")
    solids = {row["id"]: row["pressed"] for row in _table(form, "solids")["rows"]}
    assert solids == {"protein": False, "membrane": True}
    roles = {row["id"]: row["pressed"] for row in _table(form, "roles")["rows"]}
    assert not any(roles.values())


def test_ver118_j_the_solid_and_the_boundary_named_membrane_are_told_apart(bench: Bench) -> None:
    # One id for both would answer the slip for a click inside the membrane, or the reverse.
    _pick(bench, None)
    _pick(bench, "membrane")
    form = bench.pane("conditions")
    assert {row["id"] for row in _table(form, "roles")["rows"] if row["pressed"]} == {"membrane"}
    assert not any(row["pressed"] for row in _table(form, "solids")["rows"])
    scene = bench.side.conditions(bench.context(), bench.name)
    assert isinstance(scene, Arrays)
    picks = {layer["id"]: layer.get("pick") for layer in scene.head["layers"]}
    assert picks["domain-membrane"] == "solid:membrane"
    assert picks["role-membrane"] == "membrane"


def test_ver118_j_a_click_on_the_electrolyte_picks_none(bench: Bench) -> None:
    _pick(bench, "solid:membrane")
    assert _pick(bench, "solid:electrolyte") is None
    assert bench.side.look(bench.context(), bench.model()) == (None, False)


def _study_file(bench: Bench) -> Path:
    (study,) = bench.project.items("study")
    return bench.project.path("study", study)


def test_ver118_k_names_lists_the_fields_where_the_shown_study_does_not_resolve(
    bench: Bench,
) -> None:
    # A study whose own continuum value the schema refuses forms no case: the names were blank.
    (study,) = bench.project.items("study")
    bench.set("conditions", field="shown-in", value=study)
    location = _study_file(bench)
    before = location.read_bytes()
    body = yaml.safe_load(before)
    body.setdefault("geometry", {}).setdefault("membrane", {})["thickness_nm"] = -1.0
    location.write_text(yaml.safe_dump(body, sort_keys=False), encoding="utf-8")
    try:
        assert bench.side.model(bench.context(), bench.item).resolved() is None
        scene = bench.side.names(bench.context(), bench.name)
    finally:
        location.write_bytes(before)
        bench.set("conditions", field="shown-in", value=None)
    assert isinstance(scene, dict)
    assert scene["columns"] == ["Name", "Library name", "Field", "Unit"]
    rows = {row[2]: row for row in scene["rows"]}
    assert rows["Electric potential"] == ["phi", "phi", "Electric potential", "V"]
    assert rows["Flow velocity"][:2] == ["u_r, u_z", "u_r, u_z"]
    # Units and ions as every other screen writes them: a power raised, an ion's charge too.
    assert rows["Flow velocity"][3] == "m s\u207b\u00b9"
    assert rows["Concentration of Na\u207a"][3] == "mol m\u207b\u00b3"
    assert "Current density of Cl\u207b" in rows
    assert len(scene["notes"]) == 1
    assert scene["notes"][0].startswith("The shown study is blocked with this model.")


def test_ver118_k_names_follow_the_names_table_and_list_a_vectors_components(
    bench: Bench,
) -> None:
    bench.set("names", field=f"{NAMES}.u", value="v")
    scene = bench.side.names(bench.context(), bench.name)
    assert isinstance(scene, dict)
    rows = {row[2]: row for row in scene["rows"]}
    assert rows["Flow velocity"][:2] == ["v_r, v_z", "u_r, u_z"]
    assert scene["notes"] == []


CONCENTRATION = "electrolyte.concentration_M"


def _exposed_row(bench: Bench, path: str) -> dict[str, Any]:
    (row,) = [row for row in _table(bench.pane("exposed"), "exposed")["rows"] if row["id"] == path]
    return row


@pytest.mark.parametrize(("part", "written"), [("low", [0.1, None]), ("high", [None, 2.0])])
def test_ver118_l_an_end_of_a_range_typed_alone_is_written_alone_and_read_back_open(
    bench: Bench, part: str, written: list[float | None]
) -> None:
    # A range written whole held a lone end off the file, where no study or sweep could read it.
    bench.set("exposed", field="expose", value=CONCENTRATION)
    bench.set("exposed", field=f"exposed:{CONCENTRATION}:{part}", value=written[part == "high"])
    (entry,) = [each for each in bench.body()["exposes"] if each["path"] == CONCENTRATION]
    assert entry["range"] == written
    by_id = {field["id"]: field for field in _exposed_row(bench, CONCENTRATION)["fields"]}
    for end, value in zip(("low", "high"), written, strict=True):
        assert by_id[f"exposed:{CONCENTRATION}:{end}"]["value"] == value, end


def test_ver118_l_both_ends_cleared_write_no_range(bench: Bench) -> None:
    bench.set("exposed", field="expose", value=CONCENTRATION)
    bench.set("exposed", field=f"exposed:{CONCENTRATION}:low", value=0.1)
    bench.set("exposed", field=f"exposed:{CONCENTRATION}:low", value=None)
    (entry,) = [each for each in bench.body()["exposes"] if each["path"] == CONCENTRATION]
    assert "range" not in entry


@pytest.mark.parametrize(
    ("path", "unit"),
    [
        (CONCENTRATION, "M"),
        (BIAS, "V"),
        ("electrolyte.temperature_K", "K"),
        ("boundary_conditions.wall_charge_C_m2", "C/m\u00b2"),
    ],
)
def test_ver118_l_each_exposed_unit_is_its_fields_symbol(
    bench: Bench, path: str, unit: str
) -> None:
    # A unit named in words, as pint's "nanometer" was, shows a word where a symbol belongs.
    bench.set("exposed", field="expose", value=path)
    by_id = {field["id"]: field for field in _exposed_row(bench, path)["fields"]}
    assert by_id[f"exposed:{path}:high"]["unit"] == unit
    scene = bench.side.exposed(bench.context(), bench.name)
    assert isinstance(scene, dict)
    (row,) = [row for row in scene["rows"] if row[1] == path.rpartition(".")[2]]
    assert row[3] == unit


def test_physics_side_a_value_exposed_takes_its_leafs_name_and_a_row_under_its_label(
    bench: Bench,
) -> None:
    path = "electrolyte.temperature_K"
    bench.set("exposed", field="expose", value=path)
    (entry,) = [each for each in bench.body()["exposes"] if each["path"] == path]
    assert entry["name"] == "temperature_K"
    row = _exposed_row(bench, path)
    assert row["label"] == label_of(path)
    assert row["fields"][0]["value"] == "temperature_K"
    scene = bench.side.exposed(bench.context(), bench.name)
    assert isinstance(scene, dict)
    (listed,) = [each for each in scene["rows"] if each[0] == label_of(path)]
    assert listed[1] == "temperature_K"


def test_physics_side_the_mesh_shown_is_the_shown_studys_own_whole(bench: Bench) -> None:
    bench.set("conditions", field="mesh", value=True)
    try:
        scene = bench.side.conditions(bench.context(), bench.name)
        stored = bench.model().stored()
    finally:
        bench.set("conditions", field="mesh", value=False)
    assert isinstance(scene, Arrays)
    assert stored is not None
    elements = mesh_of(stored.artefacts["mesh"], None)
    assert elements is not None
    (mesh,) = [layer for layer in scene.head["layers"] if layer["id"] == "mesh"]
    assert len(scene.arrays[mesh["triangles"]]) == len(elements.triangles)


def test_physics_side_another_study_shown_in_is_a_preview_and_the_models_own_says_nothing(
    tmp_path: Path,
) -> None:
    # A study is never deleted, so the second one stands in a project of the test's own.
    bench = Bench(Opened(boot("charged-tube", tmp_path)))
    project = bench.project
    project.models.new("physics", "other")
    # The other model holds the values with no default, so the other study forms a case.
    for path in ("electrolyte.species", CONCENTRATION, BIAS):
        project.models.set_value("physics", "other", path, bench.leaf(path))
    molecular, continuum = project.items("molecular")[0], project.items("continuum")[0]
    project.studies.new("other", molecular, continuum, "other")
    assert "status" not in _notes(bench.pane("equations"))
    bench.set("equations", field="shown-in", value="other")
    for tool in TOOLS:
        note = _notes(bench.pane(tool.id.rpartition(":")[2]))["status"]
        assert note["lines"] == ["A preview. The study does not change."], tool.id


def test_ver118_l_two_tabs_hold_two_picks_two_studies_and_two_meshes(bench: Bench) -> None:
    first, second = Context(project=bench.project, tab="a"), Context(project=bench.project, tab="b")
    (study,) = bench.project.items("study")
    side, root, item = bench.side, bench.root, bench.item
    side.pick(first, root, bench.name, "cis")
    side.pick(second, root, bench.name, "solid:membrane")
    side.set(first, root, item, "physics:conditions", field="shown-in", value=study)
    side.set(first, root, item, "physics:conditions", field="mesh", value=True)
    assert side.look(first, side.model(first, item)) == ("cis", True)
    assert side.look(second, side.model(second, item)) == ("solid:membrane", False)
    assert side.shown_in == {("a", root, bench.name): study}
    side.pick(first, root, bench.name, None)
    side.pick(second, root, bench.name, None)
    side.set(first, root, item, "physics:conditions", field="shown-in", value=None)
    side.set(first, root, item, "physics:conditions", field="mesh", value=False)


@pytest.mark.usefixtures("isolated")
def test_ver118_m_a_term_that_states_no_case_marks_its_block_unverified(bench: Bench) -> None:
    # A term with no analytic case drawn like a verified one hides that its equation is untested.
    _declared().variant("pnp-unverified", of="pnp", add=(_added("Extra drift", case=""),))
    bench.set("equations", field=MODEL, value="pnp-unverified")
    scene = bench.side.equations(bench.context(), bench.name)
    assert isinstance(scene, dict)
    marked = {block["id"]: block["unverified"] for block in scene["blocks"] if block["unverified"]}
    assert list(marked.values()) == [["Extra drift"]]


@pytest.mark.parametrize("name", MODELS.names())
def test_ver118_m_no_shipped_model_marks_a_block_unverified(bench: Bench, name: str) -> None:
    bench.set("equations", field=MODEL, value=name)
    scene = bench.side.equations(bench.context(), bench.name)
    assert isinstance(scene, dict)
    assert [block["id"] for block in scene["blocks"] if block["unverified"]] == []
    assert "Terms not verified" not in [each["title"] for each in scene["lists"]]


def test_physics_side_each_write_names_the_topics_of_every_view_it_changes(bench: Bench) -> None:
    # A write that names too few leaves the equations, the chart or the map on the model or the
    # pick before, until the page is loaded again.
    side, name = bench.side, bench.name
    views: dict[str, Call] = {
        "equations": lambda c: side.equations(c, name),
        "electrolyte": lambda c: side.electrolyte(c, name),
        "conditions": lambda c: side.conditions(c, name),
        "names": lambda c: side.names(c, name),
        "exposed": lambda c: side.exposed(c, name),
    }

    def setting(tool: str, **values: Any) -> Call:  # noqa: ANN401 - a form's value
        return lambda c: side.set(c, bench.root, bench.item, f"physics:{tool}", **values)

    path = "electrolyte.temperature_K"
    writes: tuple[tuple[str, str, Call, set[str]], ...] = (
        ("model", "equations", setting("equations", field=MODEL, value="epnp-ns"), {"equations"}),
        (
            "correction",
            "electrolyte",
            setting("electrolyte", field=_model_of("diffusivity"), value=SHIPPED),
            {"equations", "electrolyte"},
        ),
        ("pick", "conditions", lambda c: side.pick(c, bench.root, name, "wall"), {"conditions"}),
        ("mesh", "conditions", setting("conditions", field="mesh", value=True), {"conditions"}),
        ("no mesh", "conditions", setting("conditions", field="mesh", value=False), {"conditions"}),
        ("exposed", "exposed", setting("exposed", field="expose", value=path), {"exposed"}),
        ("cloned", "electrolyte", setting("electrolyte", action="clone"), set()),
    )
    for write, tool, call, changed in writes:
        reads = {"form": formed(side, bench.item, f"physics:{tool}"), **views}
        assert redrawn(bench.context, reads, call) >= {"form", *changed}, write


def test_ver125_g_electrolytes_chart_under_si_draws_its_driver_in_mol_per_cubic_metre(
    bench: Bench,
) -> None:
    bench.set("equations", field=MODEL, value="epnp-ns")
    natural, si = (
        bench.side.electrolyte(
            replace(bench.context(), look=Look(units=units)),  # type: ignore[arg-type]
            bench.name,
        )
        for units in ("natural", "si")
    )
    assert isinstance(natural, dict) and isinstance(si, dict)
    unit = "mol m\u207b\u00b3"
    was, now = (scene["panels"][0]["x"] for scene in (natural, si))
    assert now["label"] == was["label"].replace("(M)", f"({unit})")
    assert now["range"] == pytest.approx([1000.0 * end for end in was["range"]], rel=1e-12)
    assert now["ticks"] == pytest.approx([1000.0 * at for at in was["ticks"]], rel=1e-12)
    assert natural["panels"][1] == si["panels"][1]
    for before, after in zip(natural["series"], si["series"], strict=True):
        factor = 1000.0 if before["panel"] == 0 else 1.0
        assert after["x"] == pytest.approx([factor * x for x in before["x"]], rel=1e-12)
        assert after["y"] == before["y"]
    (rule,), (ruled,) = natural["rules"], si["rules"]
    assert ruled["x"] == pytest.approx(1000.0 * rule["x"], rel=1e-12)
    assert ruled["title"].endswith(f"{ruled['x']:g} {unit}")
    (band,) = si["bands"]
    assert band["title"] == f"Fitted range, {band['x'][0]:g} to {band['x'][1]:g} {unit}"


MOL_M3 = "mol m\u207b\u00b3"
SI = Look(units="si")


def _boxes(bench: Bench, look: Look) -> dict[str, dict[str, Any]]:
    # Every box of every tool's form of the model.
    context = Context(project=bench.project, look=look)
    found: dict[str, dict[str, Any]] = {}
    for tool in TOOLS:
        form: Any = bench.side.pane(context, bench.item, f"physics:{tool.id}")
        for section in form["sections"]:
            rows = [row for table in section["tables"] for row in table["rows"]]
            for part in (section, *rows):
                found |= {field["id"]: field for field in part["fields"]}
    return found


@pytest.mark.parametrize("concentration", [0.15, 0.07, 0.123456])
def test_ver125_h_each_concentrations_box_reads_and_takes_mol_per_cubic_metre_under_si(
    bench: Bench, concentration: float
) -> None:
    # 0.07 M times 1000 is 70.00000000000001 in floats, which typed back is another number.
    low, high = f"exposed:{CONCENTRATION}:low", f"exposed:{CONCENTRATION}:high"
    bench.set("electrolyte", field=CONCENTRATION, value=concentration)
    bench.set("exposed", field="expose", value=CONCENTRATION)
    bench.set("exposed", field=low, value=0.01)
    bench.set("exposed", field=high, value=3)
    natural, si = _boxes(bench, Look()), _boxes(bench, Look(units="si"))
    turned = {key for key, box in si.items() if box["reads"] is not None}
    assert {CONCENTRATION, low, high} <= turned
    assert all(box["reads"] is None for box in natural.values())
    for key, box in si.items():
        if key not in turned:
            assert box == natural[key]
            continue
        assert (natural[key]["unit"], box["unit"], box["reads"]) == ("M", MOL_M3, "mol/m^3")
        for part in ("value", "default", "min", "max", "step"):
            was = natural[key][part]
            assert box[part] == (None if was is None else pytest.approx(1000 * was, rel=1e-14))
    context = Context(project=bench.project, look=Look(units="si"))
    before = bench.body()
    for key in (CONCENTRATION, low, high):
        tool = "electrolyte" if key == CONCENTRATION else "exposed"
        text = f"{si[key]['value']:.15g} {si[key]['reads']}"
        bench.side.set(context, bench.root, bench.item, f"physics:{tool}", field=key, value=text)
    assert bench.body() == before


def test_ver125_h_a_number_with_no_unit_is_refused_where_its_box_shows_another(
    bench: Bench,
) -> None:
    # 150 sent bare from a box in mol m\u207b\u00b3 would be stored as 150 M.
    context = Context(project=bench.project, look=Look(units="si"))
    bench.set("exposed", field="expose", value=CONCENTRATION)
    before = bench.body()
    for tool, field in (
        ("electrolyte", CONCENTRATION),
        ("exposed", f"exposed:{CONCENTRATION}:low"),
    ):
        with pytest.raises(InvalidValueError, match=f"Concentration is shown in {MOL_M3}"):
            bench.side.set(
                context, bench.root, bench.item, f"physics:{tool}", field=field, value=150
            )
    assert bench.body() == before
    # A field whose unit does not change takes a number as ever.
    bench.side.set(context, bench.root, bench.item, "physics:conditions", field=BIAS, value=0.1)
    assert bench.body()["boundary_conditions"]["bias_V"] == 0.1


def test_ver125_f_a_studys_own_concentration_is_said_in_the_unit_of_the_box_beside_it(
    bench: Bench,
) -> None:
    # 0.2 M beside a box in mol m\u207b\u00b3 is a mix of units in one field.
    study = bench.project.path("study", bench.project.items("study")[0])
    before = study.read_bytes()
    body = yaml.safe_load(before)
    body.setdefault("electrolyte", {})["concentration_M"] = 0.2
    study.write_text(yaml.safe_dump(body), encoding="utf-8")
    try:
        asides = [_boxes(bench, look)[CONCENTRATION]["aside"] for look in (Look(), SI)]
    finally:
        study.write_bytes(before)
    assert "its own value, 0.2 M. " in asides[0]
    assert asides[1] == asides[0].replace("0.2 M", f"200 {MOL_M3}")


def test_ver125_h_a_quoted_number_the_schema_accepts_shows_as_the_model_runs_with_it(
    bench: Bench,
) -> None:
    # The model ran at 0.15 M while its box stood empty, with no refusal.
    location = bench.project.path("physics", bench.name)
    before = location.read_bytes()
    body = bench.body()
    body["electrolyte"]["concentration_M"] = "0.15"
    location.write_text(yaml.safe_dump(body), encoding="utf-8")
    try:
        natural, si = (_boxes(bench, look)[CONCENTRATION] for look in (Look(), SI))
    finally:
        location.write_bytes(before)
    assert (natural["value"], natural["unit"], natural["refusal"]) == (0.15, "M", None)
    assert (si["value"], si["unit"], si["refusal"]) == (150.0, MOL_M3, None)


@pytest.mark.parametrize("held", ["wide", "-0.15"])
def test_ver125_h_a_text_a_file_holds_for_a_concentration_is_served_as_written(
    bench: Bench, held: str
) -> None:
    # A quoted -0.15 shown as -150 would stand beside a refusal of the text -0.15.
    location = bench.project.path("physics", bench.name)
    before = location.read_bytes()
    body = bench.body()
    body["electrolyte"]["concentration_M"] = held
    location.write_text(yaml.safe_dump(body), encoding="utf-8")
    try:
        box = _boxes(bench, Look(units="si"))[CONCENTRATION]
    finally:
        location.write_bytes(before)
    assert (box["value"], box["unit"], box["reads"]) == (held, MOL_M3, "mol/m^3")


def _composed_scene(bench: Bench, *left_out: str) -> tuple[dict[str, dict[str, Any]], set[str]]:
    # The scene's blocks by title, and the displayed terms the shown case's model assembles.
    model = str(bench.model().shown(MODEL))
    terms = [term.name for term in declaration(model).terms if term.name not in left_out]
    bench.project.models.set_value("physics", bench.name, "physics.terms", terms)
    scene = bench.side.equations(bench.context(), bench.name)
    assert isinstance(scene, dict)
    built = bench.model()._own_model()
    assert built is not None
    in_force = {term.name for term in terms_in_force(built) if term.display is not None}
    return {block["title"]: block for block in scene["blocks"]}, in_force


def _written_terms(bench: Bench) -> set[str]:
    shown = bench.model()
    records = [term.display for term in shown.terms() if term.display is not None]
    blocks = written(records, lambda t: shown.term_state(t) is None, constant=shown.constant())
    return {term.name for block in blocks for term in (block.declared, *block.joined)}


def test_ver127_a_composed_models_equations_are_written_from_its_own_terms(bench: Bench) -> None:
    # An equation that still shows a term left out says that the solve holds it.
    bench.project.models.choose_physics(bench.name, "epnp-ns")
    bench.set("electrolyte", action="preset:all")
    velocity, force = r"\mathbf{u}", r"\mathbf{f}"
    flux = "Nernst\N{EN DASH}Planck"

    blocks, in_force = _composed_scene(bench)
    assert velocity in blocks[flux]["latex"] and force in blocks["Momentum"]["latex"]
    assert _written_terms(bench) == in_force

    blocks, in_force = _composed_scene(bench, "Advection")
    assert velocity not in blocks[flux]["latex"]
    assert force in blocks["Momentum"]["latex"]
    assert _written_terms(bench) == in_force and "Advection" not in in_force

    blocks, in_force = _composed_scene(bench, "Body force")
    assert force not in blocks["Momentum"]["latex"]
    assert blocks["Momentum"]["latex"].endswith(r"= \mathbf{0}")
    assert not any(force in block["latex"] for block in blocks.values())
    assert _written_terms(bench) == in_force and "Body force" not in in_force
    scene = bench.side.equations(bench.context(), bench.name)
    assert isinstance(scene, dict)
    assert _chips(scene)[1]["Body force"]["why"] == "Not part of this model."

    bench.set("equations", field="physics.dielectric_gradient_forces", value=True)
    blocks, in_force = _composed_scene(bench, "Body force")
    assert force in blocks["Momentum"]["latex"]
    (alone,) = [block for block in blocks.values() if block["latex"].startswith(rf"{force} = ")]
    assert alone["title"] == "Dielectric-gradient force"
    assert alone["latex"].startswith(rf"{force} = - \tfrac{{1}}{{2}}")
    assert "F " not in alone["latex"], "the body force's own part"
    assert _written_terms(bench) == in_force and "Dielectric-gradient force" in in_force


@pytest.mark.usefixtures("isolated")
def test_ver127_a_term_that_states_a_force_is_said_to_need_the_flow(bench: Bench) -> None:
    pushed = replace(_added("Push"), force=lambda context, side: None)
    _declared().term(pushed)
    bench.project.models.choose_physics(bench.name, "pnp-ns")
    terms = [term.name for term in declaration("pnp-ns").terms]
    bench.project.models.set_value("physics", bench.name, "physics.terms", [*terms, "Push"])
    shown = bench.model()
    assert pushed.display is not None
    assert shown.term_state(pushed.display) is None
    bench.set("equations", field="physics.flow", value=False)
    shown = bench.model()
    assert shown.term_state(pushed.display) == "Flow is off."
    built = shown._own_model()
    assert built is not None and "Push" not in {term.name for term in terms_in_force(built)}


FLOW = "physics.flow"


def _scene(bench: Bench) -> dict[str, Any]:
    scene = bench.side.equations(bench.context(), bench.name)
    assert isinstance(scene, dict)
    return scene


def _chips(scene: dict[str, Any]) -> tuple[dict[str, dict[str, Any]], dict[str, dict[str, Any]]]:
    # The terms' chips in the blocks, then those of the terms to add, by their terms' names.
    placed = [chip for block in scene["blocks"] for chip in block["terms"]]
    assert len({chip["name"] for chip in placed}) == len(placed)
    offers = [offer["term"] for offer in scene["offers"]]
    assert len({chip["name"] for chip in offers}) == len(offers)
    return {chip["name"]: chip for chip in placed}, {chip["name"]: chip for chip in offers}


def _switches(scene: dict[str, Any]) -> dict[str, tuple[str, dict[str, Any]]]:
    # Each switch's chip and its block's title, by the switch's path: one place for each.
    found = [
        (chip["switch"]["field"], (block["title"], chip))
        for block in scene["blocks"]
        for chip in (*block["switches"], *block["terms"])
        if chip["switch"] is not None
    ]
    assert len(dict(found)) == len(found)
    assert not any(offer["term"]["switch"] for offer in scene["offers"])
    return dict(found)


def _in_force(placed: dict[str, dict[str, Any]]) -> set[str]:
    return {
        name
        for name, chip in placed.items()
        if chip["state"] == "on"
        or (chip["state"] == "fixed" and (chip["switch"] is None or chip["switch"]["on"]))
    }


def _press(bench: Bench, name: str) -> None:
    # A chip's write, sent as the page sends it: under the scene's name, with its context.
    scene = _scene(bench)
    held = [*(offer["term"] for offer in scene["offers"])]
    held += [c for b in scene["blocks"] for c in (*b["terms"], *b["switches"])]
    chip, *others = [each for each in held if each["name"] == name and each["write"] is not None]
    # A list that the solve refuses is put right at a term's chip and in the column alike.
    assert all(each["write"] == chip["write"] for each in others)
    assert scene["writes"] == {"set": "physics/set"}
    write = bench.side.writes()[scene["writes"]["set"].removeprefix("physics/")]
    write(bench.context(), **scene["context"], **chip["write"])


def _settings(model: str) -> list[tuple[str, bool]]:
    # Each value of each switch that the model takes, one at a time.
    taken = declaration(model).switches
    return [(record.path, value) for record in SWITCHES for value in taken[record.name]]


def _unmarked(text: str) -> tuple[str, list[int]]:
    # An equation with its marks taken out, and the marks in their order.
    opening, marks = "\\htmlData{term=", []
    while opening in text:
        head, _, rest = text.partition(opening)
        mark, _, rest = rest.partition("}{")
        depth, end = 1, -1
        while depth:
            end += 1
            depth += {"{": 1, "}": -1}.get(rest[end], 0)
        marks.append(int(mark))
        text = head + rest[:end] + rest[end + 1 :]
    return text, marks


def _agrees(bench: Bench, at: object) -> None:
    # The chips say what the built model assembles, the momentum names each force of it, and the
    # marks stand where the parts do.
    model, scene = bench.model(), _scene(bench)
    placed, out = _chips(scene)
    built = model._own_model()
    assert built is not None, at
    in_force = {term.name for term in terms_in_force(built) if term.display is not None}
    assert _in_force(placed) == in_force, at
    # A term out of force is one to add, but for one whose equation has a block of its own; and one
    # with a switch of its own keeps its chip beside.
    essential = {term.name for term in model.terms() if term.essential}
    every = {term.name for term in model.terms()}
    assert set(out) == every - in_force - essential, at
    assert essential <= set(placed) and {*placed, *out} == every, at
    own = {term.name for term in model.terms() if model.own_switch(term) is not None}
    assert set(placed) - in_force - essential == own - in_force, at
    assert set(_switches(scene)) == set(MOVED), at
    for block in scene["blocks"]:
        plain, marks = _unmarked(block["marked"])
        assert plain == block["latex"], (at, block["id"])
        assert sorted(marks) == [c["mark"] for c in block["terms"] if c["mark"] is not None], at
        assert [c["mark"] for c in block["terms"]][:1] in ([None], []), at
        assert bool(block["latex"]) or block["notes"], (at, block["id"])
    for name, chip in out.items():
        assert chip["why"], (at, name)
    # Read from the built model's own force densities, less the inertia, which the left side writes.
    forces = [t.name for t in terms_in_force(built) if t.force is not None and t.name != "Inertia"]
    (momentum,) = [block for block in scene["blocks"] if block["title"] == "Momentum"]
    if momentum["latex"]:
        what = "this force" if len(forces) == 1 else "these forces"
        said = [f"The solve applies {what} here: {listed(forces)}."] if forces else []
        assert momentum["notes"] == said, at
        assert momentum["latex"].endswith(r"\mathbf{f}" if forces else r"\mathbf{0}"), at
    else:
        assert not forces, at


@pytest.mark.parametrize("name", [name for name in MODELS.names() if composes(name)])
def test_ver129_a_the_chips_in_force_are_the_terms_the_built_model_assembles(
    bench: Bench, name: str
) -> None:
    # A chip that reads on for a term the solve leaves out says that the result holds it.
    bench.project.models.choose_physics(bench.name, name)
    if name == "epnp-ns":
        bench.set("electrolyte", action="preset:all")
    _agrees(bench, name)
    for path, value in _settings(name):
        before = bench.model().own(path)
        bench.project.models.set_value("physics", bench.name, path, value)
        _agrees(bench, (path, value))
        bench.project.models.set_value("physics", bench.name, path, before)


@pytest.mark.usefixtures("isolated")
def test_ver129_a_a_variants_term_that_states_a_force_is_off_with_the_flow(bench: Bench) -> None:
    pushed = replace(_added("Push", case=""), force=lambda context, side: None)
    _declared().variant("pnp-ns-pushed", of="pnp-ns", add=(pushed,))
    bench.project.models.choose_physics(bench.name, "pnp-ns-pushed")
    _agrees(bench, "on")
    placed, _ = _chips(_scene(bench))
    assert placed["Push"]["state"] == "on" and not placed["Push"]["verified"]
    assert all(chip["verified"] for name, chip in placed.items() if name != "Push")
    terms = [term.name for term in declaration("pnp-ns-pushed").terms if term.name != "Body force"]
    bench.project.models.set_value("physics", bench.name, TERMS_PATH, terms)
    _agrees(bench, "the package's force alone")
    bench.set("equations", field=FLOW, value=False)
    _agrees(bench, "off")
    _, out = _chips(_scene(bench))
    assert (out["Push"]["state"], out["Push"]["why"]) == ("off", "Flow is off.")
    (offer,) = [each for each in _scene(bench)["offers"] if each["term"]["name"] == "Push"]
    assert offer["package"] == f"{PACKAGE} {VERSION}" and "Momentum" in offer["goes"]


def test_ver129_a_a_chip_says_what_controls_its_term_and_why(bench: Bench) -> None:
    models = bench.project.models
    models.choose_physics(bench.name, "epnp-ns")
    bench.set("electrolyte", action="preset:all")
    by = {control.term.name: control for control in controls("epnp-ns")}
    placed, out = _chips(_scene(bench))
    assert set(by) == {*placed, *out}
    # The dielectric forces' switch brings in two terms, so each leads to it.
    assert not placed.keys() & out.keys()
    for name, chip in (out | placed).items():
        control = by[name]
        if control.by == "fixed":
            assert (chip["state"], chip["why"]) == ("fixed", control.why), name
            assert (chip["write"], chip["leads"]) == (None, None), name
        elif control.by == "list":
            assert (chip["write"]["field"], chip["leads"]) == (TERMS_PATH, None), name
        elif control.by == "correction":
            assert chip["write"] is None, name
            label = label_of(str(control.path))
            assert chip["leads"] == {"item": bench.item, "field": control.path, "label": label}
        elif chip["switch"] is not None:
            assert chip["write"] == {"field": control.path, "value": name in out}, name
        else:
            assert (chip["write"], chip["leads"]["field"]) == (None, control.path), name
    # A term that its own switch leaves out stands at the switch and in the list of what is out.
    bench.set("equations", field=CONTINUITY, value=False)
    placed, out = _chips(_scene(bench))
    assert placed.keys() & out.keys() == {"Density continuity"}
    assert out["Density continuity"]["leads"]["field"] == CONTINUITY
    bench.set("equations", field=CONTINUITY, reset=True)
    # With the flow off, each term of the flow leads to the flow's switch, and none writes.
    bench.set("equations", field=FLOW, value=False)
    scene = _scene(bench)
    placed, out = _chips(scene)
    for name in ("Momentum", "Velocity continuity", "Inertia"):
        assert placed[name]["leads"] == {"item": bench.item, "field": FLOW, "label": "Flow"}, name
        assert (placed[name]["state"], placed[name]["write"]) == ("off", None), name
    for name in ("Inertia", "Variable density", "Advection", "Body force"):
        assert out[name] == {
            "name": name,
            "state": "off",
            "why": "Flow is off.",
            "verified": True,
            "mark": None,
            "write": None,
            "leads": {"item": bench.item, "field": FLOW, "label": "Flow"},
            "switch": None,
        }
    # The arrows lead to the momentum's block, which stands, with no equation, while it is unsolved.
    block, flow = _switches(scene)[FLOW]
    assert (block, flow["state"], flow["write"]) == (
        "Momentum",
        "off",
        {"field": FLOW, "value": True},
    )
    (momentum,) = [each for each in scene["blocks"] if each["title"] == "Momentum"]
    assert momentum["latex"] == ""
    assert momentum["notes"] == ["Flow is off. This equation is not solved."]


def test_ver129_a_a_switch_at_its_equation_says_what_its_forms_field_said(bench: Bench) -> None:
    # A switch that lost its mark or its reset with the move would hide a departure from the
    # validated model.
    bench.project.models.choose_physics(bench.name, "epnp-ns")
    assert "physics.flow" not in {field["id"] for field in _fields(bench.pane("equations"))}
    block, chip = _switches(_scene(bench))["physics.inertia"]
    assert (block, chip["name"], chip["mark"]) == ("Momentum", "Inertia", 0)
    assert chip["switch"]["changed"] is None and not chip["switch"]["resets"]
    _press(bench, "Inertia")
    scene = _scene(bench)
    block, chip = _switches(scene)["physics.inertia"]
    assert (block, chip["state"], chip["switch"]["on"]) == ("Momentum", "off", False)
    assert chip["switch"]["changed"] == "value" and chip["switch"]["resets"]
    bench.set("equations", field=chip["switch"]["field"], reset=True)
    assert _switches(_scene(bench))["physics.inertia"][1]["state"] == "on"
    # Two switches the records refuse together: each is turned off at its place, and says why.
    for path, value in REFUSED_PAIR:
        bench.project.models.set_value("physics", bench.name, path, value)
    block, chip = _switches(_scene(bench))["physics.dielectric_gradient_forces"]
    assert (block, chip["name"]) == ("Momentum", "Dielectric forces")
    assert chip["write"] == {"field": "physics.dielectric_gradient_forces", "value": False}
    assert any("log concentrations on" in said for said in chip["switch"]["notes"])


LOG = "numerics.log_variables"
CONTINUITY = "physics.density_continuity"
ORDERS = ("numerics.elements.phi", "numerics.elements.c")
FORCES = "physics.dielectric_gradient_forces"


def _box(bench: Bench, path: str) -> dict[str, Any]:
    (found,) = [each for each in _fields(bench.pane("equations")) if each["id"] == path]
    return found


def test_ver82_physics_side_the_switch_of_the_unknown_shows_what_an_unset_key_reads(
    bench: Bench,
) -> None:
    bench.project.models.choose_physics(bench.name, "epnp-ns")
    unset = _box(bench, LOG)
    assert (unset["value"], unset["default"]) == (True, True)
    assert unset["changed"] is None and not unset["resets"]
    assert unset["hint"] == "Default on with flow"

    bench.set("equations", field=FLOW, value=False)
    still = _box(bench, LOG)
    assert (still["value"], still["hint"]) == (False, "Default off without flow")
    bench.set("equations", field=FLOW, reset=True)
    bench.set("equations", field="numerics.stabilisation", value="willems2020")
    kept = _box(bench, LOG)
    assert (kept["value"], kept["hint"]) == (False, "Default off with willems2020")
    bench.set("equations", field="numerics.stabilisation", reset=True)

    bench.set("equations", field=LOG, value=False)
    stated = _box(bench, LOG)
    assert (stated["value"], stated["default"], stated["hint"]) == (False, True, None)
    assert stated["changed"] == "value" and stated["resets"]
    bench.set("equations", field=LOG, reset=True)
    assert bench.leaf(LOG) is None
    assert _box(bench, LOG)["value"] is True


def test_ver82_physics_side_an_unset_unknown_does_not_hold_the_dielectric_forces_off(
    bench: Bench,
) -> None:
    bench.project.models.choose_physics(bench.name, "epnp-ns")
    _block, chip = _switches(_scene(bench))[FORCES]
    assert chip["write"] == {"field": FORCES, "value": True}
    bench.set("equations", field=FORCES, value=True)
    log = _box(bench, LOG)
    assert log["value"] is False
    assert log["held"] == "With dielectric forces on, log concentrations cannot be on."
    for path in ORDERS:
        order = _box(bench, path)
        assert order["value"] == "P3", path
        assert not order["resets"], path
    # The two orders stand one under the other, so the first gives the reason for both.
    said = [_box(bench, path)["hint"] for path in ORDERS]
    assert said == ["Default P3 with dielectric forces", None]


def test_ver82_physics_side_a_refused_pair_gives_one_remedy_and_its_mark_its_default(
    bench: Bench,
) -> None:
    bench.project.models.choose_physics(bench.name, "epnp-ns")
    for path, value in REFUSED_PAIR:
        bench.project.models.set_value("physics", bench.name, path, value)
    lead, said = _notes(bench.pane("equations"))["problem"]["lines"]
    assert lead == (
        "Turn dielectric forces off, or turn log concentrations off and set both element orders "
        "to P3."
    )
    assert said.endswith(
        "Set Dielectric forces: false, or set Log concentrations: false, with both element "
        "orders at P3."
    )
    # Following it: the switch off, which the case is then away from, whatever holds it there.
    bench.set("equations", field=LOG, value=False)
    log = _box(bench, LOG)
    assert (log["value"], log["changed"], log["default"]) == (False, "value", True)
    assert log["held"] == "With dielectric forces on, log concentrations cannot be on."


def test_ver82_physics_side_a_refused_pair_offers_only_what_the_model_can_run(
    bench: Bench,
) -> None:
    bench.project.models.choose_physics(bench.name, "pnp-ns")
    for path, value in ((FLOW, True), *REFUSED_PAIR):
        bench.project.models.set_value("physics", bench.name, path, value)
    lead, said = _notes(bench.pane("equations"))["problem"]["lines"]
    assert lead == "Turn dielectric forces off. pnp-ns cannot run otherwise."
    assert said.endswith("Set Dielectric forces: false.")
    assert "Log concentrations: false" not in said


@pytest.fixture
def asked(bench: Bench) -> Iterator[Callable[[dict[str, Any]], None]]:
    """Give a setter of the shown study's own values, put back at the end."""
    study = bench.model().within()
    assert study is not None
    location = bench.project.path("study", study)
    before = location.read_bytes()

    def setting(values: dict[str, Any]) -> None:
        for path, value in values.items():
            bench.project.studies.set_value(study, path, value)

    yield setting
    location.write_bytes(before)


def test_ver82_physics_side_an_unset_unknown_reads_as_the_shown_study_solves_it(
    bench: Bench, asked: Callable[[dict[str, Any]], None]
) -> None:
    # The model alone would solve for logarithms at second order, and its study does not.
    bench.project.models.choose_physics(bench.name, "epnp-ns")
    bench.set("electrolyte", action="preset:all")
    asked({"outputs": ["current", "analyte_force"]})
    study = StudyModel(bench.project, str(bench.model().within()), bench.opened.bench.queue)
    case = study.case() or bench.model().shown_case()
    assert case is not None
    log, *orders = (_box(bench, path) for path in (LOG, *ORDERS))
    assert (log["value"], log["hint"]) == (False, "Default off with analyte force in this study")
    assert [each["value"] for each in orders] == ["P3", "P3"]
    assert [each["hint"] for each in orders] == [
        "Default P3 with analyte force in this study",
        None,
    ]
    for path, value in ((LOG, False), *((path, "P3") for path in ORDERS)):
        assert value_run(case, path) == value, path
        assert bench.project.value("study", study.name, path) == value, path

    # Without a fit of the permittivity, the force refuses no logarithm.
    for part in ("concentration", "wall"):
        path = f"electrolyte.corrections.permittivity.{part}"
        bench.project.models.set_value("physics", bench.name, path, False)
    log, *orders = (_box(bench, path) for path in (LOG, *ORDERS))
    assert (log["value"], log["hint"]) == (True, "Default on with flow")
    assert [each["value"] for each in orders] == ["P2", "P2"]


def test_ver82_physics_side_a_value_the_study_sets_is_named_as_the_studys(
    bench: Bench, asked: Callable[[dict[str, Any]], None]
) -> None:
    bench.project.models.choose_physics(bench.name, "epnp-ns")
    asked({FORCES: True})
    log = _box(bench, LOG)
    assert (log["value"], log["hint"]) == (
        False,
        "Default off with dielectric forces in this study",
    )
    assert bench.project.value("study", str(bench.model().within()), LOG) is False
    # The unknown that the study itself sets stands beside the field, which shows the model's.
    asked({FORCES: None, LOG: False})
    log = _box(bench, LOG)
    assert (log["value"], log["hint"]) == (True, "Default on with flow")
    assert "sets its own value" in log["aside"]


def test_ver82_physics_side_a_change_of_model_writes_no_unknown_that_follows_it(
    bench: Bench,
) -> None:
    for model in ("epnp-ns", "pnp", "pb", "pnp-ns"):
        bench.project.models.choose_physics(bench.name, model)
        assert bench.leaf(LOG) is None, model
        # A flow that a model without one turned off stays off, and the unknown with it.
        flow = bench.project.value("physics", bench.name, FLOW)
        assert flow is (model == "epnp-ns"), model
        assert bench.project.value("physics", bench.name, LOG) is flow, model
    bench.project.models.set_value("physics", bench.name, LOG, True)
    bench.project.models.choose_physics(bench.name, "pb")
    assert bench.leaf(LOG) is None


def test_ver82_physics_side_the_switch_of_the_continuity_says_what_an_unset_key_follows(
    bench: Bench,
) -> None:
    models, density = bench.project.models, "electrolyte.corrections.density.model"

    def said() -> tuple[bool, list[str]]:
        switch = _switches(_scene(bench))[CONTINUITY][1]["switch"]
        assert switch["changed"] is None and not switch["resets"]
        return switch["on"], switch["notes"]

    models.choose_physics(bench.name, "epnp-ns")
    models.set_value("physics", bench.name, density, "willems2020_nacl")
    followed = "Density continuity: Default on with flow and Variable density on"
    assert said() == (True, [followed])
    # Beside a constant density the chip itself says why it cannot be on.
    for path, value, back, why in (
        (FLOW, False, None, ["Density continuity: Default off without flow"]),
        ("physics.variable_density", False, None, []),
        (
            density,
            "none",
            "willems2020_nacl",
            ["Density continuity: Default off as Density is none"],
        ),
    ):
        models.set_value("physics", bench.name, path, value)
        assert said() == (False, why), path
        models.set_value("physics", bench.name, path, back)
    # A named model with both parts off applies nothing, and Density does not read none.
    parts = [f"electrolyte.corrections.density.{part}" for part in ("concentration", "wall")]
    for part in parts:
        models.set_value("physics", bench.name, part, False)
    assert said() == (
        False,
        ["Density continuity: Default off as both parts of Density are off"],
    )
    for part in parts:
        models.set_value("physics", bench.name, part, None)
    # A model without the term holds the switch off for its own reason, and a model chosen and
    # left again writes no value that would then stand as a deviation.
    models.choose_physics(bench.name, "pnp-ns")
    assert said() == (False, [])
    assert bench.leaf(CONTINUITY) is None
    models.choose_physics(bench.name, "epnp-ns")
    assert bench.leaf(CONTINUITY) is None


def test_ver129_a_a_refused_switch_whose_term_is_out_is_turned_off_at_its_chip(
    bench: Bench,
) -> None:
    # The chip that only led to the flow would leave the refusal with one remedy of its two.
    bench.project.models.choose_physics(bench.name, "epnp-ns")
    bench.project.models.set_value("physics", bench.name, "physics.density_continuity", True)
    bench.set("equations", field=FLOW, value=False)
    block, chip = _switches(_scene(bench))["physics.density_continuity"]
    assert (block, chip["name"]) == ("Velocity continuity", "Density continuity")
    assert chip["write"] == {"field": "physics.density_continuity", "value": False}
    assert chip["why"] == "With flow off, density continuity cannot be on."


def test_ver129_e_the_forms_box_names_the_terms_that_differ_and_puts_them_back(
    bench: Bench,
) -> None:
    bench.project.models.choose_physics(bench.name, "epnp-ns")
    location = bench.project.path("physics", bench.name)
    before = location.read_bytes()
    assert "composed" not in _notes(bench.pane("equations"))
    _press(bench, "Advection")
    note = _notes(bench.pane("equations"))["composed"]
    assert note["title"] == "1 term differs from epnp-ns"
    assert note["lines"] == ["Advection is left out."]
    _press(bench, "Body force")
    note = _notes(bench.pane("equations"))["composed"]
    assert note["title"] == "2 terms differ from epnp-ns"
    assert note["lines"] == ["Advection and Body force are left out."]
    (action,) = note["actions"]
    assert action["label"] == "Use every term of epnp-ns"
    bench.set("equations", action=action["id"])
    assert location.read_bytes() == before
    assert "composed" not in _notes(bench.pane("equations"))


def test_ver129_a_a_model_of_one_field_offers_no_chip_to_press(bench: Bench) -> None:
    bench.project.models.choose_physics(bench.name, "poisson")
    placed, out = _chips(_scene(bench))
    assert placed
    switches = [chip for _, chip in _switches(_scene(bench)).values()]
    assert len(switches) == len(MOVED)
    for chip in (*placed.values(), *out.values(), *switches):
        assert chip["state"] == "fixed" and chip["why"] and chip["write"] is None
    # A switch held on where no ion is solved would read as ions that drift.
    _, migration = _switches(_scene(bench))["physics.migration"]
    assert "has no Nernst\N{EN DASH}Planck equation" in migration["why"]


@pytest.mark.usefixtures("isolated")
def test_ver129_b_each_write_a_chip_names_is_undone_by_the_next_byte_for_byte(bench: Bench) -> None:
    _declared().term(_added("Extra drift", case=""))
    _declared().term(replace(_added("Push"), force=lambda context, side: None))
    bench.project.models.choose_physics(bench.name, "epnp-ns")
    location = bench.project.path("physics", bench.name)
    before = location.read_bytes()
    own = [term.name for term in declaration("epnp-ns").terms]
    _press(bench, "Advection")
    assert bench.leaf(TERMS_PATH) == [name for name in own if name != "Advection"]
    _press(bench, "Advection")
    assert location.read_bytes() == before
    offers = {offer["term"]["name"]: offer for offer in _scene(bench)["offers"]}
    assert list(offers)[-2:] == ["Extra drift", "Push"]
    assert (
        offers["Extra drift"]["package"] == f"{PACKAGE} {VERSION}"
        and offers["Extra drift"]["latex"]
    )
    assert offers["Extra drift"]["goes"] == "Goes to Nernst\N{EN DASH}Planck."
    assert offers["Push"]["goes"] == "Goes to Nernst\N{EN DASH}Planck and Momentum."
    assert not offers["Extra drift"]["term"]["verified"]
    _press(bench, "Extra drift")
    assert bench.leaf(TERMS_PATH) == [*own, "Extra drift"]
    placed, _ = _chips(_scene(bench))
    assert (placed["Extra drift"]["state"], placed["Extra drift"]["verified"]) == ("on", False)
    _press(bench, "Extra drift")
    assert location.read_bytes() == before
    # A term that needs the flow is not offered as one to add while the flow is off.
    bench.set("equations", field=FLOW, value=False)
    push = _chips(_scene(bench))[1]["Push"]
    assert push["write"] is None and push["leads"]["field"] == FLOW
    bench.project.models.choose_physics(bench.name, "pnp")
    push = _chips(_scene(bench))[1]["Push"]
    assert (push["state"], push["write"], push["leads"]) == ("fixed", None, None)
    for value in ("Advection", True, [1]):
        with pytest.raises(InvalidValueError, match="Terms is a list of names"):
            bench.set("equations", field=TERMS_PATH, value=value)


def test_ver129_b_a_fork_of_a_composed_model_reads_every_term_of_its_base_again(
    bench: Bench,
) -> None:
    # A fork that drops its own list reads its source's, which leaves out more than it says.
    models, name = bench.project.models, "composed-fork"
    models.choose_physics(bench.name, "epnp-ns")
    _press(bench, "Advection")
    models.fork("physics", bench.name, name)
    fork = Bench(bench.opened)
    fork.name, fork.item = name, f"physics/{name}"
    every = {term.name for term in declaration("epnp-ns").terms}
    try:
        assert "Advection" in _chips(_scene(fork))[1]
        _press(fork, "Advection")
        assert set(fork.model().held_terms()) >= every
        assert fork.model().own(TERMS_PATH) is None and "terms" in fork.body()["physics"]
        held = fork.body()
        _press(fork, "Body force")
        assert "Body force" in _chips(_scene(fork))[1]
        _press(fork, "Body force")
        assert fork.body() == held
        assert set(fork.model().held_terms()) >= every
        fork.set("equations", field=TERMS_PATH, reset=True)
        assert "Advection" in _chips(_scene(fork))[1], "the source's list again"
    finally:
        fork.model().forget()
        models.delete("physics", name)


def test_ver129_b_a_list_the_solve_refuses_is_put_right_by_its_chip(bench: Bench) -> None:
    # The chips are the list's one control, so a file that leaves out an essential term must
    # not leave its chip fixed.
    bench.project.models.choose_physics(bench.name, "epnp-ns")
    location = bench.project.path("physics", bench.name)
    own = [term.name for term in declaration("epnp-ns").terms if term.name != "Poisson"]
    body = bench.body()
    body["physics"]["terms"] = own
    location.write_text(yaml.safe_dump(body), encoding="utf-8")
    chip = _chips(_scene(bench))[0]["Poisson"]
    assert (chip["state"], chip["why"]) == ("off", "Not part of this model.")
    _press(bench, "Poisson")
    assert bench.leaf(TERMS_PATH) is None


def test_ver129_a_a_list_of_parts_alone_still_draws_a_chip_for_each_term(bench: Bench) -> None:
    # No equation is written, so each essential one stands unsolved: the scene must open for its
    # chips to put the list right.
    bench.project.models.choose_physics(bench.name, "pnp-ns")
    every = [term.name for term in declaration("pnp-ns").terms]
    body = bench.body()
    body["physics"]["terms"] = ["Advection", "Body force"]
    location = bench.project.path("physics", bench.name)
    location.write_text(yaml.safe_dump(body), encoding="utf-8")
    _press(bench, "Body force")
    assert bench.leaf(TERMS_PATH) == ["Advection"]
    scene = _scene(bench)
    placed, out = _chips(scene)
    assert {*placed, *out} == set(every)
    assert not any(block["latex"] for block in scene["blocks"])
    (flux,) = [each for each in scene["blocks"] if each["title"] == "Nernst\N{EN DASH}Planck"]
    assert [chip["name"] for chip in flux["terms"]] == [
        "Nernst\N{EN DASH}Planck",
        "Advection",
        "Migration",
    ]
    for name in every:
        if name != "Advection":
            _press(bench, name)
    assert bench.leaf(TERMS_PATH) is None


def test_ver129_e_another_model_drops_the_list_and_says_so_and_each_undo_restores_it(
    bench: Bench,
) -> None:
    bench.project.models.choose_physics(bench.name, "epnp-ns")
    advection = _chips(_scene(bench))[0]["Advection"]
    step = bench.recorded("equations", **advection["write"])
    assert step is not None and step.label.startswith("Terms")
    location = bench.project.path("physics", bench.name)
    composed = location.read_bytes()
    bench.set("equations", field=MODEL, value="pnp")
    listed = _notes(bench.pane("equations"))["chosen"]["list"]
    (said,) = [line for line in listed if line.startswith("Terms: ")]
    assert "Body force" in said and "Advection" not in said
    bench.set("equations", action="undo")
    assert location.read_bytes() == composed
    bench.undo()
    assert bench.leaf(TERMS_PATH) is None


@pytest.mark.usefixtures("isolated")
def test_ver129_b_a_listed_term_the_model_can_never_solve_is_offered_to_be_taken_off(
    bench: Bench,
) -> None:
    # Offered as a term to add, its button would delete the name that it says it adds.
    _declared().term(replace(_added("Push"), force=lambda context, side: None))
    bench.project.models.choose_physics(bench.name, "pnp")
    own = [term.name for term in declaration("pnp").terms]
    bench.project.models.set_value("physics", bench.name, TERMS_PATH, [*own, "Push"])
    (offer,) = [each for each in _scene(bench)["offers"] if each["term"]["name"] == "Push"]
    assert offer["drops"] and "never solves" in offer["term"]["why"]
    _press(bench, "Push")
    assert bench.leaf(TERMS_PATH) is None
    (offer,) = [each for each in _scene(bench)["offers"] if each["term"]["name"] == "Push"]
    assert not offer["drops"] and offer["term"]["write"] is None


def test_ver129_b_a_press_keeps_a_listed_name_that_no_term_here_has(bench: Bench) -> None:
    # Dropped without a word, a term of a package that is not installed here leaves the model of
    # those who have it.
    bench.project.models.choose_physics(bench.name, "epnp-ns")
    own = [term.name for term in declaration("epnp-ns").terms]
    bench.project.models.set_value("physics", bench.name, TERMS_PATH, [*own, "Extra drift"])
    _press(bench, "Advection")
    kept = [name for name in own if name != "Advection"]
    assert bench.leaf(TERMS_PATH) == [*kept, "Extra drift"]
    _press(bench, "Advection")
    assert bench.leaf(TERMS_PATH) == [*own, "Extra drift"]


def test_ver129_a_a_term_to_add_is_written_as_the_model_writes_it_once_added(bench: Bench) -> None:
    # Written with the density held constant, the column says that the constant depends on the
    # concentration.
    bench.project.models.choose_physics(bench.name, "epnp-ns")
    bench.set("electrolyte", action="preset:all")
    density = "electrolyte.corrections.density.model"

    def offered() -> dict[str, str]:
        return {each["term"]["name"]: each["latex"] for each in _scene(bench)["offers"]}

    bench.project.models.set_value("physics", bench.name, "physics.inertia", False)
    assert offered()["Inertia"].startswith(r"\varrho\,")
    bench.project.models.set_value("physics", bench.name, "physics.variable_density", False)
    assert offered()["Inertia"].startswith(r"\varrho^0\,")
    bench.project.models.set_value("physics", bench.name, "physics.variable_density", True)
    bench.project.models.set_value("physics", bench.name, density, "none")
    found = offered()
    assert found["Variable density"] == r"\varrho = \varrho(\langle c \rangle)"
    assert found["Density continuity"] == r"\mathbf{u} \cdot \nabla \varrho +"
    assert found["Inertia"].startswith(r"\varrho^0\,")
    # The added part is the one that its host then writes.
    bench.project.models.set_value("physics", bench.name, "physics.inertia", True)
    (momentum,) = [each for each in _scene(bench)["blocks"] if each["title"] == "Momentum"]
    assert momentum["latex"].startswith(found["Inertia"])


def test_ver129_e_the_form_says_that_the_shown_study_sets_its_own_terms(bench: Bench) -> None:
    # The chips would else describe a model that the study does not run.
    bench.project.models.choose_physics(bench.name, "epnp-ns")
    study = bench.model().within()
    assert study is not None and "terms-aside" not in _notes(bench.pane("equations"))
    kept = [term.name for term in declaration("epnp-ns").terms if term.name != "Advection"]
    location = bench.project.path("study", study)
    before = location.read_bytes()
    try:
        bench.project.studies.set_value(study, TERMS_PATH, kept)
        note = _notes(bench.pane("equations"))["terms-aside"]
    finally:
        location.write_bytes(before)
    assert note["title"] == f"Study {study} sets its own terms"
    assert note["lines"][0].startswith("It uses epnp-ns without Advection.")


@pytest.mark.usefixtures("isolated")
def test_ver129_a_a_part_whose_host_is_not_written_stands_at_an_equation_it_adds_to(
    bench: Bench,
) -> None:
    # At the first equation, a term of the ions' flux reads as a part of the potential's.
    term = _added("Push")
    assert term.display is not None
    late = replace(term, display=replace(term.display, joins="Steric flux"))
    _declared().term(late)
    bench.project.models.choose_physics(bench.name, "pnp-ns")
    own = [each.name for each in declaration("pnp-ns").terms]
    bench.project.models.set_value("physics", bench.name, TERMS_PATH, [*own, "Push"])
    (at,) = [
        block["title"]
        for block in _scene(bench)["blocks"]
        if "Push" in {chip["name"] for chip in block["terms"]}
    ]
    assert at == "Nernst\N{EN DASH}Planck"
