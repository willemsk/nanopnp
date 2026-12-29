"""The faces of the region: the pore, the membrane, the reservoirs and the exclusion shell."""

from __future__ import annotations

import math
from collections.abc import Mapping
from typing import TYPE_CHECKING

from nanopnp.core.hashing import Canonicalisable
from nanopnp.core.stages import MissingExtraError
from nanopnp.geometry.gate import RegionGateError, at_point
from nanopnp.geometry.profile import min_vertex_spacing, plane_crossings, signed_area
from nanopnp.geometry.region.record import (
    ExclusionRecord,
    FilledHoles,
    MembraneRecord,
    RegionRecord,
)
from nanopnp.geometry.tolerance import ARC_RTOL, TOL_NM

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

    from nanopnp.core.typing import Shape

CHORD_DIVISIONS = 64

DOMAINS: tuple[str, str, str] = ("electrolyte", "membrane", "protein")

EXCLUSION = "exclusion"

EXCLUSION_QUAD_SEGS = 8

EXCLUSION_CLOSING = 2.0

EXCLUSION_RESAMPLE = 1.05

EXCLUSION_CONSTANTS: Mapping[str, Canonicalisable] = {
    "join": "round",
    "quad_segs": EXCLUSION_QUAD_SEGS,
    "closing": f"{EXCLUSION_CLOSING:g}h_c",
    "holes": "filled",
    "resample": f"L/floor(L/{EXCLUSION_RESAMPLE:g}h_c)",
    "spacing": "h_c",
    "axis_clearance": "h_c",
    "inner_bound": "max(h_c^2/a, a/100)",
}


def lumen_interval(points: np.ndarray, z_nm: float, *, centre_z_nm: float) -> tuple[float, float]:
    """Return the lumen-adjacent body interval ``[r1, r2]`` on the plane ``z = z_nm``."""
    crossings = plane_crossings(points, z_nm)
    if len(crossings) < 2:
        lower, upper = float(points[:, 1].min()), float(points[:, 1].max())
        raise RegionGateError(
            criterion="bilayer plane crossings",
            measured=f"{len(crossings)} crossings of z = {z_nm:+.4f} nm",
            threshold="at least 2",
            where=f"the profile over z = [{lower:.4f}, {upper:.4f}] nm. It is in the model frame, "
            f"at geometry.membrane.centre_z_nm = {centre_z_nm:g} nm",
            case_paths=("geometry.membrane.centre_z_nm",),
            numbers={"crossings": len(crossings), "plane_z_nm": z_nm},
        )
    import numpy as np

    # The half-open test counts one end of an edge lying on the plane; the body's
    # section runs on along it, and the membrane meets the body at the far end.
    following = np.roll(points, -1, axis=0)
    flat = [
        (min(a[0], b[0]), max(a[0], b[0]))
        for a, b in zip(points, following, strict=True)
        if a[1] == z_nm and b[1] == z_nm
    ]
    r2, grown = crossings[1], True
    while grown:
        grown = False
        for low, high in flat:
            if low <= r2 < high:
                r2, grown = float(high), True
    return crossings[0], r2


def _point_segment_distance(p: np.ndarray, s0: np.ndarray, s1: np.ndarray) -> np.ndarray:
    import numpy as np

    span = s1 - s0
    length_squared = np.sum(span * span, axis=-1)
    safe = np.where(length_squared > 0.0, length_squared, 1.0)
    parameter = np.clip(np.sum((p - s0) * span, axis=-1) / safe, 0.0, 1.0)
    nearest = s0 + parameter[..., None] * span
    difference = p - nearest
    distance: np.ndarray = np.sqrt(np.sum(difference * difference, axis=-1))
    return distance


def _orientation(p: np.ndarray, q: np.ndarray, r: np.ndarray) -> np.ndarray:
    orientation: np.ndarray = (q[..., 0] - p[..., 0]) * (r[..., 1] - p[..., 1]) - (
        q[..., 1] - p[..., 1]
    ) * (r[..., 0] - p[..., 0])
    return orientation


