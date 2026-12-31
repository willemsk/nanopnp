"""The writes of a study's sweep: its axes, its sample, its CSV of points and its script."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import replace
from pathlib import Path
from typing import TYPE_CHECKING, Any, cast

from nanopnp.core.errors import InvalidValueError
from nanopnp.gui.web.runs import SCHEDULERS, sweep_file, write_script, write_sweep
from nanopnp.gui.web.study import (
    AXIS_FORMS,
    METHODS,
    MODEL_PATHS,
    STEPS,
    SWEEP_MODES,
    AxisRow,
    LinkedCsv,
    StudyModel,
    SweepMode,
    SweepRows,
    axes,
    axis_paths,
    axis_symbol,
    check_points,
    check_range,
    check_unlinked,
    declared_unit,
    forget,
    in_mode,
    is_number,
    parsed,
    range_of,
    read_sweep,
    recipe_of,
    text_of,
    written_axes,
)
from nanopnp.gui.workbench.forms import NUMBER
from nanopnp.gui.workbench.suites.served import file_changed
from nanopnp.gui.workbench.suites.study.read import _StudyRead
from nanopnp.gui.workbench.suites.study.words import (
    ADD_AXIS,
    AXIS,
    AXIS_FORM,
    AXIS_ORIGIN,
    MODE,
    OTHER_FORM,
    POINTS_FILE,
    POINTS_LINKED,
    RANGE_KEYS,
    RECIPE_KEYS,
    SAMPLE_COUNT,
    SAMPLE_METHOD,
    SAMPLE_SEED,
    SCALES,
    SCHEDULER,
    TOPIC,
    _axis_value,
    _boxed,
    _current,
    _number,
    _place,
    _said,
    _split,
    _typed,
    _whole,
)
from nanopnp.io.project import INPUTS_FOLDER, project_lock
from nanopnp.sweep.document import Axis
from nanopnp.sweep.generate import points_from_csv

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.gui.workbench.interface import Context
    from nanopnp.gui.workbench.opened import Opened


class _StudySweeps:
    def __init__(self, opened: Opened, read: _StudyRead) -> None:
        self.opened = opened
        self._read = read

    # Run an action on the rows of Sweep's form; return whether ``verb`` is one.
    def _act_on_rows(self, context: Context, model: StudyModel, verb: str, what: str) -> bool:
        if verb == "remove-axis" and what.isdigit():
            self._remove_axis(context, model, int(what))
        elif verb == "new-seed":
            found = self._formed(model, "sampled")
            self._sample(context, model, SAMPLE_SEED, found.sample.seed + 1)
        elif verb == "copy-points":
            self._copy_points(context, model)
        elif verb == "write-script":
            self._write_script(context, model)
        else:
            return False
        return True

    # Write a field of Sweep's form; return whether ``field`` is one.
    def _write_sweep(self, context: Context, model: StudyModel, field: str, value: object) -> bool:
        name, index = _split(field)
        if field == MODE:
            self._mode(context, model, value)
        elif field == ADD_AXIS:
            self._add_axis(context, model, value)
        elif name == AXIS:
            self._axis(context, model, index, value)
        elif name == AXIS_FORM:
            self._axis_form(context, model, index, value)
        elif name == AXIS_ORIGIN:
            self._origin(context, model, index, value)
        elif name in RECIPE_KEYS:
            self._recipe(context, model, name, index, value)
        elif name in RANGE_KEYS:
            self._range(context, model, name, index, value)
        elif field in (SAMPLE_METHOD, SAMPLE_COUNT, SAMPLE_SEED):
            self._sample(context, model, field, value)
        elif field == POINTS_LINKED:
            self._read.held(model).linked = None if value is None else bool(value)
            context.changed(TOPIC)
        elif field == POINTS_FILE:
            if not isinstance(value, str) or not value:
                raise InvalidValueError("Choose a CSV of points.")
            self._import(context, model, Path(value).expanduser().resolve())
        elif field == SCHEDULER:
            if value not in SCHEDULERS:
                raise InvalidValueError("A cluster script is for Slurm or a shell script.")
            self._read.held(model).scheduler = value
            context.changed(TOPIC)
        else:
            return False
        return True

    # The sweep's rows, where its file writes them in a form the rows hold, and in ``mode``.
    def _formed(self, model: StudyModel, mode: SweepMode | None = None) -> SweepRows:
        found = self._read._rows(model)
        if found is None:
            read = read_sweep(model)
            raise InvalidValueError(OTHER_FORM if read.axes else str(read.refusal))
        if mode is not None and (found.mode != mode or not found.rows):
            raise InvalidValueError(
                f"The sweep has no row of {SWEEP_MODES[mode]}. Its form has changed since."
            )
        return found

    def _write_rows(self, context: Context, model: StudyModel, found: SweepRows) -> None:
        project = model.project
        source = sweep_file(project, model.name)
        written: list[Axis] = []
        # Counted before a value of it is made.
        check_points(found.points)
        with _said(project):
            if found.rows or found.linked is not None:
                kept = axes(model)
                # A CSV is read from this folder, which a new project has not got yet.
                source.parent.mkdir(parents=True, exist_ok=True)
                written = written_axes(found, axis_paths(model), kept, beside=source.parent)
        self._write_axes(context, model, written)
        self._read.held(model).mode = found.mode

    # Write the sweep over ``written``, or remove its file where there is no axis.
    def _write_axes(self, context: Context, model: StudyModel, written: Sequence[Axis]) -> None:
        project = model.project
        linked = [axis for axis in (*axes(model), *written) if axis.csv is not None]
        with _said(project):
            if written:
                write_sweep(project, model.name, written)
            else:
                with project_lock(project.root):
                    sweep_file(project, model.name).unlink(missing_ok=True)
        forget(model)
        if linked:
            # A CSV linked or let go is another file that the frame follows.
            file_changed(context, TOPIC)
        else:
            context.changed(TOPIC)
            context.changed("frame:changes")

    def _write_row(
        self, context: Context, model: StudyModel, found: SweepRows, index: int, row: AxisRow
    ) -> None:
        rows = (*found.rows[:index], row, *found.rows[index + 1 :])
        self._write_rows(context, model, replace(found, rows=rows))

    def _remove_axis(self, context: Context, model: StudyModel, index: int) -> None:
        found = self._formed(model)
        if found.linked is not None and index == 0:
            self._write_rows(context, model, SweepRows(found.mode))
            return
        at = _place(found, str(index))
        rows = (*found.rows[:at], *found.rows[at + 1 :])
        self._write_rows(context, model, replace(found, rows=rows))

    def _mode(self, context: Context, model: StudyModel, value: object) -> None:
        if value not in SWEEP_MODES:
            raise InvalidValueError(
                "A sweep combines its rows as every combination, a stepped list or a sample."
            )
        turned = in_mode(self._formed(model), value, axis_paths(model))
        if not turned.rows:
            self._read.held(model).mode = turned.mode
            context.changed(TOPIC)
            return
        self._write_rows(context, model, turned)

    def _add_axis(self, context: Context, model: StudyModel, value: object) -> None:
        offered_paths = axis_paths(model)
        if value is None:
            return
        path = str(value)
        if path not in offered_paths:
            raise InvalidValueError(f"A sweep of this study cannot vary {path}.")
        found = self._formed(model)
        check_unlinked(found)
        if any(row.path == path for row in found.rows):
            raise InvalidValueError(f"{offered_paths[path]} already has an axis.")
        current = _current(model, path)
        if found.mode != "sampled":
            row = AxisRow(path, (current,))
        elif is_number(current):
            row = AxisRow(path, range=range_of((current,)))
        else:
            raise InvalidValueError(
                f"A sample draws numbers between a minimum and a maximum. {offered_paths[path]} "
                "takes other values."
            )
        self._write_rows(context, model, replace(found, rows=(*found.rows, row)))

    def _axis(self, context: Context, model: StudyModel, index: str, value: object) -> None:
        found = self._formed(model)
        at = _place(found, index)
        row = found.rows[at]
        if found.mode == "sampled" or row.generate is not None:
            raise InvalidValueError(
                "The values of this row are generated. Set the row to Typed to enter them."
            )
        parts = [part.strip() for part in str(value or "").split(",") if part.strip()]
        if not parts:
            raise InvalidValueError("An axis needs one or more values, separated by commas.")
        values = [parsed(part) for part in parts]
        if row.path not in MODEL_PATHS:
            # A part that is more than a number is read with its unit, in the one stored.
            unit = declared_unit(model, row.path)
            values = [
                _typed(row.path, part, context.look, unit)
                if isinstance(each, str) or (is_number(each) and not NUMBER.fullmatch(part))
                else each
                for part, each in zip(parts, values, strict=True)
            ]
            for each in values if unit is None else ():
                _axis_value(row.path, each, context.look)
        self._write_row(context, model, found, at, row.given(values))

    def _axis_form(self, context: Context, model: StudyModel, index: str, value: object) -> None:
        if value not in AXIS_FORMS:
            raise InvalidValueError("An axis is typed, linear, logarithmic or symmetric.")
        found = self._formed(model, "every")
        at = _place(found, index)
        row = found.rows[at]
        if value == row.form:
            return
        made = (
            row.given(row.values)
            if value == "typed"
            else row.made(recipe_of(value, row.values), axis_symbol(model, row.path))
        )
        self._write_row(context, model, found, at, made)

    def _recipe(
        self, context: Context, model: StudyModel, field: str, index: str, value: object
    ) -> None:
        found = self._formed(model, "every")
        at = _place(found, index)
        row = found.rows[at]
        key, label = RECIPE_KEYS[field]
        if row.generate is None or key not in type(row.generate).model_fields:
            raise InvalidValueError(f"{label} is no part of this row's steps.")
        if key == "zero":
            given: object = bool(value)
        else:
            unit = declared_unit(model, row.path)
            given = (
                _whole(value) if key == "count" else _number(row.path, value, context.look, unit)
            )
            if key == "count":
                check_points(_whole(value))
        recipe = row.generate.model_copy(update={key: given})
        self._write_row(context, model, found, at, row.made(recipe, axis_symbol(model, row.path)))

    def _origin(self, context: Context, model: StudyModel, index: str, value: object) -> None:
        found = self._formed(model, "every")
        at = _place(found, index)
        row = found.rows[at]
        said = [_boxed(each) for each in row.values]
        if value is not None and value not in said:
            raise InvalidValueError(f"The axis has no value {text_of(value)}.")
        origin = None if value is None else said.index(str(value))
        self._write_row(context, model, found, at, replace(row, origin=origin))

    def _range(
        self, context: Context, model: StudyModel, field: str, index: str, value: object
    ) -> None:
        found = self._formed(model, "sampled")
        at = _place(found, index)
        row = found.rows[at]
        key, _ = RANGE_KEYS[field]
        if key == "scale" and value not in SCALES:
            raise InvalidValueError("A range's scale is linear or logarithmic.")
        unit = declared_unit(model, row.path)
        given = value if key == "scale" else _number(row.path, value, context.look, unit)
        assert row.range is not None
        changed = row.range.model_copy(update={key: given})
        check_range(changed, row.path, axis_symbol(model, row.path))
        self._write_row(context, model, found, at, replace(row, range=changed))

    def _sample(self, context: Context, model: StudyModel, field: str, value: object) -> None:
        found = self._formed(model, "sampled")
        if field == SAMPLE_METHOD:
            if value not in METHODS:
                raise InvalidValueError("A sample is drawn as a Latin hypercube or by Sobol.")
            update: dict[str, object] = {"method": value}
        else:
            least = 1 if field == SAMPLE_COUNT else 0
            update = {field.removeprefix("sample-"): _whole(value, least)}
        self._write_rows(
            context, model, replace(found, sample=found.sample.model_copy(update=update))
        )

    def _import(self, context: Context, model: StudyModel, source: Path) -> None:
        project = model.project
        if self._formed(model).mode != "stepped":
            raise InvalidValueError(
                "Points from a CSV need a stepped list. Choose Stepped list first."
            )
        points, _ = points_from_csv(source)
        check_points(len(points))
        if not self._read.keeps_linked(model):
            copied = Axis(name=STEPS, assignments=cast("Any", [dict(point) for point in points]))
            self._write_axes(context, model, [copied])
            return
        naming = [path for path in points[0] if path in MODEL_PATHS]
        if naming:
            raise InvalidValueError(
                f"The column {naming[0]} chooses a model, which a linked CSV cannot do. Turn off "
                "Keep the file linked and choose the CSV again."
            )
        inputs = (project.root / INPUTS_FOLDER).resolve()
        if inputs in source.parents:
            named = f"../{INPUTS_FOLDER}/{source.relative_to(inputs).as_posix()}"
        else:
            named = str(project.inputs.add(source, link=True))
        self._write_rows(context, model, SweepRows("stepped", linked=LinkedCsv(named)))

    def _copy_points(self, context: Context, model: StudyModel) -> None:
        found = self._formed(model)
        if found.linked is None:
            raise InvalidValueError("The sweep has no linked CSV.")
        if found.linked.refusal is not None:
            raise InvalidValueError(found.linked.refusal)
        self._write_axes(context, model, [axis.imported() for axis in axes(model)])

    def _write_script(self, context: Context, model: StudyModel) -> None:
        planned = self._read.planned(model, whole=True)
        _, reason = self._read.script(model, planned, context.look)
        if reason is not None:
            raise InvalidValueError(reason)
        found = self._read.estimated(model, planned, cold=True)
        longest = None if found is None else found.longest_seconds
        with _said(model.project):
            first, *_ = write_script(
                model.project,
                model.name,
                self._read.held(model).scheduler,
                workers=self._read.at_once(),
                # A job has one thread, and no solve gains more from its threads than their count.
                longest_seconds=None if longest is None else longest * self._read._threads(),
            )
        named = first.relative_to(model.project.root).as_posix()
        self.opened.bench.queue.say(f"wrote the cluster script {named}")
        context.changed(TOPIC)
        context.changed("frame:log")
