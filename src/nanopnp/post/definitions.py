"""Definitions over a solved run: constants and expressions of its fields, checked, then read."""

from __future__ import annotations

import contextlib
import functools
import keyword
import math
import re
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from fractions import Fraction
from typing import TYPE_CHECKING, Final

from nanopnp.core.constants import FARADAY
from nanopnp.core.errors import InvalidValueError
from nanopnp.core.quantities import unit_of
from nanopnp.io.expressions import (
    DIMENSIONLESS,
    EXACT,
    FUNCTIONS,
    NAME,
    Expression,
    Fault,
    Magnitude,
    Number,
    Unit,
    Value,
    in_unit,
    order,
    parse,
    quantity,
    root,
    units_read,
    walk,
)
from nanopnp.io.variables import Variable

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

    from nanopnp.post.fields import Located, SolutionFields

__all__ = [
    "VARIES",
    "ArrayOps",
    "CheckOps",
    "DefinitionError",
    "Definitions",
    "check",
    "check_written",
    "field_names",
    "for_fields",
    "reads",
    "symbol",
]

_OFF_NAME = re.compile(r"[^A-Za-z0-9_]")

_RESERVED: frozenset[str] = frozenset({*FUNCTIONS, "auto"})

_POINT: dict[str, int] = {"r": 0, "z": 1}

_COMPONENTS: tuple[tuple[str, int], ...] = (("_r", 0), ("_z", 1))

_DENSITY = re.compile(r"j_(?P<species>.+)_A_m2\Z")

_LIBRARY_NAMES: tuple[str, ...] = ("F", "speed", "space_charge")

_VELOCITY = "u"

_LIBRARY_SENTENCES: dict[str, str] = {
    "F": "The Faraday constant.",
    "speed": "The size of the flow velocity.",
    "space_charge": "The ions' charge per volume.",
}

# The error of the sampled current density at a wall, measured for WP7.05's plan on
# examples/02-charged-pore (knowledge/06-numerics-fem/the-sampled-current-density-at-a-wall.md).
_DENSITY_SENTENCE = (
    "The current density of {species}, as the solver's flux gives it. Near a wall it is only as "
    "accurate as the wall's mesh: on a coarse mesh it shows a current into a charged wall, 42% of "
    "the fluid's largest at a wall size of 0.35 nm in the charged example, 3% at 0.1 nm and 0.5% "
    "at 0.05 nm."
)


class DefinitionError(InvalidValueError):
    """A definition over a solved run is refused; the message names the definition."""


class _Varies:
    def __repr__(self) -> str:
        return "VARIES"


VARIES: Final = _Varies()
"""The magnitude of a check where a value varies from point to point."""


def _varies(*magnitudes: Magnitude) -> bool:
    return any(magnitude is VARIES for magnitude in magnitudes)


