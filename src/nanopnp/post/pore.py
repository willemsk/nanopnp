"""Averages over the pore's inside: ion concentrations, mobile charge and electric potential."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import TYPE_CHECKING

from nanopnp.charge.deposit import triangle_rule
from nanopnp.core.constants import ELEMENTARY_CHARGE, FARADAY
from nanopnp.core.errors import EXIT_CASE, InvalidValueError, NanopnpError
from nanopnp.geometry.region import distance_to_segments
from nanopnp.mesh.adapter import TOL_NM, MeshData
from nanopnp.mesh.primitives import ELECTROLYTE_DOMAINS
from nanopnp.numerics.measures import TWO_PI
from nanopnp.physics.registry import transport_model
from nanopnp.post.stretches import stretches

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

    from nanopnp.core.typing import Expression, Mesh
    from nanopnp.physics.interface import ModelSolution

__all__ = [
    "SECTION_HEIGHTS",
    "WALL",
    "WALL_LAYER_NM",
    "NoPoreError",
    "Peak",
    "PoreAverages",
    "PoreQuadrature",
    "PotentialProfile",
    "check_wall",
    "innermost",
    "peaks",
    "pore_averages",
    "pore_quadrature",
    "radial_potential",
    "radius",
    "water_conductance",
]

WALL = "wall"
"""The boundary that says where the pore is."""

# knowledge/09-comsol-reference-settings/04-physics-settings.md: the layer that the reference
# model counts as the pore's surface.
WALL_LAYER_NM = 0.5
"""How far the wall's layer of the fluid reaches from the wall."""

SECTION_HEIGHTS = 201
"""How many cross-sections the averaged potential is read at."""

PEAK_SHARE = 0.01
"""The smallest prominence of a peak, as a share of the profile's range."""

PEAK_FLOOR_V = 1e-6
"""The smallest prominence of a peak in volts: a profile at equilibrium is round-off."""

_GAUSS_POINTS = 4
"""Gauss-Legendre points per stretch: exact for ``f r`` of degree up to 7."""

_AT_ONCE = 4096
"""The points that one pass compares with every edge of the wall, which bounds its memory."""

_FLUID = re.compile(ELECTROLYTE_DOMAINS)


class NoPoreError(NanopnpError):
    """The mesh does not say where its pore is."""

    exit_code = EXIT_CASE
    rule = ("FR-61",)


@dataclass(frozen=True)
class PoreQuadrature:
    """Points and weights that integrate a field over the pore's inside.

    Parameters
    ----------
    r_nm, z_nm
        Each point, inside one triangle of the mesh.
    weight_nm3
        Each point's volume, ``2πr dA``; they add up to the pore's.
    layer
        Whether each point is within :data:`WALL_LAYER_NM` of the wall.
    """

    r_nm: np.ndarray
    z_nm: np.ndarray
    weight_nm3: np.ndarray
    layer: np.ndarray

    @property
    def volume_nm3(self) -> float:
        """Return the volume of the pore's inside."""
        return float(self.weight_nm3.sum())

    @property
    def layer_nm3(self) -> float:
        """Return the volume of the wall's layer."""
        return float(self.weight_nm3[self.layer].sum())

    def integral(self, values: np.ndarray) -> float:
        """Return the integral over the pore of a field's values at the points, times nm³."""
        return float(self.weight_nm3 @ values)


@dataclass(frozen=True)
class PoreAverages:
    """What the pore's inside holds.

    Parameters
    ----------
    concentrations_M
        Each ion's mean over the pore's volume, by its name.
    charge_e, wall_charge_e, bulk_charge_e
        The ions' charge in the pore, and its parts in the wall's layer and beyond it.
    """

    concentrations_M: dict[str, float]
    charge_e: float
    wall_charge_e: float
    bulk_charge_e: float


@dataclass(frozen=True)
class PotentialProfile:
    """The electric potential averaged over each cross-section, against the grounded electrode."""

    z_nm: np.ndarray
    potential_V: np.ndarray


@dataclass(frozen=True)
class Peak:
    """A local extremum of a profile, high or low, and how far it stands out."""

    z_nm: float
    potential_V: float
    prominence_V: float


def check_wall(data: MeshData) -> None:
    """Refuse a mesh that names no wall, which alone says where its pore is.

    Raises
    ------
    NoPoreError
        If the mesh names no wall.
    """
    if WALL not in data.boundaries:
        raise NoPoreError(
            f"The mesh names no boundary {WALL!r}, so it does not say where its pore is, and no "
            f"average over the pore can be taken. Name the pore's surface {WALL!r} in the mesh, "
            "or leave the pore's averages out of outputs.",
            case_paths=("outputs",),
        )


