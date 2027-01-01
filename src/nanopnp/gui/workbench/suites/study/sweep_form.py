"""The sweep as Study's forms say it: its axes, its sample, its points, its plan and script."""

from __future__ import annotations

from collections.abc import Sequence
from typing import TYPE_CHECKING

from nanopnp.core.errors import listed as listed_words
from nanopnp.core.stages import STAGE_WORDS
from nanopnp.gui.web.fields import keeps_unit, plain
from nanopnp.gui.web.numbers import typeset
from nanopnp.gui.web.runs import SCHEDULERS
from nanopnp.gui.web.settings import SETTINGS
from nanopnp.gui.web.study import (
    AXIS_FORMS,
    METHODS,
    SWEEP_MODES,
    AxisRow,
    Planned,
    SweepMode,
    SweepRows,
    axes,
    axis_names,
    axis_paths,
    axis_symbol,
    is_number,
    read_sweep,
    text_at,
    unit_at,
    value_at_box,
)
from nanopnp.gui.workbench.forms import (
    Action,
    Choice,
    FormField,
    FormNote,
    FormSection,
    FormTable,
    TableRow,
)
from nanopnp.gui.workbench.suites.study.words import (
    ADD_AXIS,
    AXES_COLUMNS,
    AXIS_FORM,
    AXIS_ORIGIN,
    LINKED_ROWS,
    MODE,
    MODE_HELP,
    NO_RANGE,
    NO_SWEEP,
    NOT_CHECKED,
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
    TIME_UNKNOWN,
    UNITED,
    UNLOADED,
    _boxed,
    _current,
    _linked_line,
    _linked_row,
    _points,
    _to_axis,
    _values,
    _values_field,
)
from nanopnp.io.project import INPUTS_FOLDER
from nanopnp.sweep.document import Axis
from nanopnp.sweep.estimate import words as estimate_words

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.gui.workbench.suites.study.form import _Form


TO_AT_ONCE = Action(
    id="to-at-once",
    label="Go to Parallel solves",
    command="app:settings",
    args={"search": SETTINGS["solves_at_once"].title},
)
"""The link from a sweep's plan to the setting that says how many of its points solve at once."""


