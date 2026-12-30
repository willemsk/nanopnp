"""What Study's reads and writes say and take: the fields' ids, the words, the values typed."""

from __future__ import annotations

import math
from collections.abc import Iterator, Mapping, Sequence
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Literal

from pydantic import ValidationError

from nanopnp.core.errors import InvalidValueError, UnknownNameError
from nanopnp.core.errors import listed as listed_words
from nanopnp.core.paths import without_root
from nanopnp.core.quantities import unit_of
from nanopnp.gui.convergence import ConvergenceModel
from nanopnp.gui.web.blocked import blocked_by
from nanopnp.gui.web.builds import REFUSED
from nanopnp.gui.web.fields import FIELDS, keeps_unit, label_of, output_label, plain, uncited
from nanopnp.gui.web.numbers import typeset
from nanopnp.gui.web.physics import corrections_listed
from nanopnp.gui.web.screens import SUITES
from nanopnp.gui.web.study import (
    MODEL_PATHS,
    STAGE_WORDS,
    AxisRow,
    LinkedCsv,
    Listed,
    ListedSweep,
    StudyModel,
    SweepMode,
    SweepRows,
    default_of,
    is_number,
    listed,
    models,
    offered,
    parsed,
    path_symbol,
    physics_rows,
    reached,
    record_of,
    record_quantities,
    replayed,
    scalar_quantities,
    text_at,
    text_of,
    unit_at,
    value_mark,
)
from nanopnp.gui.workbench.forms import Action, Choice, FormField, TableRow
from nanopnp.gui.workbench.interface import Look
from nanopnp.gui.workbench.outdated import STALE_TOPIC, STALE_WORD, stale_words
from nanopnp.gui.workbench.suites.served import (
    ITEM_TOPICS,
    NO_LIMIT,
    number_typed,
    range_text,
    to_box,
    to_field,
    with_unit,
)
from nanopnp.io.case import CaseValidationError, asked
from nanopnp.io.case_paths import UnknownCasePathError, case_fields, field_at, value_at
from nanopnp.io.variables import unit_symbol
from nanopnp.pipeline.checks import options_at
from nanopnp.sweep.document import Axis

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.api.project import Preflight, Project, StudyValue
    from nanopnp.api.project.runs import Staleness
    from nanopnp.gui.web.queue import Entry
    from nanopnp.gui.web.screens import Tool
    from nanopnp.gui.workbench.opened import Opened


NAME = "study"
"""The plugin Study's front end reads and writes through."""

TOPIC = ITEM_TOPICS["study"]
"""The topic a write of a study's file names; Study's forms and views read again on it."""

PLAN_TOPIC = "study:plan"
"""The topic of a sweep whose plan or forecast came to be known, which *Points* and Sweep hear."""

RUN_TOPIC = "study:run"
"""The topic of a followed run that moved: its state, its bands or its Newton steps."""

SCENE_TOPICS = (*ITEM_TOPICS.values(), "frame:queue", "frame:store")
"""The topics on which Study's forms and views read again: a write of one of its models and a store
cleaned, too."""

RESULTS_TOPIC = "analysis:results"
"""The topic the server's follower names where another process wrote a run (Analysis's own)."""

LIST_TOPICS = (*SCENE_TOPICS, STALE_TOPIC, RESULTS_TOPIC)
"""The topics on which *Runs* and Study's forms read again: a run that came out of date and one made
outside the workbench too."""

MAP_TOPICS = (
    TOPIC,
    "frame:queue",
    "frame:project",
    "frame:settings",
    "frame:store",
    STALE_TOPIC,
    RESULTS_TOPIC,
)
"""The topics on which the project map reads again: any item written, made, renamed or deleted, the
store cleaned, a run made outside the workbench, and the figures its numbers are written in."""

PICK_TOPICS = (TOPIC, "frame:queue", "frame:settings")
"""The topics on which *Manifest* and *Differences* read again: another run picked, or one ended."""

