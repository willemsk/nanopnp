"""A model as it is read from a file, and a case resolved over its models."""

from __future__ import annotations

import copy
import math
from collections.abc import Mapping
from dataclasses import dataclass, fields
from pathlib import Path
from typing import Any

import yaml

from nanopnp.core.documents import load_yaml
from nanopnp.core.hashing import file_hash
from nanopnp.io.case import (
    SCHEMA,
    CaseDocument,
    CaseValidationError,
    FieldValue,
    refuse_earlier,
    validate_mapping,
)
from nanopnp.io.case_paths import (
    UnknownCasePathError,
    _cursor,
    _set_at,
    field_at,
    rebase_inputs,
    value_at,
)
from nanopnp.io.earlier import MODEL_SCHEMAS
from nanopnp.io.models.exposed import (
    OWNERS,
    LibrarySource,
    ModelFile,
    ModelKind,
    Origin,
    VariantOf,
    _child,
    _holder,
    _value_in,
    exposed_values,
    owner_of,
)
from nanopnp.io.models.layers import (
    HEADER_KEYS,
    MODEL_KINDS,
    Override,
    _dump,
    _flat,
    _leaves,
    _located,
    _merge,
    _merge_all,
    _prune,
    _put,
    differences,
)
from nanopnp.io.variables import Resolution, Variable, expression_paths, resolve

MOLECULAR_SCHEMA = "nanopnp/molecular-model/v0.6"

CONTINUUM_SCHEMA = "nanopnp/continuum-model/v0.6"

PHYSICS_SCHEMA = "nanopnp/physics-model/v0.10"

SCHEMAS: dict[str, str] = {
    "molecular": MOLECULAR_SCHEMA,
    "continuum": CONTINUUM_SCHEMA,
    "physics": PHYSICS_SCHEMA,
}

LIBRARY_SOURCES: tuple[LibrarySource, ...] = ("user", "presets")


def refuse_earlier_model(kind: ModelKind, body: Mapping[str, Any], source: str) -> None:
    """Refuse a model file of an earlier release, naming the lines of ``source`` to edit."""
    refuse_earlier(
        body,
        source,
        earlier=MODEL_SCHEMAS.get(kind, ()),
        schema=SCHEMAS[kind],
        lists=("physics.terms", "origin.values.physics.terms"),
    )


