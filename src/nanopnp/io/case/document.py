"""The case document: its refusals, its validation and its writing."""

from __future__ import annotations

import difflib
import itertools
from collections.abc import Hashable, Mapping, Sequence
from pathlib import Path
from typing import TYPE_CHECKING, Any, get_args

import yaml
from pydantic import BaseModel, ConfigDict, Field, PrivateAttr, ValidationError, model_validator

from nanopnp.core.errors import EXIT_CASE, NanopnpError, rules_in
from nanopnp.core.paths import available_corrections
from nanopnp.io.artefact import CASE_SCHEMA
from nanopnp.io.case.build import Charge, Geometry, Inputs, Structure, _Strict
from nanopnp.io.case.solve import (
    BoundaryConditions,
    CorrectionChoice,
    Electrolyte,
    Mesh,
    MeshSizes,
    Models,
    Numerics,
    Physics,
    _extension_correction,
    _extension_corrections,
    _installed,
)
from nanopnp.io.earlier import CASE_SCHEMAS, lines_to_edit

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from pydantic_core import ErrorDetails

    from nanopnp.io.models import ModelRecord, VariableRecord

SCHEMA: str = CASE_SCHEMA

RETIRED_SCHEMAS: tuple[str, ...] = ("nanopnp/case/v0.5",)
"""Schema identifiers whose refusal names a change of the density, not only the mismatch."""

CORRECTION_PROPERTIES: tuple[str, ...] = (
    "diffusivity",
    "mobility",
    "viscosity",
    "permittivity",
    "density",
)


class CaseValidationError(NanopnpError):
    """A case document failed validation; the message names every offending key by dotted path.

    Where no ``rule`` is given, it is the clauses of the validators' refusals in ``errors``.
    """

    exit_code = EXIT_CASE

    def __init__(
        self,
        message: str,
        errors: ValidationError | None = None,
        *,
        case_paths: Sequence[str] = (),
        file: str | None = None,
        rule: Sequence[str] = (),
    ) -> None:
        found = rules_in(errors.errors()) if errors is not None else ()
        super().__init__(message, case_paths=case_paths, file=file, rule=rule or found)
        self.errors = errors


class EarlierSchemaError(CaseValidationError):
    """The document, a case or a physics model, is of an earlier release."""

    declared: str = ""


def refuse_earlier(
    body: Mapping[str, Any],
    source: str,
    *,
    earlier: Sequence[str] = CASE_SCHEMAS,
    schema: str = SCHEMA,
    lists: Sequence[str] = ("physics.terms",),
) -> None:
    """Refuse a document that declares a schema of ``earlier``, naming the lines to edit.

    ``lists`` holds the paths of the document's lists of terms.
    """
    if body.get("schema") in earlier:
        refusal = EarlierSchemaError(
            lines_to_edit(body, schema, lists), case_paths=("schema",), file=source
        )
        refusal.declared = body["schema"]
        raise refusal


