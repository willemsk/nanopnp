"""The values an axis of a sweep gives by a recipe or from a CSV, in place of a list."""

from __future__ import annotations

import csv
import hashlib
import io
import math
import re
import warnings
from collections.abc import Sequence
from contextlib import suppress
from pathlib import Path
from typing import Annotated, Literal, TypeAlias, cast

import yaml
from pydantic import BaseModel, ConfigDict, Field

from nanopnp.core.documents import load_yaml
from nanopnp.core.errors import RuledValueError, listed
from nanopnp.core.quantities import unit_of
from nanopnp.io.case import CaseValidationError, FieldValue
from nanopnp.io.case_paths import UnknownCasePathError, field_at

__all__ = [
    "FIGURES",
    "Linear",
    "Log",
    "Range",
    "Recipe",
    "Sample",
    "Symmetric",
    "cell_value",
    "named_unit",
    "points_from_csv",
    "rounded",
    "sampled",
    "steps",
    "typed_value",
    "with_unit",
]

FIGURES = 12
"""How many significant figures a made value keeps.

Unrounded, seven steps from -0.15 to 0.15 hold 0.04999999999999999, which no -0.05 is the exact
opposite of, so the pair gives no rectification.
"""


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)


class Linear(_Strict):
    """Even steps from ``start`` to ``stop``, both ends included."""

    kind: Literal["linear"]
    start: float
    stop: float
    count: int


class Log(_Strict):
    """Steps of a constant ratio from ``start`` to ``stop``, both ends included."""

    kind: Literal["log"]
    start: float
    stop: float
    count: int


class Symmetric(_Strict):
    """``count`` even steps to ``max`` and their exact negatives, with 0 between where ``zero``."""

    kind: Literal["symmetric"]
    max: float
    count: int
    zero: bool = False


Recipe: TypeAlias = Annotated[Linear | Log | Symmetric, Field(discriminator="kind")]


class Range(_Strict):
    """The interval a sample draws one path's values from, even in value or in ratio."""

    min: float
    max: float
    scale: Literal["linear", "log"] = "linear"


class Sample(_Strict):
    """A seeded random sample of ``count`` points over a range per case-file path.

    The k-th range takes the k-th dimension of the sequence, so the ranges' order is part of
    what makes the points.
    """

    method: Literal["latin_hypercube", "sobol"]
    count: int
    seed: int
    ranges: dict[str, Range]

    def summary(self) -> dict[str, object]:
        """Return the record a plan and a dataset carry, from which the points are drawn again."""
        # A list and not a mapping: the canonical JSON sorts a mapping's keys and loses the order.
        return {
            "method": self.method,
            "count": self.count,
            "seed": self.seed,
            "ranges": [{"path": path, **each.model_dump()} for path, each in self.ranges.items()],
        }

    @property
    def balanced(self) -> bool:
        """Whether the count keeps the method's balance, a power of 2 for a Sobol sample."""
        return self.method != "sobol" or self.count & (self.count - 1) == 0


def rounded(value: float, scale: float) -> float:
    """Return ``value`` rounded to ``FIGURES`` significant figures of ``scale``, never -0."""
    if scale == 0.0:
        return 0.0
    return round(value, FIGURES - 1 - math.floor(math.log10(abs(scale)))) + 0.0


def _unmade(why: str) -> RuledValueError:
    return RuledValueError(why, rule=("FR-24",))


def named_unit(path: str) -> str:
    """Return the symbol of the unit a case path names; empty for none, and for a variable."""
    # A variable's unit is the one its case declares, whatever its name ends in.
    unit = None if path.startswith("variables.") else unit_of(path)
    return "" if unit is None else unit.symbol


def with_unit(value: float, unit: str) -> str:
    """Return a number with its unit beside it: a reader may show it in another."""
    return f"{value:g} {unit}".rstrip()


