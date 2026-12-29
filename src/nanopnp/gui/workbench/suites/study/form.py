"""One tool's form of one study: the sections that the host draws."""

from __future__ import annotations

from typing import TYPE_CHECKING, cast

from nanopnp.core.errors import NanopnpError
from nanopnp.core.paths import without_root
from nanopnp.gui.web.blocked import blocked_by, study_blocked
from nanopnp.gui.web.builds import REFUSED
from nanopnp.gui.web.fields import label_of, output_label, plain
from nanopnp.gui.web.physics import field_tex
from nanopnp.gui.web.plane import ROLE_TITLES
from nanopnp.gui.web.study import (
    KIND_TITLES,
    STAGE_WORDS,
    Listed,
    ListedSweep,
    StudyModel,
    axis_paths,
    default_of,
    listed,
    listed_runs,
    model_outside,
    models,
    path_symbol,
    physics_rows,
    reached,
    record_of,
    scaled,
    sets,
    text_of,
    value_mark,
    written_values,
)
from nanopnp.gui.web.tree import named_models
from nanopnp.gui.workbench.forms import (
    Action,
    Choice,
    FormField,
    FormNote,
    FormSection,
    FormTable,
    TableRow,
)
from nanopnp.gui.workbench.outdated import STALE_WORD, stale_words
from nanopnp.gui.workbench.suites.served import to_blocked, to_box, to_expose, to_field, to_run
from nanopnp.gui.workbench.suites.study.read import _StudyRead
from nanopnp.gui.workbench.suites.study.sweep_form import _SweepForm
from nanopnp.gui.workbench.suites.study.words import (
    COLUMN_ROWS,
    CONTINUATION,
    DIFF_WITH,
    MORE,
    MORE_VALUE,
    NAME,
    NEW_NAME,
    NEW_UNIT,
    NEW_VALUE,
    NO_CASE,
    NO_RUN,
    NO_SECOND,
    NO_SWEEP,
    OUTPUTS,
    WHOLE,
    _convergence,
    _field,
    _more_offered,
    _moving,
    _outputs_of,
    _plain_value,
    _points,
    _scalar,
    _show_result,
    _sweep_actions,
    _to_axis,
    _value_line,
    _written_line,
    run_state,
    study_label,
)
from nanopnp.io.case_paths import UnknownCasePathError, value_at
from nanopnp.io.models import MODEL_KINDS
from nanopnp.io.project import SWEEPS_FOLDER
from nanopnp.io.variables import unit_symbol
from nanopnp.physics.registry import case_model, role_conditions
from nanopnp.physics.terms import CONDITIONS
from nanopnp.pipeline.checks import options_at
from nanopnp.sweep.collect import DATASET_FILENAME

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.api.project.runs import Staleness
    from nanopnp.gui.web.queue import Entry
    from nanopnp.gui.web.screens import Tool
    from nanopnp.gui.workbench.interface import Context


