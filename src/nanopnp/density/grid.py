"""Gridded (r, z) fields: the container, its formats and its interpolant."""

from __future__ import annotations

import gzip
import zlib
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from io import BufferedIOBase
from pathlib import Path
from typing import TYPE_CHECKING, Literal, TypeAlias

from nanopnp.core.errors import EXIT_GATE, MissingFileError, NanopnpError, worded
from nanopnp.core.hashing import content_hash
from nanopnp.core.typing import Expression

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

GRID_SCHEMA = "nanopnp/grid/v0.5"

GridFormat: TypeAlias = Literal["npz", "dx", "mrc", "comsolgrid"]

NATIVE_FORMAT: GridFormat = "npz"

_SUFFIXES: dict[str, GridFormat] = {
    ".npz": "npz",
    ".dx": "dx",
    ".mrc": "mrc",
    ".ccp4": "mrc",
    ".map": "mrc",
    ".txt": "comsolgrid",
}

NM2_TO_M2 = 1e-18

# The interchange files' length unit.
ANGSTROM_PER_NM = 10.0

# Round-off on a table written in metres to ten figures
# (knowledge/07-software-stack/02-structure-trajectory-and-density.md).
UNIFORM_TOL_NM = 1e-9


class GridFormatError(NanopnpError):
    """A grid file cannot be read or written in the format it names."""

    exit_code = EXIT_GATE


@dataclass(frozen=True)
class RingMaximum:
    """The largest absolute value on a grid's boundary ring, and where it is."""

    value: float
    r_nm: float
    z_nm: float

    def summary(self) -> dict[str, float]:
        """Return this maximum as plain data, for the manifest."""
        return {"value": self.value, "r_nm": self.r_nm, "z_nm": self.z_nm}


