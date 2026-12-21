"""Stage 4: contour extraction, conditioning and its gate (FR-07, FR-08)."""

from __future__ import annotations

import logging
import math
import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

import shapely
from shapely.geometry import LinearRing, MultiPolygon, Polygon
from shapely.geometry.base import BaseGeometry
from shapely.validation import explain_validity
from skimage.measure import find_contours

from nanopnp.core.errors import EXIT_GATE, InvalidValueError, NanopnpError, numbered
from nanopnp.core.hashing import Canonicalisable
from nanopnp.core.stages import (
    CancelToken,
    Progress,
    StageDescription,
    check_cancelled,
    describe,
    report,
)
from nanopnp.density.radii import KERNEL_RADII, ResolvedRadii, radius_set_digest, resolve_radii
from nanopnp.geometry.probe import probe_radius_profile
from nanopnp.geometry.profile import (
    LOCAL_EDGES,
    PIPELINE_SOURCE,
    PROFILE_SCHEMA,
    PoreProfile,
    ProfileProvenance,
    feature_sizes,
    min_feature_size,
    min_vertex_spacing,
    signed_area,
    write_profile,
)
from nanopnp.geometry.profile import (
    PAYLOAD_NAME as PROFILE_PAYLOAD,
)
from nanopnp.io.artefact import ProfileArtefact
from nanopnp.io.case import (
    Contour,
    Density,
    UnsupportedCaseSection,
)
from nanopnp.io.manifest import ManifestRecord, picked
from nanopnp.io.workspace import scratch_directory
from nanopnp.structure.ensemble import PAYLOAD_NAME as ENSEMBLE_PAYLOAD
from nanopnp.structure.ensemble import AlignedEnsemble
from nanopnp.structure.protonated import RadiusEdit, residue_radius_scales
from nanopnp.symmetry.reduce import PAYLOAD_NAME as REDUCED_PAYLOAD
from nanopnp.symmetry.reduce import ReducedMap

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

    from nanopnp.io.artefact import StageInputs
    from nanopnp.io.resolved import ResolvedCase

logger = logging.getLogger(__name__)

CONNECTIVITY = "high"

CLOSING_SPACINGS = 2.0

QUAD_SEGS = 8

RESAMPLE_SPACINGS = 0.5

# Taubin, SIGGRAPH 1995; the pass band:
# knowledge/04-clya-geometry-and-charge/01-geometry-pipeline-as-executed.md.
TAUBIN_LAMBDA = 0.5

TAUBIN_MU = -0.53

TAUBIN_PASSES = 10

BAND_HIGH_NM = 1.5

FEATURE_FACTOR = 2.0

KEY_CONSTANTS: Mapping[str, Canonicalisable] = {
    "connectivity": CONNECTIVITY,
    "closing": {"radius": f"{CLOSING_SPACINGS:g}h", "quad_segs": QUAD_SEGS},
    "taubin": {
        "lambda": TAUBIN_LAMBDA,
        "mu": TAUBIN_MU,
        "passes": TAUBIN_PASSES,
        "resample": f"h/{1.0 / RESAMPLE_SPACINGS:g}",
    },
    "spacing": "h",
    "feature": {"factor": FEATURE_FACTOR, "local_edges": LOCAL_EDGES},
    "band": {"low": "-h", "high_nm": BAND_HIGH_NM},
}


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


@dataclass(frozen=True)
class ConditionedContour:
    """The conditioned loop, and what conditioning did to it."""

    loop: np.ndarray
    raw_loops: tuple[np.ndarray, ...]
    record: dict[str, Canonicalisable]


