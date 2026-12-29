"""A study in the workbench: its walk to the charge, its run records, and what its tools show.

What Study's tools decide without drawing lives here, apart from the Study suite's side that
serves them: its models and values, its sweep's plan and points, and its runs.
"""

from __future__ import annotations

import math
import threading
import time
from collections.abc import Callable, Hashable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from datetime import datetime
from pathlib import Path
from typing import TYPE_CHECKING, Any, ClassVar, Literal, cast

import yaml
from pydantic import TypeAdapter, ValidationError

from nanopnp.api.project.studies import Preflight, StudyValue, described
from nanopnp.core import paths
from nanopnp.core.documents import load_yaml
from nanopnp.core.errors import (
    InvalidValueError,
    MissingFileError,
    NanopnpError,
    Refusal,
    RuledValueError,
    refusal_of,
)
from nanopnp.core.errors import listed as listed_words
from nanopnp.core.paths import without_root
from nanopnp.core.quantities import unit_of
from nanopnp.core.stages import walk_order
from nanopnp.gui.solver import RunRequest
from nanopnp.gui.web.behind import Behind, SupersededError
from nanopnp.gui.web.builds import REFUSED, STAGE_TITLES, BuiltModel, relative
from nanopnp.gui.web.changes import unit_of as path_unit
from nanopnp.gui.web.fields import FIELDS, UNITS, keeps_unit
from nanopnp.gui.web.library import composition_words
from nanopnp.gui.web.numbers import typeset
from nanopnp.gui.web.runs import recorded_convergence, sweep_file, sweep_label
from nanopnp.gui.web.screens import SUITES
from nanopnp.io.case import CaseValidationError
from nanopnp.io.case import said as sentence
from nanopnp.io.case_paths import UnknownCasePathError, input_paths, schema_default, value_at
from nanopnp.io.models import METADATA_KEYS, MODEL_KINDS, ModelKind, leaves
from nanopnp.io.models import owner_of as kind_of
from nanopnp.io.project import RUNS_FOLDER, STORE_FOLDER, SWEEPS_FOLDER, ItemKind
from nanopnp.io.runs import RUN_RECORD_FILENAME, RunRecordError, read_record, record_stamp
from nanopnp.io.stamps import KEPT_RUNS, Pauses, Stamped, stamp_of
from nanopnp.io.variables import unit_symbol
from nanopnp.pipeline.case import resolve
from nanopnp.sweep.document import Axis, linked_files, load_sweep
from nanopnp.sweep.estimate import Estimate, StageTimes, estimate
from nanopnp.sweep.forecast import Forecast, forecast
from nanopnp.sweep.generate import (
    Linear,
    Log,
    Range,
    Recipe,
    Sample,
    Symmetric,
    cell_value,
    rounded,
    sampled,
    steps,
    with_unit,
)
from nanopnp.sweep.plan import (
    PLAN_FILENAME,
    Outline,
    Point,
    SweepPlan,
    SweepPlanError,
    outline_plan,
    read_plan,
)
from nanopnp.sweep.run import MEMBERS_DIRNAME

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.api.case import Case
    from nanopnp.api.project import Project
    from nanopnp.api.project.runs import SweepPoint
    from nanopnp.gui.convergence import ConvergenceModel
    from nanopnp.gui.web.queue import Entry, Queue
    from nanopnp.gui.workbench.interface import Look
    from nanopnp.io.resolved import ResolvedCase
    from nanopnp.io.runs import RunRecord

__all__ = [
    "AXIS_FORMS",
    "KIND_TITLES",
    "METHODS",
    "MODEL_PATHS",
    "MOST_POINTS",
    "NOT_KNOWN",
    "PHYSICS_SHOWN",
    "RECORD_KINDS",
    "RUNS_LISTED",
    "STAGES",
    "STAGE_WORDS",
    "STEPS",
    "SWEEP_MODES",
    "WAITED_POINTS",
    "WAIT_S",
    "AxisForm",
    "AxisRow",
    "LinkedCsv",
    "Listed",
    "ListedSweep",
    "Planned",
    "QueuePlaces",
    "StudyModel",
    "SweepMode",
    "SweepRead",
    "SweepRows",
    "axes",
    "axis_names",
    "axis_paths",
    "axis_symbol",
    "case_rows",
    "charge_record",
    "check_points",
    "check_range",
    "check_unlinked",
    "declared_unit",
    "default_of",
    "first_sample",
    "first_tool",
    "forget",
    "in_mode",
    "is_number",
    "linked_points",
    "listed",
    "listed_runs",
    "listed_sweeps",
    "look_again",
    "model_outside",
    "models",
    "named_file",
    "named_model",
    "number_held",
    "offered",
    "own_path",
    "owner_of",
    "pair_charge_map",
    "pair_question",
    "parsed",
    "path_symbol",
    "physics_rows",
    "picked_run",
    "planned",
    "planned_so_far",
    "point_rows",
    "point_states",
    "preflight",
    "queue_places",
    "range_of",
    "reached",
    "read_sweep",
    "recipe_of",
    "record_of",
    "record_quantities",
    "replayed",
    "scalar_quantities",
    "scaled",
    "sets",
    "study_entries",
    "sweep_estimate",
    "sweep_rows",
    "text_at",
    "text_of",
    "unit_at",
    "value_at_box",
    "value_label",
    "value_mark",
    "written_axes",
    "written_values",
]

_ORDER = walk_order()
STAGES: tuple[str, ...] = _ORDER[_ORDER.index("structure") : _ORDER.index("charge") + 1]
"""The stages a study's build walks, stages 1 to 7, in the order the walk runs them."""


_RECORDS: Stamped[RunRecord] = Stamped(record_stamp, most=KEPT_RUNS)

_UNREAD = Pauses()


def record_of(directory: Path) -> RunRecord | None:
    """Return the run record of ``directory``, read once a change; None where it does not read.

    One that did not read is read again after a pause, since the cause may pass.
    """
    stamp = record_stamp(directory)
    if _UNREAD.waits(directory, stamp):
        return None
    try:
        record = _RECORDS(directory, read_record)
    except (MissingFileError, RunRecordError):
        if stamp is not None:
            _UNREAD.failed(directory, stamp)
        return None
    _UNREAD.forget(directory)
    return record


def reached(directory: Path) -> tuple[str, ...]:
    """Return the stages a run record lists, in walk order."""
    record = record_of(directory)
    return () if record is None else tuple(stage.name for stage in record.stages)


def charge_record(directory: Path) -> str | None:
    """Return the hash of the charge a run record names, or None where it reached no charge."""
    record = record_of(directory)
    charge = None if record is None else record.artefacts.get("charge")
    return charge.hash if charge is not None and charge.hash else None


@dataclass
class StudyModel(BuiltModel):
    """One study of a project: its stages 1 to 7, its build to the charge and its run records.

    The build writes its run record into ``runs/<study>/``.
    """

    kind: ClassVar[ItemKind] = "study"
    stages: ClassVar[tuple[str, ...]] = STAGES
    upto: ClassVar[str] = "charge"

    def owns(self, path: str) -> bool:
        """Return True: a study holds or pairs every value of its case."""
        return True

    def body(self) -> dict[str, Any]:
        """Return the study file's own values, or none where it does not load."""
        try:
            raw = load_yaml(self.project.path("study", self.name).read_text(encoding="utf-8"))
        except (OSError, ValueError, yaml.YAMLError):
            return {}
        return raw if isinstance(raw, dict) else {}

    def _built_case(self) -> Case | Refusal:
        try:
            return self.project.studies.case(self.name)
        except REFUSED as error:
            return relative(refusal_of(error), self.project.root)

    def run_refusal(self) -> Refusal | None:
        """Return why the study's case does not form, or cannot be run, or None where it can."""
        return self._once("run refusal", self._run_refusal)

    def _run_refusal(self) -> Refusal | None:
        problem = self.problem()
        case = self.case()
        if problem is not None or case is None or self._resolved() is not None:
            return problem
        try:
            resolve(case, base=case.source.base)
        except REFUSED as error:
            return relative(refusal_of(error), self.project.root)
        return None

    def request(self, case: Path, upto: str) -> RunRequest:
        """Return the walk of the study's own file to a stage, its run record written."""
        return RunRequest(
            case=str(self.project.path("study", self.name)),
            store=str(self.project.root / STORE_FOLDER),
            upto=upto,
            runs=str(self.project.root / RUNS_FOLDER),
        )

    def resolved(self) -> ResolvedCase | None:
        """Return the study resolved, or None where it does not resolve."""
        return self._resolved()

    # -- the run records ------------------------------------------------------------------

    def records(self) -> tuple[Path, ...]:
        """Return the study's run directories, the newest first."""
        return self.project.runs.newest_first(self.name, read=record_of)

    def runs(self) -> tuple[Path, ...]:
        """Return the records of the runs that reached their quantities, the newest first."""
        return tuple(d for d in self.records() if "qoi" in reached(d))


