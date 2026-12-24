"""The sweep plan: the points, the warm-start forest, and every check made before a solve."""

from __future__ import annotations

import json
import logging
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from functools import cached_property, lru_cache
from itertools import product
from math import prod
from pathlib import Path
from typing import cast

from nanopnp.core.errors import EXIT_CASE, InvalidValueError, NanopnpError, worded
from nanopnp.core.hashing import (
    Canonicalisable,
    canonical,
    content_hash,
    decode_floats,
    file_hash,
    short,
)
from nanopnp.core.paths import correction_source
from nanopnp.io.artefact import SWEEP_SCHEMA, CaseArtefact
from nanopnp.io.case import (
    CaseDocument,
    CaseValidationError,
    FieldValue,
    UnsupportedCaseSection,
)
from nanopnp.io.case_paths import (
    UnknownCasePathError,
    field_at,
    substitute,
)
from nanopnp.io.resolved import ResolvedCase
from nanopnp.io.store import atomic_write_bytes
from nanopnp.materials.corrections import load_corrections
from nanopnp.mesh.sizing import resolve_wall_size
from nanopnp.pipeline.case import load_case, resolve, solved_element_order
from nanopnp.pipeline.run import input_files
from nanopnp.sweep.document import Axis, SweepDocument, load_sweep, merged

logger = logging.getLogger(__name__)

__all__ = [
    "MESH_ERROR",
    "PLAN_FILENAME",
    "POINT_SCHEMA",
    "SIZE_SCALE",
    "WARM_START_BARRIERS",
    "Outline",
    "Point",
    "SweepPlan",
    "SweepPlanError",
    "build_plan",
    "outline_plan",
    "plan_from_document",
    "read_plan",
    "write_plan",
]

PLAN_FILENAME = "plan.json"

POINT_SCHEMA = "nanopnp/sweep/point/v0.5"

ID_LENGTH = 12

RECTIFICATION = "rectification"

REVERSAL_CROSSING = "reversal_crossing"

MESH_ERROR = "mesh_error"

SIZE_SCALE = "numerics.mesh.size_scale"

BIAS = "boundary_conditions.bias_V"

SWEEP_ONLY_OUTPUTS = (RECTIFICATION, REVERSAL_CROSSING, MESH_ERROR)
"""The outputs a sweep takes over its members, which no member is asked for."""

WARM_START_BARRIERS: tuple[str, ...] = (
    # A model file may move anything a barrier below names, so a point on a model axis is its
    # own warm-start component.
    "models",
    # A cross-mesh transfer is a point evaluation outside the source domain,
    # which returns a plausible number rather than raising, and ``transfer``
    # refuses it. ``numerics.mesh`` is the same barrier one step earlier: the
    # mesher, its wall size and its boundary layer all move the mesh a member is
    # solved on, so VAL-04's mesh-convergence study severs here even though no
    # axis of it names a mesh file.
    "inputs.mesh",
    "numerics.mesh",
    # The same barrier further upstream still, since stages 5 and 6 generate the
    # mesh from them: the structure and its contour, the membrane and the
    # reservoir, and a supplied profile each move it.
    "structure",
    "geometry",
    "inputs.profile",
    # Under ``charge:`` but a geometry key all the same: a non-zero offset makes
    # stage 5 build the ion-exclusion shell, which moves the mesh.
    # ``dielectric_transition_nm`` moves only a coefficient, and does not sever.
    "charge.exclusion_offset_nm",
    # The element spaces. A coefficient vector is a function only relative to a
    # space, and ``load_initial`` gates on ``model.elements`` exactly as
    # ``restore`` does.
    "numerics.elements",
    # Not a space, and gated anyway: the reference mode of NUM-14 exists to
    # compare two numbers, and a comparison whose two sides were reached through
    # each other is not one (section 5.3.2, and ``state.SPACE_KEYS``).
    "numerics.stabilisation",
    # The declared field set: a model solving for a velocity and one that does
    # not are two different spaces however equal everything else is.
    "physics.model",
    "physics.flow",
    # It moves which degrees of freedom are constrained without moving any count.
    "boundary_conditions.ground",
)

PROTONATION_BARRIERS: tuple[str, ...] = ("charge.ph", "charge.titration", "charge.forcefield")
"""Barriers too where stage 2 smears the protonated atoms: the hydrogens then move the mesh."""

CHARGE_EDITS = "charge.edits"


class SweepPlanError(NanopnpError):
    """A sweep cannot be planned as written; the message names what was wrong and where."""

    exit_code = EXIT_CASE


@dataclass(frozen=True)
class Point:
    """One member of a sweep: what it varies, where it sits, and who it starts from.

    Parameters
    ----------
    point_id
        The leading hex characters of the content hash of the assignments: the identity.
    wave
        The point's depth in the warm-start forest.
    """

    index: int
    point_id: str
    coordinates: tuple[int, ...]
    assignments: Mapping[str, FieldValue]
    parent: int | None
    wave: int
    name: str

    def summary(self) -> dict[str, Canonicalisable]:
        """Return this point as the plan file records it."""
        return {
            "index": self.index,
            "id": self.point_id,
            "coordinates": list(self.coordinates),
            "assignments": dict(self.assignments),
            "parent": self.parent,
            "wave": self.wave,
            "name": self.name,
        }