RUN_TOPICS = (TOPIC, "frame:queue", RUN_TOPIC)
"""The topics on which *Convergence* and *Rungs* read again: a followed run's steps too."""

POLL_S = 0.5
"""How often a run of the study that has not ended is looked at, in seconds."""

PACE_MS = 500
"""The least time between two reads of a view of *Runs*, while a run or a sweep moves."""

WHOLE = "whole"
MORE = "more"
MORE_VALUE = "more-value"
NEW_NAME = "variable-name"
NEW_VALUE = "variable-value"
NEW_UNIT = "variable-unit"
MODE = "sweep-mode"
ADD_AXIS = "sweep-add"
AXIS = "axis:"
AXIS_FORM = "axis-form:"
AXIS_ORIGIN = "axis-origin:"
RECIPE_KEYS = {
    "axis-start:": ("start", "Start"),
    "axis-stop:": ("stop", "Stop"),
    "axis-max:": ("max", "Largest"),
    "axis-count:": ("count", "Count"),
    "axis-zero:": ("zero", "With 0"),
}
"""The fields of a recipe, each with its key and its label."""
RANGE_KEYS = {
    "range-scale:": ("scale", "Scale"),
    "range-min:": ("min", "Minimum"),
    "range-max:": ("max", "Maximum"),
}
"""The fields of a sample's range, each with its key and its label."""
UNITED = ("start", "stop", "max", "min")
"""The keys of a recipe and of a range that hold a value of the axis, in its unit."""
SAMPLE_METHOD = "sample-method"
SAMPLE_COUNT = "sample-count"
SAMPLE_SEED = "sample-seed"
POINTS_FILE = "points-file"
POINTS_LINKED = "points-linked"
SCHEDULER = "script-scheduler"
DIFF_WITH = "diff-with"
"""The ids of the fields that hold no case path: the toggle, the adders' boxes and the sweep's."""

CONTINUATION = "numerics.continuation"
OUTPUTS = "outputs"
BEFORE = "Before the run"
"""The title of the summary beside a study's map."""

MINUTE_S = 60
COLUMN_ROWS = 5
"""The most outputs that stand in one column."""

