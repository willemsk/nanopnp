"""What is wrong with a project, and each value of an item away from its default."""

from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any

import yaml
from pydantic import JsonValue
from pydantic_core import to_jsonable_python

from nanopnp.api.project.folder import (
    ProjectError,
    ProjectFolder,
    _body,
    _delete,
    _holds,
    _linked,
    _overlap,
)
from nanopnp.api.project.models import ProjectModels, read_corrections
from nanopnp.api.project.plugins import refusal_of
from nanopnp.api.project.studies import ProjectStudies
from nanopnp.core.errors import NanopnpError
from nanopnp.core.paths import without_root
from nanopnp.core.plugins import PluginKind, plugin_kinds
from nanopnp.io.case_paths import (
    block_keys,
    block_paths,
    input_paths,
    read_default,
    schema_default,
    value_at,
)
from nanopnp.io.defaults import VALIDATED_CORRECTIONS, Change, mapping_changes
from nanopnp.io.defaults import changes as case_changes
from nanopnp.io.models import (
    MODEL_KINDS,
    _holder,
    _value_in,
    leaves,
    owner_of,
    read_model_file,
    refuse_earlier_model,
)
from nanopnp.io.project import (
    ITEM_KINDS,
    ITEM_SUITES,
    PROJECT_FILENAME,
    ItemKind,
    ProjectFormatError,
    Suite,
    item_reference,
    read_project,
    valid_name,
)
from nanopnp.pipeline.case import resolve

__all__ = ["Problem", "caused", "changes", "problems", "reset", "value"]


@dataclass(frozen=True)
class Problem:
    """One thing wrong with a project: an item, the case path, what is wrong and where to fix it.

    Parameters
    ----------
    item
        The item as ``<kind>/<name>``; ``None`` for the project file itself.
    path
        The dotted case path the refusal names; ``None`` where it names none.
    suite
        The suite whose tool edits the item or the path: the library's, or a plugin's; ``None``
        for the project file itself.
    paths
        Every case path the refusal names, ``path`` the first.
    """

    item: str | None
    path: str | None
    message: str
    suite: str | None
    paths: tuple[str, ...] = ()

    def summary(self) -> dict[str, str | None]:
        """Return this problem as plain data."""
        return {
            "item": self.item,
            "path": self.path,
            "message": self.message,
            "suite": self.suite,
        }


def changes(
    folder: ProjectFolder, studies: ProjectStudies, kind: ItemKind, name: str
) -> tuple[Change, ...]:
    """Return each value of an item away from its default, and each override of a study.

    A variant's changes are its differences from its parent, each ``default`` the parent's
    value. A correction that a physics model's equations read and its file leaves unset is off, so
    it is listed as ``none``.
    """
    if kind == "study":
        return case_changes(studies.case(name))
    if kind not in MODEL_KINDS:
        return ()
    location = folder.path(kind, name)
    body = _body(location)
    link = body.get("variant_of")
    if isinstance(link, dict) and (location.parent / str(link.get("model"))).is_file():
        own = dict(leaves(read_model_file(kind, location, rebase=False).body))
        parent = dict(
            leaves(read_model_file(kind, location.parent / link["model"], rebase=False).body)
        )
        return tuple(
            Change(path, "value", owner_of(path), own.get(path), parent.get(path))
            for path in sorted({*own, *parent})
            if own.get(path) != parent.get(path)
        )
    found = mapping_changes(body)
    if kind != "physics" or _linked(body):
        return found
    unset = (
        Change(path, "value", owner_of(path), "none", validated)
        for path, validated in read_corrections(body).items()
        if not _holds(body, path)
    )
    return tuple(sorted((*found, *unset), key=lambda change: change.path))


