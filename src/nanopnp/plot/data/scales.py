"""The colour scales of a map, their ticks, and the contours of a grid."""

from __future__ import annotations

import dataclasses
import math
from collections.abc import Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING, Literal

from nanopnp.core.errors import InvalidValueError

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

CLIP_PERCENTILE = 90.0
"""The share of a charge's size, in percent, its colour scale opens on: a few atoms near the axis
set the largest value, so a scale to it leaves the bulk of a map at its middle colour."""


@dataclass(frozen=True)
class ColourScale:
    """A charge's colour scale each side of zero: its largest size, and the size it opens on."""

    largest: float
    clip: float

    def reach(self, span: float | None = None) -> float:
        """Return how far the scale runs each side of zero, ``span`` where given.

        The first of ``span``, the clip and the largest size that is above zero; 1 where none
        is, a range a colour map can divide by.
        """
        for value in (span, self.clip, self.largest):
            if value is not None and value > 0.0:
                return value
        return 1.0

    def full(self) -> tuple[float, float]:
        """Return the range symmetric about zero to the largest size; ``(-1, 1)`` where it is 0."""
        if self.largest > 0.0:
            return -self.largest, self.largest
        return -1.0, 1.0


def colour_scale(values: np.ndarray) -> ColourScale:
    """Return the colour scale of a charge's values: the :data:`CLIP_PERCENTILE` of its size.

    The percentile is of the values that are not zero, so the space no charge reaches does not
    pull it down; a charge with none opens on 0.
    """
    import numpy as np

    sizes = np.abs(np.asarray(values, dtype=np.float64))
    sizes = sizes[np.isfinite(sizes)]
    carried = sizes[sizes > 0.0]
    if not carried.size:
        return ColourScale(0.0, 0.0)
    return ColourScale(float(carried.max()), float(np.percentile(carried, CLIP_PERCENTILE)))


MAP_PERCENTILE = 99.0
"""The percentile of a quantity's size a field map's scale across zero opens on: a few nodes beside
a charged atom then do not wash out the rest."""

SCALE_KINDS: tuple[ScaleKind, ...] = ("linear", "log", "symlog")
"""The colour scales a map's bar takes: linear, log, and a symmetric log linear about zero."""

CENTRED_KINDS: tuple[ScaleKind, ...] = ("linear", "symlog")
"""The colour scales a map centred on zero takes: a log scale holds no zero."""

SYMLOG_SHARE = 1e-3
"""A symmetric log's linear width by default, as a share of the larger end's magnitude."""

SCALE_TICKS = 9
"""The most ticks a bar's log or symmetric log scale stands."""

type ScaleKind = Literal["linear", "log", "symlog"]


@dataclass(frozen=True)
class MapScale:
    """A field map's colour scale: its ends, whether it clips the values, and whether it is signed.

    The colours are spread evenly over the scale's coordinate: the value itself on a linear
    scale, log10 of the value, at least the low end, on a log scale, and
    sign(v)·log10(1 + |v|/w) on a symmetric log of linear width ``width``.

    Parameters
    ----------
    signed
        The scale is centred on zero and takes a diverging map.
    """

    low: float
    high: float
    clipped: bool
    signed: bool
    kind: ScaleKind = "linear"
    width: float | None = None

    @property
    def ends(self) -> tuple[float, float]:
        """The scale's ``(low, high)``."""
        return self.low, self.high

    @property
    def span(self) -> tuple[float, float]:
        """The coordinate's ``(low, high)``, the ends a colour table spans."""
        low, high = self.coordinate([self.low, self.high])
        return float(low), float(high)

    def coordinate(self, values: object) -> np.ndarray:
        """Return each value in the scale's coordinate, a NaN kept."""
        import numpy as np

        array = np.asarray(values, dtype=np.float64)
        if self.kind == "log":
            found: np.ndarray = np.log10(np.maximum(array, self.low))
            return found
        if self.kind == "symlog":
            width = self._width()
            with np.errstate(invalid="ignore"):
                found = np.sign(array) * np.log10(1.0 + np.abs(array) / width)
            return found
        return array.copy()

    def values_of(self, coordinates: object) -> np.ndarray:
        """Return the values at points of the scale's coordinate, :meth:`coordinate`'s inverse."""
        import numpy as np

        array = np.asarray(coordinates, dtype=np.float64)
        if self.kind == "log":
            found: np.ndarray = 10.0**array
            return found
        if self.kind == "symlog":
            found = np.sign(array) * self._width() * (10.0 ** np.abs(array) - 1.0)
            return found
        return array.copy()

    def value_of(self, coordinate: float) -> float:
        """Return the value at one point of the scale's coordinate, as :meth:`values_of` does."""
        return float(self.values_of(coordinate))

    def ticks(self) -> list[float]:
        """Return the values the bar's ticks stand at, ascending; none on a linear scale.

        A log scale's stand at each power of ten within the ends, a symmetric log's at 0 and at
        ±w·10^k within them; every other is dropped until at most :data:`SCALE_TICKS` remain.
        """
        if self.kind == "linear":
            return []
        low, high = self.low, self.high
        # A power of ten computed in floating point may land a rounding off an end it equals.
        slack = 1e-12 * max(abs(low), abs(high))
        found: list[float] = []
        if self.kind == "log":
            power = math.ceil(math.log10(low) - 1e-12)
            # 10.0**309 overflows a float.
            while power < 309 and 10.0**power <= high + slack:
                found.append(float(10.0**power))
                power += 1
        else:
            width = self._width()
            found = [0.0] if low <= 0.0 <= high else []
            power = 0
            # 10.0**309 overflows a float.
            while power < 309 and (step := width * 10.0**power) <= max(-low, high) + slack:
                found += [value for value in (-step, step) if low - slack <= value <= high + slack]
                power += 1
            found.sort()
        while len(found) > SCALE_TICKS:
            found = found[::2]
        return found

    def _width(self) -> float:
        return self.width if self.width is not None else 1.0


