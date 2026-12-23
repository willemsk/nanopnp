"""The values an axis of a sweep gives by a recipe, in place of a list."""

from __future__ import annotations

import math
from typing import Annotated, Literal, TypeAlias

from pydantic import BaseModel, ConfigDict, Field

__all__ = [
    "FIGURES",
    "Linear",
    "Log",
    "Recipe",
    "Symmetric",
    "rounded",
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
