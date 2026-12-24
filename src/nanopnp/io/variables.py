"""Case variables: named values with units and formulas of them, resolved to numbers."""

from __future__ import annotations

import math
import re
from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass
from fractions import Fraction
from functools import cache
from typing import Any, Literal, get_args, get_origin

from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

from nanopnp.core.errors import InvalidValueError, UnknownNameError
from nanopnp.core.quantities import UNITS
from nanopnp.io.case import CaseValidationError, FieldType, FieldValue, said
from nanopnp.io.case_paths import (
    SEQUENCE_INDEX,
    _declaration,
    _entry_annotation,
    _literal_options,
    case_fields,
    extra_blocks,
)
from nanopnp.io.expressions import DIMENSIONLESS as _DIMENSIONLESS
from nanopnp.io.expressions import (
    EXACT,
    FUNCTIONS,
    MAX_EXPRESSION_LENGTH,
    NAME,
    Expression,
    Number,
    Quantity,
    Registry,
    Value,
    in_unit,
    order,
    parse,
    quantity,
    registry,
    root,
    units_read,
    walk,
)

__all__ = [
    "DIMENSIONLESS",
    "FUNCTIONS",
    "MAX_EXPRESSION_LENGTH",
    "SUFFIX_UNITS",
    "Number",
    "Quantity",
    "Registry",
    "Resolution",
    "Variable",
    "expression_paths",
    "field_unit",
    "known_unit",
    "numeric_paths",
    "resolve",
    "typed_number",
    "unit_symbol",
]

# A unit follows from the last component of a field's name; the longest suffix is tried first.
SUFFIX_UNITS: dict[str, str] = {
    suffix: UNITS[suffix].pint for suffix in ("_C_m2", "_nm", "_ns", "_V", "_M", "_K", "_e")
}

DIMENSIONLESS: frozenset[str] = frozenset(
    {
        "geometry.density.sharpness",
        "inputs.charge.form.parameters",
        "geometry.contour.isolevel",
        "charge.ph",
        "charge.edits.0.radius_scale",
        "charge.smearing.sharpness",
        "electrolyte.species.0.z",
        "physics.solid_permittivities",
        "numerics.mesh.size_scale",
        "numerics.nonlinear.max_iter",
        "numerics.nonlinear.rtol",
        "structure.ensemble.frames.count",
    }
)

_NAME = NAME


