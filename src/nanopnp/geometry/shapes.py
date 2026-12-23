"""The pore shapes a case names at ``geometry.pore.shape``: their registry and their numbers."""

from __future__ import annotations

import math
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING

from nanopnp.core.errors import InvalidValueError
from nanopnp.core.registry import Registry
from nanopnp.geometry.gate import RegionGateError, at_point
from nanopnp.geometry.tolerance import TOL_NM
from nanopnp.io.case import CaseValidationError, Pore

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

    from nanopnp.core.typing import Shape

__all__ = [
    "CHAIN_TOL_NM",
    "EDGE_SAMPLES",
    "FLUIDS",
    "MOUTH",
    "PORE_SHAPES",
    "REGION_FACES",
    "Drawing",
    "Outline",
    "PoreShape",
    "admitted_names",
    "drawn_region",
    "edge_faces",
    "edge_lines",
    "edge_points",
    "face_loop",
    "faces_of_edges",
    "name_by_faces",
    "name_outline_region",
    "numbers_of",
    "outline_region",
    "reservoir_faces",
    "wall_of",
]

MOUTH = "interface"
"""The name of a seam between the lumen and a reservoir."""

FLUIDS: frozenset[str] = frozenset({"electrolyte", "cis", "trans"})
"""The faces an idealised pore's electrolyte fills."""

REGION_FACES: tuple[str, ...] = ("electrolyte", "membrane", "cis", "trans")
"""The four faces of an idealised pore's region, one of each."""

Outline = Callable[..., Sequence[tuple[float, float]]]
"""Returns the lumen wall as ``(r, z)`` points in nm, from the trans mouth to the cis mouth."""

Drawing = Callable[..., "Shape"]
"""Returns the whole region as one glued ``netgen.occ`` shape, its faces and edges named."""


@dataclass(frozen=True)
class PoreShape:
    """A registered pore shape: the numbers it reads and how it is drawn.

    Parameters
    ----------
    parameters
        The keys of ``geometry.pore`` the shape reads, each a number.
    outline
        Returns the wall, around which the library draws and names the region.
    draw
        Returns the whole region. With neither, the shape is the library's cylinder.
    """

    parameters: tuple[str, ...]
    outline: Outline | None = None
    draw: Drawing | None = None


PORE_SHAPES: Registry[PoreShape] = Registry(
    "pore shape", door="pore_shape", case_paths=("geometry.pore.shape",)
)
PORE_SHAPES.register("cylinder", PoreShape(("radius_nm",)))


def numbers_of(pore: Pore) -> dict[str, float]:
    """Return the numbers the case gives ``pore``'s shape, refusing a key it does not read.

    Raises
    ------
    CaseValidationError
        If the case gives a key the shape does not declare, or lacks one it does.
    """
    entry = PORE_SHAPES.get(pore.shape)
    numbers = pore.numbers
    declared = ", ".join(entry.parameters) or "none"
    for name in numbers:
        if name not in entry.parameters:
            raise CaseValidationError(
                f"geometry.pore.{name} is given, and the pore shape {pore.shape!r} does not read "
                f"it. The shape reads {declared}. Remove the key.",
                case_paths=(f"geometry.pore.{name}",),
            )
    for name in entry.parameters:
        if name not in numbers:
            raise CaseValidationError(
                f"geometry.pore.{name} is not given, and the pore shape {pore.shape!r} reads it. "
                f"The shape reads {declared}. Set each of them.",
                case_paths=(f"geometry.pore.{name}",),
            )
    return numbers


