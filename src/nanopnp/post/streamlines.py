"""Streamlines of a vector field in the (r, z) plane, traced by RK4 in arc length."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

__all__ = ["STREAMLINES_ACROSS", "STREAMLINES_TOLERANCE", "Streamlines", "trace"]

STREAMLINES_ACROSS = 12
"""How many seed cells span a drawn map's shorter side."""

STREAMLINES_TOLERANCE = 1e-4
"""A drawn map's step tolerance, of the window's shorter side: under a tenth of a pixel."""

_SHORTEST = 1e-6
"""The shortest step, as a share of the window's shorter side: a line stops under it."""

_CLOSING = 10
"""The steps after which a line coming back within a step of its seed is closed."""

_STALLED = 0.5
"""A step whose chord is under this share of its length ends its line: the direction turned
back within it, as where the flow meets itself at a cell's edge, and the line would crawl."""

_GROW = 1.0 / 32.0
"""A step whose error is within this share of the tolerance is doubled, up to a cell."""

Direction = Callable[["np.ndarray", "np.ndarray"], tuple["np.ndarray", "np.ndarray"]]


@dataclass(frozen=True)
class Streamlines:
    """Streamlines over a window, each an ``(n, 2)`` array of ``(r_nm, z_nm)`` along the field."""

    lines: tuple[np.ndarray, ...]
    window_nm: tuple[float, float, float, float]


def trace(
    direction: Direction,
    window_nm: tuple[float, float, float, float],
    *,
    across: int = STREAMLINES_ACROSS,
    tolerance: float = STREAMLINES_TOLERANCE,
    max_steps: int = 2000,
) -> Streamlines:
    """Trace a vector field's streamlines over ``(r0, r1, z0, z1)`` in nm, both ways from seeds.

    The seeds are the centres of ``across`` square cells across the window's shorter side, in
    row order from the lowest z; a seed in a cell an earlier line crossed is skipped. Each step
    is RK4 on the field's unit direction, accepted where it ends within ``tolerance`` of the
    shorter side of where two half steps end, and halved otherwise.

    Parameters
    ----------
    direction
        The field's two components at arrays of ``(r_nm, z_nm)``; NaN outside the field.
    tolerance
        Each step's tolerance, as a share of the window's shorter side.
    max_steps
        The most steps a line takes each way.
    """
    import numpy as np

    r0, r1, z0, z1 = window_nm
    shorter = min(r1 - r0, z1 - z0)
    cell = shorter / across
    counts = [max(1, int(np.floor(span / cell + 1e-9))) for span in (r1 - r0, z1 - z0)]
    origin = np.array(
        [
            low + 0.5 * (span - count * cell)
            for low, span, count in zip((r0, z0), (r1 - r0, z1 - z0), counts, strict=True)
        ]
    )
    rows, columns = np.meshgrid(np.arange(counts[1]), np.arange(counts[0]), indexing="ij")
    seeds = origin + cell * (np.column_stack([columns.ravel(), rows.ravel()]) + 0.5)
    count = len(seeds)
    starts = np.concatenate([seeds, seeds])
    signs = np.concatenate([np.ones(count), -np.ones(count)])
    paths = _advance(
        direction, starts, signs, window_nm, shorter, cell, tolerance * shorter, max_steps
    )
    crossed: set[tuple[int, int]] = set()
    lines = []
    for index in range(count):
        if _cell_of(seeds[index], origin, cell, counts) in crossed:
            continue
        line = np.concatenate([paths[count + index][::-1], paths[index][1:]])
        crossed.update(_cells_crossed(line, origin, cell, counts))
        if len(line) > 1:
            lines.append(line)
    return Streamlines(tuple(lines), (float(r0), float(r1), float(z0), float(z1)))