NO_RUN = "No run yet. Run study starts one."
PICK_POINT = "A sweep is picked. Open its row in Runs and pick a point."
NONE_FAILED = "No point failed."
NONE_LEFT = "No point is left to run."
NO_MANIFEST = "The run has written no manifest."
ONE_ALONE = "A number that only one of the two runs records is not compared."
NO_CASE = "The study is blocked"
NO_SWEEP = "No sweep yet. Add an axis."
NO_SECOND = "The study has no second run to compare with."
OTHER_FORM = "The sweep's file writes its axes in another form. Edit them in the file."
MODE_HELP: dict[SweepMode, tuple[str, list[str]]] = {
    "every": (
        "Each combination of the rows' values is a point. The sweep runs the study once a "
        "point, first at each axis's origin.",
        ["sweep", "origin"],
    ),
    "stepped": (
        "Point k takes each row's k-th value. A row of one value keeps it. The sweep runs the "
        "study once a point.",
        ["sweep"],
    ),
    "sampled": (
        "Each point takes a value of each row's range, drawn at random from the seed. The sweep "
        "runs the study once a point, each point of the sample from scratch.",
        ["sweep", "sample"],
    ),
}
"""What each way of combining rows makes and runs, with the glossary's terms it uses."""
AXES_COLUMNS: dict[SweepMode, list[str]] = {
    "every": ["Axis", "Steps"],
    "stepped": [],
    "sampled": ["Axis", "Scale"],
}
SCALES = {"linear": "Linear", "log": "Logarithmic"}
NO_RANGE = "Add an axis first."
UNLOADED = "The sweep's file does not load. Correct it in the file."
LINKED_ROWS = "The points are the linked CSV's. Copy them into the sweep to add an axis."
CHECKING = "The points are being checked. What each builds is not known yet."
FORECASTING = "What each point builds is being worked out."
NOT_CHECKED = "The points are being checked."
"""Why a sweep neither runs nor is scripted until its plan is known."""
TIME_UNKNOWN = "What it builds and how long it takes are not known yet."
WAVE_NOTE = "A point waits for the wave before it, whose solution it starts from."
RUN_COLUMNS = ("Run", "State", "Bias", "Current", "Conductance")
STATE_COLUMN = RUN_COLUMNS.index("State")
QUANTITY_COLUMNS = {"bias_V": 2, "current_A": 3, "conductance_S": 4}
"""The column of *Runs* each recorded quantity stands in."""
DASH = "\N{EM DASH}"
SAID_ALONE = {
    "structure.symmetry.axis": "Symmetry axis",
    "numerics.mesh.maxh_nm": "Global mesh size",
    "numerics.mesh.sizes.protein_nm": "Mesh size at the protein",
    "numerics.mesh.sizes.electrolyte_nm": "Mesh size in the electrolyte",
    "numerics.mesh.sizes.arc_nm": "Mesh size at the outer boundary",
    "numerics.mesh.sizes.axis_in_pore_nm": "Mesh size on the axis in the pore",
    "numerics.mesh.wall_h_nm": "Mesh size at the wall",
    "numerics.mesh.boundary_layer": "Mesh boundary layer",
    "physics.model": "Equations solved",
    "numerics.wall_distance.sources": "Wall distance measured from",
    "numerics.wall_distance.max_distance_nm": "Cap on the wall distance",
}
"""The label of each path whose field's label leans on its form's section, said where it stands
alone: in *More values* and as a row of *Values*."""
RowState = Literal["empty", "building", "built", "stale", "blocked"]
POINT_STATES: dict[str, RowState] = {
    "solved": "built",
    "running": "building",
    "waiting": "building",
    "not run": "empty",
}
"""The state of each word of a sweep's point; any other did not end well and is *blocked*."""

ON_SWEEP = ("cancel-sweep", "retry-failed", "run-rest")
"""The actions of a picked sweep, each written with the sweep's folder after a colon."""

FAILED = frozenset({"failed", "blocked"})
"""The states of a sweep's points that *Retry failed* runs again."""

LEFT = frozenset({"stopped", "not run", "no record"})
"""The states of a sweep's points that *Run the rest* runs."""

Key = tuple[str, str]

PICKED = ("entry:", "record:", "sweep:", "point:")
"""What a key of *Runs* starts with: a run by its entry or its record, a sweep, or a point."""

# -- what the reads and writes share ----------------------------------------------------------


# Refuse what a sweep's write raises in the library's words, free of the project's folder.
@contextmanager
def _said(project: Project) -> Iterator[None]:
    try:
        yield
    except (*REFUSED, TypeError) as error:
        raise InvalidValueError(without_root(str(error), project.root)) from None


# A field's id parted into what it is and the place of its row: ``axis-start:0``.
def _split(field: str) -> tuple[str, str]:
    name, colon, index = field.partition(":")
    return name + colon, index


def _place(found: SweepRows, index: str) -> int:
    if not index.isdigit() or int(index) >= len(found.rows):
        raise InvalidValueError(f"The sweep has no axis {index}.")
    return int(index)


# A value as an axis's box writes it: it is read back whole, so a number keeps every figure.
def _boxed(value: object) -> str:
    if isinstance(value, list | tuple):
        return ", ".join(_boxed(each) for each in value)
    if value is None or isinstance(value, bool):
        return text_of(value)
    return repr(value) if isinstance(value, float) else str(value)


# A number typed at a row of the case path ``path``, with its unit or without; ``unit`` is the one
# a swept variable declares.
def _number(path: str, value: object, look: Look, unit: str | None = None) -> float:
    with_unit(path, value, look, None if unit is None else unit_symbol(unit))
    number = number_typed(value, path, unit) if isinstance(value, str) else value
    if not isinstance(number, int | float) or isinstance(number, bool):
        raise InvalidValueError("Type a number.")
    if not math.isfinite(number):
        raise InvalidValueError("Type a finite number.")
    return float(number)