@dataclass(frozen=True, eq=False)
class ModelRecord:
    """What a study read: the files, the case the models make alone and the study's overrides.

    Parameters
    ----------
    view
        The case the models and the study's own keys give, without the study's overrides.
    overrides
        Dotted path to ``(model value, study value)``.
    base
        The directory a relative model path is read against.
    """

    files: tuple[ModelFile, ...]
    view: CaseDocument
    overrides: Mapping[str, Override]
    base: Path

    @property
    def paths(self) -> dict[str, str]:
        """The model files by kind, as the ``models:`` block of the document holds them."""
        return {file.kind: str(file.path) for file in self.files}

    @property
    def kinds(self) -> frozenset[str]:
        """The kinds of model the study names."""
        return frozenset(file.kind for file in self.files)

    def attached[D: CaseDocument](self, document: D) -> D:
        """Return ``document`` carrying this record, its overrides recomputed against the view."""
        document._models = ModelRecord(
            files=self.files,
            view=self.view,
            overrides=differences(document, self.view, self.kinds),
            base=self.base,
        )
        return document

    def check_dropped(self, name: str, assignments: Mapping[str, FieldValue]) -> None:
        """Refuse dropping a block that a named model and the study share.

        Raises
        ------
        CaseValidationError
            A path set to ``None`` holds a key a named model sets, so the study form, which
            writes overrides leaf by leaf, could not drop the block whole.
        """
        dumped = _dump(self.view)
        for path, value in assignments.items():
            if value is not None or owner_of(path) != "study":
                continue
            cursor, last = _cursor(dumped, path)
            if cursor is None or cursor.get(last) is None:
                continue
            owned = sorted(
                key
                for key, kind in OWNERS.items()
                if key.startswith(f"{path}.") and kind in self.kinds
            )
            if owned:
                raise CaseValidationError(
                    f"{path}: None: the block holds {', '.join(owned)}. A named "
                    "model sets these keys, so a study cannot drop the block whole. Set those "
                    "keys in the model file. Or substitute the keys of the block one by one.",
                    case_paths=(path,),
                    file=f"<{name}>",
                )

    def carried[D: CaseDocument](
        self, document: D, assignments: Mapping[str, FieldValue], *, base: Path | None = None
    ) -> D:
        """Return ``document`` with the model files in ``assignments`` read again under its study.

        The study's own keys and its overrides stay; with ``base``, their relative input paths
        are read beside it.
        """
        paths: dict[str, Path] = {file.kind: file.path for file in self.files}
        for path, value in assignments.items():
            kind = path.removeprefix("models.")
            if kind not in MODEL_KINDS:
                raise CaseValidationError(
                    f"{path}: models: accepts {', '.join(MODEL_KINDS)} only.", case_paths=(path,)
                )
            if value is None:
                raise CaseValidationError(
                    f"{path}: a study cannot drop a model that it names.", case_paths=(path,)
                )
            if kind not in self.kinds:
                # The study's document holds a default for every key of the new model, which
                # cannot be told from a value it wrote, so each default would override it.
                raise CaseValidationError(
                    f"{path}: the study names no {kind} model. A substitution swaps a model "
                    f"that the study names. Write models.{kind} in the study file instead.",
                    case_paths=(path,),
                )
            paths[kind] = (self.base / Path(str(value))).resolve()
        study = study_layer(document, self)
        study.pop("models")
        if base is not None:
            rebase_inputs(study, base)
        label = f"<{document.name} with models>"
        record = document.variables_record
        if record is None:
            return _resolve(study, paths, self.base, label, type(document))
        # The expressions go back in, so the swap re-reads the study as it was written.
        resolved, resolution = resolve(record.written(study), label)
        swapped = _resolve(resolved, paths, self.base, label, type(document))
        swapped._variables = VariableRecord.of(resolution) if resolution is not None else None
        return swapped


@dataclass(frozen=True, eq=False)
class VariableRecord(Resolution):
    """What a case wrote as variables and expressions, kept beside the numbers they resolved to.

    The fields are those of ``Resolution``, which it extends with the operations that need the
    case's document types.
    """

    @classmethod
    def of(cls, resolution: Resolution) -> VariableRecord:
        """Keep a resolution as a record."""
        return cls(**{field.name: getattr(resolution, field.name) for field in fields(Resolution)})

    def written(self, mapping: Mapping[str, Any]) -> dict[str, Any]:
        """Return ``mapping`` with each expression at its path and ``variables:`` after the name."""
        out: dict[str, Any] = copy.deepcopy(dict(mapping))
        for path, text in self.expressions.items():
            *parents, last = path.split(".")
            parent: Any = out
            for part in parents:
                parent = _child(parent, part)
            # A list entry is a block (`electrolyte.species.0.z`), so the leaf's parent is a dict.
            if isinstance(parent, dict) and last in parent:
                parent[last] = text
        if not self.definitions:
            return out
        head: dict[str, Any] = {key: out.pop(key) for key in ("schema", "name") if key in out}
        block = {name: variable.written() for name, variable in self.definitions.items()}
        return {**head, "variables": block, **out}

    def following(self, document: CaseDocument, edited: CaseDocument) -> VariableRecord:
        """Return this record for ``edited``, keeping the expressions whose field it left alone."""
        kept: dict[str, str] = {}
        for path, text in self.expressions.items():
            try:
                unchanged = value_at(edited, path) == value_at(document, path)
            except UnknownCasePathError:
                unchanged = False
            if unchanged:
                kept[path] = text
        return VariableRecord(self.definitions, self.values, kept, self.uses)

    def reaches(self, name: str) -> tuple[str, ...]:
        """Return the field paths a variable reaches, through other variables too."""
        if name not in self.definitions:
            known = ", ".join(self.definitions) or "none"
            raise UnknownCasePathError(
                f"variables.{name} is not a variable of the case. The case defines {known}.",
                case_paths=(f"variables.{name}",),
            )
        moved = {name}
        grown = True
        while grown:
            grown = False
            for variable in self.definitions:
                if variable not in moved and self.uses.get(variable, frozenset()) & moved:
                    moved.add(variable)
                    grown = True
        return tuple(
            sorted(path for path in self.expressions if self.uses.get(path, frozenset()) & moved)
        )

    def manifest(self, document: CaseDocument) -> dict[str, Any]:
        """Return the manifest's record: each variable as written and each field it reached."""
        return {
            "definitions": {
                name: {
                    "written": variable.written(),
                    "value": self.values[name],
                    "unit": variable.unit,
                }
                for name, variable in self.definitions.items()
            },
            "fields": {
                path: {"expression": text, "value": value_at(document, path)}
                for path, text in self.expressions.items()
            },
        }

    def carried[D: CaseDocument](
        self, document: D, assignments: Mapping[str, FieldValue], *, base: Path | None = None
    ) -> D:
        """Return ``document`` read again as written, with ``assignments`` set.

        A path under ``variables.`` sets a variable: a number in its declared unit, or a
        definition. A number at a field drops the expression written there. With ``base``, each
        relative input path is read beside it.
        """
        assignments = _expanded(assignments)
        edits = {p: v for p, v in assignments.items() if not _is_variable(p)}
        changed = {p: v for p, v in assignments.items() if _is_variable(p)}
        definitions = dict(self.definitions)
        for path, value in changed.items():
            name = _variable_name(path, self.definitions)
            definitions[name] = _redefined(path, value, self)
        kept = {
            path: text
            for path, text in self.expressions.items()
            if not any(path == edit or path.startswith(f"{edit}.") for edit in edits)
        }
        record = VariableRecord(definitions, self.values, kept, self.uses)
        mapping = _dump(document)
        models = document.models_record
        if models is not None:
            models.check_dropped(document.name, edits)
            mapping["models"] = models.paths
        mapping = record.written(mapping)
        for path, value in edits.items():
            field_at(path).validate(value)
            _set_at(mapping, path, value)
        if base is not None:
            rebase_inputs(mapping, base)
        listed = ", ".join(sorted(assignments)) or "nothing"
        return read_mapping(
            mapping,
            base=None if models is None else models.base,
            source=f"<{document.name} with {listed} substituted>",
            model=type(document),
        )