@dataclass(frozen=True)
class SweepPlan:
    """Every point of a sweep, ordered by wave, with the checks already made.

    Parameters
    ----------
    base_hash
        Content hash of the validated base case document.
    lines
        The members that differ only in ``bias_V``, each line in increasing bias.
    ladders
        The members that differ only in ``numerics.mesh.size_scale``, three or more to a
        ladder, each from its coarsest mesh to its finest.
    ladder_rtols, ladder_element_orders
        Each ladder's ``numerics.nonlinear.rtol`` and the highest element order its model
        solves, read when planned so that collection needs no base case.
    workers
        The default worker count for a local dispatch; outside the plan hash.
    """

    name: str
    base_path: Path
    base_hash: str
    document: Mapping[str, Canonicalisable]
    points: tuple[Point, ...]
    rectification: bool = False
    pairs: tuple[tuple[int, int], ...] = ()
    crossing: bool = False
    lines: tuple[tuple[int, ...], ...] = ()
    mesh_error: bool = False
    ladders: tuple[tuple[int, ...], ...] = ()
    ladder_rtols: tuple[float, ...] = ()
    ladder_element_orders: tuple[int, ...] = ()
    warnings: tuple[str, ...] = ()
    wall_distance: Mapping[str, Canonicalisable] = field(default_factory=dict)
    files: Mapping[str, str] = field(default_factory=dict)
    workers: int | None = None
    variables: Mapping[str, Canonicalisable] = field(default_factory=dict)
    _resolved_members: tuple[ResolvedCase, ...] | None = field(
        default=None, repr=False, compare=False
    )
    _resolved_beside: Path | None = field(default=None, repr=False, compare=False)

    @cached_property
    def hash(self) -> str:
        """Return the plan's content hash: what it enumerates, not what it produced."""
        payload: dict[str, Canonicalisable] = {
            "name": self.name,
            "document": dict(self.document),
            "points": [point.summary() for point in self.points],
        }
        if self.variables:
            payload["variables"] = dict(self.variables)
        return content_hash(
            SWEEP_SCHEMA,
            payload,
            {"base_case": self.base_hash, **{f"file {path}": d for path, d in self.files.items()}},
        )

    def waves(self) -> tuple[tuple[int, int], ...]:
        """Return each wave as a half-open (first, last + 1) index range."""
        ranges: list[tuple[int, int]] = []
        for point in self.points:
            if point.wave == len(ranges):
                ranges.append((point.index, point.index + 1))
            else:
                first, _ = ranges[point.wave]
                ranges[point.wave] = (first, point.index + 1)
        return tuple(ranges)

    def point(self, index: int) -> Point:
        """Return one point by index; refuse an index this plan does not enumerate."""
        if not 0 <= index < len(self.points):
            raise SweepPlanError(
                f"This plan enumerates {len(self.points)} points, 0 to "
                f"{len(self.points) - 1}. There is no point {index}."
            )
        return self.points[index]

    def base_case(self) -> CaseDocument:
        """Return the base case from disk, refusing one whose hash has moved."""
        try:
            base = load_case(self.base_path)
        except FileNotFoundError as error:
            raise SweepPlanError(
                f"This plan's base case {self.base_path} is not there: "
                f"{str(error).rstrip('.')}. A member is rebuilt from the base case on disk, so "
                "the plan and the case travel together."
            ) from None
        found = CaseArtefact(base).hash
        if found != self.base_hash:
            raise SweepPlanError(
                f"This plan was built against a different {self.base_path}:\n"
                f"  planned against: {self.base_hash}\n"
                f"  on disk now:     {found}\n"
                "The case was edited, or a release that keys a case otherwise made the plan. "
                "Every member then solves a case this plan never enumerated and reports it "
                "under the plan's own point identities. Re-plan the sweep."
            )
        written = _variables_as_written(base)
        if written != dict(self.variables):
            raise SweepPlanError(
                f"This plan was built against other variables than {self.base_path} writes "
                "now:\n"
                f"  planned against: {_shown(self.variables)}\n"
                f"  on disk now:     {_shown(written)}\n"
                "Its barriers, warm-start parents and variable axes were read from the variables "
                "as written. The resolved numbers alone do not show that they moved. Re-plan "
                "the sweep."
            )
        self._check_files()
        return base

    @property
    def resolved_members(self) -> tuple[ResolvedCase, ...]:
        """Return every member resolved once beside the base case, in plan order."""
        beside = self.base_path.parent.resolve()
        if self._resolved_members is not None and self._resolved_beside == beside:
            return self._resolved_members
        built = _resolve_every_point(self.base_case(), self, beside=beside)
        object.__setattr__(self, "_resolved_members", built)
        object.__setattr__(self, "_resolved_beside", beside)
        return built

    def held_member(self, index: int) -> ResolvedCase | None:
        """Return one member as the plan holds it resolved beside its base case, or None."""
        if (
            self._resolved_members is None
            or self._resolved_beside != self.base_path.parent.resolve()
        ):
            return None
        return self._resolved_members[self.point(index).index]

    def _check_files(self) -> None:
        for path, planned in self.files.items():
            try:
                found = _digest_of_file(Path(path))
            except FileNotFoundError:
                raise SweepPlanError(
                    f"This plan was built against {path}, which is not there now (working "
                    f"directory {Path.cwd()}). A member reads its input files from the "
                    "dispatching process's working directory. Dispatch from where the plan "
                    "was built, or re-plan the sweep."
                ) from None
            if found != planned:
                raise SweepPlanError(
                    f"This plan was built against a different {path}:\n"
                    f"  planned against: {planned}\n"
                    f"  on disk now:     {found}\n"
                    "Every member then solves a file this plan never enumerated and reports it "
                    "under the plan's own point identities. Re-plan the sweep."
                )

    def case(self, index: int, *, base: CaseDocument | None = None) -> CaseDocument:
        """Return the validated case document of one member, rebuilt from the base case.

        Parameters
        ----------
        base
            A base case already read and gated, to share one parse across members.
        """
        point = self.point(index)
        return _member(self.base_case() if base is None else base, point)

    def document_record(self) -> dict[str, Canonicalisable]:
        """Return the plan as it is written to disk."""
        record: dict[str, Canonicalisable] = {
            "schema": SWEEP_SCHEMA,
            "name": self.name,
            "hash": self.hash,
            "base": {"path": str(self.base_path), "hash": self.base_hash},
            "sweep": dict(self.document),
            "rectification": self.rectification,
            "pairs": [list(pair) for pair in self.pairs],
            "warnings": list(self.warnings),
            "wall_distance": dict(self.wall_distance),
            "files": dict(self.files),
            "workers": self.workers,
            "variables": dict(self.variables),
            "waves": [list(span) for span in self.waves()],
            "points": [point.summary() for point in self.points],
        }
        if self.crossing:
            # Only where asked, so a plan written before the crossing reads as it was written.
            record["crossing"] = True
            record["lines"] = [list(line) for line in self.lines]
        if self.mesh_error:
            # Only where asked, as the crossing's.
            record["mesh_error"] = True
            record["ladders"] = [list(ladder) for ladder in self.ladders]
            record["ladder_rtols"] = list(self.ladder_rtols)
            record["ladder_element_orders"] = list(self.ladder_element_orders)
        return record


