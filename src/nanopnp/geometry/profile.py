"""The pore profile fixture: a closed ``(r, z)`` polygon, validated at the boundary."""

from __future__ import annotations

import hashlib
import math
import re
from pathlib import Path
from typing import TYPE_CHECKING

import yaml
from pydantic import BaseModel, ConfigDict, Field, model_validator

from nanopnp.core.documents import UnreadDocumentError, load_yaml
from nanopnp.core.errors import InvalidValueError
from nanopnp.core.hashing import content_hash
from nanopnp.core.paths import profile_file
from nanopnp.io.artefact import PROFILE_ARTEFACT_SCHEMA
from nanopnp.io.store import atomic_write_bytes

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

PROFILE_SCHEMA: str = PROFILE_ARTEFACT_SCHEMA

PAYLOAD_NAME = "profile"
"""The payload key of stage 4's conditioned profile."""

REFERENCE_SOURCES: frozenset[str] = frozenset({"model-report", "author-supplied"})

PIPELINE_SOURCE: str = "pipeline"

HAND_EDIT_SOURCE: str = "hand-edit"

MEASUREMENT_TOL: float = 1e-9


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ProfileProvenance(_Strict):
    """Where a profile came from, and what was measured on it."""

    source: str
    citation: str
    sha256: str
    vertex_count: int
    min_vertex_spacing_nm: float
    min_feature_size_nm: float
    signed_area_nm2: float


class PoreProfile(_Strict):
    """A closed pore-boundary polygon in the ``(r, z)`` half-plane, in nm.

    Raises
    ------
    ValueError
        At construction, if the loop is not a valid simple closed polygon.
    """

    model_config = ConfigDict(extra="forbid")

    schema_id: str = Field(alias="schema")
    name: str
    description: str | None = None
    provenance: ProfileProvenance
    vertices: list[tuple[float, float]]

    @model_validator(mode="after")
    def _check_polygon(self) -> PoreProfile:
        import numpy as np

        points = self.as_array()
        if len(points) < 3:
            raise ValueError(
                f"A closed polygon needs at least three vertices, and it has {len(points)}."
            )
        # First: a NaN coordinate fails no comparison, so every test below it,
        # the half-plane test included, would pass it by.
        finite = np.isfinite(points).all(axis=1)
        if not finite.all():
            index = int(np.flatnonzero(~finite)[0])
            raise ValueError(
                f"The vertex {index} is ({points[index, 0]}, {points[index, 1]}). Every "
                "coordinate must be a finite number of nanometres."
            )
        if float(points[:, 0].min()) < 0.0:
            index = int(np.argmin(points[:, 0]))
            raise ValueError(
                "A vertex radius must be non-negative in the (r, z) half-plane. The smallest is "
                f"{float(points[index, 0]):.6g} nm, at the vertex {index}."
            )
        check_loop(points)
        if abs(signed_area(points)) <= 0.0:
            raise ValueError("This polygon encloses no area.")
        return self

    @model_validator(mode="after")
    def _check_provenance_describes_these_vertices(self) -> PoreProfile:
        points = self.as_array()
        if self.provenance.vertex_count != len(points):
            raise ValueError(
                f"provenance.vertex_count is {self.provenance.vertex_count}, but the table "
                f"carries {len(points)} vertices."
            )
        recorded = {
            "min_vertex_spacing_nm": (
                self.provenance.min_vertex_spacing_nm,
                min_vertex_spacing(points),
            ),
            "min_feature_size_nm": (self.provenance.min_feature_size_nm, min_feature_size(points)),
            "signed_area_nm2": (self.provenance.signed_area_nm2, signed_area(points)),
        }
        for key, (claimed, measured) in recorded.items():
            if not abs(claimed - measured) <= MEASUREMENT_TOL:  # NaN fails
                raise ValueError(
                    f"provenance.{key} is {claimed!r}, but these vertices give {measured!r}. The "
                    "provenance block does not describe this polygon."
                )
        return self

    @property
    def is_reference(self) -> bool:
        """Whether this profile is the reference geometry."""
        return self.provenance.source in REFERENCE_SOURCES

    def as_array(self) -> np.ndarray:
        """Return the vertices as an ``(n, 2)`` float64 array of ``(r, z)`` in nm."""
        import numpy as np

        return np.asarray(self.vertices, dtype=np.float64).reshape(-1, 2)

    @property
    def extent_r_nm(self) -> tuple[float, float]:
        """``(min, max)`` radius over the loop, in nm."""
        radii = self.as_array()[:, 0]
        return float(radii.min()), float(radii.max())

    @property
    def extent_z_nm(self) -> tuple[float, float]:
        """``(min, max)`` axial coordinate over the loop, in nm."""
        axial = self.as_array()[:, 1]
        return float(axial.min()), float(axial.max())

    @property
    def is_clockwise(self) -> bool:
        """Whether the loop runs clockwise in ``(r, z)``."""
        return signed_area(self.as_array()) < 0.0