def _advance(
    direction: Direction,
    starts: np.ndarray,
    signs: np.ndarray,
    window_nm: tuple[float, float, float, float],
    shorter: float,
    cell: float,
    allowed: float,
    max_steps: int,
) -> list[np.ndarray]:
    # Every line advanced in one array: each pass tries one step of every line still going.
    import numpy as np

    count = len(starts)
    points = starts.copy()
    steps = np.full(count, 0.25 * cell)
    taken = np.zeros(count, dtype=int)
    going = np.ones(count, dtype=bool)

    def unit(at: np.ndarray, sign: np.ndarray) -> np.ndarray:
        v_r, v_z = direction(at[:, 0], at[:, 1])
        vector = np.column_stack([np.asarray(v_r, dtype=float), np.asarray(v_z, dtype=float)])
        length = np.hypot(vector[:, 0], vector[:, 1])
        with np.errstate(invalid="ignore", divide="ignore"):
            found: np.ndarray = vector / length[:, None] * sign[:, None]
        found[~(length > 0.0)] = np.nan
        return found

    def rk4(at: np.ndarray, first: np.ndarray, h: np.ndarray, sign: np.ndarray) -> np.ndarray:
        k2 = unit(at + 0.5 * h[:, None] * first, sign)
        k3 = unit(at + 0.5 * h[:, None] * k2, sign)
        k4 = unit(at + h[:, None] * k3, sign)
        moved: np.ndarray = at + h[:, None] / 6.0 * (first + 2.0 * k2 + 2.0 * k3 + k4)
        return moved

    r0, r1, z0, z1 = window_nm
    low, high = np.array([r0, z0]), np.array([r1, z1])
    owners: list[np.ndarray] = [np.arange(count)]
    placed: list[np.ndarray] = [starts.copy()]
    passes = 0
    while going.any() and passes < 64 * max_steps:
        passes += 1
        active = np.flatnonzero(going)
        at, sign, h = points[active], signs[active], steps[active]
        first = unit(at, sign)
        stopped = ~np.isfinite(first).all(axis=1)
        whole = rk4(at, first, h, sign)
        half = rk4(at, first, 0.5 * h, sign)
        halves = rk4(half, unit(half, sign), 0.5 * h, sign)
        error = np.hypot(*(whole - halves).T)
        accepted = ~stopped & (error <= allowed)
        going[active[stopped]] = False
        refused = active[~stopped & ~accepted]
        steps[refused] *= 0.5
        going[refused[steps[refused] < _SHORTEST * shorter]] = False
        moved = active[accepted]
        there = halves[accepted]
        outside = ((there < low) | (there > high)).any(axis=1)
        if outside.any():
            # A step leaving the window is taken again, shortened to where its chord leaves:
            # the line's last vertex stays on the line, at the window's edge to the chord's error.
            leaving = np.flatnonzero(accepted)[outside]
            shares = np.array(
                [
                    _leaving(points[line], end, low, high)
                    for line, end in zip(moved[outside], there[outside], strict=True)
                ]
            )
            short = shares * h[leaving]
            there[outside] = rk4(at[leaving], first[leaving], short, sign[leaving])
            going[moved[outside]] = False
        owners.append(moved)
        placed.append(there)
        points[moved] = there
        taken[moved] += 1
        grown = moved[error[accepted] <= _GROW * allowed]
        steps[grown] = np.minimum(2.0 * steps[grown], cell)
        closed = (taken[moved] >= _CLOSING) & (np.hypot(*(there - starts[moved]).T) < steps[moved])
        stalled = np.hypot(*(there - at[accepted]).T) < _STALLED * h[accepted]
        going[moved[closed | stalled | (taken[moved] >= max_steps)]] = False
    owner = np.concatenate(owners)
    point = np.concatenate(placed)
    order = np.argsort(owner, kind="stable")
    bounds = np.searchsorted(owner[order], np.arange(count + 1))
    return [point[order[bounds[k] : bounds[k + 1]]] for k in range(count)]


def _leaving(here: np.ndarray, there: np.ndarray, low: np.ndarray, high: np.ndarray) -> float:
    # The share of the segment from here, inside the window, to there at which it leaves.
    delta = there - here
    shares = [1.0]
    for axis in (0, 1):
        if delta[axis] > 0.0:
            shares.append(float((high[axis] - here[axis]) / delta[axis]))
        elif delta[axis] < 0.0:
            shares.append(float((low[axis] - here[axis]) / delta[axis]))
    return max(0.0, min(shares))


def _cell_of(
    point: np.ndarray, origin: np.ndarray, cell: float, counts: list[int]
) -> tuple[int, int] | None:
    import numpy as np

    column, row = (int(value) for value in np.floor((point - origin) / cell))
    if 0 <= column < counts[0] and 0 <= row < counts[1]:
        return column, row
    return None


def _cells_crossed(
    line: np.ndarray, origin: np.ndarray, cell: float, counts: list[int]
) -> set[tuple[int, int]]:
    # Vertices at most a cell apart: each vertex and each segment's midpoint and quarters.

    found: set[tuple[int, int]] = set()
    for share in (0.0, 0.25, 0.5, 0.75):
        points = line if share == 0.0 else line[:-1] + share * (line[1:] - line[:-1])
        for point in points:
            held = _cell_of(point, origin, cell, counts)
            if held is not None:
                found.add(held)
    return found