def condition(
    mean: np.ndarray,
    r_nm: np.ndarray,
    z_nm: np.ndarray,
    *,
    spacing_nm: float,
    isolevel: float,
    smoothing: str,
    simplify_tol_nm: float,
) -> ConditionedContour:
    """Run the conditioning steps on a stage-3 mean.

    Raises
    ------
    ContourGateError
        From extraction, the morphology or simplification.
    """
    import numpy as np

    loops = extract_loops(mean, r_nm, z_nm, isolevel)
    if not loops:
        raise ContourGateError(
            criterion="loop topology",
            measured=f"the map has no closed contour at isolevel {isolevel}",
            threshold="one closed loop",
            where=f"over the whole grid, whose largest value is {float(np.max(mean)):.4g}",
            numbers={"isolevel": isolevel, "largest": float(np.max(mean))},
            case_paths=("geometry.contour.isolevel",),
        )
    steps: dict[str, Canonicalisable] = {}

    def record(step: str, points: np.ndarray) -> None:
        steps[step] = {"vertices": len(points), "area_nm2": abs(signed_area(points))}

    region = assemble_region(loops)
    steps["contour"] = {
        "loops": len(loops),
        "vertices": sum(len(loop) for loop in loops),
        "area_nm2": float(region.area),
    }
    body, morphology = close_and_open(region, CLOSING_SPACINGS * spacing_nm)
    points = exterior(body)
    record("morphology", points)
    if smoothing == "taubin":
        points = resample(points, RESAMPLE_SPACINGS * spacing_nm)
        record("resampled", points)
        points = taubin(points)
        record("taubin", points)
    points = simplify(points, simplify_tol_nm)
    record("simplified", points)
    points, removed = enforce_spacing(points, spacing_nm)
    record("spacing", points)
    loop = canonical(points)
    return ConditionedContour(
        loop=loop,
        raw_loops=tuple(loops),
        record={
            "steps": steps,
            "holes_filled": morphology["holes_filled"],
            "spacing_removed": removed,
        },
    )


_LOCATION = re.compile(r"\[(-?[0-9.eE+-]+) (-?[0-9.eE+-]+)\]")


@dataclass(frozen=True)
class ContourMeasurement:
    """Every geometric criterion measured on one loop, and which of them it fails."""

    record: dict[str, Canonicalisable]
    failures: tuple[ContourGateError, ...]

    @property
    def passed(self) -> bool:
        """Whether the loop meets every criterion."""
        return not self.failures