def _whole(value: object, least: int | None = None) -> int:
    number = _number("", value, Look())
    if number != int(number) or (least is not None and number < least):
        floor = "" if least is None else f" of {least} or more"
        raise InvalidValueError(f"Type a whole number{floor}.")
    return int(number)


# Refuse a value an axis of the case path ``path`` cannot take, at the axis's box, in the words
# of what the schema asks, as the plan would refuse it after the write.
def _axis_value(path: str, value: object, look: Look) -> None:
    try:
        field_at(path).validate(value)
    except CaseValidationError as error:
        found = error.__context__
        said = (
            [asked(problem) for problem in found.errors()]
            if isinstance(found, ValidationError)
            else []
        )
        words = " ".join(f"{each}." for each in said if each) or plain(str(error), look, (path,))
        raise InvalidValueError(
            f"The axis does not take {text_at(look, path, value)}. {words}"
        ) from None


def _key(model: StudyModel) -> Key:
    return str(model.project.root), model.name


def _ended(opened: Opened) -> int:
    return sum(entry.ended for entry in opened.bench.queue.entries)


# Why *Run remaining* starts no study, of ``studies`` of which ``unrun`` hold no run.
def _none_unrun(studies: int, unrun: int) -> str:
    if not studies:
        return "This project holds no study yet."
    if not unrun:
        return "Every study has a run."
    return "Each study with no run yet is blocked, waiting or running."


def _stage_words(stages: Sequence[str], none: str) -> str:
    return listed_words(STAGE_WORDS.get(stage, stage) for stage in stages) if stages else none


# What the stages to build took in the newest run that built them all; no line where none is built.
def _time_line(look: Look, found: Preflight) -> list[tuple[str, str]]:
    if not found.builds:
        return []
    if found.timed is None:
        return [("Last time", "not known, as no run built these stages together")]
    seconds = found.timed[0]
    if seconds < MINUTE_S:
        return [("Last time", look.text(seconds, "s"))]
    minutes, rest = divmod(round(seconds), MINUTE_S)
    hours, minutes = divmod(minutes, 60)
    return [("Last time", f"{hours} h {minutes} min" if hours else f"{minutes} min {rest} s")]


def _own_words(look: Look, path: str, value: object) -> str:
    if path == OUTPUTS and isinstance(value, list | tuple):
        return listed_words(output_label(str(each)) for each in value)
    return _plain_value(look, path, value)


# The physics *Overview* lists, and each correction's model and parts, or that it is off.
def _physics_lines(look: Look, model: StudyModel) -> list[tuple[str, str]]:
    lines = [
        (label.partition(",")[0], _plain_value(look, path, value))
        for path, label, value, _ in physics_rows(model) or ()
    ]
    resolved = model.resolved()
    if resolved is not None:
        lines += [(name, said or "off") for name, said in corrections_listed(resolved)]
    return lines


def _suite_tools() -> tuple[Tool, ...]:
    return next(each for each in SUITES if each.id == NAME).tools


def _tool(tool: str) -> Tool:
    noun = tool.removeprefix(f"{NAME}:")
    for each in _suite_tools():
        if each.id == noun:
            return each
    raise UnknownNameError(f"Study has no tool {text_of(tool)}.")


