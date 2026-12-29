"""Which kind of model owns each case path, and the values a model lists first."""

from __future__ import annotations

import copy
import math
import re
from collections.abc import Mapping
from dataclasses import dataclass, field
from functools import cache
from pathlib import Path
from typing import Any, Literal

from nanopnp.io.case import CaseValidationError, FieldValue
from nanopnp.io.case_paths import (
    SEQUENCE_INDEX,
    _entry_annotation,
    field_at,
    schema_bounds,
    schema_default,
)
from nanopnp.io.variables import field_unit, numeric_paths, unit_symbol

ModelKind = Literal["molecular", "continuum", "physics"]

Kind = ModelKind | Literal["study"]

# The longest dotted prefix decides; a path with no row is the study's. A mixed block such as
# `charge` is split below its own name.
OWNERS: dict[str, Kind] = {
    "structure": "molecular",
    "charge.ph": "molecular",
    "charge.forcefield": "molecular",
    "charge.titration": "molecular",
    "charge.edits": "molecular",
    "inputs.pqr": "molecular",
    "geometry": "continuum",
    "charge.exclusion_offset_nm": "continuum",
    "charge.dielectric_transition_nm": "continuum",
    "numerics.mesh": "continuum",
    "inputs.mesh": "continuum",
    "inputs.profile": "continuum",
    "physics": "physics",
    "electrolyte": "physics",
    "boundary_conditions": "physics",
    "numerics.elements": "physics",
    "numerics.stabilisation": "physics",
    "numerics.wall_distance": "physics",
    "numerics.log_variables": "physics",
}

# The values a model lists first when its file has no `exposes:`, as (name, path).
EXPOSED: dict[ModelKind, tuple[tuple[str, str], ...]] = {
    "molecular": (("pH", "charge.ph"),),
    "continuum": (("size_scale", "numerics.mesh.size_scale"),),
    "physics": (
        ("concentration", "electrolyte.concentration_M"),
        ("bias", "boundary_conditions.bias_V"),
    ),
}

_EXPOSED_NAME = re.compile(r"[A-Za-z][A-Za-z0-9_]*")

# The sources outside a project a model is taken from: the user's own library and the presets.
LibrarySource = Literal["user", "presets"]

# The residue edits, the value the Molecular suite saves a variant with.
VARIANT_PATH = "charge.edits"


def owner_of(path: str) -> Kind:
    """Return which model owns a dotted case path: the longest prefix in ``OWNERS``, else study."""
    parts = path.split(".")
    for depth in range(len(parts), 0, -1):
        found = OWNERS.get(".".join(parts[:depth]))
        if found is not None:
            return found
    return "study"


@dataclass(frozen=True)
class ExposedValue:
    """A value a model lists first for its studies: its name, field, unit, range and default."""

    name: str
    path: str
    unit: str
    low: float | None
    high: float | None
    default: FieldValue
    span: tuple[float | None, float | None] | None = None
    """The range as the file writes it, an open end None; None where the file writes none."""


@dataclass(frozen=True)
class VariantOf:
    """The model a variant was made from, and whether it still reads that model's values.

    Parameters
    ----------
    model
        The parent's file name, beside the variant's own file.
    linked
        Whether the variant holds only the values it changes and reads every other from its
        parent; a copy holds every value itself.
    """

    model: str
    linked: bool


@dataclass(frozen=True)
class Origin:
    """Where a model taken from outside its project came from, as its file's header records it.

    Parameters
    ----------
    version
        The source's version when the model was taken, 0 where the source carried none.
    values
        The source's values as they were taken, each input path as the project's copy names it.
    """

    library: LibrarySource
    name: str
    version: int
    values: Mapping[str, Any]

    def summary(self) -> dict[str, Any]:
        """Return this record as plain data, key for key as the header holds it."""
        return {
            "library": self.library,
            "name": self.name,
            "version": self.version,
            "values": copy.deepcopy(dict(self.values)),
        }


@dataclass(frozen=True, eq=False)
class ModelFile:
    """One model file a study read: its kind, name, location, digest, exposed values and body.

    ``body`` is the layer a study merges: the keys the kind owns, without ``HEADER_KEYS``. A linked
    variant's body is its own over its parent's, and ``parent`` is the parent's file. ``version`` is
    a library model's own, 0 where the file holds none, and ``origin`` a taken model's source.
    """

    kind: ModelKind
    name: str
    path: Path
    sha256: str
    exposed: tuple[ExposedValue, ...] = ()
    body: Mapping[str, Any] = field(default_factory=dict)
    variant_of: VariantOf | None = None
    parent: Path | None = None
    version: int = 0
    origin: Origin | None = None


