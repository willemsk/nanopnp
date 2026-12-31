"""Dotted case-file paths: the schema's fields, reading, checking and substituting."""

from __future__ import annotations

import difflib
from collections.abc import Callable, Hashable, Iterator, Mapping, Sequence
from dataclasses import dataclass
from functools import cache, lru_cache
from pathlib import Path
from typing import Annotated, Any, Literal, get_args, get_origin

from pydantic import BaseModel, TypeAdapter, ValidationError
from pydantic.fields import FieldInfo

from nanopnp.core.errors import EXIT_CASE, InvalidValueError, NanopnpError, worded
from nanopnp.core.paths import names_a_path
from nanopnp.io.case import (
    CORRECTION_PROPERTIES,
    PROFILE_FORMAT,
    CaseDocument,
    CaseValidationError,
    Contour,
    Density,
    FieldType,
    FieldValue,
    _keys_of,
    _model_of,
    case_refusal,
    extra_annotation,
    said,
)
from nanopnp.io.unknowns import (
    CONCENTRATION_ORDER,
    DENSITY_CONTINUITY,
    LOG_VARIABLES,
    POTENTIAL_ORDER,
    UNKNOWN_KEYS,
    choose,
    names_density_fit,
)


def _literal_options(annotation: FieldType) -> tuple[str, ...] | None:
    for candidate in (annotation, *get_args(annotation)):
        if get_origin(candidate) is Literal:
            return tuple(str(value) for value in get_args(candidate))
    return None


class UnknownCasePathError(NanopnpError):
    """A dotted path that names no case-schema field."""

    exit_code = EXIT_CASE


@dataclass(frozen=True)
class FieldReference:
    """One field of the case schema, found by its dotted path.

    Parameters
    ----------
    container
        ``model``, ``mapping`` or ``sequence``: how the field is reached from its block.
    constraints
        What the schema declares beside the annotation, such as a bound or a validator.
    """

    path: str
    annotation: FieldType
    container: Literal["model", "mapping", "sequence"] = "model"
    constraints: tuple[object, ...] = ()

    def validate(self, value: FieldValue) -> FieldValue:
        """Return ``value`` as the declared type accepts it; CaseValidationError if refused."""
        # The field's own constraints, such as a bound or a validator, which pydantic keeps
        # apart from its annotation.
        declared = (
            Annotated[(self.annotation, *self.constraints)] if self.constraints else self.annotation
        )
        try:
            return _adapter(declared).validate_python(value)
        except ValidationError as error:
            reasons = " ".join(dict.fromkeys(said(problem) for problem in error.errors()))
            shown = repr(value) if isinstance(value, str) else worded(value)
            raise CaseValidationError(
                f"{self.path}: the field does not accept {shown}. {reasons}",
                case_paths=(self.path,),
            ) from None


_ADAPTERS: dict[object, TypeAdapter[object]] = {}


def _adapter(annotation: FieldType) -> TypeAdapter[object]:
    try:
        adapter = _ADAPTERS.get(annotation)
    except TypeError:
        return TypeAdapter(annotation)
    if adapter is None:
        adapter = _ADAPTERS[annotation] = TypeAdapter(annotation)
    return adapter


def _annotation_name(annotation: FieldType) -> str:
    return getattr(annotation, "__name__", None) or str(annotation).replace("typing.", "")


def _entry_annotation(
    annotation: FieldType,
) -> tuple[FieldType, Literal["mapping", "sequence"]] | None:
    for candidate in (annotation, *get_args(annotation)):
        origin = get_origin(candidate)
        arguments = get_args(candidate)
        if origin in (dict, Mapping) and len(arguments) == 2:
            return arguments[1], "mapping"
        if origin in (list, Sequence) and len(arguments) == 1:
            return arguments[0], "sequence"
    return None