def wall_of(
    pore: Pore, thickness_nm: float, reservoir_radius_nm: float
) -> list[tuple[float, float]]:
    """Return the wall the pore's outline gives, checked, from the trans to the cis mouth.

    Raises
    ------
    InvalidValueError
        If the outline is no wall of a pore through the membrane: fewer than two points, a value
        that is not finite, an end off its mouth, a point off the axis, the reservoir or the
        membrane's span, or a wall that crosses, touches or runs back along itself or a mouth.
    """
    entry = PORE_SHAPES.get(pore.shape)
    if entry.outline is None:
        raise InvalidValueError(
            f"The pore shape {pore.shape!r} hands over no outline.",
            case_paths=("geometry.pore.shape",),
        )
    half = 0.5 * thickness_nm
    given = entry.outline(parameters=numbers_of(pore), thickness_nm=thickness_nm)

    def refused(reason: str) -> InvalidValueError:
        return InvalidValueError(
            f"The pore shape {pore.shape!r} outlines no wall. {reason}",
            case_paths=("geometry.pore.shape",),
        )

    try:
        points = [(float(r), float(z)) for r, z in given]
    except (TypeError, ValueError):
        raise refused("Its points are not (r, z) pairs of numbers.") from None
    if len(points) < 2:
        raise refused(f"It has {len(points)} points, and a wall runs between two mouths.")
    for r, z in points:
        if not (math.isfinite(r) and math.isfinite(z)):
            raise refused(f"The point ({r}, {z}) is not finite.")
    ends = ((points[0], -half, "first", "trans"), (points[-1], half, "last", "cis"))
    for (_, z), mouth, which, side in ends:
        if abs(z - mouth) > TOL_NM:
            raise refused(
                f"Its {which} point is at z = {z:g} nm, off the {side} mouth at {mouth:g}."
            )
    points[0] = (points[0][0], -half)
    points[-1] = (points[-1][0], half)
    for r, z in points:
        if r <= 0.0:
            raise refused(f"The point {at_point(r, z)} is not off the axis.")
        if r >= reservoir_radius_nm:
            raise refused(
                f"The point {at_point(r, z)} is not inside the reservoir radius "
                f"{reservoir_radius_nm:g} nm."
            )
        if abs(z) > half:
            raise refused(f"The point {at_point(r, z)} is outside the membrane's span.")
    lumen = [(0.0, -half), *points, (0.0, half)]
    membrane = [*points, (reservoir_radius_nm, half), (reservoir_radius_nm, -half)]
    for loop in (lumen, membrane):
        meeting = _not_simple(loop)
        if meeting is not None:
            raise refused(f"It crosses, touches or runs back along itself {at_point(*meeting)}.")
    return points


def _not_simple(loop: Sequence[tuple[float, float]]) -> tuple[float, float] | None:
    # A point where the closed polygon meets itself other than at a shared corner, or None.
    import numpy as np

    corners = np.asarray(loop, dtype=float)
    ends = np.roll(corners, -1, axis=0)
    count = len(corners)
    for i in range(count):
        a, b = corners[i], ends[i]
        if math.dist(a, b) <= TOL_NM:
            return float(a[0]), float(a[1])
        before = corners[i - 1] - a
        after = b - a
        cross = before[0] * after[1] - before[1] * after[0]
        if abs(cross) <= 1e-12 * np.linalg.norm(before) * np.linalg.norm(after) and (
            float(before @ after) > 0.0
        ):
            return float(a[0]), float(a[1])
        others = [j for j in range(i + 2, count) if (j + 1) % count != i]
        if not others:
            continue
        c, d = corners[others], ends[others]
        if np.any(_gap(a, b, c, d) <= TOL_NM):
            return float(a[0]), float(a[1])
    return None


def _gap(a: np.ndarray, b: np.ndarray, c: np.ndarray, d: np.ndarray) -> np.ndarray:
    # The distance between the segment a-b and each segment c-d, zero where they cross.
    import numpy as np

    def side(p: np.ndarray, q: np.ndarray, x: np.ndarray) -> np.ndarray:
        found: np.ndarray = (q[..., 0] - p[..., 0]) * (x[..., 1] - p[..., 1]) - (
            q[..., 1] - p[..., 1]
        ) * (x[..., 0] - p[..., 0])
        return found

    def to_segment(x: np.ndarray, p: np.ndarray, q: np.ndarray) -> np.ndarray:
        span = q - p
        length = np.maximum(np.sum(span * span, axis=-1), 1e-300)
        t = np.clip(np.sum((x - p) * span, axis=-1) / length, 0.0, 1.0)
        found: np.ndarray = np.linalg.norm(p + t[..., None] * span - x, axis=-1)
        return found

    crossing = (side(c, d, a) * side(c, d, b) < 0.0) & (side(a, b, c) * side(a, b, d) < 0.0)
    nearest = np.minimum.reduce(
        [to_segment(a, c, d), to_segment(b, c, d), to_segment(c, a, b), to_segment(d, a, b)]
    )
    return np.where(crossing, 0.0, nearest)


