"""The checks of a sweep's points, lines and warm starts, made before any solve."""

from __future__ import annotations

import json
from collections.abc import Callable, Hashable, Iterator, Mapping, Sequence
from dataclasses import dataclass
from functools import lru_cache
from math import prod
from pathlib import Path

from nanopnp.core.errors import EXIT_CASE, InvalidValueError, NanopnpError, listed, worded
from nanopnp.core.hashing import Canonicalisable, canonical, content_hash, file_hash, short
from nanopnp.core.paths import correction_source
from nanopnp.io.case import CaseDocument, CaseValidationError, FieldValue
from nanopnp.io.case_paths import UnknownCasePathError, field_at, substitute
from nanopnp.io.resolved import ResolvedCase
from nanopnp.materials.corrections import load_corrections
from nanopnp.mesh.sizing import resolve_wall_size
from nanopnp.pipeline.checks import solved_for
from nanopnp.pipeline.run import input_files
from nanopnp.sweep.document import Axis, SweepDocument, merged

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
    # Not a space, and gated anyway: the mode ``willems2020`` exists to
    # compare two numbers, and a comparison whose two sides were reached through
    # each other is not one (section 5.3.2, and ``state.SPACE_KEYS``).
    "numerics.stabilisation",
    # The declared field set: a model solving for a velocity and one that does
    # not are two different spaces however equal everything else is.
    "physics.model",
    "physics.flow",
    # The same field names at the same orders, with another meaning (section 5.3.2).
    "numerics.log_variables",
    # It moves which degrees of freedom are constrained without moving any count.
    "boundary_conditions.ground",
)

PROTONATION_BARRIERS: tuple[str, ...] = ("charge.ph", "charge.titration", "charge.forcefield")
"""Barriers too where stage 2 smears the protonated atoms: the hydrogens then move the mesh."""

CHARGE_EDITS = "charge.edits"

SOLVED_FOR_PATHS: tuple[str, ...] = (
    "physics.dielectric_gradient_forces",
    "physics.terms",
    "electrolyte.corrections.permittivity",
    "outputs",
)
"""Barriers too where they change what is solved for: the forces, and a force on an analyte beside a
fit of the permittivity, take the ions off their logarithms, and a list of terms without the body
force leaves the pressure whole."""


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


def _members(axis: Axis, base: CaseDocument) -> Iterator[CaseDocument]:
    # The base at each point of one axis; a point that is no case is refused elsewhere.
    for assignments in axis.points():
        try:
            yield substitute(base, assignments)
        except (CaseValidationError, UnknownCasePathError, InvalidValueError):
            continue


def _edits_move_atoms(axis: Axis, base: CaseDocument) -> bool:
    # A charge edit moves no atom, so its variants share a mesh; a state or a radius moves it.
    found: set[tuple[tuple[str, str, FieldValue], ...]] = set()
    for member in _members(axis, base):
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


def _solves_for(axis: Axis, base: CaseDocument) -> tuple[str, ...]:
    # The fields this axis moves that may change what a point solves for, a block that holds one
    # among them.
    return tuple(
        path
        for path in _moved_paths(axis, base)
        if _under(path, SOLVED_FOR_PATHS) or any(_under(each, (path,)) for each in SOLVED_FOR_PATHS)
    )


def _on_grid(
    document: SweepDocument, base: CaseDocument, grid: Sequence[tuple[int, ...]]
) -> Iterator[tuple[tuple[int, ...], CaseDocument]]:
    # The base at each point of the grid; a point that is no case is refused elsewhere.
    for coordinates in grid:
        try:
            assignments = merged(
                [axis.points()[i] for axis, i in zip(document.axes, coordinates, strict=True)],
                document.axes,
            )
            yield coordinates, substitute(base, assignments)
        except (CaseValidationError, UnknownCasePathError, InvalidValueError):
            continue


def _varies_along(index: int, found: Mapping[tuple[int, ...], Hashable]) -> bool:
    # Whether two points that differ along one axis alone differ in what was found of them.
    lines: dict[tuple[int, ...], set[Hashable]] = {}
    for coordinates, value in found.items():
        lines.setdefault(coordinates[:index] + coordinates[index + 1 :], set()).add(value)
    return any(len(values) > 1 for values in lines.values())


def _unknown_barriers(
    document: SweepDocument,
    base: CaseDocument,
    grid: Sequence[tuple[int, ...]],
    barriers: Sequence[bool],
) -> tuple[bool, ...]:
    # Asked of the grid's own points, since what an axis changes depends on the others' values:
    # the forces move no unknown under a mode whose ions are primitive.
    candidates = [
        index
        for index, axis in enumerate(document.axes)
        if not barriers[index] and _solves_for(axis, base)
    ]
    if not candidates:
        return tuple(barriers)
    found: dict[tuple[int, ...], Hashable] = {}
    for coordinates, member in _on_grid(document, base, grid):
        try:
            found[coordinates] = solved_for(member)
        except InvalidValueError:
            continue  # a name that nothing registers, refused as the point resolves
    flags = list(barriers)
    for index in candidates:
        flags[index] = _varies_along(index, found)
    return tuple(flags)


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
    sizes: dict[tuple[int, ...], float] = {}
    for coordinates, member in _on_grid(document, base, grid):
        if member.inputs.mesh is not None or member.numerics.mesh.wall_h_nm != "auto":
            continue
        try:
            parameters = load_corrections(
                correction_source(member.electrolyte.parameters, base=beside)
            )
            sizes[coordinates] = resolve_wall_size(
                member, permittivity_0=parameters.solvent.permittivity.eps_r0
            ).wall_h_nm
        except (InvalidValueError, ValueError, FileNotFoundError) as error:
            assignments = merged(
                [axis.points()[i] for axis, i in zip(document.axes, coordinates, strict=True)],
                document.axes,
            )
            raise SweepPlanError(
                f"The point {worded(dict(assignments))} generates its mesh with wall_h_nm: auto, "
                "and "
                f"its wall size cannot be resolved: {error}"
            ) from None
    flags = list(barriers)
    for index in candidates:
        flags[index] = _varies_along(index, sizes)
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
        crossed = sorted({*_crossed(axis, base), *resized, *_solves_for(axis, base)})
        found.append(
            # §5.3.2; NUM-18 for the ladder
            f"axis {axis.name!r} varies {listed(crossed)}. No solve can start from a neighbouring "
            "point's result across such a change, so each value of this axis is solved from "
            f"scratch: {rooted} points of this sweep start with no neighbour and take longer"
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
