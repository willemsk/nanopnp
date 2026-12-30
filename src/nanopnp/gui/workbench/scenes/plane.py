"""A model's picture on the (r, z) plane as a map's scene, and the marks laid over a map."""

from __future__ import annotations

import math
import numbers
from collections.abc import Iterable, Mapping, Sequence
from typing import TYPE_CHECKING, Any

from nanopnp.core.errors import InvalidValueError
from nanopnp.gui.geometry import lookup_table
from nanopnp.gui.workbench.forms import Action
from nanopnp.gui.workbench.interface import Arrays, Look
from nanopnp.gui.workbench.scenes.models import (
    Bar,
    BarColours,
    CellsLayer,
    GridLayer,
    Label,
    LabelsLayer,
    LinesLayer,
    MapHead,
    Marks,
    PointsLayer,
    RegionsLayer,
)
from nanopnp.gui.workbench.scenes.scales import (
    Grid,
    _bar,
    _checked,
    _clipped,
    _fell_back,
    _pairs,
    _reach_notes,
    _tables,
)
from nanopnp.plot.data import MapScale, map_scale

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

    from nanopnp.gui.web.plane import Plane


WHOLE = (0.0, 1.0)
"""The range of a quality or a fraction, whose ends no field gives."""


def _stops_table(stops: Sequence[str]) -> np.ndarray:
    """Return a colour table of 256 entries through a colour map's stops, each ``#rrggbb``."""
    import numpy as np

    anchors = np.asarray(
        [[int(stop[k : k + 2], 16) for k in (1, 3, 5)] for stop in stops], dtype=np.float64
    )
    positions = np.linspace(0.0, 1.0, len(anchors))
    samples = np.linspace(0.0, 1.0, 256)
    table = np.empty((256, 4), dtype=np.uint8)
    for channel in range(3):
        table[:, channel] = np.round(np.interp(samples, positions, anchors[:, channel]))
    table[:, 3] = 255
    return table


def _closed(points: Sequence[float]) -> list[float]:
    flat = list(points)
    if len(flat) >= 4 and flat[:2] != flat[-2:]:
        flat += flat[:2]
    return flat


def _area(rings: Sequence[Sequence[float]]) -> tuple[np.ndarray, np.ndarray]:
    """Return the triangles of the area rings bound, even-odd: their corners and their indices."""
    import numpy as np
    import shapely

    shapes = [shapely.make_valid(shapely.Polygon(_pairs(ring))) for ring in rings if len(ring) >= 6]
    area = shapely.GeometryCollection()
    for shape in shapes:
        area = area.symmetric_difference(shape)
    found = shapely.constrained_delaunay_triangles(area)
    triangles = list(getattr(found, "geoms", []))
    # Each triangle's ring closes on its first corner, which the drawing does not repeat.
    corners = shapely.get_coordinates(np.asarray(triangles, dtype=object)).reshape(-1, 4, 2)
    return _pairs(corners[:, :3]), np.arange(3 * len(triangles), dtype=np.uint32).reshape(-1, 3)


def _plane_scale(layer: Mapping[str, Any], values: np.ndarray, chosen: BarColours) -> MapScale:
    # The layer's own range is the scale's ends where the user typed none, as a linear one draws.
    low, high = (float(end) for end in layer["scale"])
    return map_scale(
        values,
        (low, high),
        typed=chosen.typed or (low, high),
        kind=chosen.scale,
        width=chosen.width,
    )


def _names(
    identifier: str, names: Iterable[Mapping[str, Any]], arrays: dict[str, Any]
) -> list[Label]:
    labels = []
    for k, name in enumerate(names):
        outline = None
        if name.get("outline_nm"):
            outline = f"{identifier}.{k}.outline"
            arrays[outline] = _pairs(name["outline_nm"])
        at = (float(name["at_nm"][0]), float(name["at_nm"][1]))
        labels.append(Label(text=str(name["text"]), at_nm=at, outline=outline))
    return labels