# The schema is fixed once the module is read, and one case's checks ask for hundreds of its paths.
@lru_cache(maxsize=4096)
def field_at(path: str) -> FieldReference:
    """Return the schema's declaration of the field a dotted path names."""
    components = [part for part in path.split(".") if part]
    if not components:
        raise UnknownCasePathError("A case-file path cannot be empty.")

    owner: type[BaseModel] | None = CaseDocument
    annotation: FieldType = CaseDocument
    container: Literal["model", "mapping", "sequence"] = "model"
    walked: list[str] = []
    constraints: tuple[object, ...] = ()

    for component in components:
        # Container first: a ``list[Species]`` carries a model and is indexed; asking the block
        # first would report ``0`` as an unknown field of ``Species``.
        entry = _entry_annotation(annotation)
        if entry is not None and entry[1] == "sequence" and not _is_index(component):
            # A list is reached only by index; else ``electrolyte.species.name`` reads ``name`` as
            # an index and fails much later, inside a substitution.
            prefix = ".".join(walked) or "<document>"
            raise UnknownCasePathError(
                f"{path!r} is not a field of the case schema. {prefix} is a list. "
                f"{component!r} is not an index into it. Use a whole number as the index."
            )
        if entry is not None:
            annotation, container = entry
            constraints = ()
        elif owner is not None:
            field = _field_named(owner, component)
            extra = extra_annotation(owner) if field is None else None
            if extra is not None:
                annotation, container, constraints = extra, "model", ()
                walked.append(component)
                owner = None
                continue
            if field is None:
                accepted = ", ".join(_keys_of(owner))
                prefix = ".".join(walked) or "<document>"
                close = difflib.get_close_matches(component, _keys_of(owner), n=1)
                hint = f"A close name is {close[0]!r}. " if close else ""
                raise UnknownCasePathError(
                    f"{path!r} is not a field of the case schema. {prefix} has no "
                    f"{component!r}. {hint}It accepts {accepted}."
                )
            annotation = field.annotation
            container = "model"
            constraints = tuple(field.metadata)
        else:
            prefix = ".".join(walked)
            raise UnknownCasePathError(
                f"{path!r} is not a field of the case schema. {prefix} is a "
                f"{_annotation_name(annotation)}. It has no {component!r} inside it."
            )
        walked.append(component)
        owner = _model_of(annotation)

    return FieldReference(
        path=path, annotation=annotation, container=container, constraints=constraints
    )


SEQUENCE_INDEX = "0"


@cache
def case_fields() -> tuple[FieldReference, ...]:
    """Return every editable field of the case schema, in declaration order.

    Raises
    ------
    NotImplementedError
        If the schema grows a mapping whose values are blocks.
    """
    return tuple(_walk_fields(CaseDocument, ""))


def _walk_fields(owner: type[BaseModel], prefix: str) -> list[FieldReference]:
    found: list[FieldReference] = []
    for name, field in owner.model_fields.items():
        path = f"{prefix}{field.alias or name}"
        annotation = field.annotation
        entry = _entry_annotation(annotation)
        if entry is not None:
            element, kind = entry
            nested = _model_of(element)
            if nested is None:
                # The container is itself the value a reader writes; entries are reached under it.
                found.append(FieldReference(path=path, annotation=annotation))
                continue
            if kind == "mapping":
                raise NotImplementedError(
                    f"{path!r} is a mapping of {nested.__name__} blocks; case_fields() has no "
                    "representative key to walk one under, so a mapping of blocks needs a "
                    "decision here rather than silently missing fields"
                )
            found.extend(_walk_fields(nested, f"{path}.{SEQUENCE_INDEX}."))
            continue
        nested = _model_of(annotation)
        if nested is not None:
            found.extend(_walk_fields(nested, f"{path}."))
            continue
        found.append(FieldReference(path=path, annotation=annotation))
    return found


def case_json_schema() -> dict[str, Any]:
    """Return the case document's JSON Schema, generated from its own model."""
    schema = CaseDocument.model_json_schema(by_alias=True, mode="validation")
    _admit_expressions(schema)
    # `variables:` is read before the document validates, so the model does not declare it.
    schema["properties"]["variables"] = {
        "type": "object",
        "description": "Named values and expressions that a numeric field can read by name.",
        "additionalProperties": _VARIABLE_SCHEMA,
    }
    return schema


_EXPRESSION_SCHEMA: dict[str, Any] = {
    "type": "string",
    "description": "An expression of the case's variables and a unit, resolved before the case "
    "validates.",
}

_VARIABLE_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "value": {"type": "number"},
        "expression": {"type": "string"},
        "unit": {"type": "string", "minLength": 1, "maxLength": 64},
    },
    "additionalProperties": False,
    "oneOf": [{"required": ["value"]}, {"required": ["expression"]}],
}


