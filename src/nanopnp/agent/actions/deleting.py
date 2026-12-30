"""The actions that delete a project's items and clear its stored results."""

from __future__ import annotations

from collections.abc import Iterable
from pathlib import Path
from typing import TYPE_CHECKING

from pydantic import Field

from nanopnp.agent.actions.base import Action, Answer, Arguments, noted, own_value
from nanopnp.agent.actions.models import KIND, MODEL
from nanopnp.agent.actions.project import STUDY
from nanopnp.agent.actions.results import PLUGIN_KIND
from nanopnp.agent.named import held, held_study, within
from nanopnp.api.project import ModelKind, Project, project_lock, split_reference
from nanopnp.core.errors import InvalidValueError

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.core.hashing import Canonicalisable


def _gone(project: Project, stood: Iterable[Path]) -> list[Canonicalisable]:
    # Those of the files and folders listed before a call that no longer exist after it.
    return [within(project, path) for path in stood if not (path.is_symlink() or path.exists())]


def _files_gone(project: Project, stood: Iterable[Path], item: str | None = None) -> Answer | None:
    # What a deletion that broke off took, None where it took no file.
    files = _gone(project, stood)
    return Answer({}, item=item, removed={"files": files}) if files else None


def _origins(project: Project, kinds: Iterable[ModelKind]) -> dict[str, Canonicalisable]:
    # What each model says that it was made of. A deletion takes it out of a full copy.
    return {
        f"{kind}/{name}": own_value(project, kind, name, "variant_of")
        for kind in dict.fromkeys(kinds)
        for name in project.items(kind)
    }


def _rewritten(project: Project, stood: dict[str, Canonicalisable]) -> tuple[str, ...]:
    # Those of the models listed before a deletion that stay and say another origin after it.
    found = []
    for item, origin in stood.items():
        kind, name = split_reference(item)
        if name in project.items(kind) and own_value(project, kind, name, "variant_of") != origin:
            found.append(item)
    return tuple(found)


class DeleteStudy(Arguments):
    """What ``delete_study`` takes."""

    study: str = Field(description=STUDY)


def _delete_study(project: Project, given: DeleteStudy) -> Answer:
    study = held_study(project, given.study)
    item = f"study/{study}"
    with project_lock(project.root):
        stood = project.studies.files(study)
        with noted(lambda: _files_gone(project, stood, item)):
            kept = project.studies.delete(study)
        files = _gone(project, stood)
    return Answer(
        {
            "item": item,
            "files": files,
            "kept_runs": [within(project, run) for run in kept.runs],
            "kept_sweeps": [within(project, sweep) for sweep in kept.sweeps],
        },
        item=item,
        removed={"files": files},
    )


class DeleteModel(Arguments):
    """What ``delete_model`` takes."""

    kind: ModelKind = Field(description=KIND)
    name: str = Field(description=MODEL)


def _delete_model(project: Project, given: DeleteModel) -> Answer:
    name = held(project, given.kind, given.name)
    item = f"{given.kind}/{name}"
    with project_lock(project.root):
        stood, origins = (project.path(given.kind, name),), _origins(project, [given.kind])
        with noted(lambda: _files_gone(project, stood, item)):
            project.models.delete(given.kind, name)
        files, also = _gone(project, stood), _rewritten(project, origins)
    return Answer(
        {"item": item, "files": files, "also": list(also)},
        item=item,
        removed={"files": files},
        also=also,
    )


class TidyModels(Arguments):
    """What ``tidy_models`` takes."""

    models: list[str] = Field(
        min_length=1,
        description="The models, each as <kind>/<name>, such as physics/tube, as read_storage "
        "lists those that nothing uses.",
    )


def _tidy_models(project: Project, given: TidyModels) -> Answer:
    listed: list[tuple[ModelKind, str]] = []
    for reference in given.models:
        kind, name = split_reference(reference)
        if kind == "study":
            raise InvalidValueError(f"{reference} is a study. This action deletes models alone.")
        listed.append((kind, held(project, kind, name)))
    with project_lock(project.root):
        stood = [project.path(kind, name) for kind, name in dict.fromkeys(listed)]
        origins = _origins(project, [kind for kind, _ in listed])
        with noted(lambda: _files_gone(project, stood)):
            project.models.tidy(listed)
        files, also = _gone(project, stood), _rewritten(project, origins)
    return Answer({"files": files, "also": list(also)}, removed={"files": files}, also=also)


