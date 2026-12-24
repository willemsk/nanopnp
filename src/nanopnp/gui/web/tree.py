"""The project by study, as the tree and the map draw it: its models, its runs and its marks."""

from __future__ import annotations

from typing import TYPE_CHECKING

from pydantic import BaseModel

from nanopnp.gui.web.builds import REFUSED
from nanopnp.gui.web.runs import sweep_file
from nanopnp.gui.web.study import (
    StudyModel,
    named_file,
    named_model,
    pair_question,
    record_of,
    record_quantities,
)
from nanopnp.io.models import MODEL_KINDS, ModelKind

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.api.project import Project
    from nanopnp.gui.workbench.interface import Look

__all__ = [
    "MarksView",
    "ModelMark",
    "NamedModel",
    "StudyMark",
    "StudyRow",
    "TreeView",
    "headline",
    "is_fork",
    "marks",
    "named_models",
    "project_tree",
]


class NamedModel(BaseModel):
    """A model a study names.

    Parameters
    ----------
    name
        The project's model, or the file's name where the project does not hold it.
    item
        Its item, ``<kind>/<name>``; None where the project does not hold it.
    fork
        Whether it follows another model of the project.
    users
        How many studies name it or a fork of it, themselves or by a sweep; None where a file
        that may name it does not read.
    """

    name: str
    item: str | None
    fork: bool = False
    users: int | None = None


class StudyRow(BaseModel):
    """A study of the project tree: its three models by kind, how many runs it holds, its sweep.

    ``models`` lacks a kind the study names no model of, and holds none where its file does not
    read. ``paired`` is False where the continuum model's charge map is kept over another
    molecular model than the study's, so that its state is not the study's.
    """

    name: str
    refused: bool
    models: dict[str, NamedModel]
    paired: bool
    runs: int
    sweep: bool


class TreeView(BaseModel):
    """The project open by study, in its own order, and the count of its models no study uses.

    ``unused`` is None where a file that may name a model does not read, and in a project that
    holds no study.
    """

    project: str | None
    studies: list[StudyRow]
    unused: int | None


class ModelMark(BaseModel):
    """The studies a model reaches, and how many finished runs an edit of it would leave stale."""

    studies: list[str]
    runs: int


class StudyMark(BaseModel):
    """How many finished runs of a study are out of date, and its newest finished run's current.

    ``headline`` is None where no run gives one; ``tip`` says what it is.
    """

    stale: int
    headline: str | None
    tip: str


class MarksView(BaseModel):
    """What the run records say of the models, by item, and of the studies, by name.

    A model or a study whose runs do not read is left out.
    """

    models: dict[str, ModelMark]
    studies: dict[str, StudyMark]


def named_models(project: Project, study: str) -> dict[ModelKind, NamedModel]:
    """Return the model a study names of each kind, read from its file, which may be refused.

    A study refused for its values still names its models. The model is the file the study
    names, not a model of the project that happens to share its name; one of another folder has
    its file's name and no item. A file that is not YAML names none.
    """
    model = StudyModel(project, study)
    found: dict[ModelKind, NamedModel] = {}
    for kind in MODEL_KINDS:
        file, held = named_file(model, kind), named_model(model, kind)
        if held is not None:
            found[kind] = NamedModel(name=held, item=f"{kind}/{held}")
        elif file is not None:
            found[kind] = NamedModel(name=file.name, item=None)
    return found


def is_fork(project: Project, kind: ModelKind, name: str) -> bool:
    """Return whether a model of the project follows another; False where its file is refused."""
    try:
        return project.models.built_on(kind, name).source is not None
    except REFUSED:
        return False


def project_tree(project: Project | None, refused: frozenset[str]) -> TreeView:
    """Return the project by study; ``refused`` names each refused item, ``<kind>/<name>``."""
    if project is None:
        return TreeView(project=None, studies=[], unused=None)
    try:
        users = project.models.studies_by_model()
        unused = len(project.models.unused()) if project.items("study") else None
    except REFUSED:
        users, unused = None, None
    forks: dict[str, bool] = {}
    studies: list[StudyRow] = []
    for study in project.items("study"):
        models = named_models(project, study)
        for kind, model in models.items():
            if model.item is None:
                continue
            if model.item not in forks:
                forks[model.item] = is_fork(project, kind, model.name)
            model.fork = forks[model.item]
            model.users = None if users is None else len(users[kind, model.name])
        studies.append(
            StudyRow(
                name=study,
                refused=f"study/{study}" in refused,
                models={str(kind): model for kind, model in models.items()},
                paired=not pair_question(StudyModel(project, study)),
                runs=len(project.runs.of(study, read=record_of)),
                sweep=sweep_file(project, study).is_file(),
            )
        )
    return TreeView(project=project.name, studies=studies, unused=unused)


def headline(project: Project, study: str, look: Look) -> tuple[str | None, str]:
    """Return the current of a study's newest finished run as text, and what it is in words.

    The text is None where the study has no finished run, or its run recorded no current.
    """
    for run in project.runs.newest_first(study, read=record_of):
        record = record_of(run)
        if record is None or "solve" not in record.artefacts:
            continue
        found = {name: (value, unit) for name, value, unit in record_quantities(run)}
        if "current_A" not in found:
            return None, "The newest finished run recorded no current."
        bias = found.get("bias_V")
        at = "" if bias is None else f" at a bias of {look.text(*bias)}"
        return look.text(*found["current_A"]), f"The current{at}, of the newest finished run."
    return None, "No finished run."


def marks(project: Project | None, look: Look) -> MarksView:
    """Return what the project's run records say of each model and each study."""
    if project is None:
        return MarksView(models={}, studies={})
    try:
        impacts = project.models.impacts(read=record_of)
    except REFUSED:
        impacts = {}
    studies: dict[str, StudyMark] = {}
    for study in project.items("study"):
        try:
            text, tip = headline(project, study, look)
            stale = len(project.runs.stale(study, read=record_of))
        except REFUSED:
            continue
        studies[study] = StudyMark(stale=stale, headline=text, tip=tip)
    return MarksView(
        models={
            f"{kind}/{name}": ModelMark(studies=list(found.studies), runs=len(found.runs))
            for (kind, name), found in impacts.items()
        },
        studies=studies,
    )