# -- what the tools show, without drawing ------------------------------------------------------

MODEL_PATHS = tuple(f"models.{kind}" for kind in MODEL_KINDS)
"""The paths of a study's three models, ``models.<kind>``."""

KIND_TITLES = {"molecular": "Molecular", "continuum": "Continuum", "physics": "Physics"}
"""Each kind of model's title."""

RECORD_KINDS = frozenset({"potential", "current", "conductance"})
"""The kinds of quantity Runs lists as scalars: the bias, the current and the conductance."""

RUNS_LISTED = 12
"""How many of a study's run records Runs lists, the newest first."""

PHYSICS_SHOWN: tuple[tuple[str, str], ...] = (
    ("physics.model", "Model"),
    ("physics.flow", "Flow"),
    ("electrolyte.parameters", "Parameter set"),
    ("electrolyte.concentration_M", "Concentration"),
    ("electrolyte.temperature_K", "Temperature"),
    ("boundary_conditions.bias_V", "Bias"),
    ("boundary_conditions.ground", "Grounded side"),
    ("numerics.stabilisation", "Stabilisation"),
)
"""The physics a study's Overview lists, by case path, each with its name."""

STAGE_WORDS = {
    **{stage: title[0].lower() + title[1:] for stage, title in STAGE_TITLES.items()},
    "case": "case",
    "materials": "materials",
    "solve": "solve",
    "qoi": "quantities",
    "report": "report",
}
"""Each stage's name in words, as a sweep's table of points lists what a point builds."""

SweepMode = Literal["every", "stepped", "sampled"]
SWEEP_MODES: dict[SweepMode, str] = {
    "every": "Every combination",
    "stepped": "Stepped list",
    "sampled": "Sample",
}
"""The three ways a sweep's rows make its points, with the title each shows."""

AxisForm = Literal["typed", "linear", "log", "symmetric"]
AXIS_FORMS: dict[AxisForm, str] = {
    "typed": "Typed",
    "linear": "Linear",
    "log": "Logarithmic",
    "symmetric": "Symmetric",
}
"""How an axis's values are made, with the title each way shows."""

METHODS: dict[str, str] = {"latin_hypercube": "Latin hypercube", "sobol": "Sobol"}
"""The methods a sample is drawn by, with the title each shows."""

MOST_POINTS = 10_000
"""The points of a sweep that the form writes at most: a plan of these takes about a minute."""

STEPS = "steps"
"""The name of a stepped list's one axis."""

SAMPLE = "sample"
"""The name of a sample's one axis, where its file gives it none."""


def first_sample() -> Sample:
    """Return the sample a sweep starts with, before it holds a range."""
    return Sample(method="latin_hypercube", count=8, seed=1, ranges={})


@dataclass(frozen=True)
class AxisRow:
    """One row of a sweep's form: a path, and its values, the recipe of them or its range.

    Parameters
    ----------
    values
        The values the row gives, those the recipe makes where it holds one; none in a sample.
    origin
        The index of the value the axis declares as its origin, None where it declares none.
    """

    path: str
    values: tuple[Any, ...] = ()
    generate: Recipe | None = None
    range: Range | None = None
    origin: int | None = None

    def given(self, values: Sequence[Any], generate: Recipe | None = None) -> AxisRow:
        """Return the row with other values, its declared origin kept where they still hold it."""
        held = None if self.origin is None else self.values[self.origin]
        found = tuple(values)
        origin = found.index(held) if held is not None and held in found else None
        return AxisRow(self.path, found, generate, None, origin)

    def made(self, recipe: Recipe, unit: str) -> AxisRow:
        """Return the row with the values ``recipe`` makes; refuse a recipe that makes no axis.

        ``unit`` is the symbol of the unit the values are stored in.
        """
        try:
            return self.given(steps(recipe, unit), recipe)
        except RuledValueError as error:
            raise InvalidValueError(str(error), case_paths=(self.path,), rule=error.rule) from None

    @property
    def form(self) -> AxisForm:
        """How the row's values are made."""
        return "typed" if self.generate is None else self.generate.kind

    def root(self) -> int:
        """Return the index of the value the axis's warm starts begin at."""
        return self.axis(self.path).origin

    def axis(self, name: str) -> Axis:
        """Return the row as an axis of its own, of the name ``name``."""
        declared: dict[str, Any] = {} if self.origin is None else {"origin": self.origin}
        if self.generate is not None:
            return Axis(name=name, path=self.path, generate=self.generate, **declared)
        return Axis(name=name, path=self.path, values=cast("Any", list(self.values)), **declared)


@dataclass(frozen=True)
class LinkedCsv:
    """The CSV that a stepped list's points are in, read each time the sweep is planned.

    Parameters
    ----------
    file
        The CSV as the sweep's file names it.
    columns, count
        The paths its first row names, and its points; none where it was not read.
    refusal
        Why it was not read, in words; None where it was.
    """

    file: str
    columns: tuple[str, ...] = ()
    count: int = 0
    refusal: str | None = None


@dataclass(frozen=True)
class SweepRows:
    """A sweep as its form shows it: how its rows make its points, the rows, and its sample.

    ``sample`` gives a sample's method, count and seed; its ranges are the rows'. ``linked`` is
    the CSV that holds a stepped list's points in place of rows.
    """

    mode: SweepMode
    rows: tuple[AxisRow, ...] = ()
    sample: Sample = field(default_factory=first_sample)
    linked: LinkedCsv | None = None

    @property
    def points(self) -> int:
        """How many points the rows make."""
        if self.linked is not None:
            return self.linked.count
        if self.mode == "sampled":
            return self.sample.count
        counts = [len(row.values) for row in self.rows]
        return math.prod(counts) if self.mode == "every" else max(counts, default=0)

    def drawn(self) -> Sample:
        """Return the sample over the rows' ranges."""
        ranges = {row.path: row.range for row in self.rows if row.range is not None}
        return self.sample.model_copy(update={"ranges": ranges})


def text_of(value: object) -> str:
    """Return a value as a tool writes it in words: unset, on or off, a number, a list."""
    if value is None:
        return "unset"
    if isinstance(value, bool):
        return "on" if value else "off"
    if isinstance(value, int | float):
        return typeset(f"{value:.6g}" if isinstance(value, float) else str(value))
    if isinstance(value, list | tuple):
        return ", ".join(text_of(entry) for entry in value) or "none"
    return str(value)


def scaled(look: Look, symbol: str, value: object) -> object:
    """Return a value of the natural unit ``symbol`` in the unit shown, and any other as it is."""
    if isinstance(value, list | tuple):
        return [scaled(look, symbol, each) for each in value]
    # A quoted number a file holds is one too: as it stands, it would read in another unit.
    number = number_held(value)
    if number is None or symbol == look.unit(symbol)[0]:
        return value
    return look.converted(number, symbol)


def path_symbol(path: str) -> str:
    """Return the symbol of the unit a case path's number is stored in; empty for none."""
    unit = path_unit(path)
    return "" if unit is None else UNITS.get(unit, unit)


def declared_unit(model: StudyModel, path: str) -> str | None:
    """Return the unit a variable declares, as its case writes it; None for any other path."""
    if not path.startswith("variables."):
        return None
    case = model.case()
    held = model.body().get("variables") if case is None else case.variables
    entry = held.get(path.removeprefix("variables.")) if isinstance(held, Mapping) else None
    return str((entry if isinstance(entry, Mapping) else {}).get("unit", "dimensionless"))


def axis_symbol(model: StudyModel, path: str) -> str:
    """Return the symbol of the unit an axis's numbers are stored in; empty for none.

    A variable's is the one it declares, whatever its name ends in.
    """
    unit = declared_unit(model, path)
    return path_symbol(path) if unit is None else unit_symbol(unit)


