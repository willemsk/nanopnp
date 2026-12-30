"""The actions that change the results, the window and a plugin's items, and that export."""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from pydantic import Field, JsonValue

from nanopnp.agent.actions.base import (
    Action,
    Answer,
    Arguments,
    noted,
    outside_entries,
    resolved,
)
from nanopnp.agent.actions.models import PATH
from nanopnp.agent.actions.reading import (
    GROUP,
    POINT,
    POSITIVE,
    results_document,
    results_stamp,
)
from nanopnp.agent.named import within
from nanopnp.api.project import (
    Column,
    ErrorColumn,
    Project,
    ProjectError,
    ResultsFile,
    Variable,
    Workspace,
    project_lock,
)
from nanopnp.api.project.exports import Positive
from nanopnp.core.errors import listed
from nanopnp.core.hashing import Canonicalisable

PLUGIN_KIND = "The plugin's kind of item, as list_plugin_items gives it."

ITEM = "The item as <kind>/<name>, such as study/tube, as list_project gives it."

_LISTS = ("data", "probes", "cuts", "quantities", "plot_groups")
"""The branches of a results file that hold lists."""


def _lost(before: ResultsFile, after: ResultsFile) -> dict[str, Canonicalisable] | None:
    # What the file held and the one written does not, compared by value and as it stood.
    old, new = results_document(before), results_document(after)
    lost: dict[str, Canonicalisable] = {}
    for branch in _LISTS:
        gone = [entry for entry in old[branch] if entry not in new[branch]]
        if gone:
            lost[branch] = gone
    definitions, written = old["definitions"]["own"], new["definitions"]["own"]
    gone_names = {name: held for name, held in definitions.items() if written.get(name) != held}
    if gone_names:
        lost["definitions"] = gone_names
    return lost or None


class WriteResults(Arguments):
    """What ``write_results`` takes."""

    results: ResultsFile = Field(
        description="The whole results file as it is to be, in the form that read_results gives. "
        "What it leaves out is removed."
    )
    stamp: str = Field(
        description="The stamp that read_results gave with the file that the change was made on."
    )


def _write_results(project: Project, given: WriteResults) -> Answer:
    with project.results.changing():
        stood = project.results.read()
        if results_stamp(stood) != given.stamp:
            raise ProjectError(
                "The results file has changed since the stamp was given. Read the results again, "
                "make the change on them and write them with the new stamp.",
                rule=("FR-56",),
            )
        written = project.results.write(given.results)
        now = project.results.read()
    return Answer(
        {"file": within(project, written), "stamp": results_stamp(now)},
        removed=_lost(stood, now),
    )


class SetDefinition(Arguments):
    """What ``set_definition`` takes."""

    name: str = Field(description="The definition's name.")
    variable: Variable | None = Field(
        default=None,
        description="The definition: a value or an expression, with its unit. Without it, the "
        "definition of that name is removed.",
    )


def _set_definition(project: Project, given: SetDefinition) -> Answer:
    with project_lock(project.root):
        own = results_document(project.results.read())["definitions"]["own"]
        if given.variable is None and given.name not in own:
            defined = f"They hold {listed(own)}." if own else "They hold none."
            raise ProjectError(f"The results hold no definition {given.name}. {defined}")
        before = {given.name: own.get(given.name)}
        written = project.results.set_definition(given.name, given.variable)
    return Answer({"file": within(project, written)}, before=before)


class AddDataset(Arguments):
    """What ``add_dataset`` takes."""

    path: str = Field(description=f"The measured file, which is copied into the project. {PATH}")
    x: Column = Field(
        description="The file's column along x, the record key it stands for and its unit."
    )
    y: Column = Field(description="The file's column of measured values, its record key and unit.")
    error: ErrorColumn | None = Field(
        default=None, description="The file's column of error bars on y, and their unit."
    )
    id: str | None = Field(
        default=None, description="The entry's id in the results. Without it, the file's name."
    )
    label: str | None = Field(default=None, description="The name that the entry is shown under.")