def _numeric_node(node: Mapping[str, Any]) -> bool:
    return node.get("type") in ("number", "integer") or any(
        isinstance(branch, Mapping) and branch.get("type") in ("number", "integer")
        for branch in node.get("anyOf", ())
    )


def _with_expression(node: dict[str, Any]) -> dict[str, Any]:
    if "anyOf" in node:
        return {**node, "anyOf": [*node["anyOf"], _EXPRESSION_SCHEMA]}
    return {"anyOf": [node, _EXPRESSION_SCHEMA]}


def _admit_expressions(node: object) -> None:
    # A numeric field takes an expression where a number goes, so the schema lets a string stand.
    if isinstance(node, list):
        for item in node:
            _admit_expressions(item)
        return
    if not isinstance(node, dict):
        return
    for key in ("properties", "$defs"):
        block = node.get(key)
        if isinstance(block, dict):
            for name, declared in block.items():
                if key == "properties" and isinstance(declared, dict) and _numeric_node(declared):
                    block[name] = _with_expression(declared)
                else:
                    _admit_expressions(declared)
    extra = node.get("additionalProperties")
    if isinstance(extra, dict):
        if _numeric_node(extra):
            node["additionalProperties"] = _with_expression(extra)
        else:
            _admit_expressions(extra)
    for key in ("anyOf", "items"):
        if key in node:
            _admit_expressions(node[key])


def schema_leaves(schema: Mapping[str, Any]) -> dict[str, Mapping[str, Any]]:
    """Return the schema node of every leaf a JSON Schema of the case document declares.

    The paths are those :func:`case_fields` walks: a list of blocks is entered at index ``0``, and
    a list or mapping of plain values is one leaf.

    Raises
    ------
    NotImplementedError
        If the schema holds a mapping whose values are blocks.
    """
    leaves: dict[str, Mapping[str, Any]] = {}
    _collect_leaves(schema, schema, "", leaves)
    return leaves


def _dereference(root: Mapping[str, Any], node: Mapping[str, Any]) -> Mapping[str, Any]:
    while "$ref" in node:
        target: Any = root
        for part in str(node["$ref"]).removeprefix("#/").split("/"):
            target = target[part]
        node = target
    return node


def _block(node: Mapping[str, Any]) -> bool:
    return isinstance(node.get("properties"), Mapping)


def _collect_leaves(
    root: Mapping[str, Any],
    node: Mapping[str, Any],
    prefix: str,
    leaves: dict[str, Mapping[str, Any]],
) -> None:
    for name, declared in _dereference(root, node).get("properties", {}).items():
        if not prefix and name == "variables":
            continue  # not a field: a mapping of definitions
        path = f"{prefix}{name}"
        resolved = _dereference(root, declared)
        candidates = [
            resolved,
            *(_dereference(root, branch) for branch in resolved.get("anyOf", ())),
        ]
        entries = [candidate for candidate in candidates if _entry_of(root, candidate) is not None]
        if entries:
            kind, element = _entry_of(root, entries[0]) or ("", {})
            if not _block(element):
                leaves[path] = declared
            elif kind == "mapping":
                raise NotImplementedError(
                    f"{path!r} is a mapping of blocks; the schema walk has no representative key "
                    "to walk one under, so a mapping of blocks needs a decision here rather than "
                    "silently missing fields"
                )
            else:
                _collect_leaves(root, element, f"{path}.{SEQUENCE_INDEX}.", leaves)
            continue
        blocks = [candidate for candidate in candidates if _block(candidate)]
        if blocks:
            _collect_leaves(root, blocks[0], f"{path}.", leaves)
        else:
            leaves[path] = declared


def _entry_of(
    root: Mapping[str, Any], node: Mapping[str, Any]
) -> tuple[str, Mapping[str, Any]] | None:
    if node.get("type") == "array" and isinstance(node.get("items"), Mapping):
        return "sequence", _dereference(root, node["items"])
    extra = node.get("additionalProperties")
    if node.get("type") == "object" and isinstance(extra, Mapping) and not _block(node):
        return "mapping", _dereference(root, extra)
    return None