@dataclass(frozen=True)
class RadialGrid:
    """A uniform ``(r, z)`` grid of samples, in nm coordinates and SI values."""

    origin_nm: tuple[float, float]
    spacing_nm: tuple[float, float]
    values: np.ndarray

    def __post_init__(self) -> None:
        import numpy as np

        object.__setattr__(self, "values", np.ascontiguousarray(self.values, dtype=np.float64))

    @classmethod
    def from_axes(cls, r_nm: np.ndarray, z_nm: np.ndarray, values: np.ndarray) -> RadialGrid:
        """Return the grid two axes and a value array describe.

        Raises
        ------
        GridFormatError
            If an axis is too short or not uniform, or the value array does not match the axes.
        """
        import numpy as np

        axes = {"r": np.asarray(r_nm, dtype=np.float64), "z": np.asarray(z_nm, dtype=np.float64)}
        spacing: dict[str, float] = {}
        for name, axis in axes.items():
            if axis.ndim != 1 or axis.size < 2:
                raise GridFormatError(
                    f"The {name} axis has the shape {tuple(axis.shape)}. A grid needs at least "
                    "two samples on each axis, because one sample fixes no spacing."
                )
            steps = np.diff(axis)
            step = float(steps[0])
            if not step > 0.0 or not float(np.max(np.abs(steps - step))) <= UNIFORM_TOL_NM:
                raise GridFormatError(
                    f"The {name} axis is not uniformly ascending. Its spacing runs from "
                    f"{float(np.min(steps)):.6g} to {float(np.max(steps)):.6g} nm. A voxel "
                    "interpolant takes a box and a shape, so it resamples a non-uniform axis "
                    "onto a uniform one and says nothing. Give the grid a uniform axis."
                )
            spacing[name] = step
        array = np.asarray(values, dtype=np.float64)
        expected = (axes["z"].size, axes["r"].size)
        if array.shape != expected:
            raise GridFormatError(
                f"The value array has the shape {tuple(array.shape)}, and the axes need "
                f"{expected}. The array is indexed [i_z, i_r], slowest axis first, as "
                "ngsolve.VoxelCoefficient requires. A transposed array agrees with the intended "
                "one wherever r = z, so only this shape check catches it."
            )
        return cls(
            origin_nm=(float(axes["r"][0]), float(axes["z"][0])),
            spacing_nm=(spacing["r"], spacing["z"]),
            values=array,
        )

    @property
    def shape(self) -> tuple[int, int]:
        """``(n_r, n_z)``: the sample counts, in coordinate order."""
        return (int(self.values.shape[1]), int(self.values.shape[0]))

    @property
    def r_nm(self) -> np.ndarray:
        """The radial axis, in nm."""
        import numpy as np

        start, step = self.origin_nm[0], self.spacing_nm[0]
        return start + step * np.arange(self.values.shape[1], dtype=np.float64)

    @property
    def z_nm(self) -> np.ndarray:
        """The axial axis, in nm."""
        import numpy as np

        start, step = self.origin_nm[1], self.spacing_nm[1]
        return start + step * np.arange(self.values.shape[0], dtype=np.float64)

    @property
    def extent_nm(self) -> tuple[tuple[float, float], tuple[float, float]]:
        """``((r_min, r_max), (z_min, z_max))`` of the sampled box, in nm."""
        n_r, n_z = self.shape
        r0, z0 = self.origin_nm
        dr, dz = self.spacing_nm
        return ((r0, r0 + dr * (n_r - 1)), (z0, z0 + dz * (n_z - 1)))

    def descriptor(self) -> dict[str, object]:
        """Return the grid descriptor the manifest and the artefact record."""
        (r_min, r_max), (z_min, z_max) = self.extent_nm
        return {
            "origin_nm": list(self.origin_nm),
            "spacing_nm": list(self.spacing_nm),
            "shape": list(self.shape),
            "extent_nm": {"r": [r_min, r_max], "z": [z_min, z_max]},
        }

    def digest(self) -> str:
        """Return the content hash of this grid: its descriptor and its values."""
        return content_hash(GRID_SCHEMA, {**self.descriptor(), "values": self.values})

    def trapezium_weights(self, axis: Literal["r", "z"]) -> np.ndarray:
        """Return the trapezium weights along one axis, in nm."""
        import numpy as np

        count, step = (
            (self.values.shape[1], self.spacing_nm[0])
            if axis == "r"
            else (self.values.shape[0], self.spacing_nm[1])
        )
        return trapezium_factor(np.arange(count), count) * step

    def truncated_weights(self, axis: Literal["r", "z"], upper: float) -> np.ndarray:
        """Return trapezium weights for the integral up to ``upper``, in nm."""
        import numpy as np

        coordinates = self.r_nm if axis == "r" else self.z_nm
        step = self.spacing_nm[0] if axis == "r" else self.spacing_nm[1]
        weights = np.zeros(coordinates.size, dtype=np.float64)
        inside = int(np.searchsorted(coordinates, upper, side="right")) - 1
        if inside < 0:
            return weights
        if inside >= 1:
            weights[: inside + 1] = step
            weights[0] = weights[inside] = 0.5 * step
        fraction = min((upper - float(coordinates[inside])) / step, 1.0)
        if fraction > 0.0 and inside + 1 < coordinates.size:
            weights[inside] += step * fraction * (1.0 - 0.5 * fraction)
            weights[inside + 1] += step * 0.5 * fraction**2
        return weights

    def integral(
        self,
        *,
        radial: bool = False,
        z_weight: np.ndarray | None = None,
        weights: Mapping[str, np.ndarray] | None = None,
    ) -> float:
        """Return the trapezium integral of the values over the grid, in SI.

        Parameters
        ----------
        radial
            Apply the axisymmetric volume element ``2*pi*r``.
        """
        import numpy as np

        supplied = dict(weights or {})
        weights_r = supplied.get("r")
        weights_r = self.trapezium_weights("r") if weights_r is None else weights_r
        if radial:
            # r is converted here and dr, dz once below; a second factor folded into
            # the final scale would leave a radial integral 1e9 too large.
            weights_r = weights_r * (2.0 * np.pi * self.r_nm * 1e-9)
        weights_z = supplied.get("z")
        weights_z = self.trapezium_weights("z") if weights_z is None else weights_z
        if z_weight is not None:
            weights_z = weights_z * np.asarray(z_weight, dtype=np.float64)
        return float(weights_z @ self.values @ weights_r) * NM2_TO_M2

    def planar_integral(self) -> float:
        """Return ``∫ v dr dz`` in SI, without the ``2*pi*r`` Jacobian."""
        return self.integral()

    def cumulative(
        self, planes_nm: Sequence[float], *, ramp_nm: float, radial: bool = False
    ) -> tuple[float, ...]:
        """Return the charge below each ``z`` plane, under a ramped indicator."""
        import numpy as np

        z = self.z_nm
        return tuple(
            self.integral(
                radial=radial,
                z_weight=np.clip((plane + 0.5 * ramp_nm - z) / ramp_nm, 0.0, 1.0),
            )
            for plane in planes_nm
        )

    def interior_maximum(self) -> float:
        """Return ``max|v|`` over the whole grid."""
        import numpy as np

        return float(np.max(np.abs(self.values)))

    def boundary_ring_maximum(self) -> RingMaximum:
        """Return the largest ``|v|`` on the grid's boundary ring, and where."""
        import numpy as np

        ring = np.zeros_like(self.values, dtype=bool)
        ring[0, :] = ring[-1, :] = True
        ring[:, -1] = True
        # A first column on or beyond the axis is not a cut edge: no mesh point lies at r < 0.
        if self.origin_nm[0] > 0.0:
            ring[:, 0] = True
        magnitude = np.where(ring, np.abs(self.values), -1.0)
        i_z, i_r = np.unravel_index(int(np.argmax(magnitude)), magnitude.shape)
        return RingMaximum(
            value=float(np.abs(self.values[i_z, i_r])),
            r_nm=float(self.r_nm[i_r]),
            z_nm=float(self.z_nm[i_z]),
        )

    def padded(self) -> RadialGrid:
        """Return this grid with a ring of zeros and the box one spacing larger."""
        import numpy as np

        dr, dz = self.spacing_nm
        r0, z0 = self.origin_nm
        return RadialGrid(
            origin_nm=(r0 - dr, z0 - dz),
            spacing_nm=(dr, dz),
            values=np.pad(self.values, 1, mode="constant", constant_values=0.0),
        )