def run_state(
    row: Listed | None, stale: Mapping[str, Staleness] | None = None
) -> tuple[RowState, str]:
    """Return a run's state for the tree's row, and its word, as *solved* or *waiting*.

    A solved run whose key is in ``stale`` is *out of date*.

    An entry that did not end well is said in the queue's word: *blocked* where a check refused
    it, *failed* where it broke off, *stopped* where it was stopped or dropped.
    """
    if row is None:
        return "empty", "no run"
    if row.point:
        if row.word == "solved" and stale is not None and row.key in stale:
            return "stale", STALE_WORD
        return POINT_STATES.get(row.word, "blocked"), row.word
    if row.entry is not None and row.entry.ended and row.entry.status != "done":
        return "blocked", row.entry.word
    if row.entry is not None and row.record is None and row.entry.ended:
        return "blocked", "no record"
    if row.entry is not None and row.record is None:
        return "building", "running" if row.entry.status == "running" else "waiting"
    if row.record is not None and "qoi" in reached(row.record):
        if stale is not None and row.key in stale:
            return "stale", STALE_WORD
        return "built", "solved"
    return "blocked", "stopped"


def _ended_without(
    model: StudyModel, row: Listed, entry: Entry, look: Look
) -> tuple[list[str], list[Action]]:
    # What is said of an entry that holds no record, and the link to what refused it.
    refusal = None if entry.run is None else entry.run.refusal
    if entry.word == "blocked" and refusal is not None:
        cause = blocked_by(model, refusal, look)
        return [cause.reason], to_field(cause)
    if not entry.ended:
        return [], []
    if entry.status == "failed":
        return ["The run wrote no record. The log says why."], []
    if row.point:
        return ["The point's record is not in the sweep's folder."], []
    return ["The run's record is not among the study's runs."], []


# Whether a path takes a list of words, as a composed model's terms.
def _takes_words(path: str) -> bool:
    return path in FIELDS and FIELDS[path].kind == "list" and bool(options_at(path))


# The words a path takes, or None: a study's file may write a key that is no path of a case.
def _words_at(path: str) -> tuple[str, ...] | None:
    if _takes_words(path):
        # No one of them is the value.
        return None
    try:
        return options_at(path)
    except UnknownCasePathError:
        return None


def _typed(path: str, value: object, look: Look, unit: str | None = None) -> object:
    # A word of a choice stays a word: YAML would read none as nothing. A number typed with its
    # unit is read in the field's, or in ``unit``, a swept variable's; any other text is an
    # expression, as `v` or `2 * v`.
    symbol = path_symbol(path) if unit is None else unit_symbol(unit)
    if isinstance(value, str) and _takes_words(path):
        # As YAML writes a list, or as its box shows one: its members with commas between.
        found = parsed(value)
        return found if isinstance(found, list) else [each.strip() for each in value.split(",")]
    if isinstance(value, str) and not _words_at(path):
        try:
            return number_typed(value, path, unit)
        except UnknownNameError:
            found = parsed(value)
            # YAML reads 1_000 as a number too, which the page sends with no unit after it.
            if is_number(found) and unit_at(look, path, symbol) != symbol:
                raise
            return found
    with_unit(path, value, look, symbol)
    return value


def _current(model: StudyModel, path: str) -> object:
    # The value an axis added starts from: the one the study runs with.
    if path in MODEL_PATHS:
        return models(model).get(path.removeprefix("models."), "")
    case = model.case()
    if case is None:
        return default_of(path)
    if path.startswith("variables."):
        entry = case.variables.get(path.removeprefix("variables."), {})
        return entry.get("value", entry.get("expression")) if isinstance(entry, dict) else entry
    try:
        return value_at(case, path)
    except UnknownCasePathError:
        return default_of(path)


def _value_line(look: Look, value: StudyValue) -> str:
    # One line across the row says it all: the cell under the box holds no words.
    unit = unit_at(look, value.path)

    def said(number: object) -> str:
        return f"{text_at(look, value.path, number)} {unit}".strip()

    default = default_of(value.path)
    if value.own and value.kind != "study":
        given = "sets none" if value.model is None else f"gives {said(value.model)}"
        who = f"set by the study. The {value.kind} model {given}"
    elif value.kind == "study":
        who = "set by the study"
        if default is not None:
            who += f". The default is {said(default)}"
    elif value_mark(value) is not None:
        who = f"set by the {value.kind} model. The default is {said(default)}"
    else:
        who = f"from the {value.kind} model"
    head = who[0].upper() + who[1:] if value.name == value.path else f"{value.name}, {who}"
    return f"{head}. {_limit_line(look, value)}"


