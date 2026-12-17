"""A plugin's kind of item: files of the project, indexed, checked, exported, undone and kept."""

from __future__ import annotations

import shutil
from collections.abc import Iterator, Mapping
from pathlib import Path

import pytest
import yaml
from test_gui_history import Bench

from nanopnp.api.project import Project, ProjectError
from nanopnp.core.plugins import WORKBENCH_PLUGINS, PluginHolder, PluginKind, WorkbenchPlugin
from nanopnp.gui.workbench.app import hold_plugins
from nanopnp.gui.workbench.interface import Context
from nanopnp.io.project import PROJECT_FILENAME, read_project

KIND = "probe:note"
FOLDER = Path("plugins/probe/note")


def _model(body: Mapping[str, object]) -> object:
    if not isinstance(body.get("count"), int):
        raise ValueError("count: Input should be a valid integer.")
    return body


# The holder's values, by project folder: what a plugin's tool holds before saving.
HELD: dict[Path, dict[str, object]] = {}


def _held(root: Path) -> dict[str, object]:
    return dict(HELD.get(root, {}))


def _hold(root: Path, values: Mapping[str, object | None]) -> None:
    kept = HELD.setdefault(root, {})
    for key, value in values.items():
        if value is None:
            kept.pop(key, None)
        else:
            kept[key] = value


PLUGIN = WorkbenchPlugin(
    name="probe",
    package="probe-plugin",
    version="1.0",
    folder=Path("."),
    api=0,
    kinds=(
        PluginKind(
            kind=KIND,
            title="Notes",
            one="note",
            more="notes",
            icon="file",
            suite="probe",
            model=_model,
            template={"count": 1, "text": "Hello"},
        ),
    ),
    holders=(PluginHolder("draft", "Draft", KIND, _held, _hold),),
)


@pytest.fixture
def registered() -> Iterator[None]:
    with WORKBENCH_PLUGINS.scoped():
        WORKBENCH_PLUGINS.register(PLUGIN.name, PLUGIN)
        yield


@pytest.fixture
def project(tmp_path: Path, registered: None) -> Project:
    return Project.create(tmp_path / "project")


def _index(project: Project) -> dict[str, list[str]]:
    return read_project(project.root).library.plugins


def _files(root: Path) -> dict[str, bytes]:
    return {
        path.relative_to(root).as_posix(): path.read_bytes()
        for path in sorted(root.rglob("*"))
        if path.is_file() and "store" not in path.relative_to(root).parts
    }


def test_ver113_a_an_item_made_cloned_renamed_and_deleted_is_its_file_and_its_index(
    project: Project,
) -> None:
    items = project.plugin_items
    made = items.new(KIND, "first")
    assert made == project.root / FOLDER / "first.yaml"
    assert yaml.safe_load(made.read_text()) == {"name": "first", "count": 1, "text": "Hello"}
    assert _index(project) == {KIND: ["first"]}

    copy = items.clone(KIND, "first", "second")
    assert yaml.safe_load(copy.read_text())["name"] == "second"
    assert _index(project) == {KIND: ["first", "second"]}

    project.window.open_item(f"{KIND}/second")
    renamed = items.rename(KIND, "second", "third")
    assert not copy.exists() and renamed == project.root / FOLDER / "third.yaml"
    assert yaml.safe_load(renamed.read_text())["name"] == "third"
    file = read_project(project.root)
    assert file.library.plugins == {KIND: ["first", "third"]}
    assert file.current == f"{KIND}/third" and file.open == [f"{KIND}/third"]

    items.delete(KIND, "third")
    assert not renamed.exists()
    file = read_project(project.root)
    assert file.library.plugins == {KIND: ["first"]} and file.current is None
    items.delete(KIND, "first")
    # A kind with no item leaves the project file as a project with none writes it.
    assert "plugins" not in yaml.safe_load((project.root / PROJECT_FILENAME).read_text())["library"]


def test_ver113_a_a_body_the_kinds_model_refuses_is_not_written(project: Project) -> None:
    project.plugin_items.new(KIND, "first")
    before = _files(project.root)
    with pytest.raises(ProjectError, match="count"):
        project.plugin_items.write(KIND, "first", {"count": "many"})
    assert _files(project.root) == before


def test_ver113_b_a_file_put_in_the_kinds_folder_is_indexed_on_opening(project: Project) -> None:
    (project.root / FOLDER).mkdir(parents=True)
    (project.root / FOLDER / "dropped.yaml").write_text("name: dropped\ncount: 2\n")
    opened = Project.open(project.root)
    assert opened.items(KIND) == ("dropped",)
    assert _index(opened) == {KIND: ["dropped"]}