def schema_default(path: str) -> tuple[bool, FieldValue]:
    """Return ``(True, default)`` for a defaulted field, ``(False, None)`` if required."""
    field_at(path)  # the named diagnostic for a path that is wrong
    owner: type[BaseModel] | None = CaseDocument
    block: type[BaseModel] = CaseDocument
    info: FieldInfo | None = None
    for component in path.split("."):
        if _is_index(component):
            continue
        if owner is None:
            raise UnknownCasePathError(
                f"{path!r} does not end at a declared field of a block.", case_paths=(path,)
            )
        block = owner
        info = _field_named(owner, component)
        if info is None:
            raise UnknownCasePathError(
                f"{path!r} does not end at a declared field of a block.", case_paths=(path,)
            )
        owner = _model_of(info.annotation)
    if info is None or info.is_required():
        return False, None
    if extra_annotation(block) is not None and info.default is None:
        # A number of a block of keys, such as the cylinder's radius, is its shape's to require.
        return False, None
    return True, info.get_default(call_default_factory=True)


def read_default(path: str, stated: Callable[[str], object]) -> tuple[bool, FieldValue]:
    """Return whether a key has a default, and what a file that leaves it unset reads there.

    Parameters
    ----------
    stated
        Gives the value that the file states at a path, or None where it states none.
    """
    if path not in UNKNOWN_KEYS:
        return schema_default(path)

    def given(other: str) -> object:
        found = None if other == path else stated(other)
        return schema_default(other)[1] if found is None else found

    def order(other: str) -> str | None:
        found = given(other)
        return None if found is None else str(found)

    log, mass = given(LOG_VARIABLES), given(DENSITY_CONTINUITY)
    density = "electrolyte.corrections.density"
    found = choose(
        flow=bool(given("physics.flow")),
        variable_density=bool(given("physics.variable_density")),
        density_fit=names_density_fit(
            str(given(f"{density}.model")),
            concentration=bool(given(f"{density}.concentration")),
            wall=bool(given(f"{density}.wall")),
        ),
        stabilisation=str(given("numerics.stabilisation")),
        refuses_log=bool(given("physics.dielectric_gradient_forces")),
        log_variables=None if log is None else bool(log),
        phi=order(POTENTIAL_ORDER),
        c=order(CONCENTRATION_ORDER),
        density_continuity=None if mass is None else bool(mass),
    )
    return True, found.at(path)


def schema_bounds(path: str) -> tuple[float | None, float | None]:
    """Return the ``(low, high)`` bounds a numeric field declares, ``None`` where it has none.

    An open bound is given as its limit: a range only guides, so it reads as closed.
    """
    return _bounds(path, ("ge", "gt"), ("le", "lt"))


def _is_index(component: str) -> bool:
    return component.removeprefix("-").isdigit()


def _field_named(owner: type[BaseModel], component: str) -> FieldInfo | None:
    for name, field in owner.model_fields.items():
        if (field.alias or name) == component:
            return field
    return None


def _declaration(path: str) -> FieldInfo | None:
    owner: type[BaseModel] = CaseDocument
    parts = path.split(".")
    for index, part in enumerate(parts):
        if _is_index(part):
            continue
        field = _field_named(owner, part)
        if field is None:
            return None
        if index == len(parts) - 1:
            return field
        entry = _entry_annotation(field.annotation)
        nested = _model_of(entry[0] if entry is not None else field.annotation)
        if nested is None:
            return None
        owner = nested
    return None


def field_description(path: str) -> str | None:
    """Return the description a field of the schema declares, or ``None``."""
    field = _declaration(path)
    return None if field is None else field.description


def _bounds(
    path: str, lower: tuple[str, ...], upper: tuple[str, ...]
) -> tuple[float | None, float | None]:
    field_at(path)  # the named diagnostic for a path that is wrong
    field = _declaration(path)
    metadata = () if field is None else field.metadata

    def declared(names: tuple[str, ...]) -> list[float]:
        return [
            float(bound)
            for item in metadata
            for name in names
            if (bound := getattr(item, name, None)) is not None
        ]

    lows, highs = declared(lower), declared(upper)
    return (max(lows) if lows else None), (min(highs) if highs else None)