def chord_clearances(starts: np.ndarray, ends: np.ndarray, points: np.ndarray) -> np.ndarray:
    """Return each chord's least distance to the closed polygon ``points``, in nm."""
    import numpy as np

    a0, a1 = starts[:, None, :], ends[:, None, :]
    b0 = points[None, :, :]
    b1 = np.roll(points, -1, axis=0)[None, :, :]
    distance = np.minimum.reduce(
        [
            _point_segment_distance(a0, b0, b1),
            _point_segment_distance(a1, b0, b1),
            _point_segment_distance(b0, a0, a1),
            _point_segment_distance(b1, a0, a1),
        ]
    )
    crossing = (_orientation(a0, a1, b0) * _orientation(a0, a1, b1) < 0.0) & (
        _orientation(b0, b1, a0) * _orientation(b0, b1, a1) < 0.0
    )
    clearance: np.ndarray = np.where(crossing, 0.0, distance).min(axis=1)
    return clearance


def best_chord(
    points: np.ndarray,
    trans: tuple[float, float],
    cis: tuple[float, float],
    half_thickness_nm: float,
) -> tuple[float, float, float]:
    """Return the widest-margin inner edge as ``(r_trans, r_cis, clearance)``, in nm."""
    import numpy as np

    fractions = np.arange(1, CHORD_DIVISIONS) / CHORD_DIVISIONS
    lower = trans[0] + (trans[1] - trans[0]) * fractions
    upper = cis[0] + (cis[1] - cis[0]) * fractions
    grid_lower, grid_upper = np.meshgrid(lower, upper, indexing="ij")
    count = grid_lower.size
    starts = np.stack([grid_lower.ravel(), np.full(count, -half_thickness_nm)], axis=1)
    ends = np.stack([grid_upper.ravel(), np.full(count, half_thickness_nm)], axis=1)
    clearance = chord_clearances(starts, ends, points)
    best = int(np.argmax(clearance))
    return float(starts[best, 0]), float(ends[best, 0]), float(clearance[best])


def _check_inside_reservoir(
    points: np.ndarray, radius_nm: float, offset_nm: float | None = None
) -> None:
    # ``offset_nm`` is the ion-exclusion shell's, where its ring is the loop checked.
    import numpy as np

    distances = np.hypot(points[:, 0], points[:, 1])
    worst = int(np.argmax(distances))
    if not distances[worst] < radius_nm:
        raise RegionGateError(
            criterion="profile inside the reservoir",
            measured=f"a vertex {float(distances[worst]):.4f} nm from the origin",
            threshold=f"a distance below the reservoir radius {radius_nm:g} nm",
            where=at_point(float(points[worst, 0]), float(points[worst, 1])),
            case_paths=("geometry.reservoir.radius_nm",),
            numbers={
                "distance_nm": float(distances[worst]),
                "radius_nm": radius_nm,
                **({} if offset_nm is None else {"offset_nm": offset_nm}),
            },
        )


def distance_to_segments(points: np.ndarray, segments: np.ndarray) -> np.ndarray:
    """Return each point's least distance to the ``(k, 2, 2)`` segments, in nm."""
    distance: np.ndarray = _point_segment_distance(
        points[:, None, :], segments[None, :, 0, :], segments[None, :, 1, :]
    ).min(axis=1)
    return distance


def distance_to_loop(points: np.ndarray, loop: np.ndarray) -> np.ndarray:
    """Return each point's least distance to the closed polygon ``loop``, in nm."""
    import numpy as np

    return distance_to_segments(points, np.stack([loop, np.roll(loop, -1, axis=0)], axis=1))


def _missing_shapely(error: ImportError) -> MissingExtraError:
    missing = getattr(error, "name", None) or "shapely"
    return MissingExtraError(
        f"charge.exclusion_offset_nm builds the ion-exclusion shell by offsetting the profile "
        f"with Shapely, which is in the 'structure' extra: importing {missing!r} failed. Install "
        "the extras with `uv sync --all-extras`, or set charge.exclusion_offset_nm: 0.",
        name=missing,
        case_paths=("charge.exclusion_offset_nm",),
        rule=("§5.2.1",),
    )