def _expanded(assignments: Mapping[str, FieldValue]) -> dict[str, FieldValue]:
    # `Case.with_` nests a dotted path under an absent block, so `variables.a` arrives as
    # `variables: {a: ...}`.
    found: dict[str, FieldValue] = {}
    for path, value in assignments.items():
        if path != "variables":
            found[path] = value
        elif isinstance(value, Mapping):
            found.update((f"variables.{name}", item) for name, item in value.items())
        else:
            raise CaseValidationError(
                f"The value {value!r} of variables: names no variable. Set each variable by name, "
                "as variables.<name>.",
                case_paths=("variables",),
            )
    return found


def _is_variable(path: str) -> bool:
    return path == "variables" or path.startswith("variables.")


def _variable_name(path: str, known: Mapping[str, Variable]) -> str:
    parts = path.split(".")
    if len(parts) != 2:
        raise CaseValidationError(
            f"{path}: set a variable whole, as variables.<name>. Use a number in its unit, "
            "or a definition.",
            case_paths=(path,),
        )
    if parts[1] not in known:
        raise UnknownCasePathError(
            f"{path!r} is not a variable of the case. The case defines "
            f"{', '.join(known) or 'none'}.",
            case_paths=(path,),
        )
    return parts[1]


def _redefined(path: str, value: FieldValue, record: VariableRecord) -> Variable:
    name = path.split(".")[1]
    unit = record.definitions[name].unit
    if isinstance(value, Variable):
        return value
    if isinstance(value, Mapping):
        try:
            return Variable.model_validate(dict(value))
        except ValueError as error:
            raise CaseValidationError(
                f"{path}: {value!r} is not a definition: {error}", case_paths=(path,)
            ) from None
    if isinstance(value, bool) or not isinstance(value, int | float) or not math.isfinite(value):
        raise CaseValidationError(
            f"{path}: {value!r} is neither a finite number in {unit!r} nor a definition. "
            "Set a number or a definition.",
            case_paths=(path,),
        )
    return Variable(value=float(value), unit=unit)


