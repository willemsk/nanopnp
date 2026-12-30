"""The sweep plan and its outline: built, written, and read back."""

from __future__ import annotations

import json
import logging
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from functools import cached_property
from itertools import product
from pathlib import Path
from typing import cast

from nanopnp.core.errors import InvalidValueError
from nanopnp.core.hashing import Canonicalisable, canonical, content_hash, decode_floats, short
from nanopnp.io.artefact import SWEEP_SCHEMA, CaseArtefact
from nanopnp.io.case import CaseDocument, CaseValidationError, FieldValue, UnsupportedCaseSection
from nanopnp.io.case_paths import UnknownCasePathError
from nanopnp.io.resolved import ResolvedCase
from nanopnp.io.store import atomic_write_bytes
from nanopnp.pipeline.case import load_case, resolve, solved_element_order
from nanopnp.sweep.document import SweepDocument, load_sweep, merged
from nanopnp.sweep.plan.checks import (
    ID_LENGTH,
    MESH_ERROR,
    POINT_SCHEMA,
    RECTIFICATION,
    REVERSAL_CROSSING,
    Point,
    SweepPlanError,
    _barriers,
    _check_axes,
    _check_current,
    _check_ladders,
    _check_lines,
    _check_model_files,
    _check_variable_axes,
    _depth,
    _digest_of_file,
    _identify,
    _ladders,
    _lines,
    _member,
    _pairs,
    _parent_of,
    _planned_files,
    _shown,
    _unknown_barriers,
    _variables_as_written,
    _wall_size_barriers,
    _warnings,
)

logger = logging.getLogger(__package__)


PLAN_FILENAME = "plan.json"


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
    study
        The study of the project that the sweep belongs to, where its base case is a copy of the
        study's file and so does not name it.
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
    study: str | None = None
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
        if self.study is not None:
            # A sweep of a case in memory over the same points keeps a folder of its own.
            payload["study"] = self.study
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
        if self.study is not None:
            record["study"] = self.study
        return record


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
    barriers = _unknown_barriers(document, base, grid, _barriers(document, base))
    barriers = _wall_size_barriers(document, base, grid, barriers, beside)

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
        study=None if raw.get("study") is None else str(raw["study"]),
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
