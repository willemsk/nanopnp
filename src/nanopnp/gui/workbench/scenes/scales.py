"""A map's colour bars, its contour levels and its places, which every map's builder shares."""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

from pydantic import BaseModel, ValidationError

from nanopnp.core.errors import InvalidValueError
from nanopnp.core.quantities import DISPLAY
from nanopnp.core.quantities import quantity as catalogue_quantity
from nanopnp.gui.geometry import lookup_table
from nanopnp.gui.web.analysis import dark_palette
from nanopnp.gui.web.plane import MARGIN
from nanopnp.gui.workbench.interface import Look
from nanopnp.gui.workbench.scenes.models import (
    Bar,
    BarColours,
    Chooser,
    ChooserChoice,
    Hovered,
    Place,
)
from nanopnp.io.case import said
from nanopnp.plot.data import SCALE_KINDS, MapScale, ScaleKind

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

    from nanopnp.gui.geometry import ImageModel
    from nanopnp.post.fields import SolutionFields


CONTOUR_LEVELS = 12
"""How many contour lines a field's map draws, at the middles of as many equal bands of its bar."""

TICK_STEPS = 6
"""The most steps between the numbered ticks of a linear bar."""

LINEAR_ONLY = "No value is above zero: the colours are linear."
"""The note of a map whose bar was asked for a log scale and holds no value above zero."""

_NM = DISPLAY["length"].per_SI


@dataclass(frozen=True)
class Grid:
    """A picture's values on a grid, for the plane's ``image`` layer of the same id.

    Parameters
    ----------
    r_nm, z_nm
        The quads' edges, one more than the values along each axis.
    values
        ``[nz, nr]`` in the bar's unit; NaN drawn clear.
    palette
        The light theme's colour map, and ``dark`` the dark theme's; the light one where absent.
    """

    r_nm: np.ndarray
    z_nm: np.ndarray
    values: np.ndarray
    palette: str = "viridis"
    dark: str | None = None

    def at(self, r_nm: float, z_nm: float) -> float | None:
        """Return the value of the quad that holds ``(r_nm, z_nm)``; None outside or where NaN."""
        import numpy as np

        r_edges = np.asarray(self.r_nm, dtype=np.float64)
        z_edges = np.asarray(self.z_nm, dtype=np.float64)
        if not (r_edges[0] <= r_nm <= r_edges[-1] and z_edges[0] <= z_nm <= z_edges[-1]):
            return None
        # The far edge belongs to the last quad.
        i = min(int(np.searchsorted(r_edges, r_nm, side="right")) - 1, len(r_edges) - 2)
        k = min(int(np.searchsorted(z_edges, z_nm, side="right")) - 1, len(z_edges) - 2)
        value = float(np.asarray(self.values)[k, i])
        return value if math.isfinite(value) else None


def grid_of(image: ImageModel, *, dark: str | None = None) -> Grid:
    """Return a picture's values as the grid its ``image`` layer is drawn from.

    The picture's nodes are its pixels' centres, so each edge lies half a spacing from them, and
    the grid spans the picture's ``extent_nm``. ``dark`` names the dark theme's colour map.
    """
    import numpy as np

    dr, dz = image.spacing_nm
    r_nm = np.asarray(image.x_nm, dtype=np.float64)
    z_nm = np.asarray(image.z_nm, dtype=np.float64)
    return Grid(
        r_nm=np.append(r_nm - 0.5 * dr, r_nm[-1] + 0.5 * dr),
        z_nm=np.append(z_nm - 0.5 * dz, z_nm[-1] + 0.5 * dz),
        values=np.asarray(image.values, dtype=np.float64),
        palette=image.palette,
        dark=dark,
    )


def _checked[T: BaseModel](model: type[T], **values: object) -> T:
    try:
        return model(**values)
    except ValidationError as error:
        first = error.errors()[0]
        where = ".".join(str(part) for part in first["loc"])
        raise InvalidValueError(f"The scene's {where or 'head'}: {said(first)}") from None


def _pairs(points: Any) -> np.ndarray:  # noqa: ANN401 - any array-like of (r, z) pairs
    import numpy as np

    found = np.asarray(points, dtype=np.float64).reshape(-1, 2)
    return np.ascontiguousarray(found, dtype=np.float32)


