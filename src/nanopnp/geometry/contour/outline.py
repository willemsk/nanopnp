"""An outline's operations: its loops, their smoothing and simplification, and its crossings."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import TYPE_CHECKING

import shapely
from shapely.geometry import MultiPolygon, Polygon
from shapely.geometry.base import BaseGeometry
from skimage.measure import find_contours

from nanopnp.core.errors import EXIT_GATE, InvalidValueError, NanopnpError, numbered
from nanopnp.core.hashing import Canonicalisable
from nanopnp.geometry.profile import signed_area

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

CONNECTIVITY = "high"

QUAD_SEGS = 8

# Taubin, SIGGRAPH 1995; the pass band:
# knowledge/04-clya-geometry-and-charge/01-geometry-pipeline-as-executed.md.
TAUBIN_LAMBDA = 0.5

TAUBIN_MU = -0.53

TAUBIN_PASSES = 10

ARC_STEPS = 32
"""Steps per vertex in which a spline's arc length is measured."""


class ContourGateError(NanopnpError):
    """Stage 4's contour failed a geometric criterion.

    Parameters
    ----------
    location_nm
        The ``(r, z)`` of the failure in nm, where there is one point to name; else ``None``.
    numbers
        What it measured, by name, in the unit the name ends with: ``_nm`` or ``_nm2``; a count
        or a ratio has none. A place is ``r_nm`` and ``z_nm``.
    """

    exit_code = EXIT_GATE

    rule = ("FR-08", "§5.2.1")

    def __init__(  # noqa: PLR0913
        self,
        criterion: str,
        measured: str,
        threshold: str,
        where: str,
        *,
        location_nm: tuple[float, float] | None = None,
        numbers: Mapping[str, float] | None = None,
        case_paths: Sequence[str] = (),
        file: str | None = None,
        rule: Sequence[str] = (),
    ) -> None:
        self.criterion = criterion
        self.numbers = numbered(numbers)
        self.measured = measured
        self.threshold = threshold
        self.where = where
        self.location_nm = location_nm
        super().__init__(
            f"Stage 4 contour gate, {criterion}: {measured}, {where}. "
            f"The gate asks for {threshold}.",
            case_paths=case_paths,
            file=file,
            rule=rule,
        )


def _at(r_nm: float, z_nm: float) -> str:
    return f"at (r, z) = ({r_nm:.4f}, {z_nm:.4f}) nm"


def _runs(mask: np.ndarray) -> list[tuple[int, int]]:
    runs: list[tuple[int, int]] = []
    start: int | None = None
    for index, flag in enumerate(mask.tolist()):
        if flag and start is None:
            start = index
        elif not flag and start is not None:
            runs.append((start, index - 1))
            start = None
    if start is not None:
        runs.append((start, len(mask) - 1))
    return runs