@lru_cache(maxsize=256)
def _digest_at(resolved: str, size: int, mtime_ns: int) -> str:
    return file_hash(resolved)


def _digest_of_file(path: Path) -> str:
    status = path.stat()
    return _digest_at(str(path.resolve()), status.st_size, status.st_mtime_ns)


def _planned_files(resolved: Sequence[ResolvedCase]) -> dict[str, str]:
    files: dict[str, str] = {}
    for member in resolved:
        for path in input_files(member, None).values():
            if str(path) not in files and path.is_file():
                files[str(path)] = _digest_of_file(path)
    return dict(sorted(files.items()))


def _variables_as_written(base: CaseDocument) -> dict[str, Canonicalisable]:
    record = base.variables_record
    if record is None:
        return {}
    return {
        "definitions": {name: variable.written() for name, variable in record.definitions.items()},
        "expressions": dict(record.expressions),
    }


def _member(base: CaseDocument, point: Point) -> CaseDocument:
    assignments = dict(point.assignments)
    assignments["name"] = point.name
    outputs = [word for word in base.outputs if word not in SWEEP_ONLY_OUTPUTS]
    if outputs != list(base.outputs):
        assignments["outputs"] = outputs
    return substitute(base, assignments)


def _shown(assignments: Mapping[str, FieldValue]) -> str:
    return json.dumps(dict(assignments), sort_keys=True, default=str)


def _identify(assignments: Mapping[str, FieldValue], seen: set[str]) -> str:
    digest = short(content_hash(POINT_SCHEMA, dict(assignments)), ID_LENGTH)
    # 1 and 1.0 hash as two values and solve one case, so each point is compared by its numbers.
    numbers = content_hash(POINT_SCHEMA, _by_number(dict(assignments)))
    if numbers in seen:
        raise SweepPlanError(
            f"Two points of this sweep carry the identical assignments "
            f"{_shown(assignments)}. An axis declares the same value twice, and the two "
            "members key one dataset row. Declare each value once."
        )
    if digest in seen:
        raise SweepPlanError(  # pragma: no cover - a 48-bit collision
            f"Two different points share the identity {digest!r}. Widen ID_LENGTH."
        )
    seen.update((digest, numbers))
    return digest


def _by_number(value: FieldValue) -> FieldValue:
    # Each number that is a whole one as an integer; a boolean is no number.
    if isinstance(value, float):
        return int(value) if value.is_integer() else value
    if isinstance(value, Mapping):
        return {key: _by_number(each) for key, each in value.items()}
    if isinstance(value, list | tuple):
        return [_by_number(each) for each in value]
    return value


def _moved_paths(axis: Axis, base: CaseDocument) -> tuple[str, ...]:
    # A variable axis writes no field of its own; it moves every field its variable reaches.
    record = base.variables_record
    found: dict[str, None] = {}
    for path in axis.paths():
        if not path.startswith("variables."):
            found.setdefault(path, None)
            continue
        if record is None:
            continue
        for reached in record.reaches(path.split(".")[1]):
            found.setdefault(reached, None)
    return tuple(found)


def _under(path: str, entries: Sequence[str]) -> bool:
    return any(path == entry or path.startswith(f"{entry}.") for entry in entries)


def _smears_protonated(base: CaseDocument) -> bool:
    # A supplied mesh or profile leaves the density nothing to move.
    generated = base.inputs.mesh is None and base.inputs.profile is None
    if base.structure is None or not generated:
        return False
    return base.geometry is None or base.geometry.density.atoms == "protonated"