def chooser(
    ident: str,
    label: str,
    value: str,
    choices: Sequence[tuple[str, str]],
    *,
    write: str,
    context: Mapping[str, Any],
    key: str,
    checked: Sequence[str] | None = None,
) -> dict[str, Any]:
    """Return a chooser a view's strip draws: ``choices`` are ``(value, label)`` pairs.

    A choice made is sent to ``write`` as ``context`` with ``key`` set to its value. With
    ``checked``, the values checked, the chooser is a set of checks, each pressed to toggle it.
    """
    return _checked(
        Chooser,
        id=ident,
        label=label,
        value=value,
        choices=[ChooserChoice(value=v, label=w) for v, w in choices],
        write=write,
        context=dict(context),
        key=key,
        checked=None if checked is None else list(checked),
    ).model_dump(mode="json")


def display_of(quantity: str, look: Look) -> tuple[str, float]:
    """Return the unit a quantity is shown in, "" for none, and the factor from its SI values."""
    return look.display(catalogue_quantity(quantity).unit)


def _number(bar: str, part: str, value: str) -> float:
    words = {"low": "Colours from", "high": "Colours to", "width": "Linear within ±"}[part]
    try:
        number = float(value)
    except ValueError:
        number = math.nan
    if not math.isfinite(number):
        raise InvalidValueError(f"The colour bar {bar}'s {words} is a finite number, not {value}.")
    return number


def colours_of(parameters: Mapping[str, object]) -> dict[str, BarColours]:
    """Return the colours a map's read was asked for, by bar: ``<bar>.palette``, ``.scale``, ...

    ``<bar>.low`` and ``<bar>.high`` are given together or not at all, and ``<bar>.width`` is a
    symmetric log's linear width, each typed in ``<bar>.unit`` and left out where the bar's unit is
    another; an empty parameter is the scene's own. Other parameters are not a bar's and are left
    alone.
    """
    given: dict[str, dict[str, str]] = {}
    for key, value in parameters.items():
        bar, dot, part = str(key).rpartition(".")
        named = dot and bar and part in ("palette", "scale", "low", "high", "width", "unit")
        # An empty unit is a bar's with none: a range typed there says nothing in another unit.
        if named and value is not None and (str(value) != "" or part == "unit"):
            given.setdefault(bar, {})[part] = str(value)
    found: dict[str, BarColours] = {}
    for bar, parts in given.items():
        kind = parts.get("scale")
        if kind is not None and kind not in SCALE_KINDS:
            raise InvalidValueError(
                f"The colour bar {bar}'s scale is linear, log or symlog, not {kind}."
            )
        if ("low" in parts) != ("high" in parts):
            raise InvalidValueError(
                f"The colour bar {bar} takes Colours from and Colours to together: give both."
            )
        numbers = {
            part: _number(bar, part, parts[part])
            for part in ("low", "high", "width")
            if part in parts
        }
        found[bar] = BarColours(
            palette=parts.get("palette"),
            kind=kind,
            low=numbers.get("low"),
            high=numbers.get("high"),
            width=numbers.get("width"),
            unit=parts.get("unit"),
        )
    return found


def hovered(value: float | None, text: str) -> dict[str, Any]:
    """Return a ``values`` read's answer: the value at the point, None for none, and its text."""
    number = None if value is None or not math.isfinite(value) else float(value)
    return _checked(Hovered, value=number, text=text).model_dump(mode="json")


def _bar(  # noqa: PLR0913 - each part of the bar is a keyword of its own
    name: str,
    quantity: str,
    unit: str,
    scale: MapScale,
    *,
    clipped: tuple[bool, bool],
    tables: tuple[np.ndarray, np.ndarray],
    look: Look,
    arrays: dict[str, Any],
    reversed_: bool = False,
    scales: tuple[ScaleKind, ...] = SCALE_KINDS,
    exact: bool = False,
) -> Bar:
    # `exact` ends are those of a range that the user typed, or of a quantity's whole range.
    # A range typed from its greater end runs the colour map from its last colour.
    light, dark = (table[::-1].copy() for table in tables) if reversed_ else tables
    arrays[f"bar.{name}.light"], arrays[f"bar.{name}.dark"] = light, dark
    ticks = [
        {"at": float(scale.coordinate(value)), "text": look.text(value, unit, exact=True)}
        for value in _tick_values(scale)
    ]
    return _checked(
        Bar,
        quantity=quantity,
        unit=unit,
        low=scale.low,
        high=scale.high,
        low_text=look.text(scale.low, unit, exact=exact),
        high_text=look.text(scale.high, unit, exact=exact),
        clipped=any(clipped),
        clipped_ends=clipped,
        scale=scale.kind,
        scales=scales,
        span=scale.span,
        ticks=ticks,
        reversed=reversed_,
        light=f"bar.{name}.light",
        dark=f"bar.{name}.dark",
    )


