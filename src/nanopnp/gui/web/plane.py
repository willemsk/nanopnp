"""What the (r, z) view draws for each Continuum and Physics tool: its frame, extent and layers."""

from __future__ import annotations

import hashlib
import itertools
import math
import re
import struct
import threading
import zlib
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass
from itertools import pairwise
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal

from nanopnp.core.errors import ComputedValueError, InvalidValueError, UnknownNameError
from nanopnp.core.quantities import ion_label
from nanopnp.core.stages import describe
from nanopnp.density.map import PAYLOAD_NAME as DENSITY_PAYLOAD
from nanopnp.density.map import DensityMap
from nanopnp.geometry.profile import load_profile
from nanopnp.gui.geometry import ImageModel, density_section, lookup_table, reduced_image
from nanopnp.gui.web.builds import MODEL_BLOCKED, REFUSED
from nanopnp.gui.web.chart import Axis, Band, Chart, Panel, Rule, Series
from nanopnp.gui.web.continuum import PORE_RADIUS, ContinuumModel
from nanopnp.io.case import Membrane, Reservoir
from nanopnp.mesh.adapter import detect_format, read
from nanopnp.mesh.ingest import BOUNDARY_VOCABULARY, FLUID_MATERIALS, apply_groups, deployed_mesh
from nanopnp.mesh.locate import BARYCENTRIC_TOL
from nanopnp.mesh.primitives import PERMITTIVITY_EXEMPT
from nanopnp.mesh.quality import (
    QUALITY_BINS,
    QUALITY_FLOOR,
    WORST_ELEMENTS,
    in_band,
    quality_histogram,
    worst_elements,
)
from nanopnp.physics.registry import case_model, role_conditions
from nanopnp.pipeline.run import keyed_walk
from nanopnp.plot.data import (
    ColourScale,
    MeshElements,
    RegionDrawing,
    axis_label,
    boundary_edges,
    case_curves,
    colour_scale,
    contour_polygon_m,
    mesh_elements,
    mesh_of,
    muted_curves,
    reduced_map,
    region_drawing,
    region_edges,
    region_faces,
)
from nanopnp.post.deployed import ElementMeans
from nanopnp.post.export import FIXED_CHARGE_ATTRIBUTE

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

    from nanopnp.geometry.outlines import Stage5Region
    from nanopnp.gui.charge import ChargeMap, ConservationView
    from nanopnp.io.artefact import Artefact
    from nanopnp.io.resolved import ResolvedCase
    from nanopnp.io.store import Store
    from nanopnp.materials.electrolyte import Electrolyte
    from nanopnp.plot.data import CorrectionCurves

__all__ = [
    "COLOURINGS",
    "DOMAINS",
    "FAILED_COLOUR",
    "HANDLE_DECIMALS",
    "IMAGES",
    "MATERIAL_COLOURS",
    "PARTS",
    "QUALITY_MEASURES",
    "QUALITY_TITLES",
    "ROLE_COLOURS",
    "ROLE_TITLES",
    "SERIES",
    "SOLID_PICK",
    "Failed",
    "Handle",
    "Plane",
    "Stored",
    "WorstElement",
    "band_key",
    "charge_ends",
    "charge_plane",
    "deployed_layer",
    "electrolyte_chart",
    "handle_value",
    "image_png",
    "ion_text",
    "material_names",
    "mesh_element_at",
    "mesh_material",
    "mesh_quality",
    "mesh_stored",
    "mesh_worst",
    "palette_stops",
    "parse_band",
    "physics_chart",
    "physics_plane",
    "plane",
    "png",
    "quality_chart",
    "quality_picks",
    "region_handles",
    "region_preview",
    "region_reach_nm",
    "shown_solids",
    "stored_stages",
    "unit_text",
]

Frame = Literal["structure", "model"]


IMAGES: tuple[str, ...] = ("density", "mean", "cn_variance", "raw_variance")
"""The pictures Density draws, stage 2's section then stage 3's maps; Outline draws stage 3's."""

IMAGE_BARS: dict[str, tuple[str, str]] = {
    "density": ("Density, stage 2, fraction of space filled", ""),
    "mean": ("Mean density, stage 3, fraction of space filled", ""),
    "cn_variance": ("Cn variance, stage 3, fraction squared", ""),
    "raw_variance": ("Raw variance, stage 3, fraction squared", ""),
}
"""Each picture's quantity and unit, which its colour bar names. A fraction is said in words in
the bar's title, and its ends give their numbers alone: beside the bar they would not fit."""

DOMAINS: dict[str, str] = {
    "protein": "Protein",
    "exclusion": "Ion-exclusion shell",
    "membrane": "Membrane",
    "electrolyte": "Electrolyte",
}
"""Stage 5's domains as the view names them, the smallest first, so a pick finds it first."""

PARTS: dict[str, str] = {
    "protein": "Protein",
    "electrolyte": "Electrolyte",
    "membrane": "Membrane",
    "wall": "Wall, the protein's surface",
    "arc": "Outer boundary",
    "axis": "Axis in the pore",
    "global": "Global",
}
"""The parts of a generated mesh the Mesh tool sizes: its domains, its boundaries, the rest."""

COLOURINGS: tuple[str, ...] = ("material", "sicn", "gamma")
"""What the Mesh tool colours its elements by."""

MATERIAL_COLOURS: dict[str, str] = {
    "electrolyte": "#a8cfe6",
    "cis": "#a8cfe6",
    "trans": "#a8cfe6",
    "protein": "#d9925b",
    "membrane": "#b8b07e",
    "exclusion": "#8fb9a8",
    "analyte": "#b48ac2",
}
"""Each material's fill in the mesh drawn by material, on either theme's canvas."""

QUALITY_STOPS = 12
"""How many colours of the sequential palette a quality colouring sends."""

ROUND_NM = 5
"""Decimal places of nm a coordinate is sent with: 10 fm, far below any element."""

MARGIN = 0.08
"""The share of the drawing's span the first view leaves around it."""

MESO_TOOLS: tuple[str, ...] = ("density", "outline")
"""The tools that draw in stage 1's frame: Meso's density and outline."""

STAGE_THREE: tuple[str, ...] = ("mean", "cn_variance", "raw_variance")
"""The pictures of stage 3's map, which the outline is drawn over."""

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

ROLE_COLOURS: dict[str, str] = {
    "cis": SERIES[0],
    "trans": SERIES[1],
    "wall": SERIES[2],
    "membrane": SERIES[3],
    "axis": SERIES[4],
}
"""Each boundary role's line in the Conditions view, unless it is picked: that takes the accent."""

SOLID_PICK = "solid:"
"""The prefix of a domain's pick on the Conditions map: ``solid:<name>``."""
ROLE_TITLES: dict[str, str] = {
    "cis": "Cis boundary",
    "trans": "Trans boundary",
    "wall": "Pore wall",
    "membrane": "Membrane faces",
    "axis": "Axis",
}
"""Each boundary role as the Conditions view's key names it."""

CURVE_PROPERTIES = ("viscosity", "density", "permittivity", "diffusivity", "mobility")
"""The corrected properties in the order their curves take the series' colours."""
ION_DASHES: tuple[tuple[int, ...], ...] = ((), (7, 4), (2, 3))
"""Each ion's dash, in the order the parameter set lists the ions: the first drawn solid."""
SQRT_TICKS_M = (0.0, 0.1, 0.5, 1.0, 2.0, 5.0, 10.0)
"""The ticks of a square-root concentration axis, in M, far enough apart near its origin."""
STAND_IN_M = 1.0
"""The salt the curves of a model with none are evaluated at; the drawing shows no value of it."""
PLOT_TICKS = 5
"""How many ticks each axis of a plot carries, its two ends among them."""

NICE_STEPS = (1.0, 2.0, 2.5, 5.0, 10.0, 20.0)
"""The multiples of a power of ten a plot's tick step is chosen from."""

UNBUILT_REGION = (
    "The region of the shown study is not built. Build it in Continuum \u203a Region to see the "
    "boundaries."
)
"""What the Conditions view says where the shown case's stage-5 region is not stored."""
UNMESHED = "The mesh of the shown study is not built. Build it in Continuum \u203a Mesh to see it."
"""What the Conditions view says where *Show mesh* is on and no mesh is stored."""
REFUSED_SHOWN = "The shown study is blocked. The pane says why."
"""What a Physics view says where the shown case does not resolve."""
NO_ROLES = (
    "The shown study is blocked with this model, so no boundary is shown. The region is its "
    "continuum model's."
)
"""What the Conditions view says over the region of a study that refuses the model."""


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


def png(rgba: bytes, width: int, height: int) -> bytes:
    """Return a PNG of tightly packed RGBA8888 rows, top row first."""

    def chunk(kind: bytes, data: bytes) -> bytes:
        body = kind + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body))

    rows = b"".join(b"\x00" + rgba[y * width * 4 : (y + 1) * width * 4] for y in range(height))
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(rows))
        + chunk(b"IEND", b"")
    )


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
            "title": "Where a check failed",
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


def palette_stops(palette: str) -> list[str]:
    """Return a colour map's stops as the (r, z) view's colour bar draws them."""
    return _stops(lookup_table(palette))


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
        raise ComputedValueError(f"stage 3's artefact {artefact.hash[:12]} holds no reduced map")
    return reduced_image(reduced.r_nm, reduced.z_nm, getattr(reduced, layer), quantity=layer)