def _linear_scale(
    values: np.ndarray,
    nodal: tuple[float, float],
    typed: tuple[float, float] | None,
    centred: bool,
) -> MapScale:
    import numpy as np

    if typed is not None:
        return MapScale(typed[0], typed[1], False, typed[0] < 0.0 < typed[1])
    finite = values[np.isfinite(values)]
    if not finite.size:
        return MapScale(-0.5, 0.5, False, True) if centred else MapScale(0.0, 1.0, False, False)
    low, high = float(finite.min()), float(finite.max())
    largest = max(-low, high)
    if centred and largest == 0.0:
        return MapScale(-0.5, 0.5, False, True)
    if centred or (low < 0.0 < high and nodal[0] < 0.0 < nodal[1]):
        top = float(np.percentile(np.abs(finite), MAP_PERCENTILE))
        top = top if top > 0.0 else largest
        return MapScale(-top, top, top < largest, True)
    if high > low:
        return MapScale(low, high, False, False)
    return MapScale(low - 0.5, high + 0.5, False, False)


def map_scale(
    values: np.ndarray,
    nodal: tuple[float, float],
    *,
    typed: tuple[float, float] | None = None,
    kind: ScaleKind = "linear",
    width: float | None = None,
    centred: bool = False,
) -> MapScale:
    """Return a field map's colour scale over ``values``, the field read on the map's grid.

    A typed range is taken as given, signed where it crosses zero. Otherwise the scale is signed
    where the values cross zero and the field's nodal range ``nodal`` does too, and spans the
    :data:`MAP_PERCENTILE` of every finite size, zeros included; a value read between nodes can
    cross zero where the nodes keep one sign. A one-signed scale spans the values, widened by
    0.5 each side where they are one number; no finite value gives ``(0, 1)``.

    Where ``centred``, as for a difference of two runs, a scale with no typed range is signed
    whatever the values' signs, reads no nodal range, and is ``(-0.5, 0.5)`` where no value
    differs from zero. A log scale holds no zero, so a centred one is drawn as a symmetric log.

    A symmetric log takes the linear scale's ends, its linear width ``width`` or by default
    :data:`SYMLOG_SHARE` of the larger end's magnitude. A log scale's low end is the typed one
    where above zero, else the least value above zero, and is clipped where a value lies below
    it; its high end is the typed one, else the largest value, a decade above the low where not
    above it. With no low end above zero the scale stays linear.
    """
    import numpy as np

    if kind not in SCALE_KINDS:
        raise InvalidValueError(f"A colour scale is linear, log or symlog, not {kind}.")
    array = np.asarray(values, dtype=np.float64)
    linear = _linear_scale(array, nodal, typed, centred)
    if kind == "symlog" or (centred and kind == "log"):
        larger = max(abs(linear.low), abs(linear.high))
        if width is None:
            width = SYMLOG_SHARE * larger if larger > 0.0 else 1.0
        if not (math.isfinite(width) and width > 0.0):
            raise InvalidValueError(f"A symmetric log's linear width is above zero, not {width:g}.")
        return dataclasses.replace(linear, kind="symlog", width=width)
    if kind == "linear":
        return linear
    finite = array[np.isfinite(array)]
    above = finite[finite > 0.0]
    if typed is not None and typed[0] > 0.0:
        low = typed[0]
    elif above.size:
        low = float(above.min())
    else:
        return linear
    high = typed[1] if typed is not None else float(above.max()) if above.size else low
    if high <= low:
        high = 10.0 * low
    return MapScale(low, high, bool((finite < low).any()), False, "log")


def grid_contours(
    r_nm: np.ndarray, z_nm: np.ndarray, values: np.ndarray, levels: Sequence[float]
) -> np.ndarray:
    """Return the contour lines of a grid's values as segments ``[n, 2, 2]`` of points ``(r, z)``.

    ``values`` is ``[iz, ir]`` at the cells' centres ``r_nm`` and ``z_nm``, read straight between
    them; a cell with no value ends the lines beside it.
    """
    import numpy as np
    from skimage.measure import find_contours

    array = np.asarray(values, dtype=np.float64)
    found = [np.empty((0, 2, 2))]
    if min(array.shape) < 2:
        return found[0]
    rows, columns = np.arange(len(z_nm)), np.arange(len(r_nm))
    for level in levels:
        for line in find_contours(array, level):  # type: ignore[no-untyped-call]
            at = np.column_stack(
                [np.interp(line[:, 1], columns, r_nm), np.interp(line[:, 0], rows, z_nm)]
            )
            found.append(np.stack([at[:-1], at[1:]], axis=1))
    return np.concatenate(found)