def extract_loops(
    mean: np.ndarray, r_nm: np.ndarray, z_nm: np.ndarray, isolevel: float
) -> list[np.ndarray]:
    """Return the closed isolevel contours of a ``[z, r]`` map, in ``(r, z)`` nm.

    Raises
    ------
    ContourGateError
        If a contour is open.
    """
    import numpy as np

    values = np.asarray(mean, dtype=np.float64)
    contours = find_contours(  # type: ignore[no-untyped-call]
        values, isolevel, fully_connected=CONNECTIVITY, positive_orientation="high"
    )
    r0, dr = float(r_nm[0]), float(r_nm[1] - r_nm[0])
    z0, dz = float(z_nm[0]), float(z_nm[1] - z_nm[0])
    rows, columns = values.shape
    loops: list[np.ndarray] = []
    for contour in contours:
        if not np.array_equal(contour[0], contour[-1]):
            ends = np.vstack((contour[0], contour[-1]))
            if np.any(ends[:, 1] == 0.0):
                closed = _runs(values[:, 0] >= isolevel)
                spans = ", ".join(
                    f"z = {z0 + first * dz:.3f} to {z0 + last * dz:.3f} nm"
                    for first, last in closed
                )
                numbers = {"isolevel": isolevel, "closed_spans": len(closed)}
                if closed:
                    first, last = closed[0]
                    numbers |= {
                        "z_low_nm": z0 + first * dz,
                        "z_high_nm": z0 + last * dz,
                        "r_nm": 0.0,
                        "z_nm": z0 + 0.5 * (first + last) * dz,
                    }
                raise ContourGateError(
                    criterion="loop topology",
                    measured=f"the isolevel {isolevel} contour is open at the axis",
                    threshold="a closed loop clear of the axis",
                    where=f"the lumen closed over {spans or 'no node'}",
                    numbers=numbers,
                    case_paths=("geometry.contour.isolevel",),
                )
            edges = {
                "the outer radial edge": np.any(ends[:, 1] == columns - 1),
                "the lowest z plane": np.any(ends[:, 0] == 0.0),
                "the highest z plane": np.any(ends[:, 0] == rows - 1),
            }
            named = ", ".join(name for name, hit in edges.items() if hit) or "the grid's edge"
            first = ends[0]
            place = (r0 + first[1] * dr, z0 + first[0] * dz)
            raise ContourGateError(
                criterion="loop topology",
                measured=f"the isolevel {isolevel} contour is open at {named}",
                threshold="a closed loop inside the grid",
                where=_at(*place),
                location_nm=place,
                numbers={
                    "isolevel": isolevel,
                    "edge_r_nm": r0 + (columns - 1) * dr,
                    "edge_low_z_nm": z0,
                    "edge_high_z_nm": z0 + (rows - 1) * dz,
                    "r_nm": place[0],
                    "z_nm": place[1],
                },
                case_paths=("geometry.contour.isolevel",),
            )
        loop = np.column_stack((r0 + contour[:-1, 1] * dr, z0 + contour[:-1, 0] * dz))
        loops.append(loop)
    return loops


def assemble_region(loops: Sequence[np.ndarray]) -> BaseGeometry:
    """Return the region above the isolevel that the loops bound."""
    ordered = sorted(loops, key=lambda loop: abs(signed_area(loop)), reverse=True)
    region: BaseGeometry = Polygon()
    for loop in ordered:
        if len(loop) < 3:
            continue
        polygon = shapely.make_valid(Polygon(loop))
        region = region.union(polygon) if signed_area(loop) < 0.0 else region.difference(polygon)
    return region


def _components(region: BaseGeometry) -> list[Polygon]:
    if isinstance(region, Polygon):
        parts = [] if region.is_empty else [region]
    elif isinstance(region, MultiPolygon):
        parts = list(region.geoms)
    else:
        parts = [part for part in getattr(region, "geoms", ()) if isinstance(part, Polygon)]
    return sorted(parts, key=lambda part: part.area, reverse=True)