class Variable(BaseModel):
    """One variable of a case: a value or an expression of other variables, with its unit."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    value: float | None = Field(default=None, allow_inf_nan=False)
    expression: str | None = None
    unit: str = Field(default=_DIMENSIONLESS, min_length=1, max_length=64)

    @model_validator(mode="after")
    def _exactly_one(self) -> Variable:
        if (self.value is None) == (self.expression is None):
            raise ValueError("Set exactly one of value: and expression:.")
        return self

    def written(self) -> dict[str, Any]:
        """Return the definition as a case file writes it."""
        return self.model_dump(exclude_none=True)


@dataclass(frozen=True, eq=False)
class Resolution:
    """What resolving a case's variables found.

    Parameters
    ----------
    definitions
        Each variable as written.
    values
        Each variable's value as a float in its declared unit.
    expressions
        Field path to the expression the case wrote there.
    uses
        Variable name or field path to the variable names its expression reads directly.
    """

    definitions: Mapping[str, Variable]
    values: Mapping[str, float]
    expressions: Mapping[str, str]
    uses: Mapping[str, frozenset[str]]


def _kind(annotation: FieldType) -> Literal["int", "float"] | None:
    # A tuple is a pair of coordinates, written as numbers and never as an expression.
    origin: object = get_origin(annotation)
    if origin is tuple:
        return None
    if hasattr(annotation, "__metadata__"):
        return _kind(get_args(annotation)[0])
    options = [annotation, *get_args(annotation)]
    flat = [get_args(item)[0] if hasattr(item, "__metadata__") else item for item in options]
    if float in flat:
        return "float"
    return "int" if int in flat else None


@cache
def _numeric() -> dict[str, tuple[Literal["int", "float"], FieldType, bool]]:
    found: dict[str, tuple[Literal["int", "float"], FieldType, bool]] = {}
    for reference in case_fields():
        entry = _entry_annotation(reference.annotation)
        if entry is not None and entry[1] == "mapping":
            kind = _kind(entry[0])
            if kind is not None:
                found[reference.path] = (kind, entry[0], True)
            continue
        kind = _kind(reference.annotation)
        if kind is not None:
            found[reference.path] = (kind, reference.annotation, False)
    return found


def numeric_paths() -> tuple[str, ...]:
    """Return the generic path of every case field that takes a number.

    A list is entered at index ``0``, and a mapping of numbers is one entry.
    """
    return tuple(_numeric())


def field_unit(path: str) -> str:
    """Return the unit text a numeric field takes, ``dimensionless`` where it has none.

    Raises
    ------
    UnknownNameError
        If the field's name carries no unit suffix and is not listed as dimensionless, so a new
        field cannot enter the case schema without a unit.
    """
    leaf = path.rsplit(".", 1)[-1]
    for suffix in sorted(SUFFIX_UNITS, key=len, reverse=True):
        if leaf.endswith(suffix):
            return SUFFIX_UNITS[suffix]
    if path in DIMENSIONLESS:
        return _DIMENSIONLESS
    raise UnknownNameError(
        f"{path!r} takes a number, but its name has no unit suffix "
        f"({', '.join(sorted(SUFFIX_UNITS))}) and it is not listed as dimensionless.",
        case_paths=(path,),
    )


def _suffix_text(unit: str) -> str:
    for suffix, text in SUFFIX_UNITS.items():
        if text == unit:
            return f" (the suffix {suffix!r})"
    return ""


def _generic(parts: Sequence[str]) -> str:
    return ".".join(SEQUENCE_INDEX if part.isdigit() else part for part in parts)


def _numeric_leaf(parts: Sequence[str]) -> tuple[str, Literal["int", "float"], FieldType] | None:
    table = _numeric()
    path = _generic(parts)
    if path in table and not table[path][2]:
        kind, annotation, _ = table[path]
        return path, kind, annotation
    parent = _generic(parts[:-1])
    if parent in table and table[parent][2]:
        kind, annotation, _ = table[parent]
        return parent, kind, annotation
    extra = extra_blocks().get(parent)
    if extra is not None and _declaration(path) is None:
        return path, "float", extra
    return None


def _site_unit(parts: Sequence[str], generic: str) -> str:
    # A member of a mapping or of a block's own keys names its unit by its own suffix first,
    # else takes its block's: the mapping's unit, or a pure number in a block of keys.
    member = _generic(parts)
    if member == generic and _generic(parts[:-1]) not in extra_blocks():
        return field_unit(generic)
    leaf = parts[-1]
    for suffix in sorted(SUFFIX_UNITS, key=len, reverse=True):
        if leaf.endswith(suffix):
            return SUFFIX_UNITS[suffix]
    return field_unit(generic) if member != generic else _DIMENSIONLESS


@dataclass(frozen=True)
class _Where:
    # The file read and the case path a refusal is about.
    file: str
    path: str

    def problem(self, message: str) -> CaseValidationError:
        return CaseValidationError(
            f"{self.path}: {message}", case_paths=(self.path,), file=self.file
        )

    def within(self, suffix: str) -> _Where:
        return _Where(self.file, f"{self.path}{suffix}")


@dataclass(frozen=True)
class _Site:
    # A walk's refusals at one case path, over the case's variables and their units.
    where: _Where
    units: Mapping[str, str]

    def problem(self, message: str) -> CaseValidationError:
        return self.where.problem(message)

    def unknown(self, name: str) -> str:
        known = ", ".join(sorted(self.units)) or "none"
        return f"{name!r} is not a variable of the case. The case defines {known}."

    def written(self, name: str) -> str | None:
        return self.units.get(name)


@dataclass(frozen=True)
class _Cycles:
    file: str

    def cycle(self, names: Sequence[str]) -> CaseValidationError:
        return CaseValidationError(
            f"variables.{names[0]}: the variables refer to each other in a cycle: "
            + " -> ".join(names)
            + ". Remove one reference of the cycle.",
            case_paths=tuple(f"variables.{each}" for each in dict.fromkeys(names)),
            file=self.file,
        )


def known_unit(unit: str) -> bool:
    """Return whether the units library knows ``unit``, as a variable's unit is checked."""
    try:
        quantity(Fraction(1), unit).to_root_units()
    except Exception:  # pint raises several types, and AssertionError among them
        return False
    return True