# As the line above, of a value whose model's is not known while the study forms no case.
def _written_line(look: Look, value: StudyValue) -> str:
    if value.kind == "study":
        return _value_line(look, value)
    return f"Set by the study in place of the {value.kind} model's. {_limit_line(look, value)}"


def _limit_line(look: Look, value: StudyValue) -> str:
    limit = range_text(look, value.path, value.low, value.high)
    return "No limit set." if limit == NO_LIMIT else f"Range: {limit}."


# The outputs a study asks for, those its file lists where it forms no case; None where unknown.
def _outputs_of(model: StudyModel) -> list[str] | None:
    case = model.case()
    if case is not None:
        return list(case.outputs)
    body = model.body()
    if "outputs" not in body:
        return None
    written = body["outputs"]
    return [str(each) for each in written] if isinstance(written, list) else []


# A case's value as a tool writes it: a number in its unit with its prefix.
def _plain_value(look: Look, path: str, value: object) -> str:
    if isinstance(value, int | float) and not isinstance(value, bool):
        unit = unit_of(path.rpartition(".")[2])
        return look.text(float(value), "" if unit is None else unit.pint, exact=True)
    return text_of(value)


def study_label(path: str) -> str:
    """Return the label Study gives a case path: one that names its section, else its field's."""
    return SAID_ALONE.get(path) or label_of(path)


# The paths *More values* offers, each with its label, a shared one with its section.
def _more_offered(model: StudyModel, tool: Tool) -> dict[str, str]:
    shown = {value.path for value in listed(model)} | set(tool.fields)
    paths = [
        each.path
        for each in case_fields()
        if each.path not in shown and offered(each.path) and each.path not in MODEL_PATHS
    ]
    labels = {path: study_label(path) for path in paths}
    counted: dict[str, int] = {}
    for label in labels.values():
        counted[label] = counted.get(label, 0) + 1
    return {
        path: label
        if counted[label] == 1
        else f"{label}, {label_of(path.rpartition('.')[0]) if '.' in path else path}"
        for path, label in labels.items()
    }


# The run's convergence, and what is said where there is none.
def _convergence(
    model: StudyModel, row: Listed | ListedSweep | None
) -> tuple[ConvergenceModel | None, str]:
    if row is None:
        return None, NO_RUN
    if isinstance(row, ListedSweep):
        return None, PICK_POINT
    run = None if row.entry is None else row.entry.run
    if run is not None and run.convergence.bands:
        return run.convergence, ""
    if row.entry is not None and row.record is None:
        if row.entry.ended:
            return None, "The run ended before its solve."
        return None, "The run has not reached its solve yet."
    if row.record is None:
        return None, "The point has no run."
    found = replayed(model, row.record)
    if found is None:
        return None, "The solve recorded no Newton history."
    return found, ""


# A row of *Runs* as the table takes it: a run or a point, or with ``open`` a sweep.
@dataclass(frozen=True)
class _Row:
    key: str
    cells: list[str]
    values: list[float | None]
    tip: str | None = None
    level: int = 0
    open: bool | None = None


def _sweep_row(sweep: ListedSweep, labels: Mapping[str, str], *, shown: bool) -> _Row:
    # A sweep whose plan does not read has no point to show, and its tooltip says why.
    return _Row(
        sweep.key,
        [sweep.named(labels), sweep.counts, *[""] * len(QUANTITY_COLUMNS)],
        [None] * len(RUN_COLUMNS),
        tip=sweep.refusal,
        open=None if sweep.refusal is not None else shown,
    )


