"""Where a line of constant height crosses a mesh's edges, for an integral over a cross-section."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

__all__ = ["stretches"]


def stretches(starts: np.ndarray, ends: np.ndarray, height: float) -> np.ndarray:
    """Return the stretches of the line z = height between consecutive crossings of the edges.

    Parameters
    ----------
    starts, ends
        ``(k, 2)`` ends of the edges, as (r, z) in nm.
    height
        The line's height, in nm.

    Returns
    -------
    np.ndarray
        ``(n, 2)`` pairs (r_low, r_high) in nm, from the axis outwards.
    """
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
