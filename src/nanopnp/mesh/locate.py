"""Point location on a mesh of linear triangles, by buckets."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

__all__ = ["BARYCENTRIC_TOL", "LOCATE_CHUNK", "locate_points"]

BARYCENTRIC_TOL = 1e-12
"""How far below zero a barycentric coordinate may fall and the point still count as inside.

Lattice nodes on an element edge -- the axis nodes on an axis edge above all --
land within round-off of zero; the lowest-index rule then picks one element.
"""

LOCATE_CHUNK = 2_000_000
"""Candidate (bucket, triangle) and (point, triangle) pairs per vectorised chunk.

A chunk holds one triangle at least, so one triangle over more points exceeds it.
"""


def locate_points(
    vertices_nm: np.ndarray, triangles: np.ndarray, points_nm: np.ndarray, *, cell_nm: float
) -> np.ndarray:
    """Return the lowest-indexed triangle containing each point, or -1.

    Parameters
    ----------
    triangles
        ``(n, 3)`` vertex indices of linear triangles.
    cell_nm
        Bucket size in nm.
    """
    import numpy as np

    points = np.asarray(points_nm, dtype=np.float64).reshape(-1, 2)
    owner = np.full(points.shape[0], np.iinfo(np.int64).max, dtype=np.int64)
    if points.shape[0] == 0:
        return np.full(0, -1, dtype=np.int64)
    bucket = np.rint(points / cell_nm).astype(np.int64)
    low = bucket.min(axis=0)
    high = bucket.max(axis=0)
    shape = high - low + 1
    flat = (bucket[:, 1] - low[1]) * shape[0] + (bucket[:, 0] - low[0])
    order = np.argsort(flat, kind="stable")
    starts = np.searchsorted(flat[order], np.arange(shape[0] * shape[1] + 1))

    corners = vertices_nm[triangles]
    box_low = np.ceil(corners.min(axis=1) / cell_nm - 0.5 - 1e-9).astype(np.int64)
    box_high = np.floor(corners.max(axis=1) / cell_nm + 0.5 + 1e-9).astype(np.int64)
    box_low = np.maximum(box_low, low)
    box_high = np.minimum(box_high, high)
    span = np.maximum(box_high - box_low + 1, 0)
    buckets = span[:, 0] * span[:, 1]
    candidates = np.flatnonzero(buckets > 0)
    # Barycentric maps, once per triangle: lambda_1,2 = T^-1 (p - v0).
    v0 = corners[:, 0]
    jacobian = np.stack([corners[:, 1] - v0, corners[:, 2] - v0], axis=2)
    determinant = jacobian[:, 0, 0] * jacobian[:, 1, 1] - jacobian[:, 0, 1] * jacobian[:, 1, 0]
    inverse = np.empty_like(jacobian)
    inverse[:, 0, 0] = jacobian[:, 1, 1] / determinant
    inverse[:, 0, 1] = -jacobian[:, 0, 1] / determinant
    inverse[:, 1, 0] = -jacobian[:, 1, 0] / determinant
    inverse[:, 1, 1] = jacobian[:, 0, 0] / determinant

    # The points in each triangle's box of buckets, by the table's running sums along both axes:
    # one bucket may hold thousands.
    held = np.zeros((shape[1] + 1, shape[0] + 1), dtype=np.int64)
    held[1:, 1:] = np.diff(starts).reshape(shape[1], shape[0]).cumsum(axis=0).cumsum(axis=1)
    (r0, z0), (r1, z1) = (box_low[candidates] - low).T, (box_high[candidates] - low + 1).T
    within = held[z1, r1] - held[z0, r1] - held[z1, r0] + held[z0, r0]
    work = buckets[candidates] + within
    cumulative = np.cumsum(work)
    begin = 0
    while begin < candidates.size:
        end = int(
            np.searchsorted(
                cumulative,
                cumulative[begin] - work[begin] + LOCATE_CHUNK,
                side="right",
            )
        )
        end = max(end, begin + 1)
        chunk = candidates[begin:end]
        begin = end
        counts = buckets[chunk]
        triangle = np.repeat(chunk, counts)
        offset = np.arange(int(counts.sum())) - np.repeat(np.cumsum(counts) - counts, counts)
        width = span[triangle, 0]
        b_r = box_low[triangle, 0] + offset % width
        b_z = box_low[triangle, 1] + offset // width
        cell = (b_z - low[1]) * shape[0] + (b_r - low[0])
        first, last = starts[cell], starts[cell + 1]
        occupied = last > first
        triangle, first, last = triangle[occupied], first[occupied], last[occupied]
        per = last - first
        triangle = np.repeat(triangle, per)
        slot = np.repeat(first, per) + (
            np.arange(int(per.sum())) - np.repeat(np.cumsum(per) - per, per)
        )
        point = order[slot]
        relative = points[point] - v0[triangle]
        l1 = inverse[triangle, 0, 0] * relative[:, 0] + inverse[triangle, 0, 1] * relative[:, 1]
        l2 = inverse[triangle, 1, 0] * relative[:, 0] + inverse[triangle, 1, 1] * relative[:, 1]
        inside = (
            (l1 >= -BARYCENTRIC_TOL)
            & (l2 >= -BARYCENTRIC_TOL)
            & (1.0 - l1 - l2 >= -BARYCENTRIC_TOL)
        )
        np.minimum.at(owner, point[inside], triangle[inside])
    return np.where(owner == np.iinfo(np.int64).max, -1, owner)