def steps(recipe: Linear | Log | Symmetric, unit: str = "") -> tuple[float, ...]:
    """Return the values a recipe gives, in order; refuse one that gives no axis.

    ``unit`` is the symbol of the values' unit, which a refusal states them with.
    """
    if isinstance(recipe, Symmetric):
        return _symmetric(recipe, unit)
    if recipe.count < 2:
        raise _unmade(f"The count of steps holds both ends. Set count >= 2. It is {recipe.count}.")
    if recipe.start == recipe.stop:
        both = with_unit(recipe.start, unit)
        raise _unmade(f"The start and the stop are both {both}, so nothing varies.")
    last = recipe.count - 1
    if isinstance(recipe, Linear):
        scale = max(abs(recipe.start), abs(recipe.stop))
        width = recipe.stop - recipe.start
        return tuple(
            rounded(recipe.start + width * step / last, scale) for step in range(recipe.count)
        )
    if recipe.start == 0.0 or recipe.stop == 0.0 or (recipe.start < 0.0) != (recipe.stop < 0.0):
        raise _unmade(
            "Logarithmic steps need two ends of one sign, neither 0. The ends are "
            f"{with_unit(recipe.start, unit)} and {with_unit(recipe.stop, unit)}."
        )
    ratio = recipe.stop / recipe.start
    values = (recipe.start * ratio ** (step / last) for step in range(recipe.count))
    return tuple(rounded(value, value) for value in values)


def _symmetric(recipe: Symmetric, unit: str) -> tuple[float, ...]:
    if recipe.max <= 0.0:
        raise _unmade(f"The largest step is {with_unit(recipe.max, unit)}. Set max > 0.")
    if recipe.count < 1:
        raise _unmade(f"The count of steps on each side is {recipe.count}. Set count >= 1.")
    positive = tuple(
        rounded(recipe.max * step / recipe.count, recipe.max) for step in range(1, recipe.count + 1)
    )
    negative = tuple(-value for value in reversed(positive))
    return (*negative, *((0.0,) if recipe.zero else ()), *positive)


def sampled(sample: Sample) -> tuple[dict[str, float], ...]:
    """Return the points of a sample, the same for the same method, count, seed and ranges."""
    from numpy.random import default_rng
    from scipy.stats import qmc

    if sample.count < 1:
        raise _unmade(f"The count of the sample is {sample.count}. Set count >= 1.")
    if sample.seed < 0:
        raise _unmade(f"The seed of the sample is {sample.seed}. Set seed >= 0.")
    if not sample.ranges:
        raise _unmade("The sample gives no range. Give one for each path that it varies.")
    for path, each in sample.ranges.items():
        least, most = (with_unit(end, named_unit(path)) for end in (each.min, each.max))
        if each.min >= each.max:
            raise _unmade(f"The range of {path} is {least} to {most}. Set min < max.")
        if each.scale == "log" and each.min <= 0.0:
            raise _unmade(f"The logarithmic range of {path} starts at {least}. Set min > 0.")
    # By ``rng`` and never the older ``seed``, whose meaning SciPy 1.19 changes.
    rng = default_rng(sample.seed)
    size = len(sample.ranges)
    engine = (
        qmc.Sobol(size, scramble=True, rng=rng)
        if sample.method == "sobol"
        else qmc.LatinHypercube(size, scramble=True, rng=rng)
    )
    with warnings.catch_warnings():
        # The plan says it in its own words, naming the axis.
        warnings.filterwarnings("ignore", message="The balance properties", category=UserWarning)
        units = engine.random(sample.count).tolist()
    return tuple(_placed(row, sample.ranges) for row in units)


def _placed(units: Sequence[float], ranges: dict[str, Range]) -> dict[str, float]:
    return {
        path: _within(unit, each) for unit, (path, each) in zip(units, ranges.items(), strict=True)
    }


def _within(unit: float, each: Range) -> float:
    if each.scale == "log":
        value = each.min * (each.max / each.min) ** unit
        value = rounded(value, value)
    else:
        value = rounded(each.min + unit * (each.max - each.min), max(abs(each.min), abs(each.max)))
    # An end written to more figures than are kept could be rounded past.
    return min(max(value, each.min), each.max)


