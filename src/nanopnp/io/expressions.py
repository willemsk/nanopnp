"""Expressions of named values with units: the parser, the order of definitions and one walk."""

from __future__ import annotations

import ast
import math
import operator
import re
import tokenize
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from fractions import Fraction
from functools import cache
from tokenize import TokenInfo
from typing import Any, Protocol, TypeAlias

from nanopnp.core.errors import InvalidValueError, NanopnpError

FUNCTIONS: tuple[str, ...] = ("sqrt", "exp", "log", "abs", "min", "max")

MAX_EXPRESSION_LENGTH = 256

NAME = re.compile(r"[A-Za-z][A-Za-z0-9_]*\Z")

DIMENSIONLESS = "dimensionless"

# Above this many bits an exact Fraction is carried as a float, so a nested power cannot grow
# without bound inside 256 characters.
_EXACT_BITS = 2048

_EXACT_POWER = 64

# The most digits a unit's exact factor may take: each name counts for as many as the largest
# prefix has, and a power multiplies them, so a power of 1000 on a name or two stays below it.
_UNIT_DIGITS = 100_000

_NAME_DIGITS = 30

_UNIT_DENOMINATOR = 1000

_UNIT_TOLERANCE = 1e-12

_BINARY: dict[type[ast.operator], str] = {
    ast.Add: "+",
    ast.Sub: "-",
    ast.Mult: "*",
    ast.Div: "/",
    ast.Pow: "**",
}

_UNARY: tuple[type[ast.unaryop], ...] = (ast.UAdd, ast.USub)

_ARITY = {"sqrt": 1, "exp": 1, "log": 1, "abs": 1}

Number = Fraction | float

# pint's quantities, units and registry are not typed to the depth mypy --strict reads.
Quantity: TypeAlias = Any

Unit: TypeAlias = Any

Registry: TypeAlias = Any

# A magnitude is what an `Ops` computes on: an exact number, a NumPy array, or a marker.
Magnitude: TypeAlias = Any


@cache
def registry() -> Registry:
    """Return the units registry, whose magnitudes are exact fractions."""
    # Deferred: importing pint imports NumPy, and a case without variables never needs either.
    import pint

    # Exact fractions: 20 Å is 2 nm, not 1.9999999999999998, so equal cases share one key.
    return pint.UnitRegistry(non_int_type=Fraction)


@dataclass(frozen=True)
class _Extent:
    # How many digits a part of a unit's text can take as an exact fraction, and the number it is.
    digits: float
    number: float | None = None


def _sized(digits: float, number: float | None = None) -> _Extent:
    if not digits <= _UNIT_DIGITS:
        raise InvalidValueError("The powers of the unit are too large.")
    return _Extent(digits, number)


def _token_extent(token: TokenInfo) -> _Extent:
    if token.type != tokenize.NUMBER:
        return _Extent(_NAME_DIGITS)
    mantissa, _, exponent = token.string.lower().partition("e")
    return _sized(len(mantissa) + abs(int(exponent or 0)), float(token.string))


def _power_extent(base: _Extent, power: _Extent) -> _Extent:
    if power.number is None:
        raise InvalidValueError("The power of a unit must be a number.")
    digits = base.digits * max(1.0, abs(power.number))
    if base.number is None:
        return _sized(digits)
    sized = _sized(digits)
    try:
        found = base.number**power.number
    except (OverflowError, ZeroDivisionError):
        return sized
    return _Extent(digits, found if isinstance(found, float) else None)


def _joined_extent(apply: Callable[[float, float], float]) -> Callable[..., _Extent]:
    def joined(left: _Extent, right: _Extent) -> _Extent:
        digits = left.digits + right.digits
        if left.number is None or right.number is None:
            return _sized(digits)
        try:
            return _sized(digits, float(apply(left.number, right.number)))
        except (OverflowError, ZeroDivisionError):
            return _sized(digits)

    return joined


_UNIT_BINARY: dict[str, Callable[..., _Extent]] = {
    "**": _power_extent,
    "*": _joined_extent(operator.mul),
    "": _joined_extent(operator.mul),
    "/": _joined_extent(operator.truediv),
    "+": _joined_extent(operator.add),
    "-": _joined_extent(operator.sub),
    "%": _joined_extent(operator.mod),
    "//": _joined_extent(operator.floordiv),
}

_UNIT_UNARY: dict[str, Callable[[_Extent], _Extent]] = {
    "+": lambda part: part,
    "-": lambda part: _Extent(part.digits, None if part.number is None else -part.number),
}