def _edits_move_atoms(axis: Axis, base: CaseDocument) -> bool:
    # A charge edit moves no atom, so its variants share a mesh; a state or a radius moves it.
    found: set[tuple[tuple[str, str, FieldValue], ...]] = set()
    for assignments in axis.points():
        try:
            member = substitute(base, assignments)
        except (CaseValidationError, UnknownCasePathError, InvalidValueError):
            continue
        edits = member.charge.edits if member.charge is not None else []
        found.add(
            tuple(
                sorted(
                    (edit.residue, edit.kind, edit.value) for edit in edits if edit.kind != "charge"
                )
            )
        )
    return len(found) > 1


def _crossed(axis: Axis, base: CaseDocument) -> tuple[str, ...]:
    # The fields this axis moves that no warm start crosses.
    moved = _moved_paths(axis, base)
    barriers = WARM_START_BARRIERS
    if _smears_protonated(base):
        if base.inputs.pqr is None:
            barriers = (*barriers, *PROTONATION_BARRIERS)
        if any(_under(path, (CHARGE_EDITS,)) for path in moved) and _edits_move_atoms(axis, base):
            barriers = (*barriers, CHARGE_EDITS)
    return tuple(path for path in moved if _under(path, barriers))


def _barriers(document: SweepDocument, base: CaseDocument) -> tuple[bool, ...]:
    # A sample's neighbours in its list are near each other in no value, so each point is a root.
    return tuple(axis.sample is not None or bool(_crossed(axis, base)) for axis in document.axes)


WALL_SIZE_PATHS: tuple[str, ...] = (
    "electrolyte.concentration_M",
    "electrolyte.trans_concentration_M",
    "electrolyte.temperature_K",
    "electrolyte.parameters",
    "electrolyte.species",
)


def _wall_size_barriers(
    document: SweepDocument,
    base: CaseDocument,
    grid: Sequence[tuple[int, ...]],
    barriers: Sequence[bool],
    beside: Path,
) -> tuple[bool, ...]:
    candidates = [
        index
        for index, axis in enumerate(document.axes)
        if not barriers[index]
        and any(_under(path, WALL_SIZE_PATHS) for path in _moved_paths(axis, base))
    ]
    if not candidates:
        return tuple(barriers)
    sizes: dict[tuple[int, ...], float | None] = {}
    for coordinates in grid:
        try:
            assignments = merged(
                [axis.points()[i] for axis, i in zip(document.axes, coordinates, strict=True)],
                document.axes,
            )
            member = substitute(base, assignments)
        except (CaseValidationError, UnknownCasePathError, InvalidValueError):
            sizes[coordinates] = None
            continue
        if member.inputs.mesh is not None or member.numerics.mesh.wall_h_nm != "auto":
            sizes[coordinates] = None
            continue
        try:
            parameters = load_corrections(
                correction_source(member.electrolyte.parameters, base=beside)
            )
            sizes[coordinates] = resolve_wall_size(
                member, permittivity_0=parameters.solvent.permittivity.eps_r0
            ).wall_h_nm
        except (InvalidValueError, ValueError, FileNotFoundError) as error:
            raise SweepPlanError(
                f"The point {worded(dict(assignments))} generates its mesh with wall_h_nm: auto, "
                "and "
                f"its wall size cannot be resolved: {error}"
            ) from None
    flags = list(barriers)
    for index in candidates:
        lines: dict[tuple[int, ...], set[float]] = {}
        for coordinates, size in sizes.items():
            if size is None:
                continue
            rest = coordinates[:index] + coordinates[index + 1 :]
            lines.setdefault(rest, set()).add(size)
        flags[index] = any(len(values) > 1 for values in lines.values())
    return tuple(flags)


def _parent_of(
    coordinates: Sequence[int], origins: Sequence[int], barriers: Sequence[bool] = ()
) -> tuple[int, ...] | None:
    for axis in range(len(coordinates) - 1, -1, -1):
        if axis < len(barriers) and barriers[axis]:
            continue
        if coordinates[axis] != origins[axis]:
            step = -1 if coordinates[axis] > origins[axis] else 1
            moved = list(coordinates)
            moved[axis] += step
            return tuple(moved)
    return None


def _depth(
    coordinates: Sequence[int], origins: Sequence[int], barriers: Sequence[bool] = ()
) -> int:
    flags = tuple(barriers) + (False,) * (len(coordinates) - len(barriers))
    return sum(
        abs(index - origin)
        for index, origin, barrier in zip(coordinates, origins, flags, strict=True)
        if not barrier
    )


def _check_model_files(document: SweepDocument, beside: Path) -> None:
    for axis in document.axes:
        for position, assignment in enumerate(axis.points()):
            for path, value in assignment.items():
                if path.startswith("models.") and not (beside / str(value)).is_file():
                    raise SweepPlanError(
                        f"The value {position} of the axis {axis.name!r} sets {path} to "
                        f"{value!r}, which is not a file beside {beside}.",
                        case_paths=(path,),
                    )


def _check_axes(document: SweepDocument) -> None:
    for axis in document.axes:
        for position, assignment in enumerate(axis.points()):
            for path, value in assignment.items():
                if path.startswith("variables."):
                    continue  # needs the base case; _check_variable_axes
                try:
                    field_at(path).validate(value)
                except (UnknownCasePathError, CaseValidationError) as error:
                    raise SweepPlanError(
                        f"The value {position} of the axis {axis.name!r} is refused: {error}",
                        case_paths=(path,),
                    ) from None