def measure(
    loop: np.ndarray,
    *,
    spacing_nm: float,
    planes_nm: np.ndarray,
    probe_nm: np.ndarray,
) -> ContourMeasurement:
    """Measure the loop against every criterion, refusing nothing."""
    import numpy as np

    points = np.asarray(loop, dtype=np.float64)
    h_c = spacing_nm
    record: dict[str, Canonicalisable] = {"h_c_nm": h_c}
    failures: list[ContourGateError] = []

    polygon = Polygon(points) if len(points) >= 3 else None
    if polygon is None or not LinearRing(points).is_simple or not polygon.is_valid:
        reason = "fewer than three vertices" if polygon is None else explain_validity(polygon)
        found = _LOCATION.search(reason)
        location = (float(found.group(1)), float(found.group(2))) if found else None
        where = _at(*location) if location is not None else "over the loop"
        failures.append(
            ContourGateError(
                criterion="validity and simplicity",
                measured=f"the loop is not simple ({reason})",
                threshold="a simple ring",
                where=where,
                location_nm=location,
                numbers={
                    "vertices": len(points),
                    **({} if location is None else {"r_nm": location[0], "z_nm": location[1]}),
                },
                case_paths=("geometry.contour.isolevel",),
            )
        )
        if polygon is None:
            return ContourMeasurement(record=record, failures=tuple(failures))

    nearest = int(np.argmin(points[:, 0]))
    axis_r = float(points[nearest, 0])
    record["axis_clearance"] = {
        "value_nm": axis_r,
        "threshold_nm": h_c,
        "r_nm": axis_r,
        "z_nm": float(points[nearest, 1]),
    }
    if not axis_r >= h_c:
        failures.append(
            ContourGateError(
                criterion="loop topology",
                measured=f"the loop comes within {axis_r:.4g} nm of the axis",
                threshold=f"a clearance of h_c = {h_c} nm",
                where=_at(axis_r, float(points[nearest, 1])),
                location_nm=(axis_r, float(points[nearest, 1])),
                numbers={
                    "clearance_nm": axis_r,
                    "h_c_nm": h_c,
                    "r_nm": axis_r,
                    "z_nm": float(points[nearest, 1]),
                },
                case_paths=("geometry.contour.isolevel",),
            )
        )

    lengths = np.linalg.norm(np.roll(points, -1, axis=0) - points, axis=1)
    edge = int(np.argmin(lengths))
    middle = 0.5 * (points[edge] + points[(edge + 1) % len(points)])
    record["vertex_spacing"] = {
        "value_nm": float(lengths[edge]),
        "threshold_nm": h_c,
        "r_nm": float(middle[0]),
        "z_nm": float(middle[1]),
    }
    if not lengths[edge] >= h_c:
        failures.append(
            ContourGateError(
                criterion="minimum vertex spacing",
                measured=f"an edge is {float(lengths[edge]):.4g} nm long",
                threshold=f"an edge of at least h_c = {h_c} nm",
                where=_at(float(middle[0]), float(middle[1])),
                location_nm=(float(middle[0]), float(middle[1])),
                numbers={
                    "length_nm": float(lengths[edge]),
                    "h_c_nm": h_c,
                    "r_nm": float(middle[0]),
                    "z_nm": float(middle[1]),
                },
                case_paths=("geometry.contour.isolevel",),
            )
        )

    sizes = feature_sizes(points)
    pinch = int(np.argmin(sizes))
    record["feature_size"] = {
        "value_nm": float(sizes[pinch]),
        "threshold_nm": FEATURE_FACTOR * h_c,
        "r_nm": float(points[pinch, 0]),
        "z_nm": float(points[pinch, 1]),
    }
    if not sizes[pinch] > FEATURE_FACTOR * h_c:
        failures.append(
            ContourGateError(
                criterion="minimum local feature size",
                measured=f"{float(sizes[pinch]):.4g} nm",
                threshold=(
                    f"a feature size above {FEATURE_FACTOR:g} h_c = {FEATURE_FACTOR * h_c:.4g} nm"
                ),
                where=_at(float(points[pinch, 0]), float(points[pinch, 1])),
                location_nm=(float(points[pinch, 0]), float(points[pinch, 1])),
                numbers={
                    "size_nm": float(sizes[pinch]),
                    "factor": FEATURE_FACTOR,
                    "h_c_nm": h_c,
                    "bound_nm": FEATURE_FACTOR * h_c,
                    "r_nm": float(points[pinch, 0]),
                    "z_nm": float(points[pinch, 1]),
                },
                case_paths=("geometry.contour.isolevel",),
            )
        )

    planes = np.asarray(planes_nm, dtype=np.float64)
    probe = np.asarray(probe_nm, dtype=np.float64)
    lumen = innermost_crossings([points], planes)
    margin = lumen - probe
    record["radius_profile"] = {
        "z_nm": planes.tolist(),
        "probe_nm": probe.tolist(),
        "lumen_nm": lumen.tolist(),
    }
    measured = np.isfinite(margin)
    if not np.any(measured):
        failures.append(
            ContourGateError(
                criterion="radius profile",
                measured="no mid-plane between z nodes crosses the loop",
                threshold="at least one plane",
                where="over the loop's z extent",
                numbers={
                    "planes": len(planes),
                    "loop_low_z_nm": float(points[:, 1].min()),
                    "loop_high_z_nm": float(points[:, 1].max()),
                },
                case_paths=("geometry.contour.isolevel",),
            )
        )
        return ContourMeasurement(record=record, failures=tuple(failures))
    low = int(np.nanargmin(np.where(measured, margin, np.nan)))
    high = int(np.nanargmax(np.where(measured, margin, np.nan)))
    constriction = int(np.nanargmin(np.where(measured, lumen, np.nan)))
    record["band"] = {
        "low": {"value_nm": float(margin[low]), "threshold_nm": -h_c, "z_nm": float(planes[low])},
        "high": {
            "value_nm": float(margin[high]),
            "threshold_nm": BAND_HIGH_NM,
            "z_nm": float(planes[high]),
        },
    }
    record["constriction"] = {
        "r_nm": float(lumen[constriction]),
        "z_nm": float(planes[constriction]),
    }
    if not margin[low] >= -h_c:
        failures.append(
            ContourGateError(
                criterion="radius profile",
                measured=(
                    f"the lumen lies {float(-margin[low]):.4g} nm inside the probe radius "
                    f"{float(probe[low]):.4f} nm"
                ),
                threshold=f"r_c - R_p >= -h_c = {-h_c} nm",
                where=_at(float(lumen[low]), float(planes[low])),
                location_nm=(float(lumen[low]), float(planes[low])),
                numbers={
                    "inside_nm": float(-margin[low]),
                    "probe_nm": float(probe[low]),
                    "h_c_nm": h_c,
                    "r_nm": float(lumen[low]),
                    "z_nm": float(planes[low]),
                },
                case_paths=("geometry.contour.isolevel",),
            )
        )
    if not margin[high] <= BAND_HIGH_NM:
        failures.append(
            ContourGateError(
                criterion="radius profile",
                measured=(
                    f"the lumen lies {float(margin[high]):.4g} nm outside the probe radius "
                    f"{float(probe[high]):.4f} nm"
                ),
                threshold=f"r_c - R_p <= {BAND_HIGH_NM} nm",
                where=_at(float(lumen[high]), float(planes[high])),
                location_nm=(float(lumen[high]), float(planes[high])),
                numbers={
                    "outside_nm": float(margin[high]),
                    "probe_nm": float(probe[high]),
                    "bound_nm": BAND_HIGH_NM,
                    "r_nm": float(lumen[high]),
                    "z_nm": float(planes[high]),
                },
                case_paths=("geometry.contour.isolevel",),
            )
        )
    return ContourMeasurement(record=record, failures=tuple(failures))


