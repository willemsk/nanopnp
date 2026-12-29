"""The region's record and its file, and a profile put into the region's frame."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

import yaml
from pydantic import BaseModel, ConfigDict, Field

from nanopnp.core.documents import load_yaml
from nanopnp.core.errors import InvalidValueError
from nanopnp.core.hashing import Canonicalisable
from nanopnp.geometry.outlines import RegionOutlines
from nanopnp.geometry.pore import IdealisedRegionRecord
from nanopnp.io.artefact import REGION_SCHEMA

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

GRID_NM = 1e-9


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class MembraneRecord(_Strict):
    """The bilayer as assembled: its slab, its frame shift and its inner edge."""

    thickness_nm: float
    centre_z_nm: float
    inner_trans_nm: float
    inner_cis_nm: float
    clearance_nm: float | None = None

    @property
    def half_thickness_nm(self) -> float:
        """Half the bilayer thickness, in nm."""
        return 0.5 * self.thickness_nm


class FilledHoles(_Strict):
    """The pockets of fluid the offset enclosed, which no ion can reach, filled and recorded."""

    count: int
    area_nm2: float
    centroids_nm: list[tuple[float, float]] = Field(default_factory=list)


class ExclusionRecord(_Strict):
    """The ion-exclusion shell's outer loop and what its construction measured."""

    offset_nm: float
    h_c_nm: float
    constants: dict[str, Canonicalisable]
    loop: list[tuple[float, float]]
    holes: FilledHoles
    removed_vertices: int
    distance_nm: tuple[float, float]

    def points(self) -> np.ndarray:
        """Return the loop as an ``(n, 2)`` float64 array."""
        import numpy as np

        return np.asarray(self.loop, dtype=np.float64).reshape(-1, 2)

    def summary(self) -> dict[str, Canonicalisable]:
        """Return the shell's entry in the manifest's Geometry group."""
        return {
            "offset_nm": self.offset_nm,
            "h_c_nm": self.h_c_nm,
            "loop_vertices": len(self.loop),
            "removed_vertices": self.removed_vertices,
            "holes": self.holes.model_dump(mode="json"),
            "distance_nm": list(self.distance_nm),
        }


class RegionRecord(_Strict):
    """Stage 5's artefact: everything :func:`build_region` needs, and what it measured.

    Parameters
    ----------
    profile
        The pore polygon's vertices in the model frame, in nm.
    axis_split_nm
        The profile's model-frame z extent, in nm.
    exclusion
        The ion-exclusion shell, or ``None`` without one.
    """

    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    schema_id: str = Field(alias="schema", default=REGION_SCHEMA)
    profile: list[tuple[float, float]]
    membrane: MembraneRecord
    reservoir_radius_nm: float
    axis_split_nm: tuple[float, float]
    junction_nm: dict[str, float]
    face_areas_nm2: dict[str, float] = Field(default_factory=dict)
    edge_counts: dict[str, int] = Field(default_factory=dict)
    exclusion: ExclusionRecord | None = None

    def points(self) -> np.ndarray:
        """Return the model-frame profile as an ``(n, 2)`` float64 array."""
        import numpy as np

        return np.asarray(self.profile, dtype=np.float64).reshape(-1, 2)

    @property
    def is_idealised(self) -> bool:
        """Return False: the region is a structure's outline."""
        return False

    @property
    def has_exclusion(self) -> bool:
        """Return whether the region carries an ion-exclusion shell."""
        return self.exclusion is not None

    @property
    def membrane_centre_z_nm(self) -> float:
        """Return the membrane's centre in the structure's frame, the frame shift."""
        return self.membrane.centre_z_nm

    def outlines_nm(self) -> RegionOutlines:
        """Return the profile, the membrane face from its inner chord out, and the shell, in nm."""
        import numpy as np

        membrane = self.membrane
        half = membrane.half_thickness_nm
        # The face stage 5 meshes (_membrane_face): from the inner chord out.
        outer = self.reservoir_radius_nm + half
        return RegionOutlines(
            pore_nm=self.points(),
            membrane_nm=np.array(
                [
                    (membrane.inner_trans_nm, -half),
                    (outer, -half),
                    (outer, half),
                    (membrane.inner_cis_nm, half),
                ]
            ),
            exclusion_nm=None if self.exclusion is None else self.exclusion.points(),
            membrane_half_thickness_nm=half,
            membrane_centre_z_nm=membrane.centre_z_nm,
            reservoir_radius_nm=self.reservoir_radius_nm,
            z_extent_nm=self.axis_split_nm,
        )

    def summary(self) -> dict[str, Canonicalisable]:
        """Return what the manifest's Geometry group records as ``region``."""
        summary: dict[str, Canonicalisable] = {
            "frame_shift_nm": self.membrane.centre_z_nm,
            "thickness_nm": self.membrane.thickness_nm,
            "reservoir_radius_nm": self.reservoir_radius_nm,
            "chord": {
                "trans_nm": self.membrane.inner_trans_nm,
                "cis_nm": self.membrane.inner_cis_nm,
                "clearance_nm": self.membrane.clearance_nm,
            },
            "junction_nm": dict(sorted(self.junction_nm.items())),
            "axis_split_nm": list(self.axis_split_nm),
            "face_areas_nm2": dict(sorted(self.face_areas_nm2.items())),
            "edge_counts": dict(sorted(self.edge_counts.items())),
            "profile_vertices": len(self.profile),
        }
        if self.exclusion is not None:
            summary["exclusion"] = self.exclusion.summary()
        return summary


