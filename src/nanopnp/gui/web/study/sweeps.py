"""A study's sweep as the rows of its form: read from its file, checked and written back."""

from __future__ import annotations

import math
from collections.abc import Hashable, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING, Any, cast

from pydantic import TypeAdapter, ValidationError

from nanopnp.api.project.studies import StudyValue, described
from nanopnp.core.errors import InvalidValueError, RuledValueError
from nanopnp.core.paths import without_root
from nanopnp.gui.web.builds import REFUSED
from nanopnp.gui.web.changes import unit_of as path_unit
from nanopnp.gui.web.fields import UNITS, keeps_unit
from nanopnp.gui.web.numbers import typeset
from nanopnp.gui.web.runs import sweep_file
from nanopnp.gui.web.study.model import (
    KIND_TITLES,
    MOST_POINTS,
    SAMPLE,
    STEPS,
    AxisForm,
    StudyModel,
    SweepMode,
    first_sample,
)
from nanopnp.io.case import CaseDocument, CaseValidationError
from nanopnp.io.case import said as sentence
from nanopnp.io.case_paths import UnknownCasePathError, schema_default, value_at
from nanopnp.io.models import METADATA_KEYS, MODEL_KINDS, ModelKind, leaves
from nanopnp.io.models import owner_of as kind_of
from nanopnp.io.project import SWEEPS_FOLDER
from nanopnp.io.stamps import Stamped, stamp_of
from nanopnp.io.variables import unit_symbol
from nanopnp.pipeline.checks import default_run
from nanopnp.sweep.document import Axis, linked_files, load_sweep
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

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.gui.web.look import Look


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


def default_of(path: str, case: CaseDocument | None = None) -> object:
    """Return the default of a case path, or None where it has none.

    Parameters
    ----------
    case
        The case it is read beside, where a default depends on the other values.
    """
    try:
        if case is None:
            has_default, default = schema_default(path)
        else:
            has_default, default = default_run(case, path)
    except UnknownCasePathError:
        return None
    return default if has_default else None


def value_run(case: CaseDocument, path: str) -> object:
    """Return the value a case runs with at a path: its own, else its default."""
    found = value_at(case, path)
    return default_of(path, case) if found is None else found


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
            f"This makes {count:,} points. A sweep set up here can have at most {MOST_POINTS:,}."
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
                    "A sample draws numbers between a minimum and a maximum. "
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
        StudyValue(kind_of(path), path, path, *described(path), None, value, True)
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
