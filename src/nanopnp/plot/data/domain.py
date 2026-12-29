"""The arrays of stages 1 to 6: atoms, density sections, the contour, the region and the mesh."""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

from nanopnp.core.errors import InvalidValueError
from nanopnp.core.quantities import DISPLAY
from nanopnp.density.map import PAYLOAD_NAME as DENSITY_PAYLOAD
from nanopnp.density.map import DensityMap
from nanopnp.geometry.outlines import Stage5Region
from nanopnp.geometry.profile import PAYLOAD_NAME as PROFILE_PAYLOAD
from nanopnp.geometry.profile import load_profile
from nanopnp.geometry.region import PAYLOAD_NAME as REGION_PAYLOAD
from nanopnp.geometry.region import read_region
from nanopnp.geometry.shapes import CHAIN_TOL_NM, edge_points
from nanopnp.io.artefact import Artefact, StageInputs
from nanopnp.mesh.adapter import MeshData
from nanopnp.mesh.adapter import read as read_mesh
from nanopnp.mesh.ingest import FLUID_MATERIALS, MESH_PAYLOAD, deployed_mesh
from nanopnp.mesh.quality import QualityReport, element_quality
from nanopnp.post.export import lumen_extent_nm
from nanopnp.structure.ensemble import PAYLOAD_NAME as ENSEMBLE_PAYLOAD
from nanopnp.structure.ensemble import AlignedEnsemble
from nanopnp.symmetry.reduce import PAYLOAD_NAME as REDUCED_PAYLOAD
from nanopnp.symmetry.reduce import ReducedMap

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

    from nanopnp.core.typing import Shape

SICN_FLOOR = 0.3
"""The mesh gate's quality floor, marked on the SICN panel (SPECIFICATION.md NUM-14)."""

MAX_ATOMS_DRAWN = 40000

_NM = 1e-9


def axis_label(name: str, quantity: str) -> str:
    """Return ``name (unit)`` for a quantity of :data:`DISPLAY`."""
    return f"{name} ({DISPLAY[quantity].unit})"


def _payload(artefact: Artefact, key: str) -> Path | None:
    return artefact.payload.get(key)


# --- stage 1 ---------------------------------------------------------------------------------