def reservoir_faces(thickness_nm: float, reservoir_radius_nm: float) -> tuple[Shape, Shape]:
    """Return the named half-disc reservoirs ``cis`` and ``trans``, unglued."""
    import netgen.occ as occ

    half = 0.5 * thickness_nm
    radius = reservoir_radius_nm
    reservoirs = []
    for side, sign in (("cis", 1.0), ("trans", -1.0)):
        centre_z = sign * half
        disc = occ.WorkPlane().Circle(0.0, centre_z, radius).Face()
        box = (
            occ.MoveTo(0, centre_z).Rectangle(radius, radius).Face()
            if sign > 0
            else occ.MoveTo(0, centre_z - radius).Rectangle(radius, radius).Face()
        )
        half_disc = disc * box
        half_disc.name = side
        reservoirs.append(half_disc)
    return reservoirs[0], reservoirs[1]


def _polygon_face(points: Sequence[tuple[float, float]], name: str) -> Shape:
    import netgen.occ as occ

    twice_area = sum(
        r0 * z1 - r1 * z0
        for (r0, z0), (r1, z1) in zip(points, [*points[1:], points[0]], strict=True)
    )
    ordered = list(points) if twice_area >= 0.0 else list(reversed(points))
    plane = occ.WorkPlane().MoveTo(*ordered[0])
    for point in ordered[1:]:
        plane = plane.LineTo(*point)
    face = plane.Close().Face()
    face.name = name
    return face


def admitted_names(faces: frozenset[str], midpoint: tuple[float, float]) -> frozenset[str]:
    """Return the names an edge of an idealised pore's region may take, by the faces it bounds.

    Parameters
    ----------
    faces
        The names of the faces the edge bounds.
    midpoint
        The edge's midpoint ``(r, z)`` in nm; one on the axis is ``axis``.
    """
    if abs(midpoint[0]) < TOL_NM:
        return frozenset({"axis"})
    fluids = faces & FLUIDS
    if "membrane" in faces and len(faces) == 2 and fluids:
        return frozenset({"wall", "membrane"})
    if len(faces) == 2 and fluids == faces:
        return frozenset({MOUTH})
    if faces == {"membrane"}:
        return frozenset({"membrane_outer"})
    if len(faces) == 1 and faces <= {"cis", "trans"}:
        return faces
    return frozenset()


def faces_of_edges(shape: Shape) -> list[tuple[Shape, frozenset[str], tuple[float, float]]]:
    """Return each edge of a glued region with the names of the faces it bounds and its midpoint.

    Raises
    ------
    RegionGateError
        If the region's faces are not one each of ``electrolyte``, ``membrane``, ``cis`` and
        ``trans``.
    """
    names = sorted(str(face.name) for face in shape.faces)
    if names != sorted(REGION_FACES):
        raise RegionGateError(
            criterion="pore shape faces",
            measured=f"the faces {', '.join(names) or 'none'}",
            threshold=f"one each of {', '.join(REGION_FACES)}",
            where="in the whole region",
        )
    return edge_faces(shape)


def edge_faces(shape: Shape) -> list[tuple[Shape, frozenset[str], tuple[float, float]]]:
    """Return each edge of a glued shape with the names of the faces it bounds and its midpoint."""
    bounding: dict[Shape, set[str]] = {}
    for face in shape.faces:
        for edge in face.edges:
            bounding.setdefault(edge, set()).add(str(face.name))
    found = []
    for edge in set(shape.edges):
        lower, upper = edge.parameter_interval
        point = edge.Value(0.5 * (lower + upper))
        midpoint = (float(point[0]), float(point[1]))
        found.append((edge, frozenset(bounding.get(edge, set())), midpoint))
    return found