@cache
def _bounded(unit: str) -> str:
    # The library reads a unit in exact fractions, where a power such as nm**99999999 is an
    # integer of as many digits. Its own tree is measured first, so no text it reads is misread.
    from pint import pint_eval
    from pint.util import string_preprocessor

    text = unit
    for prepare in registry().preprocessors:
        text = prepare(text)
    text = string_preprocessor(text).replace("[", "_").replace("]", "_")
    if text.strip():
        tree = pint_eval.build_eval_tree(pint_eval.tokenizer(text))
        tree.evaluate(_token_extent, _UNIT_BINARY, _UNIT_UNARY)
    return unit


def quantity(number: Magnitude, unit: str | Unit) -> Quantity:
    """Return ``number`` in ``unit``, a registry's unit or the text that writes one.

    Raises
    ------
    InvalidValueError
        If the powers a text writes are too large to compute exactly.
    """
    if isinstance(unit, str):
        _bounded(unit)
    units = registry()
    return units.Quantity(number, units.parse_units(unit) if isinstance(unit, str) else unit)


class Refusals(Protocol):
    """Where the refusals about one text are made."""

    def problem(self, message: str) -> NanopnpError:
        """Return the refusal whose words are ``message``."""
        ...


class Site(Refusals, Protocol):
    """Where the refusals of one expression's walk are made, and what its names are."""

    def unknown(self, name: str) -> str:
        """Return the sentence that ``name`` names nothing, and what is known."""
        ...

    def written(self, name: str) -> str | None:
        """Return the unit a name's value was written in, ``None`` for no such name."""
        ...


class Cycles(Protocol):
    """Where a cycle of definitions is refused."""

    def cycle(self, names: Sequence[str]) -> NanopnpError:
        """Return the refusal of the cycle ``names``, whose first name is its last."""
        ...


@dataclass(frozen=True)
class Expression:
    """A vetted expression: its text, its tree and the names it reads."""

    text: str
    tree: ast.Expression
    names: frozenset[str]


@dataclass(frozen=True)
class Value:
    """A magnitude and its unit, in the registry's root units."""

    magnitude: Magnitude
    unit: Unit


def parse(text: str, site: Refusals) -> Expression:
    """Return the expression ``text`` writes, vetted against the whitelist."""
    if len(text) > MAX_EXPRESSION_LENGTH:
        raise site.problem(
            f"An expression can have at most {MAX_EXPRESSION_LENGTH} characters. "
            f"This one has {len(text)}. Shorten it."
        )
    try:
        tree = ast.parse(text.strip(), mode="eval")
    except (SyntaxError, ValueError, RecursionError, MemoryError):
        raise site.problem(
            f"{text!r} is not an expression. Use only numbers, variable names, "
            f"+ - * / **, parentheses and {', '.join(FUNCTIONS)}."
        ) from None
    for node in ast.walk(tree):
        _admit(node, text, site)
    callees = {id(node.func) for node in ast.walk(tree) if isinstance(node, ast.Call)}
    names = frozenset(
        node.id for node in ast.walk(tree) if isinstance(node, ast.Name) and id(node) not in callees
    )
    return Expression(text, tree, names)


def _admit(node: ast.AST, text: str, site: Refusals) -> None:  # noqa: C901
    def refuse(what: str) -> NanopnpError:
        return site.problem(
            f"{text!r}: {what} is not allowed. An expression holds numbers, variable "
            f"names, + - * / **, parentheses and {', '.join(FUNCTIONS)}."
        )

    if isinstance(node, ast.Expression | ast.Load):
        return
    if isinstance(node, ast.Constant):
        if isinstance(node.value, bool) or not isinstance(node.value, int | float):
            raise refuse(f"the constant {node.value!r}")
        if isinstance(node.value, float) and not math.isfinite(node.value):
            raise refuse("a non-finite number")
        return
    if isinstance(node, ast.Name):
        return
    if isinstance(node, ast.BinOp):
        if type(node.op) not in _BINARY:
            raise refuse(f"the operator {type(node.op).__name__}")
        return
    if isinstance(node, ast.operator):
        return
    if isinstance(node, ast.UnaryOp):
        if not isinstance(node.op, _UNARY):
            raise refuse(f"the operator {type(node.op).__name__}")
        return
    if isinstance(node, ast.unaryop):
        return
    if isinstance(node, ast.Call):
        if not isinstance(node.func, ast.Name) or node.func.id not in FUNCTIONS:
            raise refuse("a call of any other function")
        if node.keywords or any(isinstance(arg, ast.Starred) for arg in node.args):
            raise refuse("a keyword or starred argument")
        return
    raise refuse(f"the {type(node).__name__} form")


