"""A project's studies: made of one model of each kind, with their own values and variables."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from pydantic import JsonValue
from pydantic_core import to_jsonable_python

from nanopnp.api.case import Case
from nanopnp.api.project.folder import (
    ProjectError,
    ProjectFolder,
    _body,
    _changing,
    _corrected,
    _delete,
    _text,
)
from nanopnp.core.errors import UnknownNameError
from nanopnp.io.case import SCHEMA, CaseValidationError, FieldValue, current
from nanopnp.io.case_paths import (
    SEQUENCE_INDEX,
    UnknownCasePathError,
    schema_bounds,
    value_at,
)
from nanopnp.io.models import METADATA_KEYS, MODEL_KINDS, Kind, ModelKind, _put, leaves, owner_of
from nanopnp.io.project import FOLDERS
from nanopnp.io.store import _flush
from nanopnp.io.variables import field_unit

__all__ = ["ProjectStudies", "StudyValue", "described"]


@dataclass(frozen=True)
class StudyValue:
    """One value a study shows: who owns it, its name, field, unit, range, and both its values.

    Parameters
    ----------
    kind
        The model that owns the field, or ``study`` for a key the study owns.
    name
        The name a model exposes the value under; the dotted path for any other value.
    low, high
        The exposed range, else the field's schema bounds; ``None`` where there is none.
    model
        The value the study's model gives the field; ``None`` for a key the study owns.
    study
        The study's own value or override, resolved; ``None`` where the study sets none.
    """

    kind: Kind
    name: str
    path: str
    unit: str
    low: float | None
    high: float | None
    model: JsonValue
    study: JsonValue

    @property
    def value(self) -> JsonValue:
        """The value the study runs with: its own where it sets one, else its model's."""
        return self.study if self.study is not None else self.model