def read_case[D: CaseDocument](path: str | Path, *, model: type[D] = CaseDocument) -> D:  # type: ignore[assignment]
    """Read a case file and resolve its variables and the model files it names into one document.

    Parameters
    ----------
    model
        The class to build: ``CaseDocument``, or a subclass that adds methods and no field.

    Raises
    ------
    CaseValidationError
        If the file, a model file it names or the resolved case is refused.
    """
    source = Path(path)
    resolved = source.resolve()
    return read_case_text(
        read_case_file(resolved, source=str(source)),
        base=resolved.parent,
        source=str(source),
        model=model,
    )


def read_case_file(path: str | Path, *, source: str | None = None) -> str:
    """Return the text of a case or a model file as its bytes write it, line ends included.

    Parameters
    ----------
    source
        The file's name in a refusal; ``path`` where None.

    Raises
    ------
    CaseValidationError
        If the path is a folder, or the file is not UTF-8 text.
    """
    if Path(path).is_dir():
        raise CaseValidationError(
            "The path is a folder. Give the file in it.",
            file=str(path) if source is None else source,
        )
    try:
        return Path(path).read_bytes().decode("utf-8")
    except UnicodeDecodeError as error:
        raise CaseValidationError(
            f"The file is not UTF-8 text: its byte {error.start + 1} is not valid. Save the "
            "file as UTF-8.",
            file=str(path) if source is None else source,
        ) from None


def read_case_text[D: CaseDocument](
    text: str,
    *,
    base: str | Path | None = None,
    source: str = "<string>",
    model: type[D] = CaseDocument,  # type: ignore[assignment]
) -> D:
    """Resolve a case held in memory, reading the model files it names beside ``base``.

    Raises
    ------
    CaseValidationError
        If the text, a model file it names or the resolved case is refused.
    """
    try:
        raw = load_yaml(text)
    except yaml.YAMLError as error:
        raise CaseValidationError(f"The case is not valid YAML: {error}", file=source) from None
    return read_mapping(raw, base=base, source=source, model=model)


def read_mapping[D: CaseDocument](
    raw: object,
    *,
    base: str | Path | None = None,
    source: str = "<string>",
    model: type[D] = CaseDocument,  # type: ignore[assignment]
) -> D:
    """Resolve a parsed case: its variables first, then the model files it names beside ``base``.

    The case's own mapping resolves to numbers before any model merges, so every stage and every
    hash sees the numbers and the record keeps what was written.
    """
    resolved, resolution = resolve(raw, source)
    if (
        not isinstance(resolved, Mapping)
        or "models" not in resolved
        or resolved.get("schema") != SCHEMA
    ):
        document = validate_mapping(resolved, source, model)
        assert isinstance(document, model)
    else:
        directory = Path(base).resolve() if base is not None else Path.cwd()
        paths = _named_files(resolved["models"], directory, source)
        study = {key: value for key, value in resolved.items() if key != "models"}
        document = _resolve(study, paths, directory, source, model)
    if resolution is not None:
        document._variables = VariableRecord.of(resolution)
    return document


def _named_files(raw: object, directory: Path, source: str) -> dict[str, Path]:
    if not isinstance(raw, Mapping):
        raise CaseValidationError(
            "The models: block must map molecular:, continuum: and physics: to model file paths.",
            case_paths=("models",),
            file=source,
        )
    unknown = sorted(set(raw) - set(MODEL_KINDS))
    if unknown:
        raise CaseValidationError(
            f"models.{unknown[0]}: unknown key. models: accepts {', '.join(MODEL_KINDS)}.",
            case_paths=(f"models.{unknown[0]}",),
            file=source,
        )
    named: dict[str, Path] = {}
    for kind in MODEL_KINDS:
        value = raw.get(kind)
        if value is None:
            continue
        if not isinstance(value, str):
            raise CaseValidationError(
                f"models.{kind}: {value!r} is not a file path. Write a file path.",
                case_paths=(f"models.{kind}",),
                file=source,
            )
        named[kind] = (directory / value).resolve()
    if not named:
        raise CaseValidationError(
            "The models: block names no model file. Name at least one of a molecular:, a "
            "continuum: and a physics: file.",
            case_paths=("models",),
            file=source,
        )
    return named


