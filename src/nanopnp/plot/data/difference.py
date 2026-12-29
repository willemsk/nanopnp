"""The difference of two runs' fields, on the grid of their fluids' overlap."""

from __future__ import annotations

import dataclasses
import math
from collections.abc import Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING

from nanopnp.core.errors import InvalidValueError
from nanopnp.plot.data.fields import pore_window
from nanopnp.post.fields import FieldDifference, Window, field_difference_at, fluid_box_nm

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

    from nanopnp.post.fields import SolutionFields

DIFFERENCE_CELLS = 750_000
"""The most cells a difference of two runs is sampled on."""

_COARSER = 1.02
"""The step by which :func:`difference_grid` coarsens its cells until they fit."""


@dataclass(frozen=True)
class DifferenceGrid:
    """The cells a difference of two runs is sampled on, small over the close-up of the pore.

    Parameters
    ----------
    r_edges_nm, z_edges_nm
        The cells' edges along each axis, one more than the cells. The cells between two edges
        along one axis have one width; a cell's area is the product of its two widths.
    r_parts, z_parts
        The cells along each axis in each of its parts, whose cells have one size: beyond, within
        and beyond the close-up, without a part that holds none.
    """

    r_edges_nm: np.ndarray
    z_edges_nm: np.ndarray
    r_parts: tuple[int, ...]
    z_parts: tuple[int, ...]

    @property
    def box_nm(self) -> Window:
        """The box the cells fill, ``(r, r, z, z)`` in nm."""
        r, z = self.r_edges_nm, self.z_edges_nm
        return float(r[0]), float(r[-1]), float(z[0]), float(z[-1])

    def sample(
        self, first: SolutionFields, second: SolutionFields, quantity: str
    ) -> FieldDifference:
        """Read two runs at the cells' centres; return each and their difference.

        Its ``r_nm`` and ``z_nm`` are the centres along each axis.
        """
        import numpy as np

        r, z = (0.5 * (edges[:-1] + edges[1:]) for edges in (self.r_edges_nm, self.z_edges_nm))
        # Each block of equal cells is located by itself. Over the whole box at once, the points of
        # the close-up fall in a few buckets, and each is tested against thousands of triangles.
        blocks = [
            [
                field_difference_at(first, second, quantity, *np.meshgrid(at_r, at_z))
                for at_r in np.split(r, np.cumsum(self.r_parts)[:-1])
            ]
            for at_z in np.split(z, np.cumsum(self.z_parts)[:-1])
        ]
        return dataclasses.replace(
            blocks[0][0],
            r_nm=r,
            z_nm=z,
            first=np.block([[each.first for each in row] for row in blocks]),
            second=np.block([[each.second for each in row] for row in blocks]),
            difference=np.block([[each.difference for each in row] for row in blocks]),
        )


def _pieces(
    ends: tuple[float, float], close: tuple[float, float], fine: float, coarse: float
) -> list[tuple[float, float, int]]:
    """Return an axis's parts, each ``(from, to, cells)``: beyond, within and beyond ``close``."""
    low, high = ends
    # A part beyond the close-up narrower than one of its cells is taken into it.
    start = low if close[0] - low < fine else min(close[0], high)
    stop = high if high - close[1] < fine else max(close[1], low)
    parts = ((low, start, coarse), (start, stop, fine), (stop, high, coarse))
    return [(a, b, math.ceil((b - a) / step)) for a, b, step in parts if b > a]


def _edges_along(pieces: Sequence[tuple[float, float, int]]) -> np.ndarray:
    import numpy as np

    parts = [np.linspace(a, b, count + 1)[:-1] for a, b, count in pieces]
    return np.append(np.concatenate(parts), pieces[-1][1])


def difference_grid(first: SolutionFields, second: SolutionFields, cells: int) -> DifferenceGrid:
    """Return the cells that a difference of two runs samples: ``cells`` of them in the close-up.

    They fill the box that both fluids span, in r and in z. Those beyond the close-up are as
    small as :data:`DIFFERENCE_CELLS` in all allows, and no smaller than the close-up's.

    Raises
    ------
    InvalidValueError
        The two fluids share no box, or ``cells`` is under one.
    """
    box, window = fluid_box_nm(first, second), pore_window(first, second)
    if not (box[1] > box[0] and box[3] > box[2]):
        raise InvalidValueError("The fluids of the two runs share no part of the (r, z) plane.")
    if cells < 1:
        raise InvalidValueError(f"A grid needs at least one cell. It has {cells}.")
    fine = math.sqrt((window[1] - window[0]) * (window[3] - window[2]) / cells)
    coarse, longest = fine, max(box[1] - box[0], box[3] - box[2])
    while True:
        along_r = _pieces((box[0], box[1]), (window[0], window[1]), fine, coarse)
        along_z = _pieces((box[2], box[3]), (window[2], window[3]), fine, coarse)
        if math.prod(sum(part[2] for part in each) for each in (along_r, along_z)) <= (
            DIFFERENCE_CELLS
        ):
            return DifferenceGrid(
                _edges_along(along_r),
                _edges_along(along_z),
                tuple(part[2] for part in along_r),
                tuple(part[2] for part in along_z),
            )
        coarse *= _COARSER
        if coarse > longest:
            fine *= _COARSER


def in_window(values: np.ndarray, r_nm: np.ndarray, z_nm: np.ndarray, window: Window) -> np.ndarray:
    """Return the values ``values[iz, ir]`` of the cells whose centres lie in ``window``."""
    r = (r_nm >= window[0]) & (r_nm <= window[1])
    z = (z_nm >= window[2]) & (z_nm <= window[3])
    found: np.ndarray = values[z][:, r]
    return found