def atoms_r_z_m(positions_nm: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Return ``(r, z)`` in m of ``(..., 3)`` positions in nm, with ``r = hypot(x, y)``."""
    import numpy as np

    points = np.asarray(positions_nm, dtype=np.float64).reshape(-1, 3)
    return np.hypot(points[:, 0], points[:, 1]) * _NM, points[:, 2] * _NM


def structure_atoms(artefact: Artefact) -> tuple[np.ndarray, np.ndarray] | None:
    """Return the ensemble's atoms as ``(r, z)`` in m, thinned to a drawable count."""
    path = _payload(artefact, ENSEMBLE_PAYLOAD)
    if path is None:
        return None
    r, z = atoms_r_z_m(AlignedEnsemble.read(path).positions_nm)
    stride = max(1, r.size // MAX_ATOMS_DRAWN)
    return r[::stride], z[::stride]


# --- stages 2 and 3 --------------------------------------------------------------------------


def axial_section(
    values: np.ndarray, x_nm: np.ndarray, z_nm: np.ndarray, half_width: int
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return the ``y = 0`` section of a ``[z, y, x]`` map as ``(x, z, values[z, x])``, in m."""
    import numpy as np

    return x_nm * _NM, z_nm * _NM, np.asarray(values[:, half_width, :], dtype=np.float64)


def density_section(artefact: Artefact) -> tuple[np.ndarray, np.ndarray, np.ndarray] | None:
    """Return the density map's axial section, or None without its payload."""
    path = _payload(artefact, DENSITY_PAYLOAD)
    if path is None:
        return None
    density = DensityMap.read(path)
    grid = density.grid
    return axial_section(density.values, grid.axis_nm("x"), grid.axis_nm("z"), grid.half_width)


def reduced_map(artefact: Artefact) -> ReducedMap | None:
    """Return the stage-3 map (axes in nm, as stored), or None without its payload."""
    path = _payload(artefact, REDUCED_PAYLOAD)
    return None if path is None else ReducedMap.read(path)


# --- stages 4 and 5 --------------------------------------------------------------------------


def contour_polygon_m(artefact: Artefact) -> np.ndarray | None:
    """Return the conditioned contour as an ``(n, 2)`` array of ``(r, z)`` in m."""
    path = _payload(artefact, PROFILE_PAYLOAD)
    if path is None:
        return None
    return load_profile(path).as_array() * _NM


@dataclass(frozen=True)
class RegionDrawing:
    """Stage 5's named regions as outlines in m, in the model frame."""

    pore_m: np.ndarray
    membrane_m: np.ndarray
    exclusion_m: np.ndarray | None
    membrane_half_thickness_m: float
    reservoir_radius_m: float
    z_extent_m: tuple[float, float]
    record: Stage5Region


def region_drawing(artefact: Artefact) -> RegionDrawing | None:
    """Return the region record's outlines, or None without its payload."""
    path = _payload(artefact, REGION_PAYLOAD)
    if path is None:
        return None
    record = read_region(path)
    outlines = record.outlines_nm()
    z_low, z_high = outlines.z_extent_nm
    return RegionDrawing(
        pore_m=outlines.pore_nm * _NM,
        membrane_m=outlines.membrane_nm * _NM,
        exclusion_m=None if outlines.exclusion_nm is None else outlines.exclusion_nm * _NM,
        membrane_half_thickness_m=outlines.membrane_half_thickness_nm * _NM,
        reservoir_radius_m=outlines.reservoir_radius_nm * _NM,
        z_extent_m=(z_low * _NM, z_high * _NM),
        record=record,
    )


DOMAIN_ORDER = ("protein", "exclusion", "membrane", "electrolyte")
"""The faces :func:`region_faces` names, in its order: the smallest first, as a pick finds them."""


def _region_shape(record: Stage5Region) -> Shape:
    from nanopnp.geometry.pore import IdealisedRegionRecord
    from nanopnp.geometry.region import RegionRecord, build_region

    if isinstance(record, IdealisedRegionRecord):
        return record.shape(name_mouths=True)
    if isinstance(record, RegionRecord):
        return build_region(record)
    raise InvalidValueError(f"A region record of the type {type(record).__name__} has no shape.")


def region_faces(record: Stage5Region) -> dict[str, list[np.ndarray]]:
    """Return each named face of a stage-5 region as its closed rings in nm, in the model frame.

    The faces are the region's own shape's, as the mesher meshes them, so that a drawing of the
    domains is the region the record measures. The fluid's faces, ``electrolyte``, ``cis`` and
    ``trans``, are one, ``electrolyte``; the ion-exclusion shell is the face ``exclusion``. Each
    ring is an ``(n, 2)`` array whose last point repeats its first, a curve sampled as
    :func:`~nanopnp.geometry.shapes.edge_points` samples it; a face's rings fill it even-odd.
    The names are in :data:`DOMAIN_ORDER`'s order, any other after them.

    Raises
    ------
    InvalidValueError
        If ``record`` is neither of the two region records, or a face's edges do not chain
        into closed rings.
    """
    import numpy as np

    found: dict[str, list[np.ndarray]] = {}
    for face in _region_shape(record).faces:
        name = "electrolyte" if face.name in FLUID_MATERIALS else str(face.name)
        found.setdefault(name, []).extend(
            np.asarray(ring, dtype=np.float64) for ring in _rings_of(face, name)
        )
    order = {name: k for k, name in enumerate(DOMAIN_ORDER)}
    return dict(sorted(found.items(), key=lambda item: order.get(item[0], len(order))))


def _rings_of(face: Shape, name: str) -> list[list[tuple[float, float]]]:
    # A face's edges chained into closed loops, each closed by its first point repeated.
    pieces = [edge_points(edge) for edge in face.edges]
    rings = []
    while pieces:
        ring = pieces.pop(0)
        while not _joined(ring[0], ring[-1]) or len(ring) < 3:
            for index, piece in enumerate(pieces):
                if _joined(piece[0], ring[-1]):
                    ring += piece[1:]
                elif _joined(piece[-1], ring[-1]):
                    ring += piece[-2::-1]
                else:
                    continue
                pieces.pop(index)
                break
            else:
                raise InvalidValueError(
                    f"The region's face {name} has edges that do not chain into closed rings. "
                    "Build the region again."
                )
        ring[-1] = ring[0]
        rings.append(ring)
    return rings


def _joined(a: tuple[float, float], b: tuple[float, float]) -> bool:
    return math.dist(a, b) <= CHAIN_TOL_NM


def region_edges(record: Stage5Region) -> dict[str, np.ndarray]:
    """Return each named boundary of a stage-5 region as ``(k, 2, 2)`` segments in nm.

    The boundaries are the region's own shape's, named as the mesher reads them, so they show
    before a mesh is built.

    Raises
    ------
    InvalidValueError
        If ``record`` is neither of the two region records.
    """
    import numpy as np

    shape = _region_shape(record)
    found: dict[str, list[np.ndarray]] = {}
    for edge in shape.edges:
        if edge.name is None:
            continue
        # A straight edge is its two ends; a curve, as the reservoir's arc, is sampled.
        points = np.array(edge_points(edge))
        found.setdefault(str(edge.name), []).append(np.stack((points[:-1], points[1:]), axis=1))
    return {name: np.concatenate(parts) for name, parts in found.items()}


# --- stage 6 ---------------------------------------------------------------------------------


@dataclass(frozen=True)
class MeshElements:
    """A mesh's vertices in m, its triangles, and per element a size, two qualities and a material.

    Parameters
    ----------
    material
        Each triangle's index into ``materials``.
    """

    vertices_m: np.ndarray
    triangles: np.ndarray
    size_m: np.ndarray
    sicn: np.ndarray
    gamma: np.ndarray
    material: np.ndarray
    materials: tuple[str, ...]
    lumen_nm: tuple[float, float] = (5.0, 10.0)


def element_sizes_m(vertices_nm: np.ndarray, triangles: np.ndarray) -> np.ndarray:
    """Return each triangle's longest edge in m."""
    import numpy as np

    corners = vertices_nm[triangles]
    edges = np.stack(
        [
            np.linalg.norm(corners[:, 1] - corners[:, 0], axis=1),
            np.linalg.norm(corners[:, 2] - corners[:, 1], axis=1),
            np.linalg.norm(corners[:, 0] - corners[:, 2], axis=1),
        ]
    )
    return np.asarray(edges.max(axis=0) * _NM)


def mesh_elements(data: MeshData, quality: QualityReport | None = None) -> MeshElements:
    """Return the per-element size, quality and material of ``data``; quality from ``quality``."""
    report = element_quality(data) if quality is None else quality
    extent = None
    if "wall" in data.boundaries:
        extent = lumen_extent_nm(data.vertices[data.edges_of("wall").ravel()])
    return MeshElements(
        vertices_m=data.vertices * _NM,
        triangles=data.triangles,
        size_m=element_sizes_m(data.vertices, data.triangles),
        sicn=report.sicn,
        gamma=report.gamma,
        material=data.triangle_material,
        materials=data.materials,
        lumen_nm=lumen_window_nm(extent),
    )


def boundary_edges(data: MeshData) -> dict[str, np.ndarray]:
    """Return each boundary group's ``(k, 2, 2)`` segments in nm, by name."""
    return {name: data.vertices[data.edges_of(name)] for name in data.boundaries}


def mesh_of(artefact: Artefact, inputs: StageInputs | None) -> MeshElements | None:
    """Return the mesh a run solves on: deployed with inputs, else the stage-6 payload."""
    if inputs is not None:
        ingested = deployed_mesh(inputs.resolved, artefact, solved=True)
        return mesh_elements(ingested.data, ingested.quality)
    path = _payload(artefact, MESH_PAYLOAD)
    return None if path is None else mesh_elements(read_mesh(path, format="msh41"))


LUMEN_NM = (5.0, 10.0)
"""The ``(r, |z|)`` window of a close-up of the pore, in nm, where the mesh names no pore wall."""

LUMEN_RADII = 2.5
LUMEN_VESTIBULE_RADII = 2.0


def lumen_window_nm(wall_extent_nm: tuple[float, float] | None) -> tuple[float, float]:
    """Return the ``(r, |z|)`` close-up of a pore from its lumen's largest ``r`` and wall's ``|z|``.

    The window reaches 2.5 lumen radii out and two lumen radii past the wall's ends, in nm;
    :data:`LUMEN_NM` where there is no wall.
    """
    if wall_extent_nm is None:
        return LUMEN_NM
    radius, half_length = wall_extent_nm
    return LUMEN_RADII * radius, half_length + LUMEN_VESTIBULE_RADII * radius