def close_and_open(
    region: BaseGeometry, delta_nm: float
) -> tuple[Polygon, dict[str, Canonicalisable]]:
    """Close, then open, the region by a disc of radius ``delta_nm``, and fill its holes.

    Raises
    ------
    ContourGateError
        If the region is empty, or more than one component remains.
    """
    options = {"quad_segs": QUAD_SEGS, "join_style": "round"}
    closed = region.buffer(delta_nm, **options).buffer(-delta_nm, **options)
    opened = closed.buffer(-delta_nm, **options).buffer(delta_nm, **options)
    parts = _components(opened)
    if not parts:
        raise ContourGateError(
            criterion="loop topology",
            measured="no region lies above the isolevel",
            threshold="one component",
            where=f"after a closing and opening of radius {delta_nm:.4f} nm",
            numbers={"closing_nm": delta_nm},
            case_paths=("geometry.contour.isolevel",),
        )
    if len(parts) > 1:
        others = " and ".join(
            f"centroid (r, z) = ({part.centroid.x:.4f}, {part.centroid.y:.4f}) nm, "
            f"area {part.area:.4g} nm^2"
            for part in parts[1:]
        )
        raise ContourGateError(
            criterion="loop topology",
            measured=f"{len(parts)} components remain",
            threshold="one component, no detached island",
            where=f"beside the body of area {parts[0].area:.4g} nm^2: {others}",
            location_nm=(parts[1].centroid.x, parts[1].centroid.y),
            numbers={
                "parts": len(parts),
                "body_area_nm2": parts[0].area,
                "part_area_nm2": parts[1].area,
                "r_nm": parts[1].centroid.x,
                "z_nm": parts[1].centroid.y,
            },
            case_paths=("geometry.contour.isolevel",),
        )
    body = parts[0]
    holes = [Polygon(ring) for ring in body.interiors]
    filled = Polygon(body.exterior)
    record: dict[str, Canonicalisable] = {
        "holes_filled": {
            "count": len(holes),
            "area_nm2": float(sum(hole.area for hole in holes)),
            "centroids_nm": [[float(h.centroid.x), float(h.centroid.y)] for h in holes],
        },
    }
    return filled, record


def exterior(polygon: Polygon) -> np.ndarray:
    """Return a polygon's exterior ring as ``(n, 2)``, the closing vertex not repeated."""
    import numpy as np

    return np.asarray(polygon.exterior.coords, dtype=np.float64)[:-1]


def resample(loop: np.ndarray, spacing_nm: float) -> np.ndarray:
    """Return the closed loop resampled at a uniform arc length near ``spacing_nm``."""
    import numpy as np

    closed = np.vstack((loop, loop[:1]))
    lengths = np.linalg.norm(np.diff(closed, axis=0), axis=1)
    arc = np.concatenate(([0.0], np.cumsum(lengths)))
    total = float(arc[-1])
    count = max(3, round(total / spacing_nm))
    targets = np.arange(count) * (total / count)
    return np.column_stack(
        (np.interp(targets, arc, closed[:, 0]), np.interp(targets, arc, closed[:, 1]))
    )


def taubin(
    loop: np.ndarray,
    *,
    lam: float = TAUBIN_LAMBDA,
    mu: float = TAUBIN_MU,
    passes: int = TAUBIN_PASSES,
) -> np.ndarray:
    """Return the closed loop after ``passes`` Taubin lambda|mu passes of the umbrella operator."""
    import numpy as np

    points = np.asarray(loop, dtype=np.float64).copy()
    for _ in range(passes):
        for factor in (lam, mu):
            if factor == 0.0:
                continue
            umbrella = 0.5 * (np.roll(points, 1, axis=0) + np.roll(points, -1, axis=0)) - points
            points = points + factor * umbrella
    return points


def smooth_vertices(
    loop: np.ndarray,
    selected: Sequence[int],
    *,
    lam: float = TAUBIN_LAMBDA,
    mu: float = TAUBIN_MU,
    passes: int = TAUBIN_PASSES,
) -> np.ndarray:
    """Return the closed loop after Taubin passes that move the selected vertices alone.

    The umbrella weights a vertex's two neighbours by the inverse lengths of their edges, so a
    straight run unevenly spaced stays where it stands and an evenly spaced loop wholly selected
    gives ``taubin(loop)``.

    Raises
    ------
    InvalidValueError
        If an index lies outside the loop, or a selected vertex lies on its neighbour.
    """
    import numpy as np

    points = np.asarray(loop, dtype=np.float64).copy()
    count = len(points)
    indices = sorted({int(index) for index in selected})
    for index in indices:
        if not 0 <= index < count:
            raise InvalidValueError(f"Vertex {index + 1} is not on the loop of {count} vertices.")
    if not indices:
        return points
    chosen = np.asarray(indices, dtype=np.intp)
    before, after = (chosen - 1) % count, (chosen + 1) % count
    for _ in range(passes):
        for factor in (lam, mu):
            if factor == 0.0:
                continue
            previous, following, here = points[before], points[after], points[chosen]
            lengths = np.column_stack(
                (
                    np.linalg.norm(here - previous, axis=1),
                    np.linalg.norm(following - here, axis=1),
                )
            )
            touching = np.flatnonzero(np.any(lengths == 0.0, axis=1))
            if touching.size:
                index = int(chosen[touching[0]])
                r_nm, z_nm = points[index]
                raise InvalidValueError(
                    f"Vertex {index + 1}, {_at(float(r_nm), float(z_nm))}, lies on its "
                    "neighbour. Delete one of the two, then smooth."
                )
            weights = 1.0 / lengths
            mean = (weights[:, :1] * previous + weights[:, 1:] * following) / weights.sum(
                axis=1, keepdims=True
            )
            points[chosen] = here + factor * (mean - here)
    return points