def value_at(document: CaseDocument, path: str) -> FieldValue:
    """Return the value a dotted path names in a case document."""
    field_at(path)
    value: FieldValue = document
    walked: list[str] = []
    for component in path.split("."):
        walked.append(component)
        if value is None:
            raise UnknownCasePathError(
                f"{path!r} cannot be read from this case. {'.'.join(walked[:-1])} is absent "
                "from it.",
                case_paths=(path,),
            )
        if isinstance(value, Mapping):
            if component not in value:
                raise UnknownCasePathError(
                    f"{path!r} cannot be read from this case. {'.'.join(walked[:-1])} "
                    f"has no entry {component!r}.",
                    case_paths=(path,),
                )
            value = value[component]
        elif isinstance(value, list):
            value = _sequence_entry(value, component, path, walked)
        else:
            name = _attribute_named(type(value), component)
            declared = getattr(type(value), "model_fields", {})
            if name not in declared and name not in (getattr(value, "model_extra", None) or {}):
                raise UnknownCasePathError(
                    f"{path!r} cannot be read from this case. {'.'.join(walked[:-1])} "
                    f"has no entry {component!r}.",
                    case_paths=(path,),
                )
            value = getattr(value, name)
    return value


def _attribute_named(owner: type, component: str) -> str:
    return _attributes(owner).get(component, component)


@cache
def _attributes(owner: Hashable) -> Mapping[str, str]:
    # Each of a block's keys with the attribute that holds it, read once a block's class.
    fields: Mapping[str, FieldInfo] = getattr(owner, "model_fields", {})
    return {field.alias or name: name for name, field in reversed(tuple(fields.items()))}


def _sequence_entry(
    values: list[FieldValue], component: str, path: str, walked: list[str]
) -> FieldValue:
    try:
        index = int(component)
        return values[index]
    except (ValueError, IndexError):
        raise UnknownCasePathError(
            f"{path!r} cannot be read from this case. {'.'.join(walked[:-1])} holds "
            f"{len(values)} entries. {component!r} is not an index into them.",
            case_paths=(path,),
        ) from None


def substitute[D: CaseDocument](
    document: D, assignments: Mapping[str, FieldValue], *, base: Path | None = None
) -> D:
    """Return a fresh, re-validated copy of ``document`` with each dotted path set to its value.

    Parameters
    ----------
    assignments
        Dotted case-file path to value; an empty mapping returns an equal document.
    base
        The directory each relative input path is read beside, made absolute after the edits;
        ``None`` leaves the paths as written.
    """
    named = {
        path: value
        for path, value in assignments.items()
        if path == "models" or path.startswith("models.")
    }
    if named:
        record = document.models_record
        if record is None:
            # ``models`` is outside the dump, so set into the payload it would validate and be
            # ignored: the document would claim a model it never read.
            raise CaseValidationError(
                f"{', '.join(sorted(named))}: the case names no model. "
                "Add models: to the case file.",
                case_paths=tuple(sorted(named)),
                file=f"<{document.name}>",
            )
        moved = _model_assignments(named)
        for path, value in moved.items():
            field_at(path).validate(value)
        document = record.carried(document, moved, base=base)
        assignments = {k: v for k, v in assignments.items() if k not in named}
        if not assignments:
            return document
    variables = document.variables_record
    named_variables = sorted(
        p for p in assignments if p == "variables" or p.startswith("variables.")
    )
    if variables is None and named_variables:
        raise CaseValidationError(
            f"{', '.join(named_variables)}: the case defines no variables. "
            "Add variables: to the case file.",
            case_paths=tuple(named_variables),
            file=f"<{document.name}>",
        )
    if variables is not None:
        # Read again as written, so an expression a substitution leaves alone still follows the
        # variables it names.
        return variables.carried(document, assignments, base=base)
    record = document.models_record
    if record is not None:
        record.check_dropped(document.name, assignments)
    payload = document.model_dump(by_alias=True, mode="json")
    for path, value in assignments.items():
        reference = field_at(path)
        # Validated first so the diagnostic names the path; dumped to JSON because a ``Path`` set
        # into the plain dict would come out of ``model_dump`` as an object YAML cannot write.
        reference.validate(value)
        _set_at(payload, path, value)
    if base is not None:
        rebase_inputs(payload, base)
    listed = ", ".join(sorted(assignments)) or "nothing"
    return _revalidated(document, payload, f"<{document.name} with {listed} substituted>")


def _model_assignments(named: Mapping[str, FieldValue]) -> dict[str, FieldValue]:
    moved: dict[str, FieldValue] = {}
    for path, value in named.items():
        if path != "models":
            moved[path] = value
            continue
        block = (
            value.model_dump(mode="json", exclude_none=True)
            if isinstance(value, BaseModel)
            else value
        )
        if not isinstance(block, Mapping):
            raise CaseValidationError(
                f"A study cannot drop the models that it names, and models: is {value!r}. Set "
                "models.molecular, models.continuum or models.physics to swap one.",
                case_paths=("models",),
            )
        moved.update((f"models.{kind}", item) for kind, item in block.items())
    return moved