def _run_row(
    look: Look, row: Listed, stale: Mapping[str, Staleness], *, name: str | None = None
) -> _Row:
    # Each cell's text, and the number a quantity's cell is written from, which sorts its column.
    # A sweep's point is given its place as its `name`: the row over it names the sweep.
    cells = [DASH] * len(RUN_COLUMNS)
    values: list[float | None] = [None] * len(RUN_COLUMNS)
    cells[0] = name or row.name
    cells[STATE_COLUMN] = state = run_state(row)[1]
    # An entry's stage and rung stand in the form and the queue's line.
    stages = () if row.record is None else reached(row.record)
    if "qoi" not in stages and stages:
        cells[STATE_COLUMN] = f"{state} at its {STAGE_WORDS.get(stages[-1], stages[-1])}"
    if row.key in stale:
        cells[STATE_COLUMN] = f"{state}, {STALE_WORD}"
    for quantity, value, pint in _numbers(row):
        if quantity in QUANTITY_COLUMNS:
            cells[QUANTITY_COLUMNS[quantity]] = look.text(value, pint)
            values[QUANTITY_COLUMNS[quantity]] = value
    level = 0 if name is None else 1
    return _Row(row.key, cells, values, tip=_run_tip(look, row, stale), level=level)


# A run's scalars: its record's, or for a point those its sweep's folder holds.
def _numbers(row: Listed) -> list[tuple[str, float, str]]:
    if row.member is not None:
        return scalar_quantities(row.member.quantities)
    return [] if row.record is None else record_quantities(row.record)


# A row's tooltip: what makes its run out of date, then the run's identifier.
def _run_tip(look: Look, row: Listed, stale: Mapping[str, Staleness]) -> str | None:
    old = stale.get(row.key)
    said = [] if old is None else [f"Out of date. {stale_words(old, look)}."]
    said += [f"Identifier {row.identifier}"] if row.identifier else []
    return " ".join(said) or None


def _to_axis(study: str) -> Action:
    # The button to the choice that adds the sweep's axis.
    return to_box(f"{NAME}/{study}", ADD_AXIS, f"{NAME}:sweep", "Add an axis")


def _linked_line(axis: Axis) -> str:
    said = "not read" if axis.unread else _points(len(axis.points()))
    return f"Points of {Path(str(axis.csv)).name}: {said}"


# The row of a linked CSV: its name, where it lies, and what it holds or why it is not read.
def _linked_row(linked: LinkedCsv, names: Mapping[str, str], look: Look) -> TableRow:
    if linked.refusal is None:
        columns = listed_words(names.get(path, path) for path in linked.columns)
        said = f"{_points(linked.count)}, each setting {columns}."
    else:
        # A column is headed by its case path, which the file is corrected by.
        said = typeset(uncited(linked.refusal, look))
    return TableRow(
        id="axis-0",
        label=Path(linked.file).name,
        lines=[f"Linked: {linked.file}", said],
        actions=[Action(id="remove-axis:0", label="Remove axis", icon="remove")],
    )


def _values(axis: Axis) -> list[object]:
    return [point[str(axis.path)] for point in axis.points()]


def _values_field(index: int, row: AxisRow, label: str, symbol: str) -> FormField:
    return FormField(
        id=f"{AXIS}{index}",
        label=label,
        kind="text",
        value=", ".join(_boxed(each) for each in row.values),
        unit=symbol or None,
        keeps_unit=keeps_unit(row.path),
        lists=True,
        help="Values separated by commas.",
    )


def _points(count: int) -> str:
    return f"{count} point{'' if count == 1 else 's'}"


# What a sweep's cancelling stops: ``12 waiting points are dropped and 2 running ones stopped.``
def _stops(waiting: int, running: int) -> str:
    dropped = f"{waiting} waiting point{' is' if waiting == 1 else 's are'} dropped"
    if not running:
        return f"{dropped}."
    if not waiting:
        return f"{running} running point{' is' if running == 1 else 's are'} stopped."
    return f"{dropped} and {running} running one{'' if running == 1 else 's'} stopped."


