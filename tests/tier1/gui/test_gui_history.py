"""The workbench's history, no browser: each edit of a project undone and redone exactly."""

from __future__ import annotations

import shutil
from collections.abc import Callable
from contextlib import nullcontext
from pathlib import Path

import pytest
import yaml

from nanopnp.api.project import Project
from nanopnp.core.errors import InvalidValueError, Refusal
from nanopnp.gui.geometry import ProfileEditor
from nanopnp.gui.web import builds
from nanopnp.gui.web.continuum import ContinuumModel
from nanopnp.gui.web.molecular import MolecularModel
from nanopnp.gui.web.queue import Entry
from nanopnp.gui.web.states import Workbench, boot
from nanopnp.gui.web.study import StudyModel, listed_runs
from nanopnp.gui.workbench import app
from nanopnp.gui.workbench import history as history_module
from nanopnp.gui.workbench.frame import FrameSide, look
from nanopnp.gui.workbench.history import LIMIT, TOPIC, Step, value_changed
from nanopnp.gui.workbench.interface import Context
from nanopnp.gui.workbench.opened import Opened
from nanopnp.gui.workbench.suites.continuum import ContinuumSide
from nanopnp.gui.workbench.suites.meso import MesoSide
from nanopnp.gui.workbench.suites.molecular import MolecularSide
from nanopnp.gui.workbench.suites.physics import PhysicsSide
from nanopnp.gui.workbench.suites.study import StudySide
from nanopnp.io.case_paths import schema_default
from nanopnp.io.models import MODEL_KINDS
from nanopnp.io.project import (
    FOLDERS,
    ITEM_KINDS,
    PROJECT_FILENAME,
    RENAMES_FILENAME,
    RUNS_FOLDER,
    STORE_FOLDER,
    SWEEPS_FOLDER,
    ItemKind,
    Layer,
    read_project,
)
from nanopnp.io.results import RESULTS_FILENAME
from nanopnp.validation.charged_tube import write_charged_tube
from tests.gui.gui_named import Named
from tests.gui.gui_server import fixture_project

NAME = "charged-tube"
TEMPERATURE = "electrolyte.temperature_K"
RADIUS = "geometry.reservoir.radius_nm"
PH = "charge.ph"
BIAS = "boundary_conditions.bias_V"
CONCENTRATION = "electrolyte.concentration_M"

Call = Callable[[Context], object]


@pytest.fixture(scope="module")
def booted(tmp_path_factory: pytest.TempPathFactory) -> Path:
    bench = boot(NAME, tmp_path_factory.mktemp("history") / "work")
    assert bench.project is not None
    return bench.project.root


class Bench:
    def __init__(self, root: Path, name: str = NAME) -> None:
        self.opened = Opened(Workbench(name, project=Project.open(root)))
        self.root = root
        self.frame = FrameSide(self.opened, stop=lambda: None)
        self.physics = PhysicsSide(self.opened)
        self.continuum = ContinuumSide(self.opened)
        self.molecular = MolecularSide(self.opened)
        self.study = StudySide(self.opened)

    @property
    def project(self) -> Project:
        project = self.opened.project
        assert project is not None
        return project

    def context(self) -> Context:
        return Context(project=self.opened.project)

    def written(self, call: Call, values: dict[str, object] | None = None) -> Step | None:
        history = self.opened.history()
        assert history is not None
        context = self.context()
        with history.recording(context, values) as recording:
            call(context)
        # A step kept names the topic the Edit menu reads; an undo inside names it too.
        assert recording.kept is None or TOPIC in context.topics
        return recording.kept

    def undo(self) -> Step | None:
        history = self.opened.history()
        assert history is not None
        return history.undo(self.opened, self.context())

    def redo(self) -> Step | None:
        history = self.opened.history()
        assert history is not None
        return history.redo(self.opened, self.context())

    def files(self) -> dict[str, bytes]:
        found = [self.root / PROJECT_FILENAME, self.root / RESULTS_FILENAME]
        for kind in ITEM_KINDS:
            found += (self.root / FOLDERS[kind]).glob("*.yaml")
        found += (self.root / SWEEPS_FOLDER).glob("*.sweep.yaml")
        return {
            path.relative_to(self.root).as_posix(): path.read_bytes()
            for path in found
            if path.is_file()
        }

    def set(self, suite: str, tool: str, item: str, **values: object) -> Call:
        side = getattr(self, suite)
        root = str(self.root)

        def call(context: Context) -> object:
            return side.set(context, root, item, f"{suite}:{tool}", **values)

        return call


@pytest.fixture
def bench(booted: Path, tmp_path: Path) -> Bench:
    # A copy of the booted project, its store with it: each test edits its own.
    shutil.copytree(booted.parent, tmp_path / "copy")
    return Bench(tmp_path / "copy" / booted.name)


def _crossed(bench: Bench) -> None:
    # A sweep of the bias alone, its values typed and its rows crossed.
    for values in (
        {"field": "sweep-mode", "value": "every"},
        {"field": "sweep-add", "value": BIAS},
        {"field": "axis:0", "value": "-0.05, 0.05"},
    ):
        bench.set("study", "sweep", f"study/{NAME}", **values)(bench.context())


def _physics(bench: Bench) -> str:
    return f"physics/{NAME}"


