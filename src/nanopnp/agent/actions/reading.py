"""The actions that read a run, a sweep, a model's use, the library, the results and the window."""

from __future__ import annotations

import dataclasses
import hashlib
from typing import TYPE_CHECKING

from pydantic import Field
from pydantic_core import to_jsonable_python

from nanopnp.agent.actions.base import Action, Answer, Arguments
from nanopnp.agent.actions.project import RUN
from nanopnp.agent.named import held_folder, within
from nanopnp.api.case import case_schema, field_at
from nanopnp.api.project import ModelKind, ResultsFile
from nanopnp.api.project.exports import Positive
from nanopnp.api.project.library import ModelSource
from nanopnp.api.project.studies import described
from nanopnp.api.results import RunData
from nanopnp.core.errors import MissingFileError, NanopnpError
from nanopnp.core.hashing import canonical

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from pathlib import Path

    from nanopnp.api.project import Project
    from nanopnp.core.hashing import Canonicalisable

SOURCES: tuple[ModelSource, ...] = ("project", "user", "presets")
"""Where a model may be kept, in the order in which they are read."""

KIND = "The kind of model."

GROUP = "The id of a plot group, as read_results gives it."

POINT = "The point of a sweep that a map draws, 0 for its first."

POSITIVE = "The colour of a positive value on a map that crosses zero."


class ReadRun(Arguments):
    """What ``read_run`` takes."""

    run: str = Field(description=RUN)


def _read_run(project: Project, given: ReadRun) -> Answer:
    folder = held_folder(project, given.run)
    return Answer(
        {
            "run": within(project, folder),
            "record": RunData.open(folder).record.document(),
            "trust": project.runs.trust(folder).document(),
            "state": project.runs.state(folder),
        }
    )


class ReadSweep(Arguments):
    """What ``read_sweep`` takes."""

    sweep: str = Field(description="The sweep's folder in the project, as list_project gives it.")


def _read_sweep(project: Project, given: ReadSweep) -> Answer:
    folder = held_folder(project, given.sweep)
    points: list[Canonicalisable] = []
    for point in project.runs.sweep_points(folder):
        run = None if point.run is None else within(project, point.run)
        fields = {
            field.name: getattr(point, field.name)
            for field in dataclasses.fields(point)
            if field.name != "run"
        }
        points.append({**to_jsonable_python(fields), "run": run})
    try:
        dataset = dict(project.runs.dataset(folder).summary)
    except MissingFileError:
        # A sweep that has not ended has points and no dataset yet.
        dataset = None
    return Answer({"sweep": within(project, folder), "points": points, "dataset": dataset})


class ReadSchema(Arguments):
    """What ``read_schema`` takes."""

    path: str | None = Field(
        default=None,
        description="A path in the case file, whose unit and bounds alone are then given.",
    )


def _read_schema(_: Project, given: ReadSchema) -> Answer:
    if given.path is None:
        return Answer({"schema": case_schema()})
    # A path that names no field is refused, and not given as one with neither unit nor bounds.
    field_at(given.path)
    unit, low, high = described(given.path)
    return Answer({"path": given.path, "unit": unit, "low": low, "high": high})


def _read_storage(project: Project, _: Arguments) -> Answer:
    deleted = [
        {
            "study": each.name,
            "runs": [within(project, run) for run in each.runs],
            "sweeps": [within(project, sweep) for sweep in each.sweeps],
        }
        for each in project.runs.deleted()
    ]
    return Answer(
        {
            "store": dataclasses.asdict(project.storage.usage()),
            "deleted": deleted,
            "deleted_bytes": project.storage.deleted_bytes(),
            "unused_models": [f"{kind}/{name}" for kind, name in project.models.unused()],
        }
    )


class ReadModelUse(Arguments):
    """What ``read_model_use`` takes."""

    kind: ModelKind = Field(description=KIND)
    name: str = Field(description="The model's name.")