def _check_variable_axes(document: SweepDocument, base: CaseDocument) -> None:
    for axis in document.axes:
        for position, assignment in enumerate(axis.points()):
            for path, value in assignment.items():
                if not path.startswith("variables."):
                    continue
                try:
                    substitute(base, {path: value})
                except (UnknownCasePathError, CaseValidationError) as error:
                    raise SweepPlanError(
                        f"The value {position} of the axis {axis.name!r} is refused: {error}",
                        case_paths=(path,),
                    ) from None


def _warnings(
    document: SweepDocument, barriers: Sequence[bool], base: CaseDocument
) -> tuple[str, ...]:
    found: list[str] = []
    rooted = prod(
        len(axis.points()) for axis, barrier in zip(document.axes, barriers, strict=True) if barrier
    )
    for axis, barrier in zip(document.axes, barriers, strict=True):
        if axis.sample is not None and not axis.sample.balanced:
            found.append(
                f"axis {axis.name!r} takes {axis.sample.count} points of a Sobol sample, which "
                "covers its ranges evenly only where the count is a power of 2, such as 8 or 16"
            )
        if not barrier:
            continue
        if axis.sample is not None and not _crossed(axis, base):
            found.append(
                # §5.3.4; NUM-18 for the ladder
                f"axis {axis.name!r} is a random sample, whose points start from no neighbour, so "
                f"{rooted} members of this sweep climb the full continuation ladder"
            )
            continue
        resized = (path for path in _moved_paths(axis, base) if _under(path, WALL_SIZE_PATHS))
        crossed = sorted({*_crossed(axis, base), *resized})
        found.append(
            # §5.3.2; NUM-18 for the ladder
            f"axis {axis.name!r} varies {', '.join(crossed)}, which a warm "
            "start cannot cross: a coefficient vector is a function only relative "
            "to its space and its operator, and reading one onto another either raises on a "
            "length mismatch or silently seeds Newton with a meaningless state. Each value of "
            f"this axis is therefore its own warm-start component, rooted and cold, so "
            f"{rooted} members of this sweep climb the full continuation ladder"
        )
    record = base.variables_record
    for axis in document.axes:
        unread = [
            path
            for path in axis.paths()
            if path.startswith("variables.")
            and record is not None
            and not record.reaches(path.split(".")[1])
        ]
        if unread:
            found.append(
                f"axis {axis.name!r} varies {', '.join(repr(path) for path in unread)}, which no "
                f"field of the base case reads, so its {len(axis.points())} members are one case"
            )
    return tuple(found)


def _without(dump: dict[str, Canonicalisable], path: str) -> None:
    *parents, leaf = path.split(".")
    found: Canonicalisable = dump
    for name in parents:
        found = found.get(name) if isinstance(found, dict) else None
    if isinstance(found, dict):
        found.pop(leaf, None)


def _lines_by_rest(
    points: Sequence[Point],
    resolved: Sequence[ResolvedCase],
    path: str,
    key: Callable[[ResolvedCase], float],
) -> tuple[dict[float, int], ...]:
    # Keyed by the case each point resolves to, so a value set through a variable lines up as
    # one set directly does; a variable that also moves another field keys its points apart.
    by_rest: dict[str, dict[float, int]] = {}
    for point, case in zip(points, resolved, strict=True):
        rest = case.document.model_dump(by_alias=True, mode="json", exclude={"name", "variables"})
        _without(rest, path)
        by_rest.setdefault(canonical(rest).decode("utf-8"), {})[float(key(case))] = point.index
    return tuple(by_rest.values())


def _bias(case: ResolvedCase) -> float:
    return float(case.bias_V)


def _size_scale(case: ResolvedCase) -> float:
    return float(case.document.numerics.mesh.size_scale)


def _pairs(
    points: Sequence[Point], resolved: Sequence[ResolvedCase]
) -> tuple[tuple[int, int], ...]:
    found: list[tuple[int, int]] = []
    for biases in _lines_by_rest(points, resolved, BIAS, _bias):
        for value, index in sorted(biases.items()):
            if value > 0.0 and -value in biases:
                found.append((index, biases[-value]))
    return tuple(sorted(found))


def _lines(
    points: Sequence[Point], resolved: Sequence[ResolvedCase]
) -> tuple[tuple[int, ...], ...]:
    found = [
        tuple(index for _, index in sorted(biases.items()))
        for biases in _lines_by_rest(points, resolved, BIAS, _bias)
        if len(biases) >= 2
    ]
    return tuple(sorted(found))


def _ladders(
    points: Sequence[Point], resolved: Sequence[ResolvedCase]
) -> tuple[tuple[int, ...], ...]:
    found = [
        tuple(index for _, index in sorted(scales.items(), reverse=True))
        for scales in _lines_by_rest(points, resolved, SIZE_SCALE, _size_scale)
        if len(scales) >= 3
    ]
    return tuple(sorted(found))


def _check_current(output: str, reads: str, resolved: Sequence[ResolvedCase]) -> None:
    if any("current" not in case.document.outputs for case in resolved):
        raise SweepPlanError(
            f"The base case asks for {output!r}, which {reads} each member's current_A, but "
            "not for 'current', so no member records one. Add 'current' to outputs.",
            case_paths=("outputs",),
        )


