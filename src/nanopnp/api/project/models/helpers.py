"""What a model's file holds, read and worded for the parts that use it."""

from __future__ import annotations

import copy
from collections.abc import Iterable, Mapping, Sequence
from functools import cache
from pathlib import Path
from typing import Any

from nanopnp.api.project.folder import ProjectError, _body, _copied, _holds, _linked
from nanopnp.api.project.models.records import ModelUsers
from nanopnp.core.errors import UnknownNameError
from nanopnp.io import case as schema
from nanopnp.io.case import CaseValidationError, FieldValue
from nanopnp.io.case_paths import UnknownCasePathError, field_at, rebase_inputs, schema_default
from nanopnp.io.defaults import VALIDATED_CORRECTIONS
from nanopnp.io.models import HEADER_KEYS, ModelKind, _is_default, _value_in
from nanopnp.io.store import atomic_write_bytes
from nanopnp.materials.corrections import load_corrections
from nanopnp.physics.registry import declaration

# What a model lacks of a whole case, so that it validates and walks alone. No stage up to a
# kind's ``BUILD_UPTO`` reads a value of it, so a model built alone keys as its studies do.
BUILD_LAYER: Mapping[str, Any] = {
    "electrolyte": {
        "species": [{"name": "Na+", "z": 1}, {"name": "Cl-", "z": -1}],
        "concentration_M": 0.15,
    },
    "boundary_conditions": {"bias_V": 0.0},
}

OWN_OUTLINE: tuple[str, ...] = ("geometry.pore", "inputs.profile", "inputs.mesh")
"""The values with which a continuum model draws its own pore, and reads no molecular model."""


def _replaced(staged: Sequence[tuple[Path, Path]]) -> None:
    # Each staged file put in its place; where one cannot be, those before it are put back.
    before = [(place, place.read_bytes()) for _, place in staged]
    for count, (ready, place) in enumerate(staged):
        try:
            ready.replace(place)
        except OSError:
            for put, content in before[:count]:
                atomic_write_bytes(put, content)
            raise


def own_outline(body: Mapping[str, Any]) -> str | None:
    """Return the value of :data:`OWN_OUTLINE` a continuum model's body sets, or None."""
    return next((path for path in OWN_OUTLINE if _holds(body, path)), None)


def read_corrections(body: Mapping[str, Any]) -> Mapping[str, str]:
    """Return each validated correction that the equations of a physics model's body read."""
    model = str(_value_in(body, "physics.model") or schema_default("physics.model")[1])
    try:
        unread = declaration(model).unread
    except UnknownNameError:  # the body is refused for its model, and nothing else is known of it
        return {}
    return {path: value for path, value in VALIDATED_CORRECTIONS.items() if path not in unread}


def _validated(kind: ModelKind, body: Mapping[str, Any], paths: Iterable[str]) -> dict[str, str]:
    # The validated value of each path that is a correction the body's equations read.
    if kind != "physics":
        return {}
    read = read_corrections(body)
    return {path: read[path] for path in paths if path in read}


def _own_layer(body: Mapping[str, Any], location: Path) -> dict[str, Any]:
    # The values a model's file holds itself, each input path absolute, as a study merges them.
    return rebase_inputs(_copied(_without_header(body)), location.parent)


def _without_header(body: Mapping[str, Any]) -> dict[str, Any]:
    return {key: value for key, value in body.items() if key not in HEADER_KEYS}


def _listed(location: Path, body: Mapping[str, Any]) -> list[Any] | None:
    # The exposed list a study reads: the file's, else for a linked variant its source's.
    listed = body.get("exposes")
    if not isinstance(listed, list) and _linked(body):
        listed = _body(location.parent / str(body["variant_of"].get("model"))).get("exposes")
    return listed if isinstance(listed, list) else None


def _same_as_source(source: Mapping[str, Any], path: str, value: FieldValue) -> bool:
    # Whether a linked variant reads the value from its source without holding it. A source with
    # no value reads the schema's default, unless it lacks an optional block that the value would
    # switch on, as `charge` for the pH.
    if _holds(source, path):
        return bool(_value_in(source, path) == value)
    if value in ([], {}):
        return _is_default(path, value)
    parts = path.split(".")
    for depth in range(1, len(parts)):
        block = ".".join(parts[:depth])
        if not _holds(source, block) and schema_default(block) == (True, None):
            return False
    return _is_default(path, value)