def exposed_values(
    kind: ModelKind, raw: Mapping[str, Any], source: str
) -> tuple[ExposedValue, ...]:
    """Return the values a model file exposes: its ``exposes:`` list, else its kind's default.

    ``raw`` is the file's whole mapping. Each entry takes its unit from its field, its range from
    the entry, else the field's schema bounds, and its default from the model, else the schema.

    Raises
    ------
    CaseValidationError
        An entry's name repeats or is not a name, its path is not a numeric field of the case or
        belongs to another kind, its range is not two finite increasing numbers, or the model's
        own value lies outside its range.
    """
    declared = raw.get("exposes")
    entries: list[tuple[object, str, object]]
    if declared is None:
        entries = [(name, path, None) for name, path in EXPOSED[kind]]
    elif isinstance(declared, list):
        entries = [_exposed_entry(entry, source) for entry in declared]
    else:
        raise CaseValidationError(
            f"The exposes: value {declared!r} is not a list of {{name, path, range}}. "
            "Write a list of entries.",
            file=source,
        )
    numeric = _exposable_paths()
    found: list[ExposedValue] = []
    for name, path, span in entries:
        where = f"exposes: {name}"
        if not isinstance(name, str) or not _EXPOSED_NAME.fullmatch(name):
            raise CaseValidationError(
                f"{where}: the name must match [A-Za-z][A-Za-z0-9_]*.", file=source
            )
        if any(value.name == name for value in found):
            raise CaseValidationError(
                f"{where}: the name is exposed twice. Use each name once.", file=source
            )
        generic = ".".join(SEQUENCE_INDEX if part.isdigit() else part for part in path.split("."))
        if generic not in numeric:
            raise CaseValidationError(
                f"{where}: {path} is not a numeric field of the case. Use a numeric field.",
                case_paths=(path,),
                file=source,
            )
        if owner_of(path) != kind:
            raise CaseValidationError(
                f"{where}: {path} belongs to {_holder(owner_of(path))}, not to a {kind} model. "
                f"Use a field of a {kind} model.",
                case_paths=(path,),
                file=source,
            )
        own = _value_in(raw, path)
        if own is None:
            has_default, own = schema_default(generic)
            own = own if has_default else None
        bounds, unit = schema_bounds(generic), field_unit(generic)
        written = None if span is None else _range(span, where, source)
        # An open end, or no range, is the field's schema bound, or none.
        low = bounds[0] if written is None or written[0] is None else written[0]
        high = bounds[1] if written is None or written[1] is None else written[1]
        if written is not None and low is not None and high is not None and not low < high:
            # An end written alone may lie past the field's bound at the open end.
            raise CaseValidationError(
                f"{where}: the range {_range_words(low, high, unit)} is not in increasing order, "
                "its open end being the field's bound. Write an end inside the field's bounds.",
                case_paths=(path,),
                file=source,
            )
        if written is not None and isinstance(own, int | float) and not _within(own, low, high):
            raise CaseValidationError(
                f"{where}: the value {_with_unit(repr(own), unit)} of the model is outside its "
                f"range {_range_words(low, high, unit)}. Change the range or the value.",
                case_paths=(path,),
                file=source,
            )
        found.append(ExposedValue(name, path, unit, low, high, own, written))
    return tuple(found)


def exposable_paths(kind: ModelKind) -> tuple[str, ...]:
    """Return the generic paths of the numeric values a model of ``kind`` may expose, sorted."""
    return tuple(sorted(path for path in _exposable_paths() if owner_of(path) == kind))


@cache
def _exposable_paths() -> frozenset[str]:
    # A mapping of numbers is one numeric field to a variable, but it is not one value to expose.
    return frozenset(
        path for path in numeric_paths() if _entry_annotation(field_at(path).annotation) is None
    )


def _exposed_entry(entry: object, source: str) -> tuple[object, str, object]:
    if not isinstance(entry, Mapping):
        raise CaseValidationError(
            f"The exposes: entry {entry!r} is not an entry of {{name, path, range}}.", file=source
        )
    # YAML reads `yes:` or `1:` as a key that is not a string.
    unknown = sorted(str(key) for key in set(entry) - {"name", "path", "range"})
    if unknown:
        raise CaseValidationError(
            f"The exposes: entry {entry.get('name')} has the unknown key {unknown[0]}. An entry "
            "holds name, path and an optional range.",
            file=source,
        )
    name, path = entry.get("name"), entry.get("path")
    if not isinstance(path, str):
        raise CaseValidationError(
            f"The exposes: entry {name} names {path!r}, which is not a case path. Use a path "
            "of the schema.",
            file=source,
        )
    return name, path, entry.get("range")


def _range(span: object, where: str, source: str) -> tuple[float | None, float | None]:
    # One end may be open, written null; at least one is a finite number.
    if isinstance(span, list) and len(span) == 2:
        low, high = (_finite(bound) for bound in span)
        each_read = all(
            end is not None or bound is None for end, bound in zip((low, high), span, strict=True)
        )
        some = low is not None or high is not None
        if each_read and some and (low is None or high is None or low < high):
            return low, high
    raise CaseValidationError(
        f"{where}: the range is not two ends in increasing order, each a finite number or null "
        "for an open end, at least one a number. Write the low end first, as [0.1, 2] or "
        "[0.1, null].",
        file=source,
    )


def _finite(bound: object) -> float | None:
    if isinstance(bound, int | float) and not isinstance(bound, bool) and math.isfinite(bound):
        return float(bound)
    return None


def _within(value: float, low: float | None, high: float | None) -> bool:
    return (low is None or low <= value) and (high is None or value <= high)


# Each number has its unit beside it: a reader, such as the workbench, may show it in another.
def _range_words(low: float | None, high: float | None, unit: str) -> str:
    least, most = ("" if end is None else _with_unit(f"{end:g}", unit) for end in (low, high))
    if not least and not most:
        return "any value"
    if not most:
        return f"from {least}"
    return f"{least} to {most}" if least else f"up to {most}"


def _with_unit(number: str, unit: str) -> str:
    return f"{number} {unit_symbol(unit)}".rstrip()


def _value_in(raw: Mapping[str, Any], path: str) -> FieldValue:
    cursor: object = raw
    for part in path.split("."):
        cursor = _child(cursor, part)
    return cursor


def _holder(owner: Kind) -> str:
    return "the study" if owner == "study" else f"the {owner} model"


def _child(node: object, part: str) -> object:
    if isinstance(node, dict):
        return node.get(part)
    if isinstance(node, list) and part.isdigit() and int(part) < len(node):
        return node[int(part)]
    return None