def unit_at(look: Look, path: str, symbol: str | None = None) -> str:
    """Return the unit the box of a case path shows its number in; empty for none.

    ``symbol`` is the unit it is stored in, the path's own where None, here and below.
    """
    symbol = path_symbol(path) if symbol is None else symbol
    return symbol if keeps_unit(path) else look.unit(symbol)[0]


def value_at_box(look: Look, path: str, value: object, symbol: str | None = None) -> object:
    """Return a case path's value as its box shows it, a number in the unit of :func:`unit_at`."""
    if keeps_unit(path):
        return value
    return scaled(look, path_symbol(path) if symbol is None else symbol, value)


def text_at(look: Look, path: str, value: object, symbol: str | None = None) -> str:
    """Return a case path's value in words as its box shows it, its unit left out."""
    return text_of(value_at_box(look, path, value, symbol))


def sets(body: Mapping[str, Any], path: str) -> bool:
    """Return whether a file's ``body`` sets the dotted ``path``."""
    node: Any = body
    for part in path.split("."):
        if not isinstance(node, Mapping) or part not in node:
            return False
        node = node[part]
    return True


def default_of(path: str) -> object:
    """Return the schema's default of a case path, or None where it has none."""
    try:
        has_default, default = schema_default(path)
    except UnknownCasePathError:
        return None
    return default if has_default else None


def offered(path: str) -> bool:
    """Return whether a study may set a case path by itself, as *More values* offers it."""
    # A header key, an input, a variable and a list's member are not a study's to set by path.
    parts = path.split(".")
    if parts[0] in METADATA_KEYS or parts[0] in ("inputs", "variables"):
        return False
    return not any(part.isdigit() for part in parts)


def parsed(text: str) -> object:
    """Return a typed value as YAML reads it, a number, a word or a list; 1e-3 is a number."""
    return cell_value(text)


def is_number(value: object) -> bool:
    """Return whether a value is a number, and no switch."""
    return isinstance(value, int | float) and not isinstance(value, bool)


_FLOAT = TypeAdapter(float)


def number_held(value: object) -> int | float | None:
    """Return the number a file's value stands for in a number's place, None where it is none.

    The schema reads a quoted number, ``"0.15"``, as the number, and the model runs with it.
    """
    if isinstance(value, str):
        try:
            found = _FLOAT.validate_python(value)
        except ValidationError:
            return None
        return found if math.isfinite(found) else None
    return cast("float", value) if is_number(value) else None


def sweep_rows(axes: Sequence[Axis], refusal: str | None = None) -> SweepRows | None:
    """Return a sweep's axes as its form's rows with their mode; None where they form none.

    One axis of assignments or of a linked CSV is a stepped list and one sample a sample; axes of
    one path each are crossed. A file written by hand in another form has no rows. ``refusal`` is
    why the CSV was not read, where it was not.
    """
    if len(axes) == 1 and axes[0].csv is not None:
        (axis,) = axes
        said = refusal if axis.unread else None
        linked = LinkedCsv(str(axis.csv), axis.paths(), len(axis.points()), said)
        return SweepRows("stepped", linked=linked)
    if len(axes) == 1 and axes[0].sample is not None:
        sample = axes[0].sample
        ranges = (AxisRow(path, range=each) for path, each in sample.ranges.items())
        return SweepRows("sampled", tuple(ranges), sample)
    if len(axes) == 1 and axes[0].assignments is not None:
        points = axes[0].points()
        paths = list(dict.fromkeys(path for point in points for path in point))
        if any(set(point) != set(paths) for point in points):
            return None
        rows: list[AxisRow] = []
        for path in paths:
            values = tuple(point[path] for point in points)
            rows.append(
                AxisRow(path, values[:1] if all(v == values[0] for v in values) else values)
            )
        return SweepRows("stepped", tuple(rows))
    if any(axis.path is None for axis in axes):
        return None
    return SweepRows(
        "every",
        tuple(
            AxisRow(
                str(axis.path),
                tuple(point[str(axis.path)] for point in axis.points()),
                axis.generate,
                origin=axis.origin if "origin" in axis.model_fields_set else None,
            )
            for axis in axes
        ),
    )


def _ends(values: Sequence[Any]) -> tuple[float, float]:
    # The first and the last value; of one value v, 0.5 v and 1.5 v in order, or -1 and 1 for 0.
    if any(value != values[0] for value in values):
        return float(values[0]), float(values[-1])
    one = float(values[0])
    if one == 0.0:
        return -1.0, 1.0
    low, high = sorted(rounded(each * one, one) for each in (0.5, 1.5))
    return low, high


