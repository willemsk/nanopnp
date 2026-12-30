"""The actions that change a project's studies, models, library and inputs."""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager, suppress
from pathlib import Path

import yaml
from pydantic import Field, JsonValue

from nanopnp.agent.actions.base import (
    Action,
    Answer,
    Arguments,
    outside_entries,
    own_value,
    resolved,
)
from nanopnp.agent.actions.project import CONTINUATION, STUDY, switched_off
from nanopnp.agent.named import held, held_study, within
from nanopnp.api.case import Case
from nanopnp.api.project import (
    MODEL_KINDS,
    PROJECT_FILENAME,
    ItemKind,
    Layer,
    LibrarySource,
    ModelKind,
    Project,
    ProjectError,
    case_files,
    owner_of,
    project_lock,
)
from nanopnp.core.documents import load_yaml
from nanopnp.core.errors import NanopnpError
from nanopnp.core.hashing import Canonicalisable
from nanopnp.core.paths import library_root

KIND = "The kind of model: molecular, continuum or physics."

MODEL = "The model's name."

NEW_STUDY = "The new study's name."

NEW_MODEL = "The new model's name."

PATH = "A relative path is read from the project folder, and ~ is the home folder."

LINK = "Name the input files where they lie, and do not copy them into the project."


class ResetValue(Arguments):
    """What ``reset_value`` takes."""

    kind: ItemKind = Field(description="The kind of item: study, molecular, continuum or physics.")
    name: str = Field(description="The item's name.")
    path: str = Field(
        description="A path in the case file, such as boundary_conditions.bias_V. In a study that "
        "sets no value there, the model that owns the path is reset."
    )


def _reset_target(project: Project, kind: ItemKind, name: str, path: str) -> tuple[ItemKind, str]:
    # The library resets a value that a study does not set itself in the model that owns it.
    if kind == "study":
        record = project.studies.case(name).models_record
        owner = owner_of(path)
        if record is not None and path not in record.overrides:
            for file in record.files:
                if file.kind == owner:
                    return file.kind, file.path.stem
    return kind, name


def _reset_value(project: Project, given: ResetValue) -> Answer:
    if given.kind == "study":
        name = held_study(project, given.name)
    else:
        name = held(project, given.kind, given.name)
    with project_lock(project.root):
        kind, changed = _reset_target(project, given.kind, name, given.path)
        before = {given.path: own_value(project, kind, changed, given.path)}
        project.reset(given.kind, name, given.path)
    item = f"{kind}/{changed}"
    return Answer({"item": item, "path": given.path}, item=item, before=before)


class NewStudy(Arguments):
    """What ``new_study`` takes."""

    name: str = Field(description=NEW_STUDY)
    molecular: str = Field(description="The molecular model that the study names.")
    continuum: str = Field(description="The continuum model that the study names.")
    physics: str = Field(description="The physics model that the study names.")


def _made(project: Project, item: str, path: Path) -> Answer:
    return Answer({"item": item, "file": within(project, path)}, item=item)


def _new_study(project: Project, given: NewStudy) -> Answer:
    held(project, "molecular", given.molecular)
    held(project, "continuum", given.continuum)
    held(project, "physics", given.physics)
    written = project.studies.new(given.name, given.molecular, given.continuum, given.physics)
    return _made(project, f"study/{given.name}", written)


class CloneStudy(Arguments):
    """What ``clone_study`` takes."""

    study: str = Field(description=STUDY)
    name: str = Field(description=NEW_STUDY)


def _clone_study(project: Project, given: CloneStudy) -> Answer:
    study = held_study(project, given.study)
    written = project.studies.clone(study, given.name)
    return _made(project, f"study/{given.name}", written)


class RelistDeletedStudies(Arguments):
    """What ``relist_deleted_studies`` takes."""

    gone: list[str] = Field(
        default_factory=list,
        description="Names of studies that are gone, to list as deleted where their runs are kept.",
    )


def _relist_deleted_studies(project: Project, given: RelistDeletedStudies) -> Answer:
    project.studies.relist(given.gone)
    return Answer({"deleted": [each.name for each in project.runs.deleted()]})


