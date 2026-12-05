"""Stage 2's field: the ensemble mean of per-frame probabilistic-union densities (FR-04)."""

from __future__ import annotations

import math
from collections.abc import Sequence
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from typing import TYPE_CHECKING, TypeAlias

from nanopnp.core.errors import EXIT_GATE, InvalidValueError, NanopnpError
from nanopnp.core.hashing import Canonicalisable
from nanopnp.core.stages import CancelToken, Progress, check_cancelled, report
from nanopnp.density.radii import DensityInputError

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

Frames: TypeAlias = "np.ndarray | Sequence[np.ndarray]"
"""``(frames, atoms, 3)``, or one ``(atoms_f, 3)`` array per frame where frames differ in atoms."""

Widths: TypeAlias = "np.ndarray | Sequence[np.ndarray]"
"""One width per atom shared by every frame, or one array per frame."""

# A term is kept iff g >= EPSILON; the truncation error bound is in
# knowledge/07-software-stack/index.md.
EPSILON = 1e-6

# Below ln 2**-53, 1 - rho is under float64's spacing at 1.
LOG_FLOOR = math.log(2.0**-53)

CUTOFF_FACTOR = math.sqrt(math.log(1.0 / EPSILON))

GATE_TOLERANCE = 2.0**-24

SLAB_CELLS = 4_000_000

BATCH_TERMS = 1_000_000

# A slab holds float64 `mean`, `total` and then a `bincount` or `expm1(total)`, 24 B a cell.
SLAB_BYTES_PER_CELL = 24

# A batch holds about 32 B a term, whatever the slab's size: BATCH_TERMS terms, or one atom's
# stencil where that is larger.
BATCH_BYTES_PER_TERM = 32


class DensityGateError(NanopnpError):
    """The density map is not finite or leaves [0, 1]."""

    exit_code = EXIT_GATE


@dataclass(frozen=True)
class DensityGrid:
    """The canonical stage-2 grid: nodes at integer multiples of the spacing."""

    spacing_nm: float
    half_width: int
    z_first: int
    nz: int

    @property
    def n(self) -> int:
        """Nodes along x and along y, ``2I + 1``."""
        return 2 * self.half_width + 1

    @property
    def shape(self) -> tuple[int, int, int]:
        """``(nz, ny, nx)``: the map's array shape, indexed ``[z, y, x]``."""
        return (self.nz, self.n, self.n)

    @property
    def origin_nm(self) -> tuple[float, float, float]:
        """``(x, y, z)`` of node ``[0, 0, 0]``, in nm."""
        h = self.spacing_nm
        return (-self.half_width * h, -self.half_width * h, self.z_first * h)

    def axis_nm(self, axis: str) -> np.ndarray:
        """Return the node coordinates along ``"x"``, ``"y"`` or ``"z"``, in nm.

        Raises
        ------
        InvalidValueError
            If ``axis`` is none of the three.
        """
        import numpy as np

        h = self.spacing_nm
        if axis == "z":
            return (self.z_first + np.arange(self.nz, dtype=np.float64)) * h
        if axis in ("x", "y"):
            return np.arange(-self.half_width, self.half_width + 1, dtype=np.float64) * h
        raise InvalidValueError(f"The axis {axis!r} is not one of 'x', 'y' and 'z'.")

    def summary(self) -> dict[str, Canonicalisable]:
        """Return the grid as plain data, for the header and the manifest."""
        return {
            "spacing_nm": self.spacing_nm,
            "half_width": self.half_width,
            "z_first": self.z_first,
            "shape_zyx": list(self.shape),
            "origin_nm": list(self.origin_nm),
        }

    @classmethod
    def from_summary(cls, summary: dict[str, Canonicalisable]) -> DensityGrid:
        """Rebuild a grid from :meth:`summary`."""
        shape = summary["shape_zyx"]
        assert isinstance(shape, list)
        return cls(
            spacing_nm=float(summary["spacing_nm"]),
            half_width=int(summary["half_width"]),
            z_first=int(summary["z_first"]),
            nz=int(shape[0]),
        )