def exclusion_shell(
    points: np.ndarray, offset_nm: float, h_c_nm: float, *, reservoir_radius_nm: float
) -> ExclusionRecord:
    """Return the ion-exclusion shell's outer loop, built and gated.

    Raises
    ------
    RegionGateError
        If the shell is invalid, closes the constriction, or leaves the reservoir.
    MissingExtraError
        Without Shapely, naming the ``structure`` extra.
    """
    try:
        from shapely import box
        from shapely.geometry import LinearRing, MultiPolygon, Polygon

        from nanopnp.geometry.contour import enforce_spacing, resample
    except ImportError as error:
        raise _missing_shapely(error) from error
    import numpy as np

    if not np.isfinite(points).all():
        bad = np.argwhere(~np.isfinite(points))[0]
        raise RegionGateError(
            criterion="exclusion shell input",
            measured=f"a non-finite coordinate, {float(points[bad[0], bad[1]])}",
            threshold="finite (r, z) for every vertex",
            where=f"at vertex {int(bad[0])} of the model-frame profile",
        )
    body = Polygon(points)
    radius = EXCLUSION_CLOSING * h_c_nm
    dilated = body.buffer(offset_nm, quad_segs=EXCLUSION_QUAD_SEGS)
    closed = dilated.buffer(radius, quad_segs=EXCLUSION_QUAD_SEGS).buffer(
        -radius, quad_segs=EXCLUSION_QUAD_SEGS
    )
    if isinstance(closed, MultiPolygon) or not isinstance(closed, Polygon):
        parts = list(getattr(closed, "geoms", [closed]))
        raise RegionGateError(
            criterion="exclusion offset topology",
            measured=f"{len(parts)} components after the offset by {offset_nm:g} nm and closing",
            threshold="one face",
            where="with centroids "
            + ", ".join(f"({part.centroid.x:.4f}, {part.centroid.y:.4f}) nm" for part in parts),
            numbers={"parts": len(parts), "offset_nm": offset_nm},
        )
    holes = [Polygon(ring) for ring in closed.interiors]
    outer = Polygon(closed.exterior)

    lowest = float(outer.bounds[0])
    if not lowest >= h_c_nm:
        coordinates = np.asarray(outer.exterior.coords, dtype=np.float64)
        near = coordinates[coordinates[:, 0] < h_c_nm]
        z_low, z_high = float(near[:, 1].min()), float(near[:, 1].max())
        band = body.intersection(box(-1.0, z_low, 2.0 * reservoir_radius_nm, z_high))
        least = float(band.bounds[0]) if not band.is_empty else float(body.bounds[0])
        raise RegionGateError(
            criterion="exclusion offset clears the axis",
            measured=f"the offset by a = {offset_nm:g} nm closes the constriction",
            threshold=f"a body radius >= a + h_c = {offset_nm + h_c_nm:.4f} nm",
            where=f"over z = [{z_low:.4f}, {z_high:.4f}] nm. The offset reaches r = {lowest:.4f} "
            f"nm there, below h_c = {h_c_nm:g} nm, as the body's least radius is {least:.4f} nm",
            numbers={"offset_nm": offset_nm, "least_nm": least, "h_c_nm": h_c_nm},
        )

    ring = np.asarray(outer.exterior.coords, dtype=np.float64)[:-1]
    length = float(np.linalg.norm(np.roll(ring, -1, axis=0) - ring, axis=1).sum())
    count = max(3, math.floor(length / (EXCLUSION_RESAMPLE * h_c_nm)))
    ring, removed = enforce_spacing(resample(ring, length / count), h_c_nm)
    linear = LinearRing(ring)
    if not (linear.is_valid and linear.is_simple):
        raise RegionGateError(
            criterion="exclusion ring validity",
            measured="an invalid or self-intersecting ring after step 6",
            threshold="a valid ring that does not cross itself",
            where="over the whole offset loop",
        )
    spacing = min_vertex_spacing(ring)
    if not spacing >= h_c_nm:  # pragma: no cover - enforce_spacing stops only at 3 vertices
        raise RegionGateError(
            criterion="exclusion ring spacing",
            measured=f"{spacing:.4g} nm",
            threshold=f"a vertex spacing of at least h_c = {h_c_nm:g} nm",
            where="on the ring",
        )
    _check_inside_reservoir(ring, reservoir_radius_nm, offset_nm)
    following = np.roll(ring, -1, axis=0)
    # Exact for a segment against a polygon: the least of four endpoint distances,
    # or zero where they cross (chord_clearances).
    clearance = chord_clearances(ring, following, points)
    nearest = int(np.argmin(clearance))
    bound = offset_nm - max(h_c_nm**2 / offset_nm, offset_nm / 100.0)
    if not clearance[nearest] >= bound:
        r_mid, z_mid = 0.5 * (ring[nearest] + following[nearest])
        raise RegionGateError(
            criterion="exclusion shell thickness",
            measured=f"an outer-surface edge {float(clearance[nearest]):.5f} nm from the body",
            threshold=f"at least a - max(h_c^2/a, a/100) = {bound:.5f} nm",
            where=at_point(float(r_mid), float(z_mid)),
            numbers={"thickness_nm": float(clearance[nearest]), "bound_nm": bound},
        )
    distance = distance_to_loop(ring, points)
    return ExclusionRecord(
        offset_nm=offset_nm,
        h_c_nm=h_c_nm,
        constants=dict(EXCLUSION_CONSTANTS),
        loop=[(float(r), float(z)) for r, z in ring],
        holes=FilledHoles(
            count=len(holes),
            area_nm2=float(sum(hole.area for hole in holes)),
            centroids_nm=[(float(hole.centroid.x), float(hole.centroid.y)) for hole in holes],
        ),
        removed_vertices=removed,
        distance_nm=(float(clearance.min()), float(distance.max())),
    )