def _check_lines(
    document: SweepDocument,
    resolved: Sequence[ResolvedCase],
    lines: tuple[tuple[int, ...], ...],
) -> tuple[tuple[int, ...], ...]:
    equal = [case.name for case in resolved if case.reservoir_ratio is None]
    if equal:
        raise SweepPlanError(
            f"The base case asks for {REVERSAL_CROSSING!r}, the bias at which the current "
            f"vanishes. {len(equal)} member(s), {equal[0]!r} first, hold equal reservoirs, "
            "where it is zero by symmetry. Set electrolyte.trans_concentration_M.",
            case_paths=("electrolyte.trans_concentration_M",),
        )
    _check_current(REVERSAL_CROSSING, "interpolates", resolved)
    if not lines:
        named = ", ".join(repr(axis.name) for axis in document.axes)
        raise SweepPlanError(
            f"The base case asks for {REVERSAL_CROSSING!r}, which interpolates the current "
            "between members that differ only in 'boundary_conditions.bias_V'. No two points "
            f"of the axes {named} do. Give the sweep a bias axis of two or more values, or drop "
            "the output.",
            case_paths=("boundary_conditions.bias_V",),
        )
    return lines


def _check_ladders(
    document: SweepDocument, ladders: tuple[tuple[int, ...], ...]
) -> tuple[tuple[int, ...], ...]:
    if not ladders:
        named = ", ".join(repr(axis.name) for axis in document.axes)
        raise SweepPlanError(
            f"The base case asks for {MESH_ERROR!r}, which reads an order from three or more "
            f"members that differ only in {SIZE_SCALE!r}. No three points of the axes {named} "
            "do. Run nanopnp mesh-error on the case, give the sweep a "
            f"{SIZE_SCALE!r} axis of three or more values, or drop the output.",
            case_paths=(SIZE_SCALE,),
        )
    return ladders


@dataclass(frozen=True)
class Outline:
    """A sweep's points, enumerated and ordered, before the case of any is checked.

    It is no plan: a point of it may be one that this build cannot run, so nothing runs from it.
    :meth:`checked` makes the plan.
    """

    _document: SweepDocument = field(repr=False)
    _base: CaseDocument = field(repr=False)
    _beside: Path = field(repr=False)
    _unchecked: SweepPlan = field(repr=False)

    @property
    def points(self) -> tuple[Point, ...]:
        """The points in the order they run, each with its values, its wave and its start."""
        return self._unchecked.points

    def checked(
        self, *, check_meshes: bool = True, between: Callable[[], None] | None = None
    ) -> SweepPlan:
        """Check every point's case and return the plan; see :func:`build_plan`."""
        return _checked(
            self._unchecked,
            self._document,
            self._base,
            beside=self._beside,
            check_meshes=check_meshes,
            between=between,
        )


def build_plan(
    document: SweepDocument,
    *,
    source: Path | None = None,
    base: CaseDocument | None = None,
    check_meshes: bool = True,
    between: Callable[[], None] | None = None,
) -> SweepPlan:
    """Enumerate, check and order every point of a sweep.

    Parameters
    ----------
    base
        The base case already read, so no file is read at the sweep's base path. Its members
        are resolved beside a study's own directory, and otherwise beside the base path's.
    check_meshes
        Whether to run the mesh gate once per distinct mesh with a wall correction.
    between
        Called before each point is resolved, so that a long plan can make way for other work.
    """
    outline = outline_plan(document, source=source, base=base)
    return outline.checked(check_meshes=check_meshes, between=between)


def outline_plan(
    document: SweepDocument, *, source: Path | None = None, base: CaseDocument | None = None
) -> Outline:
    """Enumerate and order every point of a sweep, and check the case of none.

    It takes a small part of the time that :func:`build_plan` takes on a large sweep, and refuses
    what the axes alone show to be wrong.
    """
    for axis in document.axes:
        try:
            axis.check_read()
        except InvalidValueError as error:
            raise SweepPlanError(str(error)) from None
    _check_axes(document)
    base_path = document.base_path(source)
    if base is None:
        try:
            base = load_case(base_path)
        except FileNotFoundError as error:
            raise SweepPlanError(
                f"The sweep names the base case {base_path}, which is not there: {error}"
            ) from None
        beside = base_path.parent
    else:
        beside = base.models_record.base if base.models_record is not None else base_path.parent

    _check_model_files(document, beside)
    _check_variable_axes(document, base)
    axes = list(document.axes)
    shape = document.shape()
    origins = document.origins()
    grid = list(product(*(range(length) for length in shape))) if shape else [()]
    barriers = _wall_size_barriers(document, base, grid, _barriers(document, base), beside)

    seen: set[str] = set()
    enumerated: list[tuple[int, tuple[int, ...], str, Mapping[str, FieldValue]]] = []
    for coordinates in grid:
        try:
            assignments = merged(
                [axis.points()[index] for axis, index in zip(axes, coordinates, strict=True)], axes
            )
        except InvalidValueError as error:
            raise SweepPlanError(str(error), case_paths=error.case_paths) from None
        enumerated.append(
            (
                _depth(coordinates, origins, barriers),
                coordinates,
                _identify(assignments, seen),
                assignments,
            )
        )

    # Ordered by wave, and within a wave by the Cartesian product's own order.
    # ``sorted`` is stable, so the second key is the enumeration above and needs
    # no tie-breaker of its own.
    ordered = sorted(range(len(enumerated)), key=lambda position: enumerated[position][0])
    index_of: dict[tuple[int, ...], int] = {
        enumerated[position][1]: index for index, position in enumerate(ordered)
    }

    points: list[Point] = []
    for index, position in enumerate(ordered):
        depth, coordinates, point_id, values = enumerated[position]
        parent = _parent_of(coordinates, origins, barriers)
        points.append(
            Point(
                index=index,
                point_id=point_id,
                coordinates=coordinates,
                assignments=values,
                parent=None if parent is None else index_of[parent],
                wave=depth,
                name=f"{base.name}-{point_id}",
            )
        )

    unchecked = SweepPlan(
        name=document.name,
        base_path=base_path,
        base_hash=CaseArtefact(base).hash,
        document=document.summary(),
        points=tuple(points),
        rectification=RECTIFICATION in base.outputs,
        crossing=REVERSAL_CROSSING in base.outputs,
        mesh_error=MESH_ERROR in base.outputs,
        warnings=_warnings(document, barriers, base),
        workers=document.workers,
        variables=_variables_as_written(base),
    )
    return Outline(_document=document, _base=base, _beside=beside, _unchecked=unchecked)