def isolines(
    mean: np.ndarray, r_nm: np.ndarray, z_nm: np.ndarray, isolevel: float
) -> list[np.ndarray]:
    """Return every isolevel line of a ``[z, r]`` map, open or closed, in ``(r, z)`` nm.

    Each line is placed as ``extract_loops`` places a loop's points, by the same contour call;
    a closed line ends on its first point, so its closing edge is drawn and snapped to. Nothing
    is refused: a level that crosses no value gives no line.
    """
    import numpy as np

    values = np.asarray(mean, dtype=np.float64)
    contours = find_contours(  # type: ignore[no-untyped-call]
        values, isolevel, fully_connected=CONNECTIVITY, positive_orientation="high"
    )
    r0, dr = float(r_nm[0]), float(r_nm[1] - r_nm[0])
    z0, dz = float(z_nm[0]), float(z_nm[1] - z_nm[0])
    return [
        np.column_stack((r0 + contour[:, 1] * dr, z0 + contour[:, 0] * dz))
        for contour in contours
        if len(contour) >= 2
    ]


def snap_to_lines(points: np.ndarray, lines: Sequence[np.ndarray]) -> np.ndarray:
    """Return each ``(r, z)`` point moved to its nearest point on the lines.

    Raises
    ------
    InvalidValueError
        If no line is given.
    """
    import numpy as np

    if not lines:
        raise InvalidValueError("No contour at this isolevel.")
    target = shapely.MultiLineString([np.asarray(line, dtype=np.float64) for line in lines])
    shortest = shapely.shortest_line(shapely.points(np.asarray(points, dtype=np.float64)), target)
    ends = shapely.get_coordinates(shortest).reshape(-1, 2, 2)
    return np.asarray(ends[:, 1, :], dtype=np.float64)


def simplify(loop: np.ndarray, tolerance_nm: float) -> np.ndarray:
    """Return the loop after Douglas-Peucker at ``tolerance_nm``, topology preserved."""
    simplified = Polygon(loop).simplify(tolerance_nm, preserve_topology=True)
    if not isinstance(simplified, Polygon) or simplified.is_empty:
        raise ContourGateError(
            criterion="validity",
            measured=f"simplification at {tolerance_nm} nm left {simplified.geom_type}",
            threshold="one polygon",
            where="over the whole loop",
            numbers={"tolerance_nm": tolerance_nm},
            case_paths=("geometry.contour.isolevel", "geometry.contour.simplify_tol_nm"),
        )
    return exterior(simplified)