def test_ver113_b_a_missing_file_and_a_refused_file_are_each_a_problem_naming_the_item(
    project: Project,
) -> None:
    project.plugin_items.new(KIND, "gone")
    project.plugin_items.new(KIND, "wrong")
    (project.root / FOLDER / "gone.yaml").unlink()
    (project.root / FOLDER / "wrong.yaml").write_text("name: wrong\ncount: many\n")
    found = {problem.item: problem for problem in project.problems()}
    assert "does not exist" in found[f"{KIND}/gone"].message
    assert "count" in found[f"{KIND}/wrong"].message
    assert found[f"{KIND}/gone"].suite == found[f"{KIND}/wrong"].suite == "probe"


@pytest.mark.parametrize("installed", [True, False])
def test_ver113_c_an_export_and_a_move_keep_every_items_file_byte_for_byte(
    tmp_path: Path, installed: bool
) -> None:
    with WORKBENCH_PLUGINS.scoped():
        WORKBENCH_PLUGINS.register(PLUGIN.name, PLUGIN)
        project = Project.create(tmp_path / "project")
        project.plugin_items.new(KIND, "first")
        project.plugin_items.clone(KIND, "first", "second")
        if not installed:
            WORKBENCH_PLUGINS.remove(PLUGIN.name)
        held = {
            name: (project.root / FOLDER / f"{name}.yaml").read_bytes()
            for name in ("first", "second")
        }
        exported = project.export(tmp_path / "exported")
        moved = Path(shutil.move(project.root, tmp_path / "moved"))
        for copy in (exported, moved):
            opened = Project.open(copy)
            assert opened.items(KIND) == ("first", "second")
            for name, data in held.items():
                assert (copy / FOLDER / f"{name}.yaml").read_bytes() == data


def _frame_write(bench: Bench, write: str, **values: object) -> object:
    root = str(bench.root)

    def call(context: Context) -> object:
        return getattr(bench.frame, write)(context, root=root, **values)

    return call


@pytest.mark.parametrize(
    ("write", "values"),
    [
        ("new_model", {"kind": KIND, "name": "made"}),
        ("clone_model", {"item": f"{KIND}/first", "name": "copied"}),
        ("rename_model", {"item": f"{KIND}/first", "name": "renamed"}),
        ("delete_model", {"item": f"{KIND}/first"}),
    ],
)
def test_ver113_d_each_frame_write_of_an_item_is_undone_and_redone_byte_for_byte(
    project: Project, write: str, values: dict[str, object]
) -> None:
    project.plugin_items.new(KIND, "first")
    bench = Bench(project.root, project.name)
    before = _files(project.root)
    step = bench.written(_frame_write(bench, write, **values))
    after = _files(project.root)
    assert after != before
    assert step is not None
    assert bench.undo() == step
    assert _files(project.root) == before
    assert bench.redo() == step
    assert _files(project.root) == after
    # The frame's own undo answers the step's item, a plugin's kind among them.
    answer = bench.frame.undo(bench.context(), str(bench.root))
    assert isinstance(answer, dict) and answer["label"] == step.label
    assert _files(project.root) == before


def test_ver113_d_a_value_a_plugins_holder_holds_is_set_back_and_forward(
    project: Project,
) -> None:
    project.plugin_items.new(KIND, "first")
    bench = Bench(project.root, project.name)
    hold_plugins(bench.opened)
    HELD[project.root] = {"first": "kept"}

    def write(context: Context) -> None:
        _hold(project.root, {"first": "changed"})

    step = bench.written(write)
    assert step is not None and step.label == "Draft of note first"
    assert bench.undo() == step
    assert _held(project.root) == {"first": "kept"}
    assert bench.redo() == step
    assert _held(project.root) == {"first": "changed"}


def test_ver113_e_items_of_a_kind_no_plugin_adds_are_kept_and_not_listed(
    tmp_path: Path,
) -> None:
    with WORKBENCH_PLUGINS.scoped():
        WORKBENCH_PLUGINS.register(PLUGIN.name, PLUGIN)
        project = Project.create(tmp_path / "project")
        project.plugin_items.new(KIND, "first")
    data = (project.root / FOLDER / "first.yaml").read_bytes()
    opened = Project.open(project.root)
    opened.window.save_setting("units.length", "nm")
    assert read_project(project.root).library.plugins == {KIND: ["first"]}
    assert (project.root / FOLDER / "first.yaml").read_bytes() == data
    assert opened.problems() == ()
    bench = Bench(project.root, project.name)
    listed = bench.frame.project(bench.context())
    assert isinstance(listed, dict)
    assert KIND not in listed["items"]
    with pytest.raises(ProjectError, match="No installed plugin"):
        opened.plugin_items.write(KIND, "first", {"count": 3})
