"""A field's map, two runs' maps mirrored, and their difference, as scenes."""

from __future__ import annotations

import threading
import weakref
from collections.abc import Mapping, Sequence
from typing import TYPE_CHECKING, Any, cast

from nanopnp.gui.geometry import lookup_table
from nanopnp.gui.web.analysis import dark_palette, field_title, map_palette
from nanopnp.gui.workbench.interface import Arrays, Look
from nanopnp.gui.workbench.scenes.models import (
    BarColours,
    Contours,
    GridContours,
    GridLayer,
    LinesLayer,
    MapHead,
    Place,
    SurfaceLayer,
)
from nanopnp.gui.workbench.scenes.scales import (
    _NM,
    _bar,
    _checked,
    _edges,
    _fell_back,
    _levels,
    _map_places,
    _pairs,
    _reach_notes,
    display_of,
)
from nanopnp.plot.data import (
    CENTRED_KINDS,
    MAP_PERCENTILE,
    difference_grid,
    fluid_outline_nm,
    grid_contours,
    in_window,
    map_scale,
    pore_window,
)
from nanopnp.post.fields import field_difference_at, field_values, subdivided

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

    from nanopnp.post.fields import FieldDifference, SolutionFields, Window


AXES = ("r (nm)", "z (nm)")
"""The axes' titles of a map of the (r, z) plane."""

PERCENT = 100.0
"""A fraction in percent."""

RELATIVE_PERCENTILE = 99.0
"""The percentile of a relative difference's sizes its diverging bar spans, untyped."""

RELATIVE_NONE = (
    "The first run's field is zero everywhere here, so there is no relative difference to show."
)
"""The note of a relative difference whose first run's field is zero over the whole map."""


def field(  # noqa: PLR0913 - each part of the map is a keyword of its own
    fields: SolutionFields,
    quantity: str,
    *,
    look: Look,
    window_nm: Window | None = None,
    colours: Mapping[str, BarColours] | None = None,
    marks: str = "",
    values: str = "",
    topics: Sequence[str] = (),
    names: Mapping[str, str] | None = None,
    others: Sequence[SolutionFields] = (),
    together: bool = False,
) -> Arrays:
    """Return the map of one field: its nodal surface and contours, the fluid's outline, the mesh.

    The values are the field's own nodes on the linear triangles of its cells, in the display unit,
    drawn in the bar's coordinate. The bar spans :func:`~nanopnp.plot.data.map_scale` over the
    nodes, or the ends ``colours["field"]`` types, on its scale; its colour map is the one chosen,
    else a signed one's by ``look``'s charge colours, reversed where the range is typed from its
    greater end. The contour levels are evenly spaced in the coordinate.

    Parameters
    ----------
    window_nm
        ``(r_low, r_high, z_low, z_high)`` the map opens on; the pore's close-up by default.
    colours
        The colours chosen for each bar, by its name, :func:`colours_of` a read's parameters.
    values
        The read that gives the value under the pointer, ``<plugin>/<name>``; none where empty.
    marks
        The read that lists the map's marks, ``<plugin>/<name>``; none where empty.
    topics
        The topics whose writes make the view read the scene again.
    names
        The run's ``physics.names``, which title the field; the catalogue's label where it
        names none.
    others
        Other runs' fields the bar spans as well, so that maps drawn beside each other share it.
    together
        The least and greatest value the notes say are those of ``others`` too, drawn on this map.
    """
    import numpy as np

    points_m, cells, values_si = field_values(fields, quantity)
    unit, factor = display_of(quantity, look)
    shown = np.asarray(values_si, dtype=np.float64) * factor
    pooled = np.concatenate(
        [shown, *(np.asarray(field_values(other, quantity)[2]) * factor for other in others)]
    )
    finite = pooled[np.isfinite(pooled)]
    nodal = (float(finite.min()), float(finite.max())) if finite.size else (0.0, 0.0)
    chosen = (colours or {}).get("field", BarColours()).within(unit)
    scale = map_scale(pooled, nodal, typed=chosen.typed, kind=chosen.scale, width=chosen.width)
    light = map_palette(scale.signed, chosen.palette, look.positive)
    name = field_title(quantity, names)
    arrays: dict[str, Any] = {
        "field.points": _pairs(np.asarray(points_m, dtype=np.float64)[:, :2] * _NM),
        "field.triangles": np.ascontiguousarray(subdivided(np.asarray(cells)), dtype=np.uint32),
        "field.values": np.ascontiguousarray(scale.coordinate(shown), dtype=np.float32),
        "outline.points": _pairs(fluid_outline_nm(fields)),
        "mesh.points": _pairs(
            np.asarray(points_m, dtype=np.float64)[_edges(np.asarray(cells)).ravel(), :2] * _NM
        ),
    }
    bar = _bar(
        "field",
        name,
        unit,
        scale,
        # A log scale clips at its low end alone; a linear one's percentile at both.
        clipped=(scale.clipped, scale.clipped and scale.kind != "log"),
        tables=(lookup_table(light), lookup_table(dark_palette(light))),
        look=look,
        arrays=arrays,
        reversed_=chosen.reversed,
        exact=chosen.typed is not None,
    )
    layers: list[Any] = [
        SurfaceLayer(
            id="field",
            title=name,
            points="field.points",
            triangles="field.triangles",
            values="field.values",
            bar="field",
            contours=_checked(Contours, **_levels(scale, look, unit)),
        ),
        LinesLayer(
            id="outline",
            title="Fluid's boundary",
            points="outline.points",
            segments=True,
            role="outline",
        ),
        LinesLayer(
            id="mesh", title="Mesh", shown=False, points="mesh.points", segments=True, role="mesh"
        ),
    ]
    reach = f"±{bar.high_text}" if scale.signed else bar.high_text
    notes = (
        [_range_note(reach, f"{MAP_PERCENTILE:g}th percentile of |values|")]
        if scale.clipped and scale.kind != "log"
        else []
    )
    notes += _reach_notes(bar, pooled if together else shown, look)
    notes += _fell_back(colours or {}, {"field": bar})
    head = _checked(
        MapHead,
        title=name,
        axes=AXES,
        window_nm=window_nm if window_nm is not None else pore_window(fields),
        layers=layers,
        bars={"field": bar},
        marks=marks or None,
        values=values or None,
        topics=list(topics),
        notes=notes,
        places=_map_places(fields, *others),
    )
    return Arrays(head=head.model_dump(mode="json"), arrays=arrays)