def value(
    folder: ProjectFolder, studies: ProjectStudies, kind: ItemKind, name: str, path: str
) -> JsonValue:
    """Return the value an item reads at a case path: its own, its source's, or the default.

    A study's is the one it runs with, and ``models.<kind>`` gives the model's name. A correction
    that a physics model's equations read and no file sets is off, so it is ``none``. A block of a
    model holds each of its fields so, without those that another kind of model or the study owns.

    Raises
    ------
    ProjectError
        If the path belongs to another kind of model, or it has no value and no default.
    CaseValidationError
        If the item is refused.
    UnknownCasePathError
        If the path names no field, or lies in a block that the study's case leaves out.
    """
    if kind == "study":
        for shown in studies.values(name):
            if shown.path == path:
                return shown.value
        found = value_at(studies.case(name), path)
        if isinstance(found, Path) and path.startswith("models."):
            # A file outside the project may bear a name that no item takes.
            own = valid_name(found.stem) and folder.path(path.removeprefix("models."), found.stem)
            return found.stem if own and own.resolve() == found.resolve() else str(found)
        if found is None:
            case = studies.case(name)
            _, found = read_default(path, lambda other: value_at(case, other))
        read: JsonValue = to_jsonable_python(found)
        return read
    has_default, _ = schema_default(path)
    owner = owner_of(path)
    if owner != kind:
        raise ProjectError(
            f"{path} belongs to {_holder(owner)}, not to the {kind} model {name!r}.",
            case_paths=(path,),
        )
    body = read_model_file(kind, folder.path(kind, name), rebase=False).body
    if path in block_paths():
        return _block_read(kind, body, path)
    held = _read_at(kind, body, path)
    if held is None and not has_default:
        raise ProjectError(
            f"The {kind} model {name!r} sets no {path}, which has no default.", case_paths=(path,)
        )
    return held


def _read_at(kind: ItemKind, body: Mapping[str, Any], path: str) -> JsonValue:
    held: JsonValue = to_jsonable_python(_value_in(body, path))
    if held is None and kind == "physics" and path in read_corrections(body):
        return "none"
    if held is None:
        _, default = read_default(path, lambda other: _value_in(body, other))
        held = to_jsonable_python(default)
    return held


def _block_read(kind: ItemKind, body: Mapping[str, Any], path: str) -> JsonValue:
    held = _value_in(body, path)
    if held is None and schema_default(path) == (True, None):
        return None  # an optional block that the model leaves out
    keys = dict.fromkeys((*block_keys(path), *(held if isinstance(held, dict) else ())))
    return {
        key: _block_read(kind, body, at) if at in block_paths() else _read_at(kind, body, at)
        for key in keys
        if owner_of(at := f"{path}.{key}") == kind
    }


def reset(
    folder: ProjectFolder, studies: ProjectStudies, kind: ItemKind, name: str, path: str
) -> None:
    """Remove a value from the item that sets it, so that it reads its default again.

    A correction that a physics model reads takes its validated value instead, written into the
    model, since one that no file sets is off; a fork's own value still gives way to its source's.
    A study's value that a fork reads from its source is reset in the fork, which then holds the
    default, and the source keeps its value for every other study.

    Raises
    ------
    ProjectError
        If no item sets the path, or a fork reads a value that has no default from its source.
    CaseValidationError
        If the fork is refused with the default, or the model is of an earlier release.
    """
    with folder.changing():
        target_kind, target = kind, name
        if kind == "study":
            record = studies.case(name).models_record
            owner = owner_of(path)
            if record is not None and path not in record.overrides and owner in record.kinds:
                file = next(f for f in record.files if f.kind == owner)
                target_kind, target = owner, file.path.stem
        location = folder.path(target_kind, target)
        body = _body(location)
        if target_kind in MODEL_KINDS:
            refuse_earlier_model(target_kind, body, str(location))
        forked = _linked(body)
        correction = target_kind == "physics" and path in VALIDATED_CORRECTIONS
        if correction and (kind == "study" or not forked):
            # A fork's equations may be its source's. Any other file is read as it is, so that a
            # reset still repairs one that is refused.
            read = read_corrections(
                read_model_file("physics", location, rebase=False).body if forked else body
            )
            if path in read:
                ProjectModels(folder).set_values("physics", target, {path: read[path]})
                return
        if kind == "study" and target_kind in MODEL_KINDS and forked:
            ProjectModels(folder).set_values(target_kind, target, {}, defaults=(path,))
            return
        if not _delete(body, path):
            raise ProjectError(f"{target_kind} {target!r} sets no {path}.", case_paths=(path,))
        folder.write_item(target_kind, target, body)


def problems(folder: ProjectFolder, studies: ProjectStudies) -> tuple[Problem, ...]:
    """Return each missing file, mismatched name, refused item and missing input.

    A plugin's item is listed only while its plugin is registered. A project file that no longer
    reads comes first: the items are then those it held when it was last read.
    """
    found: list[Problem] = []
    try:
        read_project(folder.root)
    except (ProjectFormatError, OSError) as error:
        said = error.message if isinstance(error, ProjectFormatError) else str(error)
        found.append(
            Problem(
                None,
                None,
                f"{PROJECT_FILENAME} does not read, so no change is saved to it. Repair the "
                f"file first. {said}",
                None,
            )
        )
    for kind in ITEM_KINDS:
        for name in folder.names(kind):
            found.extend(_problems_of(folder, studies, kind, name))
    registered = plugin_kinds()
    for plugin_kind, names in folder.file.library.plugins.items():
        added = registered.get(plugin_kind)
        if added is not None:
            for name in names:
                found.extend(_plugin_problems(folder, added, name))
    shown: list[Problem] = []
    for problem in found:
        message = without_root(problem.message, folder.root)
        # A study refused for a model's file repeats that model's problem: list the cause once.
        if (
            problem.item is not None
            and problem.item.startswith("study/")
            and any(other.message == message for other in shown)
        ):
            continue
        shown.append(replace(problem, message=message))
    return tuple(shown)