def trapezium_factor(indices: np.ndarray, count: int) -> np.ndarray:
    """Return each index's trapezium factor: one half at an end of ``count`` nodes, else one."""
    import numpy as np

    factor = np.ones(indices.shape, dtype=np.float64)
    factor[indices == 0] *= 0.5
    factor[indices == count - 1] *= 0.5
    return factor


def coefficient(grid: RadialGrid, *, pad: bool = True) -> Expression:
    """Return the bilinear interpolant of ``grid`` as an NGSolve coefficient."""
    import ngsolve as ngs

    source = grid.padded() if pad else grid
    (r_min, r_max), (z_min, z_max) = source.extent_nm
    return ngs.VoxelCoefficient(
        start=(r_min, z_min),
        end=(r_max, z_max),
        values=source.values,
        linear=True,
    )


def coefficient_gradient(grid: RadialGrid) -> Expression:
    """Return the gradient ``(d/dr, d/dz)`` of the padded :func:`coefficient`, exact on every cell.

    ``Diff`` of a ``VoxelCoefficient`` returns zero, so each cell's own bilinear
    polynomial is differentiated here: ``d/dr`` is linear in ``z`` across the cell
    and ``d/dz`` linear in ``r``.
    """
    import ngsolve as ngs
    import numpy as np

    source = grid.padded()
    values = source.values
    dr, dz = source.spacing_nm
    (r_min, r_max), (z_min, z_max) = source.extent_nm
    # Indexed [i_z, i_r]: the corners of each cell, lower and upper in z, left and right in r.
    lower_left, lower_right = values[:-1, :-1], values[:-1, 1:]
    upper_left, upper_right = values[1:, :-1], values[1:, 1:]
    twist = upper_right - upper_left - lower_right + lower_left
    rows, columns = twist.shape
    cell_r = np.broadcast_to(r_min + dr * np.arange(columns), twist.shape)
    cell_z = np.broadcast_to((z_min + dz * np.arange(rows))[:, None], twist.shape)

    def cells(array: np.ndarray) -> Expression:
        # A ring of zero cells: beyond the box the interpolant is its clamped zero edge, flat.
        return ngs.VoxelCoefficient(
            start=(r_min - dr, z_min - dz),
            end=(r_max + dr, z_max + dz),
            values=np.pad(array, 1, mode="constant", constant_values=0.0),
            linear=False,
        )

    along_r = (cells((lower_right - lower_left) / dr), cells(twist / (dr * dz)), cells(cell_z))
    along_z = (cells((upper_left - lower_left) / dz), cells(twist / (dr * dz)), cells(cell_r))
    return ngs.CF(
        (
            along_r[0] + along_r[1] * (ngs.y - along_r[2]),
            along_z[0] + along_z[1] * (ngs.x - along_z[2]),
        )
    )