def cutoff_nm(width_nm: np.ndarray) -> np.ndarray:
    """Return the radius, in nm, inside which each atom's term is kept."""
    return width_nm * CUTOFF_FACTOR


def check_positions(positions_nm: Frames) -> None:
    """Refuse an ensemble holding a coordinate that is not finite."""
    import numpy as np

    for frame, xyz in enumerate(positions_nm):
        bad = ~np.isfinite(xyz).all(axis=1)
        if bad.any():
            atom = int(np.flatnonzero(bad)[0])
            raise DensityInputError(
                f"The frame {frame} of the aligned ensemble holds a non-finite coordinate for "
                f"the atom {atom}, so stage 2 cannot place it."
            )


def canonical_grid(positions_nm: Frames, widths_nm: Widths, spacing_nm: float) -> DensityGrid:
    """Return the grid that holds every kept term of every frame, with a node to spare."""
    import numpy as np

    h = float(spacing_nm)
    wide = [widths_nm] if isinstance(widths_nm, np.ndarray) else list(widths_nm)
    reach = max(float(np.max(cutoff_nm(w))) for w in wide)
    # One frame at a time: a float64 copy of the float32 ensemble plus radii is 2.7x its size.
    radius, z_min, z_max = 0.0, math.inf, -math.inf
    for frame in positions_nm:
        xyz = np.asarray(frame, dtype=np.float64)
        radius = max(radius, float(np.max(np.hypot(xyz[:, 0], xyz[:, 1]))))
        z_min = min(z_min, float(xyz[:, 2].min()))
        z_max = max(z_max, float(xyz[:, 2].max()))
    half_width = math.ceil((radius + reach) / h) + 1
    z_low = math.floor((z_min - reach) / h) - 1
    z_high = math.ceil((z_max + reach) / h) + 1
    return DensityGrid(spacing_nm=h, half_width=half_width, z_first=z_low, nz=z_high - z_low + 1)


@dataclass(frozen=True)
class _Stencil:
    atoms: np.ndarray
    m: int
    ox: np.ndarray
    oy: np.ndarray
    oz: np.ndarray


def _stencils(widths_nm: np.ndarray, spacing_nm: float) -> list[_Stencil]:
    import numpy as np

    reach = cutoff_nm(widths_nm) / spacing_nm
    half = np.ceil(reach + 0.5).astype(np.int64)
    stencils: list[_Stencil] = []
    for m in np.unique(half).tolist():
        atoms = np.flatnonzero(half == m)
        limit = float(np.max(reach[atoms])) ** 2
        span = np.arange(-m, m + 1)
        oz, oy, ox = (axis.reshape(-1) for axis in np.meshgrid(span, span, span, indexing="ij"))
        slack = sum(np.maximum(np.abs(axis) - 0.5, 0.0) ** 2 for axis in (ox, oy, oz))
        inside = slack <= limit
        stencils.append(
            _Stencil(atoms=atoms, m=int(m), ox=ox[inside], oy=oy[inside], oz=oz[inside])
        )
    return stencils