class ImportCase(Arguments):
    """What ``import_case`` takes."""

    path: str = Field(description=f"The case file. {PATH}")
    name: str | None = Field(
        default=None, description="The new study's name. Without it, the case's own name."
    )
    link: bool = Field(default=False, description=LINK)


def _import_case(project: Project, given: ImportCase) -> Answer:
    path = resolved(project, given.path)
    if not path.is_file():
        raise ProjectError(f"{path} is not a file. It cannot be imported as a case.")
    case = Case.load(path)
    read = outside_entries(project, (path, *case_files(case)))
    stood = _models(project)
    study = project.import_case(case, given.name, link=given.link)
    item = f"study/{study}"
    return Answer(
        {"item": item, "study": study}, item=item, outside=read, also=_added(project, stood)
    )


def _models(project: Project) -> frozenset[str]:
    return frozenset(f"{kind}/{name}" for kind in MODEL_KINDS for name in project.items(kind))


def _added(project: Project, stood: frozenset[str]) -> tuple[str, ...]:
    # A model takes another name than the one it had where the project holds a different one of it.
    return tuple(sorted(_models(project) - stood))


class FirstStudy(Arguments):
    """What ``first_study`` takes."""

    structure: str = Field(description=f"The structure file. {PATH}")
    name: str | None = Field(
        default=None,
        description="The name of the study and its models. Without it, the file's name.",
    )


def _first_study(project: Project, given: FirstStudy) -> Answer:
    path = resolved(project, given.structure)
    study = project.first_study(path, name=given.name)
    item = f"study/{study}"
    return Answer(
        {"item": item, "study": study}, item=item, outside=outside_entries(project, (path,))
    )


class NewModel(Arguments):
    """What ``new_model`` takes."""

    kind: ModelKind = Field(description=KIND)
    name: str = Field(description=NEW_MODEL)


def _new_model(project: Project, given: NewModel) -> Answer:
    written = project.models.new(given.kind, given.name)
    return _made(project, f"{given.kind}/{given.name}", written)


class ForkModel(Arguments):
    """What ``fork_model`` takes."""

    kind: ModelKind = Field(description=KIND)
    source: str = Field(description="The model that the fork follows.")
    name: str = Field(description=NEW_MODEL)
    values: dict[str, JsonValue] | None = Field(
        default=None, description="The values that the fork changes, by their case paths."
    )


def _fork_model(project: Project, given: ForkModel) -> Answer:
    held(project, given.kind, given.source)
    written = project.models.fork(given.kind, given.source, given.name, given.values)
    return _made(project, f"{given.kind}/{given.name}", written)


class ForkModelForStudy(Arguments):
    """What ``fork_model_for_study`` takes."""

    study: str = Field(description=STUDY)
    kind: ModelKind = Field(description=KIND)
    name: str = Field(description=NEW_MODEL)


def _fork_model_for_study(project: Project, given: ForkModelForStudy) -> Answer:
    study = held_study(project, given.study)
    path = f"models.{given.kind}"
    with project_lock(project.root):
        before = {path: own_value(project, "study", study, path)}
        ladder = own_value(project, "study", study, CONTINUATION)
        written = project.models.fork_for_study(study, given.kind, given.name)
        before |= switched_off(project, study, ladder)
    item = f"study/{study}"
    return Answer({"item": item, "file": within(project, written)}, item=item, before=before)


class DeriveModel(Arguments):
    """What ``derive_model`` takes."""

    kind: ModelKind = Field(description=KIND)
    parent: str = Field(description="The model that is copied.")
    name: str = Field(description=NEW_MODEL)
    values: dict[str, JsonValue] = Field(
        description="The values that the copy sets, by their case paths; null removes a value."
    )


def _derive_model(project: Project, given: DeriveModel) -> Answer:
    held(project, given.kind, given.parent)
    written = project.models.derive(given.kind, given.parent, given.name, given.values)
    return _made(project, f"{given.kind}/{given.name}", written)


class RenameModel(Arguments):
    """What ``rename_model`` takes."""

    kind: ModelKind = Field(description=KIND)
    old: str = Field(description="The model's name now.")
    new: str = Field(description=NEW_MODEL)