class ProjectStudies:
    """The studies of a project, each a case that pairs one model of each kind."""

    def __init__(self, folder: ProjectFolder) -> None:
        self._folder = folder

    def case(self, name: str) -> Case:
        """Read a study as the one case it resolves to."""
        return Case.load(self._folder.path("study", name))

    @_changing
    def new(self, name: str, molecular: str, continuum: str, physics: str) -> Path:
        """Create a study that pairs one model of each kind and sets no value; return its file.

        Raises
        ------
        ProjectError
            If the name is not an item name or is taken, or the project holds no such model.
        CaseValidationError
            If the three models form no case; nothing is written.
        """
        self._folder.free_name("study", name)
        named = dict(zip(MODEL_KINDS, (molecular, continuum, physics), strict=True))
        paths = {kind: self._model_path(kind, model) for kind, model in named.items()}
        return self._checked_study(name, {"schema": SCHEMA, "name": name, "models": paths})

    @_changing
    def set_value(self, name: str, path: str, value: FieldValue) -> None:
        """Set one value of a study, or with ``None`` remove it; nothing is written if refused.

        ``models.<kind>`` takes the name of a model of the project. Any other path is the
        study's own key, or an override of the value its model gives. The study is written only
        when it reads as a case; a value its models cannot run with is a problem of the study
        (``Project.problems``), at its path. A study already refused for the value at ``path``
        and for another is written too, still refused for the other.

        Raises
        ------
        ProjectError
            If the path is a file's header or a variable, the project holds no model of the
            name, or the study sets no such value to remove.
        CaseValidationError
            If the edited study is refused.
        """
        head = path.split(".", 1)[0]
        if head == "variables":
            raise ProjectError(
                f"{path} is a variable. Set it with set_variable.", case_paths=(path,)
            )
        if head in METADATA_KEYS and not path.startswith("models."):
            raise ProjectError(
                f"{path} is the study file's own. It is not a value to set.", case_paths=(path,)
            )
        body = _body(self._folder.path("study", name))
        if path.startswith("models.") and value is not None:
            kind = next((k for k in MODEL_KINDS if f"models.{k}" == path), None)
            if kind is None:
                raise ProjectError(
                    f"{path}: models: holds {', '.join(MODEL_KINDS)} only.", case_paths=(path,)
                )
            value = self._model_path(kind, str(value))
        if value is None:
            if not _delete(body, path):
                raise ProjectError(f"The study {name!r} sets no {path}.", case_paths=(path,))
        else:
            _put(body, path, value)
        self._checked_study(name, body, edited=(path,))

    @_changing
    def set_variable(
        self,
        name: str,
        variable: str,
        *,
        value: float | None = None,
        expression: str | None = None,
        unit: str = "dimensionless",
    ) -> None:
        """Define a variable of a study by its value or its expression; with neither, remove it.

        Raises
        ------
        ProjectError
            If both a value and an expression are given, or the study defines no such variable
            to remove.
        CaseValidationError
            If the edited study is refused: the name, the expression, the unit, or a field that
            reads the variable; nothing is written.
        """
        if value is not None and expression is not None:
            raise ProjectError(
                f"{variable} takes a value or an expression, not both. Give one of the two."
            )
        body = _body(self._folder.path("study", name))
        defined = body.get("variables")
        block: dict[str, Any] = dict(defined) if isinstance(defined, dict) else {}
        if value is None and expression is None:
            if block.pop(variable, None) is None:
                raise ProjectError(f"The study {name!r} defines no variable {variable!r}.")
        else:
            entry = {"value": value} if value is not None else {"expression": expression}
            block[variable] = {**entry, "unit": unit}
        head: dict[str, Any] = {key: body.pop(key) for key in ("schema", "name") if key in body}
        body.pop("variables", None)
        if block:
            head["variables"] = block
        self._checked_study(name, {**head, **body})

    def values(self, name: str) -> tuple[StudyValue, ...]:
        """Return the values a study shows: each model's exposed values, then the rest it sets.

        The exposed values come in model order, molecular, continuum then physics; then each
        key the study owns and sets; then each override of a value a model does not expose.

        Raises
        ------
        CaseValidationError
            If the study is refused.
        """
        case = self.case(name)
        record = case.models_record
        overrides = {
            path: (to_jsonable_python(model), to_jsonable_python(study))
            for path, (model, study) in (record.overrides.items() if record is not None else ())
        }
        found: list[StudyValue] = []
        files = {file.kind: file for file in record.files} if record is not None else {}
        for kind in MODEL_KINDS:
            for exposed in files[kind].exposed if kind in files else ():
                own = overrides.pop(exposed.path, None)
                found.append(
                    StudyValue(
                        kind,
                        exposed.name,
                        exposed.path,
                        exposed.unit,
                        exposed.low,
                        exposed.high,
                        _case_value(case, exposed.path, exposed.default) if own is None else own[0],
                        None if own is None else own[1],
                    )
                )
        shown = {value.path for value in found}
        for path, _ in leaves(_body(self._folder.path("study", name))):
            head = path.split(".", 1)[0]
            if head in METADATA_KEYS or head == "variables" or path in shown:
                continue
            if owner_of(path) == "study":
                own_value = to_jsonable_python(value_at(case, path))
                found.append(StudyValue("study", path, path, *described(path), None, own_value))
        for path, (model, study) in sorted(overrides.items()):
            found.append(StudyValue(owner_of(path), path, path, *described(path), model, study))
        return tuple(found)

    def _model_path(self, kind: ModelKind, model: str) -> str:
        location = self._folder.path(kind, model)
        if model not in self._folder.names(kind) or not location.is_file():
            raise ProjectError(f"The project holds no {kind} model {model!r}.")
        return f"../{FOLDERS[kind]}/{model}.yaml"

    def _checked_study(
        self, name: str, body: Mapping[str, Any], *, edited: tuple[str, ...] = ()
    ) -> Path:
        # Staged beside the study, where its model paths read, and moved into place only once it
        # reads as a case, or where the paths ``edited`` put right one refused value of several.
        location = self._folder.path("study", name)
        location.parent.mkdir(parents=True, exist_ok=True)
        if "schema" in body:
            # Written under the identifier whose keys it may now hold.
            body = {**body, "schema": current(body["schema"])}
        staged = location.with_name(f".{location.name}.staged")
        staged.write_text(_text(body), encoding="utf-8")
        try:
            try:
                Case.load(staged)
            except CaseValidationError as error:
                if not _corrected(edited, lambda: Case.load(location), error):
                    raise
            _flush(staged)
            staged.replace(location)
        finally:
            staged.unlink(missing_ok=True)
        self._folder.add_to_index("study", name)
        return location


def _case_value(case: Case, path: str, absent: FieldValue) -> JsonValue:
    # A value whose block the case leaves out, such as the pH of a case without charge, is the
    # model's declared default.
    try:
        found: JsonValue = to_jsonable_python(value_at(case, path))
    except UnknownCasePathError:
        found = to_jsonable_python(absent)
    return found


def described(path: str) -> tuple[str, float | None, float | None]:
    """Return a field's unit and schema bounds; one that is not a number has neither."""
    generic = ".".join(SEQUENCE_INDEX if part.isdigit() else part for part in path.split("."))
    try:
        unit = field_unit(generic)
    except UnknownNameError:
        return "", None, None
    return unit, *schema_bounds(generic)