def _accumulate(  # noqa: PLR0913
    total: np.ndarray,
    *,
    stencil: _Stencil,
    atoms: np.ndarray,
    node: np.ndarray,
    fraction: np.ndarray,
    widths_nm: np.ndarray,
    grid: DensityGrid,
    first: int,
    last: int,
) -> None:
    import numpy as np

    h = grid.spacing_nm
    m = stencil.m
    plane = node[atoms, 2]
    start = np.searchsorted(stencil.oz, first - plane, side="left")
    stop = np.searchsorted(stencil.oz, last - plane, side="left")
    if not np.any(stop > start):
        return
    span = np.arange(-m, m + 1, dtype=np.float64)
    scale = h / widths_nm[atoms][:, None]
    factors = [
        np.exp(-(((span[None, :] - fraction[atoms, axis][:, None]) * scale) ** 2))
        for axis in range(3)
    ]
    n = grid.n
    base = ((plane - first) * n + node[atoms, 1]) * n + node[atoms, 0]
    # The stencil's terms are ordered by z, so the slab's are one run of columns per atom; the
    # batch takes the union of the runs and masks each atom's own.
    low, high = int(start.min()), int(stop.max())
    ox, oy, oz = (axis[low:high] for axis in (stencil.ox, stencil.oy, stencil.oz))
    width = 2 * m + 1
    plane_factors = (factors[0][:, None, :] * factors[1][:, :, None]).reshape(atoms.size, -1)
    g = plane_factors[:, (oy + m) * width + ox + m] * factors[2][:, oz + m]
    keep = g >= EPSILON
    if np.any(start > low) or np.any(stop < high):
        column = np.arange(low, high)
        keep &= (column[None, :] >= start[:, None]) & (column[None, :] < stop[:, None])
    index = (base[:, None] + ((oz * n + oy) * n + ox)[None, :])[keep]
    if index.size == 0:
        return
    # log1p(-g) at g = 1 - 2**-53 is ln 2**-53: clipping g is the floor.
    terms = np.log1p(-np.minimum(g[keep], 1.0 - 2.0**-53))
    lowest = int(index.min())
    counts = np.bincount(index - lowest, weights=terms)
    total[lowest : lowest + counts.size] += counts