def _revalidated[D: CaseDocument](document: D, payload: dict[str, FieldValue], label: str) -> D:
    # A study's record rides on every rebuilt copy, its overrides recomputed against its view.
    record = document.models_record
    if record is not None:
        payload["models"] = record.paths
    try:
        result = type(document).model_validate(payload)
    except ValidationError as error:
        raise case_refusal(label, error) from None
    # The variables ride on it too, or a rebuild would write the case without them.
    variables = document.variables_record
    if variables is not None:
        result._variables = variables.following(document, result)
    return result if record is None else record.attached(result)


def with_profile[D: CaseDocument](document: D, path: str | Path) -> D:
    """Return ``document`` rewritten to take its pore profile from ``path``, then re-validated.

    Parameters
    ----------
    path
        The profile document, written verbatim; an absolute path is advisable.
    """
    payload = document.model_dump(by_alias=True, mode="json")
    payload.pop("structure", None)
    geometry = payload.get("geometry")
    if isinstance(geometry, dict):
        geometry["density"] = Density().model_dump(mode="json")
        geometry["contour"] = Contour().model_dump(mode="json")
    inputs = payload.setdefault("inputs", {})
    inputs["profile"] = {"path": str(path), "format": PROFILE_FORMAT}
    return _revalidated(document, payload, f"<{document.name} with inputs.profile {path}>")


NEUTRAL_SECTIONS: frozenset[str] = frozenset({"charge"})


def with_section[D: CaseDocument](document: D, name: str) -> D:
    """Return ``document`` with the empty neutral section ``name`` added."""
    if name not in NEUTRAL_SECTIONS:
        raise InvalidValueError(
            f"Section {name!r} cannot be added from a default. Only "
            f"{', '.join(sorted(NEUTRAL_SECTIONS))} gives the same run when it is empty as "
            "when it is absent. Any other section changes the run or is refused. Write "
            "the section in the case file."
        )
    if getattr(document, name) is not None:
        raise InvalidValueError(f"Case {document.name!r} already has a {name}: section.")
    payload = document.model_dump(by_alias=True, mode="json")
    payload[name] = {}
    return _revalidated(document, payload, f"<{document.name} with {name}: {{}}>")


def _set_at(payload: dict[str, FieldValue], path: str, value: FieldValue) -> None:
    components = path.split(".")
    cursor: FieldValue = payload
    for depth, component in enumerate(components[:-1]):
        prefix = ".".join(components[: depth + 1])
        if isinstance(cursor, list):
            cursor = _sequence_entry(cursor, component, path, components[: depth + 1])
            continue
        if not isinstance(cursor, dict) or cursor.get(component) is None:
            raise UnknownCasePathError(
                f"{path!r} cannot be set on this case. {prefix} is absent from it, so there "
                "is no block to substitute into. Give the base case that section first.",
                case_paths=(path,),
            )
        cursor = cursor[component]
    last = components[-1]
    if isinstance(cursor, list):
        _sequence_entry(cursor, last, path, components)
        cursor[int(last)] = value
    else:
        cursor[last] = value


@cache
def path_fields() -> tuple[str, ...]:
    """Return every case field that names a file, read off the schema so a new one is not missed."""
    return tuple(
        reference.path
        for reference in case_fields()
        if reference.annotation is Path or Path in get_args(reference.annotation)
    )


def _cursor(body: dict[str, Any], dotted: str) -> tuple[dict[str, Any] | None, str]:
    *parents, last = dotted.split(".")
    cursor: Any = body
    for part in parents:
        cursor = cursor.get(part) if isinstance(cursor, dict) else None
    return (cursor if isinstance(cursor, dict) else None), last


@cache
def _input_leaves() -> tuple[tuple[str, bool], ...]:
    # A model path is not an input file of the case; a correction leaf is one only as a path.
    own = tuple((path, False) for path in path_fields() if not path.startswith("models."))
    corrections = (
        "electrolyte.parameters",
        *(f"electrolyte.corrections.{name}.model" for name in CORRECTION_PROPERTIES),
    )
    return (*own, *((path, True) for path in corrections))


