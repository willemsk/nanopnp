"""The region's edges and faces as a graph, and the measures and checks taken on it."""

from __future__ import annotations

import math
from collections import Counter
from collections.abc import Mapping
from dataclasses import dataclass, replace
from typing import TYPE_CHECKING, Literal

from nanopnp.core.errors import worded
from nanopnp.geometry.gate import RegionGateError, at_point
from nanopnp.geometry.region.faces import EXCLUSION, _curve_midpoint, _endpoints
from nanopnp.geometry.region.record import RegionRecord
from nanopnp.geometry.tolerance import ARC_RTOL, TOL_NM

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.core.typing import Shape


def measure(shape: Shape) -> tuple[dict[str, float], dict[str, int]]:
    """Return each domain's area and each boundary name's count of unique edges."""
    areas = {str(face.name): float(face.mass) for face in shape.faces}
    counts = Counter(str(edge.name) for edge in set(shape.edges))
    return dict(sorted(areas.items())), dict(sorted(counts.items()))


GRAPH_AREA_RTOL = 1e-9


@dataclass(frozen=True)
class GraphEdge:
    """One edge of a :class:`RegionGraph`: its name, its end vertices and its kind."""

    name: str
    start: int
    end: int
    kind: Literal["segment", "arc"]


@dataclass(frozen=True)
class RegionGraph:
    """The glued, named region as vertices, edges and faces."""

    vertices: tuple[tuple[float, float], ...]
    edges: tuple[GraphEdge, ...]
    faces: Mapping[str, tuple[int, ...]]
    reservoir_radius_nm: float

    def walk(self, signed: int) -> tuple[int, int]:
        """Return the start and end vertex of a signed edge index as a loop walks it."""
        edge = self.edges[~signed if signed < 0 else signed]
        return (edge.end, edge.start) if signed < 0 else (edge.start, edge.end)

    def length(self, index: int) -> float:
        """Return edge ``index``'s length along its curve, in nm."""
        edge = self.edges[index]
        (r0, z0), (r1, z1) = self.vertices[edge.start], self.vertices[edge.end]
        if edge.kind == "segment":
            return math.hypot(r1 - r0, z1 - z0)
        return self.reservoir_radius_nm * abs(_arc_angle((r0, z0), (r1, z1)))

    def area(self, face: str) -> float:
        """Return a face's area in closed form, in nm^2; positive for a counter-clockwise loop."""
        total = 0.0
        for signed in self.faces[face]:
            start, end = self.walk(signed)
            a, b = self.vertices[start], self.vertices[end]
            if self.edges[~signed if signed < 0 else signed].kind == "segment":
                total += 0.5 * (a[0] * b[1] - a[1] * b[0])
            else:
                total += 0.5 * self.reservoir_radius_nm**2 * _arc_angle(a, b)
        return total

    def edge_counts(self) -> dict[str, int]:
        """Return each boundary name's count of edges, as :func:`measure` counts them."""
        return dict(sorted(Counter(edge.name for edge in self.edges).items()))


def _arc_angle(a: tuple[float, float], b: tuple[float, float]) -> float:
    return math.atan2(a[0] * b[1] - a[1] * b[0], a[0] * b[0] + a[1] * b[1])


def _classify_edge(
    edge: Shape, start: tuple[float, float], end: tuple[float, float], radius_nm: float
) -> Literal["segment", "arc"]:
    r_mid, z_mid = _curve_midpoint(edge)
    dr, dz = end[0] - start[0], end[1] - start[1]
    chord = math.hypot(dr, dz)
    off_chord = abs(dr * (z_mid - start[1]) - dz * (r_mid - start[0])) / max(chord, TOL_NM)
    if off_chord < ARC_RTOL * max(1.0, chord):
        return "segment"
    tolerance = ARC_RTOL * radius_nm
    on_circle = all(
        abs(math.hypot(*point) - radius_nm) < tolerance for point in (start, end, (r_mid, z_mid))
    )
    shorter = r_mid * (start[0] + end[0]) + z_mid * (start[1] + end[1]) > 0.0
    if on_circle and shorter:
        return "arc"
    raise RegionGateError(
        criterion="edge geometry",
        measured=f"the edge {str(edge.name)!r} has its midpoint {off_chord:.3e} nm off its chord",
        threshold=f"a segment or the shorter reservoir arc, radius {radius_nm:g} nm",
        where=at_point(r_mid, z_mid),
    )


def _chain(graph_edges: list[GraphEdge], ids: list[int], name: str) -> list[int]:
    remaining = list(ids[1:])
    loop = [ids[0]]
    first, current = graph_edges[ids[0]].start, graph_edges[ids[0]].end
    while remaining:
        following = next(
            (i for i in remaining if current in (graph_edges[i].start, graph_edges[i].end)), None
        )
        if following is None:
            raise RegionGateError(
                criterion=f"{name} boundary",
                measured=f"{len(remaining)} of its edges not reachable along one loop",
                threshold="one closed loop",
                where=f"from the vertex the chain stopped at, index {current}",
            )
        remaining.remove(following)
        edge = graph_edges[following]
        if edge.start == current:
            loop.append(following)
            current = edge.end
        else:
            loop.append(~following)
            current = edge.start
    if current != first:
        raise RegionGateError(
            criterion=f"{name} boundary",
            measured="an open loop",
            threshold="one closed loop",
            where=f"ending at vertex {current}",
        )
    return loop