class CheckOps:
    """Exact arithmetic on constants, as a case's variables have it; ``VARIES`` elsewhere."""

    def constant(self, number: int | float) -> Number:
        """Return the number as the fraction its text writes."""
        return EXACT.constant(number)

    def scalar(self, magnitude: Magnitude) -> Number | None:
        """Return the exact number, ``None`` where it varies."""
        return None if magnitude is VARIES else EXACT.scalar(magnitude)

    def carry(self, magnitude: Magnitude, fault: Fault) -> Magnitude:
        """Return an exact number as the exact walk carries it."""
        return magnitude if magnitude is VARIES else EXACT.carry(magnitude, fault)

    def negative(self, magnitude: Magnitude) -> Magnitude:
        """Return the negated magnitude."""
        return magnitude if magnitude is VARIES else EXACT.negative(magnitude)

    def absolute(self, magnitude: Magnitude) -> Magnitude:
        """Return the magnitude's absolute value."""
        return magnitude if magnitude is VARIES else EXACT.absolute(magnitude)

    def add(self, left: Magnitude, right: Magnitude) -> Magnitude:
        """Return the sum."""
        return VARIES if _varies(left, right) else EXACT.add(left, right)

    def subtract(self, left: Magnitude, right: Magnitude) -> Magnitude:
        """Return the difference."""
        return VARIES if _varies(left, right) else EXACT.subtract(left, right)

    def multiply(self, left: Magnitude, right: Magnitude) -> Magnitude:
        """Return the product."""
        return VARIES if _varies(left, right) else EXACT.multiply(left, right)

    def divide(self, left: Magnitude, right: Magnitude, fault: Fault) -> Magnitude:
        """Return the quotient, refusing a division by an exact zero."""
        if right is not VARIES and right == 0:
            raise fault.problem("The expression divides by zero.")
        return VARIES if _varies(left, right) else EXACT.divide(left, right, fault)

    def power(self, base: Magnitude, exponent: Magnitude, fault: Fault) -> Magnitude:
        """Return the power."""
        return VARIES if _varies(base, exponent) else EXACT.power(base, exponent, fault)

    def extreme(self, name: str, items: Sequence[Magnitude]) -> Magnitude:
        """Return the least or the greatest item."""
        return VARIES if _varies(*items) else EXACT.extreme(name, items)

    def exp(self, magnitude: Magnitude, fault: Fault) -> Magnitude:
        """Return the exponential."""
        return magnitude if magnitude is VARIES else EXACT.exp(magnitude, fault)

    def log(self, magnitude: Magnitude, fault: Fault) -> Magnitude:
        """Return the natural logarithm."""
        return magnitude if magnitude is VARIES else EXACT.log(magnitude, fault)


def _held(magnitude: Magnitude) -> bool:
    # A number the exact walk holds: a fraction, or a builtin float (NumPy's float64 subclasses it).
    return isinstance(magnitude, Fraction) or type(magnitude) is float


def _floats(magnitude: Magnitude) -> Magnitude:
    import numpy as np

    if not _held(magnitude):
        return magnitude
    try:
        return np.asarray(float(magnitude))
    except OverflowError:
        return np.asarray(math.inf if magnitude > 0 else -math.inf)


class ArrayOps:
    """``float64`` arithmetic on arrays, and the check's exact arithmetic on constants.

    A constant subexpression is the check's exact number, so its units are the check's; an array
    is NaN where a value is not finite, and nothing is refused that the check passed.
    """

    def constant(self, number: int | float) -> Magnitude:
        """Return the number as the fraction its text writes."""
        return EXACT.constant(number)

    def scalar(self, magnitude: Magnitude) -> Number | None:
        """Return an exact number, the number a 0-d array holds, ``None`` for any other."""
        import numpy as np

        if _held(magnitude):
            return EXACT.scalar(magnitude)
        return float(magnitude) if np.ndim(magnitude) == 0 else None

    def carry(self, magnitude: Magnitude, fault: Fault) -> Magnitude:
        """Return an exact number as the check carries it, an array NaN where not finite."""
        import numpy as np

        if _held(magnitude):
            return EXACT.carry(magnitude, fault)
        return np.where(np.isfinite(magnitude), magnitude, np.nan)

    def negative(self, magnitude: Magnitude) -> Magnitude:
        """Return the negated magnitude."""
        import numpy as np

        return EXACT.negative(magnitude) if _held(magnitude) else np.negative(magnitude)

    def absolute(self, magnitude: Magnitude) -> Magnitude:
        """Return the magnitude's absolute values."""
        import numpy as np

        return EXACT.absolute(magnitude) if _held(magnitude) else np.abs(magnitude)

    def add(self, left: Magnitude, right: Magnitude) -> Magnitude:
        """Return the sum."""
        import numpy as np

        if _held(left) and _held(right):
            return EXACT.add(left, right)
        return np.add(_floats(left), _floats(right))

    def subtract(self, left: Magnitude, right: Magnitude) -> Magnitude:
        """Return the difference."""
        import numpy as np

        if _held(left) and _held(right):
            return EXACT.subtract(left, right)
        return np.subtract(_floats(left), _floats(right))

    def multiply(self, left: Magnitude, right: Magnitude) -> Magnitude:
        """Return the product."""
        import numpy as np

        if _held(left) and _held(right):
            return EXACT.multiply(left, right)
        return np.multiply(_floats(left), _floats(right))

    def divide(self, left: Magnitude, right: Magnitude, fault: Fault) -> Magnitude:
        """Return the quotient."""
        import numpy as np

        if _held(left) and _held(right):
            return EXACT.divide(left, right, fault)
        return np.divide(_floats(left), _floats(right))

    def power(self, base: Magnitude, exponent: Magnitude, fault: Fault) -> Magnitude:
        """Return the power, NaN where either operand is, as ``1**nan`` and ``nan**0`` are not."""
        import numpy as np

        if _held(base) and _held(exponent):
            return EXACT.power(base, exponent, fault)
        base, exponent = _floats(base), _floats(exponent)
        raised = np.power(base, exponent)
        return np.where(np.isnan(base) | np.isnan(exponent), np.nan, raised)

    def extreme(self, name: str, items: Sequence[Magnitude]) -> Magnitude:
        """Return the pointwise least or greatest, NaN where any item is."""
        import numpy as np

        if all(_held(item) for item in items):
            return EXACT.extreme(name, items)
        arrays = [_floats(item) for item in items]
        return functools.reduce(np.minimum if name == "min" else np.maximum, arrays)

    def exp(self, magnitude: Magnitude, fault: Fault) -> Magnitude:
        """Return the exponential."""
        import numpy as np

        return EXACT.exp(magnitude, fault) if _held(magnitude) else np.exp(magnitude)

    def log(self, magnitude: Magnitude, fault: Fault) -> Magnitude:
        """Return the natural logarithm."""
        import numpy as np

        return EXACT.log(magnitude, fault) if _held(magnitude) else np.log(magnitude)