def _add_dataset(project: Project, given: AddDataset) -> Answer:
    path = resolved(project, given.path)
    made = project.results.add_dataset(
        path, x=given.x, y=given.y, error=given.error, id=given.id, label=given.label
    )
    return Answer({"id": made}, outside=outside_entries(project, (path,)))


def _write_default_results(project: Project, _: Arguments) -> Answer:
    return Answer({"written": project.results.defaults()})


class ExportData(Arguments):
    """What ``export_data`` takes."""

    group: str = Field(description=GROUP)
    path: str = Field(
        description="The file to write, its suffix .csv or .npz for a plot and .npz or .vtu for a "
        f"map. A file of that name is written over. {PATH}"
    )
    point: int = Field(default=0, ge=0, description=POINT)


class ExportFigure(Arguments):
    """What ``export_figure`` takes."""

    group: str = Field(description=GROUP)
    path: str = Field(
        description="The file to write, its suffix .pdf, .svg or .png. A file of that name is "
        f"written over. {PATH}"
    )
    width_mm: float | None = Field(
        default=None,
        ge=20,
        le=1000,
        description="The figure's width in mm. Without it, the width that the group sets.",
    )
    dpi: int | None = Field(
        default=None,
        ge=50,
        le=2400,
        description="The resolution of a PNG. Without it, the one that the group sets.",
    )
    point: int = Field(default=0, ge=0, description=POINT)
    positive: Positive = Field(default="blue", description=POSITIVE)


@contextmanager
def _writing(project: Project, *paths: Path) -> Iterator[tuple[tuple[Path, str], ...]]:
    # What the export does to each file that it writes, asked before it. An export that breaks off
    # has done it to those that are no longer as they stood.
    stood = {path: _stamp(path) for path in paths}
    files = tuple((path, "written" if stood[path] is None else "replaced") for path in paths)
    with noted(
        lambda: _exported(
            project, tuple(file for file in files if _stamp(file[0]) != stood[file[0]])
        )
    ):
        yield files


def _stamp(path: Path) -> tuple[int, int, int] | None:
    try:
        status = path.stat()
    except OSError:
        return None
    return status.st_mtime_ns, status.st_size, status.st_ino


def _exported(project: Project, files: tuple[tuple[Path, str], ...]) -> Answer:
    outside = tuple(
        entry for path, did in files for entry in outside_entries(project, (path,), did)
    )
    return Answer(
        {"files": [{"path": within(project, path), "did": did} for path, did in files]},
        outside=outside,
    )


def _export_figure(project: Project, given: ExportFigure) -> Answer:
    path = resolved(project, given.path)
    with _writing(project, path) as files:
        project.results.export_figure(
            given.group,
            path,
            width_mm=given.width_mm,
            dpi=given.dpi,
            point=given.point,
            positive=given.positive,
        )
    return _exported(project, files)


def _export_data(project: Project, given: ExportData) -> Answer:
    path = resolved(project, given.path)
    # A VTU file has the line that names its runs beside it.
    beside = (
        (resolved(project, path.with_suffix(".json")),) if path.suffix.lower() == ".vtu" else ()
    )
    with _writing(project, path, *beside) as files:
        project.results.export_data(given.group, path, point=given.point)
    return _exported(project, files)


class WriteNotebook(Arguments):
    """What ``write_notebook`` takes."""

    name: str = Field(
        description="The notebook's name, which is its file's in the project's notebooks folder "
        "without .py. It is refused where a plot group or a notebook there has it."
    )
    runs: list[str] = Field(
        min_length=1,
        description="The runs that it opens, each by its folder in the project, as list_project "
        "gives it. It compares the first two and opens the fields of the first.",
    )


def _write_notebook(project: Project, given: WriteNotebook) -> Answer:
    written = project.results.write_notebook(given.name, given.runs)
    return Answer({"file": within(project, written)})