def _plane_layer(
    layer: Mapping[str, Any],
    *,
    look: Look,
    grids: Mapping[str, Grid],
    colours: Mapping[str, BarColours],
    arrays: dict[str, Any],
    bars: dict[str, Bar],
    reaches: dict[str, np.ndarray],
) -> Any:  # noqa: ANN401 - one of the layers' models
    import numpy as np

    kind, identifier = layer["kind"], str(layer["id"])
    common: dict[str, Any] = {
        "id": identifier,
        "title": str(layer.get("title") or identifier),
        "shown": not layer.get("hidden", False),
    }
    named = f"{identifier}.points"
    if kind in ("line", "polygon"):
        points = layer["points_nm"]
        arrays[named] = _pairs(_closed(points) if kind == "polygon" else points)
        return LinesLayer(
            **common,
            points=named,
            segments=bool(layer.get("segments")),
            role=layer["role"],
            colour=layer.get("colour"),
            keyed=bool(layer.get("title")),
            pick=layer.get("pick"),
            label=layer.get("label"),
            cased=bool(layer.get("cased")),
        )
    if kind == "domain":
        rings = []
        for k, ring in enumerate(layer["rings"]):
            arrays[f"{identifier}.ring.{k}"] = _pairs(ring)
            rings.append(f"{identifier}.ring.{k}")
        filled: dict[str, Any] = {}
        if layer.get("filled") and layer.get("fill"):
            arrays[named], arrays[f"{identifier}.triangles"] = _area(layer["rings"])
            filled = {
                "fill": layer["fill"],
                "also": list(layer.get("also", [])),
                "points": named,
                "triangles": f"{identifier}.triangles",
            }
        return RegionsLayer(
            **common,
            rings=rings,
            role="picked" if layer.get("picked") else layer["role"],
            pick=layer.get("pick", layer.get("domain")),
            **filled,
        )
    if kind == "points":
        arrays[named] = _pairs(layer["points_nm"])
        return PointsLayer(
            **common,
            points=named,
            role=str(layer.get("role", "points")),
            colours=layer.get("colours"),
        )
    if kind == "label":
        text = f"{layer['name']}: {look.text(layer['value'], layer['unit'], exact=True)}"
        anchor = layer["anchor_nm"]
        return LabelsLayer(
            **common, labels=[Label(text=text, at_nm=(float(anchor[0]), float(anchor[1])))]
        )
    if kind == "names":
        return LabelsLayer(**common, labels=_names(identifier, layer["names"], arrays))
    if kind == "mesh":
        arrays[named] = _pairs(layer["vertices_nm"])
        arrays[f"{identifier}.triangles"] = np.asarray(layer["triangles"], dtype=np.uint32).reshape(
            -1, 3
        )
        arrays[f"{identifier}.values"] = np.asarray(layer["values"], dtype=np.float32)
        focus = outlined = None
        if layer.get("focus") is not None:
            material = np.asarray(layer["material"], dtype=np.int64)
            arrays[f"{identifier}.focus"] = np.flatnonzero(material == int(layer["focus"])).astype(
                np.uint32
            )
            focus = f"{identifier}.focus"
        if len(layer.get("outlined", [])):
            arrays[f"{identifier}.outlined"] = np.asarray(layer["outlined"], dtype=np.uint32)
            outlined = f"{identifier}.outlined"
        if layer.get("categorical"):
            return CellsLayer(
                **common,
                points=named,
                triangles=f"{identifier}.triangles",
                values=f"{identifier}.values",
                palette=list(layer["palette"]),
                legend=list(layer.get("legend", [])),
                focus=focus,
                outlined=outlined,
                edges=bool(layer.get("edges", True)),
            )
        described = layer.get("bar", {})
        chosen = colours.get(identifier, BarColours()).within(str(described.get("unit", "")))
        raw = np.asarray(layer["values"], dtype=np.float64)
        reaches[identifier] = raw
        scale = _plane_scale(layer, raw, chosen)
        arrays[f"{identifier}.values"] = np.asarray(scale.coordinate(raw), dtype=np.float32)
        dark = layer.get("dark", {}).get("palette", layer["palette"])
        bars[identifier] = _bar(
            identifier,
            str(described.get("quantity", layer.get("colour", identifier))),
            str(described.get("unit", "")),
            scale,
            clipped=_clipped(described, scale),
            tables=_tables(chosen, (_stops_table(layer["palette"]), _stops_table(dark))),
            look=look,
            arrays=arrays,
            reversed_=chosen.reversed,
            exact=chosen.typed is not None or tuple(layer["scale"]) == WHOLE,
        )
        return CellsLayer(
            **common,
            points=named,
            triangles=f"{identifier}.triangles",
            values=f"{identifier}.values",
            bar=identifier,
            focus=focus,
            outlined=outlined,
            edges=bool(layer.get("edges", True)),
        )
    if kind == "image":
        grid = grids.get(identifier)
        if grid is None:
            raise InvalidValueError(
                f"The plane's picture {identifier} is drawn from its values: give its grid."
            )
        described = layer.get("bar", {})
        chosen = colours.get(identifier, BarColours()).within(str(described.get("unit", "")))
        raw = np.asarray(grid.values, dtype=np.float64)
        reaches[identifier] = raw
        scale = _plane_scale(layer, raw, chosen)
        arrays[f"{identifier}.r"] = np.asarray(grid.r_nm, dtype=np.float32)
        arrays[f"{identifier}.z"] = np.asarray(grid.z_nm, dtype=np.float32)
        arrays[f"{identifier}.values"] = np.ascontiguousarray(
            scale.coordinate(raw), dtype=np.float32
        )
        own = (lookup_table(grid.palette), lookup_table(grid.dark or grid.palette))
        bars[identifier] = _bar(
            identifier,
            str(described.get("quantity", common["title"])),
            str(described.get("unit", "")),
            scale,
            clipped=_clipped(described, scale),
            tables=_tables(chosen, own),
            look=look,
            arrays=arrays,
            reversed_=chosen.reversed,
            exact=chosen.typed is not None,
        )
        return GridLayer(
            **common,
            r=f"{identifier}.r",
            z=f"{identifier}.z",
            values=f"{identifier}.values",
            bar=identifier,
        )
    raise InvalidValueError(f"The plane's layer {identifier} is of a kind no map draws: {kind}.")