class CaseDocument(_Strict):
    """A validated case file (schema ``nanopnp/case/v0.10``)."""

    schema_id: str = Field(alias="schema")
    name: str
    inputs: Inputs = Field(default_factory=Inputs)
    structure: Structure | None = None
    geometry: Geometry | None = None
    charge: Charge | None = None
    electrolyte: Electrolyte
    boundary_conditions: BoundaryConditions
    physics: Physics = Field(default_factory=Physics)
    numerics: Numerics = Field(default_factory=Numerics)
    outputs: list[str] = Field(default_factory=lambda: ["current"])
    # Left out of every dump: a study is identified by the case it resolves to, so it shares that
    # case's keys and a case without models keeps every key.
    models: Models | None = Field(default=None, exclude=True)
    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True, title="Case")
    _models: ModelRecord | None = PrivateAttr(default=None)
    # Outside the dump, equality and every hash, as `models` is: a case is identified by the
    # numbers its variables resolve to, and the record keeps what was written.
    _variables: VariableRecord | None = PrivateAttr(default=None)

    @property
    def variables_record(self) -> VariableRecord | None:
        """The variables and expressions this document was resolved from; ``None`` for none."""
        return self._variables

    @property
    def models_record(self) -> ModelRecord | None:
        """The model files this document was resolved from; ``None`` for a case without models."""
        return self._models

    def __eq__(self, other: object) -> bool:
        """Compare the documents as dumped; ``models`` and the model record do not count."""
        if not isinstance(other, CaseDocument):
            return NotImplemented
        return self.model_dump() == other.model_dump()

    def __hash__(self) -> int:
        """Hash the document as dumped, so that documents that compare equal hash equal."""
        return hash(_frozen(self.model_dump()))

    @model_validator(mode="after")
    def _check_installed(self) -> CaseDocument:
        problems: list[str] = []
        installed = available_corrections()
        for name in CORRECTION_PROPERTIES:
            choice: CorrectionChoice = getattr(self.electrolyte.corrections, name)
            if (
                choice.model != "none"
                and not _installed(choice.model, installed)
                and not _extension_correction(choice.model)
            ):
                registered = _extension_corrections()
                problems.append(
                    f"electrolyte.corrections.{name}.model {choice.model!r} is not installed. "
                    f"The correction files are {', '.join(installed) or 'none'}."
                    + (
                        f" The installed extensions add {', '.join(registered)}."
                        if registered
                        else ""
                    )
                )
        if not _installed(self.electrolyte.parameters, installed):
            problems.append(
                f"electrolyte.parameters {self.electrolyte.parameters!r} is not installed. The "
                f"correction files are {', '.join(installed) or 'none'}."
            )
        if problems:
            raise ValueError(" ".join(problems))
        return self

    @model_validator(mode="after")
    def _check_supplied(self) -> CaseDocument:
        problems: list[str] = []
        for chain in SUPPLY_CHAINS:
            given = [name for name in chain if getattr(self.inputs, name) is not None]
            for upstream, downstream in itertools.pairwise(given):
                problems.append(
                    f"inputs.{upstream} and inputs.{downstream} are both supplied, but "
                    f"{downstream} is downstream of {upstream} on one chain "
                    f"({' -> '.join(chain)}). inputs.{upstream} is recorded as an input "
                    "to a run that never read it. Supply one of them."
                )
        if self.inputs.mesh is not None:
            defaults = Mesh()
            for key in Mesh.model_fields:
                value = getattr(self.numerics.mesh, key)
                if value == getattr(defaults, key):
                    continue
                named = (
                    {
                        f"numerics.mesh.sizes.{part}": size
                        for part, size in value.model_dump().items()
                        if size is not None
                    }
                    if isinstance(value, MeshSizes)
                    else {f"numerics.mesh.{key}": value}
                )
                problems.extend(
                    f"{path} is {typed!r} beside inputs.mesh. It configures the mesher, and a "
                    "supplied mesh is not meshed, so it has no effect. Remove it or remove "
                    "inputs.mesh."
                    for path, typed in named.items()
                )
        if problems:
            raise ValueError(" ".join(problems))
        return self


SUPPLY_CHAINS: tuple[tuple[str, ...], ...] = (("profile", "mesh"), ("pqr", "charge"))

PQR_FORMAT = "pqr"

PROFILE_FORMAT = "profile1"


def _model_of(annotation: object) -> type[BaseModel] | None:
    if isinstance(annotation, type) and issubclass(annotation, BaseModel):
        return annotation
    for argument in get_args(annotation):
        found = _model_of(argument)
        if found is not None:
            return found
    return None


def _owner_of(loc: Sequence[str | int]) -> type[BaseModel]:
    owner: type[BaseModel] = CaseDocument
    for key in loc[:-1]:
        if isinstance(key, int):
            continue
        field = owner.model_fields.get(key)
        if field is None:
            break
        nested = _model_of(field.annotation)
        if nested is None:
            break
        owner = nested
    return owner


def _keys_of(model: type[BaseModel]) -> list[str]:
    return sorted(field.alias or name for name, field in model.model_fields.items())


# What the schema asks of a value, by pydantic's error type: the bound's key and the relation.
_ASKS = {
    "greater_than": ("gt", ">"),
    "greater_than_equal": ("ge", "≥"),
    "less_than": ("lt", "<"),
    "less_than_equal": ("le", "≤"),
    "multiple_of": ("multiple_of", "is a multiple of"),
    "literal_error": ("expected", "is one of"),
    "enum": ("expected", "is one of"),
}

_KINDS = {
    "float_parsing": "Value is a number",
    "float_type": "Value is a number",
    "int_parsing": "Value is a whole number",
    "int_type": "Value is a whole number",
    "int_from_float": "Value is a whole number",
    "bool_parsing": "Value is on or off",
    "bool_type": "Value is on or off",
    "string_type": "Value is text",
    "finite_number": "Value is a finite number",
}