# What *Overview* says of the sweep, and Sweep's own sections, of one form.
class _SweepForm:
    def __init__(self, form: _Form) -> None:
        self.side = form.side
        self.context = form.context
        self.model = form.model
        self.held = form.held
        self.found = form.found

    def _sweep_lines(self) -> list[str]:
        read = read_sweep(self.model)
        found = read.axes
        if not found and read.refusal is not None:
            return [plain(read.refusal, self.context.look)]
        if not found:
            return [NO_SWEEP]
        names = axis_paths(self.model)
        return [
            f"{names.get(str(axis.path), axis.name)}: {self._listed_at(axis, axis.values)}"
            if axis.values is not None
            else f"{names.get(str(axis.path), axis.name)}: "
            f"{AXIS_FORMS[axis.generate.kind].lower()} steps, "
            f"{self._listed_at(axis, _values(axis))}"
            if axis.generate is not None
            else f"{METHODS[axis.sample.method]} sample: {_points(axis.sample.count)}"
            if axis.sample is not None
            else _linked_line(axis)
            if axis.csv is not None
            else f"{axis.name}: {len(axis.points())} steps"
            for axis in found
        ]

    # An axis's values with their unit, as "0.05, 0.15 M".
    def _listed_at(self, axis: Axis | AxisRow, values: object) -> str:
        look, path = self.context.look, str(axis.path)
        symbol = axis_symbol(self.model, path)
        return f"{text_at(look, path, values, symbol)} {unit_at(look, path, symbol)}".strip()

    def _sweep(self) -> list[FormSection]:
        model = self.model
        found = self.side._rows(model)
        read = read_sweep(model)
        # Why the rows cannot be edited: the file writes another form, or does not load at all.
        closed = None if found is not None else OTHER_FORM if read.axes else UNLOADED
        linked = None if found is None else found.linked
        mode = self.held.mode if found is None else found.mode
        names = axis_paths(model)
        plan = self.found
        assert plan is not None, "Sweep's form reads its plan as it opens"
        warned = plan.forecast.warnings() if plan.forecast is not None else ()
        notes = []
        rows: list[TableRow] = []
        if closed == OTHER_FORM:
            notes.append(FormNote(id="form", tone="warning", lines=[OTHER_FORM]))
        if linked is not None:
            rows.append(_linked_row(linked, names, self.context.look))
        if found is not None:
            labels = axis_names(found.rows, axes(model))
            for index, row in enumerate(found.rows):
                mine = [line for line in warned if f"axis '{labels[index]}'" in line]
                rows.append(self._axis_row(mode, index, row, names.get(row.path, row.path), mine))
        # A CSV that does not read says so in its row.
        if plan.refusal is not None and (linked is None or linked.refusal is None):
            notes.append(
                FormNote(
                    id="refused",
                    tone="error",
                    title="Sweep refused",
                    lines=[plain(plan.refusal, self.context.look)],
                )
            )
        taken = {row.path for row in (() if found is None else found.rows)}
        lines = self._plan_lines(plan, () if mode == "every" else warned)
        planned = FormNote(
            id="plan",
            tone="info",
            lines=lines,
            terms=["wave"],
            actions=[TO_AT_ONCE] if plan.points else [],
        )
        said, terms = MODE_HELP[mode]
        return [
            FormSection(
                title="Sweep",
                notes=notes,
                fields=[
                    FormField(
                        id=MODE,
                        label="Sweep type",
                        kind="choice",
                        value=mode,
                        choices=[
                            Choice(value=key, label=title) for key, title in SWEEP_MODES.items()
                        ],
                        help=said,
                        terms=terms,
                        held=closed,
                    )
                ],
                tables=[
                    FormTable(
                        id="axes",
                        title="Axes",
                        columns=AXES_COLUMNS[mode] if linked is None else ["CSV"],
                        rows=rows,
                        empty="No axis yet." if closed is None else closed,
                        next=None if rows or closed else _to_axis(self.model.name),
                    )
                ],
            ),
            *([] if found is None or mode != "sampled" else [self._sample(found)]),
            *([] if found is None or mode != "stepped" else [self._points(found)]),
            FormSection(
                title="New axis",
                fields=[
                    FormField(
                        id=ADD_AXIS,
                        label="Add axis",
                        kind="choice",
                        value=None,
                        choices=[
                            Choice(value=path, label=label)
                            for path, label in names.items()
                            if path not in taken
                            and (mode != "sampled" or is_number(_current(model, path)))
                        ],
                        help=(
                            "A new axis starts around the study's value. Set its limits in its row."
                        )
                        if mode == "sampled"
                        else "A new axis starts at the study's value. Add more values in its row.",
                        held=closed if linked is None else LINKED_ROWS,
                    )
                ],
            ),
            FormSection(
                title="Plan",
                notes=[planned],
                actions=[
                    Action(
                        id="sweep",
                        label="Run sweep",
                        primary=True,
                        held=self.side._sweep_held(model, plan, self.context.look),
                    )
                ],
            ),
            self._script(plan),
        ]

    # The sweep's cluster script: what it is for, and the files that stand in the sweep's folder.
    def _script(self, found: Planned) -> FormSection:
        files, reason = self.side.script(self.model, found, self.context.look)
        notes = []
        if files and all(path.is_file() for path in files):
            if len(files) == 1:
                named, held, them = "script", "It contains", "it"
            else:
                named, held, them = "scripts", "They contain", "them"
            folder = files[0].parent.relative_to(self.model.project.root).as_posix()
            notes.append(
                FormNote(
                    id="script",
                    tone="ok",
                    title=f"{named.capitalize()} written",
                    lines=[
                        f"In {folder}: {listed_words(path.name for path in files)}.",
                        f"Check the {named}, then run “bash {files[0].name}” in that folder. "
                        f"{held} this computer's paths. To run {them} on another computer, press "
                        "Write cluster script there.",
                    ],
                )
            )
        return FormSection(
            title="Cluster script",
            notes=notes,
            fields=[
                FormField(
                    id=SCHEDULER,
                    label="Script type",
                    kind="choice",
                    value=self.held.scheduler,
                    choices=[Choice(value=key, label=title) for key, title in SCHEDULERS.items()],
                    help="Runs every point of the sweep from the command line, wave by wave. Runs "
                    "lists the points.",
                )
            ],
            actions=[Action(id="write-script", label="Write cluster script", held=reason)],
        )

    # One axis of the table of axes: its box in a stepped list, its form with its boxes and its
    # origin where rows are crossed, its scale and its ends in a sample.
    def _axis_row(
        self, mode: SweepMode, index: int, row: AxisRow, label: str, warned: Sequence[str]
    ) -> TableRow:
        lines = list(warned) if mode == "every" else []
        if mode == "sampled":
            fields = self._range_fields(index, row)
        elif mode == "stepped":
            symbol = axis_symbol(self.model, row.path)
            fields = [_values_field(index, row, f"Values of {label}", symbol)]
        else:
            fields = [
                FormField(
                    id=f"{AXIS_FORM}{index}",
                    label=f"Steps of {label}",
                    kind="choice",
                    value=row.form,
                    choices=[Choice(value=key, label=title) for key, title in AXIS_FORMS.items()],
                ),
                *self._steps_fields(index, row),
            ]
            if row.generate is not None:
                lines.insert(0, f"Values: {self._listed_at(row, row.values)}")
        return TableRow(
            id=f"axis-{index}",
            label=label,
            lines=lines,
            fields=fields,
            actions=[Action(id=f"remove-axis:{index}", label="Remove axis", icon="remove")],
        )

    def _steps_fields(self, index: int, row: AxisRow) -> list[FormField]:
        symbol = axis_symbol(self.model, row.path)
        if row.generate is None:
            made = [_values_field(index, row, "Values", symbol)]
        else:
            held = row.generate.model_dump()
            made = [
                FormField(
                    id=f"{name}{index}",
                    label="Count each side"
                    if row.form == "symmetric" and key == "count"
                    else label,
                    kind="toggle" if key == "zero" else "number",
                    value=held[key],
                    unit=symbol or None if key in UNITED else None,
                    keeps_unit=keeps_unit(row.path),
                )
                for name, (key, label) in RECIPE_KEYS.items()
                if key in held
            ]
        said = [_boxed(value) for value in row.values]
        shown = [value_at_box(self.context.look, row.path, value, symbol) for value in row.values]
        named = {each: typeset(_boxed(value)) for each, value in zip(said, shown, strict=True)}
        origin = FormField(
            id=f"{AXIS_ORIGIN}{index}",
            label="Origin",
            kind="choice",
            value=said[row.root()],
            choices=[Choice(value=each, label=label) for each, label in named.items()],
            changed=None if row.origin is None else "value",
            resets=row.origin is not None,
        )
        return [*made, origin]

    def _range_fields(self, index: int, row: AxisRow) -> list[FormField]:
        assert row.range is not None
        symbol = axis_symbol(self.model, row.path)
        return [
            FormField(
                id=f"{name}{index}",
                label=label,
                kind="choice" if key == "scale" else "number",
                value=getattr(row.range, key),
                unit=symbol or None if key in UNITED else None,
                keeps_unit=keeps_unit(row.path),
                choices=[Choice(value=word, label=title) for word, title in SCALES.items()]
                if key == "scale"
                else None,
            )
            for name, (key, label) in RANGE_KEYS.items()
        ]

    def _sample(self, found: SweepRows) -> FormSection:
        held = None if found.rows else NO_RANGE
        return FormSection(
            title="Sample",
            fields=[
                FormField(
                    id=SAMPLE_METHOD,
                    label="Method",
                    kind="choice",
                    value=found.sample.method,
                    choices=[Choice(value=key, label=title) for key, title in METHODS.items()],
                    held=held,
                ),
                FormField(
                    id=SAMPLE_COUNT,
                    label="Points",
                    kind="number",
                    value=found.sample.count,
                    held=held,
                ),
                FormField(
                    id=SAMPLE_SEED,
                    label="Seed",
                    kind="number",
                    value=found.sample.seed,
                    help="The same seed gives the same points again.",
                    terms=["seed"],
                    held=held,
                ),
            ],
            actions=[Action(id="new-seed", label="New seed", held=held)],
        )

    # Where a stepped list takes its points from a CSV, linked or copied in.
    def _points(self, found: SweepRows) -> FormSection:
        linked = found.linked
        copy = Action(
            id="copy-points",
            label="Copy into the sweep",
            held=None
            if linked is None or linked.refusal is None
            else "The CSV cannot be read, so it has no points to copy.",
        )
        return FormSection(
            title="Points from a CSV",
            fields=[
                FormField(
                    id=POINTS_LINKED,
                    label="Keep the file linked",
                    kind="toggle",
                    value=self.side.keeps_linked(self.model),
                    help="On: the file is read each time the sweep is planned. Off: its rows are "
                    "copied into the sweep.",
                ),
                FormField(
                    id=POINTS_FILE,
                    label="Import points\N{HORIZONTAL ELLIPSIS}",
                    kind="file",
                    value=None,
                    accepts=[".csv"],
                    folder=str(self.model.project.root / INPUTS_FOLDER),
                    help="The first row names what each column sets, such as "
                    "boundary_conditions.bias_V. Each later row is one point.",
                    hint="The points replace the axes above." if found.rows or linked else None,
                ),
            ],
            actions=[] if linked is None else [copy],
            folds=True,
            # Open where a CSV is linked, whose copying in stands here.
            folded=linked is None,
        )

    def _plan_lines(self, found: Planned, warned: Sequence[str]) -> list[str]:
        points = found.points
        if not points:
            # A sweep that does not plan says where its reason stands, one with no axis NO_SWEEP.
            held = self.side._sweep_held(self.model, found, self.context.look)
            return [NO_SWEEP if found.refusal is None else held or NO_SWEEP]
        waves = len({point.wave for point in points})
        lines = [f"Waves: {waves}, over {len(points)} point{'' if len(points) == 1 else 's'}."]
        if found.checking:
            lines.append(NOT_CHECKED)
        if found.forecasting:
            lines.append(TIME_UNKNOWN)
        if found.forecast is not None:
            builds = ", ".join(
                f"{STAGE_WORDS.get(stage, stage)} \N{MULTIPLICATION SIGN}{count}"
                for stage, count in found.forecast.builds.items()
                if count
            )
            lines.append(f"Stages to build: {builds or 'none'}.")
        lines.append(f"Parallel solves: {self.side.at_once()}.")
        taken = self.side.estimated(self.model, found)
        if taken is not None:
            lines.append(estimate_words(taken, at="parallel solves", of="this study"))
        said = () if found.plan is None else found.plan.warnings
        return [*lines, *(plain(line, self.context.look) for line in said), *warned]
