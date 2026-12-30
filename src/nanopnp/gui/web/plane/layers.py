"""A mesh's materials and names, and the layers of the charge and of the atoms."""

from __future__ import annotations

import hashlib
import itertools
from collections.abc import Sequence
from itertools import pairwise
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal

from nanopnp.gui.geometry import lookup_table
from nanopnp.gui.web.continuum import ContinuumModel
from nanopnp.gui.web.plane.charts import unit_text
from nanopnp.gui.web.plane.drawing import (
    ROUND_NM,
    SERIES,
    Failed,
    Plane,
    _extent,
    _failed_layers,
    _flat,
    _line,
    _polygon,
    _stops,
)
from nanopnp.gui.web.plane.mesh import DOMAINS, _kept
from nanopnp.plot.data import ColourScale, MeshElements, RegionDrawing, colour_scale
from nanopnp.post.deployed import ElementMeans
from nanopnp.post.export import FIXED_CHARGE_ATTRIBUTE

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

    from nanopnp.gui.charge import ChargeMap, ConservationView

# Each material's name and where the map writes it, by the mesh's hash and the extent.
_NAMES: dict[str, list[dict[str, Any]]] = {}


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
    outline: np.ndarray | None = None,
) -> Plane:
    """Return the charge on the mesh: the lattice, the deployed charge or chi, with its bar.

    The pore's outline is drawn over the picture. Each worst plane of the conservation record is a
    line across the map, in the warning colour where its leg is over its tolerance, and a picked
    residue's charged atoms are rings in the charge's own colours. A click asks about its point.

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
    outline
        The pore's outline in the model's frame, in nm, drawn where there is a picture.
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
    if layers and outline is not None:
        layers.append(_polygon("contour", "contour", outline, "Outline"))
    if extent is not None and layers and conservation is not None:
        over = {leg.name for leg in conservation.legs if leg.ratio is not None and leg.ratio > 1.0}
        for label, z_nm in conservation.planes:
            side = label.removeprefix("worst plane (").rstrip(")")
            line = _line(
                f"worst-{side}",
                # A plane within its tolerance is a place, not a warning.
                "worst" if label in over else "plane",
                [(extent[0], z_nm), (extent[1], z_nm)],
                label.capitalize(),
            )
            # The side and its height stand on the plot, beside the line, which the key draws alike
            # for both sides.
            height = f"{side.capitalize()}, z = {z_nm:.4g} nm".replace("-", "\N{MINUS SIGN}")
            layers.append({**line, "label": height})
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