def detect_format(path: Path, declared: str | None = None) -> GridFormat:
    """Return the format a grid file is in, declared or read from its suffix.

    Raises
    ------
    GridFormatError
        If the format is unknown, or none is declared and the suffix names none.
    """
    known = ", ".join(sorted({*_SUFFIXES.values()}))
    if declared is not None:
        if declared not in set(_SUFFIXES.values()):
            raise GridFormatError(
                f"The grid format {declared!r} is not one this release reads. The formats are "
                f"{known}."
            )
        return declared
    found = _SUFFIXES.get(path.suffix.lower())
    if found is None:
        raise GridFormatError(
            f"The format of {path.name!r} is not told by its suffix, and none was declared. "
            f"Name one of {known} in the data.format key of the field document."
        )
    return found


def read_grid(path: str | Path, *, format: str | None = None) -> RadialGrid:
    """Read a grid from disk.

    Raises
    ------
    GridFormatError
        If the format is unknown, or the file is not a grid this release can read.
    MissingFileError
        If there is no file at ``path``.
    """
    source = Path(path)
    if not source.is_file():
        raise MissingFileError(f"There is no grid file at {str(source)!r}.")
    chosen = detect_format(source, format)
    if chosen == "npz":
        return _read_npz(source)
    if chosen == "comsolgrid":
        return _read_comsol(source)
    return _read_griddata(source, chosen)


def write_grid(grid: RadialGrid, path: str | Path, *, format: str | None = None) -> Path:
    """Write a grid to disk and return the path written.

    Raises
    ------
    GridFormatError
        If the format is unknown, is read-only, or needs a dependency that is not installed.
    """
    target = Path(path)
    # Before the directory is made, so a refused format writes nothing.
    chosen = detect_format(target, format)
    if chosen == "comsolgrid":
        raise GridFormatError(
            "The COMSOL grid table is read-only. It is the reference model's own input, and a "
            "copy written back in the same format is indistinguishable from it. Write "
            f"{NATIVE_FORMAT!r}, 'dx' or 'mrc' instead."
        )
    target.parent.mkdir(parents=True, exist_ok=True)
    if chosen == "npz":
        return _write_npz(grid, target)
    return _write_griddata(grid, target, chosen)


def _read_npz(path: Path) -> RadialGrid:
    import numpy as np

    with np.load(path) as archive:
        missing = sorted({"r_nm", "z_nm", "values"} - set(archive.files))
        if missing:
            raise GridFormatError(
                f"{path.name!r} is an npz archive without {', '.join(missing)}. A nanopnp grid "
                "carries r_nm, z_nm and values."
            )
        from_axes = RadialGrid.from_axes(archive["r_nm"], archive["z_nm"], archive["values"])
        if "origin_nm" not in archive.files or "spacing_nm" not in archive.files:
            return from_axes
        stated = RadialGrid(
            origin_nm=(float(archive["origin_nm"][0]), float(archive["origin_nm"][1])),
            spacing_nm=(float(archive["spacing_nm"][0]), float(archive["spacing_nm"][1])),
            values=from_axes.values,
        )
        for name, axis, mine in (
            ("r", archive["r_nm"], stated.r_nm),
            ("z", archive["z_nm"], stated.z_nm),
        ):
            deviation = float(np.max(np.abs(axis - mine)))
            if not deviation <= UNIFORM_TOL_NM:
                raise GridFormatError(
                    f"{path.name!r} states an origin and a spacing that its {name} axis does "
                    f"not follow, by up to {deviation:.3g} nm."
                )
        return stated