def _pore_face(points: np.ndarray) -> Shape:
    import netgen.occ as occ

    vertices = points[::-1] if signed_area(points) < 0.0 else points
    plane = occ.WorkPlane().MoveTo(float(vertices[0][0]), float(vertices[0][1]))
    for radius, height in vertices[1:]:
        plane = plane.LineTo(float(radius), float(height))
    return plane.Close().Face()


def _reservoir_face(radius_nm: float, axis_split_nm: tuple[float, float]) -> Shape:
    import netgen.occ as occ

    lower, upper = axis_split_nm
    disc = occ.WorkPlane().Circle(0.0, 0.0, radius_nm).Face()
    box = (
        occ.WorkPlane()
        .MoveTo(0.0, -radius_nm)
        .LineTo(radius_nm, -radius_nm)
        .LineTo(radius_nm, radius_nm)
        .LineTo(0.0, radius_nm)
        .LineTo(0.0, upper)
        .LineTo(0.0, lower)
        .Close()
        .Face()
    )
    return disc * box


def _membrane_face(membrane: MembraneRecord, radius_nm: float) -> Shape:
    import netgen.occ as occ

    half = membrane.half_thickness_nm
    outer = radius_nm + half
    return (
        occ.WorkPlane()
        .MoveTo(membrane.inner_trans_nm, -half)
        .LineTo(outer, -half)
        .LineTo(outer, half)
        .LineTo(membrane.inner_cis_nm, half)
        .Close()
        .Face()
    )


def assemble_faces(record: RegionRecord) -> tuple[Shape, ...]:
    """Return the named faces (electrolyte, membrane, pore and any shell), unglued.

    Raises
    ------
    RegionGateError
        If any domain assembled as other than one face.
    """
    pore = _pore_face(record.points())
    disc = _reservoir_face(record.reservoir_radius_nm, record.axis_split_nm)
    quad = _membrane_face(record.membrane, record.reservoir_radius_nm)

    membrane = (quad * disc) - pore
    named: tuple[tuple[Shape, str], ...]
    if record.exclusion is None:
        electrolyte = (disc - quad) - pore
        named = ((electrolyte, "electrolyte"), (membrane, "membrane"), (pore, "protein"))
    else:
        offset = _pore_face(record.exclusion.points())
        shell = (offset - pore) - quad
        # ``O`` contains ``P`` by construction; the pore is cut as well so that a
        # loop that does not (a record edited by hand, FR-27) leaves no
        # electrolyte overlapping the protein, and the naming gate sees the edge.
        electrolyte = ((disc - quad) - offset) - pore
        named = (
            (electrolyte, "electrolyte"),
            (membrane, "membrane"),
            (pore, "protein"),
            (shell, EXCLUSION),
        )
    for face, name in named:
        face.name = name
    for shape, name in named:
        faces = list(shape.faces)
        if len(faces) != 1:
            listed = " and ".join(
                f"centroid ({float(face.center[0]):.4f}, {float(face.center[1]):.4f}) nm, "
                f"area {float(face.mass):.6g} nm^2"
                for face in faces
            )
            raise RegionGateError(
                criterion=f"{name} domain topology",
                measured=f"{len(faces)} faces",
                threshold="exactly one face",
                where=f"with {listed or 'none'}",
                numbers={"faces": len(faces)},
            )
    return tuple(face for face, _ in named)