def image_png(model: ContinuumModel, layer: str) -> bytes | None:
    """Return one picture of the model's built stages as a PNG, or None where it is not built."""
    if layer not in IMAGES:
        raise InvalidValueError(f"layer {layer!r} is not one of {', '.join(IMAGES)}")
    held = model.artefacts()
    stage = "density" if layer == "density" else "symmetry"
    if stage not in held:
        return None
    picture = _picture(held[stage], layer)
    return png(picture.rgba(), picture.width, picture.height)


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


def _supplied(model: ContinuumModel) -> np.ndarray | None:
    path = model.profile()
    if path is None or not path.is_file():
        return None
    try:
        return load_profile(path).as_array()
    except (OSError, InvalidValueError, ValueError):
        return None


def _outline_layers(
    model: ContinuumModel, held: dict[str, Artefact], *, image: str, outlined: bool = True
) -> tuple[list[dict[str, Any]], list[str], str, np.ndarray | None]:
    """Return stages 2 to 4's layers in stage 1's frame, the notes, the r axis's name and the loop.

    ``outlined`` draws the outline and the probe over the picture; the loop is returned either way.
    """
    layers: list[dict[str, Any]] = []
    notes: list[str] = []
    axis = "r (nm)"
    stage = "density" if image == "density" else "symmetry"
    if stage in held:
        layers.append(_image(model, image, _picture(held[stage], image), held[stage].hash))
        if image == "density":
            axis = "x (nm), section y = 0"
    built = contour_polygon_m(held["contour"]) if "contour" in held else None
    supplied = _supplied(model)
    loop = built * 1e9 if built is not None else supplied
    if built is not None and outlined:
        layers.append(_polygon("contour", "contour", built * 1e9, "Outline"))
        layers += _probe(held["contour"])
    elif supplied is not None:
        if outlined:
            layers.append(_polygon("contour", "contour", supplied, "Outline, supplied"))
        notes.append(
            "The model supplies its outline (inputs.profile): Density and Outline do not run."
        )
    if not layers and supplied is None:
        built_by = "the outline" if outlined else "the density"
        notes.append(_unbuilt(model, f"Nothing is built yet: build {built_by} to draw it."))
    return layers, notes, axis, loop


def _unbuilt(model: ContinuumModel, note: str) -> str:
    # The view is drawn once a build starts, so it names no stage: the pane's button does.
    if model.running_stage() is None:
        return note
    return "A build is running: the view draws the model when it ends."


def _arc(radius_nm: float, mouth_nm: float = 0.0) -> list[tuple[float, float]]:
    # A region's outer edge, from its trans end on the axis to its cis end. A structure's
    # reservoir is one half disc about z = 0. An idealised pore's are two quarter discs, each
    # centred on its mouth at z = ±mouth_nm, joined by the membrane's outer edge.
    angles = [math.pi * (k / 64 - 0.5) for k in range(65)]
    lower = [(angle, -mouth_nm) for angle in angles[:33]]
    upper = [(angle, mouth_nm) for angle in angles[32 if mouth_nm else 33 :]]
    return [
        (radius_nm * math.cos(angle), centre + radius_nm * math.sin(angle))
        for angle, centre in (*lower, *upper)
    ]


def _mouth(drawing: RegionDrawing) -> float:
    # Where a drawn region's reservoirs are centred: ±this, in nm.
    return drawing.membrane_half_thickness_m * 1e9 if drawing.record.is_idealised else 0.0


def _model_mouth(model: ContinuumModel) -> float:
    # _mouth of the region a model's values give.
    return 0.5 * _values(model)[0].thickness_nm if model.own_outline() == "geometry.pore" else 0.0


def region_reach_nm(model: ContinuumModel) -> tuple[float, float]:
    """Return how far a model's region reaches from its axis and from z = 0, in nm."""
    radius = _values(model)[1].radius_nm
    return radius, _model_mouth(model) + radius


def _region_layers(
    held: dict[str, Artefact], *, filled: bool, picked: str = ""
) -> tuple[list[dict[str, Any]], RegionDrawing | None]:
    drawing = region_drawing(held["region"]) if "region" in held else None
    if drawing is None:
        return [], None
    record = drawing.record
    # The domains are the region record's own faces, which the mesher meshes. The fluid of an
    # idealised pore is one face, whose reservoirs the map names (`_named_faces`), as the key does.
    faces = _kept(_REGION_FACES, held["region"].hash, lambda: region_faces(record))
    order = list(DOMAINS)
    layers: list[dict[str, Any]] = []
    for name in sorted(faces, key=lambda each: order.index(each) if each in order else len(order)):
        layers.append(
            {
                "id": f"domain-{name}",
                "kind": "domain",
                "role": "domain",
                "domain": name,
                "title": DOMAINS.get(name, name.capitalize()),
                "fill": MATERIAL_COLOURS.get(name),
                "filled": filled,
                "picked": name == picked,
                "also": ["Cis", "Trans"] if name == "electrolyte" and record.is_idealised else [],
                "rings": [_flat(ring) for ring in faces[name]],
            }
        )
    # The pore's outline frames the first view, drawn by its domains.
    layers.append(
        {**_polygon("pore", "pore", drawing.pore_m * 1e9, "Pore outline"), "hidden": True}
    )
    radius = drawing.reservoir_radius_m * 1e9
    edge = _arc(radius, _mouth(drawing))
    layers.append(_line("reservoir", "reservoir", edge, "Reservoir boundary"))
    return layers, drawing


def _part_lines(drawing: RegionDrawing, part: str) -> list[dict[str, Any]]:
    """Return a boundary part of the mesh as the lines the view draws over it, none for another."""
    outlines = drawing.record.outlines_nm()
    lines: list[Sequence[Sequence[float]]]
    if part == "arc":
        lines = [_arc(outlines.reservoir_radius_nm, _mouth(drawing))]
    elif part == "axis":
        low, high = outlines.z_extent_nm
        lines = [[(0.0, low), (0.0, high)]]
    elif part == "wall":
        if drawing.record.is_idealised:
            lines = [[(float(r), float(z)) for r, z in line] for line in outlines.wall_nm]
        else:
            lines = [[*outlines.pore_nm, outlines.pore_nm[0]]]
    else:
        return []
    return [
        _line("part" if k == 0 else f"part-{k}", "picked", points, PARTS[part])
        for k, points in enumerate(lines)
    ]


def _labels(
    model: ContinuumModel, extent: tuple[float, float, float, float]
) -> list[dict[str, Any]]:
    membrane, reservoir, offset = _values(model)
    r_high, z_low, z_high = extent[1], extent[2], extent[3]
    gap = 0.08 * (z_high - z_low)
    half = 0.5 * membrane.thickness_nm
    labels = [
        _label(
            "geometry.membrane.thickness_nm",
            "Membrane thickness",
            membrane.thickness_nm,
            "nm",
            (r_high, 0.0),
        ),
        _label(
            "geometry.membrane.centre_z_nm",
            "Membrane centre, z",
            membrane.centre_z_nm,
            "nm",
            (r_high, -half - gap),
        ),
        _label(
            "geometry.reservoir.radius_nm",
            "Reservoir radius",
            reservoir.radius_nm,
            "nm",
            (r_high, z_high - gap),
        ),
    ]
    if offset is not None:
        labels.append(
            _label(
                "charge.exclusion_offset_nm",
                "Ion-exclusion offset",
                offset,
                "nm",
                (r_high, z_low + gap),
            )
        )
    return labels


THICKNESS = "geometry.membrane.thickness_nm"
RESERVOIR = "geometry.reservoir.radius_nm"
CENTRE = "geometry.membrane.centre_z_nm"
HANDLE_DECIMALS = 2
"""A grip's value is rounded to 0.01 nm, as a typed value would be."""
UNBUILT_PREVIEW = (
    "The region is not built yet. Its lines are drawn from the values: build it to see its domains."
)
"""What Region says over the lines it draws from the values before a build ends."""
SUPPLIED_MESH = "The model supplies its mesh, so it has no region to draw."
"""What Region says of a model that supplies its mesh, whose walk reads no region."""


@dataclass(frozen=True)
class Handle:
    """A grip on Region's drawing: a segment at ``axis`` = ``at_nm`` over ``span_nm``.

    Parameters
    ----------
    path
        The case path the grip sets; its value is :func:`handle_value`'s of a position.
    """

    id: str
    label: str
    axis: Literal["r", "z"]
    at_nm: float
    span_nm: tuple[float, float]
    path: str


def _outer_edge(loop: np.ndarray | None, z_nm: float) -> float:
    """Return the largest r at which a closed loop crosses the plane z = ``z_nm``, else 0."""
    if loop is None or len(loop) < 3:
        return 0.0
    import numpy as np

    start, end = loop, np.roll(loop, -1, axis=0)
    crossed = (start[:, 1] - z_nm) * (end[:, 1] - z_nm) <= 0.0
    crossed &= start[:, 1] != end[:, 1]
    if not crossed.any():
        return 0.0
    a, b = start[crossed], end[crossed]
    t = (z_nm - a[:, 1]) / (b[:, 1] - a[:, 1])
    return float((a[:, 0] + t * (b[:, 0] - a[:, 0])).max())


def _model_loop(model: ContinuumModel) -> np.ndarray | None:
    """Return the outline in the model frame, the membrane at z = 0, or None where it has none."""
    case = model.case()
    if case is None or model.own_outline() in ("geometry.pore", "inputs.mesh"):
        return None
    try:
        outline = model.outline()
    except (OSError, InvalidValueError, ValueError):
        return None
    if outline is None:
        return None
    membrane, _, _ = _values(model)
    loop = outline.as_array()
    loop[:, 1] -= membrane.centre_z_nm
    return loop