def mirrored(  # noqa: PLR0913 - each part of the map is a keyword of its own
    first: SolutionFields,
    second: SolutionFields,
    quantity: str,
    *,
    look: Look,
    colours: Mapping[str, BarColours] | None = None,
    marks: str = "",
    values: str = "",
    topics: Sequence[str] = (),
    names: Mapping[str, str] | None = None,
) -> Arrays:
    """Return two runs' maps of one field as one: the first reflected to negative r.

    Each run draws its own nodal values, the first at ``(-r, z)`` and the second at ``(r, z)``,
    with its outline and mesh, on one bar over both runs' values, as :func:`field` draws one.
    The window is the close-up of both pores, on both sides of the axis.
    """
    import numpy as np

    window = pore_window(first, second)
    left, right = (
        field(
            one,
            quantity,
            look=look,
            window_nm=window,
            colours=colours,
            marks=marks,
            values=values,
            topics=topics,
            names=names,
            others=(other,),
            together=True,
        )
        for one, other in ((first, second), (second, first))
    )
    flip = np.asarray([-1.0, 1.0], dtype=np.float32)
    arrays = dict(right.arrays)
    for key in ("field.points", "outline.points", "mesh.points"):
        arrays[key] = np.ascontiguousarray(
            np.concatenate([left.arrays[key] * flip, right.arrays[key]]), dtype=np.float32
        )
    count = len(left.arrays["field.points"])
    arrays["field.triangles"] = np.ascontiguousarray(
        np.concatenate([left.arrays["field.triangles"], right.arrays["field.triangles"] + count]),
        dtype=np.uint32,
    )
    arrays["field.values"] = np.ascontiguousarray(
        np.concatenate([left.arrays["field.values"], right.arrays["field.values"]]),
        dtype=np.float32,
    )
    head = dict(right.head)
    head["window_nm"] = [-window[1], window[1], window[2], window[3]]
    head["places"] = [
        place.model_dump(mode="json") for place in _map_places(first, second, mirrored=True)
    ]
    return Arrays(head=head, arrays=arrays)