class ExportProject(Arguments):
    """What ``export_project`` takes."""

    destination: str = Field(
        description="The folder of the copy: a missing or an empty one, outside the project. "
        f"{PATH}"
    )
    store: bool = Field(
        default=False, description="Copy the stored results too, which can be large."
    )


def _export_project(project: Project, given: ExportProject) -> Answer:
    destination = resolved(project, given.destination)
    linked = project.inputs.linked()
    outside = (
        *outside_entries(project, (destination,), "written"),
        *outside_entries(project, linked),
    )
    copy = project.export(destination, store=given.store)
    return Answer({"folder": within(project, copy)}, outside=outside)


class SaveSetting(Arguments):
    """What ``save_setting`` takes."""

    identifier: str = Field(
        description="The setting's identifier. read_window gives those that the project sets."
    )
    value: JsonValue = Field(
        description="The project's value of the setting. Null removes the setting from the "
        "project, so that the user's own holds."
    )


def _save_setting(project: Project, given: SaveSetting) -> Answer:
    project.window.save_setting(given.identifier, given.value)
    return Answer({})


class Item(Arguments):
    """What ``open_item`` and ``close_item`` take."""

    item: str = Field(description=ITEM)


def _open_item(project: Project, given: Item) -> Answer:
    project.window.open_item(given.item)
    return Answer({"item": given.item}, item=given.item)


def _close_item(project: Project, given: Item) -> Answer:
    project.window.close_item(given.item)
    return Answer({"item": given.item}, item=given.item)


class SaveWorkspace(Arguments):
    """What ``save_workspace`` takes."""

    workspace: Workspace = Field(
        description="The window's whole layout, in the form that read_window gives."
    )


def _save_workspace(project: Project, given: SaveWorkspace) -> Answer:
    project.window.save_workspace(given.workspace)
    return Answer({})


class NewPluginItem(Arguments):
    """What ``new_plugin_item`` takes."""

    kind: str = Field(description=PLUGIN_KIND)
    name: str = Field(description="The new item's name.")


class ClonePluginItem(Arguments):
    """What ``clone_plugin_item`` takes."""

    kind: str = Field(description=PLUGIN_KIND)
    name: str = Field(description="The item that is copied.")
    new: str = Field(description="The copy's name.")


class RenamePluginItem(Arguments):
    """What ``rename_plugin_item`` takes."""

    kind: str = Field(description=PLUGIN_KIND)
    old: str = Field(description="The item's name now.")
    new: str = Field(description="The item's new name.")


class WritePluginItem(Arguments):
    """What ``write_plugin_item`` takes."""

    kind: str = Field(description=PLUGIN_KIND)
    name: str = Field(description="The item's name.")
    body: dict[str, JsonValue] = Field(
        description="The item's whole file, in the form that read_plugin_item gives. Its name is "
        "set to the item's."
    )


def _plugin_item(project: Project, kind: str, name: str, file: Path) -> Answer:
    item = f"{kind}/{name}"
    return Answer({"item": item, "file": within(project, file)}, item=item)


def _new_plugin_item(project: Project, given: NewPluginItem) -> Answer:
    file = project.plugin_items.new(given.kind, given.name)
    return _plugin_item(project, given.kind, given.name, file)


def _clone_plugin_item(project: Project, given: ClonePluginItem) -> Answer:
    file = project.plugin_items.clone(given.kind, given.name, given.new)
    return _plugin_item(project, given.kind, given.new, file)


def _rename_plugin_item(project: Project, given: RenamePluginItem) -> Answer:
    file = project.plugin_items.rename(given.kind, given.old, given.new)
    return _plugin_item(project, given.kind, given.new, file)


def _write_plugin_item(project: Project, given: WritePluginItem) -> Answer:
    file = project.plugin_items.write(given.kind, given.name, given.body)
    return _plugin_item(project, given.kind, given.name, file)