def _tick_values(scale: MapScale) -> list[float]:
    """Return the values a bar's ticks stand at, ascending: zero among them where it holds zero.

    A log or symmetric log scale's are its own. A linear one's, and a log one's whose ends
    hold no power of ten, are the multiples of 1, 2 or 5 times a power of ten between its ends.
    """
    found = scale.ticks()
    span = scale.high - scale.low
    if found or not (span > 0.0 and math.isfinite(span)):
        return found
    decade = 10.0 ** math.floor(math.log10(span / TICK_STEPS))
    step = next(k * decade for k in (1.0, 2.0, 5.0, 10.0) if k * decade * TICK_STEPS >= span)
    first, last = math.ceil(scale.low / step - 1e-9), math.floor(scale.high / step + 1e-9)
    # Twelve figures drop the rounding of k times the step, 0.30000000000000004 for 0.3.
    return [float(f"{k * step:.12g}") + 0.0 for k in range(first, last + 1)]


def _levels(scale: MapScale, look: Look, unit: str) -> dict[str, object]:
    # A field's contour levels, evenly spaced in the bar's coordinate, and each one's text.
    low, high = scale.span
    levels = [low + (i + 0.5) * (high - low) / CONTOUR_LEVELS for i in range(CONTOUR_LEVELS)]
    return {"levels": levels, "texts": [look.text(scale.value_of(at), unit) for at in levels]}


def _map_places(*runs: SolutionFields, mirrored: bool = False) -> list[Place]:
    """Return a field map's places: the whole region its runs were solved on, and their pore.

    The pore is the box from the axis to the lumen's largest radius and the wall's ends, with a
    margin; none where a run's mesh names no wall. ``mirrored`` takes both halves.
    """

    def place(ident: str, label: str, r: float, low: float, high: float) -> Place:
        return Place(id=ident, label=label, window_nm=(-r if mirrored else 0.0, r, low, high))

    points = [run.whole[0] * _NM for run in runs]
    found = [
        place(
            "whole",
            "Whole region",
            max(float(each[:, 0].max()) for each in points),
            min(float(each[:, 1].min()) for each in points),
            max(float(each[:, 1].max()) for each in points),
        )
    ]
    walls = [run.wall_extent_nm for run in runs if run.wall_extent_nm is not None]
    if len(walls) == len(runs):
        r, z = (max(ends) for ends in zip(*walls, strict=True))
        pad = MARGIN * max(r, 2.0 * z, 1.0)
        found.append(place("pore", "Pore", r + pad, -z - pad, z + pad))
    return found


def _reach_notes(bar: Bar, values: np.ndarray, look: Look, *, named: bool = False) -> list[str]:
    """Return the least and greatest of a map's whole field, where the bar's ends do not say them.

    A map zoomed in shows a part of the field, so the words name the whole.
    """
    import numpy as np

    finite = values[np.isfinite(values)]
    if not finite.size:
        return []
    least, most = (look.text(float(end), bar.unit) for end in (finite.min(), finite.max()))
    if (least, most) == (bar.low_text, bar.high_text):
        return []
    what = f"{bar.quantity}, whole field" if named else "Whole field"
    return [f"{what}: {least} to {most}." if least != most else f"{what}: all {least}."]


def _tables(
    chosen: BarColours, own: tuple[np.ndarray, np.ndarray]
) -> tuple[np.ndarray, np.ndarray]:
    if chosen.palette is None:
        return own
    return lookup_table(chosen.palette), lookup_table(dark_palette(chosen.palette))


def _clipped(described: Mapping[str, Any], scale: MapScale) -> tuple[bool, bool]:
    # The plane's own clipping is at both ends; a log scale's adds its low end.
    own = bool(described.get("clipped", False))
    return own or scale.clipped, own


def _fell_back(colours: Mapping[str, BarColours], bars: Mapping[str, Bar]) -> list[str]:
    # A log scale asked of a bar with no value above zero is drawn linear, and says so.
    asked = [name for name, chosen in colours.items() if chosen.kind == "log"]
    return [LINEAR_ONLY] if any(bars[n].scale == "linear" for n in asked if n in bars) else []


def _edges(cells: np.ndarray) -> np.ndarray:
    """Return each edge of the cells' corner triangles once, as point indices ``[e, 2]``."""
    import numpy as np

    corners = np.asarray(cells, dtype=np.int64)[:, :3]
    edges = np.sort(
        np.concatenate([corners[:, [0, 1]], corners[:, [1, 2]], corners[:, [2, 0]]]), axis=1
    )
    found: np.ndarray = np.unique(edges, axis=0)
    return found