# Each kind of edit: what is set up outside the history, then the edit recorded.
Prepare = Callable[[Bench], None]
EDITS: dict[str, tuple[Prepare | None, Callable[[Bench], Call]]] = {
    "physics value set": (
        None,
        lambda b: b.set("physics", "electrolyte", f"physics/{NAME}", field=TEMPERATURE, value=310),
    ),
    "physics value reset": (
        lambda b: (
            b.set("physics", "electrolyte", f"physics/{NAME}", field=TEMPERATURE, value=310)(
                b.context()
            )
            and None
        ),
        lambda b: b.set("physics", "electrolyte", f"physics/{NAME}", field=TEMPERATURE, reset=True),
    ),
    "continuum value set": (
        None,
        lambda b: b.set("continuum", "region", f"continuum/{NAME}", field=RADIUS, value=32.0),
    ),
    "continuum value reset": (
        None,
        lambda b: b.set("continuum", "region", f"continuum/{NAME}", field=RADIUS, reset=True),
    ),
    "study value set": (
        None,
        lambda b: b.set("study", "setup", f"study/{NAME}", field=BIAS, value=0.1),
    ),
    "study value reset": (
        lambda b: (
            b.set("study", "setup", f"study/{NAME}", field=BIAS, value=0.1)(b.context()) and None
        ),
        lambda b: b.set("study", "setup", f"study/{NAME}", field=BIAS, reset=True),
    ),
    "model made": (
        None,
        lambda b: lambda c: b.frame.new_model(c, "physics", "second", root=str(b.root)),
    ),
    "model cloned": (
        None,
        lambda b: lambda c: b.frame.clone_model(c, f"physics/{NAME}", "copy", root=str(b.root)),
    ),
    "model renamed": (
        None,
        lambda b: lambda c: b.frame.rename_model(c, f"physics/{NAME}", "renamed", root=str(b.root)),
    ),
    "model deleted": (
        lambda b: b.frame.new_model(b.context(), "continuum", "spare", root=str(b.root)) and None,
        lambda b: lambda c: b.frame.delete_model(c, "continuum/spare", root=str(b.root)),
    ),
    "study deleted": (
        _crossed,
        lambda b: lambda c: b.frame.delete_study(c, NAME, root=str(b.root)),
    ),
    "study made": (
        None,
        lambda b: lambda c: b.frame.new_study(c, "second", NAME, NAME, NAME, root=str(b.root)),
    ),
    "case imported": (
        None,
        lambda b: lambda c: b.frame.import_case(c, str(_other_case(b)), root=str(b.root)),
    ),
    "sweep axis added": (
        None,
        lambda b: b.set("study", "sweep", f"study/{NAME}", field="sweep-add", value=BIAS),
    ),
    "sweep axis removed": (
        lambda b: (
            b.set("study", "sweep", f"study/{NAME}", field="sweep-add", value=BIAS)(b.context())
            and None
        ),
        lambda b: b.set("study", "sweep", f"study/{NAME}", action="remove-axis:0"),
    ),
    "sweep axis given steps": (
        _crossed,
        lambda b: b.set("study", "sweep", f"study/{NAME}", field="axis-form:0", value="symmetric"),
    ),
    "value exposed": (
        None,
        lambda b: b.set(
            "physics", "exposed", f"physics/{NAME}", field="expose", value=CONCENTRATION
        ),
    ),
    "value no longer exposed": (
        lambda b: (
            b.set("physics", "exposed", f"physics/{NAME}", field="expose", value=CONCENTRATION)(
                b.context()
            )
            and None
        ),
        lambda b: b.set(
            "physics", "exposed", f"physics/{NAME}", action=f"unexpose:{CONCENTRATION}"
        ),
    ),
    # An end typed alone is written at once: a file's step, no longer a held one.
    "range written at one end": (
        lambda b: (
            b.set("physics", "exposed", f"physics/{NAME}", field="expose", value=CONCENTRATION)(
                b.context()
            )
            and None
        ),
        lambda b: b.set(
            "physics",
            "exposed",
            f"physics/{NAME}",
            field=f"exposed:{CONCENTRATION}:low",
            value=0.1,
        ),
    ),
}


PORE = "pore"
PREPARED = "pore-prepared"

# The molecular edits, on the pore's project: the tube's molecular model reads a PQR file, which
# holds no structure to set.
MOLECULAR: dict[str, tuple[Prepare | None, Callable[[Bench], Call]]] = {
    "molecular value set": (
        None,
        lambda b: b.set("molecular", "protonation", f"molecular/{PORE}", field=PH, value=6.5),
    ),
    "molecular value reset": (
        lambda b: (
            b.set("molecular", "protonation", f"molecular/{PORE}", field=PH, value=6.5)(b.context())
            and None
        ),
        lambda b: b.set("molecular", "protonation", f"molecular/{PORE}", field=PH, reset=True),
    ),
    "layers set": (
        None,
        lambda b: (
            lambda c: b.project.models.set_layers(
                PORE, [Layer(), Layer(draws="charged", style="ball_and_stick", opacity=0.5)]
            )
        ),
    ),
    "layers reset": (
        lambda b: b.project.models.set_layers(PORE, [Layer(style="surface")]),
        lambda b: lambda c: b.project.models.set_layers(PORE, None),
    ),
    "variant saved": (
        lambda b: MolecularModel(b.project, PREPARED).stage(
            [{"residue": "ALA 100", "charge_change_e": 1}]
        ),
        lambda b: b.set("molecular", "edit", f"molecular/{PREPARED}", action="save-variant"),
    ),
}