def _write_npz(grid: RadialGrid, path: Path) -> Path:
    import numpy as np

    written = path if path.suffix.lower() == ".npz" else path.with_name(f"{path.name}.npz")
    np.savez(
        written,
        r_nm=grid.r_nm,
        z_nm=grid.z_nm,
        origin_nm=np.asarray(grid.origin_nm, dtype=np.float64),
        spacing_nm=np.asarray(grid.spacing_nm, dtype=np.float64),
        values=grid.values,
    )
    return written


def _grid_data_module() -> object:
    try:
        import gridData
    except ImportError as error:  # pragma: no cover - exercised by the skip in Tier 1
        raise GridFormatError(
            "Reading or writing OpenDX and CCP4 grids needs GridDataFormats, which the "
            "'structure' extra installs. Install it with `uv sync --all-extras`, "
            f"or use the {NATIVE_FORMAT!r} format, which is on the default path.",
            rule=("IF-05", "CON-10"),
        ) from error
    return gridData


# The number type of each CCP4 data mode that is read. Mode 4 holds complex numbers.
_CCP4_MODES: Mapping[int, str] = {0: "i1", 1: "i2", 2: "f4", 6: "u2", 12: "f2"}

_GZIP_MAGIC, _BZIP2_MAGIC = b"\x1f\x8b", b"BZ"


def _read_ccp4(path: Path) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    # Returns the values, indexed [x, y, z] whatever the file's order, the origin and the spacing,
    # both in the file's own unit.
    import numpy as np

    try:
        import gemmi
    except ImportError as error:  # pragma: no cover - the test environment installs every extra
        raise GridFormatError(
            "Reading a CCP4 grid needs gemmi, which the 'structure' extra installs. Install it "
            f"with `uv sync --all-extras`, or use the {NATIVE_FORMAT!r} format, which is on the "
            "default path.",
            rule=("IF-05", "CON-10"),
        ) from error

    with path.open("rb") as handle:
        start = handle.read(212)
    magic = b"" if start[208:] == b"MAP " else start[:2]
    if magic == _BZIP2_MAGIC or (magic == _GZIP_MAGIC and path.suffix.lower() != ".gz"):
        raise GridFormatError(
            f"{path.name!r} is compressed. Decompress it, and read the file that this gives.",
            rule=("IF-05",),
        )
    try:
        header = gemmi.read_ccp4_header(str(path))
    except RuntimeError as error:
        raise GridFormatError(
            f"{path.name!r} cannot be read as a CCP4 or MRC map. Such a file starts with a "
            "header of 1024 bytes. The header holds the word 'MAP ' and the byte order of the "
            "numbers. It also gives the columns, the rows and the sections an axis from 1 to 3.",
            rule=("IF-05",),
        ) from error
    stamp = header.ccp4_header[212:214]
    if stamp not in (b"DD", b"DA", b"\x11\x11"):
        raise GridFormatError(
            f"{path.name!r} has the machine stamp {stamp.hex(' ')}, which names no byte order.",
            rule=("IF-05",),
        )
    mode = header.header_i32(4)
    if mode not in _CCP4_MODES:
        kind = ", which is complex numbers" if mode == 4 else ""
        raise GridFormatError(
            f"{path.name!r} holds data of the mode {mode}{kind}. The modes that are read are "
            f"{worded(list(_CCP4_MODES))}.",
            rule=("IF-05",),
        )
    counts = [header.header_i32(word) for word in (1, 2, 3)]
    group = header.header_i32(23)
    # Space group 0 marks a stack of images, and 401 to 630 a stack of volumes.
    if not min(counts) >= 1 or group == 0 or group in range(401, 631):
        raise GridFormatError(
            f"{path.name!r} is not one volume. Its shape is "
            f"{' by '.join(str(n) for n in counts)} and its space group {group}.",
            rule=("IF-05",),
        )
    angles = [header.header_float(word) for word in (14, 15, 16)]
    if not np.allclose(angles, 90.0):
        raise GridFormatError(
            f"{path.name!r} has a cell with the angles {worded(angles)} degrees. Each must be 90.",
            rule=("IF-05",),
        )
    axes = [header.header_i32(word) for word in (17, 18, 19)]
    if sorted(axes) != [1, 2, 3]:
        raise GridFormatError(
            f"{path.name!r} gives its columns, rows and sections the axes {worded(axes)}. They "
            "must be 1, 2 and 3, in any order.",
            rule=("IF-05",),
        )

    extended = header.header_i32(24)
    if not extended >= 0:
        raise GridFormatError(
            f"{path.name!r} gives its extended header a length of {extended} bytes. "
            "The length must be 0 or more.",
            rule=("IF-05",),
        )
    offset = 1024 + extended
    count = counts[0] * counts[1] * counts[2]
    big_endian = stamp == b"\x11\x11"
    number = np.dtype(_CCP4_MODES[mode]).newbyteorder(">" if big_endian else "<")
    short = GridFormatError(
        f"{path.name!r} ends before the last of the values that its header announces.",
        rule=("IF-05",),
    )
    # Before the read, which reserves the whole size that a damaged header may announce.
    if magic != _GZIP_MAGIC and path.stat().st_size < offset + count * number.itemsize:
        raise short
    # gemmi 0.7.5 misreads both kinds of file without an error
    # (knowledge/07-software-stack/02-structure-trajectory-and-density.md).
    if (big_endian and mode != 2) or offset % 4:
        opened: BufferedIOBase
        try:
            with gzip.open(path) if magic == _GZIP_MAGIC else path.open("rb") as opened:
                opened.seek(offset)
                data = opened.read(count * number.itemsize)
        except (EOFError, MemoryError, OverflowError, gzip.BadGzipFile, zlib.error) as error:
            raise short from error
        if len(data) < count * number.itemsize:
            raise short
        stored = np.frombuffer(data, dtype=number).reshape(counts, order="F").astype(np.float32)
    else:
        try:
            stored = gemmi.read_ccp4_map(str(path)).grid.array
        except (RuntimeError, MemoryError) as error:
            raise short from error

    order = np.argsort(axes)
    values = np.transpose(stored, order)
    cell = np.array([header.header_float(word) for word in (11, 12, 13)])
    divisions = np.array([header.header_i32(word) for word in (8, 9, 10)])
    first = np.array([header.header_i32(word) for word in (5, 6, 7)])[order]
    with np.errstate(divide="ignore", invalid="ignore"):
        step = (cell / divisions).astype(np.float32).astype(np.float64)
        node = np.array([header.header_float(word) for word in (50, 51, 52)]) + first * step
        # From the edges of the cells, as GridDataFormats takes both. A field read from a map before
        # gemmi read them keeps its origin and spacing to the last bit, and so its content hash.
        size = np.array(values.shape)
        near, next_, far = (index * step + node - 0.5 * step for index in (0, 1, size))
        return values, 0.5 * (near + next_), (far - near) / size


