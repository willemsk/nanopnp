"""The region of stage 5, its lines and labels, and the grips that move them."""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, Literal

from nanopnp.core.errors import InvalidValueError, UnknownNameError
from nanopnp.geometry.profile import load_profile
from nanopnp.gui.web.continuum import PORE_RADIUS, ContinuumModel
from nanopnp.gui.web.plane.drawing import (
    _flat,
    _image,
    _label,
    _line,
    _picture,
    _polygon,
    _probe,
    _values,
)
from nanopnp.gui.web.plane.mesh import DOMAINS, MATERIAL_COLOURS, _kept
from nanopnp.plot.data import RegionDrawing, contour_polygon_m, region_drawing, region_faces

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

    from nanopnp.io.artefact import Artefact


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

# A region's faces as closed rings, by its stage-5 artefact's hash.
_REGION_FACES: dict[str, dict[str, list[np.ndarray]]] = {}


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
        notes.append("The model supplies its outline, so Density and Outline are not used.")
    if not layers and supplied is None:
        built_by = "the outline" if outlined else "the density"
        notes.append(_unbuilt(model, f"Nothing is built yet. Build {built_by} to see it."))
    return layers, notes, axis, loop


def _unbuilt(model: ContinuumModel, note: str) -> str:
    # The view is drawn once a build starts, so it names no stage: the pane's button does.
    if model.running_stage() is None:
        return note
    return "A build is running. The model appears when it is ready."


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
    names = sorted(faces, key=lambda each: order.index(each) if each in order else len(order))
    layers: list[dict[str, Any]] = [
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
        for name in names
    ]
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
    "The region is not built yet, so the lines show the current values. Build the region to see "
    "its domains."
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