def order(uses: Mapping[str, frozenset[str]], site: Cycles) -> list[str]:
    """Return the names of ``uses`` with each after the names it reads among them."""
    ordered: list[str] = []
    state: dict[str, int] = {}

    def visit(name: str, trail: list[str]) -> None:
        if state.get(name) == 2:
            return
        if state.get(name) == 1:
            raise site.cycle([*trail[trail.index(name) :], name])
        state[name] = 1
        for used in sorted(uses[name]):
            if used in uses:
                visit(used, [*trail, name])
        state[name] = 2
        ordered.append(name)

    for name in uses:
        visit(name, [])
    return ordered


def root(number: Number, unit: str) -> Value:
    """Return ``number`` of ``unit`` in root units, exactly where ``number`` is a fraction."""
    converted = quantity(number, unit).to_root_units()
    return Value(converted.magnitude, converted.units)


def in_unit(value: Value, unit: str) -> Number:
    """Return the magnitude of ``value`` in ``unit``, of the same dimension."""
    magnitude = quantity(value.magnitude, value.unit).to(registry().parse_units(unit)).magnitude
    assert isinstance(magnitude, Fraction | float)
    return magnitude


def units_read(expression: Expression, site: Site) -> str:
    """Return ``" (a is in nm, …)"`` for the names the expression reads, or nothing."""
    pairs = [
        f"{name} is in {written}"
        for name in sorted(expression.names)
        if (written := site.written(name)) is not None
    ]
    return f" ({', '.join(pairs)})" if pairs else ""


@dataclass(frozen=True)
class Fault:
    """How one walk refuses: the expression's text and its site."""

    text: str
    site: Site

    def problem(self, reason: str) -> NanopnpError:
        """Return the refusal of the expression for ``reason``."""
        return self.site.problem(f"{self.text!r}: {reason}")


class Ops(Protocol):
    """The arithmetic of a walk's magnitudes; the walk checks the units."""

    def constant(self, number: int | float) -> Magnitude:
        """Return the magnitude of a number the expression writes."""
        ...

    def scalar(self, magnitude: Magnitude) -> Number | None:
        """Return the one number a magnitude holds, ``None`` where it varies."""
        ...

    def carry(self, magnitude: Magnitude, fault: Fault) -> Magnitude:
        """Return a node's magnitude as the next node takes it."""
        ...

    def negative(self, magnitude: Magnitude) -> Magnitude:
        """Return the negated magnitude."""
        ...

    def absolute(self, magnitude: Magnitude) -> Magnitude:
        """Return the magnitude's absolute value."""
        ...

    def add(self, left: Magnitude, right: Magnitude) -> Magnitude:
        """Return the sum."""
        ...

    def subtract(self, left: Magnitude, right: Magnitude) -> Magnitude:
        """Return the difference."""
        ...

    def multiply(self, left: Magnitude, right: Magnitude) -> Magnitude:
        """Return the product."""
        ...

    def divide(self, left: Magnitude, right: Magnitude, fault: Fault) -> Magnitude:
        """Return the quotient."""
        ...

    def power(self, base: Magnitude, exponent: Magnitude, fault: Fault) -> Magnitude:
        """Return ``base`` raised to ``exponent``."""
        ...

    def extreme(self, name: str, items: Sequence[Magnitude]) -> Magnitude:
        """Return the least of ``items`` for ``min``, the greatest for ``max``."""
        ...

    def exp(self, magnitude: Magnitude, fault: Fault) -> Magnitude:
        """Return the exponential."""
        ...

    def log(self, magnitude: Magnitude, fault: Fault) -> Magnitude:
        """Return the natural logarithm."""
        ...


def _bits(number: Number) -> int:
    if isinstance(number, Fraction):
        return number.numerator.bit_length() + number.denominator.bit_length()
    return 0