def _checked(
    plan: SweepPlan,
    document: SweepDocument,
    base: CaseDocument,
    *,
    beside: Path,
    check_meshes: bool,
    between: Callable[[], None] | None,
) -> SweepPlan:
    resolved = _resolve_every_point(base, plan, beside=beside, between=between)
    # After the resolve, before the mesh gate: a bias set through a variable is known only once
    # each point resolves, and the refusal still comes before anything is meshed (§5.3.4).
    plan = replace(plan, pairs=_pairs(plan.points, resolved))
    if plan.rectification and not plan.pairs:
        named = ", ".join(repr(axis.name) for axis in document.axes)
        raise SweepPlanError(
            f"The base case asks for {RECTIFICATION!r}, the two-point ratio I(+V)/I(-V), "
            "which only a matched pair of members gives. No two points of the axes "
            f"{named} resolve to cases that differ only in 'boundary_conditions.bias_V' at "
            "exactly opposite values. Give the bias axis a symmetric set of values, or drop "
            "the output.",
            case_paths=("boundary_conditions.bias_V",),
        )
    if plan.rectification:
        _check_current(RECTIFICATION, "divides", resolved)
    if plan.crossing:
        plan = replace(plan, lines=_check_lines(document, resolved, _lines(plan.points, resolved)))
    if plan.mesh_error:
        ladders = _check_ladders(document, _ladders(plan.points, resolved))
        coarsest = [resolved[ladder[0]].document for ladder in ladders]
        plan = replace(
            plan,
            ladders=ladders,
            ladder_rtols=tuple(case.numerics.nonlinear.rtol for case in coarsest),
            ladder_element_orders=tuple(solved_element_order(case) for case in coarsest),
        )
    plan = replace(
        plan,
        files=_planned_files(resolved),
        _resolved_members=resolved,
        _resolved_beside=beside.resolve(),
    )
    if check_meshes:
        plan = _gate_meshes(plan, resolved)
    for warning in plan.warnings:
        logger.warning("%s", warning)
    return plan


def _resolve_every_point(
    base: CaseDocument,
    plan: SweepPlan,
    *,
    beside: Path,
    between: Callable[[], None] | None = None,
) -> tuple[ResolvedCase, ...]:
    cases: list[ResolvedCase] = []
    for point in plan.points:
        if between is not None:
            between()
        try:
            cases.append(resolve(_member(base, point), base=beside))
        except (CaseValidationError, UnknownCasePathError, UnsupportedCaseSection) as error:
            raise SweepPlanError(
                f"The point {point.index} ({point.point_id}) is not a case this build can run.\n"
                f"  assignments: {_shown(point.assignments)}\n"
                f"  {error}",
                case_paths=error.case_paths,
            ) from None
    return tuple(cases)


def _gate_meshes(plan: SweepPlan, members: Sequence[ResolvedCase]) -> SweepPlan:
    from nanopnp.mesh.ingest import IngestedMesh, ingest
    from nanopnp.numerics.measures import AXISYMMETRIC
    from nanopnp.solve.state import check_wall_distance, reads_distance, wall_distance_field

    measured: dict[str, Canonicalisable] = {}
    checked: set[tuple[str, str, float, int]] = set()
    # Memoised on what the case says about the mesh rather than on what reading
    # it produced: a plan whose 3,675 points share one mesh must read that file
    # once, and the content hash -- the thing the gate is keyed on -- is only
    # available *after* the read. Two cases naming the same file with the same
    # vocabulary mapping ingest to the same mesh by construction (§5.3.2).
    ingested_meshes: dict[tuple[str, str | None, tuple[tuple[str, str], ...]], object] = {}
    # ``members`` are the cases ``_resolve_every_point`` already resolved: a
    # second ``resolve`` over 3,675 points would be a second answer to a question
    # already asked, and slower to be no more certain of it.
    for point, resolved in zip(plan.points, members, strict=True):
        if not reads_distance(resolved):
            continue
        supplied = resolved.mesh
        if supplied is None or supplied.path is None:
            # A stored mesh passed its gates when it was made. A generated mesh does not exist
            # until the member's stage 6 runs, and meshing every distinct region here would put
            # stages 1 to 6 of the whole sweep in front of its first member. The member's solve
            # gates NUM-34 on the mesh it reads, as every solve does.
            continue
        order = int(resolved.model_options.get("order", AXISYMMETRIC.element_order))
        source = (
            str(supplied.path),
            supplied.format,
            tuple(sorted(supplied.groups.items())),
        )
        if source not in ingested_meshes:
            ingested_meshes[source] = ingest(supplied, resolved)
        ingested = cast("IngestedMesh", ingested_meshes[source])
        signature = (
            ingested.content_hash,
            resolved.wall_distance_sources,
            resolved.wall_distance_max_nm,
            order,
        )
        if signature in checked:
            continue
        checked.add(signature)
        measures = AXISYMMETRIC.at_order(order)
        distance = wall_distance_field(resolved, ingested.mesh, order=order)
        found = check_wall_distance(
            resolved, ingested.mesh, distance, coordinates=measures.coordinate_names
        )
        if found is not None:
            logger.info(
                "Mesh %s reads the wall distance d with a minimum of %.3g nm at point %d.",
                short(ingested.content_hash),
                found.minimum_nm,
                point.index,
                extra={"rule": ("NUM-34",)},
            )
            measured[ingested.content_hash] = found.summary()
    return replace(plan, wall_distance=measured)