def _named_inputs(body: dict[str, Any]) -> Iterator[tuple[dict[str, Any], str, str, str]]:
    for dotted, correction in _input_leaves():
        parent, last = _cursor(body, dotted)
        value = parent.get(last) if parent is not None else None
        if not isinstance(value, str) or (correction and not names_a_path(value)):
            continue
        assert parent is not None
        yield parent, last, dotted, value


def input_paths(source: CaseDocument | Mapping[str, Any]) -> dict[str, str]:
    """Return every input file a case or a case mapping names, by dotted case path, as written.

    The model files of ``models:`` and an installed correction file named without a path are not
    inputs.
    """
    body = (
        source.model_dump(by_alias=True, mode="json")
        if isinstance(source, CaseDocument)
        else dict(source)
    )
    return {dotted: value for _, _, dotted, value in _named_inputs(body)}


def rewrite_inputs(body: dict[str, Any], rewrite: Callable[[str, str], str | None]) -> bool:
    """Replace each input path of ``body`` in place by what ``rewrite(dotted, value)`` returns.

    A ``None`` leaves the value. The result says whether any value changed.
    """
    changed = False
    for parent, last, dotted, value in list(_named_inputs(body)):
        replacement = rewrite(dotted, value)
        if replacement is not None and replacement != value:
            parent[last] = replacement
            changed = True
    return changed


def moved_inputs(body: dict[str, Any], old: Path, new: Path, *, where: Path | None = None) -> bool:
    """Name each absolute input path of ``body`` under ``old`` at its place under ``new``, in place.

    A path moves only where a file stands at that place under ``where``, ``new`` by default. The
    result says whether any value changed.
    """
    seen = new if where is None else where

    def moved(_: str, value: str) -> str | None:
        path = Path(value)
        if not path.is_absolute() or not path.is_relative_to(old):
            return None
        relative = path.relative_to(old)
        return str(new / relative) if (seen / relative).exists() else None

    return rewrite_inputs(body, moved)


def rebase_inputs(body: dict[str, Any], base: Path) -> dict[str, Any]:
    """Make each relative input path of ``body`` absolute beside ``base``, in place; return it."""
    directory = base.resolve()
    rewrite_inputs(
        body,
        lambda _, value: None if Path(value).is_absolute() else str((directory / value).resolve()),
    )
    return body


@cache
def block_paths() -> tuple[str, ...]:
    """Return the dotted path of every block of the case schema, a list of blocks excluded."""
    blocks: set[str] = set()
    for reference in case_fields():
        parts = reference.path.split(".")
        for depth in range(1, len(parts)):
            if not _is_index(parts[depth - 1]) and not _is_index(parts[depth]):
                blocks.add(".".join(parts[:depth]))
    return tuple(sorted(blocks))


def block_keys(path: str) -> tuple[str, ...]:
    """Return the keys that a block of the case schema declares, in its order."""
    model = _model_of(field_at(path).annotation)
    fields = {} if model is None else model.model_fields
    return tuple(field.alias or name for name, field in fields.items())


@cache
def extra_blocks() -> dict[str, FieldType]:
    """Return each block that admits keys it does not declare, with the type it gives them."""
    found: dict[str, FieldType] = {}
    for path in block_paths():
        model = _model_of(field_at(path).annotation)
        extra = None if model is None else extra_annotation(model)
        if extra is not None:
            found[path] = extra
    return found


def field_path(name: str) -> str:
    """Return the dotted case path ``name`` stands for.

    A bare name is a top-level key of the case, or the last component of exactly one field or block.
    """
    if "." in name or name in CaseDocument.model_fields:
        return name
    named = [
        path
        for path in (*(reference.path for reference in case_fields()), *block_paths())
        if path.rsplit(".", 1)[-1] == name
    ]
    matches = sorted(set(named))
    if len(matches) == 1:
        return matches[0]
    if matches:
        raise UnknownCasePathError(
            f"{name!r} names more than one field: {', '.join(matches)}. Write the dotted path. "
            "Or pass the block as a mapping."
        )
    leaves = sorted({reference.path.rsplit(".", 1)[-1] for reference in case_fields()})
    close = difflib.get_close_matches(name, leaves, n=3)
    hint = f" Close names are {', '.join(map(repr, close))}." if close else ""
    raise UnknownCasePathError(f"{name!r} is not a field of the case schema.{hint}")