class ExactOps:
    """Exact fractions where they stay small, floats beyond, and a refusal where no value is."""

    def constant(self, number: int | float) -> Number:
        """Return the number as the fraction its text writes."""
        return Fraction(repr(number))

    def scalar(self, magnitude: Number) -> Number:
        """Return the magnitude itself."""
        return magnitude

    def carry(self, magnitude: Number, fault: Fault) -> Number:
        """Return a large fraction as a float, refusing one no float holds or a non-finite one."""
        if isinstance(magnitude, Fraction) and _bits(magnitude) > _EXACT_BITS:
            try:
                magnitude = float(magnitude)
            except OverflowError:
                raise fault.problem("The result is too large for a float.") from None
        if isinstance(magnitude, float) and not math.isfinite(magnitude):
            raise fault.problem("The result is not a finite number.")
        return magnitude

    def negative(self, magnitude: Number) -> Number:
        """Return the negated magnitude."""
        return -magnitude

    def absolute(self, magnitude: Number) -> Number:
        """Return the magnitude's absolute value."""
        return -magnitude if magnitude < 0 else magnitude

    def add(self, left: Number, right: Number) -> Number:
        """Return the sum."""
        return left + right

    def subtract(self, left: Number, right: Number) -> Number:
        """Return the difference."""
        return left - right

    def multiply(self, left: Number, right: Number) -> Number:
        """Return the product."""
        return left * right

    def divide(self, left: Number, right: Number, fault: Fault) -> Number:
        """Return the quotient, refusing a division by zero."""
        if right == 0:
            raise fault.problem("The expression divides by zero.")
        return left / right

    def power(self, base: Number, exponent: Number, fault: Fault) -> Number:
        """Return the power, exact for a small integral exponent."""
        try:
            if (
                isinstance(exponent, Fraction)
                and exponent.denominator == 1
                and abs(exponent) <= _EXACT_POWER
            ):
                if base == 0 and exponent < 0:
                    raise fault.problem("The expression divides by zero.")
                exact: Number = base ** int(exponent)
                return exact
            raised: float | complex = float(base) ** float(exponent)
        except OverflowError:
            raise fault.problem("The result is too large for a float.") from None
        except ZeroDivisionError:
            raise fault.problem("The expression divides by zero.") from None
        if isinstance(raised, complex):
            raise fault.problem("The expression raises a negative number to a non-integer power.")
        return float(raised)

    def extreme(self, name: str, items: Sequence[Number]) -> Number:
        """Return the least or the greatest item."""
        return min(items) if name == "min" else max(items)

    def exp(self, magnitude: Number, fault: Fault) -> Number:
        """Return the exponential, refusing one beyond a float's range."""
        return self._function("exp", magnitude, fault)

    def log(self, magnitude: Number, fault: Fault) -> Number:
        """Return the natural logarithm, refusing a non-positive argument."""
        return self._function("log", magnitude, fault)

    def _function(self, name: str, magnitude: Number, fault: Fault) -> Number:
        try:
            number = float(magnitude)
        except OverflowError:
            # An exact number beyond the range of a float still has a finite logarithm.
            if name == "exp" or magnitude <= 0:
                raise fault.problem(
                    f"The argument of {name} is beyond the range of a float."
                ) from None
            assert isinstance(magnitude, Fraction)  # a float cannot overflow on conversion
            return math.log(magnitude.numerator) - math.log(magnitude.denominator)
        try:
            return math.exp(number) if name == "exp" else math.log(number)
        except (ValueError, OverflowError):
            raise fault.problem(
                f"The function {name} of {number:g} is not a finite number."
            ) from None


EXACT = ExactOps()


def walk(expression: Expression, env: Mapping[str, Value], ops: Ops, site: Site) -> Value:
    """Return the value of ``expression`` over ``env``, its dimensions checked.

    Raises what ``site`` makes, for a name absent from ``env``, unlike dimensions, a dimensional
    argument where a number belongs, or a value ``ops`` refuses.
    """
    return _Walk(expression, env, ops, site).visit(expression.tree)


def _dimensionless(unit: Unit) -> bool:
    return not unit.dimensionality


def _exponent(number: Number) -> int | Fraction:
    # A unit's exponent is a fraction, as pint parses `mol**(1/3)`: a float exponent near a small
    # fraction is taken as that fraction, so an array's 1/3 and the exact walk's give one unit.
    # Otherwise it is the decimal its shortest text writes, as the exact walk reads a literal.
    if isinstance(number, float):
        near = Fraction(number).limit_denominator(_UNIT_DENOMINATOR)
        close = abs(near - number) <= _UNIT_TOLERANCE * abs(number)
        number = near if close else Fraction(repr(number))
    return int(number) if number.denominator == 1 else number