def from_plane(  # noqa: PLR0913 - each part of the map is a keyword of its own
    plane: Plane,
    *,
    look: Look,
    grids: Mapping[str, Grid] | None = None,
    title: str = "",
    colours: Mapping[str, BarColours] | None = None,
    marks: str = "",
    values: str = "",
    topics: Sequence[str] = (),
    places: Iterable[Mapping[str, object]] = (),
    choosers: Iterable[Mapping[str, object]] = (),
    leads_to: Action | None = None,
) -> Arrays:
    """Return a drawing of the (r, z) view as a map's scene, each of its layers as a map draws it.

    A line and a polygon are lines, a titled one named in the key; a domain a region, filled where
    the view fills it and drawn as picked where it is; a mesh cells, by its palette as a category
    or else by a bar through its stops, with its picked material and its quality band; points as
    theirs; a label and names as labels. A picture is the grid of its id in ``grids``, drawn from
    its values, and is refused where none is given. A bar's colours are those ``colours`` gives
    for the layer's id, its values drawn in the bar's coordinate; ``values`` names the read that
    gives the value under the pointer. Each place is ``{id, label, window_nm}`` (`Place`), and
    each chooser one :func:`chooser` gives, drawn on the map's strip. ``leads_to`` is the button
    drawn under the first note, for a stage not built yet.
    """
    arrays: dict[str, Any] = {}
    bars: dict[str, Bar] = {}
    chosen = colours or {}
    reaches: dict[str, np.ndarray] = {}
    layers = [
        _plane_layer(
            layer,
            look=look,
            grids=grids or {},
            colours=chosen,
            arrays=arrays,
            bars=bars,
            reaches=reaches,
        )
        for layer in plane.layers
    ]
    said = [
        note
        for name, bar in bars.items()
        for note in _reach_notes(bar, reaches[name], look, named=len(bars) > 1)
    ]
    head = _checked(
        MapHead,
        title=title,
        axes=plane.axes,
        window_nm=plane.extent_nm,
        layers=layers,
        bars=bars,
        marks=marks or None,
        values=values or None,
        topics=list(topics),
        notes=[*plane.notes, *said, *_fell_back(chosen, bars)],
        places=list(places),
        choosers=list(choosers),
        next=leads_to,
    )
    return Arrays(head=head.model_dump(mode="json"), arrays=arrays)


def marks(  # noqa: PLR0913 - each mark kind is a keyword of its own
    *,
    probes: Iterable[Mapping[str, object]] = (),
    cuts: Iterable[Mapping[str, object]] = (),
    vertices: Sequence[tuple[float, float]] | None = None,
    closed: bool = True,
    outline: str | None = None,
    chosen: int | None = None,
    selected: Sequence[int] = (),
    handles: Iterable[Mapping[str, object]] = (),
    tools: Iterable[Mapping[str, object]] = (),
    writes: Mapping[str, str],
    topics: Sequence[str] = (),
    context: Mapping[str, str] | None = None,
) -> dict[str, Any]:
    """Return a map's marks as the page reads them, each value and text the caller's.

    Each probe is ``{r_nm, z_nm, value, text}``, its value None outside the field; each cut
    ``{id, axis, at_nm, text, mirrored}`` (`CutMark`). ``vertices`` are an outline's in their
    order, ``closed`` where the last joins the first, ``outline`` the scene's layer that draws
    them, and ``chosen`` the vertex the server holds chosen and ``selected`` those it holds
    selected (`Vertices`).
    Each handle is ``{id, label, axis, at_nm, span_nm, text}`` (`HandleMark`), and each tool
    ``{id, label, icon, held, clipboard}`` (`MarkTool`).
    ``topics`` are those whose writes make the map read its marks again, and ``context`` the
    values the map sends back with each write.
    """

    def _probe(probe: Mapping[str, object]) -> dict[str, object]:
        value = probe.get("value")
        number = math.nan
        if not isinstance(value, bool) and isinstance(value, numbers.Real):
            number = float(value)
        return {**probe, "value": number if math.isfinite(number) else None}

    found = _checked(
        Marks,
        probes=[_probe(probe) for probe in probes],
        cuts=list(cuts),
        vertices=None
        if vertices is None
        else {
            "points": [tuple(p) for p in vertices],
            "closed": closed,
            "layer": outline,
            "chosen": chosen,
            "selected": list(selected),
        },
        handles=list(handles),
        tools=list(tools),
        writes=dict(writes),
        topics=list(topics),
        context=dict(context or {}),
    )
    return found.model_dump(mode="json")