def _resolve[D: CaseDocument](
    study: Mapping[str, Any],
    paths: Mapping[str, Path],
    directory: Path,
    source: str,
    model: type[D],
) -> D:
    files: list[ModelFile] = []
    layers: list[tuple[str, Mapping[str, Any]]] = []
    for kind in MODEL_KINDS:
        if kind not in paths:
            continue
        found = read_model_file(kind, paths[kind], source=source)
        files.append(found)
        layers.append((str(paths[kind]), found.body))
    named = frozenset(file.kind for file in files)
    pruned = _prune(study, "", named)
    # Nearest to the study first, as the merge's precedence runs: a tie goes to the layer whose
    # value won. The view's study is the pruned one, so a model's value is never the study's.
    models = list(reversed(layers))

    view_raw = _merge_all([mapping for _, mapping in layers], pruned)
    try:
        view = validate_mapping(view_raw, source, model)
    except CaseValidationError as error:
        raise _located(
            error,
            [(source, pruned), *models],
            "The named models and the keys of the study do not form a case. A model cannot be "
            f"used alone. The files are: {', '.join(str(path) for path in paths.values())}.",
        ) from None
    merged_raw = _merge_all([mapping for _, mapping in layers], dict(study))
    merged_raw["models"] = {file.kind: str(file.path) for file in files}
    try:
        document = validate_mapping(merged_raw, source, model)
    except CaseValidationError as error:
        raise _located(error, [(source, study), *models], None) from None
    assert isinstance(document, model)
    record = ModelRecord(
        files=tuple(files),
        view=view,
        overrides=differences(document, view, named),
        base=directory,
    )
    document._models = record
    return document


def read_model_file(
    kind: ModelKind, path: str | Path, *, rebase: bool = True, source: str | None = None
) -> ModelFile:
    """Read a model file as a study would, refusing it as a study does; return its record.

    Parameters
    ----------
    rebase
        Make each relative input path in the body absolute beside the file; else keep it as written.
    source
        The study that names the file, for the refusal of a missing one.
    """
    return _read_model_file(kind, Path(path), rebase=rebase, source=source, child=None)


def _model_mapping(kind: ModelKind, location: Path, source: str | None) -> Mapping[str, Any]:
    if not location.is_file():
        raise CaseValidationError(
            f"models.{kind}: {location} is not a file. Write the path of a file.",
            case_paths=(f"models.{kind}",),
            file=str(source if source is not None else location),
        )
    try:
        raw = load_yaml(read_case_file(location))
    except yaml.YAMLError as error:
        raise CaseValidationError(
            f"The {kind} model is not valid YAML: {error}", file=str(location)
        ) from None
    if not isinstance(raw, Mapping):
        raise CaseValidationError(f"The {kind} model must be a YAML mapping.", file=str(location))
    refuse_earlier_model(kind, raw, str(location))
    if raw.get("schema") != SCHEMAS[kind]:
        raise CaseValidationError(
            f"The schema must be {SCHEMAS[kind]!r}. It is {raw.get('schema')!r}.",
            file=str(location),
        )
    return raw