def gate(
    loop: np.ndarray,
    *,
    spacing_nm: float,
    planes_nm: np.ndarray,
    probe_nm: np.ndarray,
) -> dict[str, Canonicalisable]:
    """Measure the loop against every criterion and raise at the first that fails.

    Raises
    ------
    ContourGateError
        At the first criterion that fails.
    """
    measured = measure(loop, spacing_nm=spacing_nm, planes_nm=planes_nm, probe_nm=probe_nm)
    if measured.failures:
        raise measured.failures[0]
    return measured.record


def condition_map(reduced: ReducedMap, contour: Contour, density: Density) -> ConditionedContour:
    """Condition a stage-3 map's mean as stage 4 does, with the case's own parameters."""
    return condition(
        reduced.mean,
        reduced.r_nm,
        reduced.z_nm,
        spacing_nm=density.grid_spacing_nm,
        isolevel=contour.isolevel,
        smoothing=contour.smoothing,
        simplify_tol_nm=contour.simplify_tol_nm,
    )


def gate_inputs(
    loop: np.ndarray,
    z_nm: np.ndarray,
    ensemble: AlignedEnsemble,
    density: Density,
    *,
    radius_edits: Sequence[RadiusEdit] = (),
    progress: Progress | None = None,
    cancel: CancelToken | None = None,
) -> tuple[np.ndarray, np.ndarray, ResolvedRadii]:
    """Return the mid-planes and the probe radius on each, that :func:`gate` checks against.

    ``radius_edits`` scale the atoms' radii as stage 2 scales them, so the probe measures the
    atoms the density was deposited from.
    """
    radii = resolve_radii(
        KERNEL_RADII[density.kernel],
        resname=ensemble.resname,
        atom=ensemble.name,
        chain=ensemble.chain,
        resid=ensemble.resid,
        icode=ensemble.icode,
    )
    radii_nm = radii.radii_nm * residue_radius_scales(
        ensemble.resname, ensemble.resid, ensemble.icode, radius_edits
    )
    planes = mid_planes([loop], z_nm)
    probe = probe_radius_profile(
        ensemble.positions_nm, radii_nm, planes, progress=progress, cancel=cancel
    )
    return planes, probe, radii