_CHECK = CheckOps()

_ARRAY = ArrayOps()


@dataclass(frozen=True)
class _Site:
    # The refusals about one definition, over every name it may read.
    name: str
    units: Mapping[str, str]

    def problem(self, message: str) -> DefinitionError:
        return DefinitionError(f"The definition {self.name!r}: {message}")

    def unknown(self, name: str) -> str:
        known = ", ".join(sorted(self.units)) or "none"
        return (
            f"{name!r} is not a field, a number of the run or a definition. The names are {known}."
        )

    def written(self, name: str) -> str | None:
        return self.units.get(name)


@dataclass(frozen=True)
class _Cycles:
    def cycle(self, names: Sequence[str]) -> DefinitionError:
        return DefinitionError(
            f"The definition {names[0]!r}: the definitions refer to each other in a cycle: "
            + " -> ".join(names)
            + ". Remove one reference of the cycle."
        )


@dataclass(frozen=True)
class _Entry:
    # A checked definition: its tree, its root unit, its exact root value where constant, and
    # the scale and offset that take a root value to its declared unit.
    variable: Variable
    expression: Expression | None
    unit: Unit
    exact: Number | None
    scale: float
    offset: float


@dataclass(frozen=True)
class Definitions:
    """Checked definitions over a run's names, evaluated where their names are read.

    Parameters
    ----------
    hidden
        The study's variables that a field, ``r``, ``z``, a number or an entry hides, in order.
    unused
        The keys of the model's names that name no field of the run, in the table's order.
    """

    _entries: Mapping[str, _Entry]
    _available: Mapping[str, float]
    _numbers: Mapping[str, Number]
    hidden: tuple[str, ...] = ()
    unused: tuple[str, ...] = ()
    _binding: Mapping[str, tuple[str, int | None]] = field(default_factory=dict)
    _sentences: Mapping[str, str] = field(default_factory=dict)
    _units: Mapping[str, str] = field(default_factory=dict)

    @property
    def names(self) -> tuple[str, ...]:
        """Return each definition's name, the library's among them."""
        return tuple(self._entries)

    def unit(self, name: str) -> str:
        """Return the unit a definition is declared in."""
        return self._entry(name).variable.unit

    def constant(self, name: str) -> float | None:
        """Return a constant definition's value in its unit, ``None`` where it varies."""
        entry = self._entry(name)
        if entry.exact is None:
            return None
        return float(in_unit(Value(entry.exact, entry.unit), entry.variable.unit))

    def description(self, name: str) -> str | None:
        """Return the library's sentence for one of its entries or a current's component."""
        return self._sentences.get(name)

    def evaluate(self, name: str, read: Callable[[str], np.ndarray]) -> np.ndarray:
        """Return a definition in its unit, ``read`` giving each name's array in its own unit.

        A point where a value read is NaN, or where the arithmetic has no finite value, reads
        NaN.
        """
        import numpy as np

        held = self.constant(name)
        if held is not None:
            return np.asarray(held, dtype=np.float64)
        done: dict[str, Value] = {}
        with np.errstate(all="ignore"):
            value = self._root(name, read, done)
        entry = self._entry(name)
        return np.asarray(value.magnitude * entry.scale + entry.offset, dtype=np.float64)

    def at(self, name: str, located: Located) -> np.ndarray:
        """Return a definition at located points, in its unit, of the located shape."""
        import numpy as np

        def read(symbol: str) -> np.ndarray:
            if symbol in _POINT:
                return located.points_nm[:, _POINT[symbol]].reshape(located.shape)
            key, component = self._binding[symbol]
            return located.read(key, component)

        found = self.evaluate(name, read)
        return np.array(np.broadcast_to(found, located.shape), dtype=np.float64)

    def _entry(self, name: str) -> _Entry:
        entry = self._entries.get(name)
        if entry is None:
            raise DefinitionError(
                f"{name!r} is no definition. The definitions are {', '.join(self._entries)}."
            )
        return entry

    def _root(self, name: str, read: Callable[[str], np.ndarray], done: dict[str, Value]) -> Value:
        import numpy as np

        held = done.get(name)
        if held is not None:
            return held
        entry = self._entry(name)
        if entry.exact is not None:
            value = Value(entry.exact, entry.unit)
        else:
            assert entry.expression is not None
            env: dict[str, Value] = {}
            for used in entry.expression.names:
                if used in self._entries:
                    env[used] = self._root(used, read, done)
                elif used in self._numbers:
                    env[used] = root(self._numbers[used], self._units[used])
                else:
                    factor = self._available[used]
                    unit = root(Fraction(1), self._units[used]).unit
                    values = np.asarray(read(used), dtype=np.float64)
                    env[used] = Value(values * factor, unit)
            site = _Site(name, self._units)
            value = walk(entry.expression, env, _ARRAY, site)
        done[name] = value
        return value