def _pore_radius(model: ContinuumModel) -> float | None:
    case = model.case()
    geometry = None if case is None else case.geometry
    if geometry is None or geometry.pore is None or model.own_outline() != "geometry.pore":
        return None
    return geometry.pore.radius_nm


def region_handles(model: ContinuumModel | None) -> tuple[Handle, ...]:
    """Return Region's grips: the membrane's faces and centre, the reservoir's edge, a pore's wall.

    The faces and the centre, at z = 0 in the region's frame, run from the outline's outer edge,
    or an idealised pore's wall, to the reservoir's edge; the edge and the wall span the
    membrane. A value that is held, as an idealised pore's centre, and a model that supplies its
    mesh, get no grip.
    """
    if model is None or model.case() is None or model.own_outline() == "inputs.mesh":
        return ()
    membrane, reservoir, _ = _values(model)
    half, radius = 0.5 * membrane.thickness_nm, reservoir.radius_nm
    pore = _pore_radius(model)
    loop = _model_loop(model)

    def edge(z_nm: float) -> float:
        return pore if pore is not None else _outer_edge(loop, z_nm)

    found = [
        Handle("thickness:cis", "Cis face", "z", half, (edge(half), radius), THICKNESS),
        Handle("thickness:trans", "Trans face", "z", -half, (edge(-half), radius), THICKNESS),
        Handle("centre", "Membrane centre", "z", 0.0, (edge(0.0), radius), CENTRE),
        Handle("reservoir", "Reservoir edge", "r", radius, (-half, half), RESERVOIR),
    ]
    if pore is not None:
        found.append(Handle("pore", "Pore wall", "r", pore, (-half, half), PORE_RADIUS))
    return tuple(handle for handle in found if not model.held(handle.path))


def handle_value(model: ContinuumModel, handle: str, at_nm: float) -> tuple[str, float]:
    """Return the case path a grip sets and the value a position gives it, to 0.01 nm.

    A face at z = ±t/2 gives the thickness t = 2·|z|; the centre, at z = 0 in the region's
    frame, moved by δ gives the centre plus δ, of any sign, the region rebuilt keeping the
    membrane at z = 0; the reservoir's edge and a pore's wall give their radius.

    Raises
    ------
    UnknownNameError
        If the model has no such grip.
    InvalidValueError
        If the position is not a finite number, or gives a length that rounds to 0 nm or less.
    """
    found = next((each for each in region_handles(model) if each.id == handle), None)
    if found is None:
        raise UnknownNameError(f"Region has no grip named {handle} on model {model.name}.")
    if not math.isfinite(at_nm):
        raise InvalidValueError(f"The grip's position {at_nm} nm is not a finite number.")
    if found.path == CENTRE:
        membrane, _, _ = _values(model)
        return CENTRE, round(membrane.centre_z_nm + at_nm, HANDLE_DECIMALS)
    value = round(2.0 * abs(at_nm) if found.path == THICKNESS else at_nm, HANDLE_DECIMALS)
    if value <= 0.0:
        # Each grip sets a length; a drag past the axis or the membrane's middle gives none.
        raise InvalidValueError(
            f"The grip gives {value:g} nm. Value > 0.", case_paths=(found.path,)
        )
    return found.path, value


def region_preview(model: ContinuumModel | None) -> Plane:
    """Return Region's lines drawn from the values, as it shows them before a build ends.

    The outline is moved into the model frame; the membrane's faces run from its outer edge,
    or an idealised pore's wall, to the reservoir's edge, which is drawn as :func:`_arc`. A model
    that supplies its mesh draws none, and says so.
    """
    if model is None or model.case() is None:
        return plane(model, "region", labels=False)
    if model.own_outline() == "inputs.mesh":
        # The walk reads no region of a supplied mesh, so its values draw nothing it uses.
        blank = _extent([], (0.0, 10.0, -10.0, 10.0))
        return Plane("model", ("r (nm)", "z (nm)"), blank, (), (SUPPLIED_MESH,))
    membrane, reservoir, _ = _values(model)
    half, radius = 0.5 * membrane.thickness_nm, reservoir.radius_nm
    layers: list[dict[str, Any]] = []
    loop = _model_loop(model)
    pore = _pore_radius(model)
    if loop is not None:
        layers.append(_polygon("contour", "contour", loop, "Outline"))
    if pore is not None:
        layers.append(_line("pore", "pore", [(pore, -half), (pore, half)], "Pore wall"))
    for side, z in (("trans", -half), ("cis", half)):
        start = pore if pore is not None else _outer_edge(loop, z)
        layers.append(
            _line(f"membrane-{side}", "membrane", [(start, z), (radius, z)], "Membrane faces")
        )
    edge = _arc(radius, _model_mouth(model))
    layers.append(_line("reservoir", "reservoir", edge, "Reservoir boundary"))
    extent = _extent(layers, (0.0, 10.0, -10.0, 10.0))
    notes = (_unbuilt(model, UNBUILT_PREVIEW),)
    return Plane("model", ("r (nm)", "z (nm)"), extent, tuple(layers), notes)


MESHES_HELD = 4
"""How many meshes' elements the server keeps read: each size or scale tried makes another."""

_MESHES: dict[str, MeshElements] = {}
# The mesh a run deploys, by its stage-6 key and its case: its hash, elements and boundaries.
_DEPLOYED: dict[str, tuple[str, MeshElements, dict[str, np.ndarray]]] = {}
# A region's named boundaries, by its stage-5 artefact's hash.
_REGION_EDGES: dict[str, dict[str, np.ndarray]] = {}
# A region's faces as closed rings, by its stage-5 artefact's hash.
_REGION_FACES: dict[str, dict[str, list[np.ndarray]]] = {}
# Each material's name and where the map writes it, by the mesh's hash and the extent.
_NAMES: dict[str, list[dict[str, Any]]] = {}
# A drawing request runs in the server's thread pool, beside the window's own reads.
_MESHES_LOCK = threading.Lock()


def _kept[T](cache: dict[str, T], key: str, read: Callable[[], T]) -> T:
    with _MESHES_LOCK:
        found = cache.pop(key, None)
    if found is None:
        found = read()
    with _MESHES_LOCK:
        # The latest read last; the least recently read goes first once the cache is full.
        cache[key] = found
        while len(cache) > MESHES_HELD:
            del cache[next(iter(cache))]
    return found


def _elements(artefact: Artefact) -> MeshElements:
    def read() -> MeshElements:
        found = mesh_of(artefact, None)
        if found is None:
            raise ComputedValueError(f"stage 6's artefact {artefact.hash[:12]} holds no mesh")
        return found

    return _kept(_MESHES, artefact.hash, read)


def mesh_quality(model: ContinuumModel, colour: str) -> np.ndarray | None:
    """Return each element's SICN or gamma in the model's built mesh, or None unbuilt."""
    if colour not in ("sicn", "gamma"):
        raise InvalidValueError(f"colour {colour!r} is not a quality: sicn or gamma")
    held = model.artefacts()
    if "mesh" not in held:
        return None
    elements = _elements(held["mesh"])
    return elements.sicn if colour == "sicn" else elements.gamma


def mesh_element_at(model: ContinuumModel, r_nm: float, z_nm: float) -> int | None:
    """Return the built mesh's element that holds the point (r, z), the lowest first, or None.

    None where the mesh is not built or no element holds the point.
    """
    import numpy as np

    held = model.artefacts()
    if "mesh" not in held:
        return None
    elements = _elements(held["mesh"])
    corners = elements.vertices_m[elements.triangles] * 1e9
    a, b, c = corners[:, 0], corners[:, 1], corners[:, 2]
    v0, v1 = b - a, c - a
    v2 = np.array([r_nm, z_nm]) - a
    determinant = v0[:, 0] * v1[:, 1] - v0[:, 1] * v1[:, 0]
    with np.errstate(divide="ignore", invalid="ignore"):
        s = (v2[:, 0] * v1[:, 1] - v2[:, 1] * v1[:, 0]) / determinant
        t = (v0[:, 0] * v2[:, 1] - v0[:, 1] * v2[:, 0]) / determinant
    inside = (s >= -BARYCENTRIC_TOL) & (t >= -BARYCENTRIC_TOL) & (s + t <= 1.0 + BARYCENTRIC_TOL)
    found = np.flatnonzero(inside)
    return int(found[0]) if found.size else None


def mesh_material(model: ContinuumModel, element: int) -> str | None:
    """Return the name the map's key gives the material of the built mesh's ``element``.

    None where the mesh is not built.
    """
    held = model.artefacts()
    if "mesh" not in held:
        return None
    elements = _elements(held["mesh"])
    name = elements.materials[int(elements.material[element])]
    return DOMAINS.get(name, name.capitalize())


QUALITY_TITLES = {"sicn": "SICN", "gamma": "Gamma"}
"""Each quality's name, as the Mesh tool writes it."""


QUALITY_MEASURES: tuple[str, ...] = ("sicn", "gamma")
"""The two measures of an element's quality, each checked apart (QR-12)."""

WORST_FLOOR_NM = 0.5
"""The least half-side of the window *Zoom to* fits a worst element in."""

WORST_SPAN = 3.0
"""A worst element's window's half-side, in its longest edges."""


