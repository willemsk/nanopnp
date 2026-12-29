"""The stage-2 payload: the ensemble-mean density map and its npz, OpenDX and CCP4 IO."""

from __future__ import annotations

import json
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any

from nanopnp.core.errors import worded
from nanopnp.core.hashing import Canonicalisable, content_hash
from nanopnp.density.grid import ANGSTROM_PER_NM, GridFormatError, _grid_data_module, _read_ccp4
from nanopnp.density.union import DensityGrid
from nanopnp.io.artefact import DENSITY_SCHEMA

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

PAYLOAD_NAME = "density"

_INTERCHANGE: Mapping[str, str] = {".dx": "DX", ".ccp4": "MRC", ".mrc": "MRC", ".map": "MRC"}

# FR-04's density grid spacing, 0.25-0.5 Å (SPECIFICATION.md section 5.3.1 NOTE).
GRID_SPACING_RANGE_NM: tuple[float, float] = (0.025, 0.05)

# gridData writes an OpenDX delta to seven significant figures.
SPACING_TOLERANCE_NM = 1e-6

# Above gridData's OpenDX origin rounding (5e-8 nm) and MRC float32 (1.5e-6 nm).
LATTICE_TOLERANCE_NM = 1e-5


@dataclass(frozen=True)
class DensityMap:
    """A 3D density map on the canonical stage-2 grid."""

    values: np.ndarray
    grid: DensityGrid
    header: Mapping[str, Canonicalisable]

    def __post_init__(self) -> None:
        import numpy as np

        object.__setattr__(self, "values", np.ascontiguousarray(self.values, dtype=np.float32))
        if tuple(self.values.shape) != self.grid.shape:
            raise GridFormatError(
                f"A density map of the shape {tuple(self.values.shape)} does not fit its grid "
                f"of the shape {self.grid.shape} (z, y, x)."
            )

    def digest(self) -> str:
        """Return a content hash over the values, the grid and the header."""
        return content_hash(
            f"{DENSITY_SCHEMA}/payload",
            {"values": self.values, "grid": self.grid.summary(), "header": dict(self.header)},
        )

    def write(self, path: Path) -> Path:
        """Write the map to ``path`` as compressed ``.npz``; return the path."""
        import numpy as np

        arrays: dict[str, Any] = {
            "values": self.values,
            "grid": np.asarray(json.dumps(self.grid.summary(), sort_keys=True)),
            "header": np.asarray(json.dumps(dict(self.header), sort_keys=True)),
        }
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("wb") as handle:
            np.savez_compressed(handle, **arrays)
        return path

    @classmethod
    def read(cls, path: Path) -> DensityMap:
        """Read a map from ``.npz``, OpenDX or CCP4/MRC, by suffix.

        Raises
        ------
        GridFormatError
            If the file is not a density map on a canonical grid, or its format is unreadable.
        """
        suffix = path.suffix.lower()
        if suffix == ".npz":
            return cls._read_npz(path)
        if suffix in _INTERCHANGE:
            return cls._read_interchange(path)
        raise GridFormatError(
            f"The suffix of {path.name!r} names no format. Write a density map as .npz, .dx, "
            ".ccp4, .mrc or .map."
        )

    @classmethod
    def _read_npz(cls, path: Path) -> DensityMap:
        import numpy as np

        with np.load(path, allow_pickle=False) as data:
            missing = [key for key in ("values", "grid", "header") if key not in data.files]
            if missing:
                raise GridFormatError(
                    f"{path.name!r} is not a density map. It lacks {', '.join(missing)}."
                )
            values = np.asarray(data["values"], dtype=np.float32)
            grid = DensityGrid.from_summary(json.loads(str(data["grid"])))
            header = json.loads(str(data["header"]))
        return cls(values=values, grid=grid, header=header)

    @classmethod
    def _read_interchange(cls, path: Path) -> DensityMap:
        import numpy as np

        if path.suffix.lower() == ".dx":
            module = _grid_data_module()
            data = module.Grid(str(path), file_format="DX")  # type: ignore[attr-defined]
            array = np.asarray(data.grid)
            origin_angstrom = np.asarray(data.origin, dtype=np.float64)
            delta_angstrom = np.asarray(data.delta, dtype=np.float64).reshape(-1)[:3]
        else:
            array, origin_angstrom, delta_angstrom = _read_ccp4(path)
        if array.ndim != 3:
            raise GridFormatError(
                f"{path.name!r} holds an array of the shape {tuple(array.shape)}. A density map "
                "is three-dimensional."
            )
        origin, delta = origin_angstrom / ANGSTROM_PER_NM, delta_angstrom / ANGSTROM_PER_NM
        # MRC's float32 returns 0.5 Å as 0.500000007; seven figures reads it as the double 0.05 nm.
        h = float(f"{float(delta[0]):.7g}")
        low, high = GRID_SPACING_RANGE_NM
        if not low <= h <= high:
            raise GridFormatError(
                f"{path.name!r} has a spacing of {h:g} nm, outside {low:g}-{high:g} nm, which "
                "is 0.25-0.5 A. A density map is written in angstroms. A file "
                "written in nm reads ten times too small.",
                rule=("FR-04", "IF-05"),
            )
        nx, ny, nz = (int(size) for size in array.shape)
        # An origin off the lattice would shift every value by up to h/2 if rounded.
        nodes = np.rint(origin / h)
        half_width = int(-nodes[0])
        if (
            not float(np.max(np.abs(delta - h))) <= SPACING_TOLERANCE_NM
            or not float(np.max(np.abs(origin - nodes * h))) <= LATTICE_TOLERANCE_NM
            or nx != ny
            or nx != 2 * half_width + 1
            or int(-nodes[1]) != half_width
        ):
            raise GridFormatError(
                f"{path.name!r} is not a canonical stage-2 grid. Its spacing is "
                f"{worded(delta.tolist())} nm, its origin {worded(origin.tolist())} nm and its "
                f"shape {' by '.join(str(n) for n in array.shape)}. A stage 2 grid is square in "
                "(x, y) and symmetric about the axis, with one spacing, and its nodes are integer "
                "multiples of it."
            )
        grid = DensityGrid(spacing_nm=h, half_width=half_width, z_first=int(nodes[2]), nz=nz)
        # The file's array is indexed [x, y, z]; this container indexes [z, y, x].
        values = np.transpose(array, (2, 1, 0)).astype(np.float32)
        return cls(values=values, grid=grid, header={"file": path.name})

    def export(self, path: Path) -> Path:
        """Write the map as OpenDX (``.dx``) or CCP4 (``.ccp4``, ``.mrc``, ``.map``).

        Raises
        ------
        GridFormatError
            If the suffix names no format, or GridDataFormats is not installed.
        """
        suffix = path.suffix.lower()
        if suffix == ".npz":
            return self.write(path)
        exporter = _INTERCHANGE.get(suffix)
        if exporter is None:
            raise GridFormatError(
                f"The suffix of {path.name!r} names no format for a density map. The formats "
                "are .npz, .dx, .ccp4, .mrc and .map."
            )
        import numpy as np

        module = _grid_data_module()
        data = module.Grid(  # type: ignore[attr-defined]
            grid=np.transpose(self.values, (2, 1, 0)),
            origin=tuple(value * ANGSTROM_PER_NM for value in self.grid.origin_nm),
            delta=(self.grid.spacing_nm * ANGSTROM_PER_NM,) * 3,
        )
        path.parent.mkdir(parents=True, exist_ok=True)
        data.export(str(path), file_format=exporter)
        return path