_SUPERSCRIPT = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")


def unit_symbol(unit: str) -> str:
    """Return a variable's unit as its symbols, ``Å`` for ``angstrom``; as written where none fits.

    The dimensionless unit is the empty text; a unit with a power not whole stays as written.
    """
    if unit == _DIMENSIONLESS:
        return ""
    try:
        items = list(quantity(Fraction(1), unit).unit_items())
    except Exception:  # pint raises several types, and AssertionError among them
        return unit
    if any(Fraction(power).denominator != 1 for _, power in items):
        return unit
    units = registry()

    def written(name: str, power: int) -> str:
        # pint's micro is the Greek mu; the package writes the micro sign, as in µm/s.
        symbol = str(units.get_symbol(name)).replace("\u03bc", "\u00b5")
        return symbol if power == 1 else f"{symbol}{str(power).translate(_SUPERSCRIPT)}"

    above = [written(name, int(power)) for name, power in items if power > 0]
    below = [written(name, -int(power)) for name, power in items if power < 0]
    top = "·".join(above) or "1"
    return top if not below else f"{top}/{'·'.join(below)}"


# A number as a person types it, then its unit, if any: ``1e-6``, ``100 mM``, ``.5 Å``.
_TYPED = re.compile(r"^([+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?)\s*(.*)$")


def typed_number(
    text: str, path: str | None = None, *, unit: str = _DIMENSIONLESS
) -> Fraction | int | None:
    """Return a number typed with an optional unit, read exactly in ``path``'s unit.

    An empty text is None. Without ``path`` the number is read in ``unit``, a pure one by default.
    An integer field's number is an ``int``; any other is a ``Fraction``, which a caller stores as
    a float.

    Raises
    ------
    UnknownNameError
        If the text is no number, its unit is unknown, or ``path`` is no numeric case path.
    InvalidValueError
        If the unit is of another dimension than the field's, an integer field is given a
        fraction, or the number is out of a float's range.
    """
    written = text.strip()
    if not written:
        return None
    paths = () if path is None else (path,)
    found = _TYPED.match(written)
    if found is None:
        raise UnknownNameError(
            f"{written} is not a number. Write a number, and its unit if it has one, as 1e-6 or "
            "100 mM.",
            case_paths=paths,
        )
    # Checked before the exact number is made: an exponent such as 1e-99999999 builds an integer
    # of that many digits, and a number past a float's range cannot be stored.
    exponent = (found.group(3) or "e0")[1:].lstrip("+-").lstrip("0")
    if len(exponent) > 3 or not math.isfinite(float(found.group(1))):
        raise _out_of_range(written, paths)
    number, said = Fraction(found.group(1)), found.group(4).strip()
    kind: Literal["int", "float"] = "float"
    target = unit
    if path is not None:
        parts = path.split(".")
        leaf = _numeric_leaf(parts)
        if leaf is None:
            raise UnknownNameError(f"{path} is not a number of a case.", case_paths=paths)
        generic, kind, _ = leaf
        target = _site_unit(parts, generic)
    if said:
        if not known_unit(said):
            raise UnknownNameError(
                f"{said} is not a unit that the units library knows. Write another unit.",
                case_paths=paths,
            )
        try:
            converted = quantity(number, said).to(registry().parse_units(target)).magnitude
        except Exception:  # pint raises several types, and its DimensionalityError among them
            symbol = unit_symbol(target)
            wanted = f"in {symbol}" if symbol else "a pure number"
            raise InvalidValueError(f"{written} is not {wanted}.", case_paths=paths) from None
        number = Fraction(converted)
    if kind == "int":
        if number.denominator != 1:
            raise InvalidValueError(f"{written} is not a whole number.", case_paths=paths)
        return int(number)
    try:
        float(number)
    except OverflowError:
        raise _out_of_range(written, paths) from None
    return number