def quality_chart(model: ContinuumModel) -> Chart:
    """Return the histograms of the built mesh's SICN and gamma, whatever the colouring.

    Each measure's counts are :func:`~nanopnp.mesh.quality.quality_histogram`'s, a step per bar,
    and each bar a marker at its centre that :func:`quality_picks` keys; a mesh not built draws
    none and says why.
    """
    x_axis = Axis("Quality", range=(0.0, 1.0))
    found = {measure: mesh_quality(model, measure) for measure in QUALITY_MEASURES}
    if any(quality is None for quality in found.values()):
        note = "The mesh is not built yet: build it to see its quality."
        empty = Panel(x_axis, Axis("Elements", range=(0.0, 1.0)))
        return Chart((empty,), notes=(note,), label="The elements' quality: nothing drawn")
    series: list[Series] = []
    highest = 1.0
    notes: list[str] = []
    for k, (measure, quality) in enumerate(found.items()):
        assert quality is not None
        title = QUALITY_TITLES[measure]
        histogram = quality_histogram(quality)
        counts = tuple(float(count) for count in histogram.counts)
        highest = max(highest, *counts)
        edges = histogram.edges
        series.append(
            Series(
                f"counts-{measure}",
                title,
                tuple(float(edge) for edge in edges),
                (*counts, None),
                SERIES[k],
                steps=True,
            )
        )
        # A click on a step series reaches its nearest edge, not the bar: each bar picks at a
        # marker at its centre.
        series.append(
            Series(
                f"bars-{measure}",
                f"{title}, a bar to pick",
                tuple(float(0.5 * (low + high)) for low, high in pairwise(edges)),
                counts,
                SERIES[k],
                marks=True,
                joined=False,
            )
        )
        notes.append(
            f"{title}: {histogram.at_or_under_floor} of {len(quality)} elements at or under "
            f"the floor."
        )
    floor = Rule("floor", QUALITY_FLOOR, f"Quality floor, {QUALITY_FLOOR:g}")
    panel = Panel(x_axis, Axis("Elements", range=(0.0, highest * 1.05)))
    return Chart(
        (panel,),
        tuple(series),
        rules=(floor,),
        notes=tuple(notes),
        label=f"The elements counted by SICN and by gamma, in bars of {1 / QUALITY_BINS:g}",
    )


def band_key(measure: str, low: float, high: float) -> str:
    """Return the key a quality bar picks by: ``<measure>:<low>,<high>``."""
    return f"{measure}:{float(low)},{float(high)}"


def parse_band(key: str) -> tuple[str, float, float]:
    """Return the measure and the ends a bar's key names.

    Raises
    ------
    InvalidValueError
        If the key names no measure or its ends are not two numbers.
    """
    measure, _, ends = key.partition(":")
    low, _, high = ends.partition(",")
    if measure not in QUALITY_MEASURES:
        raise InvalidValueError(f"A band is SICN's or gamma's, not {measure or 'none'}.")
    try:
        return measure, float(low), float(high)
    except ValueError:
        raise InvalidValueError(f"A band's ends are two numbers, not {ends or 'none'}.") from None


def quality_picks(model: ContinuumModel) -> dict[str, list[str | None]] | None:
    """Return the key each bar of :func:`quality_chart` picks by, by its series; None unbuilt."""
    import numpy as np

    if any(mesh_quality(model, measure) is None for measure in QUALITY_MEASURES):
        return None
    edges = np.arange(QUALITY_BINS + 1) / QUALITY_BINS
    return {
        f"bars-{measure}": [band_key(measure, low, high) for low, high in pairwise(edges)]
        for measure in QUALITY_MEASURES
    }


@dataclass(frozen=True)
class WorstElement:
    """One of the mesh's worst elements: its index, its two qualities and its window.

    Parameters
    ----------
    r_nm, z_nm
        Its centroid.
    window_nm
        ``(r_low, r_high, z_low, z_high)`` centred on the centroid, its half-side three times the
        element's longest edge and at least 0.5 nm, r clipped at the axis.
    """

    index: int
    sicn: float
    gamma: float
    r_nm: float
    z_nm: float
    window_nm: tuple[float, float, float, float]


def mesh_worst(model: ContinuumModel, n: int = WORST_ELEMENTS) -> list[WorstElement] | None:
    """Return the built mesh's ``n`` worst elements, worst first, or None where it is unbuilt."""
    held = model.artefacts()
    if "mesh" not in held:
        return None
    elements = _elements(held["mesh"])
    found = []
    for index in worst_elements(elements.sicn, elements.gamma, n):
        corners = elements.vertices_m[elements.triangles[index]] * 1e9
        r, z = (float(value) for value in corners.mean(axis=0))
        half = max(WORST_SPAN * float(elements.size_m[index]) * 1e9, WORST_FLOOR_NM)
        found.append(
            WorstElement(
                index=int(index),
                sicn=float(elements.sicn[index]),
                gamma=float(elements.gamma[index]),
                r_nm=r,
                z_nm=z,
                window_nm=(max(r - half, 0.0), r + half, z - half, z + half),
            )
        )
    return found


def _mesh_layer(
    elements: MeshElements,
    key: str,
    colour: str,
    band: tuple[str, float, float] | None,
    part: str = "",
    mesh_held: str = "",
    element: int | None = None,
    edges: bool = True,
) -> dict[str, Any]:
    import numpy as np

    # The vertices, triangles and materials go once per mesh: a canvas holding them names the
    # mesh, and a restyle, a pick or a bar sends one value per element.
    geometry = (
        {}
        if mesh_held == key
        else {
            "vertices_nm": np.round(elements.vertices_m * 1e9, ROUND_NM).ravel().tolist(),
            "triangles": elements.triangles.ravel().tolist(),
            "material": elements.material.tolist(),
        }
    )
    # A domain picked keeps its colour and greys the rest; a boundary is drawn over the mesh.
    focus = elements.materials.index(part) if part in elements.materials else None
    # A band outlines its own measure's elements, in any colouring; an element, itself alone.
    outlined: list[int] = []
    if band is not None:
        measure, low, high = band
        banded = elements.sicn if measure == "sicn" else elements.gamma
        outlined = np.flatnonzero(in_band(banded, low, high)).tolist()
    elif element is not None and 0 <= element < len(elements.triangles):
        outlined = [int(element)]
    if colour == "material":
        # The key names the materials in the domains' order, as Region's does: each element's
        # value is its material's place in that order.
        order = sorted(
            range(len(elements.materials)),
            key=lambda k: (
                list(DOMAINS).index(name)
                if (name := elements.materials[k]) in DOMAINS
                else len(DOMAINS),
                k,
            ),
        )
        place = np.empty(len(order), dtype=np.int64)
        place[order] = np.arange(len(order))
        values = place[elements.material].tolist()
        named = [elements.materials[k] for k in order]
        palette = [MATERIAL_COLOURS.get(name, "#cccccc") for name in named]
        scale: list[float] = [0.0, float(max(len(palette) - 1, 1))]
        legend = [DOMAINS.get(name, name.capitalize()) for name in named]
    else:
        quality = elements.sicn if colour == "sicn" else elements.gamma
        values = np.round(quality, 4).tolist()
        palette = _stops(lookup_table("viridis"))
        scale = [0.0, 1.0]
        legend = []
    return {
        "id": "mesh",
        "kind": "mesh",
        "title": "Mesh",
        "mesh": key,
        **geometry,
        "colour": colour,
        "values": values,
        "palette": palette,
        "scale": scale,
        "legend": legend,
        "categorical": colour == "material",
        "outlined": outlined,
        "edges": edges,
        **({} if colour == "material" else {"bar": {"quantity": QUALITY_TITLES[colour]}}),
        **({} if focus is None else {"focus": focus}),
    }


def material_names(
    elements: MeshElements, extent: tuple[float, float, float, float]
) -> list[dict[str, Any]]:
    """Return each material's name at a point inside it, so its colour is not all that tells it.

    The point is the centre of one of the material's elements within ``extent``, in nm: the one
    farthest from every other material's elements and from the extent's edges. A material with
    no element there is not named. ``outline_nm`` holds the material's boundary, each segment as
    ``r0, z0, r1, z1``, by which a map moved elsewhere names the part of it in view.
    """
    import numpy as np
    from scipy.spatial import KDTree

    centres = (elements.vertices_m * 1e9)[elements.triangles].mean(axis=1)
    r, z = centres[:, 0], centres[:, 1]
    r_low, r_high, z_low, z_high = extent
    clear = np.minimum.reduce([r - r_low, r_high - r, z - z_low, z_high - z])
    names = []
    for index, name in enumerate(elements.materials):
        own = (elements.material == index) & (clear > 0.0)
        if not own.any():
            continue
        room = clear[own]
        others = elements.material != index
        if others.any():
            room = np.minimum(room, KDTree(centres[others]).query(centres[own])[0])
        at = centres[own][int(np.argmax(room))]
        # The name as the key and Region write it, Electrolyte, not the mesh's own electrolyte.
        text = DOMAINS.get(name, name.capitalize())
        names.append(
            {
                "text": text,
                "at_nm": [round(float(v), ROUND_NM) for v in at],
                "outline_nm": _boundary(elements, index),
            }
        )
    return names