def _wall_edges(data: MeshData) -> np.ndarray:
    check_wall(data)
    edges: np.ndarray = data.vertices[data.edges_of(WALL)]
    return edges


def _gap(z_nm: float) -> NoPoreError:
    return NoPoreError(
        f"The boundary {WALL!r} does not cross z = {z_nm:.4g} nm, a height between its two ends, "
        f"so the pore has no radius there. Name the pore's whole surface {WALL!r} in the mesh.",
        case_paths=("outputs",),
    )


def radius(data: MeshData, z_nm: np.ndarray) -> np.ndarray:
    """Return the pore's radius at each height, in nm: the wall's innermost crossing there.

    It is NaN at a height that the wall does not cross. The wall's top does not count as crossed.

    Raises
    ------
    NoPoreError
        If the mesh names no wall.
    """
    return innermost(_wall_edges(data), z_nm)


def innermost(edges: np.ndarray, z_nm: np.ndarray) -> np.ndarray:
    """Return the smallest r at which edges cross each height, in nm, and NaN where none does.

    Parameters
    ----------
    edges
        ``(k, 2, 2)`` pairs of ends, as (r, z) in nm. An edge's lower end counts as crossed and
        its upper end does not, so a height that two edges share is crossed once.
    """
    import numpy as np

    heights = np.atleast_1d(np.asarray(z_nm, dtype=np.float64))
    (r0, z0), (r1, z1) = edges[:, 0].T, edges[:, 1].T
    lower, upper = np.minimum(z0, z1), np.maximum(z0, z1)
    slope = (r1 - r0) / np.where(z1 != z0, z1 - z0, 1.0)
    found = np.empty(heights.size)
    for start in range(0, heights.size, _AT_ONCE):
        at = heights[start : start + _AT_ONCE, None]
        crossed = (lower <= at) & (at < upper)
        found[start : start + _AT_ONCE] = np.where(crossed, r0 + (at - z0) * slope, np.inf).min(
            axis=1
        )
    return np.where(np.isfinite(found), found, np.nan)


def pore_quadrature(data: MeshData, *, degree: int = 10) -> PoreQuadrature:
    """Return the points and weights over the pore's inside.

    That is the fluid between the wall's lowest and highest point, nearer the axis than the wall's
    innermost crossing at each height.

    Parameters
    ----------
    degree
        The total degree in r and z, that of ``2πr`` included, that each triangle integrates
        exactly.

    Raises
    ------
    NoPoreError
        If the mesh names no wall, the wall leaves a gap between its ends, or no fluid lies
        inside it.
    """
    import numpy as np

    edges = _wall_edges(data)
    low, high = float(edges[..., 1].min()), float(edges[..., 1].max())
    pieces = _between(data.vertices[data.triangles[_fluid_triangles(data)]], low, high)
    pieces = _cut_at_steps(pieces, edges)
    centres = pieces.mean(axis=1)
    walls = radius(data, centres[:, 1])
    if np.any(np.isnan(walls)):
        raise _gap(float(centres[np.isnan(walls), 1][0]))
    inside = centres[:, 0] < walls
    if not np.any(inside):
        raise NoPoreError(
            f"No fluid lies nearer the axis than the boundary {WALL!r}, so the mesh has no pore "
            "to average over.",
            case_paths=("outputs",),
        )
    pieces, centres = pieces[inside], centres[inside]
    barycentric, weights = triangle_rule(degree)
    points = np.einsum("qk,mkd->mqd", barycentric, pieces)
    side_a, side_b = pieces[:, 1] - pieces[:, 0], pieces[:, 2] - pieces[:, 0]
    areas = 0.5 * np.abs(side_a[:, 0] * side_b[:, 1] - side_a[:, 1] * side_b[:, 0])
    volumes = TWO_PI * points[..., 0] * areas[:, None] * weights[None, :]
    return PoreQuadrature(
        r_nm=points[..., 0].ravel(),
        z_nm=points[..., 1].ravel(),
        weight_nm3=volumes.ravel(),
        layer=_in_layer(pieces, centres, points, edges).ravel(),
    )


def _fluid_triangles(data: MeshData) -> np.ndarray:
    import numpy as np

    fluid = np.array([_FLUID.fullmatch(name) is not None for name in data.materials])
    mask: np.ndarray = fluid[data.triangle_material]
    return mask


def _between(corners: np.ndarray, low: float, high: float) -> np.ndarray:
    # The triangles between two heights, each that a height cuts replaced by its parts inside.
    import numpy as np

    z = corners[..., 1]
    reaches = (z.max(axis=1) > low + TOL_NM) & (z.min(axis=1) < high - TOL_NM)
    whole = reaches & (z.min(axis=1) >= low - TOL_NM) & (z.max(axis=1) <= high + TOL_NM)
    parts = [corners[whole]]
    for triangle in corners[reaches & ~whole]:
        polygon = _above(triangle, low)
        polygon = _above(polygon * (1.0, -1.0), -high) * (1.0, -1.0)
        parts += [polygon[[0, k, k + 1]][None] for k in range(1, len(polygon) - 1)]
    return np.concatenate(parts)