def symbol(key: str, names: Mapping[str, str] | None = None) -> str:
    """Return the name an expression reads a stored key by: the key less its unit, letters kept.

    Where ``names``, the model's names by the library's, holds that name, its value is returned.
    """
    unit = unit_of(key)
    stem = _OFF_NAME.sub("", key[: -len(unit.suffix)] if unit is not None else key)
    return (names or {}).get(stem, stem)


def field_names(
    keys: Mapping[str, int], names: Mapping[str, str], *, numbers: Iterable[str] = ()
) -> dict[str, str]:
    """Return the name each stored field is read by, under the model's ``names``.

    Parameters
    ----------
    keys
        Each stored key with its number of components, 1 or 2.
    names
        The model's name of a field by the library's, ``physics.names``.
    numbers
        The keys of the run record's numbers, whose symbols no field may take.

    Raises
    ------
    DefinitionError
        A name that is no name or is reserved, or that two of these give: a scalar's name, a
        vector's name with ``_r`` and ``_z``, a current density's name, ``r``, ``z``, the
        library's ``F``, ``speed`` and ``space_charge``, and a number of the record.
    """
    owners: dict[str, str] = {
        **{symbol(key): f"the record's number {key!r}" for key in sorted(numbers)},
        "r": "the point's r",
        "z": "the point's z",
        **{name: f"the library's {name}" for name in _LIBRARY_NAMES},
    }
    # The library's name of each name's field: two keys of one library name are renamed as one.
    sources: dict[str, str] = {}
    hint = " Give another name in physics.names."
    found: dict[str, str] = {}
    for key, components in keys.items():
        library = symbol(key)
        name = symbol(key, names)
        what = f"{key!r} (named {name!r} by physics.names)" if name != library else repr(key)
        if not NAME.match(name):
            raise DefinitionError(
                f"The key {what} gives the name {name!r}, which an expression cannot read."
            )
        # A keyword parses as no name, so no formula could read the field.
        if name in _RESERVED or keyword.iskeyword(name):
            raise DefinitionError(f"The key {what}: {name!r} is reserved.{hint}")
        offered = (
            {f"{name}{suffix}": f"the {suffix[1]} component of {what}" for suffix, _ in _COMPONENTS}
            if components == 2
            else {name: f"the field {what}"}
        )
        if components == 2 and _DENSITY.match(key) is not None:
            offered[name] = f"the size of {what}"
        for each, owner in offered.items():
            if each in owners:
                remedy = "" if sources.get(each) == library else hint
                raise DefinitionError(
                    f"The name {each!r} is both {owners[each]} and {owner}.{remedy}"
                )
            owners[each] = owner
            sources[each] = library
        found[key] = name
    return found