def difference(  # noqa: PLR0913 - each part of the map is a keyword of its own
    first: SolutionFields,
    second: SolutionFields,
    quantity: str,
    *,
    look: Look,
    cells: int,
    colours: Mapping[str, BarColours] | None = None,
    marks: str = "",
    values: str = "",
    topics: Sequence[str] = (),
    names: Mapping[str, str] | None = None,
    relative: bool = False,
    floor: float | None = None,
    contours: bool = True,
) -> Arrays:
    """Return the second run less the first, on the grid of their fluids' overlap, with an outline.

    The values are :func:`~nanopnp.post.fields.field_difference_at`'s at the centres of the cells
    that :func:`~nanopnp.plot.data.difference_grid` gives, ``cells`` of them over the close-up of
    both pores and larger ones beyond it, in the display unit; the head's window is the close-up.
    The bar is centred on zero whatever the values' signs and reaches the 99th percentile of the
    sizes in the close-up's cells, which are of one size, unless a range is typed; it is marked
    at each end that a cell of the whole box lies past, and the first run's fluid is outlined.
    It is linear or a symmetric log: a log scale holds no zero, so one asked for is the latter.
    The lines of ``contours`` stand at levels evenly spaced in the bar's coordinate, as a field's.

    Where ``relative``, the values are the difference over the first's magnitude, never under
    ``floor`` (SI; None takes the library's share of the largest), in percent.
    """
    import numpy as np

    window = pore_window(first, second)
    grid = difference_grid(first, second, cells)
    found, box = grid.sample(first, second, quantity), grid.box_nm
    unit, factor = display_of(quantity, look)
    chosen = (colours or {}).get("field", BarColours()).within("%" if relative else unit)
    notes: list[str] = []
    if relative:
        fraction, used = found.relative(floor)
        _largest_of(first, second, quantity, cells, found)
        shown = np.asarray(fraction, dtype=np.float64) * PERCENT
        near = in_window(shown, found.r_nm, found.z_nm, window)
        finite = near[np.isfinite(near)]
        reach = float(np.percentile(np.abs(finite), RELATIVE_PERCENTILE)) if finite.size else 0.0
        typed = chosen.typed or ((-reach, reach) if reach > 0.0 else None)
        name = f"{field_title(quantity, names)}, second less first over first"
        floor_text = look.text(used * factor, unit, exact=floor is not None)
        unit = "%"
        notes.append(
            RELATIVE_NONE
            if not np.isfinite(shown).any()
            else f"The difference is divided by the first run's |value|, or by {floor_text} where "
            "that is smaller."
        )
        percentile = RELATIVE_PERCENTILE
    else:
        shown = np.asarray(found.difference, dtype=np.float64) * factor
        near = in_window(shown, found.r_nm, found.z_nm, window)
        typed = chosen.typed
        name = f"{field_title(quantity, names)}, second less first"
        percentile = MAP_PERCENTILE
    # Centred on zero whatever the values' signs (RUL-8.16-16; WB-53), so no nodal range is read.
    scale = map_scale(
        near, (0.0, 0.0), typed=typed, kind=chosen.scale, width=chosen.width, centred=True
    )
    light = map_palette(scale.signed, chosen.palette, look.positive)
    arrays: dict[str, Any] = {
        "field.r": np.asarray(grid.r_edges_nm, dtype=np.float32),
        "field.z": np.asarray(grid.z_edges_nm, dtype=np.float32),
        "field.values": np.ascontiguousarray(scale.coordinate(shown), dtype=np.float32),
        "outline.points": _pairs(fluid_outline_nm(first)),
    }
    bar = _bar(
        "field",
        name,
        unit,
        scale,
        clipped=(bool((shown < scale.low).any()), bool((shown > scale.high).any())),
        tables=(lookup_table(light), lookup_table(dark_palette(light))),
        look=look,
        arrays=arrays,
        reversed_=chosen.reversed,
        exact=chosen.typed is not None,
        scales=CENTRED_KINDS,
    )
    if chosen.typed is None and bar.clipped:
        notes.append(_range_note(f"±{bar.high_text}", _reach_words(near, percentile)))
    lines = None
    if contours:
        levels = _levels(scale, look, unit)
        # Traced over the values the page draws, so that a line stands where its colours change.
        segments = grid_contours(
            found.r_nm, found.z_nm, scale.coordinate(shown), cast("list[float]", levels["levels"])
        )
        arrays["contours.points"] = _pairs(segments)
        lines = _checked(GridContours, **levels, lines="contours.points")
    layers: list[Any] = [
        GridLayer(
            id="field",
            title=name,
            r="field.r",
            z="field.z",
            values="field.values",
            bar="field",
            contours=lines,
        ),
        LinesLayer(
            id="outline",
            title="Fluid's boundary",
            points="outline.points",
            segments=True,
            role="outline",
        ),
    ]
    head = _checked(
        MapHead,
        title=name,
        axes=AXES,
        window_nm=window,
        layers=layers,
        bars={"field": bar},
        marks=marks or None,
        values=values or None,
        topics=list(topics),
        notes=[
            *notes,
            *_reach_notes(bar, shown, look),
        ],
        places=[
            # The whole of the map is the box it samples, not either run's whole region.
            Place(id="whole", label="Whole map", window_nm=(box[0], box[1], box[2], box[3])),
            *(each for each in _map_places(first, second) if each.id != "whole"),
        ],
    )
    return Arrays(head=head.model_dump(mode="json"), arrays=arrays)