def _out_of_range(written: str, paths: tuple[str, ...]) -> InvalidValueError:
    return InvalidValueError(
        f"{written} is out of the range a number can hold. Write a power of ten between -300 "
        "and 300.",
        case_paths=paths,
    )


def _check_unit(unit: str, where: _Where) -> None:
    if not known_unit(unit):
        raise where.problem(
            f"{unit!r} is not a unit that the units library knows. Write another unit."
        )


def _definitions(raw: FieldValue, source: str) -> dict[str, Variable]:
    if raw is None:
        return {}
    if not isinstance(raw, Mapping):
        raise CaseValidationError(
            "The variables: block must map a name to {value: <number>, unit: "
            "<text>} or {expression: <text>, unit: <text>}.",
            case_paths=("variables",),
            file=source,
        )
    found: dict[str, Variable] = {}
    for name, body in raw.items():
        where = _Where(source, f"variables.{name}")
        if not isinstance(name, str) or not _NAME.match(name):
            raise where.problem(
                "A variable name must be a letter, then letters, digits or underscores."
            )
        if name in FUNCTIONS or name == "auto":
            raise where.problem(f"{name!r} is reserved. It cannot name a variable.")
        if not isinstance(body, Mapping):
            raise where.problem(
                "The variable must be a mapping with value: or expression:, and unit:."
            )
        try:
            found[name] = Variable.model_validate(dict(body))
        except ValidationError as error:
            reasons = " ".join(
                f"{'.'.join(str(part) for part in problem['loc']) or 'It'}: {said(problem)}"
                for problem in error.errors()
            )
            raise where.problem(reasons) from None
        _check_unit(found[name].unit, where.within(".unit"))
    return found


def _variable_value(
    name: str,
    variable: Variable,
    expression: Expression | None,
    env: dict[str, Value],
    units: Mapping[str, str],
    source: str,
) -> Value:
    where = _Where(source, f"variables.{name}")
    if expression is None:
        assert variable.value is not None
        return root(Fraction(repr(variable.value)), variable.unit)
    site = _Site(where, units)
    result = walk(expression, env, EXACT, site)
    if result.unit.dimensionality != quantity(Fraction(1), variable.unit).dimensionality:
        raise where.problem(
            f"{expression.text!r}{units_read(expression, site)} does not have the dimension "
            f"of its declared unit {variable.unit!r}. Change the expression or the unit."
        )
    converted = quantity(result.magnitude, result.unit).to_root_units()
    return Value(converted.magnitude, converted.units)