def _rename_model(project: Project, given: RenameModel) -> Answer:
    held(project, given.kind, given.old)
    written = project.models.rename(given.kind, given.old, given.new)
    return _made(project, f"{given.kind}/{given.new}", written)


class ChoosePhysics(Arguments):
    """What ``choose_physics`` takes."""

    name: str = Field(description="The physics model's name.")
    model: str = Field(description="The registered model to set, such as pnp.")


def _choose_physics(project: Project, given: ChoosePhysics) -> Answer:
    held(project, "physics", given.name)
    earlier: dict[str, Canonicalisable] = dict(
        project.models.choose_physics(given.name, given.model)
    )
    item = f"physics/{given.name}"
    return Answer({"item": item, "earlier": earlier}, item=item, before=earlier)


class SetModelValues(Arguments):
    """What ``set_model_values`` takes."""

    kind: ModelKind = Field(description=KIND)
    name: str = Field(description=MODEL)
    values: dict[str, JsonValue] = Field(
        description="The values to set, by their case paths; null removes a value."
    )
    defaults: list[str] = Field(
        default_factory=list, description="Case paths that the model is to read at their defaults."
    )
    resets: list[str] = Field(
        default_factory=list,
        description="Case paths to reset: a fork follows its source there again, and a correction "
        "takes its validated value.",
    )


def _set_model_values(project: Project, given: SetModelValues) -> Answer:
    held(project, given.kind, given.name)
    paths = dict.fromkeys((*given.values, *given.defaults, *given.resets))
    with project_lock(project.root):
        before = {path: own_value(project, given.kind, given.name, path) for path in paths}
        project.models.set_values(
            given.kind, given.name, given.values, defaults=given.defaults, resets=given.resets
        )
    item = f"{given.kind}/{given.name}"
    return Answer({"item": item}, item=item, before=before)


class PairModel(Arguments):
    """What ``pair_model`` takes."""

    name: str = Field(description="The continuum model's name.")
    molecular: str | None = Field(
        default=None,
        description="The molecular model that the continuum model is built alone over. Without "
        "one, the default is taken again.",
    )


def _pair_model(project: Project, given: PairModel) -> Answer:
    held(project, "continuum", given.name)
    if given.molecular is not None:
        held(project, "molecular", given.molecular)
    project.models.set_built_with(given.name, given.molecular)
    item = f"continuum/{given.name}"
    return Answer({"item": item}, item=item)


class SetLayers(Arguments):
    """What ``set_layers`` takes."""

    name: str = Field(description="The molecular model's name.")
    layers: list[Layer] | None = Field(
        default=None,
        description="The layers that the model is drawn in. Without them, the default layer.",
    )


def _set_layers(project: Project, given: SetLayers) -> Answer:
    held(project, "molecular", given.name)
    project.models.set_layers(given.name, given.layers)
    item = f"molecular/{given.name}"
    return Answer({"item": item}, item=item)


class ExposeValue(Arguments):
    """What ``expose_value`` takes."""

    kind: ModelKind = Field(description=KIND)
    name: str = Field(description=MODEL)
    path: str = Field(description="The case path of a numeric value of the model.")
    on: bool = Field(description="Whether the value is listed, or taken off the list.")
    label: str | None = Field(
        default=None, description="The entry's name. Without it, the last part of the path."
    )
    span: tuple[float | None, float | None] | None = Field(
        default=None,
        description="The entry's range, low then high, an open end null. Without it, the bounds "
        "of the case file.",
    )


def _expose_value(project: Project, given: ExposeValue) -> Answer:
    held(project, given.kind, given.name)
    project.models.set_exposed(
        given.kind, given.name, given.path, given.on, label=given.label, span=given.span
    )
    item = f"{given.kind}/{given.name}"
    return Answer({"item": item}, item=item)


class SaveVariant(Arguments):
    """What ``save_variant`` takes."""

    parent: str = Field(description="The molecular model that the variant is made of.")
    name: str = Field(description="The variant's name.")
    edits: list[dict[str, JsonValue]] = Field(
        description="The variant's whole list of residue edits, charge.edits, as a model file "
        "writes it."
    )
    full_copy: bool = Field(
        default=False,
        alias="copy",
        description="Hold every value in the variant, and do not follow the parent.",
    )