def _cut_at_steps(corners: np.ndarray, edges: np.ndarray) -> np.ndarray:
    # Where the wall turns back over a pocket, its innermost crossing steps at one height, and a
    # triangle of the pocket that spans it lies in the pore on one side of that height alone.
    import numpy as np

    heights = np.unique(edges[..., 1])[1:-1]
    # Each height's crossing from above, and from below by the same rule upside down.
    ends = np.stack([innermost(edges, heights), innermost(edges * (1.0, -1.0), -heights)])
    steps = np.abs(ends[0] - ends[1]) > TOL_NM
    for height, near, far in zip(
        heights[steps], ends.min(axis=0)[steps], ends.max(axis=0)[steps], strict=True
    ):
        r, z = corners[..., 0], corners[..., 1]
        cut = (z.min(axis=1) < height - TOL_NM) & (z.max(axis=1) > height + TOL_NM)
        cut &= (r.max(axis=1) > near) & (r.min(axis=1) < far)
        parts = [corners[~cut]]
        for triangle in corners[cut]:
            for polygon in (
                _above(triangle, height),
                _above(triangle * (1.0, -1.0), -height) * (1.0, -1.0),
            ):
                parts += [polygon[[0, k, k + 1]][None] for k in range(1, len(polygon) - 1)]
        corners = np.concatenate(parts)
    return corners


def _above(polygon: np.ndarray, height: float) -> np.ndarray:
    # A convex polygon's part at or above a height.
    import numpy as np

    kept = []
    for start, end in zip(polygon, np.roll(polygon, -1, axis=0), strict=True):
        if start[1] >= height:
            kept.append(start)
        if (start[1] - height) * (end[1] - height) < 0.0:
            share = (height - start[1]) / (end[1] - start[1])
            kept.append(np.array([start[0] + share * (end[0] - start[0]), height]))
    return np.array(kept).reshape(-1, 2)


def _in_layer(
    pieces: np.ndarray, centres: np.ndarray, points: np.ndarray, edges: np.ndarray
) -> np.ndarray:
    # A point is no farther from its piece's centre than the farthest corner, and its distance to
    # the wall differs from the centre's by no more than that, so only the pieces that may
    # straddle the layer's edge need the distance of each of their points.
    import numpy as np

    reach = np.linalg.norm(pieces - centres[:, None], axis=2).max(axis=1)
    distance = _distance(centres, edges)
    layer = np.repeat((distance <= WALL_LAYER_NM)[:, None], points.shape[1], axis=1)
    straddles = np.abs(distance - WALL_LAYER_NM) <= reach
    exact = _distance(points[straddles].reshape(-1, 2), edges)
    layer[straddles] = (exact <= WALL_LAYER_NM).reshape(-1, points.shape[1])
    return layer


def _distance(points: np.ndarray, edges: np.ndarray) -> np.ndarray:
    import numpy as np

    found = [
        distance_to_segments(points[start : start + _AT_ONCE], edges)
        for start in range(0, len(points), _AT_ONCE)
    ]
    return np.concatenate(found) if found else np.zeros(0)


def _read(field: Expression, mesh: Mesh, r_nm: np.ndarray, z_nm: np.ndarray) -> np.ndarray:
    import numpy as np

    return np.asarray(field(mesh(r_nm, z_nm)), dtype=np.float64).reshape(-1)


def pore_averages(solution: ModelSolution, quadrature: PoreQuadrature) -> PoreAverages:
    """Return each ion's mean concentration in the pore, and the charge that the ions carry there.

    Parameters
    ----------
    quadrature
        :func:`pore_quadrature` of the mesh that the solution was solved on.

    Raises
    ------
    InvalidValueError
        If the solution's model solves no ion transport.
    """
    import numpy as np

    model = transport_model(solution)
    mesh = solution.space.mesh
    density = np.zeros(quadrature.r_nm.size)
    means: dict[str, float] = {}
    for ion in model.electrolyte.species:
        values = _read(solution.concentration(ion.name), mesh, quadrature.r_nm, quadrature.z_nm)
        means[ion.name] = (
            quadrature.integral(values) / quadrature.volume_nm3 * model.scales.concentration_M
        )
        density += ion.valence * values
    # From mol/m³ over nm³ to elementary charges.
    to_e = model.scales.concentration_mol_m3 * FARADAY / ELEMENTARY_CHARGE * 1e-27
    return PoreAverages(
        concentrations_M=means,
        charge_e=quadrature.integral(density) * to_e,
        wall_charge_e=quadrature.integral(np.where(quadrature.layer, density, 0.0)) * to_e,
        bulk_charge_e=quadrature.integral(np.where(quadrature.layer, 0.0, density)) * to_e,
    )