def _read_model_use(project: Project, given: ReadModelUse) -> Answer:
    models, kind, name = project.models, given.kind, given.name
    layers = models.layers(name) if kind == "molecular" else []
    used_by = models.used_by(kind, name).summary()
    impact, refused = None, None
    try:
        impact = models.impact(kind, name).summary()
    except NanopnpError as error:
        # One run whose record does not read hides no user of the model.
        refused = str(error)
    return Answer(
        {
            "model": f"{kind}/{name}",
            "used_by": used_by,
            "built_on": models.built_on(kind, name).summary(),
            "studies": list(models.studies_of(kind, name)),
            "impact": impact,
            "impact_refused": refused,
            "molecular": models.molecular_for(name) if kind == "continuum" else None,
            "layers": [layer.model_dump(mode="json") for layer in layers],
        }
    )


class ReadLibrary(Arguments):
    """What ``read_library`` takes."""

    source: ModelSource | None = Field(
        default=None,
        description="project, user for the user's own library, or presets for the models that "
        "nanopnp ships. Without one, all three are read.",
    )


def _read_library(project: Project, given: ReadLibrary) -> Answer:
    newer, refused = project.library.updates()
    models: list[Canonicalisable] = []
    for source in SOURCES if given.source is None else (given.source,):
        try:
            models += [model.summary() for model in project.library.models(source)]
        except NanopnpError as error:
            if given.source is not None:
                raise
            # A library that nobody named leaves the other models listed.
            refused.setdefault(source, str(error))
    updates = [f"{model.kind}/{model.name}" for model in newer]
    return Answer({"models": models, "updates": updates, "refused": refused})


class ReadLibraryDifferences(Arguments):
    """What ``read_library_differences`` takes."""

    kind: ModelKind = Field(description=KIND)
    name: str = Field(description="The name of the project's model.")
    other: str = Field(description="The name of the model that it is compared with.")
    source: ModelSource = Field(default="project", description="Where the other model is kept.")


def _read_library_differences(project: Project, given: ReadLibraryDifferences) -> Answer:
    kind, name = given.kind, given.name
    rows = project.library.differences(kind, name, given.other, source=given.source)
    update, refused = None, None
    try:
        update = project.library.update(kind, name)
    except NanopnpError as error:
        # A source that does not read hides no difference from the other model.
        refused = str(error)
    return Answer(
        {
            "differences": [{"path": path, "here": a, "there": b} for path, a, b in rows],
            "update": None if update is None else update.summary(),
            "update_refused": refused,
        }
    )


def results_document(results: ResultsFile) -> dict[str, Canonicalisable]:
    """Return a results file as plain data, keyed as the file writes it."""
    return results.model_dump(mode="json", by_alias=True)


def results_stamp(results: ResultsFile) -> str:
    """Return what tells a results file from every other: the SHA-256 of what it holds."""
    return hashlib.sha256(canonical(results_document(results))).hexdigest()


def _read_results(project: Project, _: Arguments) -> Answer:
    results = project.results.read()
    problems = [dataclasses.asdict(problem) for problem in project.results.problems()]
    return Answer(
        {
            "results": results_document(results),
            "stamp": results_stamp(results),
            "problems": problems,
        }
    )


class ReadScript(Arguments):
    """What ``read_script`` takes."""

    group: str = Field(description=GROUP)
    point: int = Field(default=0, ge=0, description=POINT)
    positive: Positive = Field(default="blue", description=POSITIVE)


def _read_script(project: Project, given: ReadScript) -> Answer:
    script = project.results.script(given.group, point=given.point, positive=given.positive)
    return Answer({"script": script})


def _read_window(project: Project, _: Arguments) -> Answer:
    window = project.window
    return Answer(
        {
            "current": window.current,
            "workspace": window.workspace.model_dump(mode="json"),
            "settings": dict(window.settings),
        }
    )


def _list_plugin_items(project: Project, _: Arguments) -> Answer:
    items = project.plugin_items
    return Answer({"items": {kind: list(items.items(kind)) for kind in items.kinds()}})


class ReadPluginItem(Arguments):
    """What ``read_plugin_item`` takes."""

    kind: str = Field(description="The plugin's kind of item, as list_plugin_items gives it.")
    name: str = Field(description="The item's name.")


