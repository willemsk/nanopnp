"""The writes of Study's forms, and what the tab picks, opens and shows."""

from __future__ import annotations

import tempfile
from pathlib import Path
from typing import TYPE_CHECKING

from nanopnp.core.errors import InvalidValueError
from nanopnp.core.paths import without_root
from nanopnp.gui.web.builds import REFUSED
from nanopnp.gui.web.map import CHARGE_MAP
from nanopnp.gui.web.runs import queue_sweep
from nanopnp.gui.web.study import (
    MODEL_PATHS,
    Listed,
    StudyModel,
    first_tool,
    look_again,
    models,
    own_path,
    pair_charge_map,
    parsed,
    sets,
    text_of,
)
from nanopnp.gui.workbench.interface import Upload
from nanopnp.gui.workbench.suites.served import file_changed, project_of, refused
from nanopnp.gui.workbench.suites.study.acts import _StudyActs
from nanopnp.gui.workbench.suites.study.read import _Held, _StudyRead
from nanopnp.gui.workbench.suites.study.sweeps import _StudySweeps
from nanopnp.gui.workbench.suites.study.words import (
    CONTINUATION,
    DIFF_WITH,
    MORE,
    MORE_VALUE,
    NAME,
    NEW_NAME,
    NEW_UNIT,
    NEW_VALUE,
    NO_CASE,
    ON_SWEEP,
    OUTPUTS,
    PICKED,
    POINTS_FILE,
    TOPIC,
    WHOLE,
    _more_offered,
    _outputs_of,
    _tool,
    _typed,
)
from nanopnp.io.models import MODEL_KINDS
from nanopnp.io.project import INPUTS_FOLDER
from nanopnp.io.variables import known_unit
from nanopnp.pipeline.checks import options_at
from nanopnp.sweep.generate import points_from_csv

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.gui.web.screens import Tool
    from nanopnp.gui.workbench.interface import Context
    from nanopnp.gui.workbench.opened import Opened