def region_graph(shape: Shape, record: RegionRecord) -> RegionGraph:
    """Read the glued, named region into a :class:`RegionGraph`.

    Raises
    ------
    RegionGateError
        If the graph's edge counts or face areas are not the record's.
    """
    radius = record.reservoir_radius_nm
    vertex_index: dict[Shape, int] = {}
    vertices: list[tuple[float, float]] = []
    for vertex in shape.vertices:
        if vertex not in vertex_index:
            point = vertex.p
            vertex_index[vertex] = len(vertices)
            vertices.append((float(point[0]), float(point[1])))

    edge_index: dict[Shape, int] = {}
    edges: list[GraphEdge] = []
    for edge in shape.edges:
        if edge in edge_index:
            continue
        ends = list(edge.vertices)
        start, end = vertex_index[ends[0]], vertex_index[ends[-1]]
        kind = _classify_edge(edge, vertices[start], vertices[end], radius)
        edge_index[edge] = len(edges)
        edges.append(GraphEdge(name=str(edge.name), start=start, end=end, kind=kind))

    faces: dict[str, tuple[int, ...]] = {}
    for face in shape.faces:
        name = str(face.name)
        ids = sorted({edge_index[edge] for edge in face.edges})
        faces[name] = tuple(_chain(edges, ids, name))
    unoriented = RegionGraph(
        vertices=tuple(vertices), edges=tuple(edges), faces=faces, reservoir_radius_nm=radius
    )
    graph = replace(
        unoriented,
        faces={
            name: tuple(~signed for signed in reversed(loop))
            if unoriented.area(name) < 0.0
            else loop
            for name, loop in faces.items()
        },
    )

    if graph.edge_counts() != dict(sorted(record.edge_counts.items())):
        raise RegionGateError(
            criterion="graph edge counts",
            measured=worded(graph.edge_counts()),
            threshold=f"the record's {worded(dict(sorted(record.edge_counts.items())))}",
            where="over the whole region",
        )
    for name, expected in sorted(record.face_areas_nm2.items()):
        found = graph.area(name) if name in faces else 0.0
        if not abs(found - expected) <= GRAPH_AREA_RTOL * abs(expected):
            raise RegionGateError(
                criterion="graph face area",
                measured=f"{name} {found:.12g} nm^2, {found / expected - 1.0:+.3e} relative",
                threshold=f"the record's {expected:.12g} nm^2, to {GRAPH_AREA_RTOL:g} relative",
                where=f"on the {name} face",
            )
    return graph


def _membrane_surface(shape: Shape) -> list[Shape]:
    if not any(face.name == EXCLUSION for face in shape.faces):
        return [edge for edge in shape.edges if edge.name == "membrane"]
    edges_of: dict[str, set[Shape]] = {}
    for face in shape.faces:
        edges_of.setdefault(str(face.name), set()).update(face.edges)
    fluid_side = edges_of.get("electrolyte", set()) | edges_of.get(EXCLUSION, set())
    return [
        edge
        for edge in edges_of.get("membrane", set())
        if edge in fluid_side and edge not in edges_of.get("protein", set())
    ]


def membrane_radii(shape: Shape, half_thickness_nm: float) -> tuple[float, float]:
    """Return the innermost radius the membrane's fluid-side surface reaches on each plane."""
    surface = _membrane_surface(shape)
    found: list[float] = []
    for plane, label in ((-half_thickness_nm, "trans"), (half_thickness_nm, "cis")):
        radii = [
            point[0]
            for edge in surface
            for point in _endpoints(edge)
            if abs(point[1] - plane) < TOL_NM
        ]
        if not radii:
            raise RegionGateError(
                criterion="membrane junction",
                measured=f"no membrane boundary on the {label} plane",
                threshold="one membrane boundary",
                where=f"at z = {plane:+.4f} nm",
            )
        found.append(min(radii))
    return found[0], found[1]


def check_junction(record: RegionRecord, shape: Shape) -> None:
    """Abort unless the membrane meets the body at ``r2`` on both planes."""
    half = record.membrane.half_thickness_nm
    assembled = membrane_radii(shape, half)
    for (label, plane), radius in zip((("trans", -half), ("cis", half)), assembled, strict=True):
        expected = record.junction_nm[label]
        if not abs(radius - expected) <= TOL_NM:
            raise RegionGateError(
                criterion="membrane junction",
                measured=f"the {label} plane's membrane ends {radius - expected:+.3e} nm "
                f"from r2 = {expected:.9f} nm",
                threshold=f"an offset of at most {TOL_NM:g} nm",
                where=at_point(radius, plane),
            )