def recipe_of(form: AxisForm, values: Sequence[Any]) -> Recipe:
    """Return the recipe a row of ``values`` starts from where its form is set to ``form``.

    Raises
    ------
    InvalidValueError
        If a value is no number.
    """
    if not all(is_number(value) for value in values):
        raise InvalidValueError("Steps are made of numbers.", rule=("FR-24",))
    if form == "symmetric":
        largest = max(abs(float(value)) for value in values) or 1.0
        zero = len(values) > 1 and 0.0 in values
        return Symmetric(kind=form, max=largest, count=max(len(values) // 2, 1), zero=zero)
    start, stop = _ends(values)
    count = max(len(values), 2)
    if form == "log":
        return Log(kind=form, start=start, stop=stop, count=count)
    return Linear(kind="linear", start=start, stop=stop, count=count)


def range_of(values: Sequence[Any]) -> Range:
    """Return the range a sample starts from over a row of numbers: its least to its greatest."""
    low, high = _ends(sorted(float(value) for value in values))
    return Range(min=low, max=high)


def check_range(given: Range, path: str, unit: str) -> None:
    """Refuse a range no sample can be drawn from, in words for its field.

    ``unit`` is the symbol of the unit the values of ``path`` are stored in.
    """
    if given.scale == "log" and given.min <= 0.0:
        raise InvalidValueError("A logarithmic range needs a minimum above 0.", rule=("FR-24",))
    if given.min >= given.max:
        raise InvalidValueError(
            f"The minimum is {with_unit(given.min, unit)} and the maximum "
            f"{with_unit(given.max, unit)}. Set minimum < maximum.",
            case_paths=(path,),
            rule=("FR-24",),
        )


def check_points(count: int) -> None:
    """Refuse a sweep of more points than the workbench plans while its user waits."""
    if count > MOST_POINTS:
        raise InvalidValueError(
            f"This makes {count:,} points. A sweep set up here holds {MOST_POINTS:,} at most."
        )


def check_unlinked(found: SweepRows) -> None:
    """Refuse a change of rows that a linked CSV holds."""
    if found.linked is not None:
        raise InvalidValueError(
            f"The points are in the CSV {Path(found.linked.file).name}. Copy them into the sweep "
            "first, or remove its axis."
        )


def in_mode(found: SweepRows, mode: SweepMode, labels: Mapping[str, str]) -> SweepRows:
    """Return a sweep's rows turned to another way of making points from them.

    A sample takes each row's range from its values. A sample left gives a stepped list its points
    and every combination each range's two ends.

    Raises
    ------
    InvalidValueError
        If a row that a sample would draw holds a value that is no number.
    """
    if mode == found.mode:
        return found
    check_unlinked(found)
    if mode == "sampled":
        for row in found.rows:
            if not all(is_number(value) for value in row.values):
                raise InvalidValueError(
                    "A sample draws numbers between two ends. "
                    f"{labels.get(row.path, row.path)} takes other values, so remove its axis "
                    "first.",
                    case_paths=(row.path,),
                )
        return SweepRows(
            mode, tuple(AxisRow(row.path, range=range_of(row.values)) for row in found.rows)
        )
    if found.mode != "sampled":
        return SweepRows(mode, tuple(AxisRow(row.path, row.values) for row in found.rows))
    if not found.rows:
        return SweepRows(mode)
    if mode == "stepped":
        points = sampled(found.drawn())
        return SweepRows(
            mode,
            tuple(
                AxisRow(row.path, tuple(point[row.path] for point in points)) for row in found.rows
            ),
        )
    return SweepRows(
        mode,
        tuple(
            AxisRow(row.path, (row.range.min, row.range.max))
            for row in found.rows
            if row.range is not None
        ),
    )


def axis_names(rows: Sequence[AxisRow], kept: Sequence[Axis]) -> list[str]:
    """Return each row's axis name: its file's, else its path's last part, else its whole path."""
    named = {axis.path: axis.name for axis in kept if axis.path is not None}
    names: list[str] = []
    for row in rows:
        name = named.get(row.path) or row.path.rpartition(".")[2]
        names.append(row.path if name in names else name)
    return names


def written_axes(
    found: SweepRows,
    labels: Mapping[str, str],
    kept: Sequence[Axis] = (),
    beside: Path | None = None,
) -> list[Axis]:
    """Return the axes a sweep's rows write; ``kept`` are its file's, whose names stand.

    ``beside`` is the folder that a linked CSV is named from.

    Raises
    ------
    InvalidValueError
        If a row of a stepped list holds neither one value nor as many as the longest row, or a
        linked CSV is refused.
    """
    rows = found.rows
    if found.linked is not None:
        name = next((axis.name for axis in kept if axis.csv is not None), STEPS)
        drawn = {"name": name, "csv": found.linked.file}
        try:
            return [Axis.model_validate(drawn, context={"beside": beside})]
        except ValidationError as error:
            raise InvalidValueError(str(error.errors()[0]["ctx"]["error"])) from None
    if found.mode == "every":
        return [row.axis(name) for name, row in zip(axis_names(rows, kept), rows, strict=True)]
    if found.mode == "sampled":
        name = next((axis.name for axis in kept if axis.sample is not None), SAMPLE)
        return [Axis(name=name, sample=found.drawn())]
    longest = max(len(row.values) for row in rows)
    for row in rows:
        if len(row.values) not in (1, longest):
            raise InvalidValueError(
                f"Give each row of a stepped list 1 value or {longest} values. "
                f"{labels.get(row.path, row.path)} has {len(row.values)}.",
                case_paths=(row.path,),
            )
    points = [
        {row.path: row.values[0] if len(row.values) == 1 else row.values[step] for row in rows}
        for step in range(longest)
    ]
    # The origin roots the sweep's warm starts, so a list keeps its file's while it still holds it.
    stepped = next((axis.origin for axis in kept if axis.assignments is not None), 0)
    origin = stepped if stepped < longest else 0
    return [Axis(name=STEPS, assignments=cast("Any", points), origin=origin)]


def models(model: StudyModel) -> dict[str, str]:
    """Return the project's model of each kind the study names, by kind.

    A kind whose file is no model of the project's is left out: :func:`model_outside` names it.
    """
    found = {kind: named_model(model, kind) for kind in MODEL_KINDS}
    return {kind: name for kind, name in found.items() if name is not None}


def model_outside(model: StudyModel, kind: ModelKind) -> str | None:
    """Return the file a study names for a kind where it is no model of the project, else None.

    A file in the project's folder is given relative to it.
    """
    file = named_file(model, kind)
    if file is None or named_model(model, kind) is not None:
        return None
    root = model.project.root.resolve()
    return str(file.relative_to(root) if file.is_relative_to(root) else file)


def named_file(model: StudyModel, kind: ModelKind) -> Path | None:
    """Return the file of the model a study names for a kind, or None where it names none.

    It is read from the study's own file, so that a study refused for its values gives it too.
    """
    named = model.body().get("models")
    file = named.get(kind) if isinstance(named, dict) else None
    if not isinstance(file, str):
        return None
    return (model.project.path("study", model.name).parent / file).resolve()


def named_model(model: StudyModel, kind: ModelKind) -> str | None:
    """Return the project's model of a kind that a study names, or None where it holds none.

    It is the one of the file the study names, not one that only shares the file's name.
    """
    target = named_file(model, kind)
    project = model.project
    return next(
        (name for name in project.items(kind) if project.path(kind, name).resolve() == target),
        None,
    )


def _own_leaves(body: Mapping[str, Any]) -> dict[str, Any]:
    apart = {*METADATA_KEYS, "variables"}
    return {path: value for path, value in leaves(body) if path.split(".", 1)[0] not in apart}


def own_path(model: StudyModel, path: str) -> str | None:
    """Return the path the study's file writes a value at that holds ``path`` or lies in it.

    None where the study sets nothing there.
    """
    own = _own_leaves(model.body())
    over = (each for each in own if path == each or path.startswith(f"{each}."))
    return next(over, next((each for each in own if each.startswith(f"{path}.")), None))


def written_values(model: StudyModel) -> tuple[StudyValue, ...]:
    """Return the values the study's file sets, as it writes them, whether or not it forms a case.

    The value a model gives under one is not known, and reads None.
    """
    return tuple(
        StudyValue(kind_of(path), path, path, *described(path), None, value)
        for path, value in _own_leaves(model.body()).items()
    )


def listed(model: StudyModel) -> tuple[StudyValue, ...]:
    """Return every value the study shows, its models' exposed ones and its own; none if refused."""
    try:
        return model.project.studies.values(model.name)
    except REFUSED:
        return ()


@dataclass(frozen=True)
class SweepRead:
    """A study's sweep file as read: its axes, and why it, or a CSV it names, does not read.

    With a refusal, the axes are those of the file read with its CSVs unread, or none where it
    does not load that way either.
    """

    axes: tuple[Axis, ...] = ()
    refusal: str | None = None


_LINKED: Stamped[tuple[Path, ...]] = Stamped()


def _linked_by(source: Path) -> tuple[Path, ...]:
    return _LINKED(source, linked_files)


def linked_points(root: Path) -> tuple[Path, ...]:
    """Return each CSV that a sweep file of the project at ``root`` names, there or not."""
    sources = sorted((root / SWEEPS_FOLDER).glob("*.sweep.yaml"))
    return tuple(dict.fromkeys(each for source in sources for each in _linked_by(source)))


def _linked_stamps(source: Path) -> tuple[Hashable, ...]:
    return tuple(_changed(each) for each in _linked_by(source))


# A file's stamp and the time its state changed: a permission given moves that time alone.
def _changed(path: Path) -> Hashable:
    try:
        return stamp_of(path), path.stat().st_ctime_ns
    except OSError:
        return None


# Kept while the sweep's file and each CSV it names stand: a form asks for it several times over.
_READ: Stamped[SweepRead] = Stamped(lambda source: (stamp_of(source), _linked_stamps(source)))


# Why a CSV is not read, in the words of its own refusal: the file and the axis that the loader's
# message opens with are shown beside them.
def _unread_words(refused: Exception, found: Sequence[Axis]) -> str:
    if not isinstance(refused, CaseValidationError) or refused.errors is None:
        return str(refused)
    words = " ".join(sentence(problem) for problem in refused.errors.errors())
    for axis in found:
        words = words.replace(f"The axis {axis.name!r}: ", "")
    return words


# Name each CSV of the project from its root: the refusal has it beside the sweep's file, as
# sweeps/../inputs/<name>, in the platform's own separators.
def _in_project(model: StudyModel, source: Path, found: Sequence[Axis], words: str) -> str:
    root = model.project.root.resolve()
    for axis in found:
        if axis.csv is not None:
            named = source.parent / axis.csv
            place = named.resolve()
            if place.is_relative_to(root):
                words = words.replace(str(named), place.relative_to(root).as_posix())
    return words


def read_sweep(model: StudyModel) -> SweepRead:
    """Return the study's sweep as its file and the CSVs it names give it."""
    source = sweep_file(model.project, model.name)
    if not source.is_file():
        return SweepRead()

    def read(path: Path) -> SweepRead:
        try:
            return SweepRead(tuple(load_sweep(path).axes))
        except (*REFUSED, TypeError) as error:
            refused = error
        try:
            found = tuple(load_sweep(path, read_linked=False).axes)
        except (*REFUSED, TypeError):
            return SweepRead((), without_root(str(refused), model.project.root))
        return SweepRead(found, _in_project(model, path, found, _unread_words(refused, found)))

    return _READ(source, read)


def axes(model: StudyModel) -> tuple[Axis, ...]:
    """Return the axes of the study's sweep, or none where it has no sweep or it does not load."""
    return read_sweep(model).axes


def axis_paths(model: StudyModel) -> dict[str, str]:
    """Return what an axis can vary, each with its name: a listed value, a variable, a model."""
    found = {f"models.{kind}": f"{KIND_TITLES[kind]} model" for kind in MODEL_KINDS}
    for value in listed(model):
        found[value.path] = value.name
    case = model.case()
    for name in () if case is None else case.variables:
        found[f"variables.{name}"] = f"Variable {name}"
    return found


def physics_rows(model: StudyModel) -> list[tuple[str, str, object, str]] | None:
    """Return the physics a run uses: each path, its name, its value and who sets it in words.

    None where the study forms no case. A study's override is said with the outlined diamond.
    """
    case = model.case()
    if case is None:
        return None
    rows: list[tuple[str, str, object, str]] = []
    for path, label in PHYSICS_SHOWN:
        try:
            value = value_at(case, path)
        except UnknownCasePathError:
            continue
        rows.append((path, label, value, owner_of(model, case, path)))
    composed = composition_words(case.physics.model, case.physics.terms)
    if composed:
        # Under the model it composes, the first row.
        owner = owner_of(model, case, "physics.terms")
        rows.insert(1, ("physics.terms", "Terms", "; ".join(composed), owner))
    return rows


def owner_of(model: StudyModel, case: Case, path: str) -> str:
    """Return who sets a case path in words: the study, a model by kind and name, or the default.

    A study's override is said with the outlined diamond. A list's member is set by whoever sets
    its list.
    """
    kept = path.split(".")
    while kept and any(part.isdigit() for part in kept):
        kept.pop()
    owned = ".".join(kept)
    if owned in case.overrides:
        return "\u25c7 the study"
    if sets(model.body(), owned):
        return "the study"
    record = case.models_record
    files = () if record is None else record.files
    return next((f"{file.kind} {file.name}" for file in files if sets(file.body, owned)), "default")


def case_rows(model: StudyModel, case: Case, *, whole: bool) -> list[tuple[str, object, str]]:
    """Return each leaf of the case the study runs: its path, its value and who sets it.

    The values the files set, or with ``whole`` every value, each default among them; a list's
    members are leaves of their own, by their index.
    """
    loaded = yaml.safe_load(case.dumps(set_only=not whole))
    rows: list[tuple[str, object, str]] = []

    def walk(node: object, at: str) -> None:
        if isinstance(node, Mapping) and node:
            for key, each in node.items():
                walk(each, f"{at}.{key}" if at else str(key))
        elif isinstance(node, list) and node and any(isinstance(each, Mapping) for each in node):
            for index, each in enumerate(node):
                walk(each, f"{at}.{index}")
        elif at.split(".", 1)[0] not in METADATA_KEYS:
            rows.append((at, node, owner_of(model, case, at)))

    walk(loaded if isinstance(loaded, Mapping) else {}, "")
    return rows


def value_label(value: StudyValue) -> str:
    """Return the label a study's value is listed under: its exposed name, its field's, its leaf."""
    if value.name != value.path:
        return value.name
    if value.path in FIELDS:
        return FIELDS[value.path].label
    return value.path.rpartition(".")[2].replace("_", " ")


def value_mark(value: StudyValue) -> Literal["value", "override"] | None:
    """Return a value's changed mark: an override of a model's, a value away from its default."""
    default = default_of(value.path)
    if value.study is not None:
        return "value" if value.kind == "study" else "override"
    if value.model is not None and default is not None and value.model != default:
        return "value"
    return None


# -- the study's parts ------------------------------------------------------------------------


def first_tool(suite: str) -> str:
    """Return the id of a suite's first tool, which an item opened alone shows."""
    return f"{suite}:{next(each for each in SUITES if each.id == suite).tools[0].id}"


def _pairing(model: StudyModel) -> tuple[str | None, str | None, bool]:
    named = models(model)
    continuum, molecular = named.get("continuum"), named.get("molecular")
    if continuum is None or molecular is None:
        return continuum, molecular, False
    try:
        differs = model.project.models.molecular_for(continuum) != molecular
    except (NanopnpError, ValueError):
        differs = False
    return continuum, molecular, differs


def pair_question(model: StudyModel) -> str:
    """Return what *Charge map* asks before it pairs a study's two models anew; empty for none."""
    continuum, molecular, differs = _pairing(model)
    if not differs:
        return ""
    return (
        f"The continuum model {continuum} is built over another molecular model. Its "
        f"charge map is shown over {molecular}, the study's, and the model keeps that "
        "pairing."
    )


def pair_charge_map(model: StudyModel, *, pair: bool = True) -> str | None:
    """Pair the study's continuum model with its molecular model, as its charge map is shown over.

    Return the continuum model, or None where the study names none. With ``pair`` false the
    pairing is read and nothing is written.

    Raises
    ------
    NanopnpError, ValueError
        If the continuum model's pairing cannot be read or written.
    """
    named = models(model)
    continuum, molecular = named.get("continuum"), named.get("molecular")
    if continuum is None or molecular is None:
        return continuum
    # The map's question is drawn quietly; the cell pressed says why the pairing is not read.
    if model.project.models.molecular_for(continuum) != molecular and pair:
        model.project.models.set_built_with(continuum, molecular)
    return continuum


# -- the sweep's plan, kept ------------------------------------------------------------------


@dataclass(frozen=True)
class Planned:
    """A sweep's plan, its forecast, and why it does not plan; each None where it does not apply.

    ``outline`` holds the points while what is made of them is not known yet: with no ``plan``
    they are still being checked, and with one the ``forecast`` is still being worked out.
    """

    plan: SweepPlan | None
    forecast: Forecast | None
    refusal: str | None
    outline: Outline | None = None

    @property
    def points(self) -> tuple[Point, ...]:
        """The sweep's points, checked or not; none where it does not plan."""
        if self.plan is not None:
            return self.plan.points
        return () if self.outline is None else self.outline.points

    @property
    def checking(self) -> bool:
        """Whether the points are still being checked, so that no run may start from them."""
        return self.outline is not None and self.plan is None

    @property
    def forecasting(self) -> bool:
        """Whether what each point builds is not known yet."""
        return self.outline is not None


# What was worked out of a study, kept while the signature of what it was read from stands.
class _Kept[T]:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._making: dict[tuple[str, str], threading.Lock] = {}
        self._kept: dict[tuple[str, str], tuple[Hashable, T]] = {}

    def __call__(self, model: StudyModel, signature: Hashable, make: Callable[[], T]) -> T:
        key = (str(model.project.root), model.name)
        with self._lock:
            found = self._kept.get(key)
            making = self._making.setdefault(key, threading.Lock())
        if found is not None and found[0] == signature:
            return found[1]
        # A view, its form and the state of its tool ask for one thing at once: the first works
        # it out for them all.
        with making:
            with self._lock:
                found = self._kept.get(key)
            if found is not None and found[0] == signature:
                return found[1]
            made = make()
            with self._lock:
                self._kept[key] = (signature, made)
        return made

    def drop(self, model: StudyModel) -> None:
        with self._lock:
            self._kept.pop((str(model.project.root), model.name), None)


WAIT_S = 1.0
"""How long a read of a sweep of few points waits for its plan and forecast, in seconds."""

WAITED_POINTS = 200
"""The most points of a sweep that a read waits for; both take about 0.9 s for as many.

A read of a larger sweep answers without them at once, since the wait would end before they do.
"""

_OUTLINES: _Kept[Planned] = _Kept()
_PLANS: Behind[Planned] = Behind()
_FORECASTS: Behind[Planned] = Behind()
_PREFLIGHTS: _Kept[Preflight | str] = _Kept()
_TIMES: _Kept[StageTimes] = _Kept()


def _texts(model: StudyModel) -> tuple[str, ...]:
    # What a plan reads: the sweep's file, the study's, its three models' and those of the models
    # that these follow.
    def text(path: Path) -> str:
        try:
            return path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            return ""

    texts = [
        text(sweep_file(model.project, model.name)),
        text(model.project.path("study", model.name)),
    ]
    for file in (named_file(model, kind) for kind in MODEL_KINDS):
        if file is None:
            continue
        texts.append(text(file))
        followed = _followed(texts[-1])
        if followed is not None:
            texts.append(text(file.parent / followed))
    return tuple(texts)


def _followed(text: str) -> str | None:
    # The file of the model that a model's file follows, beside it; None where it follows none.
    if "variant_of" not in text:
        return None
    try:
        body = load_yaml(text)
    except yaml.YAMLError:
        return None
    variant = body.get("variant_of") if isinstance(body, dict) else None
    named = variant.get("model") if isinstance(variant, dict) else None
    return named if isinstance(named, str) else None


def planned(model: StudyModel, ended: int = 0, cleaned: int = 0) -> Planned:
    """Return the study's sweep planned, with its forecast, built once while nothing it reads moves.

    The plan is kept by project and study while the texts of the sweep's file, the study's and
    its three models' and the stamps of the input files the case names, of the installed
    correction files and of the CSVs the sweep names stand. Its forecast is kept with it while
    ``ended``, the count of the queue's ended entries, which may have filled the store the
    forecast reads, and ``cleaned``, how often that store was cleaned, stand too. It takes as long
    as the sweep is large: :func:`planned_so_far` does not.
    """
    return _planned(model, ended, cleaned)


def planned_so_far(
    model: StudyModel, ended: int, cleaned: int, *, told: Callable[[], None]
) -> Planned:
    """Return what :func:`planned` does, or what of it is known by now.

    A sweep of up to :data:`WAITED_POINTS` points is waited for, for at most :data:`WAIT_S`. One
    not planned by then has its ``outline``, its points in their order, and the rest is worked
    out behind the call, which calls ``told``, once or more, where there is more to know:
    ask again then. While only ``ended`` moved, the last forecast of the same points stands until
    the next is known.
    """
    return _planned(model, ended, cleaned, told=told)


def _planned(
    model: StudyModel, ended: int, cleaned: int, *, told: Callable[[], None] | None = None
) -> Planned:
    key = (str(model.project.root), model.name)
    started = time.monotonic()

    def left(points: int) -> float | None:
        if told is None:
            return None
        return max(started + WAIT_S - time.monotonic(), 0.0) if points <= WAITED_POINTS else 0.0

    asked = model
    while True:
        basis = _plan_basis(asked)
        try:
            outlining = _unmoved(model, basis, None, _outlined)
            listed = _OUTLINES(model, basis, lambda: outlining(_no_step))  # noqa: B023 - called now
            outline = listed.outline
            if outline is None:
                return listed
            count = len(outline.points)
            work = _unmoved(model, basis, outline, _checked)
            found = _PLANS.ask(key, basis, work, wait_s=left(count), told=told)
            if found is None:
                return listed
            if found.plan is None:
                return found
            whole = _FORECASTS.ask(
                key,
                (basis, cleaned),
                _unmoved(model, basis, found, _forecasted),
                stamp=ended,
                wait_s=left(count),
                told=told,
            )
        except SupersededError:
            # A file moved, or the plan was forgotten: read the study again, past what the call's
            # own model holds of it.
            asked = _anew(model)
            continue
        return replace(found, outline=outline) if whole is None else whole


def _anew(model: StudyModel) -> StudyModel:
    return StudyModel(model.project, model.name, model.queue)


def _no_step() -> None:
    pass


# What a sweep's plan is made of. An input file, a mesh or a profile among them, is read as each
# point's case is keyed.
def _plan_basis(model: StudyModel) -> Hashable:
    linked = _linked_stamps(sweep_file(model.project, model.name))
    return _texts(model), linked, _input_stamps(model)


def _input_stamps(model: StudyModel) -> tuple[Hashable, ...]:
    case = model.case()
    base = model.project.root if case is None or case.source.base is None else case.source.base
    named = [base / file for file in input_paths(case or {}).values()]
    # Every installed correction file, since the case names one by its name and a sweep may vary it.
    installed = sorted(paths.CORRECTIONS_DIR.glob("*.yaml"))
    return tuple((file, stamp_of(file)) for file in (*named, *installed))


# The work that ``make`` does of ``given``, given up where the files it read moved meanwhile: its
# answer would stand for files it was not made of. It is handed a model of its own, since a call's
# holds what that call read of the study.
def _unmoved[G](
    model: StudyModel,
    basis: Hashable,
    given: G,
    make: Callable[[StudyModel, G, Callable[[], None]], Planned],
) -> Callable[[Callable[[], None]], Planned]:
    def work(step: Callable[[], None]) -> Planned:
        made = make(_anew(model), given, step)
        if _plan_basis(_anew(model)) != basis:
            raise SupersededError("A file of the study changed while its sweep was planned.")
        return made

    return work


def sweep_estimate(
    model: StudyModel, found: Planned, *, workers: int, ended: int = 0, cold: bool = False
) -> Estimate | None:
    """Return how long the study's planned sweep will take at ``workers`` solves at once.

    None where it does not plan. The times are those of the study's own runs and its sweeps'
    points, read again only where one is written. With ``cold``, every solve is counted at the
    time of a full ladder where one is recorded, as a point runs whose neighbour failed.
    """
    if found.plan is None or found.forecast is None:
        return None
    runs = model.project.runs
    folders = runs.sweeps(model.name)
    signature = (
        _written(model.project, model.name),
        tuple((folder.name, _sweep_stamp(folder)) for folder in folders),
        ended,
    )
    times = _TIMES(model, signature, lambda: runs.stage_times(model.name, read=record_of))
    if cold and times.cold:
        times = replace(times, warm=())
    return estimate(found.plan, found.forecast, times, workers=workers)


def preflight(model: StudyModel, ended: int = 0, cleaned: int = 0) -> Preflight | str:
    """Return what the study's run would do, or why a stage refuses it, in words.

    It is kept as :func:`planned` keeps a plan, and while no input file the case names and no
    record of the study's runs is written, whoever runs it, and the store is not cleaned,
    ``cleaned`` counting how often it was.
    """
    written = _written(model.project, model.name)
    signature = (_texts(model), _input_stamps(model), written, ended, cleaned)
    return _PREFLIGHTS(model, signature, lambda: _preflight(model))


def forget(model: StudyModel) -> None:
    """Drop the study's kept plan and what its run would do, so that each is worked out again.

    The caller names a topic on which every read of the plan is made again.
    """
    _OUTLINES.drop(model)
    for behind in (_PLANS, _FORECASTS):
        behind.drop((str(model.project.root), model.name))
    _PREFLIGHTS.drop(model)


def look_again(model: StudyModel) -> None:
    """Have the study's plan and what its run would do worked out again when next asked for.

    A change that no signature holds is then noticed. A plan of the same files stands until the
    next is known, so that a large sweep's table does not empty each time its tool is shown.
    """
    _OUTLINES.drop(model)
    for behind in (_PLANS, _FORECASTS):
        behind.renew((str(model.project.root), model.name))
    _PREFLIGHTS.drop(model)


def _preflight(model: StudyModel) -> Preflight | str:
    try:
        return model.project.studies.preflight(model.name, read=record_of)
    except (*REFUSED, TypeError) as error:
        return without_root(str(error), model.project.root)


def _refused(model: StudyModel, error: Exception) -> Planned:
    return Planned(None, None, without_root(str(error), model.project.root))


def _outlined(model: StudyModel, _given: None, _step: Callable[[], None]) -> Planned:
    read = read_sweep(model)
    if read.refusal is not None or not read.axes:
        return Planned(None, None, read.refusal)
    source = sweep_file(model.project, model.name)
    try:
        return Planned(None, None, None, outline_plan(load_sweep(source), source=source))
    except (*REFUSED, TypeError) as error:
        return _refused(model, error)


def _checked(model: StudyModel, outline: Outline, step: Callable[[], None]) -> Planned:
    try:
        return Planned(outline.checked(check_meshes=False, between=step), None, None)
    except SupersededError:
        raise
    except (*REFUSED, TypeError) as error:
        return _refused(model, error)


def _forecasted(model: StudyModel, found: Planned, step: Callable[[], None]) -> Planned:
    assert found.plan is not None, "a sweep that does not plan has no forecast"
    try:
        store = model.project.session().store
        return replace(found, forecast=forecast(found.plan, store=store, between=step))
    except SupersededError:
        raise
    except (*REFUSED, TypeError) as error:
        return _refused(model, error)


NOT_KNOWN = "not known yet"
"""What a table says a point builds until its forecast is worked out."""


def point_states(model: StudyModel, queue: Queue, total: int) -> list[str]:
    """Return each point's state: the last queue entry that ran it, else not queued."""
    latest = {entry.label: entry for entry in queue.snapshot() if entry.study == model.name}
    return [
        latest[label].state() if label in latest else "\u25cb not queued"
        for label in (sweep_label(model.name, index, total) for index in range(total))
    ]


def point_rows(
    model: StudyModel,
    found: Planned,
    states: Sequence[str],
    labels: Mapping[str, str],
    look: Look,
) -> tuple[tuple[str, ...], list[tuple[str, ...]]]:
    """Return the table of a sweep's points: its heads, and a row a point, its values in words.

    A value's head holds its unit in brackets, a charge's in aC under SI.
    """
    points = found.points
    if not points:
        return (), []
    names = {name: axis_symbol(model, name) for name in points[0].assignments}
    built = found.forecast.points if found.forecast is not None else ()
    head = (
        "Point",
        *(
            f"{labels.get(name, name)} ({unit})" if unit else labels.get(name, name)
            for name, symbol in names.items()
            for unit in (look.unit(symbol)[0],)
        ),
        "Wave",
        "Start",
        "Stages it builds",
        "State",
    )
    rows = [
        (
            str(point.index + 1),
            *(
                text_of(scaled(look, symbol, point.assignments.get(name)))
                for name, symbol in names.items()
            ),
            str(point.wave + 1),
            "from scratch" if point.parent is None else f"from point {point.parent + 1}",
            # A point that builds nothing has an empty cell, which says nothing of one not known.
            ", ".join(STAGE_WORDS.get(stage, stage) for stage in built[point.index])
            if point.index < len(built)
            else NOT_KNOWN,
            states[point.index],
        )
        for point in points
    ]
    return head, rows


# -- the runs -------------------------------------------------------------------------------


def study_entries(model: StudyModel, queue: Queue, *, every: bool = False) -> list[Entry]:
    """Return the queue's runs of the study: the last :data:`RUNS_LISTED`, or with ``every`` all.

    They are copies, as :meth:`~nanopnp.gui.web.queue.Queue.snapshot` gives them.
    """
    found = [
        entry for entry in queue.snapshot() if entry.run is not None and entry.study == model.name
    ]
    return found if every else found[-RUNS_LISTED:]


def picked_run(model: StudyModel, queue: Queue, shown: int | None) -> Entry | None:
    """Return the queued run shown: the one numbered ``shown``, else the study's last."""
    entries = study_entries(model, queue, every=True)
    for entry in entries:
        if entry.number == shown:
            return entry
    return entries[-1] if entries else None


@dataclass(frozen=True)
class Listed:
    """One run of a study, listed once: a queue's entry, a run record, or a sweep's point.

    An entry is listed while it has not ended, and after it ends where its run wrote no record the
    study holds: refused, broken off or stopped first. ``place`` counts the study's runs from its
    oldest, 1, and is 0 for a sweep's point, which is not counted; ``entry`` is a copy, as the
    queue's entry stood when the rows were listed; ``at`` is when the record was written or the
    entry queued, in seconds since the epoch; ``number`` is the queue's entry the run came from,
    None for a record no entry of the queue wrote; ``earlier`` numbers the entries before it that
    wrote the same record.

    A point is listed by its sweep's folder and its index in the plan, whether the queue holds an
    entry for it or not: ``word`` is its state, ``member`` what its sweep's folder says of it,
    ``entry`` the last of the queue's that did not leave it to an earlier solve, and ``record``
    the run its member names, None while an entry of it has not ended.
    """

    entry: Entry | None = None
    record: Path | None = None
    place: int = 0
    at: float | None = None
    number: int | None = None
    earlier: tuple[int, ...] = ()
    sweep: str = ""
    index: int = 0
    label: str = ""
    word: str = ""
    member: SweepPoint | None = None

    @property
    def key(self) -> str:
        """The key: ``entry:<number>``, ``record:<folder>`` or ``point:<sweep>:<index>``."""
        if self.point:
            return f"point:{self.sweep}:{self.index}"
        if self.entry is not None:
            return f"entry:{self.entry.number}"
        return f"record:{'' if self.record is None else self.record.name}"

    @property
    def numbers(self) -> tuple[str, ...]:
        """The numbers of the queue's entries that lead to the row, as a key writes them."""
        return tuple(str(each) for each in (*self.earlier, self.number) if each is not None)

    @property
    def identifier(self) -> str:
        """The record's folder as its first 12 characters; empty where no record is listed."""
        return "" if self.record is None else self.record.name[:12]

    @property
    def point(self) -> bool:
        """Whether the run is a sweep's point."""
        return self.sweep != ""

    @property
    def name(self) -> str:
        """The run's name: its place and when it ran, ``Run 2, 12 Dec 14:03``; a point's label."""
        if self.point:
            return self.label
        if self.at is None:
            return f"Run {self.place}"
        return f"Run {self.place}, {_when(self.at)}"


def _when(at: float) -> str:
    when = datetime.fromtimestamp(at).astimezone()  # the zone of the computer that serves the page
    return f"{when.day} {when:%b %H:%M}"


POINT_WORDS = (
    "solved",
    "blocked",
    "failed",
    "stopped",
    "running",
    "waiting",
    "not run",
    "no record",
)
"""The words of a point's state, in the order a sweep's row counts them."""


@dataclass(frozen=True)
class ListedSweep:
    """One sweep of a study, its folder's, with each of its points.

    ``at`` is when its newest entry was queued, else its newest point written, else its plan;
    ``axes`` holds each axis's name and the case paths it varies; ``refusal`` says why its plan
    does not read, and it then has no points.
    """

    folder: str
    at: float
    axes: tuple[tuple[str, tuple[str, ...]], ...] = ()
    points: tuple[Listed, ...] = ()
    refusal: str | None = None

    @property
    def key(self) -> str:
        """The sweep's key, ``sweep:<folder>``."""
        return f"sweep:{self.folder}"

    @property
    def counts(self) -> str:
        """The count of its points by state, ``3 solved, 1 failed``."""
        if self.refusal is not None:
            return "unreadable"
        words = [point.word for point in self.points]
        return ", ".join(f"{words.count(each)} {each}" for each in POINT_WORDS if each in words)

    def named(self, labels: Mapping[str, str]) -> str:
        """Return the sweep's name, ``Sweep over bias, 22 Dec 13:40``, its paths by ``labels``."""
        axes = [
            labels.get(paths[0], name) if len(paths) == 1 else name for name, paths in self.axes
        ]
        over = f" over {listed_words(axes)}" if axes else ""
        return f"Sweep{over}, {_when(self.at)}"


def listed_runs(model: StudyModel, queue: Queue) -> list[Listed]:
    """Return each run of the study once, the newest first.

    A run is a record, or an entry of the queue that is the study's own run: one not ended, or
    ended with no record the study holds. An ended entry whose run wrote a record is listed as that
    record; of several that wrote one record, the last is. A run's place counts from the oldest, by
    when it was queued, a record no entry of the queue wrote by when it was written; a sweep's
    point (:func:`listed_sweeps`) and a rebuild are not counted. The queue's line names a run by
    the same place (:func:`queue_places`).
    """
    # Before the records: a run done by then has written its own.
    entries = queue.snapshot()
    folders = model.project.runs.of(model.name, read=record_of)
    written = {folder.name: (folder / RUN_RECORD_FILENAME).stat().st_mtime for folder in folders}
    by_name = {folder.name: folder for folder in folders}
    # The runs of an unchanged study share one record: the last that wrote it stands for them all.
    wrote: dict[str, list[int]] = {}
    for entry in entries:
        if entry.counted and entry.study == model.name and _record_name(entry) in by_name:
            wrote.setdefault(_record_name(entry), []).append(entry.number)
    # Each run with the time it is ordered by and the entry's number, which breaks a tie.
    ordered: list[tuple[float, int, Listed]] = []
    for entry in entries:
        if not entry.counted or entry.study != model.name:
            continue
        name = _record_name(entry)
        *earlier, last = wrote.get(name, [entry.number])
        if last != entry.number:
            continue
        folder = by_name.pop(name, None)
        found = (
            Listed(entry=entry, at=entry.queued, number=entry.number)
            if folder is None
            else Listed(record=folder, at=written[folder.name], number=last, earlier=tuple(earlier))
        )
        ordered.append((entry.queued, entry.number, found))
    for name, folder in by_name.items():
        ordered.append((written[name], 0, Listed(record=folder, at=written[name])))
    ordered.sort(key=lambda each: each[:2])
    placed = [replace(found, place=place) for place, (_, _, found) in enumerate(ordered, start=1)]
    return placed[::-1]


def _record_name(entry: Entry) -> str:
    # The name of the run folder an ended entry wrote, or "" where it wrote none.
    directory = None if entry.run is None else entry.run.directory
    return Path(directory).name if entry.ended and directory else ""


def listed_sweeps(model: StudyModel, queue: Queue) -> list[ListedSweep]:
    """Return each sweep of the study on disk, the newest first, with the state of each point.

    A point's state is the word of its last entry in the queue while that has not ended. After
    that, a point whose file in the sweep's folder says it was solved is *solved*, however the
    entry ended, since an earlier solve wrote the file and its results stand; any other takes the
    word of an entry that did not end well, else what its file says.
    """
    queued: dict[tuple[str, int], list[Entry]] = {}
    # Before the sweeps' folders: a point done by then has written its file.
    for entry in queue.snapshot():
        if entry.index is not None and entry.study == model.name:
            queued.setdefault((entry.sweep, entry.index), []).append(entry)
    found = [_listed_sweep(model, path, queued) for path in model.project.runs.sweeps(model.name)]
    return sorted(found, key=lambda sweep: (sweep.at, sweep.folder), reverse=True)


# What a sweep's folder holds: its axes, its points and when the newest was written, else its plan.
@dataclass(frozen=True)
class _Swept:
    written: float
    axes: tuple[tuple[str, tuple[str, ...]], ...] = ()
    points: tuple[SweepPoint, ...] = ()
    refusal: str | None = None


def _sweep_stamp(folder: Path) -> Hashable:
    plan = stamp_of(folder / PLAN_FILENAME)
    members = folder / MEMBERS_DIRNAME
    files = sorted(members.iterdir()) if members.is_dir() else ()
    return None if plan is None else (plan, tuple((each.name, stamp_of(each)) for each in files))


def _read_sweep(project: Project, folder: Path) -> _Swept:
    members = folder / MEMBERS_DIRNAME
    files = list(members.glob("*.json")) if members.is_dir() else []
    stamps = [stamp_of(each) for each in files or (folder / PLAN_FILENAME,)]
    written = max((stamp[0] for stamp in stamps if stamp is not None), default=0) / 1e9
    try:
        points = project.runs.sweep_points(folder, read=record_of)
        drawn = cast("list[dict[str, Any]]", read_plan(folder / PLAN_FILENAME).document["axes"])
    except SweepPlanError as error:
        return _Swept(written, refusal=without_root(str(error), project.root))
    axes = tuple((str(axis["name"]), tuple(map(str, axis["paths"]))) for axis in drawn)
    return _Swept(written, axes, points)


_SWEEPS: Stamped[_Swept] = Stamped(_sweep_stamp)


def _listed_sweep(
    model: StudyModel, folder: Path, queued: Mapping[tuple[str, int], Sequence[Entry]]
) -> ListedSweep:
    held = _SWEEPS(folder, lambda path: _read_sweep(model.project, path))
    mine = {index: entries for (sweep, index), entries in queued.items() if sweep == folder.name}
    at = max((entry.queued for entries in mine.values() for entry in entries), default=held.written)
    if held.refusal is not None:
        return ListedSweep(folder.name, at, refusal=held.refusal)
    points = tuple(
        _listed_point(
            folder.name,
            sweep_label(model.name, member.index, len(held.points)),
            member,
            mine.get(member.index, ()),
        )
        for member in held.points
    )
    return ListedSweep(folder.name, at, held.axes, points)


# Each status of a member's file as a point's state; a failed one a check refused is *blocked*.
_MEMBER_WORDS = {
    "ok": "solved",
    "failed": "failed",
    "cancelled": "stopped",
    "not_run": "not run",
    "unread": "no record",
}


def _listed_point(sweep: str, label: str, member: SweepPoint, entries: Sequence[Entry]) -> Listed:
    last = entries[-1] if entries else None
    found = Listed(
        entry=last,
        number=None if last is None else last.number,
        earlier=tuple(entry.number for entry in entries[:-1]),
        sweep=sweep,
        index=member.index,
        label=label,
        word="blocked" if member.refused else _MEMBER_WORDS[member.status],
        member=member,
    )
    if last is not None and not last.ended:
        return replace(found, word=last.word)
    run = member.run
    if run is not None and (run / RUN_RECORD_FILENAME).is_file():
        found = replace(found, record=run)
    if last is None or last.status == "done":
        return found
    # An earlier solve's results stand, and the entry that left them says nothing of them.
    return replace(found, entry=None) if member.status == "ok" else replace(found, word=last.word)


def queue_places(project: Project, queue: Queue) -> dict[int, int]:
    """Return the place in its study of each run of the queue that *Runs* lists, by entry number."""
    places: dict[int, int] = {}
    for study in dict.fromkeys(entry.study for entry in queue.entries if entry.counted):
        places.update(_study_places(project, study, queue))
    return places


def _study_places(project: Project, study: str, queue: Queue) -> dict[int, int]:
    rows = listed_runs(StudyModel(project, study, queue), queue)
    return {
        number: row.place
        for row in rows
        if row.number is not None
        for number in (*row.earlier, row.number)
    }


class QueuePlaces:
    """:func:`queue_places` kept per study, counted again only where the study's runs moved.

    A study's runs move where a record folder comes or goes, a ``run.json`` is written, or one of
    its counted entries is queued or changes state.
    """

    def __init__(self) -> None:
        self._kept: dict[tuple[Path, str], tuple[Hashable, dict[int, int]]] = {}

    def __call__(self, project: Project, queue: Queue) -> dict[int, int]:
        """Return the place in its study of each run of the queue that *Runs* lists."""
        kept: dict[tuple[Path, str], tuple[Hashable, dict[int, int]]] = {}
        places: dict[int, int] = {}
        for study in dict.fromkeys(entry.study for entry in queue.entries if entry.counted):
            key = (project.root, study)
            seen = _runs_seen(project, study, queue)
            found = self._kept.get(key)
            if found is None or found[0] != seen:
                found = (seen, _study_places(project, study, queue))
            kept[key] = found
            places.update(found[1])
        self._kept = kept
        return places


# Each record folder of a study's runs by its name, with its run.json's time: a scan and a stat
# each, no record read.
def _written(project: Project, study: str) -> tuple[tuple[str, int | None], ...]:
    base = project.root / RUNS_FOLDER / study
    written: list[tuple[str, int | None]] = []
    for folder in sorted(base.iterdir()) if base.is_dir() else ():
        try:
            written.append((folder.name, (folder / RUN_RECORD_FILENAME).stat().st_mtime_ns))
        except OSError:
            written.append((folder.name, None))
    return tuple(written)


# What a study's places are counted from: its records, and each counted entry's number and state.
def _runs_seen(project: Project, study: str, queue: Queue) -> Hashable:
    entries = tuple(
        (entry.number, entry.status)
        for entry in queue.entries
        if entry.counted and entry.study == study
    )
    return _written(project, study), entries


def replayed(model: StudyModel, directory: Path) -> ConvergenceModel | None:
    """Return a recorded run's convergence, read from the project's store first."""
    record = record_of(directory)
    if record is None:
        return None
    return recorded_convergence(directory, model.project.session().store, record=record)


def record_quantities(directory: Path) -> list[tuple[str, float, str]]:
    """Return a record's scalar quantities, each its name, value and unit, as Runs lists them."""
    record = record_of(directory)
    return scalar_quantities(None if record is None else record.quantities)


def scalar_quantities(quantities: Mapping[str, object] | None) -> list[tuple[str, float, str]]:
    """Return the scalars of a run's quantities, each its name, value and unit."""
    found: list[tuple[str, float, str]] = []
    for name, value in quantities.items() if quantities is not None else ():
        unit = unit_of(name)
        if (
            unit is None
            or unit.kind not in RECORD_KINDS
            or not isinstance(value, int | float)
            or isinstance(value, bool)
        ):
            continue
        found.append((name, float(value), unit.pint))
    return found