ACTIONS: tuple[Action, ...] = (
    Action(
        "write_results",
        "change",
        "Write the whole results file over the one that read_results gave: its data, definitions, "
        "probes, cuts, quantities and plot groups. It is refused if the file changed meanwhile.",
        WriteResults,
        ("ProjectResults.changing", "ProjectResults.read", "ProjectResults.write"),
        _write_results,
    ),
    Action(
        "set_definition",
        "change",
        "Set or remove one of the user's definitions of the results, a value or an expression "
        "with its unit.",
        SetDefinition,
        ("ProjectResults.read", "ProjectResults.set_definition"),
        _set_definition,
    ),
    Action(
        "add_dataset",
        "change",
        "Copy a measured file into the project and add an entry of the results that reads it.",
        AddDataset,
        ("ProjectResults.add_dataset",),
        _add_dataset,
    ),
    Action(
        "write_default_results",
        "change",
        "Write the results that a project starts with, once a run holds its quantities. They are "
        "written only once.",
        Arguments,
        ("ProjectResults.defaults",),
        _write_default_results,
    ),
    Action(
        "export_figure",
        "change",
        "Draw a plot group and save it as a PDF, SVG or PNG file.",
        ExportFigure,
        ("ProjectResults.export_figure",),
        _export_figure,
    ),
    Action(
        "export_data",
        "change",
        "Write a plot group's numbers in SI units as a CSV, NPZ or VTU file. A VTU file has a "
        "JSON file of the same name written beside it.",
        ExportData,
        ("ProjectResults.export_data",),
        _export_data,
    ),
    Action(
        "write_notebook",
        "change",
        "Write a Marimo notebook that opens chosen stored runs: a table of their quantities, how "
        "far to trust each, a comparison of the first two and the fields of the first. Write one "
        "only when the user asks for it. The user opens it with marimo edit.",
        WriteNotebook,
        ("ProjectResults.write_notebook",),
        _write_notebook,
    ),
    Action(
        "export_project",
        "change",
        "Copy the project with its input files and runs, as readable files, to another folder.",
        ExportProject,
        ("Project.export", "ProjectInputs.linked"),
        _export_project,
    ),
    Action(
        "save_setting",
        "change",
        "Set or remove one of the project's own settings. It is saved as given and not checked: "
        "the workbench passes over a setting that it does not know, one that only the user sets, "
        "and a value that the setting does not take.",
        SaveSetting,
        ("ProjectWindow.save_setting",),
        _save_setting,
    ),
    Action(
        "open_item",
        "change",
        "Open an item in the project's window and make it the current one.",
        Item,
        ("ProjectWindow.open_item",),
        _open_item,
    ),
    Action(
        "close_item",
        "change",
        "Close an item in the project's window, with each view that shows it.",
        Item,
        ("ProjectWindow.close_item",),
        _close_item,
    ),
    Action(
        "save_workspace",
        "change",
        "Set the layout of the project's window: its frame, its suite and its views.",
        SaveWorkspace,
        ("ProjectWindow.save_workspace",),
        _save_workspace,
    ),
    Action(
        "new_plugin_item",
        "change",
        "Make an item of a plugin's kind from the kind's template.",
        NewPluginItem,
        ("ProjectPluginItems.new",),
        _new_plugin_item,
    ),
    Action(
        "clone_plugin_item",
        "change",
        "Copy an item of a plugin's kind under a new name.",
        ClonePluginItem,
        ("ProjectPluginItems.clone",),
        _clone_plugin_item,
    ),
    Action(
        "rename_plugin_item",
        "change",
        "Rename an item of a plugin's kind.",
        RenamePluginItem,
        ("ProjectPluginItems.rename",),
        _rename_plugin_item,
    ),
    Action(
        "write_plugin_item",
        "change",
        "Write the whole file of an item of a plugin's kind, once the plugin takes it.",
        WritePluginItem,
        ("ProjectPluginItems.write",),
        _write_plugin_item,
    ),
)
"""The actions that change the results, the window and a plugin's items, and that export."""