def lumen_change(
    raw_loops: Sequence[np.ndarray], loop: np.ndarray, planes_nm: np.ndarray
) -> dict[str, Canonicalisable]:
    """Return how far conditioning moved the lumen radius from the raw contour's."""
    import numpy as np

    raw = innermost_crossings(raw_loops, planes_nm)
    final = innermost_crossings([loop], planes_nm)
    both = np.isfinite(raw) & np.isfinite(final)
    if not np.any(both):
        return {"max_nm": None, "rms_nm": None, "at_constriction_nm": None}
    change = final[both] - raw[both]
    worst = int(np.argmax(np.abs(change)))
    constriction = int(np.argmin(final[both]))
    return {
        "max_nm": float(abs(change[worst])),
        "max_z_nm": float(np.asarray(planes_nm)[both][worst]),
        "rms_nm": float(math.sqrt(float(np.mean(change * change)))),
        "at_constriction_nm": float(change[constriction]),
    }


PAYLOAD_NAME = PROFILE_PAYLOAD

CITATION = "nanopnp stage 4, SPECIFICATION.md section 5.2.1"


def _specs(inputs: StageInputs) -> tuple[Contour, Density]:
    resolved = inputs.resolved
    if resolved.contour is None or resolved.density is None:
        raise UnsupportedCaseSection(
            f"The case {inputs.resolved.name!r} carries no structure: section, so stage 4 has "
            "no map to contour. Add a structure: section.",
            case_paths=("structure",),
        )
    return resolved.contour, resolved.density


def contour_parameters(
    contour: Contour, density: Density, radius_edits: Sequence[RadiusEdit] = ()
) -> dict[str, Canonicalisable]:
    """Return the stage-4 key's parameters: the block, h, the constants and the radius set.

    The radius edits enter only where there are some.
    """
    name = KERNEL_RADII[density.kernel]
    parameters: dict[str, Canonicalisable] = {
        "contour": contour.model_dump(mode="json"),
        "h_nm": density.grid_spacing_nm,
        **KEY_CONSTANTS,
        "radius_set": {"name": name, "sha256": radius_set_digest(name)},
    }
    if radius_edits:
        parameters["radius_edits"] = [list(edit) for edit in radius_edits]
    return parameters


def probe_radius_edits(resolved: ResolvedCase) -> tuple[RadiusEdit, ...]:
    """Return the case's radius edits that stage 2 applied, and so the probe applies too.

    Under ``geometry.density.atoms: as_loaded`` stage 2 does not scale, so there are none.
    """
    if resolved.density is None or resolved.density.atoms != "protonated":
        return ()
    return tuple(
        (edit.parent, edit.resid, edit.icode, float(edit.value))
        for edit in sorted(
            resolved.protonation.edits, key=lambda edit: (edit.parent, edit.resid, edit.icode)
        )
        if edit.kind == "radius"
    )


_RECORDED: tuple[str, ...] = (
    "isolevel",
    "smoothing",
    "simplify_tol_nm",
    "h_c_nm",
    "vertex_count",
    "min_vertex_spacing_nm",
    "min_feature_size_nm",
    "holes_filled",
    "band",
    "constriction",
)


