"""The canvas-neutral drawing of a view, and the pieces every view draws with."""

from __future__ import annotations

import math
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, Literal

from nanopnp.core.errors import ComputedValueError
from nanopnp.density.map import PAYLOAD_NAME as DENSITY_PAYLOAD
from nanopnp.density.map import DensityMap
from nanopnp.gui.geometry import ImageModel, density_section, lookup_table, reduced_image
from nanopnp.gui.web.continuum import ContinuumModel
from nanopnp.io.case import Membrane, Reservoir
from nanopnp.plot.data import reduced_map

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

    from nanopnp.io.artefact import Artefact


Frame = Literal["structure", "model"]

IMAGE_BARS: dict[str, tuple[str, str]] = {
    "density": ("Density, fraction of space filled", ""),
    "mean": ("Mean density, fraction of space filled", ""),
    "cn_variance": ("Cn variance, fraction squared", ""),
    "raw_variance": ("Raw variance, fraction squared", ""),
}
"""Each picture's quantity and unit, which its colour bar names. A fraction is said in words in
the bar's title, and its ends give their numbers alone: beside the bar they would not fit."""

QUALITY_STOPS = 12
"""How many colours of the sequential palette a quality colouring sends."""

ROUND_NM = 5
"""Decimal places of nm a coordinate is sent with: 10 fm, far below any element."""

MARGIN = 0.08
"""The share of the drawing's span the first view leaves around it."""

FRAMED = frozenset({"contour", "pore", "exclusion", "probe", "lumen"})
"""The outlines the first view frames, with the pictures: the pore, not the membrane."""

SERIES: tuple[str, ...] = (
    "#2a78d6",
    "#d95926",
    "#199e70",
    "#c98500",
    "#d55181",
    "#008300",
    "#9085e9",
    "#e34948",
)
"""A plot's line colours in their fixed order, each at 3:1 or more on either theme's canvas."""

FAILED_COLOUR = SERIES[7]
"""The colour of a place where a check failed, marked on the map."""


@dataclass(frozen=True)
class Plane:
    """One drawing of the (r, z) view.

    Parameters
    ----------
    frame
        ``structure``, stage 1's frame, where stages 2 to 4 draw; ``model``, the membrane at
        z = 0, where the region and the mesh draw. The view keeps its pan and zoom while the
        frame stays the same.
    extent_nm
        ``(r_low, r_high, z_low, z_high)`` the view opens on: the pore, not the reservoir.
    notes
        What is not drawn, and why, said beside the drawing.
    point_pick
        Whether a click asks about the point itself, as the charge map's residues, in place of
        picking a vertex, an element or a domain.
    """

    frame: Frame
    axes: tuple[str, str]
    extent_nm: tuple[float, float, float, float]
    layers: tuple[dict[str, Any], ...]
    notes: tuple[str, ...] = ()
    point_pick: bool = False

    def json(self) -> dict[str, Any]:
        """Return the drawing as the canvas reads it."""
        return {
            "frame": self.frame,
            "axes": list(self.axes),
            "extent_nm": list(self.extent_nm),
            # Whether the extent frames something drawn, not the empty view's stand-in.
            "framed": _bounds(self.layers) is not None,
            "layers": list(self.layers),
            "notes": list(self.notes),
            **({"point_pick": True} if self.point_pick else {}),
        }


@dataclass(frozen=True)
class Failed:
    """A place where a check failed, marked on the map with the title the workbench gives it."""

    title: str
    r_nm: float
    z_nm: float


def _failed_layers(failed: Sequence[Failed]) -> list[dict[str, Any]]:
    if not failed:
        return []
    return [
        {
            "id": "failed",
            "kind": "points",
            "role": "worst",
            "points_nm": _flat((each.r_nm, each.z_nm) for each in failed),
            "colours": [FAILED_COLOUR] * len(failed),
            "title": "Places of the failed checks",
        },
        {
            "id": "failed-names",
            "kind": "names",
            "title": "The checks that failed",
            "names": [
                {
                    "text": each.title,
                    "at_nm": [round(each.r_nm, ROUND_NM), round(each.z_nm, ROUND_NM)],
                }
                for each in failed
            ],
        },
    ]


def _flat(points_nm: Iterable[Sequence[float]]) -> list[float]:
    return [round(float(value), ROUND_NM) for point in points_nm for value in point[:2]]


def _line(
    identifier: str, role: str, points_nm: Iterable[Sequence[float]], title: str = ""
) -> dict[str, Any]:
    drawn = {"id": identifier, "kind": "line", "role": role, "points_nm": _flat(points_nm)}
    return {**drawn, "title": title} if title else drawn


def _polygon(
    identifier: str, role: str, points_nm: Iterable[Sequence[float]], title: str = ""
) -> dict[str, Any]:
    drawn = {"id": identifier, "kind": "polygon", "role": role, "points_nm": _flat(points_nm)}
    return {**drawn, "title": title} if title else drawn


def _label(
    path: str, name: str, value: float, unit: str, anchor_nm: tuple[float, float]
) -> dict[str, Any]:
    return {
        "id": f"label-{path}",
        "kind": "label",
        "path": path,
        "name": name,
        "value": value,
        "unit": unit,
        "anchor_nm": [round(anchor_nm[0], ROUND_NM), round(anchor_nm[1], ROUND_NM)],
    }