# What a picked sweep offers: its live points stopped, those that broke run again, and the rest run.
def _sweep_actions(sweep: ListedSweep) -> list[Action]:
    words = [point.word for point in sweep.points]
    waiting, running = words.count("waiting"), words.count("running")
    actions = []
    if waiting or running:
        actions.append(
            Action(
                id=f"cancel-sweep:{sweep.folder}",
                label="Cancel sweep\N{HORIZONTAL ELLIPSIS}",
                confirm=f"Cancel this sweep? {_stops(waiting, running)} "
                "Solved points keep their results.",
            )
        )
    for verb, label, states, none in (
        ("retry-failed", "Retry failed", FAILED, NONE_FAILED),
        ("run-rest", "Run the rest", LEFT, NONE_LEFT),
    ):
        count = sum(word in states for word in words)
        actions.append(
            Action(
                id=f"{verb}:{sweep.folder}",
                label=f"{label} ({_points(count)})" if count else label,
                held=None if count else none,
            )
        )
    return actions


# Two runs as short as they are still told apart: ``Run 2`` and ``Point 1 of 5``, and two points of
# one number by their sweeps' times too.
def _heads(first: str, second: str) -> tuple[str, str]:
    def parted(name: str) -> tuple[str, str]:
        start, _, last = name.rpartition(", ")
        if name.startswith("Run "):
            return start, last
        return f"{last[0].upper()}{last[1:]}", start.rpartition(", ")[2]

    (one, at), (two, then) = parted(first), parted(second)
    return (one, two) if one != two else (f"{one}, {at}", f"{two}, {then}")


# How far an entry's run has come, which changes at each Newton step.
def _moving(entry: Entry) -> list[str]:
    if entry.run is None:
        return []
    progress = entry.run.progress_line()
    lines = [f"Reached: {progress}."] if progress else []
    return [*lines, entry.run.convergence.headline] if entry.run.convergence.bands else lines


def _show_result(model: StudyModel, row: Listed | None) -> Action | None:
    # A run that recorded its quantities is shown in Analysis as the shown run.
    record = None if row is None or row.record is None else record_of(row.record)
    if row is None or row.record is None or record is None or not record.quantities:
        return None
    root = model.project.root
    folder = row.record.relative_to(root) if row.record.is_relative_to(root) else row.record
    return Action(
        id="show-result",
        label="Show result",
        command="analysis:show-run",
        args={"run": folder.as_posix()},
    )


def _scalar(value: object) -> float | int | str | bool | None:
    return value if isinstance(value, float | int | str | bool) else None


# A field of a case path's kind: a choice of its words, a toggle, a number or a text.
def _field(  # noqa: PLR0913 - a field's parts, each a keyword of its own
    id: str,
    label: str,
    value: object,
    *,
    path: str | None = None,
    unit: str = "",
    default: object = None,
    changed: Literal["value", "override"] | None = None,
    hint: str | None = None,
    resets: bool = False,
) -> FormField:
    at = path or id
    words = _words_at(at)
    if words:
        kind: Literal["number", "text", "choice", "toggle"] = "choice"
    elif isinstance(value, bool) or isinstance(default, bool):
        kind = "toggle"
    elif (isinstance(value, int | float) or isinstance(default, int | float)) and not isinstance(
        value, str
    ):
        kind = "number"
    else:
        kind = "text"
    shown: float | int | str | bool | None
    if value is None:
        shown = None
    elif kind == "choice":
        shown = str(value)
    elif kind in ("number", "toggle") and isinstance(value, float | int | bool):
        shown = value
    else:
        shown = _boxed(value)
    return FormField(
        id=id,
        label=label,
        kind=kind,
        value=shown,
        unit=unit or (FIELDS[at].unit if at in FIELDS else "") or path_symbol(at) or None,
        keeps_unit=keeps_unit(at),
        choices=[Choice(value=word, label=word) for word in words] if words else None,
        default=_scalar(default),
        changed=changed,
        hint=hint,
        resets=resets,
    )
