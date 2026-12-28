"""Where an axis has its ticks: round values, and ends on a division of the step between them."""

from __future__ import annotations

import math
from collections.abc import Callable, Sequence

from explainer_pages import digits

ROUND = (1, 2, 2.5, 5)
"""The round steps of an axis, in each power of ten."""
DIVIDED_PT = 4.5
"""The least room between the ticks of a division of an axis, in points."""


def multiples(low: float, high: float, step: float) -> list[float]:
    """Return the multiples of ``step`` from ``low`` to ``high``."""
    first, last = math.ceil(low / step - 1e-9), math.floor(high / step + 1e-9)
    return [float(f"{at * step:.12g}") + 0.0 for at in range(first, last + 1)]


def is_round(value: float) -> bool:
    """Return whether a value of either sign is zero or a round step times a power of ten."""
    size = float(f"{abs(value):.12g}")
    if size == 0:
        return True
    mantissa = size / 10.0 ** math.floor(math.log10(size))
    return any(math.isclose(mantissa, each, rel_tol=1e-9) for each in ROUND)


def divisions(step: float) -> list[float]:
    """Return the divisions of a step into round parts: quarters before fifths, and halves last."""
    return [step / parts for parts in (4, 5, 2) if is_round(step / parts)]


def steps(span: float) -> list[float]:
    """Return the round steps that an axis over ``span`` may take, the finest first."""
    least = math.floor(math.log10(span)) - 2
    return [each * 10.0 ** (least + power) for power in range(4) for each in ROUND]


def regular(low: float, high: float, fits: Callable[[list[float]], bool]) -> list[float]:
    """Return the round values from ``low`` to ``high`` at the least step that ``fits``."""
    for step in steps(high - low):
        values = multiples(low, high, step)
        if len(values) > 1 and fits(values):
            return values
    return [low, high]


def opened(
    low: float, high: float, length: float, *, apart: float, divided: float
) -> tuple[list[float], list[float], list[float]]:
    """Return the ends of an axis whose range is the figure's to choose, its round values and parts.

    The round values stand at least ``apart`` from each other over ``length``, and the ends at
    those multiples of a round division of their step that leave the least room empty about the
    data, the parts at least ``divided`` from each other. Where the data are one value, the axis is
    1 long. ``opened`` in ``axes.mjs`` places the axes of the pages in the same way.
    """
    high = high if high > low else low + 1.0
    for step in steps(high - low):
        for part in [*divisions(step), step]:
            start = float(f"{math.floor(low / part + 1e-9) * part:.12g}") + 0.0
            end = float(f"{math.ceil(high / part - 1e-9) * part:.12g}") + 0.0
            per = length / (end - start)
            if part * per < divided:
                continue
            values = multiples(start, end, step)
            if len(values) > 1 and step * per >= apart:
                return [start, end], values, multiples(start, end, part)
            break
    return [low, high], [low, high], []


def minor(parts: Sequence[float], ticks: Sequence[float]) -> list[float]:
    """Return the parts of an axis at which no tick stands yet."""
    return [each for each in parts if each not in ticks]


def capped(
    values: Sequence[float], ends: Sequence[float], per_pt: float, size: float, *, across: bool
) -> tuple[list[float], list[str]]:
    """Return the ticks with one at each end, and their labels, empty where an end lacks room."""

    def half(value: float) -> float:
        return 0.3 * size * len(signed([value])[0]) if across else 0.5 * size

    taken = [(value * per_pt, half(value)) for value in values]
    every = sorted({*values, *ends})
    labels = []
    for value in every:
        fits = value in values or all(
            abs(value * per_pt - at) >= half(value) + other + 2 for at, other in taken
        )
        if fits and value not in values:
            taken.append((value * per_pt, half(value)))
        labels.append(signed([value])[0] if fits else "")
    return every, labels


def signed(values: Sequence[float]) -> list[str]:
    """Return the values as an axis writes them, each minus U+2212."""
    return [digits(round(each, 9)).replace("-", "\N{MINUS SIGN}") for each in values]