@dataclass(frozen=True)
class _Deposit:
    positions_nm: Frames
    frame_widths: list[np.ndarray]
    frame_stencils: list[list[_Stencil]]
    grid: DensityGrid
    planes: int
    result: np.ndarray

    def slab(
        self,
        first: int,
        *,
        progress: Progress | None = None,
        cancel: CancelToken | None = None,
    ) -> int:
        import numpy as np

        grid = self.grid
        n = grid.n
        last = min(first + self.planes, grid.nz)
        frames = len(self.positions_nm)
        shift = np.array([grid.half_width, grid.half_width, -grid.z_first], dtype=np.int64)
        mean = np.zeros((last - first) * n * n, dtype=np.float64)
        for frame in range(frames):
            check_cancelled(
                cancel,
                f"depositing frame {frame + 1} of {frames} in z planes {first}-{last - 1} "
                f"of {grid.nz}",
            )
            report(
                progress,
                (first + (last - first) * frame / frames) / grid.nz,
                f"depositing z planes {first}-{last - 1} of {grid.nz}, frame {frame + 1} "
                f"of {frames}",
            )
            # Recomputed per slab so memory does not grow with the frame count.
            scaled = np.asarray(self.positions_nm[frame], dtype=np.float64) / grid.spacing_nm
            nearest = np.rint(scaled)
            node = nearest.astype(np.int64) + shift
            fraction = scaled - nearest
            total = np.zeros_like(mean)
            for stencil in self.frame_stencils[frame]:
                plane = node[stencil.atoms, 2]
                reached = (plane + stencil.m >= first) & (plane - stencil.m < last)
                chosen = stencil.atoms[reached]
                if chosen.size == 0:
                    continue
                chosen = chosen[np.argsort(node[chosen, 2], kind="stable")]
                size = max(1, BATCH_TERMS // stencil.ox.size)
                for start in range(0, chosen.size, size):
                    _accumulate(
                        total,
                        stencil=stencil,
                        atoms=chosen[start : start + size],
                        node=node,
                        fraction=fraction,
                        widths_nm=self.frame_widths[frame],
                        grid=grid,
                        first=first,
                        last=last,
                    )
            mean -= np.expm1(total)
        mean /= frames
        slab = mean.reshape(last - first, n, n)
        gate_density(slab, grid, first=first)
        self.result[first:last] = slab
        return last


def deposit(
    positions_nm: Frames,
    widths_nm: Widths,
    grid: DensityGrid,
    *,
    float64: bool = False,
    workers: int = 1,
    progress: Progress | None = None,
    cancel: CancelToken | None = None,
) -> np.ndarray:
    """Return the ensemble-mean union density on ``grid``, float32, indexed ``[z, y, x]``.

    Parameters
    ----------
    workers
        Threads that may deposit slabs of z planes at once, fewer where their slabs would
        outweigh the map (:func:`deposit_threads`); the map does not depend on it.

    Raises
    ------
    DensityGateError
        If the map is not finite or leaves [0, 1] by more than float32 round-off.
    """
    import numpy as np

    frames = len(positions_nm)
    if isinstance(widths_nm, np.ndarray):
        shared = np.asarray(widths_nm, dtype=np.float64)
        frame_widths = [shared] * frames
        frame_stencils = [_stencils(shared, grid.spacing_nm)] * frames
    else:
        if len(widths_nm) != frames:
            raise DensityInputError(
                f"Stage 2 was given {len(widths_nm)} sets of widths for {frames} frames."
            )
        frame_widths = [np.asarray(w, dtype=np.float64) for w in widths_nm]
        frame_stencils = [_stencils(w, grid.spacing_nm) for w in frame_widths]
    for frame, widths in enumerate(frame_widths):
        if len(positions_nm[frame]) != len(widths):
            raise DensityInputError(
                f"The frame {frame} holds {len(positions_nm[frame])} atoms and {len(widths)} "
                "widths, so stage 2 cannot pair them."
            )
    n = grid.n
    planes = max(1, SLAB_CELLS // (n * n))
    work = _Deposit(
        positions_nm=positions_nm,
        frame_widths=frame_widths,
        frame_stencils=frame_stencils,
        grid=grid,
        planes=planes,
        result=np.empty(grid.shape, dtype=np.float64 if float64 else np.float32),
    )
    firsts = range(0, grid.nz, planes)
    stencil_terms = max(
        (stencil.ox.size for stencils in frame_stencils for stencil in stencils), default=0
    )
    threads = deposit_threads(
        workers,
        slabs=len(firsts),
        map_bytes=work.result.nbytes,
        slab_cells=planes * n * n,
        batch_terms=max(BATCH_TERMS, stencil_terms),
    )
    if threads == 1:
        for first in firsts:
            last = work.slab(first, progress=progress, cancel=cancel)
            report(progress, last / grid.nz, f"deposited z planes to {last} of {grid.nz}")
        return work.result

    # Each slab writes its own planes; only this thread reports.
    with ThreadPoolExecutor(max_workers=threads) as pool:
        pending = [pool.submit(work.slab, first, cancel=cancel) for first in firsts]
        try:
            for done, future in enumerate(as_completed(pending), start=1):
                future.result()
                report(
                    progress,
                    done / len(pending),
                    f"deposited {done} of {len(pending)} slabs of {grid.nz} z planes",
                )
        except BaseException:
            for future in pending:
                future.cancel()
            raise
    return work.result


def deposit_threads(
    workers: int, *, slabs: int, map_bytes: int, slab_cells: int, batch_terms: int
) -> int:
    """Return the threads that deposit at once: beyond one, their slabs fit in ``map_bytes``."""
    slab_bytes = slab_cells * SLAB_BYTES_PER_CELL + batch_terms * BATCH_BYTES_PER_TERM
    budget = max(1, map_bytes // slab_bytes)
    return max(1, min(workers, slabs, budget))


def gate_density(values: np.ndarray, grid: DensityGrid, *, first: int = 0) -> None:
    """Refuse a map that is not finite or leaves [0, 1] beyond float32 round-off."""
    import numpy as np

    bad = ~np.isfinite(values) | (values < -GATE_TOLERANCE) | (values > 1.0 + GATE_TOLERANCE)
    if not bad.any():
        return
    k, j, i = (int(value) for value in np.argwhere(bad)[0])
    value = float(values[k, j, i])
    x, y, z = grid.axis_nm("x")[i], grid.axis_nm("y")[j], grid.axis_nm("z")[first + k]
    raise DensityGateError(
        f"Density gate: the map is {value!r} at the voxel [z={first + k}, y={j}, x={i}], "
        f"(x, y, z) = ({x:.3f}, {y:.3f}, {z:.3f}) nm. A union density is finite and within "
        "[0, 1] (QR-12, section 5.2 NOTE on stage 2)."
    )