def _read_griddata(path: Path, chosen: GridFormat) -> RadialGrid:
    import numpy as np

    if chosen == "mrc":
        values, origin, delta = _read_ccp4(path)
        array = np.asarray(values, dtype=np.float64)
    else:
        module = _grid_data_module()
        data = module.Grid(str(path), file_format="DX")  # type: ignore[attr-defined]
        array = np.asarray(data.grid, dtype=np.float64)
        origin = np.asarray(data.origin, dtype=np.float64)
        delta = np.asarray(data.delta, dtype=np.float64).reshape(-1)[:3]
    if array.ndim != 3 or array.shape[2] != 1:
        raise GridFormatError(
            f"{path.name!r} holds an array of the shape {tuple(array.shape)}. These formats "
            "write an (r, z) grid as a three-dimensional grid whose third axis is a singleton. "
            "The shape must be (n_r, n_z, 1)."
        )
    n_r, n_z = int(array.shape[0]), int(array.shape[1])
    r_nm = origin[0] + delta[0] * np.arange(n_r, dtype=np.float64)
    z_nm = origin[1] + delta[1] * np.arange(n_z, dtype=np.float64)
    # The file's array is indexed [i_r, i_z, 0]; this container indexes [i_z, i_r].
    return RadialGrid.from_axes(r_nm, z_nm, array[:, :, 0].T)


_GRIDDATA_EXPORTERS: dict[GridFormat, str] = {"dx": "DX", "mrc": "MRC"}