def _unit_text(unit: str, site: _Site) -> None:
    try:
        quantity(Fraction(1), unit).to_root_units()
    except Exception:  # pint raises several types, and AssertionError among them
        raise site.problem(
            f"{unit!r} is not a unit that the units library knows. Write another unit."
        ) from None


def _reserved(name: str, taken: Mapping[str, str], site: _Site) -> None:
    if not NAME.match(name):
        raise site.problem("A name must be a letter, then letters, digits or underscores.")
    if name in _RESERVED:
        raise site.problem(f"{name!r} is reserved. It cannot name a definition.")
    if name in taken:
        raise site.problem(f"{name!r} is already {taken[name]}. Choose another name.")


def check_written(name: str, variable: Variable) -> None:
    """Check one definition as it is written, with no run: its name, its unit and its grammar.

    Raises
    ------
    DefinitionError
        A name off the rule, reserved or taken by every run (``r``, ``z`` and ``F``), a unit the
        units library does not know, or an expression off the grammar.
    """
    site = _Site(name, {})
    # The names every run takes, whatever its fields.
    _reserved(name, {"r": "the point's r", "z": "the point's z", "F": "the library's F"}, site)
    _unit_text(variable.unit, site)
    if variable.expression is not None:
        parse(variable.expression, site)


def reads(entries: Mapping[str, Variable]) -> dict[str, frozenset[str]]:
    """Return the names among ``entries`` that each entry's expression reads directly.

    A constant, and an expression off the grammar, read none.
    """
    found: dict[str, frozenset[str]] = {}
    for name, variable in entries.items():
        names: frozenset[str] = frozenset()
        if variable.expression is not None:
            with contextlib.suppress(DefinitionError):
                names = parse(variable.expression, _Site(name, {})).names & frozenset(entries)
        found[name] = names
    return found


def check(
    entries: Mapping[str, Variable],
    available: Mapping[str, str],
    numbers: Mapping[str, tuple[float, str]] | None = None,
) -> Definitions:
    """Check definitions once, with no field value, and return them ready to evaluate.

    Parameters
    ----------
    entries
        Each definition by name: a constant with its unit, or an expression with the unit of
        its result.
    available
        Each name whose value varies from point to point, with its unit as pint parses it.
    numbers
        Each name of a number, with its value and unit.

    Raises
    ------
    DefinitionError
        A name off the whitelist, unknown or reserved, a cycle, unlike dimensions, a declared
        unit of another dimension, a base with a unit under an exponent that varies, or what the
        exact walk refuses among constants.
    """
    return _checked(entries, available, numbers or {})