def write_region(record: RegionRecord | IdealisedRegionRecord, path: Path) -> Path:
    """Write ``record`` as ``nanopnp/region/v0.5`` YAML that :func:`read_region` reads back."""
    document = record.model_dump(by_alias=True, mode="json")
    if isinstance(record, IdealisedRegionRecord) and record.wall_nm is None:
        del document["wall_nm"]
    if isinstance(record, RegionRecord):
        document["profile"] = [[float(r), float(z)] for r, z in record.profile]
        if record.exclusion is None:
            del document["exclusion"]
        else:
            document["exclusion"]["loop"] = [[float(r), float(z)] for r, z in record.exclusion.loop]
    path.parent.mkdir(parents=True, exist_ok=True)
    text = yaml.safe_dump(document, sort_keys=False, default_flow_style=None, width=100)
    path.write_text(text, encoding="utf-8")
    return path


def read_region(path: Path) -> RegionRecord | IdealisedRegionRecord:
    """Read a ``nanopnp/region/v0.5`` record; one with a ``pore`` key is an idealised pore's.

    Raises
    ------
    InvalidValueError
        If the file is not UTF-8 text or not YAML, or the document declares another schema.
    """
    try:
        raw = load_yaml(path.read_text(encoding="utf-8"))
    except UnicodeDecodeError:
        raise InvalidValueError(
            "The file is not UTF-8 text. Save it as UTF-8.", file=str(path)
        ) from None
    except yaml.YAMLError as error:
        raise InvalidValueError(f"The file is not valid YAML: {error}", file=str(path)) from error
    schema = raw.get("schema") if isinstance(raw, dict) else None
    if schema != REGION_SCHEMA:
        raise InvalidValueError(
            f"The schema is {schema!r}. It must be {REGION_SCHEMA!r}.", file=str(path)
        )
    if isinstance(raw, dict) and "pore" in raw:
        return IdealisedRegionRecord.model_validate(raw)
    return RegionRecord.model_validate(raw)


def read_idealised_region(path: Path) -> IdealisedRegionRecord:
    """Read an idealised pore's ``nanopnp/region/v0.5`` record.

    Raises
    ------
    InvalidValueError
        If the document declares another schema, or is the region of a structure.
    """
    match read_region(path):
        case IdealisedRegionRecord() as record:
            return record
        case _:
            raise InvalidValueError(
                f"{path} is the region of a structure, not an idealised pore's."
            )


def on_grid(values_nm: np.ndarray) -> np.ndarray:
    """Return ``values_nm`` rounded to the nearest multiple of :data:`GRID_NM`."""
    import numpy as np

    steps = float(round(1.0 / GRID_NM))
    rounded: np.ndarray = np.rint(np.asarray(values_nm, dtype=np.float64) * steps) / steps
    return rounded


def to_model_frame(points: np.ndarray, centre_z_nm: float) -> np.ndarray:
    """Return ``points`` moved into the model frame, ``z <- z - centre_z_nm``."""
    shifted = points.copy()
    shifted[:, 1] = shifted[:, 1] - centre_z_nm
    return shifted