def writable_formats() -> frozenset[GridFormat]:
    """Return the formats :func:`write_grid` can write in this environment."""
    formats: set[GridFormat] = {NATIVE_FORMAT}
    try:
        _grid_data_module()
    except GridFormatError:
        return frozenset(formats)
    formats.update(_GRIDDATA_EXPORTERS)
    return frozenset(formats)


def _write_griddata(grid: RadialGrid, path: Path, chosen: GridFormat) -> Path:
    module = _grid_data_module()
    data = module.Grid(  # type: ignore[attr-defined]
        grid=grid.values.T[:, :, None],
        origin=(grid.origin_nm[0], grid.origin_nm[1], 0.0),
        delta=(grid.spacing_nm[0], grid.spacing_nm[1], 1.0),
    )
    data.export(str(path), file_format=_GRIDDATA_EXPORTERS[chosen])
    return path


def dx_text(
    values: np.ndarray, origin_nm: Sequence[float], spacing_nm: float, *, digits: int = 10
) -> str:
    """Return ``values[ix, iy, iz]`` as OpenDX text in angstroms, to ``digits`` decimal places."""
    import numpy as np

    counts = " ".join(str(n) for n in values.shape)
    origin = " ".join(f"{value * ANGSTROM_PER_NM:.10e}" for value in origin_nm)
    step = spacing_nm * ANGSTROM_PER_NM
    flat = np.ascontiguousarray(values, dtype=np.float64).reshape(-1)
    whole = flat.size - flat.size % 3
    lines = [
        f"object 1 class gridpositions counts {counts}",
        f"origin {origin}",
        f"delta {step:.10e} 0.0 0.0",
        f"delta 0.0 {step:.10e} 0.0",
        f"delta 0.0 0.0 {step:.10e}",
        f"object 2 class gridconnections counts {counts}",
        f"object 3 class array type double rank 0 items {flat.size} data follows",
    ]
    one = f"%.{digits}e"
    body = (f"{one} {one} {one}\n" * (whole // 3)) % tuple(flat[:whole].tolist())
    rest = " ".join(f"{value:.{digits}e}" for value in flat[whole:].tolist())
    tail = [
        'attribute "dep" string "positions"',
        'object "regular positions regular connections" class field',
        'component "positions" value 1',
        'component "connections" value 2',
        'component "data" value 3',
    ]
    return "\n".join(lines) + "\n" + body + (rest + "\n" if rest else "") + "\n".join(tail) + "\n"


COMSOL_GRID_HEADER = "%Grid"

COMSOL_DATA_HEADER = "%Data"
COMSOL_LENGTH_SCALE_NM = 1e9


def _read_comsol(path: Path) -> RadialGrid:
    import numpy as np

    lines = [line for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    if not lines or lines[0].strip() != COMSOL_GRID_HEADER:
        raise GridFormatError(
            f"{path.name!r} does not begin with {COMSOL_GRID_HEADER!r}. A COMSOL grid table "
            "carries that header, one line per axis, then a %Data header."
        )
    try:
        split = next(i for i, line in enumerate(lines) if line.strip() == COMSOL_DATA_HEADER)
    except StopIteration:
        raise GridFormatError(
            f"{path.name!r} carries no {COMSOL_DATA_HEADER!r} header, so its axes and its values "
            "cannot be told apart."
        ) from None
    axes = lines[1:split]
    if len(axes) != 2:
        raise GridFormatError(
            f"{path.name!r} declares {len(axes)} coordinate axes between {COMSOL_GRID_HEADER!r} "
            f"and {COMSOL_DATA_HEADER!r}. This release reads two-dimensional (r, z) tables only."
        )
    r_nm = np.fromstring(axes[0], sep=" ") * COMSOL_LENGTH_SCALE_NM
    z_nm = np.fromstring(axes[1], sep=" ") * COMSOL_LENGTH_SCALE_NM
    rows = [np.fromstring(line, sep=" ") for line in lines[split + 1 :]]
    widths = {row.size for row in rows}
    if len(widths) != 1:
        raise GridFormatError(
            f"{path.name!r} has rows of {len(widths)} different lengths "
            f"({', '.join(str(width) for width in sorted(widths))}). Every data row of a grid "
            "table carries one value per r sample."
        )
    return RadialGrid.from_axes(r_nm, z_nm, np.vstack(rows))