def radial_potential(
    solution: ModelSolution,
    data: MeshData,
    *,
    heights: int = SECTION_HEIGHTS,
    margin_nm: float = 0.0,
) -> PotentialProfile:
    """Return the potential averaged over the pore's cross-sections, ``∫ φ r dr / ∫ r dr``.

    Parameters
    ----------
    data
        The mesh that the solution was solved on.
    heights
        How many equal slices the pore's height is cut into; each is read at its middle.
    margin_nm
        How much of each cross-section to leave out beside the wall.

    Raises
    ------
    NoPoreError
        If the mesh names no wall, or the wall leaves a gap between its ends.
    InvalidValueError
        If fewer than one height is asked for, or the margin leaves nothing of a cross-section.
    """
    import numpy as np

    if heights < 1:
        raise InvalidValueError(f"The number of heights is {heights}. It must be at least 1.")
    edges = _wall_edges(data)
    low, high = float(edges[..., 1].min()), float(edges[..., 1].max())
    z_nm = low + (np.arange(heights) + 0.5) * (high - low) / heights
    walls = radius(data, z_nm)
    if np.any(np.isnan(walls)):
        raise _gap(float(z_nm[np.isnan(walls)][0]))
    limits = walls - margin_nm
    if not (margin_nm >= 0.0 and np.all(limits > 0.0)):
        raise InvalidValueError(
            f"The margin beside the wall is {margin_nm:.4g} nm. It must be 0 or more, and less "
            f"than the pore's smallest radius, {float(walls.min()):.4g} nm.",
            rule=("FR-61",),
        )
    corners = data.vertices[data.triangles[_fluid_triangles(data)]]
    starts, ends = corners.reshape(-1, 2), corners[:, [1, 2, 0]].reshape(-1, 2)
    spans = [stretches(starts, ends, float(z)) for z in z_nm]
    owner = np.repeat(np.arange(heights), [len(span) for span in spans])
    inner, outer = np.concatenate(spans).T
    outer = np.minimum(outer, limits[owner])
    held = outer > inner
    owner, inner, outer = owner[held], inner[held], outer[held]

    mesh = solution.space.mesh
    middle, half = 0.5 * (inner + outer), 0.5 * (outer - inner)
    fluid = _read(
        mesh.MaterialCF({ELECTROLYTE_DOMAINS: 1.0}, default=0.0), mesh, middle, z_nm[owner]
    )
    # A body on the axis is no part of the pore's inside.
    kept = fluid > 0.5
    owner, middle, half = owner[kept], middle[kept], half[kept]
    nodes, shares = np.polynomial.legendre.leggauss(_GAUSS_POINTS)
    r_nm = middle[:, None] + half[:, None] * nodes[None, :]
    weight = half[:, None] * shares[None, :] * r_nm
    values = _read(
        solution.potential, mesh, r_nm.ravel(), np.repeat(z_nm[owner], _GAUSS_POINTS)
    ).reshape(r_nm.shape)
    integral = np.bincount(owner, weights=(weight * values).sum(axis=1), minlength=heights)
    area = np.bincount(owner, weights=weight.sum(axis=1), minlength=heights)
    return PotentialProfile(z_nm, integral / area * solution.model.scales.potential_V)


def peaks(profile: PotentialProfile) -> tuple[Peak, ...]:
    """Return a profile's local extrema, high and low, from the lowest height upwards.

    One whose prominence is under :data:`PEAK_SHARE` of the profile's range or under
    :data:`PEAK_FLOOR_V` is left out, as is an end of the profile.
    """
    import numpy as np
    from scipy.signal import find_peaks

    values = profile.potential_V
    least = max(PEAK_SHARE * float(np.ptp(values)), PEAK_FLOOR_V)
    found: list[Peak] = []
    for sign in (1.0, -1.0):
        at, properties = find_peaks(sign * values, prominence=least)
        found += [
            Peak(float(profile.z_nm[k]), float(values[k]), float(prominence))
            for k, prominence in zip(at, properties["prominences"], strict=True)
        ]
    return tuple(sorted(found, key=lambda peak: peak.z_nm))


def water_conductance(flow_m3_s: float, bias_V: float) -> float | None:
    """Return the water flow over the bias, in m³/(V s); None at zero bias, where it has none."""
    return None if bias_V == 0.0 else flow_m3_s / bias_V