def _read_model_file(
    kind: ModelKind, location: Path, *, rebase: bool, source: str | None, child: Path | None
) -> ModelFile:
    # ``child`` is the linked variant that reads this file as its parent, which may be no variant.
    raw = _model_mapping(kind, location, source)
    name = raw.get("name")
    if not isinstance(name, str) or not name:
        raise CaseValidationError(f"The {kind} model must have a name.", file=str(location))
    if "models" in raw:
        raise CaseValidationError(
            "A model file cannot hold a models: key, because a model names no model.",
            case_paths=("models",),
            file=str(location),
        )
    body = {key: value for key, value in raw.items() if key not in HEADER_KEYS}
    for expression in expression_paths(body):
        entered = _value_in(body, expression)
        raise CaseValidationError(
            f"{expression}: you entered {entered!r}, but an expression belongs to the "
            f"study, not to a {kind} model. A model file holds numbers. Write a number here. "
            "Or give the expression as an override in the study.",
            case_paths=(expression,),
            file=str(location),
        )
    for leaf in _leaves(body, ""):
        if owner_of(leaf) != kind:
            raise CaseValidationError(
                f"{leaf}: belongs to {_holder(owner_of(leaf))}, not to a {kind} "
                "model. Remove it from this file.",
                case_paths=(leaf,),
                file=str(location),
            )
    variant = _variant_of(raw.get("variant_of"), location)
    version = _version(raw.get("version"), location)
    origin = _taken_from(raw.get("origin"), location)
    if child is not None and variant is not None and variant.linked:
        # Refused before its own source is read, so a cycle of linked variants ends here.
        raise CaseValidationError(
            f"variant_of.model: {location.name} is itself a linked variant. A linked variant "
            "reads its values from a model that holds its own. Choose another model.",
            file=str(child),
        )
    if variant is None or not variant.linked:
        exposed = exposed_values(kind, raw, str(location))
        if rebase:
            rebase_inputs(body, location.parent)
        return ModelFile(
            kind,
            name,
            location,
            file_hash(location),
            exposed,
            body,
            variant,
            version=version,
            origin=origin,
        )
    parent = _read_model_file(
        kind, location.parent / variant.model, rebase=rebase, source=source, child=location
    )
    if rebase:
        rebase_inputs(body, location.parent)
    merged = _merge(parent.body, body, "")
    listed = raw.get("exposes")
    if listed is None:
        # The source's list, read against the variant's own values.
        listed = [
            {
                "name": value.name,
                "path": value.path,
                **({} if value.span is None else {"range": list(value.span)}),
            }
            for value in parent.exposed
        ]
    exposed = exposed_values(kind, {**merged, "exposes": listed}, str(location))
    return ModelFile(
        kind,
        name,
        location,
        file_hash(location),
        exposed,
        merged,
        variant,
        parent.path,
        version,
        origin,
    )


def _version(raw: object, location: Path) -> int:
    if raw is None:
        return 0
    if isinstance(raw, bool) or not isinstance(raw, int) or raw < 1:
        raise CaseValidationError(
            f"The version of a model is a whole number > 0. You entered {raw}. Write such a "
            "number, or remove version.",
            file=str(location),
        )
    return raw


def _taken_from(raw: object, location: Path) -> Origin | None:
    if raw is None:
        return None
    if (
        not isinstance(raw, Mapping)
        or set(raw) != {"library", "name", "version", "values"}
        or raw["library"] not in LIBRARY_SOURCES
        or not isinstance(raw["name"], str)
        or isinstance(raw["version"], bool)
        or not isinstance(raw["version"], int)
        or raw["version"] < 0
        or not isinstance(raw["values"], Mapping)
    ):
        raise CaseValidationError(
            "The origin, the record of the model's source, cannot be read. It holds four keys. "
            "library is user or presets, and name is the source's. version is a whole number ≥ 0, "
            "and values holds the source's values as taken. Write all four, or remove origin.",
            file=str(location),
        )
    return Origin(raw["library"], raw["name"], raw["version"], raw["values"])


def _variant_of(raw: object, location: Path) -> VariantOf | None:
    if raw is None:
        return None
    if (
        not isinstance(raw, Mapping)
        or set(raw) != {"model", "linked"}
        or not isinstance(raw["model"], str)
        or not isinstance(raw["linked"], bool)
        or Path(raw["model"]).name != raw["model"]
    ):
        raise CaseValidationError(
            f"variant_of: {raw!r} is not {{model: <file name>, linked: true or "
            "false}. The model is the file of the parent, beside this one. Write both keys.",
            file=str(location),
        )
    return VariantOf(raw["model"], raw["linked"])


def study_layer(document: CaseDocument, record: ModelRecord) -> dict[str, Any]:
    """Return the study as a mapping: its own keys, expressions, overrides and model paths."""
    layer: dict[str, Any] = {}
    variables = document.variables_record
    written = tuple(variables.expressions) if variables is not None else ()
    for path, value in _flat(_dump(document)):
        # A field the study writes as an expression is the study's own, even where its value
        # equals the model's, or a variable edited later would no longer reach it.
        pinned = any(field == path or field.startswith(f"{path}.") for field in written)
        if (owner_of(path) not in record.kinds or pinned) and value is not None:
            _put(layer, path, value)
    for path, (_, study) in record.overrides.items():
        _put(layer, path, study)
    layer["models"] = record.paths
    return layer