def resolve(raw: FieldValue, source: str) -> tuple[FieldValue, Resolution | None]:
    """Resolve the variables and expressions of a case mapping to numbers.

    Returns the mapping with ``variables:`` removed and every expression replaced by its number
    in the unit of the field it sits at, and what was found; ``(raw, None)`` for a case that
    defines no variable and writes no expression.

    Raises
    ------
    CaseValidationError
        If a variable or expression is malformed, refers to an unknown name or a cycle, or does not
        have the dimension of the field it sits at; the message starts with ``source``.
    """
    if not isinstance(raw, Mapping):
        return raw, None
    definitions = _definitions(raw.get("variables"), source)
    sites = list(_expression_sites(raw))
    if not definitions and not sites:
        if "variables" in raw:
            return {key: value for key, value in raw.items() if key != "variables"}, None
        return raw, None

    trees: dict[str, Expression | None] = {}
    uses: dict[str, frozenset[str]] = {}
    for name, variable in definitions.items():
        where = _Where(source, f"variables.{name}")
        if variable.expression is None:
            trees[name], uses[name] = None, frozenset()
        else:
            tree = parse(variable.expression, where)
            trees[name], uses[name] = tree, tree.names
    unknown = sorted({used for names in uses.values() for used in names} - set(definitions))
    if unknown:
        owner = next(name for name, names in uses.items() if unknown[0] in names)
        raise _Where(source, f"variables.{owner}").problem(
            f"{unknown[0]!r} is not a variable of the case. "
            f"The case defines {', '.join(definitions) or 'none'}."
        )

    env: dict[str, Value] = {}
    units = {name: variable.unit for name, variable in definitions.items()}
    for name in order(uses, _Cycles(source)):
        env[name] = _variable_value(name, definitions[name], trees[name], env, units, source)
    values = {
        name: _as_field(
            in_unit(env[name], variable.unit),
            "float",
            _Where(source, f"variables.{name}"),
            variable.expression or repr(variable.value),
            variable.unit,
        )
        for name, variable in definitions.items()
    }

    resolved = _copy(raw)
    resolved.pop("variables", None)
    expressions: dict[str, str] = {}
    field_uses: dict[str, frozenset[str]] = {}
    for dotted, parts, text in sites:
        leaf = _numeric_leaf(parts)
        assert leaf is not None
        generic, kind, _ = leaf
        where = _Where(source, dotted)
        site = _Site(where, units)
        expression = parse(text, where)
        used = expression.names
        result = walk(expression, env, EXACT, site)
        unit = _site_unit(parts, generic)
        expected = quantity(Fraction(1), unit).dimensionality
        if result.unit.dimensionality != expected:
            raise where.problem(
                f"{text!r}{units_read(expression, site)} does not have the "
                f"dimension that this field takes: {unit}{_suffix_text(unit)}. "
                "Change the expression."
            )
        number = in_unit(result, unit)
        _place(resolved, parts, _as_field(number, kind, where, text, unit))
        expressions[dotted] = text
        field_uses[dotted] = used
    return resolved, Resolution(
        definitions=definitions,
        values=values,
        expressions=expressions,
        uses={**uses, **field_uses},
    )


def _as_field(
    number: Number, kind: Literal["int", "float"], where: _Where, text: str, unit: str
) -> int | float:
    try:
        value = float(number)
    except OverflowError:
        raise where.problem(f"{text!r} is too large for a float.") from None
    if not math.isfinite(value):
        raise where.problem(f"{text!r} is not a finite number.")
    if kind == "int":
        if value != int(value):
            raise where.problem(f"{text!r} is {value:g}. This field takes a whole number.")
        return int(value)
    return value


def expression_paths(raw: FieldValue) -> tuple[str, ...]:
    """Return the dotted path of every numeric field of a case mapping that holds an expression."""
    return tuple(dotted for dotted, _, _ in _expression_sites(raw))


def _expression_sites(
    node: FieldValue, parts: tuple[str, ...] = ()
) -> Iterator[tuple[str, tuple[str, ...], str]]:
    if parts and parts[0] == "variables":
        return
    if isinstance(node, Mapping):
        for key, item in node.items():
            yield from _expression_sites(item, (*parts, str(key)))
    elif isinstance(node, list):
        for index, item in enumerate(node):
            yield from _expression_sites(item, (*parts, str(index)))
    elif isinstance(node, str) and parts:
        leaf = _numeric_leaf(parts)
        if leaf is None or _plain_number(node):
            return
        _, _, annotation = leaf
        if node in (_literal_options(annotation) or ()):
            return
        yield ".".join(parts), parts, node


def _plain_number(text: str) -> bool:
    # A numeral in a string is the schema's to read, as it was before variables existed. `inf` and
    # `nan` convert too, but they are names a variable may take, so a numeral needs a digit.
    try:
        float(text)
    except ValueError:
        return False
    return any(character.isdigit() for character in text)


def _copy(node: FieldValue) -> FieldValue:
    if isinstance(node, Mapping):
        return {key: _copy(item) for key, item in node.items()}
    if isinstance(node, list):
        return [_copy(item) for item in node]
    return node


def _place(mapping: dict[str, Any], parts: Sequence[str], value: int | float) -> None:
    cursor: Any = mapping
    for part in parts[:-1]:
        cursor = cursor[int(part)] if isinstance(cursor, list) else cursor[part]
    last = parts[-1]
    if isinstance(cursor, list):
        cursor[int(last)] = value
    else:
        cursor[last] = value
