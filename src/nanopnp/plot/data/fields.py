"""A solution's fields: sampled, cut, revolved and averaged over sections."""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING

from nanopnp.core.errors import InvalidValueError
from nanopnp.io.results import Cut
from nanopnp.plot.data.domain import _NM, MeshElements, lumen_window_nm
from nanopnp.post.fields import Window, field_at, field_unit, field_values
from nanopnp.post.streamlines import Streamlines, trace

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

    from nanopnp.post.fields import SolutionFields

_MOLAR_SUFFIX = "_mol_m3"

CUTLINE_POINTS = 400


def field_menu(fields: SolutionFields, *, radial: bool = True) -> dict[str, str]:
    """Return the fields the solve holds, by label, in the panels' quantity names.

    A model without flow offers neither velocity nor pressure.
    """
    held = {*fields.whole[2], *fields.fluid[2]}
    menu = {"potential φ": "potential"} if "phi_V" in held else {}
    concentrations = sorted(key for key in held if key.endswith(_MOLAR_SUFFIX))
    menu.update(
        {f"{key.removesuffix(_MOLAR_SUFFIX)} against the bulk": key for key in concentrations}
    )
    if "u_m_s" in held:
        menu["axial velocity u_z"] = "u_z"
        if radial:
            menu["radial velocity u_r"] = "u_r"
    if "p_Pa" in held:
        menu["pressure p"] = "p_Pa"
    return menu


def fluid_outline_nm(fields: SolutionFields) -> np.ndarray:
    """Return the fluid's boundary off the axis as segments, rows ``(r0, z0, r1, z1)`` in nm.

    An edge of the fluid's cells that only one cell holds bounds the fluid: the pore's wall, the
    membrane's faces and the box. The axis is a boundary of the mesh, not of the fluid.
    """
    import numpy as np

    points_m, cells, _ = fields.fluid
    points_nm = np.asarray(points_m, dtype=np.float64)[:, :2] * 1e9
    corners = np.asarray(cells, dtype=np.int64)[:, :3]
    edges = np.sort(
        np.concatenate([corners[:, [0, 1]], corners[:, [1, 2]], corners[:, [2, 0]]]), axis=1
    )
    unique, counts = np.unique(edges, axis=0, return_counts=True)
    bounding = unique[counts == 1]
    ends = points_nm[bounding]
    # Each end on the axis to a thousandth of the smallest edge: the axis is not drawn.
    tolerance = 1e-3 * float(np.min(np.linalg.norm(ends[:, 1] - ends[:, 0], axis=1)))
    on_axis = (np.abs(ends[:, 0, 0]) <= tolerance) & (np.abs(ends[:, 1, 0]) <= tolerance)
    segments: np.ndarray = ends[~on_axis].reshape(-1, 4)
    return segments


ARROWS_ACROSS = 24
"""The arrows a map draws along its window's shorter side."""


@dataclass(frozen=True)
class Arrows:
    """A vector field read at the centres of square cells over a window.

    Parameters
    ----------
    r_nm, z_nm
        Each arrow's point.
    v_r, v_z
        The vector's two components there, in SI.
    """

    r_nm: np.ndarray
    z_nm: np.ndarray
    v_r: np.ndarray
    v_z: np.ndarray


def field_arrows(
    fields: SolutionFields,
    vector: str,
    window_nm: tuple[float, float, float, float],
    across: int = ARROWS_ACROSS,
) -> Arrows:
    """Return a vector field at the centres of square cells over ``(r0, r1, z0, z1)`` in nm.

    ``across`` cells span the window's shorter side, and the grid is centred on the longer one.
    Each component is the located read of the field at the point; a point where either reads
    NaN, outside the set the field is solved on, gives no arrow.
    """
    import numpy as np

    r0, r1, z0, z1 = window_nm
    side = min(r1 - r0, z1 - z0) / across
    counts = [max(1, int(np.floor(span / side + 1e-9))) for span in (r1 - r0, z1 - z0)]
    centres = [
        low + 0.5 * (span - count * side) + side * (np.arange(count) + 0.5)
        for low, span, count in ((r0, r1 - r0, counts[0]), (z0, z1 - z0, counts[1]))
    ]
    r_nm, z_nm = (grid.ravel() for grid in np.meshgrid(*centres, indexing="xy"))
    located = fields.locate(r_nm, z_nm)
    v_r, v_z = located.read(vector, 0), located.read(vector, 1)
    kept = np.isfinite(v_r) & np.isfinite(v_z)
    return Arrows(r_nm[kept], z_nm[kept], v_r[kept], v_z[kept])