def splined(loop: np.ndarray, spacing_nm: float) -> np.ndarray:
    """Return the periodic cubic spline through the loop, sampled evenly near ``spacing_nm``.

    It passes through every vertex. A smoothing spline would shrink the loop instead.
    """
    import numpy as np
    from scipy.interpolate import CubicSpline

    closed = np.vstack((loop, loop[:1]))
    chords = np.linalg.norm(np.diff(closed, axis=0), axis=1)
    knots = np.concatenate(([0.0], np.cumsum(chords)))
    curve = CubicSpline(knots, closed, bc_type="periodic")
    steps = np.arange(ARC_STEPS) / ARC_STEPS
    fine = np.append((knots[:-1, None] + chords[:, None] * steps).ravel(), knots[-1])
    lengths = np.linalg.norm(np.diff(curve(fine), axis=0), axis=1)
    arc = np.concatenate(([0.0], np.cumsum(lengths)))
    total = float(arc[-1])
    count = max(3, round(total / spacing_nm))
    targets = np.arange(count) * (total / count)
    return np.asarray(curve(np.interp(targets, arc, fine)), dtype=np.float64)


def _removal_cost(points: np.ndarray, vertex: int) -> float:
    count = len(points)
    previous, following = points[(vertex - 1) % count], points[(vertex + 1) % count]
    a, b = previous - points[vertex], following - points[vertex]
    return 0.5 * abs(float(a[0] * b[1] - a[1] * b[0]))


def enforce_spacing(loop: np.ndarray, minimum_nm: float) -> tuple[np.ndarray, int]:
    """Drop vertices until no edge is shorter than ``minimum_nm``."""
    import numpy as np

    points = np.asarray(loop, dtype=np.float64)
    removed = 0
    while len(points) > 3:
        lengths = np.linalg.norm(np.roll(points, -1, axis=0) - points, axis=1)
        edge = int(np.argmin(lengths))
        if lengths[edge] >= minimum_nm:
            break
        ends = sorted((edge, (edge + 1) % len(points)))
        costs = [_removal_cost(points, vertex) for vertex in ends]
        drop = ends[0] if costs[0] <= costs[1] else ends[1]
        points = np.delete(points, drop, axis=0)
        removed += 1
    return points, removed


def canonical(loop: np.ndarray) -> np.ndarray:
    """Return the loop clockwise, starting at its lowest-z vertex, the smallest r on a tie."""
    import numpy as np

    points = np.asarray(loop, dtype=np.float64)
    if signed_area(points) > 0.0:
        points = points[::-1]
    start = int(np.lexsort((points[:, 0], points[:, 1]))[0])
    return np.roll(points, -start, axis=0)


def mid_planes(loops: Sequence[np.ndarray], z_nm: np.ndarray) -> np.ndarray:
    """Return the mid-planes between consecutive z nodes that cross any of the loops."""
    import numpy as np

    z = np.asarray(z_nm, dtype=np.float64)
    mids = 0.5 * (z[:-1] + z[1:])
    low = min(float(loop[:, 1].min()) for loop in loops)
    high = max(float(loop[:, 1].max()) for loop in loops)
    planes: np.ndarray = mids[(mids > low) & (mids < high)]
    return planes


def innermost_crossings(loops: Sequence[np.ndarray], planes: np.ndarray) -> np.ndarray:
    """Return the smallest radius at which any loop crosses each plane; ``nan`` where none does."""
    import numpy as np

    heights = np.asarray(planes, dtype=np.float64)
    innermost = np.full(heights.size, np.inf)
    for loop in loops:
        starts, ends = loop, np.roll(loop, -1, axis=0)
        z0, z1 = starts[:, 1], ends[:, 1]
        lower, upper = np.minimum(z0, z1), np.maximum(z0, z1)
        crossing = (lower[None, :] <= heights[:, None]) & (heights[:, None] < upper[None, :])
        span = np.where(z1 != z0, z1 - z0, 1.0)
        fraction = (heights[:, None] - z0[None, :]) / span[None, :]
        radii = starts[None, :, 0] + fraction * (ends[None, :, 0] - starts[None, :, 0])
        innermost = np.minimum(innermost, np.where(crossing, radii, np.inf).min(axis=1))
    result: np.ndarray = np.where(np.isfinite(innermost), innermost, np.nan)
    return result