def _bounds(layers: Iterable[dict[str, Any]]) -> tuple[float, float, float, float] | None:
    rs: list[float] = []
    zs: list[float] = []
    for layer in layers:
        if layer["kind"] == "image":
            r0, r1, z0, z1 = layer["extent_nm"]
            rs += [r0, r1]
            zs += [z0, z1]
        elif layer.get("role") in FRAMED and "points_nm" in layer:
            points = layer["points_nm"]
            rs += points[0::2]
            zs += points[1::2]
    if not rs:
        return None
    return min(rs), max(rs), min(zs), max(zs)


def _extent(
    layers: Sequence[dict[str, Any]], fallback: tuple[float, float, float, float]
) -> tuple[float, float, float, float]:
    found = _bounds(layers) or fallback
    r0, r1, z0, z1 = found
    pad = MARGIN * max(r1 - r0, z1 - z0, 1.0)
    # The axis is the drawing's edge, unless a section across it reaches below r = 0.
    low = r0 - pad if r0 < 0.0 else 0.0
    return low, r1 + pad, z0 - pad, z1 + pad


def _stops(table: np.ndarray) -> list[str]:
    import numpy as np

    picks = np.linspace(0, len(table) - 1, QUALITY_STOPS).round().astype(int)
    return [f"#{r:02x}{g:02x}{b:02x}" for r, g, b, _ in table[picks]]


def _image(
    model: ContinuumModel, identifier: str, picture: ImageModel, digest: str
) -> dict[str, Any]:
    quantity, unit = IMAGE_BARS[identifier]
    return {
        "id": identifier,
        "kind": "image",
        "url": f"/api/meso/{model.name}/image?layer={identifier}&v={digest[:12]}",
        "extent_nm": [round(v, ROUND_NM) for v in picture.extent_nm],
        "scale": list(picture.scale),
        "title": picture.title,
        "bar": {
            "quantity": quantity,
            "unit": unit,
            "low": picture.scale[0],
            "high": picture.scale[1],
            "palette": _stops(lookup_table(picture.palette)),
        },
    }


def _picture(artefact: Artefact, layer: str) -> ImageModel:
    if layer == "density":
        density = DensityMap.read(artefact.payload[DENSITY_PAYLOAD])
        grid = density.grid
        return density_section(
            density.values, grid.axis_nm("x"), grid.axis_nm("z"), y_index=grid.half_width
        )
    reduced = reduced_map(artefact)
    if reduced is None:
        raise ComputedValueError(
            f"The stored density, reduced to (r, z), contains no map. Its hash is "
            f"{artefact.hash[:12]}."
        )
    return reduced_image(reduced.r_nm, reduced.z_nm, getattr(reduced, layer), quantity=layer)


def _membrane(
    document_membrane: Membrane,
    outline: Sequence[float] | None,
    *,
    r_high: float,
    r_drawn: float = 0.0,
) -> list[dict[str, Any]]:
    """Return the membrane's faces in stage 1's frame, each from the outline's outer edge out.

    With no outline each starts at ``r_drawn``, the edge of what is drawn, so it crosses no
    protein and no lumen.
    """
    from shapely import LineString, Polygon

    centre = document_membrane.centre_z_nm
    half = 0.5 * document_membrane.thickness_nm
    solid = None
    if outline is not None and len(outline) >= 6:
        solid = Polygon(list(zip(outline[0::2], outline[1::2], strict=True))).buffer(0)
    faces = []
    for side, z in (("trans", centre - half), ("cis", centre + half)):
        start = r_drawn
        if solid is not None:
            crossed = LineString([(0.0, z), (r_high, z)]).intersection(solid)
            start = 0.0 if crossed.is_empty else float(crossed.bounds[2])
        faces.append(
            _line(f"membrane-{side}", "membrane", [(start, z), (r_high, z)], "Membrane faces")
        )
    return faces


def _probe(artefact: Artefact) -> list[dict[str, Any]]:
    gate = artefact.summary.get("gate")
    profile = gate.get("radius_profile") if isinstance(gate, dict) else None
    if not isinstance(profile, dict):
        return []
    z = profile.get("z_nm")
    layers = []
    for key, role in (("probe_nm", "probe"), ("lumen_nm", "lumen")):
        r = profile.get(key)
        if not isinstance(z, list) or not isinstance(r, list):
            continue
        points = [(float(a), float(b)) for a, b in zip(r, z, strict=True) if math.isfinite(a)]
        if points:
            title = "Probe radius" if role == "probe" else "Lumen radius"
            layers.append(_line(role, role, points, title))
    return layers


def _values(model: ContinuumModel) -> tuple[Membrane, Reservoir, float | None]:
    case = model.case()
    geometry = None if case is None else case.geometry
    membrane = geometry.membrane if geometry is not None else Membrane()
    reservoir = geometry.reservoir if geometry is not None else Reservoir()
    offset = None if case is None or case.charge is None else case.charge.exclusion_offset_nm
    return membrane, reservoir, offset