def _save_variant(project: Project, given: SaveVariant) -> Answer:
    held(project, "molecular", given.parent)
    written = project.models.save_variant(
        given.parent, given.name, given.edits, copy=given.full_copy
    )
    return _made(project, f"molecular/{given.name}", written)


class SendBackModel(Arguments):
    """What ``send_back_model`` takes."""

    kind: ModelKind = Field(description=KIND)
    name: str = Field(description="The fork's name.")


def _send_back_model(project: Project, given: SendBackModel) -> Answer:
    held(project, given.kind, given.name)
    with project_lock(project.root):
        source = project.models.built_on(given.kind, given.name).source
        sent = project.models.send_back(given.kind, given.name)
    item = f"{given.kind}/{source}"
    before = {path: stood for path, stood, _ in sent.values}
    return Answer({"item": item, "sent": sent.summary()}, item=item, before=before)


class TakeLibraryModel(Arguments):
    """What ``take_library_model`` takes."""

    source: LibrarySource = Field(
        description="user for the user's own library, or presets for the models that nanopnp ships."
    )
    kind: ModelKind = Field(description=KIND)
    name: str = Field(description="The model's name in the library.")
    study: str | None = Field(
        default=None, description="A study that is to name the copy from then on."
    )


def _take_library_model(project: Project, given: TakeLibraryModel) -> Answer:
    study = None if given.study is None else held_study(project, given.study)
    path = f"models.{given.kind}"
    before: dict[str, Canonicalisable] = {}
    added: list[str] = []

    # Entered once the inputs are copied, which may take minutes.
    @contextmanager
    def around() -> Iterator[None]:
        stood = _models(project)
        if study is None:
            yield
        else:
            before[path] = own_value(project, "study", study, path)
            ladder = own_value(project, "study", study, CONTINUATION)
            yield
            before.update(switched_off(project, study, ladder))
        added.extend(_added(project, stood))

    taken = project.library.take(given.source, given.kind, given.name, study=study, around=around)
    read = project.library.source_files(given.kind, taken)
    model = f"{given.kind}/{taken}"
    item = model if study is None else f"study/{study}"
    # A model that the project held already is taken again under the name that it has there.
    also = tuple(each for each in dict.fromkeys((model, *added)) if each != item)
    return Answer(
        {"item": item, "model": taken},
        item=item,
        before=before or None,
        outside=outside_entries(project, read),
        also=also,
    )


class SaveToLibrary(Arguments):
    """What ``save_to_library`` takes."""

    kind: ModelKind = Field(description=KIND)
    name: str = Field(description=MODEL)
    as_name: str | None = Field(
        default=None, description="The name in the library. Without it, the model's own."
    )
    replace: bool = Field(
        default=False, description="Replace the model of that name in the library."
    )


def _stamps(root: Path) -> dict[Path, tuple[int, int, int]]:
    found: dict[Path, tuple[int, int, int]] = {}
    for path in sorted(root.rglob("*")):
        # The store of a library holds its lock and no part of a model.
        if path.is_file() and path.relative_to(root).parts[0] != "store":
            status = path.stat()
            found[path] = (status.st_mtime_ns, status.st_size, status.st_ino)
    return found


def _replaced(library: Project, kind: ModelKind, name: str) -> dict[str, Canonicalisable] | None:
    # Nothing where no file stands. A name or a file that does not read is refused by the save.
    with suppress(NanopnpError, OSError, ValueError, yaml.YAMLError):
        return {"model": load_yaml(library.path(kind, name).read_text(encoding="utf-8"))}
    return None


def _save_to_library(project: Project, given: SaveToLibrary) -> Answer:
    held(project, given.kind, given.name)
    root = library_root()
    wanted = given.name if given.as_name is None else given.as_name
    # A first save makes the library, whose project file then stands before the model is written.
    held_one = (root / PROJECT_FILENAME).is_file()
    removed: dict[str, Canonicalisable] | None = None
    wrote: list[tuple[Path, str]] = []

    # Entered with the library held and the inputs copied, which may take minutes.
    @contextmanager
    def around() -> Iterator[None]:
        nonlocal removed
        stood = _stamps(root) if held_one else {}
        if given.replace:
            removed = _replaced(Project.open(root, index=False), given.kind, wanted)
        yield
        wrote.extend(
            (path, "replaced" if path in stood else "written")
            for path, stamp in _stamps(root).items()
            if stood.get(path) != stamp
        )

    written = project.library.save(
        given.kind, given.name, as_name=given.as_name, replace=given.replace, around=around
    )
    outside = tuple(
        entry for path, did in wrote for entry in outside_entries(project, (path,), did)
    )
    item = f"{given.kind}/{given.name}"
    return Answer(
        {"item": item, "file": within(project, written)},
        item=item,
        removed=removed,
        outside=outside,
    )