_VALUE_ERROR = "Value error, "


def asked(problem: ErrorDetails) -> str | None:
    """Return what the schema asks of a value it refused, as ``Value > 0``, or None."""
    kind = problem["type"]
    context = problem.get("ctx") or {}
    if kind in _ASKS and _ASKS[kind][0] in context:
        key, relation = _ASKS[kind]
        bound = context[key]
        number = isinstance(bound, int | float) and not isinstance(bound, bool)
        shown = f"{bound:.12g}" if number else str(bound).replace("'", "")
        return f"Value {relation} {shown}"
    return _KINDS.get(kind)


def said(problem: ErrorDetails) -> str:
    """Return a refused value's problem as a sentence: what the schema asks, else its message."""
    found = asked(problem) or str(problem["msg"]).removeprefix(_VALUE_ERROR)
    words = found.rstrip()
    return words if words.endswith((".", "?", "!")) else f"{words}."


def _problem_lines(error: ValidationError) -> list[str]:
    problems = error.errors()
    count = len(problems)
    lines = [f"{count} problem{'' if count == 1 else 's'} in the case document"]
    for problem in problems:
        loc = problem["loc"]
        dotted = ".".join(str(part) for part in loc) if loc else "<document>"
        if problem["type"] == "extra_forbidden":
            accepted = _keys_of(_owner_of(loc))
            close = difflib.get_close_matches(str(loc[-1]), accepted, n=1)
            hint = (
                f"A close name is {close[0]!r}."
                if close
                else f"This block accepts {', '.join(accepted)}."
            )
            lines.append(f"  {dotted}: unknown key. {hint}")
        else:
            lines.append(f"  {dotted}: {said(problem)}")
    return lines


def render_problems(source: str, error: ValidationError) -> str:
    """Render a pydantic error as one ``<dotted.path>: <what>`` line per problem."""
    first, *rest = _problem_lines(error)
    return "\n".join([f"{source}: {first}", *rest])


def case_refusal(source: str, error: ValidationError) -> CaseValidationError:
    """Return the refusal of a document whose validation raised ``error``, at its locations."""
    paths = dict.fromkeys(
        ".".join(str(part) for part in problem["loc"])
        for problem in error.errors()
        if problem["loc"]
    )
    return CaseValidationError(
        "\n".join(_problem_lines(error)), error, case_paths=tuple(paths), file=source
    )


def validate_mapping(
    raw: object, source: str, model: type[CaseDocument] = CaseDocument
) -> CaseDocument:
    """Validate a parsed case mapping against the schema, the `models:` key included."""
    if not isinstance(raw, Mapping):
        raise CaseValidationError(
            f"A case file must be a YAML mapping. It is a {type(raw).__name__}.", file=source
        )
    refuse_earlier(raw, source)
    declared = raw.get("schema")
    if declared in RETIRED_SCHEMAS:
        raise CaseValidationError(
            f"The schema {declared!r} is retired. Declare {SCHEMA!r}. A case with "
            "structure: that keeps its geometry must add geometry.density.atoms: as_loaded.",
            case_paths=("schema", "geometry.density.atoms"),
            file=source,
        )
    if declared != SCHEMA:
        raise CaseValidationError(
            f"The schema must be {SCHEMA!r}. It is {declared!r}.",
            case_paths=("schema",),
            file=source,
        )
    try:
        return model.model_validate(raw)
    except ValidationError as error:
        raise case_refusal(source, error) from error


def dump_case(document: CaseDocument, path: str | Path) -> Path:
    """Write a validated case document back to YAML and return the path written."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(dumps_case(document), encoding="utf-8")
    return target


def dumps_case(document: CaseDocument, *, set_only: bool = False) -> str:
    """Return a validated case document as YAML text, under the aliases a case file writes.

    A case that defines variables or expressions writes them as written, beside the numbers.
    With ``set_only``, a value that no file set, a default or an unset value, is left out.
    """
    payload = document.model_dump(by_alias=True, mode="json", exclude_unset=set_only)
    record = document.variables_record
    if record is not None:
        payload = record.written(payload)
    return str(yaml.safe_dump(payload, sort_keys=False))


def _frozen(value: object) -> Hashable:
    if isinstance(value, dict):
        return frozenset((key, _frozen(item)) for key, item in value.items())
    if isinstance(value, list | tuple):
        return tuple(_frozen(item) for item in value)
    return value