@pytest.fixture(scope="module")
def pored(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return fixture_project(tmp_path_factory, PORE)


@pytest.fixture
def pore_bench(pored: Path, tmp_path: Path) -> Bench:
    shutil.copytree(pored, tmp_path / "pore")
    return Bench(tmp_path / "pore", PORE)


def _other_case(bench: Bench) -> Path:
    # The charged tube's case under another name, so that its items are new to the project.
    case = write_charged_tube(bench.root.parent / "other")
    body = yaml.safe_load(case.read_text(encoding="utf-8"))
    body["name"] = "other"
    case.write_text(yaml.safe_dump(body, sort_keys=False), encoding="utf-8")
    return case


@pytest.mark.parametrize("kind", list(EDITS))
def test_ver111_a_each_kind_of_edit_undone_and_redone_restores_every_file_byte_for_byte(
    bench: Bench, kind: str
) -> None:
    # A kind of write the history did not read around, or a key or file set back from the
    # wrong side, would leave a file that differs from the one before the edit.
    _undone_and_redone(bench, kind, *EDITS[kind])


@pytest.mark.parametrize("kind", list(MOLECULAR))
def test_ver111_a_each_molecular_edit_undone_and_redone_restores_every_file_byte_for_byte(
    pore_bench: Bench, kind: str
) -> None:
    _undone_and_redone(pore_bench, kind, *MOLECULAR[kind])


def _undone_and_redone(
    bench: Bench, kind: str, prepare: Prepare | None, edit: Callable[[Bench], Call]
) -> None:
    if prepare is not None:
        prepare(bench)
    before = bench.files()
    step = bench.written(edit(bench))
    after = bench.files()
    assert after != before, f"{kind} changed no tracked file"
    assert step is not None
    assert bench.undo() == step
    assert bench.files() == before
    assert bench.redo() == step
    assert bench.files() == after
    assert bench.undo() == step
    assert bench.files() == before


def test_ver111_a_a_creation_opened_then_undone_leaves_no_key_naming_the_item(
    bench: Bench,
) -> None:
    # The page writes `open-item` apart after a creation: undoing the creation alone would leave
    # the window naming a model that no longer exists.
    bench.written(lambda c: bench.frame.new_model(c, "physics", "second", root=str(bench.root)))
    assert (
        bench.written(lambda c: bench.frame.open_item(c, "physics/second", str(bench.root))) is None
    )
    assert bench.project.window.current == "physics/second"
    bench.undo()
    text = (bench.root / PROJECT_FILENAME).read_text(encoding="utf-8")
    assert "second" not in text
    assert bench.project.window.current is None
    assert "second" not in bench.project.items("physics")


def test_ver111_a_an_earlier_releases_layout_key_neither_refuses_the_undo_nor_comes_back(
    bench: Bench,
) -> None:
    # An earlier release wrote today's workbench's sizes under `layout`, a key this release's
    # project file refuses: the undo writes the file again from its read keys.
    path = bench.root / PROJECT_FILENAME
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    raw["layout"] = {}
    path.write_text(yaml.safe_dump(raw, sort_keys=False), encoding="utf-8")
    bench.project.reload()
    rename = lambda c: bench.frame.rename_model(  # noqa: E731
        c, f"physics/{NAME}", "renamed", root=str(bench.root)
    )
    step = bench.written(rename)
    assert step is not None
    assert bench.undo() == step
    assert bench.project.items("physics") == (NAME,)
    assert "layout" not in yaml.safe_load(path.read_text(encoding="utf-8"))


def test_ver119_b_an_undone_rename_leaves_the_renames_noted_and_the_run_made_between_current(
    bench: Bench,
) -> None:
    before = bench.files()
    rename = lambda c: bench.frame.rename_model(  # noqa: E731
        c, f"physics/{NAME}", "renamed", root=str(bench.root)
    )
    step = bench.written(rename)
    assert step is not None
    noted = (bench.root / RENAMES_FILENAME).read_bytes()
    project = bench.project
    run = project.session().run(project.studies.case(NAME), upto="mesh").directory
    assert bench.undo() == step
    assert bench.files() == before
    assert (bench.root / RENAMES_FILENAME).read_bytes() == noted
    assert not bench.project.runs.staleness(run).stale, "it recorded the name the undo took back"


def test_ver111_a_an_input_a_write_copied_stays_through_its_undo(bench: Bench) -> None:
    # The history tracks no input but the project's own parameter sets: an undone import leaves
    # its copied files in place.
    case = _other_case(bench)
    profile = case.parent / "profile.yaml"
    renamed = profile.with_name("other-profile.yaml")
    renamed.write_text(profile.read_text(encoding="utf-8") + "# another\n", encoding="utf-8")
    case.write_text(
        case.read_text(encoding="utf-8").replace("profile.yaml", renamed.name), encoding="utf-8"
    )
    before = set((bench.root / "inputs").iterdir())
    bench.written(lambda c: bench.frame.import_case(c, str(case), root=str(bench.root)))
    added = set((bench.root / "inputs").iterdir()) - before
    assert added
    bench.undo()
    assert all(path.is_file() for path in added)
    assert "other" not in bench.project.items("study")


@pytest.mark.parametrize(
    "write",
    ["boundary picked", "probe placed", "mesh shown", "workspace saved", "item opened", "setting"],
)
def test_ver111_c_a_write_that_changes_no_edit_records_no_step(bench: Bench, write: str) -> None:
    # A pick, a probe, the mesh shown, the layout, the item open and a setting are no edits:
    # a step of one would make Ctrl+Z skip back over nothing the user sees as an edit.
    root = str(bench.root)
    item = f"physics/{NAME}"
    calls: dict[str, Call] = {
        "boundary picked": lambda c: bench.physics.pick(c, root, item, "cis"),
        "probe placed": lambda c: bench.continuum.probe(c, root, NAME, 1.0, 0.0),
        "mesh shown": bench.set("physics", "conditions", item, field="mesh", value=True),
        "workspace saved": lambda c: bench.frame.save_workspace(
            c, {"frame": {"rail_px": 250}}, root
        ),
        "item opened": lambda c: bench.frame.open_item(c, item, root),
        "setting": lambda c: bench.frame.setting(c, "significant_figures", 4, "project", root),
    }
    history = bench.opened.history()
    assert history is not None
    assert bench.written(calls[write]) is None
    assert history.next_undo() is None


def test_ver111_c_a_write_of_the_windows_own_keys_reads_no_tracked_file(
    bench: Bench, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Each drag of a panel's edge, each item opened and each setting read every file twice.
    root, item = str(bench.root), f"physics/{NAME}"
    calls: dict[tuple[str, str], Call] = {
        ("frame", "workspace"): lambda c: bench.frame.save_workspace(
            c, {"frame": {"rail_px": 250}}, root
        ),
        ("frame", "open-item"): lambda c: bench.frame.open_item(c, item, root),
        ("frame", "setting"): lambda c: bench.frame.setting(
            c, "significant_figures", 4, "project", root
        ),
        ("physics", "set"): bench.set("physics", "conditions", item, field=BIAS, value=0.1),
    }
    read: list[tuple[str, str]] = []
    snapshot = history_module.History.snapshot
    for called, call in calls.items():

        def counted(self: history_module.History, called: tuple[str, str] = called) -> object:
            read.append(called)
            return snapshot(self)

        monkeypatch.setattr(history_module.History, "snapshot", counted)
        context = bench.context()
        with app._recording(bench.opened, called, context, {}) or nullcontext():
            call(context)
    assert read == [("physics", "set")] * 2
    assert bench.project.window.settings["significant_figures"] == 4


def test_ver111_a_an_undo_answers_the_one_value_it_went_from_and_to(bench: Bench) -> None:
    # "Undone: Temperature" alone leaves the user to look up what the value now is.
    context = bench.context()
    item = _physics(bench)
    root = str(bench.root)

    def values(back: bool) -> object:
        answered = (bench.frame.undo if back else bench.frame.redo)(context, root)
        assert isinstance(answered, dict)
        return answered["values"]

    for kelvin in (310, 310.0004):
        call = bench.set("physics", "electrolyte", item, field=TEMPERATURE, value=kelvin)
        assert bench.written(call) is not None
    # Two values that round to one text are told apart by the figures it takes.
    assert values(back=True) == ["310.0004\u202fK", "310\u202fK"]
    # The file held no temperature before the first edit: the default is what it went back to.
    _, held = schema_default(TEMPERATURE)
    assert isinstance(held, float)
    default = look(bench.opened).text(held, "K")
    assert values(back=True) == ["310\u202fK", default]
    assert values(back=False) == [default, "310\u202fK"]
    path = bench.project.path("physics", NAME)
    body = yaml.safe_load(path.read_text(encoding="utf-8"))
    # A word the file held is quoted: bare, it reads as the notice's own.
    body["electrolyte"]["temperature_K"] = "warm"
    path.write_text(yaml.safe_dump(body), encoding="utf-8")
    assert bench.written(bench.set("physics", "electrolyte", item, field=TEMPERATURE, value=320))
    assert values(back=True) == ["320\u202fK", "“warm”"]
    assert values(back=False) == ["“warm”", "320\u202fK"]
    # A step of two values names neither.
    body["electrolyte"]["temperature_K"], body["physics"]["flow"] = 330.0, False
    changed = yaml.safe_dump(body)

    def both(_context: Context) -> object:
        return path.write_text(changed, encoding="utf-8")

    step = bench.written(both)
    assert step is not None and value_changed(step) is None


def test_ver102_t_the_history_names_a_values_step_and_its_undo_names_the_field_it_set_back(
    bench: Bench,
) -> None:
    # The menu and the notice read these: a step with no field would leave *Show* nowhere to go.
    context, item, label = bench.context(), _physics(bench), f"Temperature of physics model {NAME}"
    call = bench.set("physics", "electrolyte", item, field=TEMPERATURE, value=302.25)
    assert bench.written(call, {"item": item, "field": TEMPERATURE})
    assert bench.frame.history(context) == {"undo": label, "redo": None}
    undone = bench.frame.undo(context, str(bench.root))
    assert isinstance(undone, dict)
    assert {name: undone[name] for name in ("label", "item", "path", "tool")} == {
        "label": label,
        "item": item,
        "path": TEMPERATURE,
        "tool": None,
    }
    assert bench.frame.history(context) == {"undo": None, "redo": label}


def test_ver102_u_a_changed_values_reset_takes_it_out_of_the_file_and_undoes(bench: Bench) -> None:
    item = _physics(bench)
    path = bench.project.path("physics", NAME)
    bench.written(bench.set("physics", "electrolyte", item, field=TEMPERATURE, value=307.25))
    edited = path.read_bytes()
    reset = bench.written(lambda c: bench.frame.reset(c, item, TEMPERATURE, str(bench.root)))
    assert reset is not None
    body = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert "temperature_K" not in body.get("electrolyte", {})
    bench.undo()
    assert path.read_bytes() == edited


def test_ver111_d_a_new_step_empties_redo(bench: Bench) -> None:
    item = f"physics/{NAME}"
    bench.written(bench.set("physics", "electrolyte", item, field=TEMPERATURE, value=310))
    bench.undo()
    history = bench.opened.history()
    assert history is not None
    assert history.next_redo() is not None
    bench.written(bench.set("physics", "electrolyte", item, field=TEMPERATURE, value=300))
    assert history.next_redo() is None


def test_ver111_d_the_step_beyond_the_limit_drops_the_oldest(bench: Bench) -> None:
    item = f"physics/{NAME}"
    history = bench.opened.history()
    assert history is not None
    first = bench.written(bench.set("physics", "electrolyte", item, field=TEMPERATURE, value=300))
    assert first is not None
    for index in range(LIMIT):
        history.keep(Step(f"step {index}", None, None, {}, {}, {}))
    assert len(history.done) == LIMIT
    assert first not in history.done
    assert history.done[0].label == "step 0"


def test_ver111_d_the_step_beyond_the_bytes_limit_drops_the_oldest_and_never_the_newest(
    bench: Bench, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A step keeps whole files: a thousand steps of a large results file filled the memory.
    monkeypatch.setattr(history_module, "BYTES_LIMIT", 100)
    history = bench.opened.history()
    assert history is not None

    def kept(name: str, before: int | None, after: int | None) -> list[str]:
        pair = tuple(None if size is None else bytes(size) for size in (before, after))
        history.keep(Step(name, None, None, {Path(name): pair}, {}, {}))  # type: ignore[dict-item]
        return [step.label for step in history.done]

    assert kept("first", None, 30) == ["first"]
    assert kept("second", 10, 30) == ["first", "second"]
    assert kept("third", 30, None) == ["first", "second", "third"], "the limit itself is held"
    assert kept("fourth", 0, 1) == ["second", "third", "fourth"]
    assert kept("fifth", 20, 20) == ["third", "fourth", "fifth"]
    assert kept("large", 300, 300) == ["large"]
    assert kept("small", 1, 1) == ["small"]


def test_ver111_d_two_projects_each_keep_their_history_through_a_switch(
    bench: Bench, tmp_path: Path
) -> None:
    # One history over every project would undo the first project's edit in the second.
    item = f"physics/{NAME}"
    step = bench.written(bench.set("physics", "electrolyte", item, field=TEMPERATURE, value=310))
    other = Project.create(tmp_path / "other")
    bench.frame.switched(bench.context(), other)
    history = bench.opened.history()
    assert history is not None
    assert history.next_undo() is None
    bench.frame.switched(bench.context(), Project.open(bench.root))
    history = bench.opened.history()
    assert history is not None
    assert history.next_undo() == step


def test_ver111_e_a_file_changed_outside_refuses_the_undo_and_empties_the_history(
    bench: Bench,
) -> None:
    item = f"physics/{NAME}"
    bench.written(bench.set("physics", "electrolyte", item, field=TEMPERATURE, value=310))
    model = bench.project.path("physics", NAME)
    model.write_text(model.read_text(encoding="utf-8") + "# by hand\n", encoding="utf-8")
    changed = model.read_bytes()
    history = bench.opened.history()
    assert history is not None
    # The emptied history names its topic, or a page's Edit menu would still offer the step.
    context = bench.context()
    with pytest.raises(InvalidValueError, match="changed outside the workbench"):
        history.undo(bench.opened, context)
    assert model.read_bytes() == changed
    assert history.next_undo() is None
    assert history.next_redo() is None
    assert TOPIC in context.topics


def test_ver111_e_a_project_key_changed_outside_refuses_the_undo(bench: Bench) -> None:
    bench.written(lambda c: bench.frame.new_model(c, "physics", "second", root=str(bench.root)))
    document = bench.root / PROJECT_FILENAME
    body = yaml.safe_load(document.read_text(encoding="utf-8"))
    body["library"]["physics"].append("third")
    document.write_text(yaml.safe_dump(body, sort_keys=False), encoding="utf-8")
    with pytest.raises(InvalidValueError, match="changed outside the workbench"):
        bench.undo()
    history = bench.opened.history()
    assert history is not None
    assert history.next_undo() is None


def test_ver111_e_an_undo_removing_a_model_being_built_is_refused_and_the_history_kept(
    bench: Bench,
) -> None:
    bench.written(lambda c: bench.frame.new_model(c, "physics", "second", root=str(bench.root)))
    entry = bench.opened.bench.queue.add("second to mesh", start=lambda: None)
    entry.item = "physics/second"
    with pytest.raises(InvalidValueError, match="is being built"):
        bench.undo()
    assert bench.project.path("physics", "second").is_file()
    history = bench.opened.history()
    assert history is not None
    assert history.next_undo() is not None
    _ended(entry)
    bench.undo()
    assert not bench.project.path("physics", "second").exists()


def _ended(entry: Entry) -> None:
    entry.status = "done"


def test_ver111_f_an_undo_leaves_the_store_and_runs_and_a_stage_reads_built_again(
    bench: Bench,
) -> None:
    # An undo that touched the store, or a state read from anything but the files, would lose
    # or misreport the build the files set back name.
    model = ContinuumModel(bench.project, NAME, bench.opened.bench.queue)
    built = model.states()
    assert "built" in built.values()
    kept = _stored(bench)
    bench.written(bench.set("continuum", "region", f"continuum/{NAME}", field=RADIUS, value=33.0))
    assert ContinuumModel(bench.project, NAME, bench.opened.bench.queue).states() != built
    bench.undo()
    assert _stored(bench) == kept
    assert ContinuumModel(bench.project, NAME, bench.opened.bench.queue).states() == built


def _stored(bench: Bench) -> dict[str, bytes]:
    # Every file of the store and of the run folders, by its place.
    return {
        path.relative_to(bench.root).as_posix(): path.read_bytes()
        for folder in (STORE_FOLDER, RUNS_FOLDER)
        for path in (bench.root / folder).rglob("*")
        if path.is_file()
    }


def test_ver111_f_the_refusal_of_a_model_the_undo_removes_leaves_the_problems(
    bench: Bench,
) -> None:
    bench.written(lambda c: bench.frame.new_model(c, "continuum", "spare", root=str(bench.root)))
    model = ContinuumModel(bench.project, "spare", bench.opened.bench.queue)
    model._held.refusal = ("region", _refusal())
    assert any(p.item == "continuum/spare" for p in builds.refusals(bench.project))
    bench.undo()
    assert not any(p.item == "continuum/spare" for p in builds.refusals(bench.project))


def _refusal() -> Refusal:
    return Refusal("InvalidValueError", "The region is refused.", (), None, 3)


def _held(bench: Bench) -> dict[str, dict[str, object]]:
    return {name: holder.held(bench.root) for name, holder in sorted(bench.opened.holders.items())}


def _undone_and_redone_held(bench: Bench, call: Call) -> None:
    # A held value missed by its holder, or set back from the wrong side, would leave the tool
    # showing a value other than the one before the edit.
    before = _held(bench)
    files = bench.files()
    step = bench.written(call)
    after = _held(bench)
    assert step is not None
    assert after != before
    assert bench.undo() == step
    assert _held(bench) == before
    assert bench.redo() == step
    assert _held(bench) == after
    if bench.files() == files:
        bench.undo()
        assert _held(bench) == before


def _meso(bench: Bench) -> MesoSide:
    return MesoSide(bench.opened)


@pytest.mark.parametrize(
    "edit", ["edit started", "vertex moved", "vertex inserted", "vertex deleted", "discarded"]
)
def test_ver111_b_each_outline_edit_is_set_back_and_forward(bench: Bench, edit: str) -> None:
    meso = _meso(bench)
    root, item = str(bench.root), f"continuum/{NAME}"

    def act(action: str) -> Call:
        return lambda c: meso.set(c, root, item, "meso:outline", action=action)

    if edit != "edit started":
        bench.written(act("edit"))
    calls: dict[str, Call] = {
        "edit started": act("edit"),
        "vertex moved": lambda c: meso.vertex(c, root, NAME, 0, 3.25, 1.5),
        "vertex inserted": lambda c: meso.insert(c, root, NAME, 0),
        "vertex deleted": lambda c: meso.remove(c, root, NAME, 0),
        "discarded": act("discard"),
    }
    _undone_and_redone_held(bench, calls[edit])


def test_ver111_b_a_saved_outline_edit_is_undone_files_and_held_edit_together(
    bench: Bench,
) -> None:
    meso = _meso(bench)
    root, item = str(bench.root), f"continuum/{NAME}"
    bench.written(lambda c: meso.set(c, root, item, "meso:outline", action="edit"))
    bench.written(lambda c: meso.vertex(c, root, NAME, 0, 3.25, 1.5))
    held, files = _held(bench), bench.files()
    bench.written(lambda c: meso.set(c, root, item, "meso:outline", action="save"))
    assert bench.files() != files
    bench.undo()
    assert (_held(bench), bench.files()) == (held, files)


def test_ver111_a_a_saved_outline_edits_file_in_the_inputs_stays_untracked(bench: Bench) -> None:
    # Tracking every input would hold each structure and profile in the history's memory.
    meso = _meso(bench)
    root, item = str(bench.root), f"continuum/{NAME}"
    bench.written(lambda c: meso.set(c, root, item, "meso:outline", action="edit"))
    bench.written(lambda c: meso.vertex(c, root, NAME, 0, 3.25, 1.5))
    before = set((bench.root / "inputs").iterdir())
    step = bench.written(lambda c: meso.set(c, root, item, "meso:outline", action="save"))
    (added,) = set((bench.root / "inputs").iterdir()) - before
    history = bench.opened.history()
    assert history is not None
    assert added not in history.tracked()
    assert step is not None
    assert added not in step.files


def _own_set(bench: Bench) -> tuple[Call, Path]:
    root, item = str(bench.root), _physics(bench)
    bench.written(
        lambda c: bench.physics.set(c, root, item, "physics:electrolyte", action="clone"),
        {"item": item, "action": "clone"},
    )
    copy = bench.root / "inputs" / "willems2020_nacl-copy.yaml"
    edited = copy.read_text(encoding="utf-8").replace("temperature_K: 298.15", "temperature_K: 310")

    def save(context: Context) -> object:
        return bench.physics.set(
            context, root, item, "physics:electrolyte", field="parameters-text", value=edited
        )

    return save, copy


def test_ver111_a_an_own_parameter_sets_text_undone_and_redone_byte_for_byte(
    bench: Bench,
) -> None:
    # The pore's project holds no physics model: the tube's set is cloned and edited.
    save, copy = _own_set(bench)
    before, files = copy.read_bytes(), bench.files()
    step = bench.written(save)
    after = copy.read_bytes()
    assert after != before
    assert step is not None
    assert bench.undo() == step
    assert (copy.read_bytes(), bench.files()) == (before, files)
    assert bench.redo() == step
    assert copy.read_bytes() == after


def test_ver111_a_a_cloned_parameter_set_stays_through_its_undo(bench: Bench) -> None:
    files = bench.files()
    _, copy = _own_set(bench)
    assert bench.files() != files
    bench.undo()
    assert bench.files() == files
    assert copy.is_file()


def test_ver111_b_meso_undo_runs_the_projects_history(bench: Bench) -> None:
    # Meso's Undo that stepped the outline's own stack would leave the history pointing at a
    # step already gone.
    meso = _meso(bench)
    root, item = str(bench.root), f"continuum/{NAME}"
    bench.written(lambda c: meso.set(c, root, item, "meso:outline", action="edit"))
    before = _held(bench)
    bench.written(lambda c: meso.vertex(c, root, NAME, 0, 3.25, 1.5))
    assert bench.written(lambda c: meso.tool(c, root, NAME, "undo")) is None
    assert _held(bench) == before
    history = bench.opened.history()
    assert history is not None
    assert history.next_redo() is not None


def test_ver111_b_the_note_of_a_model_chosen_is_set_back_and_forward(bench: Bench) -> None:
    item = f"physics/{NAME}"
    _undone_and_redone_held(
        bench, bench.set("physics", "equations", item, field="physics.model", value="pnp")
    )


@pytest.mark.parametrize("edit", ["typed", "flip", "staged"])
def test_ver111_b_prepares_values_and_staged_edits_are_set_back_and_forward(
    pore_bench: Bench, edit: str
) -> None:
    bench = pore_bench
    if edit == "staged":
        item = f"molecular/{PREPARED}"
        for field, value in (
            ("edit.residue", "ASP 102"),
            ("edit.kind", "charge_change_e"),
            ("edit.number", 1),
        ):
            assert (
                bench.written(bench.set("molecular", "edit", item, field=field, value=value))
                is None
            )
        _undone_and_redone_held(bench, bench.set("molecular", "edit", item, action="add-edit"))
        return
    item = f"molecular/{PORE}"
    call = (
        bench.set("molecular", "prepare", item, field="prepare.tilt", value=12.0)
        if edit == "typed"
        else bench.set("molecular", "prepare", item, action="flip")
    )
    _undone_and_redone_held(bench, call)


def test_ver126_h_an_imported_case_shows_nothing_of_earlier_items_of_its_names(
    bench: Bench,
) -> None:
    named, case, root = Named(bench.opened), _other_case(bench), str(bench.root)
    for kind in (*MODEL_KINDS, "study"):
        assert named.fill(bench.root, kind, "other")
    bench.frame.import_case(bench.context(), str(case), root=root)
    for kind in (*MODEL_KINDS, "study"):
        assert "other" in bench.project.items(kind)
        assert named.held(bench.root, kind, "other") == set(), kind


@pytest.mark.parametrize("kind", [*MODEL_KINDS, "study"])
def test_ver126_h_an_undone_creation_leaves_nothing_held_of_its_item(
    bench: Bench, kind: ItemKind
) -> None:
    # An item made again under the name, or the creation done again, showed the undone one's looks.
    named = Named(bench.opened)
    frame, root = bench.frame, str(bench.root)
    if kind == "study":
        bench.written(lambda c: frame.clone_study(c, NAME, "spare", root))
    else:
        bench.written(lambda c: frame.new_model(c, kind, "spare", root))
    assert named.fill(bench.root, kind, "spare")
    bench.undo()
    assert named.held(bench.root, kind, "spare") == set()
    bench.redo()
    assert named.held(bench.root, kind, "spare") == set()


def test_ver126_h_a_deletion_undone_brings_the_outline_back_and_redone_leaves_none(
    bench: Bench,
) -> None:
    # The history sets the held outline back itself, and once left a place for the one it dropped.
    named = Named(bench.opened)
    frame, root = bench.frame, str(bench.root)
    bench.written(lambda c: frame.clone_model(c, f"continuum/{NAME}", "spare", root))
    named.fill(bench.root, "continuum", "spare")
    editor = ProfileEditor.from_seed([(1.0, 0.0), (2.0, 0.0), (2.0, 1.0)], digest="", name="seed")
    ContinuumModel(bench.project, "spare", bench.opened.bench.queue).hold_edit(editor)
    bench.written(lambda c: frame.delete_model(c, "continuum/spare", root))
    assert named.held(bench.root, "continuum", "spare") == set()
    bench.undo()
    assert "edits" in named.held(bench.root, "continuum", "spare")
    bench.redo()
    assert named.held(bench.root, "continuum", "spare") == set()


def _run(bench: Bench) -> Path:
    # A run of the study's own, whose record names its file; it stops at the mesh.
    project = bench.project
    return project.session().run(project.studies.case(NAME), upto="mesh").directory


def _listed(bench: Bench) -> list[str]:
    return read_project(bench.root).deleted


def test_ver126_g_a_deleted_study_comes_back_byte_for_byte_and_off_the_list(bench: Bench) -> None:
    _crossed(bench)
    run, root = _run(bench), str(bench.root)
    earlier = bench.written(bench.set("study", "setup", f"study/{NAME}", field=BIAS, value=0.1))
    before = bench.files()
    step = bench.written(lambda c: bench.frame.delete_study(c, NAME, root))
    assert step is not None and earlier is not None
    assert step.label == f"Deletion of study {NAME}"
    assert not {f"studies/{NAME}.yaml", f"sweeps/{NAME}.sweep.yaml"} & bench.files().keys()
    assert _listed(bench) == [NAME]
    after = bench.files()

    bench.undo()
    assert bench.files() == before
    assert _listed(bench) == []
    bench.redo()
    assert bench.files() == after
    assert _listed(bench) == [NAME]
    # The clean-up is no step, and clears none: the study comes back without its runs, the
    # queue's entry of one among them.
    queue = bench.opened.bench.queue
    queue.entries.append(Entry(0, "run", status="done", study=NAME, counted=True))
    bench.frame.clear_deleted(bench.context(), root)
    assert not run.exists()
    assert _listed(bench) == []
    bench.undo()
    assert bench.files() == before
    assert listed_runs(StudyModel(bench.project, NAME, queue), queue) == []
    assert bench.undo() == earlier
    bench.redo()
    bench.redo()
    assert _listed(bench) == [], "its runs are gone, so nothing is kept"


def test_ver126_g_an_undone_creation_lists_the_study_while_its_runs_are_kept(bench: Bench) -> None:
    # Its runs were in no list, and a new study of the name showed them as its own.
    root = str(bench.root)
    bench.written(lambda c: bench.frame.clone_study(c, NAME, "twin", root))
    project = bench.project
    project.session().run(project.studies.case("twin"), upto="mesh")
    bench.undo()
    assert _listed(bench) == ["twin"]
    assert [each.name for each in bench.project.runs.deleted()] == ["twin"]
    with pytest.raises(InvalidValueError, match=r"^The runs of the deleted study twin "):
        bench.frame.clone_study(bench.context(), NAME, "twin", root)
    bench.redo()
    assert _listed(bench) == []
    assert "twin" in bench.project.items("study")


def test_ver126_g_a_study_whose_run_waits_or_runs_is_not_deleted_nor_undone(bench: Bench) -> None:
    root, queue = str(bench.root), bench.opened.bench.queue
    bench.written(lambda c: bench.frame.clone_study(c, NAME, "twin", root))
    entry = Entry(0, "twin run", study="twin", status="waiting")
    entry.item = "study/twin"
    queue.entries.append(entry)
    for check in (True, False):
        with pytest.raises(InvalidValueError, match=r"^A run of twin waits.*delete the study\.$"):
            bench.frame.delete_study(bench.context(), "twin", root, check=check)
    with pytest.raises(InvalidValueError, match=r"^A run of twin waits.*undo this\.$"):
        bench.undo()
    assert "twin" in bench.project.items("study")
    entry.status = "done"
    answer = bench.frame.delete_study(bench.context(), "twin", root, check=True)
    assert answer == {"runs": 0, "sweeps": 0}
    assert "twin" in bench.project.items("study"), "asked only"
    bench.frame.delete_study(bench.context(), "twin", root)
    assert "twin" not in bench.project.items("study")


def test_ver126_h_a_deleted_study_leaves_nothing_held(bench: Bench) -> None:
    named = Named(bench.opened)
    assert named.fill(bench.root, "study", NAME)
    bench.written(lambda c: bench.frame.delete_study(c, NAME, str(bench.root)))
    assert named.held(bench.root, "study", NAME) == set()


def test_ver126_g_one_undo_takes_a_first_studys_four_files_away(tmp_path: Path) -> None:
    # A step an item would leave a study without its models, or models no study names.
    bench = Bench(Project.create(tmp_path / "project").root)
    before, root = bench.files(), str(bench.root)
    step = bench.written(lambda c: bench.frame.first_study(c, example=True, root=root))
    assert step is not None
    made = {
        "models/molecular/clya-2wcd.yaml",
        "models/continuum/clya-2wcd.yaml",
        "models/physics/epnp-ns-nacl.yaml",
        "studies/clya-2wcd.yaml",
    }
    after = bench.files()
    assert set(after) - set(before) == made
    bench.undo()
    assert bench.files() == before
    bench.redo()
    assert bench.files() == after
    assert bench.project.studies.case("clya-2wcd").name == "clya-2wcd"