# A number with an exponent and no point, which YAML 1.1 reads as text.
_EXPONENT = re.compile(r"[+-]?(?:\d+\.?\d*|\.\d+)[eE][+-]?\d+")

# YAML's own words for no value.
_NULLS = frozenset({"null", "Null", "NULL", "~"})


def cell_value(text: str) -> object:
    """Return a typed value as YAML reads it, a number, a word or a list; 1e-3 is a number."""
    try:
        found = load_yaml(text)
    except yaml.YAMLError:
        return text
    if isinstance(found, str) and _EXPONENT.fullmatch(found.strip()):
        return float(found)
    return found


def typed_value(path: str, text: str) -> object:
    """Return a typed value as the field at ``path`` takes it.

    It is read as :func:`cell_value` reads it, unless the field refuses that and takes the text: a
    name such as ``1.10`` or ``on`` stays the name.
    """
    found = cell_value(text)
    if found is None or isinstance(found, str):
        return found
    try:
        field = field_at(path)
        with suppress(CaseValidationError):
            field.validate(cast("FieldValue", found))
            return found
        field.validate(text)
    except (UnknownCasePathError, CaseValidationError):
        return found
    return text


def points_from_csv(path: Path) -> tuple[tuple[dict[str, object], ...], str]:
    """Return the points of a CSV file and the file's sha256.

    The first row names the case-file paths, and each later row is one point. A row whose cells
    are all empty is passed over.

    Raises
    ------
    RuledValueError
        If the file is not there or not a table of points, naming it and the row or the column.
    """
    try:
        # Read once, so the digest is of the bytes the points come from.
        held = path.read_bytes()
        rows = list(csv.reader(io.StringIO(held.decode("utf-8-sig"), newline="")))
    except FileNotFoundError:
        raise _no_points(path, "is not there. Put it back, or name another file") from None
    except OSError as error:
        raise _no_points(path, f"cannot be read: {error.strerror}") from None
    except UnicodeDecodeError:
        raise _no_points(path, "is not UTF-8 text. Save it as a CSV in UTF-8") from None
    except csv.Error as error:
        raise _no_points(path, f"is not a CSV: {error}") from None
    if not rows:
        raise _no_points(path, "is empty. Its first row names the case-file paths")
    paths = [cell.strip() for cell in rows[0]]
    for column, name in enumerate(paths, start=1):
        if not name:
            raise _no_points(path, f"names no case-file path in column {column} of its first row")
    repeated = [name for name in dict.fromkeys(paths) if paths.count(name) > 1]
    if repeated:
        raise _no_points(path, f"names {listed(repeated)} in more than one column")
    points: list[dict[str, object]] = []
    for number, row in enumerate(rows[1:], start=2):
        cells = [cell.strip() for cell in row]
        if not any(cells):
            continue
        if len(cells) != len(paths):
            raise _no_points(
                path, f"has {len(cells)} cells in row {number}, and its first row {len(paths)}"
            )
        if "" in cells:
            raise _no_points(
                path, f"has an empty cell in row {number}, column {paths[cells.index('')]}"
            )
        points.append(_point(path, number, dict(zip(paths, cells, strict=True))))
    if not points:
        raise _no_points(path, "holds no row of values below its first row")
    return tuple(points), hashlib.sha256(held).hexdigest()


def _point(path: Path, number: int, cells: dict[str, str]) -> dict[str, object]:
    point = {name: cell_value(cell) for name, cell in cells.items()}
    for name, value in point.items():
        # YAML reads a spreadsheet's error, such as #N/A, as a comment and so as no value.
        if value is None and cells[name] not in _NULLS:
            raise _no_points(
                path,
                f"holds {cells[name]} in row {number}, column {name}, which gives no value. Write "
                "the value, or null to leave the field unset",
            )
    return point


def _no_points(path: Path, why: str) -> RuledValueError:
    return RuledValueError(f"The CSV of points {path} {why}.", rule=("FR-24",))