def profile_digest(profile: PoreProfile) -> str:
    """Return the canonical digest of a validated profile's payload.

    Over the validated document rather than the file's bytes, so reformatting is the same input.
    """
    return content_hash(PROFILE_SCHEMA, profile.model_dump(by_alias=True, mode="json"))


def signed_area(points: np.ndarray) -> float:
    """Return the shoelace signed area of a closed loop, in nm^2; negative if clockwise."""
    import numpy as np

    following = np.roll(points, -1, axis=0)
    return float(0.5 * np.sum(points[:, 0] * following[:, 1] - following[:, 0] * points[:, 1]))


def min_vertex_spacing(points: np.ndarray) -> float:
    """Return the shortest edge of the closed loop, in nm."""
    import numpy as np

    return float(np.min(np.linalg.norm(np.roll(points, -1, axis=0) - points, axis=1)))


LOCAL_EDGES: int = 2


def min_feature_size(points: np.ndarray, *, local_edges: int = LOCAL_EDGES) -> float:
    """Return the smallest distance from a vertex to a non-local edge, in nm."""
    return float(feature_sizes(points, local_edges=local_edges).min())


def feature_sizes(points: np.ndarray, *, local_edges: int = LOCAL_EDGES) -> np.ndarray:
    """Return each vertex's distance to its nearest non-local edge, in nm."""
    import numpy as np

    count = len(points)
    starts = points
    span = np.roll(points, -1, axis=0) - starts
    length_squared = np.einsum("ij,ij->i", span, span)
    safe = np.where(length_squared > 0.0, length_squared, 1.0)
    edge = np.arange(count)
    sizes = np.empty(count)
    # On a loop so short that the neighbourhood would swallow every edge — a
    # triangle, a quadrilateral — it shrinks to the two incident edges, which
    # leaves the measure defined rather than empty. It cannot bite on a profile
    # of any realistic size.
    neighbourhood = min(local_edges, max(1, (count - 1) // 2))
    for vertex in range(count):
        local = np.minimum((edge - vertex) % count, (vertex - edge - 1) % count) < neighbourhood
        offset = points[vertex] - starts
        parameter = np.clip(np.einsum("ij,ij->i", offset, span) / safe, 0.0, 1.0)
        distance = np.linalg.norm(offset - parameter[:, None] * span, axis=1)
        sizes[vertex] = np.min(distance[~local])
    return sizes


def plane_crossings(profile: PoreProfile | np.ndarray, z_nm: float) -> tuple[float, ...]:
    """Return the radii, sorted ascending, at which a closed polygon crosses ``z = z_nm``."""
    import numpy as np

    points = profile.as_array() if isinstance(profile, PoreProfile) else profile
    starts = points
    ends = np.roll(points, -1, axis=0)
    z0, z1 = starts[:, 1], ends[:, 1]
    lower = np.minimum(z0, z1)
    upper = np.maximum(z0, z1)
    crossing = (lower <= z_nm) & (z_nm < upper)
    if not bool(np.any(crossing)):
        return ()
    fraction = (z_nm - z0[crossing]) / (z1[crossing] - z0[crossing])
    radii = starts[crossing, 0] + fraction * (ends[crossing, 0] - starts[crossing, 0])
    return tuple(sorted(float(value) for value in radii))


def check_loop(points: np.ndarray) -> None:
    """Raise ``ValueError`` unless ``points`` is a simple closed loop with no repeated vertex."""
    _check_no_repeats(points)
    _check_simple(points)


def _check_no_repeats(points: np.ndarray) -> None:
    import numpy as np

    if bool(np.all(points[0] == points[-1])):
        raise ValueError(
            "the last vertex repeats the first, but the closing edge is implied and needs no "
            "repeated vertex"
        )
    order = np.lexsort((points[:, 1], points[:, 0]))
    sorted_points = points[order]
    same = np.all(np.diff(sorted_points, axis=0) == 0.0, axis=1)
    if bool(np.any(same)):
        first = int(np.argmax(same))
        r, z = sorted_points[first]
        pair = sorted((int(order[first]), int(order[first + 1])))
        raise ValueError(
            f"two vertices coincide at (r, z) = ({r:.6g}, {z:.6g}) nm: vertices {pair[0]} and "
            f"{pair[1]}"
        )


def _check_simple(points: np.ndarray) -> None:
    import numpy as np

    count = len(points)
    ends = np.roll(points, -1, axis=0)
    for i in range(count):
        # The edges after the next one, which shares a vertex; the last edge shares the first's.
        later = slice(i + 2, count - 1 if i == 0 else count)
        crossed = _segments_cross(points[i], ends[i], points[later], ends[later])
        if bool(np.any(crossed)):
            j = i + 2 + int(np.argmax(crossed))
            raise ValueError(
                f"the loop is not simple: edge {i} from (r, z) = "
                f"({points[i][0]:.6g}, {points[i][1]:.6g}) crosses edge {j} from "
                f"({points[j][0]:.6g}, {points[j][1]:.6g}) nm"
            )


def _orientation(a: np.ndarray, b: np.ndarray, c: np.ndarray) -> np.ndarray:
    found: np.ndarray = (b[..., 0] - a[..., 0]) * (c[..., 1] - a[..., 1]) - (
        b[..., 1] - a[..., 1]
    ) * (c[..., 0] - a[..., 0])
    return found


def _segments_cross(a: np.ndarray, b: np.ndarray, c: np.ndarray, d: np.ndarray) -> np.ndarray:
    # One segment (a, b) against each of the segments (c, d), touching counted as crossing.
    d1, d2 = _orientation(c, d, a), _orientation(c, d, b)
    d3, d4 = _orientation(a, b, c), _orientation(a, b, d)
    apart = (d1 != 0.0) & (d2 != 0.0) & (d3 != 0.0) & (d4 != 0.0)
    crossed: np.ndarray = apart & ((d1 > 0.0) != (d2 > 0.0)) & ((d3 > 0.0) != (d4 > 0.0))
    for point, start, end, turn in ((a, c, d, d1), (b, c, d, d2), (c, a, b, d3), (d, a, b, d4)):
        crossed |= (turn == 0.0) & _on_segment(start, end, point)
    return crossed


def _on_segment(start: np.ndarray, end: np.ndarray, point: np.ndarray) -> np.ndarray:
    import numpy as np

    inside = (np.minimum(start, end) <= point) & (point <= np.maximum(start, end))
    found: np.ndarray = np.all(inside, axis=-1)
    return found


def load_profile(name_or_path: str | Path) -> PoreProfile:
    """Load and validate a pore-profile fixture by name or by path.

    Raises
    ------
    InvalidValueError
        If the fixture's schema is not understood.
    pydantic.ValidationError
        If it fails the polygon gate.
    """
    path = (
        Path(name_or_path)
        if isinstance(name_or_path, Path) or Path(name_or_path).suffix in {".yaml", ".yml"}
        else profile_file(str(name_or_path))
    )
    if path.is_dir():
        raise InvalidValueError("The path is a folder. Give the file in it.", file=str(path))
    try:
        raw = load_yaml(path.read_text(encoding="utf-8"))
    except UnicodeDecodeError:
        raise InvalidValueError(
            "The file is not UTF-8 text. Save it as UTF-8.", file=str(path)
        ) from None
    except UnreadDocumentError as error:
        raise InvalidValueError(error.message, file=str(path)) from None
    except yaml.YAMLError as error:
        raise InvalidValueError(f"The file is not valid YAML: {error}", file=str(path)) from error
    schema = raw.get("schema") if isinstance(raw, dict) else None
    if schema != PROFILE_SCHEMA:
        raise InvalidValueError(
            f"The schema is {schema!r}. It must be {PROFILE_SCHEMA!r}.", file=str(path)
        )
    return PoreProfile.model_validate(raw)


def write_profile(profile: PoreProfile, path: Path) -> Path:
    """Write ``profile`` as a ``nanopnp/profile/v0.5`` document that :func:`load_profile` reads."""
    document = profile.model_dump(by_alias=True, mode="json", exclude_none=True)
    document["vertices"] = [[float(r), float(z)] for r, z in profile.vertices]
    path.parent.mkdir(parents=True, exist_ok=True)
    text = yaml.safe_dump(document, sort_keys=False, default_flow_style=None, width=100)
    # As bytes: text mode ends lines with CRLF on Windows, which moves the sha256 a plan holds.
    atomic_write_bytes(path, text.encode("utf-8"))
    return path


def profile_from_csv(
    path: Path, *, name: str, source: str, citation: str, description: str | None = None
) -> PoreProfile:
    """Derive a profile fixture from a delivered ``r,z`` table.

    Raises
    ------
    InvalidValueError
        If a line is not a pair of numbers.
    pydantic.ValidationError
        If the loop fails the polygon gate.
    """
    import numpy as np

    raw = path.read_bytes()
    rows: list[tuple[float, float]] = []
    for number, line in enumerate(raw.decode("utf-8").splitlines(), start=1):
        text = line.split("#", 1)[0].strip()
        if not text:
            continue
        fields = text.split(",")
        if len(fields) != 2:
            raise InvalidValueError(
                f"The line is {line.strip()!r}. Write 'r,z' in nm.", file=f"{path}:{number}"
            )
        try:
            rows.append((float(fields[0]), float(fields[1])))
        except ValueError as error:
            raise InvalidValueError(
                f"{line.strip()!r} is not a pair of numbers.", file=f"{path}:{number}"
            ) from error

    points = np.asarray(rows, dtype=np.float64)
    return PoreProfile(
        schema=PROFILE_SCHEMA,
        name=name,
        description=description,
        provenance=ProfileProvenance(
            source=source,
            citation=citation,
            sha256=hashlib.sha256(raw).hexdigest(),
            vertex_count=len(rows),
            min_vertex_spacing_nm=min_vertex_spacing(points),
            min_feature_size_nm=min_feature_size(points),
            signed_area_nm2=signed_area(points),
        ),
        vertices=rows,
    )


def _numbers(fields: list[str]) -> list[float] | None:
    try:
        values = [float(field) for field in fields]
    except ValueError:
        return None
    return values if all(math.isfinite(value) for value in values) else None


def vertices_from_text(text: str) -> list[tuple[float, float]]:
    """Read a loop's vertices from pasted rows, in nm.

    A comma, a tab or spaces stand between numbers and ``#`` starts a comment. A first line
    with no number is a header. A line of three numbers is a vertex's number, r and z; a line of
    two is r and z. Where every line holds a vertex's number, the vertices are returned in the
    order of their numbers, so that rows copied from a table sorted by r or z read back in the
    loop's order.

    Raises
    ------
    InvalidValueError
        If a line is not two or three numbers, naming its line.
    """
    rows: list[tuple[float, float]] = []
    numbers: list[float] = []
    first = True
    for number, line in enumerate(text.splitlines(), start=1):
        content = line.split("#", 1)[0].strip()
        if not content:
            continue
        fields = [field.strip('"') for field in re.split(r"[,\s]+", content) if field]
        values = _numbers(fields)
        if first and not any(_numbers([field]) for field in fields):
            first = False
            continue
        first = False
        if values is None or len(values) not in (2, 3):
            raise InvalidValueError(
                f"Line {number} reads “{content}”. Write r and z in nm, or the vertex's "
                "number, r and z."
            )
        rows.append((values[-2], values[-1]))
        if len(values) == 3:
            numbers.append(values[0])
    if rows and len(numbers) == len(rows):
        return [row for _, row in sorted(zip(numbers, rows, strict=True), key=lambda each: each[0])]
    return rows