def _boundary(elements: MeshElements, material: int) -> list[float]:
    # The edges one triangle of the material alone holds, flat in nm.
    import numpy as np

    own = np.asarray(elements.triangles)[elements.material == material][:, :3]
    edges = np.sort(np.concatenate([own[:, [0, 1]], own[:, [1, 2]], own[:, [2, 0]]]), axis=1)
    unique, counts = np.unique(edges, axis=0, return_counts=True)
    ends = (elements.vertices_m[:, :2] * 1e9)[unique[counts == 1]]
    return [round(float(value), ROUND_NM) for value in ends.ravel()]


def _segments(shape: Any) -> list[float]:  # noqa: ANN401 - a shapely polygon or several
    # A shape's rings as segments, flat in nm.
    found: list[float] = []
    for part in getattr(shape, "geoms", [shape]):
        for ring in (part.exterior, *part.interiors):
            points = [(float(r), float(z)) for r, z in ring.coords]
            for start, end in itertools.pairwise(points):
                found += [round(value, ROUND_NM) for value in (*start, *end)]
    return found


def _areas(shape: Any) -> Any:  # noqa: ANN401 - any shapely geometry; its polygons
    # A cut along a flat edge of the shape meets it in lines too, which bound nothing.
    from shapely import MultiPolygon

    parts = getattr(shape, "geoms", [shape])
    return MultiPolygon([each for each in parts if each.geom_type == "Polygon" and each.area > 0])


def _named_faces(faces: dict[str, list[Any]], drawing: RegionDrawing) -> dict[str, Any]:
    """Return each domain's shape by its name, as the mesh names its materials.

    The faces draw the fluid as one, ``electrolyte``. The record of an idealised pore holds its
    two reservoirs apart, ``cis`` above the membrane and ``trans`` below, so they are here too.
    """
    from shapely import Polygon, box

    shapes = {}
    for name, rings in faces.items():
        shape = Polygon()
        for ring in rings:
            shape = shape.symmetric_difference(Polygon(ring).buffer(0))
        shapes[name] = shape
    fluid = shapes.get("electrolyte")
    if fluid is None or not drawing.record.is_idealised:
        return shapes
    half = drawing.membrane_half_thickness_m * 1e9
    r_low, z_low, r_high, z_high = fluid.bounds
    cuts = {"cis": (half, z_high), "electrolyte": (-half, half), "trans": (z_low, -half)}
    parted = {
        name: _areas(fluid.intersection(box(r_low, low, r_high, high)))
        for name, (low, high) in cuts.items()
    }
    return {**shapes, **parted}


# Each region domain's name at its pole of inaccessibility within the extent, so that its colour is
# not all that tells it; a domain with no part there is not named.
def _face_names(
    faces: dict[str, list[Any]],
    drawing: RegionDrawing,
    extent: tuple[float, float, float, float],
) -> list[dict[str, Any]]:
    from shapely import box
    from shapely.ops import polylabel

    r_low, r_high, z_low, z_high = extent
    window = box(r_low, z_low, r_high, z_high)
    names = []
    for name, shape in _named_faces(faces, drawing).items():
        inside = shape.intersection(window)
        parts = getattr(inside, "geoms", [inside])
        largest = max(parts, key=lambda each: each.area, default=None)
        if largest is None or largest.is_empty or largest.area <= 0.0:
            continue
        at = polylabel(largest, tolerance=1e-3 * max(r_high - r_low, z_high - z_low))
        names.append(
            {
                "text": DOMAINS.get(name, name.capitalize()),
                "at_nm": [round(at.x, ROUND_NM), round(at.y, ROUND_NM)],
                "outline_nm": _segments(shape),
            }
        )
    return names


def _names_layer(
    elements: MeshElements, key: str, extent: tuple[float, float, float, float]
) -> dict[str, Any]:
    names = _kept(_NAMES, f"{key}-{extent}", lambda: material_names(elements, extent))
    return {"id": "names", "kind": "names", "title": "Material names", "names": names}


def deployed_layer(
    path: Path, *, positive: Literal["blue", "red"] = "blue", span: float | None = None
) -> dict[str, Any]:
    """Return a run's deployed charge or chi, one mean per element, as a mesh layer with its bar.

    ``path`` is the file :meth:`nanopnp.post.deployed.ElementMeans.write` wrote. The charge's
    scale is symmetric about zero, a positive charge in the named colour, and runs to ``span``,
    or else opens on :func:`~nanopnp.plot.data.colour_scale`'s share of its size; chi runs on
    viridis from 0 to 1.
    """
    means = ElementMeans.read(path)
    vertices, triangles, values = means.vertices_nm, means.triangles, means.values
    material, name, units = means.material, means.name, means.units
    charge = name == FIXED_CHARGE_ATTRIBUTE
    scale_of = colour_scale(values)
    limit = scale_of.largest
    top = 1.0
    if charge:
        top = scale_of.reach(span)
        scale = [-top, top]
        palette = _charge_palette(positive)
    else:
        scale = [0.0, 1.0]
        palette = _stops(lookup_table("viridis"))
    digest = hashlib.sha256(path.read_bytes()).hexdigest()[:16]
    return {
        "id": "deployed",
        "kind": "mesh",
        "mesh": f"deployed-{digest}",
        "vertices_nm": vertices.ravel().tolist(),
        "triangles": triangles.ravel().tolist(),
        "material": material.tolist(),
        "colour": name,
        "values": values.tolist(),
        "palette": palette,
        "scale": scale,
        "legend": [],
        "categorical": False,
        "outlined": [],
        "bar": (
            {"quantity": "Fixed charge density", "unit": unit_text(units), "clipped": top < limit}
            if charge
            # A fraction's unit is 1, which the bar's ends would read as 0 1 and 1 1.
            else {"quantity": name.replace("_", " ").capitalize(), "unit": ""}
        ),
        **({"dark": {"palette": _charge_palette(positive, dark=True)}} if charge else {}),
        "largest": limit,
    }


CHARGE_AXES = ("r (nm)", "z (nm)")
NO_LATTICE = "The charge stores no lattice to draw: it is supplied on the mesh."
NO_DEPLOYED = (
    "The deployed charge is read from the charge's run record. Build the charge map to write one."
)
DRAWING_DEPLOYED = "Drawing the deployed charge: the map shows it when the drawing ends."
UNDRAWN_DEPLOYED = "The deployed charge is not drawn. Choose its layer again to draw it."
NO_DIELECTRIC = (
    "The dielectric is read from the charge's run record. Build the charge map to write one."
)
NO_SOLID_FRACTION = (
    "The dielectric transition width is 0, so each material takes its constant permittivity "
    "and there is no solid fraction to draw."
)
DRAWING_DIELECTRIC = "Drawing the dielectric: the map shows it when the drawing ends."
UNDRAWN_DIELECTRIC = "The dielectric is not drawn. Choose its layer again to draw it."


def _charge_palette(positive: Literal["blue", "red"], *, dark: bool = False) -> list[str]:
    if positive == "blue":
        return _stops(lookup_table("diverging_dark_r" if dark else "diverging_r"))
    return _stops(lookup_table("diverging_dark" if dark else "diverging"))


def charge_ends(positive: Literal["blue", "red"] = "blue") -> tuple[str, str]:
    """Return the colours of a positive and a negative charge at the ends of the charge's scale."""
    palette = _charge_palette(positive)
    return palette[-1], palette[0]


def charge_plane(  # noqa: PLR0913 - each a view's look, keyword alone
    shown: ChargeMap | None,
    conservation: ConservationView | None,
    *,
    image_url: str,
    positive: Literal["blue", "red"] = "blue",
    deployed: Path | None = None,
    missing: str = NO_DEPLOYED,
    layer: Literal["lattice", "deployed", "dielectric"] = "lattice",
    picked: tuple[str, Sequence[tuple[float, float, float]]] | None = None,
    span: float | None = None,
    failed: Sequence[Failed] = (),
) -> Plane:
    """Return the charge on the mesh: the lattice, the deployed charge or chi, with its bar.

    Each worst plane of the conservation record is a dashed line across the map, in the warning
    colour where its leg is over its tolerance, and a picked residue's charged atoms are rings in
    the charge's own colours. A click asks about its point.

    Parameters
    ----------
    image_url
        Where the canvas reads the lattice's picture, which the dark theme asks for with
        ``&middle=dark``.
    deployed
        The file of the deployed charge per element, or with ``layer`` ``dielectric`` of chi,
        where one is drawn.
    missing
        What the map says where the deployed charge is asked for and ``deployed`` is None.
    picked
        The picked residue's key and its charged atoms, each ``(r_nm, z_nm, q_e)``.
    span
        How far the scale runs each side of zero; by default the layer's clip.
    failed
        The places where a check of the charge's build failed, marked with their titles.
    """
    palette = _charge_palette(positive)
    layers: list[dict[str, Any]] = []
    notes: list[str] = []
    extent: tuple[float, float, float, float] | None = None
    if shown is not None:
        r_low, r_high, z_low, z_high = shown.image.extent_nm
        extent = (r_low, r_high, z_low, z_high)
    if layer in ("deployed", "dielectric"):
        if deployed is None:
            notes.append(missing)
        else:
            drawn = deployed_layer(deployed, positive=positive, span=span)
            layers.append(drawn)
            if extent is None:
                rs, zs = drawn["vertices_nm"][0::2], drawn["vertices_nm"][1::2]
                extent = (min(rs), max(rs), min(zs), max(zs))
    elif shown is None:
        notes.append(NO_LATTICE)
    else:
        top = ColourScale(shown.limit, shown.clip).reach(span)
        layers.append(
            {
                "id": "lattice",
                "kind": "image",
                "url": image_url,
                "extent_nm": [round(v, ROUND_NM) for v in shown.image.extent_nm],
                "scale": [-top, top],
                "title": shown.image.title,
                "bar": {
                    "quantity": shown.quantity.replace("_", " ").capitalize(),
                    "unit": unit_text(shown.units),
                    "low": -top,
                    "high": top,
                    "palette": palette,
                    "clipped": top < shown.limit,
                },
                "dark": {
                    "url": f"{image_url}&middle=dark",
                    "bar": _charge_palette(positive, dark=True),
                },
                "largest": shown.limit,
            }
        )
    if extent is not None and layers and conservation is not None:
        over = {leg.name for leg in conservation.legs if leg.ratio is not None and leg.ratio > 1.0}
        for label, z_nm in conservation.planes:
            side = label.removeprefix("worst plane (").rstrip(")")
            layers.append(
                _line(
                    f"worst-{side}",
                    # A plane within its tolerance is a place, not a warning.
                    "worst" if label in over else "plane",
                    [(extent[0], z_nm), (extent[1], z_nm)],
                    f"{label.capitalize()}, z = {z_nm:.4g} nm",
                )
            )
    if picked is not None and picked[1] and layers:
        residue, markers = picked
        layers.append(
            {
                "id": "residue",
                "kind": "points",
                "points_nm": _flat((r, z) for r, z, _ in markers),
                "colours": [palette[-1] if q > 0 else palette[0] for _, _, q in markers],
                "title": f"Residue {residue}, its charged atoms",
                # Keyed as rings, one of each sign it holds.
                "ring": True,
            }
        )
    pickable = bool(layers)
    layers += _failed_layers(failed)
    if extent is None and failed:
        rs, zs = [each.r_nm for each in failed], [each.z_nm for each in failed]
        extent = (min(rs), max(rs), min(zs), max(zs))
    framed = _extent(layers, extent or (0.0, 1.0, -1.0, 1.0))
    return Plane("model", CHARGE_AXES, framed, tuple(layers), tuple(notes), point_pick=pickable)


