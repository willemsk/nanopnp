"""A field's integral and average over the pore's cross-sections, z = z₀, about the axis."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING

from nanopnp.post.fields import field_at, field_values

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

    from nanopnp.post.fields import SolutionFields

__all__ = ["SectionValues", "section_values"]

_NM = 1e-9

_GAUSS_POINTS = 4
"""Gauss-Legendre points per stretch: exact for ``f r`` of degree up to 7, a cubic's being 4."""


@dataclass(frozen=True)
class SectionValues:
    """A quantity over each section z = z₀, in SI.

    Parameters
    ----------
    z_nm
        Each section's height.
    area_m2
        The area of each section the quantity's field covers, ``2π ∫ r dr``.
    integral
        ``2π ∫ f r dr`` over that area, in the quantity's unit times m².
    average
        The integral over the area; NaN where the area is zero.
    """

    z_nm: np.ndarray
    area_m2: np.ndarray
    integral: np.ndarray
    average: np.ndarray


def section_values(
    fields: SolutionFields, quantity: str, z_nm: Sequence[float] | np.ndarray
) -> SectionValues:
    """Return a quantity's integral and average over each section z = z₀ the field covers.

    Each section is cut at every crossing of the line with an edge between the corners of the
    quantity's cells, and each stretch between two crossings, within one cell, is integrated by
    four Gauss points read by the field's own basis; a stretch whose midpoint the field does not
    cover, such as one through the solid, is left out.
    """
    import numpy as np

    points_m, cells, _ = field_values(fields, quantity)
    corners_nm = np.asarray(points_m, dtype=np.float64)[np.asarray(cells)[:, :3]] / _NM
    starts = corners_nm.reshape(-1, 2)
    ends = corners_nm[:, [1, 2, 0]].reshape(-1, 2)
    heights = np.atleast_1d(np.asarray(z_nm, dtype=np.float64))
    nodes, weights = np.polynomial.legendre.leggauss(_GAUSS_POINTS)
    spans: list[np.ndarray] = []
    for height in heights:
        spans.append(_stretches(starts, ends, height))
    lower = np.concatenate([span[:, 0] for span in spans]) if spans else np.zeros(0)
    upper = np.concatenate([span[:, 1] for span in spans]) if spans else np.zeros(0)
    owner = np.repeat(np.arange(len(heights)), [len(span) for span in spans])
    middle, half = 0.5 * (lower + upper), 0.5 * (upper - lower)
    r_nm = np.concatenate(
        [middle[:, None] + half[:, None] * nodes[None, :], middle[:, None]], axis=1
    )
    z_of = np.repeat(heights[owner][:, None], _GAUSS_POINTS + 1, axis=1)
    read = np.asarray(field_at(fields, quantity, r_nm, z_of), dtype=np.float64)
    kept = np.isfinite(read[:, -1])
    # 2π ∫ f r dr over a stretch: half its length times Σ wₖ f(rₖ) rₖ, r in metres.
    weighted = half[:, None] * _NM * weights[None, :] * r_nm[:, :-1] * _NM
    pieces = 2.0 * np.pi * np.where(kept, np.sum(weighted * read[:, :-1], axis=1), 0.0)
    areas = 2.0 * np.pi * np.where(kept, np.sum(weighted, axis=1), 0.0)
    integral = np.bincount(owner, weights=pieces, minlength=len(heights))
    area = np.bincount(owner, weights=areas, minlength=len(heights))
    with np.errstate(invalid="ignore", divide="ignore"):
        average = np.where(area > 0.0, integral / np.where(area > 0.0, area, 1.0), np.nan)
    return SectionValues(heights, area, integral, average)


def _stretches(starts: np.ndarray, ends: np.ndarray, height: float) -> np.ndarray:
    # The stretches of the line z = height between consecutive crossings of the cells' edges,
    # each (r_low, r_high) in nm.
    import numpy as np

    z_a, z_b = starts[:, 1] - height, ends[:, 1] - height
    crossing = (z_a * z_b <= 0.0) & (z_a != z_b)
    share = z_a[crossing] / (z_a[crossing] - z_b[crossing])
    r_at = starts[crossing, 0] + share * (ends[crossing, 0] - starts[crossing, 0])
    flat = (z_a == 0.0) & (z_b == 0.0)
    found = np.concatenate([r_at, starts[flat, 0], ends[flat, 0]])
    if found.size < 2:
        return np.zeros((0, 2))
    found = np.sort(found)
    span = float(found[-1] - found[0])
    merged = found[np.concatenate([[True], np.diff(found) > 1e-12 * max(span, 1.0)])]
    return np.column_stack([merged[:-1], merged[1:]])