def caused(
    stood: Sequence[Problem], now: Iterable[Problem], item: str, path: str
) -> tuple[Problem, ...]:
    """Return the problems of ``now`` that a change of ``path`` in ``item`` gave the project.

    ``stood`` holds the problems before the change.
    """
    said = {(each.item, each.message) for each in stood}
    refused = {(each.item, at) for each in stood for at in each.paths}
    # The items that were refused for this value. A refusal may name the first of several bad values
    # alone, so one put right shows the next; a model's hides those of each study that reads it.
    mended = {each.item for each in stood if _overlap((path,), each.paths)}

    def stands(problem: Problem) -> bool:
        if (problem.item, problem.message) in said:
            return True
        if _overlap((path,), problem.paths):
            return False
        if mended & {problem.item, item}:
            return True
        return bool(problem.paths) and all((problem.item, at) in refused for at in problem.paths)

    return tuple(problem for problem in now if not stands(problem))


def _problems_of(
    folder: ProjectFolder, studies: ProjectStudies, kind: ItemKind, name: str
) -> list[Problem]:
    item, suite = item_reference(kind, name), ITEM_SUITES[kind]
    location = folder.path(kind, name)
    if not location.is_file():
        return [Problem(item, None, f"{location} is indexed, but the file does not exist.", suite)]
    try:
        body = _body(location)
    except (OSError, ProjectError, yaml.YAMLError, ValueError) as error:  # not UTF-8
        # A refusal of the body names its file itself.
        said = (
            str(error)
            if isinstance(error, ProjectError)
            else f"{location} is not readable: {error}"
        )
        return [Problem(item, None, said, suite)]
    found: list[Problem] = []
    if body.get("name") != name:
        found.append(
            Problem(
                item,
                "name",
                f"The file is {location.name}, but its name: is {body.get('name')!r}. "
                "Make the two the same.",
                suite,
            )
        )
    for dotted, value in input_paths(body).items():
        resolved = folder.resolved(kind, value)
        if not resolved.is_file():
            where = ITEM_SUITES[kind] if kind != "study" else _owner_suite(dotted)
            found.append(Problem(item, dotted, f"{resolved} does not exist", where, (dotted,)))
    try:
        if kind == "study":
            # Resolved as well as read, so a study its own models cannot run with is listed.
            case = studies.case(name)
            resolve(case, base=case.source.base)
        else:
            read_model_file(kind, location, rebase=False)
    except (NanopnpError, FileNotFoundError, ValueError) as error:
        where_path = _error_path(error)
        refused = _owner_suite(where_path) if where_path and kind == "study" else suite
        paths = error.case_paths if isinstance(error, NanopnpError) else ()
        found.append(Problem(item, where_path, str(error), refused, paths))
    return found


def _plugin_problems(folder: ProjectFolder, found: PluginKind, name: str) -> list[Problem]:
    item, suite = item_reference(found.kind, name), found.suite
    location = folder.path(found.kind, name)
    if not location.is_file():
        return [Problem(item, None, f"{location} is indexed, but the file does not exist.", suite)]
    try:
        body = _body(location)
    except (OSError, ProjectError, yaml.YAMLError, ValueError) as error:
        said = (
            str(error)
            if isinstance(error, ProjectError)
            else f"{location} is not readable: {error}"
        )
        return [Problem(item, None, said, suite)]
    problems: list[Problem] = []
    if body.get("name") != name:
        problems.append(
            Problem(
                item,
                "name",
                f"The file is {location.name}, but its name: is {body.get('name')!r}. "
                "Make the two the same.",
                suite,
            )
        )
    refused = refusal_of(found, body)
    if refused is not None:
        problems.append(Problem(item, None, f"{location}: {refused}", suite))
    return problems


def _error_path(error: Exception) -> str | None:
    paths = error.case_paths if isinstance(error, NanopnpError) else ()
    return paths[0] if paths else None


def _owner_suite(path: str | None) -> Suite:
    return ITEM_SUITES[owner_of(path)] if path else "study"