def field_streamlines(
    fields: SolutionFields, vector: str, window_nm: tuple[float, float, float, float]
) -> Streamlines:
    """Return a vector field's streamlines over ``(r0, r1, z0, z1)`` in nm, as a map draws them.

    The field is read where each step lands by the located read, NaN outside the set it is
    solved on, where a line stops; each step is within a ten-thousandth of the window's shorter
    side.
    """

    def direction(r_nm: np.ndarray, z_nm: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        located = fields.locate(r_nm, z_nm)
        return located.read(vector, 0), located.read(vector, 1)

    return trace(direction, window_nm)


@dataclass(frozen=True)
class RevolvedSurface:
    """Triangles in 3D, in nm, with a value at each point or none."""

    points: np.ndarray
    triangles: np.ndarray
    values: np.ndarray | None


@dataclass(frozen=True)
class Revolved:
    """A map revolved about the axis: its two cut faces, and the fluid's boundary swept between.

    Parameters
    ----------
    faces
        The map's nodes at 0° and at the sweep's end, with its triangles and values.
    shell
        The outline swept through the angle in bands, with no value.
    """

    faces: RevolvedSurface
    shell: RevolvedSurface


def revolved(
    points_nm: np.ndarray,
    triangles: np.ndarray,
    values: np.ndarray,
    outline_nm: np.ndarray,
    sweep_deg: float = 270.0,
    steps: int = 48,
) -> Revolved:
    """Return a map, ``(r, z)`` nodes in nm with its triangles, revolved about the axis.

    A point ``(r, z)`` at the angle θ is ``(r cos θ, r sin θ, z)``. The faces hold the map at 0°
    and at ``sweep_deg``; the shell sweeps each outline segment, a row ``(r0, z0, r1, z1)``,
    through ``sweep_deg`` in ``steps`` bands of two triangles each.
    """
    import numpy as np

    points = np.asarray(points_nm, dtype=np.float64)[:, :2]
    cells = np.asarray(triangles, dtype=np.int64)
    angle = np.deg2rad(sweep_deg)

    def turned(r: np.ndarray, z: np.ndarray, theta: np.ndarray) -> np.ndarray:
        r, z, theta = np.broadcast_arrays(r, z, theta)
        return np.stack([r * np.cos(theta), r * np.sin(theta), z], axis=-1)

    count = len(points)
    faces = RevolvedSurface(
        np.concatenate(
            [
                turned(points[:, 0], points[:, 1], np.zeros(count)),
                turned(points[:, 0], points[:, 1], np.full(count, angle)),
            ]
        ),
        np.concatenate([cells, cells + count]),
        np.concatenate([np.asarray(values, dtype=np.float64)] * 2),
    )
    segments = np.asarray(outline_nm, dtype=np.float64).reshape(-1, 4)
    ends = segments.reshape(-1, 2, 2)  # (segment, end, (r, z))
    thetas = angle * np.arange(steps + 1) / steps
    # (segment, step, end, xyz): each index is ((segment * (steps + 1)) + step) * 2 + end.
    rings = turned(ends[:, None, :, 0], ends[:, None, :, 1], thetas[None, :, None])
    index = np.arange(len(ends) * (steps + 1) * 2).reshape(len(ends), steps + 1, 2)
    a, b = index[:, :-1, 0], index[:, :-1, 1]
    c, d = index[:, 1:, 1], index[:, 1:, 0]
    bands = np.concatenate(
        [np.stack([a, b, c], axis=-1).reshape(-1, 3), np.stack([a, c, d], axis=-1).reshape(-1, 3)]
    )
    shell = RevolvedSurface(rings.reshape(-1, 3), bands, None)
    return Revolved(faces, shell)


def cell_materials(points_nm: np.ndarray, cells: np.ndarray, mesh: MeshElements) -> np.ndarray:
    """Return each cell's material, an index into ``mesh.materials``.

    A cell's corners, its first three nodes, are the vertices of one of the mesh's elements: the
    cell takes the material of the element whose centroid is nearest its own.
    """
    import numpy as np
    from scipy.spatial import KDTree

    points = np.asarray(points_nm, dtype=np.float64)[:, :2]
    centres = points[np.asarray(cells, dtype=np.int64)[:, :3]].mean(axis=1)
    vertices = np.asarray(mesh.vertices_m, dtype=np.float64)[:, :2] / _NM
    elements = vertices[np.asarray(mesh.triangles, dtype=np.int64)].mean(axis=1)
    _, nearest = KDTree(elements).query(centres)
    found: np.ndarray = np.asarray(mesh.material, dtype=np.int64)[nearest]
    return found


def fields_lumen_nm(fields: SolutionFields) -> tuple[float, float]:
    """Return the ``(r, |z|)`` close-up of the pore that solved ``fields``, in nm."""
    return lumen_window_nm(fields.wall_extent_nm)


def sampled(
    fields: SolutionFields, quantity: str, r_nm: np.ndarray, z_nm: np.ndarray
) -> np.ndarray:
    """Return one field at the points ``(r_nm, z_nm)``, NaN outside the field's domain."""
    return field_at(fields, quantity, r_nm, z_nm)


def axial_cutline(
    fields: SolutionFields, quantity: str, *, r_nm: float = 0.0, z_nm: np.ndarray | None = None
) -> tuple[np.ndarray, np.ndarray]:
    """Return ``(z_nm, values)`` along the line ``r = r_nm``, NaN outside the field's domain.

    ``z_nm`` defaults to :data:`CUTLINE_POINTS` points over the field's axial extent.
    """
    import numpy as np

    if z_nm is None:
        points = field_values(fields, quantity)[0]
        z_nm = np.linspace(points[:, 1].min() / _NM, points[:, 1].max() / _NM, CUTLINE_POINTS)
    z = np.asarray(z_nm, dtype=np.float64)
    return z, sampled(fields, quantity, np.full_like(z, r_nm), z)


def axial_cuts(
    runs: Sequence[SolutionFields],
    quantity: str,
    *,
    r_nm: float,
    window_nm: tuple[float, float, float, float] | None = None,
) -> tuple[np.ndarray, tuple[np.ndarray, ...]]:
    """Return ``(z_nm, values)`` along ``r = r_nm`` for several runs, a row of values per run.

    The :data:`CUTLINE_POINTS` samples span the z every run's whole domain and the window,
    ``(r0, r1, z0, z1)`` in nm, share; a point outside a run's domain is NaN.
    """
    import numpy as np

    lows, highs = [], []
    for fields in runs:
        z_of = np.asarray(fields.whole[0], dtype=np.float64)[:, 1] * 1e9
        lows.append(float(z_of.min()))
        highs.append(float(z_of.max()))
    if window_nm is not None:
        lows.append(window_nm[2])
        highs.append(window_nm[3])
    z_nm = np.linspace(max(lows), min(highs), CUTLINE_POINTS)
    return z_nm, tuple(axial_cutline(fields, quantity, r_nm=r_nm, z_nm=z_nm)[1] for fields in runs)


def radial_cutline(
    fields: SolutionFields, quantity: str, *, z_nm: float = 0.0, r_nm: np.ndarray | None = None
) -> tuple[np.ndarray, np.ndarray]:
    """Return ``(r_nm, values)`` along the line ``z = z_nm``, NaN outside the field's domain.

    ``r_nm`` defaults to :data:`CUTLINE_POINTS` points from the axis to the field's outer edge.
    """
    import numpy as np

    if r_nm is None:
        points = field_values(fields, quantity)[0]
        r_nm = np.linspace(0.0, points[:, 0].max() / _NM, CUTLINE_POINTS)
    r = np.asarray(r_nm, dtype=np.float64)
    return r, sampled(fields, quantity, r, np.full_like(r, z_nm))


def segment_cutline(
    fields: SolutionFields,
    quantity: str,
    ends_nm: tuple[tuple[float, float], tuple[float, float]],
    points: int = CUTLINE_POINTS,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Return ``(s_nm, r_nm, z_nm, values)`` along the segment between two ``(r, z)`` ends in nm.

    ``s_nm`` is each sample's distance from the first end; a sample outside the field's domain
    is NaN.
    """
    import numpy as np

    (r0, z0), (r1, z1) = ends_nm
    length = math.hypot(r1 - r0, z1 - z0)
    s = np.linspace(0.0, length, points)
    share = s / length if length > 0.0 else np.zeros_like(s)
    r = r0 + share * (r1 - r0)
    z = z0 + share * (z1 - z0)
    return s, r, z, sampled(fields, quantity, r, z)


def cut_samples(
    runs: Sequence[SolutionFields],
    quantity: str,
    cut: Cut,
    window_nm: tuple[float, float, float, float] | None = None,
) -> tuple[np.ndarray, tuple[np.ndarray, ...]]:
    """Return ``(along_nm, values)`` along a cut for several runs, a row of SI values per run.

    A cut along ``r`` is sampled along z over the z every run's domain and the window share; one
    along ``z`` along r from the axis to the widest run's edge; one between two points along its
    distance from the first end. A sample outside a run's domain is NaN.
    """
    import numpy as np

    if cut.axis == "points":
        if cut.ends_nm is None:  # pragma: no cover - the results file refuses it
            raise InvalidValueError(f"The cut {cut.id} names no ends.")
        found = [segment_cutline(fields, quantity, cut.ends_nm) for fields in runs]
        along = found[0][0] if found else np.zeros(0)
        return along, tuple(each[3] for each in found)
    at = 0.0 if cut.at_nm is None else cut.at_nm
    if cut.axis == "r":
        return axial_cuts(runs, quantity, r_nm=at, window_nm=window_nm)
    edge = max(float(np.max(field_values(fields, quantity)[0][:, 0])) for fields in runs)
    along = np.linspace(0.0, edge / _NM, CUTLINE_POINTS)
    return along, tuple(radial_cutline(fields, quantity, z_nm=at, r_nm=along)[1] for fields in runs)


SECTION_SAMPLES = 200
"""How many sections a section plot reads, evenly over a field's axial extent."""

_SAMPLED_SUM_UNITS = ("A/m²", "m/s")
# A current density's and a velocity's integral over a section is a sum of the sampled field,
# not the current or the flow (NUM-23; RUL-7.05-5).


def section_words(quantity: str, measure: str) -> str:
    """Return what a section plot's axis says after its quantity's name, as ``, average over it``.

    An average is over the section's area; an integral of a current density or a velocity is a
    sum of the sampled field over the section, which is not the run's current or flow.
    """
    if measure == "average":
        return ", section average"
    if field_unit(quantity) in _SAMPLED_SUM_UNITS:
        return ", section sum of samples"
    return ", section integral"


def section_heights_nm(
    fields: SolutionFields, quantity: str, count: int = SECTION_SAMPLES
) -> np.ndarray:
    """Return ``count`` heights at the middles of even steps over a field's axial extent, in nm."""
    import numpy as np

    z_nm = field_values(fields, quantity)[0][:, 1] / _NM
    low, high = float(z_nm.min()), float(z_nm.max())
    return low + (np.arange(count) + 0.5) * (high - low) / count


def pore_window(*fields: SolutionFields) -> Window:
    """Return the close-up of the pore that holds each run's: ``(0, r, -z, z)`` in nm."""
    windows = [fields_lumen_nm(one) for one in fields]
    r_nm = max(r for r, _ in windows)
    z_nm = max(z for _, z in windows)
    return (0.0, r_nm, -z_nm, z_nm)