class TakeLibraryUpdate(Arguments):
    """What ``take_library_update`` takes."""

    kind: ModelKind = Field(description=KIND)
    name: str = Field(description=MODEL)
    paths: list[str] | None = Field(
        default=None,
        description="The case paths to take, of those that the update lists. Without them, all.",
    )


def _take_library_update(project: Project, given: TakeLibraryUpdate) -> Answer:
    held(project, given.kind, given.name)
    before: dict[str, Canonicalisable] = {}
    read = project.library.source_files(given.kind, given.name, ())

    # Entered once the inputs are copied, which may take minutes.
    @contextmanager
    def around() -> Iterator[None]:
        nonlocal read
        update = project.library.update(given.kind, given.name)
        for path, *_ in () if update is None else update.rows:
            if given.paths is None or path in given.paths:
                # Not the value that the update gives, which a fork may read from its source.
                before[path] = own_value(project, given.kind, given.name, path)
        read = project.library.source_files(given.kind, given.name, list(before))
        yield

    project.library.take_update(given.kind, given.name, given.paths, around=around)
    item = f"{given.kind}/{given.name}"
    return Answer(
        {"item": item, "paths": list(before)},
        item=item,
        before=before,
        outside=outside_entries(project, read),
    )


class AddInput(Arguments):
    """What ``add_input`` takes."""

    path: str = Field(description=f"The file. {PATH}")
    link: bool = Field(default=False, description=LINK)


def _add_input(project: Project, given: AddInput) -> Answer:
    path = resolved(project, given.path)
    kept = project.inputs.add(path, link=given.link)
    return Answer({"file": within(project, kept)}, outside=outside_entries(project, (path,)))


class EmbedInput(Arguments):
    """What ``embed_input`` takes."""

    path: str = Field(description=f"A linked input file. {PATH}")


def _embed_input(project: Project, given: EmbedInput) -> Answer:
    path = resolved(project, given.path)
    kept = project.inputs.embed(path)
    return Answer({"file": within(project, kept)}, outside=outside_entries(project, (path,)))