def name_by_faces(faces: frozenset[str], midpoint: tuple[float, float]) -> str | None:
    """Return an edge's name by the faces it bounds, every lumen-membrane seam being ``wall``.

    None where the faces fit no name.

    Parameters
    ----------
    faces
        The names of the faces the edge bounds.
    midpoint
        The edge's midpoint ``(r, z)`` in nm.
    """
    admitted = admitted_names(faces, midpoint)
    if admitted == {"wall", "membrane"}:
        return "wall" if "electrolyte" in faces else "membrane"
    return next(iter(admitted), None)


def name_outline_region(shape: Shape, *, name_mouths: bool = True) -> None:
    """Name every edge of an outline's glued region by the faces it bounds, in place.

    An edge between the lumen and the membrane is ``wall``, and one between a reservoir and the
    membrane ``membrane``.

    Raises
    ------
    RegionGateError
        If the faces are not the four, or an edge bounds faces no name admits: the wall crosses
        itself.
    """
    for edge, faces, midpoint in faces_of_edges(shape):
        name = name_by_faces(faces, midpoint)
        if name is None:
            raise RegionGateError(
                criterion="pore shape edge naming",
                measured=f"an edge of the faces {', '.join(sorted(faces)) or 'none'}",
                threshold="a fitting boundary name, which a simple wall gives",
                where=at_point(*midpoint),
            )
        if name != MOUTH or name_mouths:
            edge.name = name


def outline_region(
    wall_nm: Sequence[tuple[float, float]],
    thickness_nm: float,
    reservoir_radius_nm: float,
    *,
    name_mouths: bool = True,
) -> Shape:
    """Return the glued, named region of a pore whose lumen wall is ``wall_nm``, unmeshed.

    Raises
    ------
    RegionGateError
        If the wall crosses itself, so that the faces or an edge fit no name.
    """
    import netgen.occ as occ

    half = 0.5 * thickness_nm
    wall = [(float(r), float(z)) for r, z in wall_nm]
    lumen = _polygon_face([(0.0, -half), *wall, (0.0, half)], "electrolyte")
    membrane = _polygon_face(
        [*wall, (reservoir_radius_nm, half), (reservoir_radius_nm, -half)], "membrane"
    )
    glued = occ.Glue([lumen, membrane, *reservoir_faces(thickness_nm, reservoir_radius_nm)])
    name_outline_region(glued, name_mouths=name_mouths)
    return glued


EDGE_SAMPLES = 33
"""The points a curved edge is sampled at, its two ends among them."""

CHAIN_TOL_NM = 1e-6
"""How near two edges' ends lie, in nm, where they join."""


def edge_points(edge: Shape) -> list[tuple[float, float]]:
    """Return an edge as points in nm: a straight one's two ends, a curve sampled along it."""
    start, end = edge.start, edge.end
    ends = [(float(start[0]), float(start[1])), (float(end[0]), float(end[1]))]
    length = float(edge.mass)
    if abs(length - math.dist(*ends)) <= 1e-9 * max(length, 1.0):
        return ends
    low, high = edge.parameter_interval
    steps = EDGE_SAMPLES - 1
    values = [edge.Value(low + (high - low) * k / steps) for k in range(EDGE_SAMPLES)]
    return [(float(value[0]), float(value[1])) for value in values]


def _close(a: tuple[float, float], b: tuple[float, float]) -> bool:
    return math.dist(a, b) <= CHAIN_TOL_NM