def _endpoints(edge: Shape) -> tuple[tuple[float, float], tuple[float, float]]:
    start, end = edge.start, edge.end
    return (float(start[0]), float(start[1])), (float(end[0]), float(end[1]))


def _curve_midpoint(edge: Shape) -> tuple[float, float]:
    lower, upper = edge.parameter_interval
    point = edge.Value(0.5 * (lower + upper))
    return float(point[0]), float(point[1])


def name_region(shape: Shape, *, reservoir_radius_nm: float) -> None:
    """Name every edge of the glued region into the project vocabulary, in place.

    Raises
    ------
    RegionGateError
        If an edge bounds none of the combinations the vocabulary names.
    """
    edges_of = {
        str(face.name): set(face.edges)
        for face in shape.faces
        if face.name in {*DOMAINS, EXCLUSION}
    }
    electrolyte = edges_of.get("electrolyte", set())
    membrane = edges_of.get("membrane", set())
    protein = edges_of.get("protein", set())
    shell = edges_of.get(EXCLUSION)
    for edge in set(shape.edges):
        r_mid, z_mid = _curve_midpoint(edge)
        on_arc = (
            abs(math.hypot(r_mid, z_mid) - reservoir_radius_nm) < ARC_RTOL * reservoir_radius_nm
        )
        if abs(r_mid) < TOL_NM:
            edge.name = "axis"
        elif edge in protein:
            if edge in membrane or (shell is not None and edge in shell):
                edge.name = "interface"
            elif edge in electrolyte and shell is not None:
                raise RegionGateError(
                    criterion="edge naming",
                    measured=(
                        "a pore-boundary edge facing the electrolyte beside an exclusion shell"
                    ),
                    threshold="every pore edge covered by the shell or the membrane",
                    where=at_point(r_mid, z_mid),
                )
            elif edge in electrolyte:
                edge.name = "wall"
            else:
                raise RegionGateError(
                    criterion="edge naming",
                    measured="a pore-boundary edge bounding neither membrane nor electrolyte",
                    threshold="a pore edge that faces the membrane or the electrolyte",
                    where=at_point(r_mid, z_mid),
                )
        elif shell is not None and edge in shell:
            if edge in electrolyte:
                edge.name = "wall"
            elif edge in membrane:
                edge.name = "interface"
            else:
                raise RegionGateError(
                    criterion="edge naming",
                    measured=(
                        "a shell edge bounding neither the electrolyte, the membrane nor the "
                        "protein"
                    ),
                    threshold="a shell edge that faces one of the three",
                    where=at_point(r_mid, z_mid),
                )
        elif on_arc:
            if edge in membrane:
                edge.name = "membrane_outer"
            else:
                edge.name = "cis" if z_mid > 0.0 else "trans"
        elif edge in membrane and edge in electrolyte:
            edge.name = "membrane"
        else:
            raise RegionGateError(
                criterion="edge naming",
                measured="an edge that no boundary name of the case fits",
                threshold="an edge on the axis, arc, pore boundary or bilayer",
                where=at_point(r_mid, z_mid),
            )


def protein_water_edges(
    shape: Shape,
) -> list[tuple[tuple[float, float], tuple[float, float]]]:
    """Return the protein's edges against the electrolyte or a shell, as endpoint pairs."""
    edges_of: dict[str, set[Shape]] = {}
    for face in shape.faces:
        edges_of.setdefault(str(face.name), set()).update(face.edges)
    water = edges_of.get("electrolyte", set()) | edges_of.get(EXCLUSION, set())
    return [_endpoints(edge) for edge in edges_of.get("protein", set()) if edge in water]


def build_region(record: RegionRecord) -> Shape:
    """Rebuild the glued, named region from the record alone."""
    import netgen.occ as occ

    glued = occ.Glue(list(assemble_faces(record)))
    name_region(glued, reservoir_radius_nm=record.reservoir_radius_nm)
    return glued
