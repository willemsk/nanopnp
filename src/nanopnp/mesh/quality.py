"""Element quality gates: SICN, gamma, and the sign of the Jacobian (VER-10, QR-12)."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING

from nanopnp.core.errors import EXIT_GATE, NanopnpError, numbered

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

    from nanopnp.core.typing import Mesh
    from nanopnp.mesh.adapter import MeshData

QUALITY_FLOOR = 0.3
"""Minimum element quality, on both measures (section 5.2.2, VER-10).

A module constant and not a case field. Adding the knob later is a compatible
change and removing it is not, and a gate a case file can relax is a gate that
gets relaxed to make a bad mesh pass. If a real case ever needs the escape hatch
it is a CLI flag that taints the manifest, not a line in the case.
"""


QUALITY_BINS = 10
"""The quality histogram's bars, each a tenth of the measures' range [0, 1]."""


def in_band(values: np.ndarray, low: float, high: float) -> np.ndarray:
    """Return the mask of ``values`` in ``[low, high)``, closed above where ``high >= 1``."""
    import numpy as np

    values = np.asarray(values)
    return (values >= low) & ((values < high) | ((high >= 1.0) & (values <= high)))


@dataclass(frozen=True)
class QualityHistogram:
    """The bars of one quality measure: their ``edges``, ``counts`` and the count at the floor."""

    edges: np.ndarray
    counts: np.ndarray
    at_or_under_floor: int


def quality_histogram(values: np.ndarray, *, bins: int = QUALITY_BINS) -> QualityHistogram:
    """Count ``values`` into ``bins`` equal bars over [0, 1], each its ``in_band`` members."""
    import numpy as np

    values = np.asarray(values, dtype=np.float64)
    edges = np.arange(bins + 1) / bins
    counts = np.array(
        [int(in_band(values, edges[i], edges[i + 1]).sum()) for i in range(bins)], dtype=np.int64
    )
    return QualityHistogram(
        edges=edges,
        counts=counts,
        at_or_under_floor=int(np.count_nonzero(values <= QUALITY_FLOOR)),
    )


WORST_ELEMENTS = 10
"""How many of the worst elements the workbench lists by default."""


def worst_elements(sicn: np.ndarray, gamma: np.ndarray, n: int = WORST_ELEMENTS) -> np.ndarray:
    """Return the ``n`` elements of least ``min(sicn, gamma)``, worst first, ties by index.

    The gate checks each measure apart, so an element is as bad as its lesser measure.
    """
    import numpy as np

    least = np.minimum(np.asarray(sicn, dtype=np.float64), np.asarray(gamma, dtype=np.float64))
    return np.lexsort((np.arange(least.size), least))[:n]


class MeshQualityError(NanopnpError):
    """A mesh fails a geometric gate, naming the gate, the quantity and where."""

    exit_code = EXIT_GATE

    def __init__(
        self,
        gate: str,
        quantity: str,
        location: str,
        detail: str = "",
        *,
        case_paths: Sequence[str] = (),
        file: str | None = None,
        rule: Sequence[str] = (),
        numbers: Mapping[str, float] | None = None,
    ) -> None:
        self.gate = gate
        self.criterion = gate
        self.numbers = numbered(numbers)
        self.quantity = quantity
        self.location = location
        self.detail = detail
        message = f"The mesh quality gate {gate!r} fails: {quantity} at {location}."
        super().__init__(
            f"{message} {detail}" if detail else message,
            case_paths=case_paths,
            file=file,
            rule=rule,
        )


@dataclass(frozen=True)
class QualityReport:
    """Per-element quality of one mesh, and the extrema a manifest records."""

    element_count: int
    sicn: np.ndarray
    gamma: np.ndarray
    inverted: tuple[int, ...]
    centroids: np.ndarray

    @property
    def min_sicn(self) -> float:
        """Smallest SICN over the mesh."""
        return float(self.sicn.min())

    @property
    def mean_sicn(self) -> float:
        """Mean SICN over the mesh."""
        return float(self.sicn.mean())

    @property
    def min_gamma(self) -> float:
        """Smallest gamma over the mesh."""
        return float(self.gamma.min())

    @property
    def mean_gamma(self) -> float:
        """Mean gamma over the mesh."""
        return float(self.gamma.mean())

    @property
    def worst_sicn_element(self) -> int:
        """Index of the element with the smallest SICN."""
        import numpy as np

        return int(np.argmin(self.sicn))

    @property
    def worst_gamma_element(self) -> int:
        """Index of the element with the smallest gamma."""
        import numpy as np

        return int(np.argmin(self.gamma))

    def centroid(self, element: int) -> tuple[float, ...]:
        """Return the centroid of one element in nm, ``(r, z)`` or ``(x, y, z)``."""
        return tuple(float(value) for value in self.centroids[element])

    def summary(self) -> dict[str, object]:
        """Return the figures the provenance manifest carries."""
        return {
            "elements": self.element_count,
            "min_sicn": self.min_sicn,
            "mean_sicn": self.mean_sicn,
            "min_gamma": self.min_gamma,
            "mean_gamma": self.mean_gamma,
            "inverted": len(self.inverted),
            "floor": QUALITY_FLOOR,
        }


def element_quality(data: MeshData) -> QualityReport:
    """Return the SICN and gamma of every triangle of ``data``.

    A degenerate element scores 0 on both measures rather than dividing by zero.
    """
    import numpy as np

    points = data.vertices[data.triangles]  # (m, 3, 2)
    edge_1 = points[:, 1] - points[:, 0]
    edge_2 = points[:, 2] - points[:, 0]

    # J = A E^-1 with A = [edge_1, edge_2] as columns; E^-1 = [[1, -1/sqrt(3)],
    # [0, 2/sqrt(3)]], so det J = det A * 2/sqrt(3) and the columns of J are
    # edge_1 and (2 * edge_2 - edge_1) / sqrt(3).
    root_three = np.sqrt(3.0)
    det_a = edge_1[:, 0] * edge_2[:, 1] - edge_1[:, 1] * edge_2[:, 0]
    det_j = det_a * 2.0 / root_three
    column_2 = (2.0 * edge_2 - edge_1) / root_three
    frobenius = (edge_1**2).sum(axis=1) + (column_2**2).sum(axis=1)
    with np.errstate(divide="ignore", invalid="ignore"):
        sicn = np.where(frobenius > 0.0, 2.0 * det_j / frobenius, 0.0)

    a = np.linalg.norm(points[:, 1] - points[:, 0], axis=1)
    b = np.linalg.norm(points[:, 2] - points[:, 1], axis=1)
    c = np.linalg.norm(points[:, 0] - points[:, 2], axis=1)
    area = 0.5 * np.abs(det_a)
    semi = 0.5 * (a + b + c)
    denominator = semi * a * b * c
    with np.errstate(divide="ignore", invalid="ignore"):
        gamma = np.where(denominator > 0.0, 8.0 * area**2 / denominator, 0.0)

    return QualityReport(
        element_count=int(data.triangles.shape[0]),
        sicn=np.nan_to_num(sicn),
        gamma=np.nan_to_num(gamma),
        inverted=tuple(int(index) for index in np.flatnonzero(sicn <= 0.0)),
        centroids=points.mean(axis=1),
    )


def inverted_elements(data: MeshData) -> tuple[int, ...]:
    """Return the indices of elements whose Jacobian determinant is not positive."""
    return element_quality(data).inverted


def check_quality(
    data: MeshData, *, floor: float = QUALITY_FLOOR, where: str = "this mesh"
) -> QualityReport:
    """Gate ``data`` on both quality measures and return the report.

    Raises
    ------
    MeshQualityError
        If there is no element, any element is inverted, or either measure falls to or below
        ``floor``.
    """
    return _gate(
        element_quality(data),
        floor=floor,
        where=where,
        axes="r, z",
        # NUM-01
        inverted_detail="An element wound clockwise contributes negative area under the r weight "
        "of the axisymmetric forms, and nothing downstream complains.",
    )


def tetrahedron_quality(vertices: np.ndarray, tetrahedra: np.ndarray) -> QualityReport:
    """Return the SICN and gamma of every straight-sided tetrahedron.

    ``vertices`` is ``(n, 3)`` in nm and ``tetrahedra`` ``(m, 4)`` vertex indices. SICN takes
    the sign of ``det[p0 - p3, p1 - p3, p2 - p3]``. A degenerate element scores 0 on both.
    """
    import numpy as np

    points = np.asarray(vertices, dtype=np.float64)[np.asarray(tetrahedra)]  # (m, 4, 3)
    edges = points[:, :3] - points[:, 3:4]  # rows p0 - p3, p1 - p3, p2 - p3
    # J = A W^-1, A the edges as columns and W those of a unit regular tetrahedron of positive
    # det W, so that SICN = 3 det J / (|J|_F |cof J|_F), since |J^-1|_F = |cof J|_F / |det J|.
    root_three = np.sqrt(3.0)
    regular = np.array(
        [
            [0.0, 0.0, 0.0],
            [0.5, root_three / 2.0, 0.0],
            [1.0, 0.0, 0.0],
            [0.5, root_three / 6.0, np.sqrt(2.0 / 3.0)],
        ]
    )
    regular_inverse = np.linalg.inv((regular[:3] - regular[3]).T)
    jacobian = np.einsum("mki,kj->mij", edges, regular_inverse)
    columns = np.swapaxes(jacobian, 1, 2)
    det_j = np.einsum("mi,mi->m", columns[:, 0], np.cross(columns[:, 1], columns[:, 2]))
    frobenius = np.sqrt((jacobian**2).sum(axis=(1, 2)))
    cofactor = np.sqrt(
        sum(
            (np.cross(columns[:, i], columns[:, j]) ** 2).sum(axis=1)
            for i, j in ((1, 2), (2, 0), (0, 1))
        )
    )
    denominator = frobenius * cofactor
    with np.errstate(divide="ignore", invalid="ignore"):
        sicn = np.where(denominator > 0.0, 3.0 * det_j / denominator, 0.0)

    volume = np.abs(np.einsum("mi,mi->m", edges[:, 0], np.cross(edges[:, 1], edges[:, 2]))) / 6.0
    face_area = sum(
        0.5
        * np.linalg.norm(np.cross(points[:, j] - points[:, i], points[:, k] - points[:, i]), axis=1)
        for i, j, k in ((0, 1, 2), (0, 1, 3), (0, 2, 3), (1, 2, 3))
    )
    products = [
        np.linalg.norm(points[:, i] - points[:, j], axis=1)
        * np.linalg.norm(points[:, m] - points[:, n], axis=1)
        for (i, j), (m, n) in (((0, 1), (2, 3)), ((0, 2), (1, 3)), ((0, 3), (1, 2)))
    ]
    first, second, third = products
    heron = (
        (first + second + third)
        * (first + second - third)
        * (first - second + third)
        * (-first + second + third)
    )
    # gamma = 3 r_in / R_circ with r_in = 3V / sum(A) and R_circ = sqrt(heron) / (24 V).
    denominator = face_area * np.sqrt(np.clip(heron, 0.0, None))
    with np.errstate(divide="ignore", invalid="ignore"):
        gamma = np.where(denominator > 0.0, 216.0 * volume**2 / denominator, 0.0)

    return QualityReport(
        element_count=int(points.shape[0]),
        sicn=np.nan_to_num(sicn),
        gamma=np.nan_to_num(gamma),
        inverted=tuple(int(index) for index in np.flatnonzero(sicn <= 0.0)),
        centroids=points.mean(axis=1),
    )


def check_tetrahedra(
    vertices: np.ndarray,
    tetrahedra: np.ndarray,
    *,
    floor: float = QUALITY_FLOOR,
    where: str = "this mesh",
) -> QualityReport:
    """Gate a tetrahedral mesh on both quality measures and return the report.

    Raises
    ------
    MeshQualityError
        If there is no element, any element is inverted, or either measure falls to or below
        ``floor``.
    """
    return _gate(
        tetrahedron_quality(vertices, tetrahedra),
        floor=floor,
        where=where,
        axes="x, y, z",
        # §5.2.2
        inverted_detail="A tetrahedron with SICN <= 0 is flat or wound against the mesher's "
        "vertex order, and the gate fails it on its own.",
    )


def mesh_tetrahedra(mesh: Mesh, *, where: str = "this mesh") -> tuple[np.ndarray, np.ndarray]:
    """Return the vertices ``(n, 3)`` and zero-based tetrahedra ``(m, 4)`` of a 3D mesh.

    Raises
    ------
    MeshQualityError
        If the mesh has no volume element, or one that is not a four-vertex tetrahedron.
    """
    import numpy as np

    ngmesh = mesh.ngmesh
    vertices = np.array([point.p for point in ngmesh.Points()], dtype=np.float64)
    elements = [[vertex.nr - 1 for vertex in element.vertices] for element in ngmesh.Elements3D()]
    if not elements or any(len(element) != 4 for element in elements):
        raise MeshQualityError(
            gate="tetrahedra",
            quantity=f"{len(elements)} volume element(s), not all four-vertex tetrahedra",
            location=where,
            detail="The gate scores straight-sided tetrahedra of a three-dimensional mesh.",
        )
    return vertices, np.array(elements, dtype=np.int64)


def _gate(
    report: QualityReport, *, floor: float, where: str, axes: str, inverted_detail: str
) -> QualityReport:
    import numpy as np

    if report.element_count == 0:
        raise MeshQualityError(
            gate="element count",
            quantity="0 elements",
            location=where,
            detail="The gate has no element to score, so it cannot pass the mesh.",
        )

    def located(element: int) -> str:
        centre = ", ".join(f"{value:.6g}" for value in report.centroid(element))
        return f"element {element} of {where}, centroid ({axes}) = ({centre}) nm"

    def placed(element: int) -> dict[str, float]:
        centre = report.centroid(element)
        return dict(zip(("r_nm", "z_nm"), centre, strict=True)) if axes == "r, z" else {}

    if report.inverted:
        worst = report.inverted[0]
        raise MeshQualityError(
            gate="inverted element",
            quantity=f"{len(report.inverted)} element(s) with SICN <= 0, first "
            f"{report.sicn[worst]:.6g}",
            location=located(worst),
            detail=inverted_detail,
            numbers={"elements": len(report.inverted), **placed(worst)},
        )
    for name, values in (("minimum SICN", report.sicn), ("minimum gamma", report.gamma)):
        worst = int(np.argmin(values))
        value = float(values[worst])
        if not value > floor:
            raise MeshQualityError(
                gate=name,
                quantity=f"{value:.6g}, at or below the floor of {floor:g}",
                location=located(worst),
                detail=f"The gate requires minimum element quality above {floor:g} on both SICN "
                "and gamma. Refine or re-mesh around that location.",
                rule=("§5.2.2",),
                numbers={"value": value, "floor": floor, **placed(worst)},
            )
    return report


def check_radii(data: MeshData, *, where: str = "this mesh") -> None:
    """Reject a mesh with a vertex at negative radius.

    Raises
    ------
    MeshQualityError
        If any vertex has ``r < 0``.
    """
    import numpy as np

    radii = data.vertices[:, 0]
    if not radii.size or float(radii.min()) >= 0.0:
        return
    worst = int(np.argmin(radii))
    raise MeshQualityError(
        gate="negative radius",
        quantity=f"r = {float(radii[worst]):.6g} nm",
        location=f"vertex {worst} of {where}, (r, z) = "
        f"({float(data.vertices[worst, 0]):.6g}, {float(data.vertices[worst, 1]):.6g}) nm",
        detail="nanopnp solves the half-plane r >= 0. A mesh mirrored about the axis integrates "
        "to negative volume under the r weight.",
        rule=("CON-01", "NUM-01"),
        numbers={"r_nm": float(radii[worst])},
    )