def _checked(
    entries: Mapping[str, Variable],
    available: Mapping[str, str],
    numbers: Mapping[str, tuple[float, str]],
    *,
    hidden: tuple[str, ...] = (),
    unused: tuple[str, ...] = (),
    binding: Mapping[str, tuple[str, int | None]] | None = None,
    sentences: Mapping[str, str] | None = None,
) -> Definitions:
    units: dict[str, str] = {
        **dict(available),
        **{name: unit for name, (_, unit) in numbers.items()},
        **{name: variable.unit for name, variable in entries.items()},
    }
    taken = {
        **{name: "a name of the run's fields" for name in available},
        **{name: "a number of the run" for name in numbers},
    }
    env: dict[str, Value] = {}
    for name, (number, unit) in numbers.items():
        _unit_text(unit, _Site(name, units))
        env[name] = root(Fraction(repr(float(number))), unit)
    factors: dict[str, float] = {}
    for name, unit in available.items():
        _unit_text(unit, _Site(name, units))
        rooted = root(Fraction(1), unit)
        factors[name] = float(rooted.magnitude)
        env[name] = Value(VARIES, rooted.unit)

    expressions: dict[str, Expression | None] = {}
    uses: dict[str, frozenset[str]] = {}
    for name, variable in entries.items():
        site = _Site(name, units)
        _reserved(name, taken, site)
        _unit_text(variable.unit, site)
        if variable.expression is None:
            expressions[name], uses[name] = None, frozenset()
            continue
        parsed = parse(variable.expression, site)
        unknown = sorted(parsed.names - set(units))
        if unknown:
            raise site.problem(site.unknown(unknown[0]))
        expressions[name], uses[name] = parsed, parsed.names

    checked: dict[str, _Entry] = {}
    for name in order(uses, _Cycles()):
        variable = entries[name]
        expression = expressions[name]
        site = _Site(name, units)
        declared = root(Fraction(1), variable.unit).unit
        if expression is None:
            assert variable.value is not None
            value = root(Fraction(repr(variable.value)), variable.unit)
        else:
            value = walk(expression, env, _CHECK, site)
            if value.unit.dimensionality != declared.dimensionality:
                raise site.problem(
                    f"{expression.text!r}{units_read(expression, site)} does not have the "
                    f"dimension of its declared unit {variable.unit!r}. Change the expression "
                    "or the unit."
                )
        exact = None if value.magnitude is VARIES else value.magnitude
        if exact is not None:
            try:
                held = float(in_unit(value, variable.unit))
            except OverflowError:
                held = math.inf
            if not math.isfinite(held):
                raise site.problem("Its value is beyond the range of a float.")
        env[name] = value
        offset = in_unit(Value(Fraction(0), declared), variable.unit)
        scale = in_unit(Value(Fraction(1), declared), variable.unit) - offset
        checked[name] = _Entry(variable, expression, value.unit, exact, float(scale), float(offset))
    return Definitions(
        _entries={name: checked[name] for name in entries},
        _available=factors,
        _numbers={name: Fraction(repr(float(number))) for name, (number, _) in numbers.items()},
        hidden=hidden,
        unused=unused,
        _binding=dict(binding or {}),
        _sentences=dict(sentences or {}),
        _units=units,
    )


