"""The values an axis of a sweep gives by a recipe, in place of a list."""

from __future__ import annotations

import math
import warnings
from collections.abc import Sequence
from typing import Annotated, Literal, TypeAlias

from pydantic import BaseModel, ConfigDict, Field

__all__ = [
    "FIGURES",
    "Linear",
    "Log",
    "Range",
    "Recipe",
    "Sample",
    "Symmetric",
    "rounded",
    "sampled",
    "steps",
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


def steps(recipe: Linear | Log | Symmetric) -> tuple[float, ...]:
    """Return the values a recipe gives, in order.

    Raises
    ------
    ValueError
        If the recipe gives no steps, in words that follow the name of its axis.
    """
    if isinstance(recipe, Symmetric):
        return _symmetric(recipe)
    if recipe.count < 2:
        raise ValueError(
            f"needs a count of 2 or more, both ends included. Its count is {recipe.count}."
        )
    if recipe.start == recipe.stop:
        raise ValueError(f"starts and stops at {recipe.start:g}, so it varies nothing.")
    last = recipe.count - 1
    if isinstance(recipe, Linear):
        scale = max(abs(recipe.start), abs(recipe.stop))
        width = recipe.stop - recipe.start
        return tuple(
            rounded(recipe.start + width * step / last, scale) for step in range(recipe.count)
        )
    if recipe.start * recipe.stop <= 0.0:
        raise ValueError(
            "needs two ends of one sign, neither 0, for logarithmic steps. Its ends are "
            f"{recipe.start:g} and {recipe.stop:g}."
        )
    ratio = recipe.stop / recipe.start
    values = (recipe.start * ratio ** (step / last) for step in range(recipe.count))
    return tuple(rounded(value, value) for value in values)


def _symmetric(recipe: Symmetric) -> tuple[float, ...]:
    if recipe.max <= 0.0:
        raise ValueError(f"needs a max above 0. Its max is {recipe.max:g}.")
    if recipe.count < 1:
        raise ValueError(f"needs a count of 1 or more on each side. Its count is {recipe.count}.")
    positive = tuple(
        rounded(recipe.max * step / recipe.count, recipe.max) for step in range(1, recipe.count + 1)
    )
    negative = tuple(-value for value in reversed(positive))
    return (*negative, *((0.0,) if recipe.zero else ()), *positive)


def sampled(sample: Sample) -> tuple[dict[str, float], ...]:
    """Return the points of a sample, the same for the same method, count, seed and ranges.

    Raises
    ------
    ValueError
        If the sample gives no points, in words that follow the name of its axis.
    """
    from numpy.random import default_rng
    from scipy.stats import qmc

    if sample.count < 1:
        raise ValueError(f"needs a count of 1 or more. Its count is {sample.count}.")
    if sample.seed < 0:
        raise ValueError(f"needs a seed of 0 or more. Its seed is {sample.seed}.")
    if not sample.ranges:
        raise ValueError("needs a range for one path or more. It gives none.")
    for path, each in sample.ranges.items():
        if each.min >= each.max:
            raise ValueError(
                f"needs min < max for {path}. Its range is {each.min:g} to {each.max:g}."
            )
        if each.scale == "log" and each.min <= 0.0:
            raise ValueError(
                f"needs a min above 0 for the logarithmic range of {path}. It is {each.min:g}."
            )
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