def _read_plugin_item(project: Project, given: ReadPluginItem) -> Answer:
    body = to_jsonable_python(project.plugin_items.read(given.kind, given.name))
    return Answer({"item": f"{given.kind}/{given.name}", "body": body})


def _read_inputs(project: Project, _: Arguments) -> Answer:
    linked: tuple[Path, ...] = project.inputs.linked()
    return Answer({"linked": [within(project, path) for path in linked]})


ACTIONS: tuple[Action, ...] = (
    Action(
        "read_run",
        "read",
        "Read a run: its record, with each quantity it gave, what the record says of how far to "
        "trust it, and whether its fields are still stored. What was not measured is said to be "
        "so, and is no pass.",
        ReadRun,
        ("ProjectRuns.trust", "ProjectRuns.state"),
        _read_run,
    ),
    Action(
        "read_sweep",
        "read",
        "Read a sweep: what became of each point, and its dataset, which is null until the "
        "sweep has ended.",
        ReadSweep,
        ("ProjectRuns.sweep_points", "ProjectRuns.dataset"),
        _read_sweep,
    ),
    Action(
        "read_schema",
        "read",
        "Read the JSON schema of a case file, which names every value that a study or a model "
        "may set. With a path, read the unit and the bounds of that value alone.",
        ReadSchema,
        (),
        _read_schema,
    ),
    Action(
        "read_storage",
        "read",
        "Read the size of the stored results in bytes, and what a clean-up could take: the runs "
        "of deleted studies, and the models that nothing uses.",
        Arguments,
        (
            "ProjectModels.unused",
            "ProjectRuns.deleted",
            "ProjectStorage.deleted_bytes",
            "ProjectStorage.usage",
        ),
        _read_storage,
    ),
    Action(
        "read_model_use",
        "read",
        "Read what uses a model, what it is built on, and which studies and runs a change of it "
        "would reach.",
        ReadModelUse,
        (
            "ProjectModels.built_on",
            "ProjectModels.impact",
            "ProjectModels.layers",
            "ProjectModels.molecular_for",
            "ProjectModels.studies_of",
            "ProjectModels.used_by",
        ),
        _read_model_use,
    ),
    Action(
        "read_library",
        "read",
        "List the models that the project may use: its own, those of the user's library and "
        "those that nanopnp ships, and each of its own whose source has changed since.",
        ReadLibrary,
        ("ProjectLibrary.models", "ProjectLibrary.updates"),
        _read_library,
    ),
    Action(
        "read_library_differences",
        "read",
        "Read each value in which a model of the project differs from another model, and what "
        "the source of a taken model has changed since it was taken.",
        ReadLibraryDifferences,
        ("ProjectLibrary.differences", "ProjectLibrary.update"),
        _read_library_differences,
    ),
    Action(
        "read_results",
        "read",
        "Read the results file: its data entries, definitions, probes, cuts and plot groups, "
        "with the problem of each entry that has one. The stamp is what write_results asks for.",
        Arguments,
        ("ProjectResults.problems", "ProjectResults.read"),
        _read_results,
    ),
    Action(
        "read_script",
        "read",
        "Read a Python script that draws a plot group from the stored results.",
        ReadScript,
        ("ProjectResults.script",),
        _read_script,
    ),
    Action(
        "read_window",
        "read",
        "Read the state of the project's window: the current item, the layout and the "
        "project's settings.",
        Arguments,
        ("ProjectWindow.current", "ProjectWindow.settings", "ProjectWindow.workspace"),
        _read_window,
    ),
    Action(
        "list_plugin_items",
        "read",
        "List the items of each kind that an installed plugin adds.",
        Arguments,
        ("ProjectPluginItems.items", "ProjectPluginItems.kinds"),
        _list_plugin_items,
    ),
    Action(
        "read_plugin_item",
        "read",
        "Read an item of a plugin's kind, as its file holds it.",
        ReadPluginItem,
        ("ProjectPluginItems.read",),
        _read_plugin_item,
    ),
    Action(
        "read_inputs",
        "read",
        "List each input file that an item names and that lies outside the project's inputs.",
        Arguments,
        ("ProjectInputs.linked",),
        _read_inputs,
    ),
)
"""The reading actions that no command stands on."""