def write_plan(plan: SweepPlan, directory: Path) -> Path:
    """Write the plan into a sweep directory and return its path."""
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / PLAN_FILENAME
    atomic_write_bytes(path, canonical(plan.document_record()) + b"\n")
    return path


def read_plan(path: Path) -> SweepPlan:
    """Read a plan back from disk, rather than rebuilding it from the sweep document."""
    if Path(path).is_dir():
        raise SweepPlanError(
            f"The path is a folder. Give the {PLAN_FILENAME} in it.", file=str(path)
        )
    try:
        parsed = decode_floats(json.loads(Path(path).read_text(encoding="utf-8")))
    except ValueError as error:  # not UTF-8, not JSON, or a float that is no number
        raise SweepPlanError(f"{path} is not a sweep's plan. It is not JSON: {error}.") from None
    if not isinstance(parsed, dict) or parsed.get("schema") != SWEEP_SCHEMA:
        found = parsed.get("schema") if isinstance(parsed, dict) else type(parsed).__name__
        raise SweepPlanError(
            f"{path} declares the schema {found!r}. This build reads {SWEEP_SCHEMA!r}."
        )
    # ``cast`` and not a check: the file was written by ``write_plan`` through
    # ``canonical``, and one that was not is refused by the schema line above.
    raw = cast("dict[str, Canonicalisable]", parsed)
    recorded = raw.get("files")
    if not isinstance(recorded, dict):
        raise SweepPlanError(
            f"{path} records no input file digests, as a plan written before they were "
            "recorded does not. Re-plan the sweep, so that its members are bound to the "
            "files it was built against."
        )
    base = raw["base"]
    points = tuple(
        Point(
            index=int(entry["index"]),
            point_id=str(entry["id"]),
            coordinates=tuple(int(value) for value in entry["coordinates"]),
            assignments=dict(entry["assignments"]),
            parent=None if entry["parent"] is None else int(entry["parent"]),
            wave=int(entry["wave"]),
            name=str(entry["name"]),
        )
        for entry in raw["points"]
    )
    plan = SweepPlan(
        name=str(raw["name"]),
        base_path=Path(str(base["path"])),
        base_hash=str(base["hash"]),
        document=dict(raw["sweep"]),
        points=points,
        rectification=bool(raw["rectification"]),
        pairs=tuple((int(a), int(b)) for a, b in raw["pairs"]),
        crossing=bool(raw.get("crossing", False)),
        lines=tuple(tuple(int(index) for index in line) for line in raw.get("lines", [])),
        mesh_error=bool(raw.get("mesh_error", False)),
        ladders=tuple(tuple(int(index) for index in ladder) for ladder in raw.get("ladders", [])),
        ladder_rtols=tuple(float(rtol) for rtol in raw.get("ladder_rtols", [])),
        ladder_element_orders=tuple(int(order) for order in raw.get("ladder_element_orders", [])),
        warnings=tuple(str(line) for line in raw["warnings"]),
        wall_distance=dict(raw["wall_distance"]),
        files={str(name): str(digest) for name, digest in recorded.items()},
        workers=None if raw.get("workers") is None else int(raw["workers"]),
        variables=dict(raw.get("variables") or {}),
    )
    # The file carries its own identities; a hand edit or a merge of two plans would
    # otherwise run other operating points under the recorded point ids (QR-12).
    for point in plan.points:
        if short(content_hash(POINT_SCHEMA, dict(point.assignments)), ID_LENGTH) != point.point_id:
            raise SweepPlanError(
                f"The point {point.index} is recorded as {point.point_id!r}, but its "
                "assignments hash to another identity. The plan was edited. Re-plan it.",
                file=str(path),
            )
    if plan.hash != raw["hash"]:
        raise SweepPlanError(
            f"The plan records the hash {raw['hash']}, but its contents hash to "
            f"{plan.hash}. The plan was edited. Re-plan it.",
            file=str(path),
        )
    return plan


def plan_from_document(path: Path, *, check_meshes: bool = True) -> SweepPlan:
    """Load a sweep document and build its plan."""
    source = Path(path)
    return build_plan(load_sweep(source), source=source, check_meshes=check_meshes)