class _Walk:
    # Walks a vetted tree; nothing is run as code.

    def __init__(
        self, expression: Expression, env: Mapping[str, Value], ops: Ops, site: Site
    ) -> None:
        self.expression = expression
        self.env = env
        self.ops = ops
        self.site = site
        self.fault = Fault(expression.text, site)
        self.plain = registry().dimensionless

    def visit(self, node: ast.AST) -> Value:
        value = self._visit(node)
        return Value(self.ops.carry(value.magnitude, self.fault), value.unit)

    def used(self) -> str:
        return units_read(self.expression, self.site)

    def _visit(self, node: ast.AST) -> Value:
        if isinstance(node, ast.Expression):
            return self._visit(node.body)
        if isinstance(node, ast.Constant):
            assert isinstance(node.value, int | float)
            return Value(self.ops.constant(node.value), self.plain)
        if isinstance(node, ast.Name):
            if node.id not in self.env:
                raise self.fault.problem(self.site.unknown(node.id))
            return self.env[node.id]
        if isinstance(node, ast.UnaryOp):
            operand = self.visit(node.operand)
            if isinstance(node.op, ast.USub):
                return Value(self.ops.negative(operand.magnitude), operand.unit)
            return operand
        if isinstance(node, ast.BinOp):
            try:
                return self._binary(node)
            except ZeroDivisionError:
                # A divisor that is not zero as a fraction can round to zero as a float.
                raise self.fault.problem("The expression divides by zero.") from None
            except OverflowError:
                raise self.fault.problem("The result is too large for a float.") from None
        if isinstance(node, ast.Call):
            return self._call(node)
        raise self.fault.problem(
            "This evaluator does not read this expression."
        )  # pragma: no cover

    def _binary(self, node: ast.BinOp) -> Value:
        left = self.visit(node.left)
        right = self.visit(node.right)
        if isinstance(node.op, ast.Add | ast.Sub):
            if left.unit.dimensionality != right.unit.dimensionality:
                raise self.fault.problem(
                    f"The expression adds or compares values of different dimensions{self.used()}."
                )
            if isinstance(node.op, ast.Add):
                return Value(self.ops.add(left.magnitude, right.magnitude), left.unit)
            return Value(self.ops.subtract(left.magnitude, right.magnitude), left.unit)
        if isinstance(node.op, ast.Mult):
            return Value(self.ops.multiply(left.magnitude, right.magnitude), left.unit * right.unit)
        if isinstance(node.op, ast.Div):
            magnitude = self.ops.divide(left.magnitude, right.magnitude, self.fault)
            return Value(magnitude, left.unit / right.unit)
        return self._power(left, right)

    def _power(self, base: Value, exponent: Value) -> Value:
        if not _dimensionless(exponent.unit):
            raise self.fault.problem(f"The exponent must be dimensionless{self.used()}.")
        magnitude = self.ops.power(base.magnitude, exponent.magnitude, self.fault)
        if _dimensionless(base.unit):
            return Value(magnitude, self.plain)
        number = self.ops.scalar(exponent.magnitude)
        if number is None:
            raise self.fault.problem(
                f"A value with a unit is raised to an exponent that varies{self.used()}. "
                "Make the base dimensionless or the exponent a constant."
            )
        try:
            finite = math.isfinite(number)
        except OverflowError:
            raise self.fault.problem("The exponent is too large for a float.") from None
        if not finite:
            # Only a 0-d array's exponent that overflowed: every value is NaN already.
            return Value(magnitude, base.unit)
        return Value(magnitude, base.unit ** _exponent(number))

    def _call(self, node: ast.Call) -> Value:
        assert isinstance(node.func, ast.Name)
        name = node.func.id
        arguments = [self.visit(argument) for argument in node.args]
        if name in _ARITY and len(arguments) != _ARITY[name]:
            raise self.fault.problem(f"The function {name} takes {_ARITY[name]} argument.")
        if name in ("min", "max"):
            if not arguments:
                raise self.fault.problem(f"The function {name} takes at least one argument.")
            first = arguments[0].unit.dimensionality
            if any(item.unit.dimensionality != first for item in arguments):
                raise self.fault.problem(
                    f"The function {name} compares values of different dimensions{self.used()}."
                )
            magnitudes = [item.magnitude for item in arguments]
            return Value(self.ops.extreme(name, magnitudes), arguments[0].unit)
        argument = arguments[0]
        if name == "abs":
            return Value(self.ops.absolute(argument.magnitude), argument.unit)
        if name == "sqrt":
            return self._power(argument, Value(self.ops.constant(0.5), self.plain))
        if not _dimensionless(argument.unit):
            raise self.fault.problem(f"The argument of {name} must be dimensionless{self.used()}.")
        if name == "exp":
            return Value(self.ops.exp(argument.magnitude, self.fault), self.plain)
        return Value(self.ops.log(argument.magnitude, self.fault), self.plain)