def _read(location: Path) -> dict[str, Any]:
    try:
        return _body(location)
    except ProjectError:
        raise ProjectError(
            f"{location.name} cannot be read as a YAML mapping, so whether it names the model "
            "is unknown. Repair the file first.",
            file=str(location),
        ) from None


def _renamed(value: str, new: str) -> str:
    # The path keeps its folder and takes the new name as its file's.
    return f"{value[: len(value) - len(Path(value).name)]}{new}.yaml"


def _sweep_names(body: Mapping[str, Any], path: str) -> list[tuple[Any, str | int]]:
    # Each place a sweep's axes set the path to a file: a value of the single-path form, by its
    # list and index, or an assignment, by its mapping and the path.
    found: list[tuple[Any, str | int]] = []
    axes = body.get("axes")
    for axis in axes if isinstance(axes, list) else []:
        if not isinstance(axis, dict):
            continue
        values = axis.get("values")
        if axis.get("path") == path and isinstance(values, list):
            found.extend(
                (values, index) for index, value in enumerate(values) if isinstance(value, str)
            )
        assignments = axis.get("assignments")
        found.extend(
            (assignment, path)
            for assignment in (assignments if isinstance(assignments, list) else [])
            if isinstance(assignment, dict) and isinstance(assignment.get(path), str)
        )
    return found


def _used_by(name: str, users: ModelUsers) -> str:
    # The sentence that names a model's users; empty where it has none.
    words = [
        words
        for words in (
            _named("the study", "the studies", users.studies),
            _named("the sweep of the study", "the sweeps of the studies", users.sweeps),
            _named("the linked variant", "the linked variants", users.forks),
            _named("the continuum model", "the continuum models", users.pairings),
        )
        if words
    ]
    return f"{name} is used by {_and(words)}." if words else ""


def _named(one: str, many: str, names: Sequence[str]) -> str:
    if not names:
        return ""
    return f"{one if len(names) == 1 else many} {_and(names)}"


def _and(words: Sequence[str]) -> str:
    return words[0] if len(words) == 1 else f"{', '.join(words[:-1])} and {words[-1]}"


def _exposes(entry: object, path: str) -> bool:
    return isinstance(entry, dict) and entry.get("path") == path


@cache
def _permittivities() -> Mapping[str, float]:
    parameters = schema.Electrolyte.model_fields["parameters"].default
    dielectrics = load_corrections(parameters).dielectrics
    return {"protein": dielectrics.protein, "membrane": dielectrics.membrane}


def _build_layer(*, idealised: bool) -> dict[str, Any]:
    # An idealised pore's only solid is the membrane.
    solids = {
        name: value
        for name, value in _permittivities().items()
        if name == "membrane" or not idealised
    }
    layer = copy.deepcopy(dict(BUILD_LAYER))
    layer["physics"] = {"solid_permittivities": solids}
    return layer


def _check_fields(paths: Iterable[str]) -> None:
    # A path that is no field has no default to go back to: a typing error, which would leave the
    # value meant as it is, or a place in a list, which is set whole.
    for path in paths:
        try:
            field_at(path)
        except UnknownCasePathError as error:
            raise CaseValidationError(str(error), case_paths=(path,)) from None
        if any(part.isdigit() for part in path.split(".")):
            raise CaseValidationError(
                f"{path} is in a list, which is set or reset whole.", case_paths=(path,)
            )


def _named_for(error: CaseValidationError, staged: Path, location: Path) -> CaseValidationError:
    # The refusal of a staged file, which is gone once the refusal is read, about the file it is of.
    return CaseValidationError(
        error.message.replace(staged.name, location.name),
        error.errors,
        case_paths=error.case_paths,
        file=None if error.file is None else error.file.replace(staged.name, location.name),
        rule=error.rule,
    )


def _check_leaf(path: str, value: FieldValue, location: Path) -> None:
    try:
        field_at(path).validate(value)
    except UnknownCasePathError as error:
        raise CaseValidationError(
            f"{path}: {error}", case_paths=(path,), file=str(location)
        ) from None