class _StudyWrites:
    def __init__(
        self, opened: Opened, read: _StudyRead, acts: _StudyActs, sweeps: _StudySweeps
    ) -> None:
        self.opened = opened
        self._read = read
        self._acts = acts
        self._sweeps = sweeps

    def set(  # noqa: PLR0913 - a form's write names one of these
        self,
        context: Context,
        root: str,
        item: str,
        tool: str,
        field: str | None = None,
        value: object = None,
        reset: bool = False,
        action: str | None = None,
        file: object = None,
    ) -> object:
        """Set ``field``, reset it, or run ``action``, in ``tool``'s form of ``item``."""
        project = project_of(context, root)
        found = _tool(tool)
        model = self._read.model(context, item)
        with refused(project, context.look, field):
            if action is not None:
                return self._act(context, model, found, action)
            if field is None:
                raise InvalidValueError("A write of a form names a field or an action.")
            if file is not None:
                self._take(context, model, field, file)
            else:
                self._write(context, model, found, field, None if reset else value)
        return True

    def shown(
        self, context: Context, root: str, item: str, tool: str, entry: object = None
    ) -> object:
        """Take a tool shown: its sweep planned again, ``entry``'s run picked, the runs followed."""
        project_of(context, root)
        _tool(tool)
        model = self._read.model(context, item)
        look_again(model)
        if entry is not None:
            if not isinstance(entry, int) or isinstance(entry, bool):
                raise InvalidValueError(f"A queue's entry is a number, not {text_of(entry)}.")
            held = self._read.held(model)
            held.picked = f"entry:{entry}"
            held.opened |= {
                each.sweep
                for each in self.opened.bench.queue.entries
                if each.number == entry and each.sweep
            }
            context.changed(TOPIC)
        self._acts.follow(model)
        return True

    def pick(self, context: Context, root: str, study: str, key: str | None = None) -> object:
        """Pick a row of *Runs* by its ``key``; None picks the newest run."""
        project_of(context, root)
        model = self._read.model(context, study)
        if key is not None and not key.startswith(PICKED):
            raise InvalidValueError(f"Runs has no row {text_of(key)}.")
        self._read.held(model).picked = key
        context.changed(TOPIC)
        self._acts.follow(model)
        return key

    def fold(self, context: Context, root: str, study: str, key: str, open: bool) -> object:
        """Show the points of the sweep ``key`` under its row in *Runs*, or with ``open`` false not.

        A point picked stays picked while its sweep is shut.
        """
        project_of(context, root)
        model = self._read.model(context, study)
        kind, _, folder = str(key).partition(":")
        if kind != "sweep" or not folder:
            raise InvalidValueError(f"Runs has no sweep {text_of(key)}.")
        held = self._read.held(model)
        if open:
            held.opened.add(folder)
        else:
            held.opened.discard(folder)
        context.changed(TOPIC)
        return open

    def open(self, context: Context, root: str, study: str, pair: bool = False) -> object:
        """Answer the item and tool of a study's charge map, which stands over its two models.

        With ``pair``, its continuum model is paired with its molecular model first, as the
        map's question asked. A study that names no continuum model of the project shows its
        setup.
        """
        project = project_of(context, root)
        model = self._read.model(context, study)
        with refused(project, context.look):
            continuum = pair_charge_map(model, pair=pair)
        if continuum is None or continuum not in project.items("continuum"):
            return {"select": f"{NAME}/{model.name}", "tool": f"{NAME}:setup"}
        if pair:
            file_changed(context, TOPIC)
            context.changed("continuum:model")
        return {"select": f"continuum/{continuum}", "tool": CHARGE_MAP}

    def _act(self, context: Context, model: StudyModel, tool: Tool, action: str) -> object:
        verb, _, what = action.partition(":")
        project = model.project
        queue = self.opened.bench.queue
        if verb == "run":
            self._acts._run_study(context, model)
        elif verb == "sweep":
            # The whole check, waited for: no sweep is queued while its points are being checked.
            reason = self._read._sweep_held(
                model, self._read.planned(model, whole=True), context.look
            )
            if reason is not None:
                raise InvalidValueError(reason)
            try:
                queue_sweep(queue, project, model.name, threads=self._read._threads())
            except (*REFUSED, TypeError) as error:
                raise InvalidValueError(without_root(str(error), project.root)) from None
            self._acts._queued(context, model)
        elif verb == "cancel":
            picked = self._read.picked(model)
            if not isinstance(picked, Listed) or picked.entry is None or picked.entry.ended:
                raise InvalidValueError(
                    "The selected run has ended. Select a run that is still running."
                )
            # The queue's own entry: the row holds a copy.
            queue.drop(next(each for each in queue.entries if each.number == picked.entry.number))
            context.changed(TOPIC)
            context.changed("frame:queue")
        elif verb in ON_SWEEP:
            self._acts._act_on_sweep(context, model, verb, what)
        elif verb == "open" and what in MODEL_KINDS:
            named = models(model).get(what)
            if named is None:
                raise InvalidValueError(f"The study has no {what} model.")
            return {"select": f"{what}/{named}", "tool": first_tool(what)}
        elif verb == "ladder-on":
            project.studies.set_value(model.name, CONTINUATION, None)
            self._written(context, model)
        elif verb == "remove-variable" and what:
            project.studies.set_variable(model.name, what)
            self._written(context, model)
        elif verb == "add-variable":
            self._add_variable(context, model)
        elif not self._sweeps._act_on_rows(context, model, verb, what):
            raise InvalidValueError(f"Study's forms have no action {text_of(action)}.")
        return True

    def _written(self, context: Context, model: StudyModel) -> None:
        model.dismiss()
        file_changed(context, TOPIC)

    def _outputs(self, context: Context, model: StudyModel, value: object) -> None:
        words = options_at(OUTPUTS) or ()
        if not isinstance(value, list):
            raise InvalidValueError("A study's outputs are a list of outputs.")
        for word in value:
            if word not in words:
                raise InvalidValueError(f"A study has no output {text_of(word)}.")
        if _outputs_of(model) is None:
            raise InvalidValueError(f"{NO_CASE}. Correct it first.")
        model.project.studies.set_value(model.name, OUTPUTS, [w for w in words if w in value])
        self._written(context, model)

    def _add_variable(self, context: Context, model: StudyModel) -> None:
        held = self._read.held(model)
        name = held.boxes.get(NEW_NAME, "").strip()
        typed = held.boxes.get(NEW_VALUE, "").strip()
        unit = held.boxes.get(NEW_UNIT, "").strip() or "dimensionless"
        if not name or not typed:
            raise InvalidValueError("Enter the variable's name and its value first.")
        found = parsed(typed)
        number = found if isinstance(found, int | float) and not isinstance(found, bool) else None
        model.project.studies.set_variable(
            model.name,
            name,
            value=None if number is None else float(number),
            expression=typed if number is None else None,
            unit=unit,
        )
        for box in (NEW_NAME, NEW_VALUE, NEW_UNIT):
            held.boxes.pop(box, None)
        self._written(context, model)

    def _box(self, context: Context, held: _Held, field: str, value: object) -> None:
        text = "" if value is None else str(value).strip()
        if field == NEW_UNIT and text and not known_unit(text):
            raise InvalidValueError(
                f"The unit {text} is not known. Enter a unit such as nm, mV or angstrom, or leave "
                "it blank for a number without a unit."
            )
        held.boxes[field] = text
        context.changed(TOPIC)

    def _write(
        self, context: Context, model: StudyModel, tool: Tool, field: str, value: object
    ) -> None:
        held = self._read.held(model)
        if field == WHOLE:
            held.whole = bool(value)
            context.changed(TOPIC)
        elif field in (NEW_NAME, NEW_VALUE, NEW_UNIT):
            self._box(context, held, field, value)
        elif field == DIFF_WITH:
            if value is not None and value not in self._read.comparable(
                model, self._read.rows(model)
            ):
                raise InvalidValueError(f"Runs has no record of {text_of(value)}.")
            held.other = None if value is None else str(value)
            context.changed(TOPIC)
        elif field == MORE:
            if value is not None and value not in _more_offered(model, tool):
                raise InvalidValueError(f"A study cannot set {text_of(value)} here.")
            held.more = None if value is None else str(value)
            context.changed(TOPIC)
        elif field == MORE_VALUE:
            if held.more is None:
                raise InvalidValueError("Choose a value to set under More values first.")
            if value is None:
                return
            model.project.studies.set_value(
                model.name, held.more, _typed(held.more, value, context.look)
            )
            held.more = None
            self._written(context, model)
        elif field == OUTPUTS and value is not None:
            self._outputs(context, model, value)
        elif self._sweeps._write_sweep(context, model, field, value):
            return
        elif "." in field or field == own_path(model, field):
            self._value(context, model, field, value)
        else:
            raise InvalidValueError(f"Study's forms have no field {text_of(field)}.")

    def _value(self, context: Context, model: StudyModel, path: str, value: object) -> None:
        if path.split(".", 1)[0] in ("variables", "schema", "name"):
            raise InvalidValueError(f"{path} is not a value Study's forms set.")
        if value is None:
            if path in MODEL_PATHS or not sets(model.body(), path):
                return
            model.project.studies.set_value(model.name, path, None)
        else:
            model.project.studies.set_value(
                model.name,
                path,
                str(value) if path in MODEL_PATHS else _typed(path, value, context.look),
            )
        self._written(context, model)

    def _take(self, context: Context, model: StudyModel, field: str, file: object) -> None:
        if field != POINTS_FILE:
            raise InvalidValueError("Study's forms take a file only as a CSV of points.")
        if not isinstance(file, Upload):
            raise InvalidValueError(
                "A file from this computer is sent as a part of the write, not as a value."
            )
        with tempfile.TemporaryDirectory(prefix="nanopnp-upload-") as folder:
            sent = file.save(Path(folder) / file.name)
            if not self._read.keeps_linked(model):
                self._sweeps._import(context, model, sent.resolve())
                return
            # The user's computer may be another one, so what is linked is the project's copy.
            points_from_csv(sent)
            stood = (model.project.root / INPUTS_FOLDER / file.name).exists()
            copy = model.project.inputs.add(sent)
            try:
                self._sweeps._import(context, model, copy.resolve())
            except REFUSED:
                # Left there, it would refuse the corrected file its name.
                if not stood:
                    copy.unlink(missing_ok=True)
                raise