ACTIONS: tuple[Action, ...] = (
    Action(
        "reset_value",
        "change",
        "Remove a value from a study or a model, so that it reads its default again. A "
        "correction of a physics model takes its validated value.",
        ResetValue,
        (
            "Project.items",
            "Project.path",
            "Project.reset",
            "Project.value",
            "ProjectStudies.case",
        ),
        _reset_value,
    ),
    Action(
        "new_study",
        "change",
        "Make a study that names one molecular, one continuum and one physics model of the "
        "project.",
        NewStudy,
        ("Project.items", "ProjectStudies.new"),
        _new_study,
    ),
    Action(
        "clone_study",
        "change",
        "Copy a study and its sweep under a new name. The copy has no runs.",
        CloneStudy,
        ("Project.items", "ProjectStudies.clone"),
        _clone_study,
    ),
    Action(
        "relist_deleted_studies",
        "change",
        "Bring the project's list of deleted studies in line with the studies that it holds.",
        RelistDeletedStudies,
        ("ProjectRuns.deleted", "ProjectStudies.relist"),
        _relist_deleted_studies,
    ),
    Action(
        "import_case",
        "change",
        "Import a case file as a study and the models that it is made of, with its input files.",
        ImportCase,
        ("Case.load", "Project.import_case", "Project.items"),
        _import_case,
    ),
    Action(
        "first_study",
        "change",
        "Make the first study of a project that holds no model and no study, from a structure "
        "file.",
        FirstStudy,
        ("Project.first_study",),
        _first_study,
    ),
    Action(
        "new_model",
        "change",
        "Make a model that holds no value yet; a physics model holds the validated corrections.",
        NewModel,
        ("ProjectModels.new",),
        _new_model,
    ),
    Action(
        "fork_model",
        "change",
        "Make a fork of a model: a new model that follows it and holds only what it changes.",
        ForkModel,
        ("Project.items", "ProjectModels.fork"),
        _fork_model,
    ),
    Action(
        "fork_model_for_study",
        "change",
        "Fork the model of one kind that a study names, and name the fork in the study.",
        ForkModelForStudy,
        ("Project.items", "Project.path", "Project.value", "ProjectModels.fork_for_study"),
        _fork_model_for_study,
    ),
    Action(
        "derive_model",
        "change",
        "Copy a model, with values set or removed, as a new model that follows none.",
        DeriveModel,
        ("Project.items", "ProjectModels.derive"),
        _derive_model,
    ),
    Action(
        "rename_model",
        "change",
        "Rename a model, and every name of it that the project holds.",
        RenameModel,
        ("Project.items", "ProjectModels.rename"),
        _rename_model,
    ),
    Action(
        "choose_physics",
        "change",
        "Set the registered model of a physics model, and every value that must change with it.",
        ChoosePhysics,
        ("Project.items", "ProjectModels.choose_physics"),
        _choose_physics,
    ),
    Action(
        "set_model_values",
        "change",
        "Set several values of a model in one write. All of them are written, or none.",
        SetModelValues,
        ("Project.items", "Project.path", "ProjectModels.set_values"),
        _set_model_values,
    ),
    Action(
        "pair_model",
        "change",
        "Choose the molecular model that a continuum model is built alone over.",
        PairModel,
        ("Project.items", "ProjectModels.set_built_with"),
        _pair_model,
    ),
    Action(
        "set_layers",
        "change",
        "Set the layers that a molecular model is drawn in.",
        SetLayers,
        ("Project.items", "ProjectModels.set_layers"),
        _set_layers,
    ),
    Action(
        "expose_value",
        "change",
        "List a value of a model among those that its studies show first, or take it off the list.",
        ExposeValue,
        ("Project.items", "ProjectModels.set_exposed"),
        _expose_value,
    ),
    Action(
        "save_variant",
        "change",
        "Save a molecular model with residue edits as a variant of another one.",
        SaveVariant,
        ("Project.items", "ProjectModels.save_variant"),
        _save_variant,
    ),
    Action(
        "send_back_model",
        "change",
        "Move every value that a fork holds into the model that it follows. The studies of that "
        "model and of its other forks then read them.",
        SendBackModel,
        ("Project.items", "ProjectModels.built_on", "ProjectModels.send_back"),
        _send_back_model,
    ),
    Action(
        "take_library_model",
        "change",
        "Copy a model of the user's library, or one that nanopnp ships, into the project with "
        "its input files.",
        TakeLibraryModel,
        (
            "Project.items",
            "Project.path",
            "Project.value",
            "ProjectLibrary.source_files",
            "ProjectLibrary.take",
        ),
        _take_library_model,
    ),
    Action(
        "save_to_library",
        "change",
        "Save a model of the project with its input files to the user's library, which all of "
        "the user's projects share.",
        SaveToLibrary,
        ("Project.items", "Project.path", "ProjectLibrary.save"),
        _save_to_library,
    ),
    Action(
        "take_library_update",
        "change",
        "Write into a model what its source in a library has changed since the model was taken.",
        TakeLibraryUpdate,
        (
            "Project.items",
            "Project.path",
            "ProjectLibrary.source_files",
            "ProjectLibrary.take_update",
            "ProjectLibrary.update",
        ),
        _take_library_update,
    ),
    Action(
        "add_input",
        "change",
        "Copy a file into the project's inputs folder, or with link check it and leave it where "
        "it lies.",
        AddInput,
        ("ProjectInputs.add",),
        _add_input,
    ),
    Action(
        "embed_input",
        "change",
        "Copy a linked input file into the project, and make each item that names it name the "
        "copy.",
        EmbedInput,
        ("ProjectInputs.embed",),
        _embed_input,
    ),
)
"""The actions that change studies, models, the library and the inputs."""