_KEPT_LARGEST = 8
_LARGEST: list[
    tuple[
        weakref.ReferenceType[SolutionFields],
        weakref.ReferenceType[SolutionFields],
        str,
        int,
        float,
    ]
] = []
_LARGEST_LOCK = threading.Lock()


def _range_note(reach: str, of: str) -> str:
    return f"Colour range: {reach} ({of}). Values outside it take the end colour."


def _reach_words(near: np.ndarray, percentile: float) -> str:
    # What a difference's colours end at, as map_scale falls back where the percentile is zero.
    import numpy as np

    sizes = np.abs(near[np.isfinite(near)])
    if sizes.size and float(np.percentile(sizes, percentile)) > 0.0:
        return f"{percentile:g}th percentile of |values| near the pore"
    if sizes.size and float(sizes.max()) > 0.0:
        return "largest |value| near the pore"
    return "no value near the pore differs from zero"


def _largest_of(
    first: SolutionFields,
    second: SolutionFields,
    quantity: str,
    cells: int,
    sampled: FieldDifference | None = None,
) -> float:
    # The largest |first| on the grid a difference draws, kept while the runs' fields are: the
    # value under the pointer needs it at each point, and the grid takes a second or two to read.
    with _LARGEST_LOCK:
        _LARGEST[:] = [e for e in _LARGEST if e[0]() is not None and e[1]() is not None]
        for one, other, named, count, largest in _LARGEST:
            if one() is first and other() is second and (named, count) == (quantity, cells):
                return largest
    if sampled is None:
        sampled = difference_grid(first, second, cells).sample(first, second, quantity)
    found = sampled.largest()
    with _LARGEST_LOCK:
        _LARGEST.append((weakref.ref(first), weakref.ref(second), quantity, cells, found))
        del _LARGEST[:-_KEPT_LARGEST]
    return found


def difference_at(  # noqa: PLR0913 - each part of the map is a keyword of its own
    first: SolutionFields,
    second: SolutionFields,
    quantity: str,
    r_nm: np.ndarray,
    z_nm: np.ndarray,
    *,
    look: Look,
    cells: int,
    relative: bool = False,
    floor: float | None = None,
) -> tuple[np.ndarray, str]:
    """Return what :func:`difference` draws at the points ``(r_nm, z_nm)``, and its unit.

    The values are in the display unit, in percent where ``relative``, and NaN outside either
    run's fluid; beyond the map's grid, where it draws nothing, they are the runs' own
    difference. A relative difference's untyped floor is the map's, read on its grid.
    """
    import numpy as np

    at = field_difference_at(first, second, quantity, r_nm, z_nm)
    if relative:
        largest = _largest_of(first, second, quantity, cells)
        return at.relative(floor, largest=largest)[0] * PERCENT, "%"
    unit, factor = display_of(quantity, look)
    return np.asarray(at.difference, dtype=np.float64) * factor, unit