# One tool's form of one study, read once: the sections the host draws.
class _Form:
    def __init__(self, side: _StudyRead, context: Context, model: StudyModel, tool: Tool) -> None:
        self.side = side
        self.context = context
        self.model = model
        self.tool = tool
        self.held = side.held(model)
        self.problem = model.problem()
        self.case = model.case()
        self.blocked = study_blocked(model, context.look)
        # Read once, so that every part of the form says the same of the sweep.
        self.found = side.planned(model) if tool.id == "sweep" else None
        self.sweeps = self.found is not None and (
            self.found.checking or side._sweep_held(model, self.found, context.look) is None
        )
        self._sweeping = _SweepForm(self)

    def sections(self) -> list[FormSection]:
        made = getattr(self, f"_{self.tool.id}")()
        # A sweep whose axis replaces the refused value runs all the same, and until its points are
        # checked it is not known to be blocked.
        if self.blocked is None or (self.tool.id == "sweep" and self.sweeps):
            return cast("list[FormSection]", made)
        note = FormNote(
            id="problem",
            tone="error",
            title="Study blocked",
            lines=[self.blocked.reason],
            actions=to_field(self.blocked),
            verdict=True,
        )
        return [FormSection(notes=[note]), *made]

    def _run_action(self) -> Action:
        held = None if self.blocked is None else self.blocked.first
        return Action(id="run", label="Run study", primary=True, held=held)

    # -- Overview --------------------------------------------------------------------------
    def _overview(self) -> list[FormSection]:
        named = models(self.model)
        outside = {kind: model_outside(self.model, kind) for kind in MODEL_KINDS}
        rows = [
            TableRow(
                id=kind,
                label=f"{KIND_TITLES[kind]} model",
                lines=[named.get(kind) or outside[kind] or "none"],
                actions=[
                    Action(
                        id=f"open:{kind}",
                        label="Open",
                        held=None
                        if kind in named
                        else "The model's file is outside this project."
                        if outside[kind]
                        else f"The study names no {kind} model.",
                    )
                ],
            )
            for kind in MODEL_KINDS
        ]
        found = physics_rows(self.model)
        physics = [
            TableRow(
                id=path,
                label=label,
                lines=[f"{_plain_value(self.context.look, path, value)}, set by {owner}"],
            )
            for path, label, value, owner in found or ()
        ]
        return [
            FormSection(
                title="Models",
                tables=[FormTable(id="models", title="Models", rows=rows)],
            ),
            FormSection(
                title="Physics",
                tables=[
                    FormTable(
                        id="physics",
                        title="Physics",
                        columns=["Value", "Set to"],
                        rows=physics,
                        empty=f"{NO_CASE}, so its physics is not shown.",
                        next=None if physics else to_blocked(self.model, self.context.look),
                    )
                ],
            ),
            FormSection(
                title="Sweep",
                notes=[
                    FormNote(
                        id="sweep",
                        tone="info",
                        lines=(swept := self._sweeping._sweep_lines()),
                        actions=[_to_axis(self.model.name)] if swept == [NO_SWEEP] else [],
                    )
                ],
            ),
            FormSection(title="Runs", notes=[self._runs_note()]),
            FormSection(title="Boundary conditions", tables=[self._roles()]),
            FormSection(
                title="Case",
                fields=[
                    FormField(
                        id=WHOLE,
                        label="Show the whole case",
                        kind="toggle",
                        value=self.held.whole,
                        help="Adds each default to the values the files set.",
                    )
                ],
                actions=[self._run_action()],
            ),
        ]

    def _runs_note(self) -> FormNote:
        # The rows first: a run that ends in between is counted, and never missing from the count
        # while the newest is said to be solved.
        rows = listed_runs(self.model, self.side.opened.bench.queue)
        records = self.model.records()
        solved = [each for each in records if "qoi" in reached(each)]
        counted = f"{len(records)} run{'' if len(records) == 1 else 's'} recorded"
        stale = self.side.stale(self.model, rows[:1])
        state, newest = run_state(rows[0] if rows else None, stale)
        said = f"solved, {newest}" if state == "stale" else newest
        lines = [f"{counted}, {len(solved) or 'none'} solved. The newest: {said}."]
        lines += [f"{stale_words(each, self.context.look)}." for each in stale.values()]
        return FormNote(
            id="runs",
            tone="warning" if stale else "info",
            lines=lines,
            actions=[] if rows else [to_run(self.model.project, self.model.name)],
        )

    def _roles(self) -> FormTable:
        resolved = self.model.resolved()
        empty = f"{NO_CASE}, so no condition is shown."
        roles: dict[str, dict[str, str]] = {}
        if resolved is not None:
            try:
                roles = role_conditions(case_model(resolved), resolved.ground)
            except (NanopnpError, KeyError, ValueError) as error:
                empty = f"The conditions cannot be read: {plain(str(error), self.context.look)}"
        rows = []
        for name, texts in roles.items():
            title = ROLE_TITLES.get(name, name.capitalize())
            if resolved is not None and name == resolved.ground:
                title = f"{title}, grounded"
            # A condition written alike for each ion shows once.
            lines = dict.fromkeys(
                f"${latex or field_tex(each)}$ {words}"
                for each, text in texts.items()
                for latex, words in [CONDITIONS.get(text, ("", text))]
            )
            rows.append(TableRow(id=name, label=title, lines=list(lines)))
        return FormTable(
            id="roles",
            title="Boundary conditions",
            columns=["Boundary", "Conditions"],
            rows=rows,
            empty=empty,
            next=None if rows else to_blocked(self.model, self.context.look),
        )

    # -- Study setup -----------------------------------------------------------------------
    def _setup(self) -> list[FormSection]:
        return [
            FormSection(title="Models", tables=[self._model_rows()]),
            FormSection(title="Outputs", fields=[self._outputs()]),
            FormSection(
                title="Continuation", notes=self._ladder_notes(), fields=[self._continuation()]
            ),
            FormSection(title="Values", tables=[self._values()]),
            FormSection(title="More values", fields=self._more()),
            FormSection(title="Variables", tables=[self._variables()]),
            FormSection(
                title="New variable",
                fields=self._new_variable(),
                actions=[
                    Action(
                        id="add-variable",
                        label="Add variable",
                        held=None
                        if self.held.boxes.get(NEW_NAME) and self.held.boxes.get(NEW_VALUE)
                        else "Type a name and a value first.",
                    )
                ],
            ),
        ]

    def _model_rows(self) -> FormTable:
        named = models(self.model)
        outside = {kind: model_outside(self.model, kind) for kind in MODEL_KINDS}
        return FormTable(
            id="models",
            title="Models",
            rows=[
                TableRow(
                    id=f"models.{kind}",
                    label=f"{KIND_TITLES[kind]} model",
                    lines=[
                        named.get(kind)
                        # What the study names, not a model of the project that shares its name.
                        or (f"{outside[kind]}, outside this project" if outside[kind] else "none")
                    ],
                    actions=[
                        Action(
                            id=f"change:{kind}",
                            label="Change\N{HORIZONTAL ELLIPSIS}",
                            command="library:choose",
                            args={"study": self.model.name, "kind": str(kind)},
                        )
                    ],
                )
                for kind in MODEL_KINDS
            ],
        )

    def _ladder_notes(self) -> list[FormNote]:
        """Return the note that continuation is off where the study's physics model admits it."""
        try:
            off = self.model.project.studies.ladder_off(self.model.name)
        except REFUSED:
            off = False
        if not off:
            return []
        return [
            FormNote(
                id="ladder-off",
                tone="warning",
                lines=["Continuation is off for this study."],
                actions=[Action(id="ladder-on", label="Turn the ladder on")],
            )
        ]

    def _outputs(self) -> FormField:
        chosen = _outputs_of(self.model)
        words = options_at(OUTPUTS) or ()
        return FormField(
            id=OUTPUTS,
            label="Outputs of a run",
            kind="multi",
            # A word the study's file misnames has no box, so the page never sends it back.
            value=[word for word in chosen or () if word in words],
            choices=[Choice(value=word, label=output_label(word)) for word in words],
            columns=2 if len(words) > COLUMN_ROWS else 1,
            held=None if chosen is not None else f"{NO_CASE}, so its outputs are not shown.",
        )

    def _continuation(self) -> FormField:
        path = CONTINUATION
        value = self._value_of(path)
        if self.case is None:
            written = {each.path: each.study for each in written_values(self.model)}
            value = written.get(path)
        box = FormField(
            id=path,
            label=label_of(path),
            kind="choice",
            value=None if value is None else str(value),
            choices=[Choice(value=word, label=word) for word in options_at(path) or ()],
            default=_scalar(default_of(path)),
            changed="value" if sets(self.model.body(), path) else None,
            resets=sets(self.model.body(), path),
            help="Continuation reaches the bias rung by rung.",
            terms=["continuation"],
        )
        return box if self.case is not None else self._unformed(box)

    def _value_of(self, path: str) -> object:
        if self.case is None:
            return None
        try:
            return value_at(self.case, path)
        except UnknownCasePathError:
            return None

    def _values(self) -> FormTable:
        formed = self.case is not None
        found = listed(self.model) if formed else written_values(self.model)
        shown = [value for value in found if value.path not in self.tool.fields]
        rows = []
        for value in shown:
            label = study_label(value.path)
            box = _field(
                value.path,
                label,
                value.value,
                unit=path_symbol(value.path),
                default=value.model,
                changed=value_mark(value),
                resets=not formed or value.study is not None,
            )
            rows.append(
                TableRow(
                    id=value.path,
                    label=label,
                    lines=[
                        _value_line(self.context.look, value)
                        if formed
                        else _written_line(self.context.look, value)
                    ],
                    fields=[box if formed else self._unformed(box)],
                )
            )
        said = (
            "The study sets no value. Its models' values show once it forms a case."
            if self.problem is not None
            else "No model exposes a value, and the study sets none."
        )
        return FormTable(
            id="values",
            title="Values",
            columns=["Value", "Set to"],
            rows=rows,
            empty=said,
            next=None if rows else self._to_values(),
        )

    # The button where no value is listed: to what refuses the study, else to a model's choice of
    # the values it exposes.
    def _to_values(self) -> Action:
        if self.problem is None:
            for named in named_models(self.model.project, self.model.name).values():
                if named.item is not None:
                    return to_expose(*named.item.split("/", 1))
        return to_blocked(self.model, self.context.look)

    # A value of a study that forms no case: the refused one is free to change and says why; no
    # other can be written before it is.
    def _unformed(self, box: FormField) -> FormField:
        if self.blocked is None:
            return box
        if self.blocked.path == box.id:
            return box.model_copy(update={"refusal": self.blocked.reason, "tone": "blocks"})
        return box.model_copy(update={"held": self.blocked.first})

    def _more(self) -> list[FormField]:
        offered_paths = _more_offered(self.model, self.tool)
        chosen = self.held.more if self.held.more in offered_paths else None
        fields = [
            FormField(
                id=MORE,
                label="More values",
                kind="choice",
                value=chosen,
                choices=[Choice(value=path, label=label) for path, label in offered_paths.items()],
                help="The value becomes a row of Values.",
                held=None if self.case is not None else f"{NO_CASE}. Correct it first.",
            )
        ]
        if chosen is not None:
            fields.append(
                _field(
                    MORE_VALUE,
                    offered_paths[chosen],
                    self._value_of(chosen),
                    path=chosen,
                    default=_scalar(default_of(chosen)),
                )
            )
        return fields

    def _variables(self) -> FormTable:
        defined = self.model.body().get("variables")
        rows = []
        for name, entry in (defined if isinstance(defined, dict) else {}).items():
            held = entry if isinstance(entry, dict) else {}
            symbol = unit_symbol(str(held.get("unit", "dimensionless")))
            look = self.context.look
            unit = look.unit(symbol)[0]
            said = held.get("expression", scaled(look, symbol, held.get("value")))
            rows.append(
                TableRow(
                    id=f"variables.{name}",
                    label=str(name),
                    lines=[f"{text_of(said)} {unit}".strip()],
                    actions=[
                        Action(
                            id=f"remove-variable:{name}",
                            label="Remove variable",
                            icon="remove",
                        )
                    ],
                )
            )
        return FormTable(
            id="variables",
            title="Variables",
            columns=["Variable", "Value"],
            rows=rows,
            empty="The study defines no variable.",
            next=None
            if rows
            else to_box(f"{NAME}/{self.model.name}", NEW_NAME, f"{NAME}:setup", "Name a variable"),
        )

    def _new_variable(self) -> list[FormField]:
        boxes = self.held.boxes
        return [
            FormField(
                id=NEW_NAME,
                label="Name",
                kind="text",
                value=boxes.get(NEW_NAME) or None,
                help="A variable a value or a sweep can use.",
                terms=["variable"],
            ),
            FormField(
                id=NEW_VALUE,
                label="Value or expression",
                kind="text",
                value=boxes.get(NEW_VALUE) or None,
                help="A number, or an expression of other variables.",
            ),
            FormField(
                id=NEW_UNIT,
                label="Unit",
                kind="text",
                value=boxes.get(NEW_UNIT) or None,
                hint="Empty is a number without a unit.",
            ),
        ]

    # -- Sweep -----------------------------------------------------------------------------

    def _sweep(self) -> list[FormSection]:
        return self._sweeping._sweep()

    # -- Runs ------------------------------------------------------------------------------
    def _runs(self) -> list[FormSection]:
        row = self.side.picked(self.model)
        if isinstance(row, ListedSweep):
            return [self._picked_sweep(row)]
        lines: list[str] = []
        # What moves at each Newton step, which the pane does not read aloud.
        moving: list[str] = []
        links: list[Action] = []
        old: dict[str, Staleness] = {}
        title = "No run"
        if row is None:
            lines.append(NO_RUN)
        elif row.record is None:
            title = row.name
            lines.append(f"State: {run_state(row)[1]}.")
            if row.entry is not None:
                said, links = self._ended_without(row, row.entry)
                lines += said
                moving += _moving(row.entry)
            elif row.member is not None and row.member.error is not None:
                lines.append(
                    without_root(
                        plain(row.member.error, self.context.look), self.model.project.root
                    )
                )
        else:
            directory = row.record
            title = row.name
            stages = reached(directory)
            old = self.side.stale(self.model, [row])
            # The pane says a note's title and its first line: a run's name and its state.
            state = f"{run_state(row)[1]}{f', {STALE_WORD}' if old else ''}"
            lines.append(f"State: {state}.")
            lines += [f"{stale_words(each, self.context.look)}." for each in old.values()]
            lines.append(f"Identifier: {row.identifier}.")
            if stages:
                moving.append(f"Reached: {STAGE_WORDS.get(stages[-1], stages[-1])}.")
            record = record_of(directory)
            if record is not None and record.threads is not None and "solve" in stages:
                moving.append(f"Threads: {record.threads}.")
            found, said_none = _convergence(self.model, row)
            moving.append(found.headline if found is not None else said_none)
        actions = [self._run_action()]
        if row is not None and row.entry is not None and not row.entry.ended:
            actions.append(Action(id="cancel", label="Cancel run"))
        shown = _show_result(self.model, row)
        if shown is not None:
            actions.append(shown)
        notes = [
            FormNote(
                id="picked",
                tone="warning" if old else "info",
                title=title,
                lines=lines,
                actions=links,
            )
        ]
        if moving:
            notes.append(FormNote(id="progress", tone="info", lines=moving, quiet=True))
        fields, diff = self._diff(row)
        return [
            FormSection(title="Picked run", notes=notes, fields=fields, actions=[*actions, diff])
        ]

    # The second run of *Differences*, and what brings that view forward.
    def _diff(self, row: Listed | None) -> tuple[list[FormField], Action]:
        side, model = self.side, self.model
        names = side.comparable(model, side.rows(model))
        chosen = side.other(model, names)
        held: str | None = None
        if row is None or row.key not in names:
            held = "The picked run has no record."
        elif len(names) == 1:
            held = NO_SECOND
        box = FormField(
            id=DIFF_WITH,
            label="Diff with",
            kind="choice",
            value=chosen,
            choices=[
                Choice(value=key, label=name)
                for key, (name, _) in names.items()
                if row is None or key != row.key
            ],
            search=True,
            resets=chosen is not None,
            help="A second run or sweep point to compare the picked one with.",
            held=held,
        )
        action = Action(
            id="diff",
            label="Diff two runs",
            command=f"{NAME}:show-differences",
            args={"study": model.name},
            held=held or (None if chosen is not None else "Choose a run under Diff with."),
        )
        return [box], action

    # What is said of an entry that holds no record, and the link to what refused it.
    def _ended_without(self, row: Listed, entry: Entry) -> tuple[list[str], list[Action]]:
        refusal = None if entry.run is None else entry.run.refusal
        if entry.word == "blocked" and refusal is not None:
            cause = blocked_by(self.model, refusal, self.context.look)
            return [cause.reason], to_field(cause)
        if not entry.ended:
            return [], []
        if entry.status == "failed":
            return ["The run wrote no record. The log says why."], []
        if row.point:
            return ["The point's record is not in the sweep's folder."], []
        return ["The run's record is not among the study's runs."], []

    def _picked_sweep(self, sweep: ListedSweep) -> FormSection:
        folder = self.model.project.root / SWEEPS_FOLDER / sweep.folder
        if sweep.refusal is not None:
            lines = [plain(sweep.refusal, self.context.look)]
            actions = []
        else:
            lines = [f"{_points(len(sweep.points))}: {sweep.counts}."]
            collected = (folder / DATASET_FILENAME).is_file()
            lines.append(f"Dataset: {'collected' if collected else 'not collected yet'}.")
            actions = _sweep_actions(sweep)
        lines.append(f"Folder: {SWEEPS_FOLDER}/{sweep.folder}.")
        title = sweep.named(axis_paths(self.model))
        return FormSection(
            title="Picked sweep",
            notes=[
                FormNote(id="picked", tone="info", title=title, lines=[]),
                FormNote(id="progress", tone="info", lines=lines, quiet=True),
            ],
            actions=[self._run_action(), *actions],
        )