def edge_lines(shape: Shape, name: str) -> list[list[tuple[float, float]]]:
    """Return the edges named ``name`` chained into lines of points in nm.

    Each line runs from its lower end, the one nearer the axis among equals, and the lines are
    ordered by their first points the same way.
    """
    pieces = [edge_points(edge) for edge in set(shape.edges) if edge.name == name]
    lines = []
    while pieces:
        line = pieces.pop()
        grown = True
        while grown:
            grown = False
            for index, piece in enumerate(pieces):
                if _close(piece[0], line[-1]):
                    line += piece[1:]
                elif _close(piece[-1], line[-1]):
                    line += piece[-2::-1]
                elif _close(piece[-1], line[0]):
                    line = piece[:-1] + line
                elif _close(piece[0], line[0]):
                    line = piece[:0:-1] + line
                else:
                    continue
                pieces.pop(index)
                grown = True
                break
        if (line[-1][1], line[-1][0]) < (line[0][1], line[0][0]):
            line.reverse()
        lines.append(line)
    return sorted(lines, key=lambda line: (line[0][1], line[0][0]))


def face_loop(shape: Shape, name: str) -> list[tuple[float, float]]:
    """Return the boundary of the face ``name`` as one counter-clockwise loop of points in nm.

    The loop starts at its lowest point, the one nearest the axis among equals, and does not
    repeat it at the end.

    Raises
    ------
    RegionGateError
        If the face's edges do not chain into one closed loop.
    """
    (face,) = [each for each in shape.faces if each.name == name]
    pieces = [edge_points(edge) for edge in face.edges]
    loop = pieces.pop(0)
    while pieces:
        for index, piece in enumerate(pieces):
            if _close(piece[0], loop[-1]):
                loop += piece[1:]
            elif _close(piece[-1], loop[-1]):
                loop += piece[-2::-1]
            else:
                continue
            pieces.pop(index)
            break
        else:
            raise RegionGateError(
                criterion="pore shape outline",
                measured=f"the {name} face's edges, which do not chain",
                threshold="one closed loop",
                where=at_point(*loop[-1]),
            )
    if not _close(loop[0], loop[-1]):
        raise RegionGateError(
            criterion="pore shape outline",
            measured=f"the {name} face's loop, open",
            threshold="a closed loop",
            where=at_point(*loop[0]),
        )
    loop.pop()
    twice_area = sum(
        r0 * z1 - r1 * z0 for (r0, z0), (r1, z1) in zip(loop, [*loop[1:], loop[0]], strict=True)
    )
    if twice_area < 0.0:
        loop.reverse()
    first = min(range(len(loop)), key=lambda k: (round(loop[k][1], 9), loop[k][0]))
    return loop[first:] + loop[:first]


def drawn_region(pore: Pore, thickness_nm: float, reservoir_radius_nm: float) -> Shape:
    """Return the region the pore's drawing gives, its faces and edge names checked.

    Raises
    ------
    RegionGateError
        If the faces are not one each of ``electrolyte``, ``membrane``, ``cis`` and ``trans``,
        an edge is unnamed or named what the faces it bounds do not admit, or no edge is
        ``wall``.
    """
    entry = PORE_SHAPES.get(pore.shape)
    if entry.draw is None:
        raise InvalidValueError(
            f"The pore shape {pore.shape!r} hands over no drawing.",
            case_paths=("geometry.pore.shape",),
        )
    shape = entry.draw(
        parameters=numbers_of(pore),
        thickness_nm=thickness_nm,
        reservoir_radius_nm=reservoir_radius_nm,
    )
    walls = 0
    for edge, faces, midpoint in faces_of_edges(shape):
        admitted = admitted_names(faces, midpoint)
        name = edge.name
        if name not in admitted:
            given = "unnamed" if name is None else f"named {name!r}"
            raise RegionGateError(
                criterion=f"pore shape {pore.shape!r} edge naming",
                measured=f"an edge of the faces {', '.join(sorted(faces)) or 'none'} {given}",
                threshold=f"one of {', '.join(sorted(admitted)) or 'no name'}",
                where=at_point(*midpoint),
                case_paths=("geometry.pore.shape",),
            )
        walls += name == "wall"
    if walls == 0:
        raise RegionGateError(
            criterion=f"pore shape {pore.shape!r} edge naming",
            measured="no edge named 'wall'",
            threshold="the lumen's wall named wall",
            where="in the whole region",
            case_paths=("geometry.pore.shape",),
        )
    return shape