class DeletePluginItem(Arguments):
    """What ``delete_plugin_item`` takes."""

    kind: str = Field(description=PLUGIN_KIND)
    name: str = Field(description="The item's name.")


def _delete_plugin_item(project: Project, given: DeletePluginItem) -> Answer:
    item = f"{given.kind}/{given.name}"
    with project_lock(project.root):
        stood = (project.path(given.kind, given.name),)
        with noted(lambda: _files_gone(project, stood, item)):
            project.plugin_items.delete(given.kind, given.name)
        files = _gone(project, stood)
    return Answer({"item": item, "files": files}, item=item, removed={"files": files})


class CleanStore(Arguments):
    """What ``clean_store`` takes."""

    everything: bool = Field(
        default=False,
        description="Remove every stored result, those that a run, a sweep or a model names among "
        "them, and not only those that none names.",
    )
    cap_bytes: int | None = Field(
        default=None,
        ge=0,
        description="Remove only as many of the results that nothing names as bring the store to "
        "this size in bytes, the least recently read first. It is not taken with everything.",
    )


def _clean_store(project: Project, given: CleanStore) -> Answer:
    # The library's call passes over the size where it removes everything.
    if given.everything and given.cap_bytes is not None:
        raise InvalidValueError(
            "The argument everything removes each stored result, whatever size cap_bytes gives. "
            "Give one of the two."
        )
    went = project.storage.clean(everything=given.everything, cap_bytes=given.cap_bytes)
    removed = _results(entry.size_bytes for entry in went)
    return Answer(dict(removed), removed=removed)


def _results(sizes: Iterable[int]) -> dict[str, Canonicalisable]:
    listed = list(sizes)
    return {"stored_results": {"entries": len(listed), "bytes": sum(listed)}}


def _clear_deleted(project: Project, _: Arguments) -> Answer:
    # The call returns the stored results alone, and leaves a folder that it cannot remove.
    with project_lock(project.root):
        runs = project.runs.removable()
        sweeps = [sweep for each in project.runs.deleted() for sweep in each.sweeps]

        def folders() -> dict[str, Canonicalisable]:
            return {"runs": _gone(project, runs), "sweeps": _gone(project, sweeps)}

        # The stored results that a call which broke off took are not known here.
        with noted(lambda: Answer({}, removed=folders()) if any(folders().values()) else None):
            went = project.storage.clear_deleted()
        removed = {**folders(), **_results(entry.size_bytes for entry in went)}
    return Answer(dict(removed), removed=removed)


ACTIONS: tuple[Action, ...] = (
    Action(
        "delete_study",
        "delete",
        "Delete a study with its sweep. Its runs stay until clear_deleted removes them. The "
        "deletion is final.",
        DeleteStudy,
        ("Project.items", "ProjectStudies.delete", "ProjectStudies.files"),
        _delete_study,
    ),
    Action(
        "delete_model",
        "delete",
        "Delete a model that nothing in the project uses. The deletion is final.",
        DeleteModel,
        ("Project.items", "Project.path", "ProjectModels.delete"),
        _delete_model,
    ),
    Action(
        "tidy_models",
        "delete",
        "Delete several models in one step, or none of them where another item of the project "
        "uses one. The deletion is final.",
        TidyModels,
        ("Project.items", "Project.path", "ProjectModels.tidy"),
        _tidy_models,
    ),
    Action(
        "delete_plugin_item",
        "delete",
        "Delete an item of a plugin's kind. The deletion is final.",
        DeletePluginItem,
        ("Project.path", "ProjectPluginItems.delete"),
        _delete_plugin_item,
    ),
    Action(
        "clean_store",
        "delete",
        "Remove stored results that no run, sweep or model names, or every one. The runs and "
        "their numbers stay, and a later run builds again what it needs.",
        CleanStore,
        ("ProjectStorage.clean",),
        _clean_store,
    ),
    Action(
        "clear_deleted",
        "delete",
        "Remove the runs and sweeps of every deleted study, and the stored results that they "
        "alone used. The deletion is final.",
        Arguments,
        ("ProjectRuns.deleted", "ProjectRuns.removable", "ProjectStorage.clear_deleted"),
        _clear_deleted,
    ),
)
"""The actions that delete a project's items and clear its stored results."""