class ContourStage:
    """Stage 4: stage 3's (r, z) mean to a conditioned, gated profile loop."""

    name = "contour"

    def __init__(self, *, workspace: Path | None = None, overwrite_workspace: bool = False) -> None:
        self._workspace = Path(workspace) if workspace is not None else None
        self._overwrite = overwrite_workspace

    def describe(self) -> StageDescription:
        """Return the registry's description of this stage."""
        return describe(self.name)

    def manifest_record(self, inputs: StageInputs) -> ManifestRecord:
        """Return the contour's level, smoothing and measures the manifest records."""
        return ManifestRecord(contour=picked(inputs.require(self.name).summary, _RECORDED))

    def key(self, inputs: StageInputs) -> ProfileArtefact:
        """Return the artefact key from the block, h, the constants and stages 1 and 3."""
        return self._key(inputs, *_specs(inputs))

    def _key(self, inputs: StageInputs, contour: Contour, density: Density) -> ProfileArtefact:
        return ProfileArtefact(
            parameters=contour_parameters(contour, density, probe_radius_edits(inputs.resolved)),
            inputs={
                "structure": inputs.require("structure").hash,
                "symmetry": inputs.require("symmetry").hash,
            },
        )

    def run(
        self,
        inputs: StageInputs,
        *,
        progress: Progress | None = None,
        cancel: CancelToken | None = None,
    ) -> ProfileArtefact:
        """Extract, condition and gate the contour, and emit the stage-4 artefact.

        Raises
        ------
        ContourGateError
            At the first criterion the contour fails.
        """
        contour, density = _specs(inputs)
        key = self._key(inputs, contour, density)
        structure = inputs.require("structure")
        symmetry = inputs.require("symmetry")
        h = density.grid_spacing_nm
        directory = scratch_directory(self._workspace, self.name, overwrite=self._overwrite)

        check_cancelled(cancel, "reading the reduced map")
        report(progress, 0.0, "reading the reduced map")
        reduced = ReducedMap.read(symmetry.payload[REDUCED_PAYLOAD])
        conditioned = condition_map(reduced, contour, density)
        loop = conditioned.loop
        report(progress, 0.1, f"contour conditioned to {len(loop)} vertices")

        check_cancelled(cancel, "reading the aligned ensemble")
        ensemble = AlignedEnsemble.read(structure.payload[ENSEMBLE_PAYLOAD])

        def scaled(fraction: float, message: str) -> None:
            report(progress, 0.15 + 0.8 * fraction, message)

        planes, probe, radii = gate_inputs(
            loop,
            reduced.z_nm,
            ensemble,
            density,
            radius_edits=probe_radius_edits(inputs.resolved),
            progress=scaled,
            cancel=cancel,
        )
        checked = gate(loop, spacing_nm=h, planes_nm=planes, probe_nm=probe)
        change = lumen_change(conditioned.raw_loops, loop, planes)

        digest = reduced.digest()
        profile = PoreProfile(
            schema=PROFILE_SCHEMA,
            name=f"contour-{key.hash[:12]}",
            description=(
                f"The isolevel-{contour.isolevel:g} contour of stage 3's mean, conditioned and "
                "gated by stage 4, in the stage-1 frame"
            ),
            provenance=ProfileProvenance(
                source=PIPELINE_SOURCE,
                citation=CITATION,
                sha256=digest,
                vertex_count=len(loop),
                min_vertex_spacing_nm=min_vertex_spacing(loop),
                min_feature_size_nm=min_feature_size(loop),
                signed_area_nm2=signed_area(loop),
            ),
            vertices=[(float(r), float(z)) for r, z in loop],
        )
        path = write_profile(profile, directory / f"{PAYLOAD_NAME}.yaml")
        logger.info(
            "contour: %d vertices, spacing %.4f nm, feature size %.4f nm, band [%+.3f, %+.3f] nm, "
            "constriction %.3f nm at z = %.2f nm",
            len(loop),
            profile.provenance.min_vertex_spacing_nm,
            profile.provenance.min_feature_size_nm,
            checked["band"]["low"]["value_nm"],
            checked["band"]["high"]["value_nm"],
            checked["constriction"]["r_nm"],
            checked["constriction"]["z_nm"],
        )
        report(progress, 1.0, "contour written")
        summary: dict[str, Canonicalisable] = {
            "isolevel": contour.isolevel,
            "smoothing": contour.smoothing,
            "simplify_tol_nm": contour.simplify_tol_nm,
            "h_c_nm": h,
            "vertex_count": len(loop),
            "min_vertex_spacing_nm": profile.provenance.min_vertex_spacing_nm,
            "min_feature_size_nm": profile.provenance.min_feature_size_nm,
            "signed_area_nm2": profile.provenance.signed_area_nm2,
            "holes_filled": conditioned.record["holes_filled"],
            "band": checked["band"],
            "constriction": checked["constriction"],
            "conditioning": {**conditioned.record, "lumen_change": change},
            "gate": checked,
            "radius_set": {"name": radii.name, "sha256": radii.sha256},
            "reduced_payload_digest": digest,
        }
        return ProfileArtefact(
            parameters=key.parameters,
            inputs=key.inputs,
            payload={PAYLOAD_NAME: path},
            summary=summary,
        )