def for_fields(
    fields: SolutionFields,
    entries: Mapping[str, Variable] | None = None,
    *,
    valences: Mapping[str, int] | None = None,
    numbers: Mapping[str, float] | None = None,
    variables: Mapping[str, Variable] | None = None,
    names: Mapping[str, str] | None = None,
) -> Definitions:
    """Check definitions over a run's fields, its numbers, its study's variables and the library.

    Each field is read by its symbol, or by the name ``names`` gives that symbol, a vector's
    components by that name with ``_r`` and ``_z``, and the point by ``r`` and ``z`` in nm. A
    study's variable that one of those names, or an entry, hides is listed by
    ``Definitions.hidden``; a key of ``names`` that names no field, by ``Definitions.unused``.

    Parameters
    ----------
    valences
        Each species' charge number by its name, for the space charge.
    numbers
        The run's numbers by their record key.
    names
        The model's name of a field by the library's, ``physics.names``.

    Raises
    ------
    DefinitionError
        What ``field_names`` refuses, a number's key whose symbol is no name or is a field's,
        an entry that takes a name the library or the run holds, or what ``check`` refuses.
    """
    table = dict(names or {})
    keys = {
        key: 2 if len(array.shape) == 2 else 1
        for values in (fields.whole[2], fields.fluid[2])
        for key, array in values.items()
    }
    named = field_names(keys, table, numbers=(numbers or {}).keys())
    available: dict[str, str] = {"r": "nanometer", "z": "nanometer"}
    binding: dict[str, tuple[str, int | None]] = {}
    owners: dict[str, str] = {"r": "the point's r", "z": "the point's z"}
    densities: dict[str, str] = {}
    for key, name in named.items():
        unit = unit_of(key)
        text = unit.pint if unit is not None else DIMENSIONLESS
        if keys[key] == 2:
            for suffix, component in _COMPONENTS:
                owners[f"{name}{suffix}"] = key
                available[f"{name}{suffix}"] = text
                binding[f"{name}{suffix}"] = (key, component)
            match = _DENSITY.match(key)
            if match is not None:
                densities[name] = match["species"]
        else:
            owners[name] = key
            available[name] = text
            binding[name] = (key, None)

    held_numbers: dict[str, tuple[float, str]] = {}
    for key, value in (numbers or {}).items():
        unit = unit_of(key)
        stem = symbol(key)
        if not NAME.match(stem):
            raise DefinitionError(
                f"The key {key!r} gives the name {stem!r}, which an expression cannot read."
            )
        if stem in owners:
            raise DefinitionError(
                f"The keys {owners[stem]!r} and {key!r} both give the name {stem!r}."
            )
        owners[stem] = key
        held_numbers[stem] = (float(value), unit.pint if unit is not None else DIMENSIONLESS)

    library, sentences = _library(available, valences, densities, named)
    user = dict(entries or {})
    for name in user:
        if name in library:
            raise DefinitionError(
                f"The definition {name!r}: {name!r} is the library's. Choose another name."
            )
    offered = {*available, *held_numbers, *library, *user}
    study = dict(variables or {})
    hidden = tuple(name for name in study if name in offered)
    kept = {name: variable for name, variable in study.items() if name not in offered}
    stored = {symbol(key) for key in keys}
    return _checked(
        {**kept, **library, **user},
        available,
        held_numbers,
        hidden=hidden,
        unused=tuple(key for key in table if key not in stored),
        binding=binding,
        sentences=sentences,
    )


def _library(
    available: Mapping[str, str],
    valences: Mapping[str, int] | None,
    densities: Mapping[str, str],
    named: Mapping[str, str],
) -> tuple[dict[str, Variable], dict[str, str]]:
    # Faraday's constant is core/constants.py's, the product of e and N_A (CODATA 2018).
    library: dict[str, Variable] = {"F": Variable(value=FARADAY, unit="C/mol")}
    velocity = next((named[key] for key in named if symbol(key) == _VELOCITY), None)
    if velocity is not None and {f"{velocity}_r", f"{velocity}_z"} <= set(available):
        library["speed"] = Variable(
            expression=f"sqrt({velocity}_r**2 + {velocity}_z**2)", unit="m/s"
        )
    if valences:
        keys = {name: f"c_{name}_mol_m3" for name in valences}
        if all(key in named for key in keys.values()):
            terms = " + ".join(f"({valences[name]})*{named[keys[name]]}" for name in valences)
            library["space_charge"] = Variable(expression=f"F*({terms})", unit="C/m^3")
    sentences = {name: _LIBRARY_SENTENCES[name] for name in library}
    for stem, species in densities.items():
        library[stem] = Variable(expression=f"sqrt({stem}_r**2 + {stem}_z**2)", unit="A/m^2")
        sentence = _DENSITY_SENTENCE.format(species=species)
        sentences.update({stem: sentence, f"{stem}_r": sentence, f"{stem}_z": sentence})
    return library, sentences