def _atoms_layer(residue: str, atoms: Sequence[tuple[float, float, float]]) -> dict[str, Any]:
    """Return a residue's atoms as points at (r, z), on a density section at x = r."""
    return {
        "id": "residue",
        "kind": "points",
        "points_nm": _flat((r, z) for r, z, _ in atoms),
        "colours": [SERIES[4]] * len(atoms),
        "title": f"Residue {residue}, its atoms",
        "ring": True,
    }


def _edited(model: ContinuumModel, layers: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Put the hand edit held in place of the outline, over the outline it was edited from."""
    editor = model.editor()
    if editor is None:
        return layers
    kept = [layer for layer in layers if layer["id"] != "contour"]
    opened = [layer for layer in layers if layer["id"] == "contour"]
    edit = {**_polygon("contour", "contour", editor.vertices, "Edited outline"), "editable": True}
    if not editor.changed and opened:
        # Before its first change the edit is the outline it opened on, keyed as that outline.
        return [*kept, {**edit, "title": opened[0].get("title", "")}]
    original = [
        {**layer, "id": "original", "role": "original", "title": "Outline before the edit"}
        for layer in opened
    ]
    return [*kept, *original, edit]


def _isolevel_layer(level: float, lines: Sequence[np.ndarray]) -> dict[str, Any]:
    # Every line at the level as segments of one layer, named by its level in the map's key.
    pairs = [point for line in lines for pair in pairwise(line) for point in pair]
    return {**_line("isolevel", "isolevel", pairs, f"Isolevel {level:g}"), "segments": True}


def plane(  # noqa: PLR0913 - each a view's look, keyword alone
    model: ContinuumModel | None,
    tool: str,
    *,
    image: str = "mean",
    colour: str = "material",
    band: tuple[str, float, float] | None = None,
    element: int | None = None,
    edges: bool = True,
    pick: str = "",
    mesh_held: str = "",
    marked: tuple[str, Sequence[tuple[float, float, float]]] | None = None,
    labels: bool = True,
    failed: Sequence[Failed] = (),
    isolevel: tuple[float, Sequence[np.ndarray]] | None = None,
) -> Plane:
    """Return what the (r, z) view draws for one tool of a continuum model, Meso's or its own.

    Density draws its picture and the membrane, and a click asks about its point; Outline draws
    stage 3's picture under the outline, the probe and the edit held.

    Parameters
    ----------
    image
        The picture Density or Outline draws, one of :data:`IMAGES`; Outline's, of stage 3.
    colour
        What the Mesh tool colours its elements by, one of :data:`COLOURINGS`.
    band
        The measure and the range ``[low, high)`` whose elements the Mesh tool outlines.
    element
        The element the Mesh tool outlines alone, where no band is picked.
    edges
        Whether the Mesh tool draws its cells' edges.
    pick
        Region's domain picked, one of :data:`DOMAINS`, or the Mesh tool's part, one of
        :data:`PARTS`, drawn over the rest.
    mesh_held
        The content hash of the mesh whose vertices, triangles and materials the view holds,
        which the drawing then leaves out.
    marked
        A residue's key and its atoms, each ``(r_nm, z_nm, q_e)`` in stage 1's frame, marked on
        Density's and Outline's drawings.
    labels
        Whether Region writes its values as labels at the view's edge, which its grips replace.
    failed
        The places where a check of the outline failed, at its build or its measure, marked on
        Density's and Outline's drawings with their titles.
    isolevel
        The isolevel and stage 3's lines at it, drawn on Outline's picture under the outline.

    Raises
    ------
    InvalidValueError
        If the tool, the picture, the colouring or the pick is not one this view draws.
    """
    if image not in (STAGE_THREE if tool == "outline" else IMAGES):
        raise InvalidValueError(f"image {image!r} is not one of {tool}'s pictures")
    if colour not in COLOURINGS:
        raise InvalidValueError(f"colour {colour!r} is not one of {', '.join(COLOURINGS)}")
    if tool not in (*MESO_TOOLS, "region", "mesh"):
        raise InvalidValueError(f"tool {tool!r} is not a tool of a continuum model's (r, z) view")
    if pick and pick not in (DOMAINS if tool == "region" else PARTS):
        raise InvalidValueError(f"pick {pick!r} is not a domain or a part of the {tool} tool")
    blank = (0.0, 10.0, -10.0, 10.0)
    frame: Frame = "structure" if tool in MESO_TOOLS else "model"
    if model is None:
        empty = ("No continuum model is open.",)
        return Plane(frame, ("r (nm)", "z (nm)"), _extent([], blank), (), empty)
    if model.problem() is not None:
        refused = (f"{MODEL_BLOCKED}, so nothing is drawn. The pane says why.",)
        return Plane(frame, ("r (nm)", "z (nm)"), _extent([], blank), (), refused)
    held = model.artefacts()
    if tool in MESO_TOOLS:
        outlined = tool == "outline"
        layers, notes, axis, loop = _outline_layers(model, held, image=image, outlined=outlined)
        if outlined and isolevel is not None:
            at = 1 if layers and layers[0]["kind"] == "image" else 0
            layers.insert(at, _isolevel_layer(*isolevel))
        if outlined:
            layers = _edited(model, layers)
        membrane, _, _ = _values(model)
        extent = _extent(layers, blank)
        outline = None if loop is None else _flat(loop)
        drawn = _bounds(layers)
        layers += _membrane(
            membrane, outline, r_high=extent[1], r_drawn=0.0 if drawn is None else drawn[1]
        )
        if marked is not None and marked[1]:
            layers.append(_atoms_layer(*marked))
        layers += _failed_layers(failed)
        return Plane(
            "structure",
            (axis, "z (nm)"),
            extent,
            tuple(layers),
            tuple(notes),
            point_pick=not outlined,
        )
    # A domain picked, in Region or as Mesh's part, is drawn picked over the rest.
    outlines, drawing = _region_layers(held, filled=tool == "region", picked=pick)
    notes = (
        [] if outlines else [_unbuilt(model, "The region is not built yet: build it to draw it.")]
    )
    extent = _extent(outlines, blank)
    if tool == "region":
        layers = [*outlines, *(_labels(model, extent) if labels else [])]
        if drawing is not None:
            faces = _kept(_REGION_FACES, held["region"].hash, lambda: region_faces(drawing.record))
            names = _kept(
                _NAMES,
                f"faces-{held['region'].hash}-{extent}",
                lambda: _face_names(faces, drawing, extent),
            )
            layers.append({"id": "names", "kind": "names", "title": "Domain names", "names": names})
        return Plane("model", ("r (nm)", "z (nm)"), extent, tuple(layers), tuple(notes))
    if "mesh" not in held:
        notes.append(_unbuilt(model, "The mesh is not built yet: build it to draw it."))
        return Plane("model", ("r (nm)", "z (nm)"), extent, tuple(outlines), tuple(notes))
    over = [] if drawing is None or not pick else _part_lines(drawing, pick)
    elements = _elements(held["mesh"])
    mesh = _mesh_layer(
        elements, held["mesh"].hash, colour, band, pick, mesh_held, element=element, edges=edges
    )
    names = [_names_layer(elements, held["mesh"].hash, extent)] if colour == "material" else []
    return Plane(
        "model",
        ("r (nm)", "z (nm)"),
        extent,
        (mesh, *outlines, *over, *names),
        tuple(notes),
    )


def _nice(low: float, high: float) -> tuple[float, float]:
    if high - low <= 1e-12 * max(abs(low), abs(high), 1.0):
        low, high = low - 0.5, high + 0.5
    power = 10.0 ** math.floor(math.log10((high - low) / (PLOT_TICKS - 1)))
    for multiple in NICE_STEPS:
        step = multiple * power
        start = math.floor(low / step + 1e-9) * step
        end = start + (PLOT_TICKS - 1) * step
        if end >= high - 1e-9 * step:
            return round(start, 12), round(end, 12)
    return low, high


_SUPERSCRIPT = str.maketrans(
    "0123456789+-", "\u2070\u00b9\u00b2\u00b3\u2074\u2075\u2076\u2077\u2078\u2079\u207a\u207b"
)


def unit_text(units: str) -> str:
    """Return a unit as the panes write it, each power raised: ``C/m^3`` reads ``C m⁻³``."""
    raised = re.sub(r"\^([+-]?\d+)", lambda found: found.group(1).translate(_SUPERSCRIPT), units)
    over, slash, under = raised.partition("/")
    if not slash or "/" in under:
        return raised
    # One unit over another: the divisor's power negative, as C m⁻² in the panes.
    power = re.search(r"[\u2070\u00b9\u00b2\u00b3\u2074-\u2079]+$", under)
    base = under[: power.start()] if power else under
    return f"{over} {base}\u207b{power.group(0) if power else chr(0xB9)}"


def ion_text(name: str) -> str:
    """Return an ion's name with its charge raised, as Na⁺ for ``Na+``."""
    return ion_label(name)


def _curve_style(name: str, ions: list[str]) -> tuple[str, list[int]]:
    # The colour follows the property, the dash the ion.
    prop, _, ion = name.partition(":")
    colour = (
        SERIES[CURVE_PROPERTIES.index(prop) % len(SERIES)]
        if prop in CURVE_PROPERTIES
        else SERIES[-1]
    )
    rank = ions.index(ion) if ion in ions else 0
    return colour, list(ION_DASHES[rank % len(ION_DASHES)])


def _factor_range(curves: Iterable[np.ndarray]) -> tuple[float, float]:
    import numpy as np

    values = np.concatenate([curve[np.isfinite(curve)] for curve in curves])
    # A factor is read against 1, the uncorrected value, so the axis always holds it.
    return _nice(min(float(values.min()), 1.0), max(float(values.max()), 1.0))


def electrolyte_chart(
    electrolyte: Electrolyte,
    concentration_M: float | None,
    *,
    unread: frozenset[str] = frozenset(),
) -> Chart:
    """Return Electrolyte's two graphs: each correction against the driver, then its wall factor.

    The driver stands on a square-root axis, ruled at the operating value where a concentration
    is given. The lower graph draws each wall factor f^w(d) alone, which reads no concentration:
    curves equal at every sample are drawn once, their names joined, and one that is 1 at every
    sample is left out. A correction not applied, its model ``none`` or a property in ``unread``,
    is drawn from the parameter set faded and named not applied, so the chart is never blank.
    """
    import numpy as np

    operating = concentration_M is not None
    at = STAND_IN_M if concentration_M is None else concentration_M
    switches = electrolyte.switches
    muted = {
        prop
        for prop in CURVE_PROPERTIES
        if prop in unread or getattr(switches, prop).model == "none"
    }
    applied = [
        curve for curve in case_curves(electrolyte, at) if curve.name.partition(":")[0] not in muted
    ]
    faded = muted_curves(electrolyte, muted, at) if muted else []
    curves = [*applied, *faded]
    # A curve holds arrays, so it is told faded by identity.
    faded_ids = {id(curve) for curve in faded}
    named = (
        curves[0].driver_label
        if curves
        else "ionic strength I"
        if electrolyte.driver == "ionic_strength"
        else "average concentration"
    )
    # The chart draws in the interface's face, which has no angle brackets: the axis names the
    # average in words, and the rule writes it c.
    symbol = "I" if electrolyte.driver == "ionic_strength" else "c"
    bracketed = " \u27e8c\u27e9"
    driver_axis = f"{named.replace(bracketed, '')} (M)"
    factor = "correction factor"
    if not curves:
        flat = ("The parameter set gives no correction, so each factor is 1.",)
        empty = Panel(Axis(driver_axis, "sqrt", (0.0, 1.0)), Axis(factor, range=(0.0, 2.0)))
        return Chart((empty,), notes=flat, label=f"{factor} against {named}: nothing drawn")
    at_M = curves[0].at_driver_M
    low, high = electrolyte.validity_M
    bands = (Band("validity", (low, high), title=f"Fitted range, {low:g} to {high:g} M", panel=0),)
    rules = (Rule("driver", at_M, f"Operating {symbol}, {at_M:g} M"),) if operating else ()
    ions = [species.name for species in electrolyte.species]

    def title(curve: CorrectionCurves) -> str:
        prop, _, ion = curve.name.partition(":")
        said = f"{prop.capitalize()}, {ion_text(ion)}" if ion else prop.capitalize()
        return f"{said}, not applied" if id(curve) in faded_ids else said

    def line(
        key: str, label: str, curve: CorrectionCurves, x: np.ndarray, y: np.ndarray, panel: int
    ) -> Series:
        colour, dash = _curve_style(curve.name, ions)
        kept = np.isfinite(x) & np.isfinite(y)
        return Series(
            key,
            label,
            tuple(float(value) for value in x[kept]),
            tuple(float(value) for value in y[kept]),
            colour,
            tuple(float(gap) for gap in dash),
            panel=panel,
            muted=id(curve) in faded_ids,
        )

    series = [
        line(f"curve-0-{c.name}", title(c), c, c.driver_M, c.factor_vs_driver, 0) for c in curves
    ]
    # Each wall factor once: the ions' share one wall function, and a factor of 1 says nothing.
    walls: list[list[CorrectionCurves]] = []
    for curve in curves:
        if np.all(curve.wall_factor == 1.0):
            continue
        same = next(
            (
                group
                for group in walls
                if (id(group[0]) in faded_ids) == (id(curve) in faded_ids)
                and np.array_equal(group[0].wall_factor, curve.wall_factor)
            ),
            None,
        )
        if same is None:
            walls.append([curve])
        else:
            same.append(curve)
    for group in walls:
        first = group[0]
        label = "; ".join(title(each) for each in group)
        series.append(
            line(
                f"curve-1-{first.name}", label, first, first.distance_m * 1e9, first.wall_factor, 1
            )
        )
    x_high = max(float(np.nanmax(curves[0].driver_M)), at_M)
    distance = axis_label("wall distance d", "length")
    d_high = float(np.nanmax(curves[0].distance_m)) * 1e9
    wall = "wall factor"
    panels = (
        Panel(
            Axis(
                driver_axis,
                "sqrt",
                (0.0, x_high),
                tuple(tick for tick in SQRT_TICKS_M if tick <= x_high),
            ),
            Axis(factor, range=_factor_range(c.factor_vs_driver for c in curves)),
        ),
        Panel(
            Axis(
                distance,
                range=(0.0, d_high),
                ticks=tuple(0.5 * k for k in range(int(2 * d_high) + 1)),
            ),
            Axis(
                wall,
                range=_factor_range(group[0].wall_factor for group in walls)
                if walls
                else (0.0, 2.0),
            ),
        ),
    )
    return Chart(
        panels,
        tuple(series),
        bands,
        rules,
        (),
        label=f"Each {factor} against {named}, and each {wall} against the distance to the pore "
        "wall",
    )


def physics_chart(
    resolved: ResolvedCase | None,
    note: str = REFUSED_SHOWN,
    *,
    unread: frozenset[str] = frozenset(),
) -> Chart:
    """Return Electrolyte's graphs for the shown case resolved; without one, the note.

    ``unread`` names the properties whose correction the model does not read.
    """
    if resolved is not None:
        return electrolyte_chart(resolved.electrolyte, resolved.concentration_M, unread=unread)
    empty = Panel(
        Axis("concentration driver (M)", "sqrt", (0.0, 1.0)),
        Axis("correction factor", range=(0.0, 2.0)),
    )
    return Chart((empty,), notes=(note,), label="Electrolyte's graphs: nothing drawn")


@dataclass(frozen=True)
class Stored:
    """The region and the mesh the store holds for a resolved case, and the mesh's key.

    Parameters
    ----------
    artefacts
        The stored ``region`` and ``mesh``, each where the store holds it.
    mesh_key
        The mesh stage's content hash, which keeps its deployed mesh read; None without a mesh
        stage.
    """

    artefacts: dict[str, Artefact]
    mesh_key: str | None


def stored_stages(resolved: ResolvedCase, store: Store) -> Stored | None:
    """Return the region and the mesh the store holds for a resolved case, or None if refused.

    The walk is keyed to the mesh alone, so a later stage's check, such as a solid with no
    permittivity, does not hide them.
    """
    try:
        identities = keyed_walk(resolved, store=store, planned=set(), upto="mesh")
    except REFUSED:
        return None
    found: dict[str, Artefact] = {}
    for stage in ("region", "mesh"):
        identity = identities.get(stage)
        if identity is None or identity.built:
            continue
        held = store.get(describe(stage).artefact_schema, identity.hash)
        if held is not None:
            found[stage] = held
    mesh = identities.get("mesh")
    return Stored(found, None if mesh is None else mesh.hash)


def _region_boundaries(artefact: Artefact, record: Stage5Region) -> dict[str, np.ndarray]:
    return _kept(_REGION_EDGES, artefact.hash, lambda: region_edges(record))


def _deployed(
    resolved: ResolvedCase, artefact: Artefact | None, key: str | None
) -> tuple[str, MeshElements, dict[str, np.ndarray]]:
    def read() -> tuple[str, MeshElements, dict[str, np.ndarray]]:
        ingested = deployed_mesh(resolved, artefact)
        elements = mesh_elements(ingested.data, ingested.quality)
        return ingested.content_hash, elements, boundary_edges(ingested.data)

    if key is None:
        return read()
    # The deployment checks the mesh against the case's model and permittivities too, so a
    # case changed deploys its mesh anew; a pick, which changes no case, reads it once.
    case = hashlib.sha256(resolved.document.model_dump_json().encode("utf-8")).hexdigest()
    return _kept(_DEPLOYED, f"{key}-{case}", read)


def _role_lines(
    roles: Iterable[str], edges: dict[str, np.ndarray], *, ground: str, pick: str
) -> list[dict[str, Any]]:
    import numpy as np

    lines = []
    # In the roles' own order, which the key keeps; the view draws the picked one over the rest.
    for name in (role for role in roles if role in edges):
        title = ROLE_TITLES.get(name, name.capitalize())
        line: dict[str, Any] = {
            "id": f"role-{name}",
            "kind": "line",
            "role": "picked" if name == pick else "boundary",
            # A boundary group's edges are drawn each alone: a group need not be one chain.
            "segments": True,
            "points_nm": np.round(edges[name], ROUND_NM).ravel().tolist(),
            "title": f"{title}, grounded" if name == ground else title,
            # A click on the line, or the keys, pick its role.
            "pick": name,
        }
        if name != pick:
            line["colour"] = ROLE_COLOURS.get(name, SERIES[-1])
        lines.append(line)
    return lines


# Return the extent that frames every role's line: the whole region the roles bound.
def _lines_extent(
    lines: Sequence[dict[str, Any]], blank: tuple[float, float, float, float]
) -> tuple[float, float, float, float]:
    rs = [value for line in lines for value in line["points_nm"][0::2]]
    zs = [value for line in lines for value in line["points_nm"][1::2]]
    if not rs:
        return _extent([], blank)
    return _extent([], (min(rs), max(rs), min(zs), max(zs)))


def _conditions_plane(
    resolved: ResolvedCase,
    stored: Stored | None,
    pick: str,
    mesh_held: str,
    blank: tuple[float, float, float, float],
    *,
    mesh: bool,
) -> Plane:
    axes = ("r (nm)", "z (nm)")
    try:
        roles = role_conditions(case_model(resolved), resolved.ground)
    except REFUSED as error:
        return Plane("model", axes, _extent([], blank), (), (f"The roles cannot be read: {error}",))
    if resolved.mesh is not None:
        # A supplied mesh has no region: its own boundaries are drawn.
        return _supplied_conditions(resolved, roles, pick, mesh_held, blank)
    if stored is None:
        return Plane("model", axes, _extent([], blank), (), (REFUSED_SHOWN,))
    held, key = stored.artefacts, stored.mesh_key
    domains, drawing = _region_layers(held, filled=True, picked=pick.removeprefix(SOLID_PICK))
    if drawing is None:
        return Plane("model", axes, _extent([], blank), (), (UNBUILT_REGION,))
    for layer in domains:
        if layer["kind"] == "domain":
            # A click inside a domain picks it as a solid, told apart from a boundary's role.
            layer["pick"] = f"{SOLID_PICK}{layer['domain']}"
            layer["picked"] = pick == layer["pick"]
    edges = _region_boundaries(held["region"], drawing.record)
    lines = _role_lines(roles, edges, ground=resolved.ground, pick=pick)
    # The whole region opens, so that every boundary is in view.
    extent = _lines_extent(lines, blank)
    if not mesh:
        return Plane("model", axes, extent, (*domains, *lines))
    if "mesh" not in held:
        return Plane("model", axes, extent, (*domains, *lines), (UNMESHED,))
    try:
        mesh_hash, elements, _ = _deployed(resolved, held["mesh"], key)
    except REFUSED as error:
        unread = (f"The mesh does not read: {error}",)
        return Plane("model", axes, extent, (*domains, *lines), unread)
    drawn = _mesh_layer(elements, mesh_hash, "material", None, mesh_held=mesh_held)
    names = _names_layer(elements, mesh_hash, extent)
    # The mesh takes the domains' place; the region's outlines and the roles stay as they were.
    outlines = [layer for layer in domains if layer["kind"] != "domain"]
    return Plane("model", axes, extent, (drawn, *outlines, *lines, names))


def _supplied_conditions(
    resolved: ResolvedCase,
    roles: dict[str, dict[str, str]],
    pick: str,
    mesh_held: str,
    blank: tuple[float, float, float, float],
) -> Plane:
    axes = ("r (nm)", "z (nm)")
    try:
        mesh_hash, elements, edges = _deployed(resolved, None, None)
    except REFUSED as error:
        return Plane("model", axes, _extent([], blank), (), (f"The mesh does not read: {error}",))
    r_window, z_window = elements.lumen_nm
    extent = _extent([], (0.0, r_window, -z_window, z_window))
    drawn = _mesh_layer(elements, mesh_hash, "material", None, mesh_held=mesh_held)
    lines = _role_lines(roles, edges, ground=resolved.ground, pick=pick)
    return Plane("model", axes, extent, (drawn, *lines, _names_layer(elements, mesh_hash, extent)))


# Return the region a refused case's continuum model draws, with no boundary's role.
def _region_alone(
    region: ResolvedCase, stored: Stored | None, blank: tuple[float, float, float, float]
) -> Plane:
    axes = ("r (nm)", "z (nm)")
    held = {} if stored is None else stored.artefacts
    domains, drawing = _region_layers(held, filled=True)
    if drawing is None:
        return Plane("model", axes, _extent([], blank), (), (REFUSED_SHOWN,))
    radius = drawing.reservoir_radius_m * 1e9
    reach = _mouth(drawing) + radius
    extent = _extent([], (0.0, radius, -reach, reach))
    return Plane("model", axes, extent, tuple(domains), (NO_ROLES,))


def mesh_stored(resolved: ResolvedCase | None, stored: Stored | None) -> bool:
    """Return whether a shown case's mesh is supplied or stored, which *Show mesh* draws."""
    if resolved is None:
        return False
    if resolved.mesh is not None:
        return True
    return stored is not None and "mesh" in stored.artefacts


def shown_solids(resolved: ResolvedCase | None, stored: Stored | None) -> tuple[str, ...] | None:
    """Return the solids of the mesh the store holds for a shown case, or None where it holds none.

    The fluids are left out, and so is the ion-exclusion shell, which takes the fluid's
    permittivity.
    """
    if resolved is None:
        return None
    supplied = resolved.mesh
    try:
        if supplied is not None and supplied.path is not None:
            # A supplied mesh is read for its names alone, mapped as a run maps them.
            path = Path(supplied.path)
            read_in = read(path, format=detect_format(path, supplied.format))
            materials: object = list(apply_groups(read_in, dict(supplied.groups))[0].materials)
        else:
            held = {} if stored is None else stored.artefacts
            materials = held["mesh"].summary.get("materials") if "mesh" in held else None
    except REFUSED:
        return None
    if not isinstance(materials, list):
        return None
    return tuple(
        name
        for name in map(str, materials)
        if name not in FLUID_MATERIALS and name not in PERMITTIVITY_EXEMPT
    )


def physics_plane(
    resolved: ResolvedCase | None,
    stored: Stored | None,
    tool: str = "conditions",
    *,
    pick: str | None = None,
    mesh_held: str = "",
    mesh: bool = False,
    region: tuple[ResolvedCase, Stored | None] | None = None,
) -> Plane:
    """Return what the view draws for one Physics tool of the shown case.

    Parameters
    ----------
    resolved
        The shown case resolved: a study's file with the model's physics, or None where it
        does not resolve.
    stored
        The region and the mesh the store holds for it, :func:`stored_stages`'s.
    tool
        ``conditions``, the boundaries; Electrolyte draws a chart (:func:`physics_chart`).
    pick
        The boundary role the Conditions tool draws picked, or ``solid:<name>``, a domain.
    mesh_held
        The content hash of the mesh whose vertices, triangles and materials the view holds,
        which the drawing then leaves out.
    mesh
        Whether the Conditions view draws the stored mesh in place of the region's domains.
    region
        Where the shown case does not resolve, its continuum model built alone, resolved, and
        what the store holds of it: its region is drawn, and no role.

    Raises
    ------
    InvalidValueError
        If the tool or the pick is not one this view draws.
    """
    if tool != "conditions":
        raise InvalidValueError(f"tool {tool!r} is not a Physics tool the (r, z) view draws")
    if pick and pick not in BOUNDARY_VOCABULARY and not pick.startswith(SOLID_PICK):
        raise InvalidValueError(
            f"pick {pick!r} is not one of {', '.join(BOUNDARY_VOCABULARY)} or a solid's"
        )
    blank = (0.0, 10.0, -10.0, 10.0)
    axes, empty = ("r (nm)", "z (nm)"), _extent([], blank)
    if resolved is None:
        if region is not None:
            return _region_alone(*region, blank)
        return Plane("model", axes, empty, (), (REFUSED_SHOWN,))
    return _conditions_plane(resolved, stored, pick or "", mesh_held, blank, mesh=mesh)
