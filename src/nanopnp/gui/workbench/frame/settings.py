"""The writes of the settings, the themes, the layout and the queue, and undo and redo."""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from pydantic import JsonValue, ValidationError

from nanopnp.core.errors import InvalidValueError, UnknownNameError
from nanopnp.gui.web import settings, theme
from nanopnp.gui.web.blocked import SETUP_TOOL, study_blocked
from nanopnp.gui.web.changes import unit_of
from nanopnp.gui.web.study import StudyModel, text_of
from nanopnp.gui.workbench.frame.views import (
    NUMBERS,
    _entry,
    _numeric,
    _project,
    _queue_of,
    _setting_held,
    look,
)
from nanopnp.gui.workbench.history import Step, value_changed
from nanopnp.gui.workbench.interface import Context
from nanopnp.gui.workbench.opened import Opened
from nanopnp.io.case import said
from nanopnp.io.project import Workspace, split_item, split_reference
from nanopnp.io.variables import typed_number

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.gui.workbench.frame.side import FrameSide


class _FrameSettings:
    def __init__(self, opened: Opened, side: FrameSide) -> None:
        self.opened = opened
        self._side = side

    def setting(
        self,
        context: Context,
        id: str,
        value: JsonValue,
        scope: str = "user",
        root: str | None = None,
    ) -> object:
        """Set a setting in the user's file or the project's; ``None`` takes the value back.

        A number setting's value may come as the text its box holds, read as a plain number; an
        empty text takes the value back.
        """
        declared = settings.SETTINGS.get(id)
        if declared is None:
            raise UnknownNameError(f"No setting {id} is declared.")
        reason = _setting_held(id, self.opened.reload_settings())
        if reason is not None:
            raise InvalidValueError(reason)
        if isinstance(value, str) and _numeric(declared.default):
            number = typed_number(value)
            value = (
                None
                if number is None
                else int(number)
                if number.denominator == 1
                else float(number)
            )
        if scope == "project":
            current = _project(context, root)
            if not declared.per_project:
                raise InvalidValueError(f"{declared.title} is the user's, not a project's.")
            try:
                checked = None if value is None else declared.validate(value)
            except ValidationError as error:
                raise InvalidValueError(said(error.errors()[0])) from None
            current.window.save_setting(id, checked)
        elif scope == "user":
            held = settings.load()
            try:
                changed = held.without_user(id) if value is None else held.with_user(id, value)
            except ValidationError as error:
                raise InvalidValueError(said(error.errors()[0])) from None
            settings.save(changed)
        else:
            raise InvalidValueError(f"A setting's scope is user or project, not {text_of(scope)}.")
        self.opened.reload_settings()
        context.changed("frame:settings")
        context.changed("frame:changes")
        if declared.section == "numbers":
            # A refusal's number is written as these settings say, as every form's and view's is.
            context.changed("frame:problems")
            context.changed(NUMBERS)
        return self.opened.settings.value(id)

    def duplicate_theme(self, context: Context, name: str) -> object:
        """Save a copy of a theme as the user's own and choose it; answer the copy's name."""
        source = theme.load(name, self.opened.reload_settings().accent)
        if source is None:
            raise InvalidValueError(f"No theme is named {name}.")
        copy = theme.duplicate(source)
        settings.save(settings.load().with_user("theme", copy.name))
        self.opened.reload_settings()
        context.changed("frame:settings")
        return copy.name

    def theme_colour(self, context: Context, name: str, token: str, value: str) -> object:
        """Set one colour of a user's theme; a shipped theme or one that is gone is refused."""
        own = None if name in theme.shipped() else theme.user_themes().get(name)
        if own is None:
            raise InvalidValueError(
                f"{name} is not a theme of your own. Duplicate a theme to change its colours."
            )
        own.colours[token] = value
        theme.save(own)
        context.changed("frame:settings")
        return value

    def save_workspace(
        self, context: Context, workspace: JsonValue, root: str | None = None
    ) -> object:
        """Save the project's workspace; with no project, save nothing and answer False."""
        if context.project is None:
            return False
        current = _project(context, root)
        try:
            saved = Workspace.model_validate(workspace)
        except ValidationError as error:
            first = error.errors()[0]
            where = ".".join(str(part) for part in first["loc"])
            raise InvalidValueError(f"The workspace's {where}: {said(first)}") from None
        current.window.save_workspace(saved)
        return True

    def reset(self, context: Context, item: str, path: str, root: str | None = None) -> object:
        """Take one value of an item back to its default."""
        current = _project(context, root)
        kind, name = split_reference(item)
        current.reset(kind, name, path)
        self.opened.bench.queue.say(f"reset {path} of {item}")
        for topic in ("frame:project", "frame:changes", "frame:problems", "frame:log"):
            context.changed(topic)
        return None

    def drop(self, context: Context, entry: int, root: str | None = None) -> object:
        """Drop a waiting entry of the queue, or ask a running one to stop."""
        _queue_of(context, root)
        self.opened.bench.queue.drop(_entry(self.opened, int(entry)))
        context.changed("frame:queue")
        return None

    def clear_finished(self, context: Context, root: str | None = None) -> object:
        """Hide every ended entry from the queue's list."""
        _queue_of(context, root)
        self.opened.bench.queue.clear_finished()
        context.changed("frame:queue")
        return None

    def cancel_all(self, context: Context, root: str | None = None) -> object:
        """Drop every waiting entry of the queue, and ask every running one to stop."""
        _queue_of(context, root)
        self.opened.bench.queue.stop()
        context.changed("frame:queue")
        context.changed("frame:log")
        return None

    def retry(self, context: Context, entry: int, root: str | None = None) -> object:
        """Queue a failed entry's work again, as a new entry, from the files as they are."""
        _queue_of(context, root)
        found = _entry(self.opened, int(entry))
        project = self.opened.bench.project
        if found.counted and project is not None and found.study in project.items("study"):
            # Queued again while its study is still refused, the run would end as it did.
            model = StudyModel(project, found.study, self.opened.bench.queue)
            blocked = study_blocked(model, context.look)
            if blocked is not None:
                raise InvalidValueError(f"{blocked.reason} {blocked.first}")
        self.opened.bench.queue.retry(found)
        context.changed("frame:queue")
        context.changed("frame:log")
        return None

    def undo(self, context: Context, root: str | None = None) -> object:
        """Set the project's last edit back; answer its label, item and field."""
        return self._stepped(context, root, back=True)

    def redo(self, context: Context, root: str | None = None) -> object:
        """Set the project's last edit undone forward again; answer its label, item and field."""
        return self._stepped(context, root, back=False)

    def _stepped(self, context: Context, root: str | None, *, back: bool) -> object:
        current = _project(context, root)
        found = self.opened.history()
        step: Step | None = None
        if found is not None:
            step = (found.undo if back else found.redo)(self.opened, context)
        if step is None:
            raise InvalidValueError(f"There is no edit to {'undo' if back else 'redo'}.")
        item = step.item
        if item is not None:
            kind, name = split_item(item)
            if name not in current.items(kind):
                item = None
        return {
            "label": step.label,
            "item": item,
            "path": step.path if item else None,
            # A study's value stands in its setup, set by the study or shown there by its model.
            "tool": SETUP_TOOL if item and step.path and item.startswith("study/") else None,
            "values": self._values_of(step, back=back),
        }

    def _values_of(self, step: Step, *, back: bool) -> list[str] | None:
        # What a step of one value set back or forward went from and to, each as the settings show
        # a number; None for a step of more.
        found = value_changed(step)
        if found is None:
            return None
        path, before, after = found
        own = look(self.opened)
        unit = unit_of(path)
        if unit is None:
            unit = "nm" if path.endswith("_nm") else ""

        def words(value: object, places: int) -> str:
            if isinstance(value, bool):
                return "on" if value else "off"
            if isinstance(value, str):
                return f"“{value}”"
            return replace(own, figures=places).words(value, unit, exact=True)

        # Two values that round to one text take the figures that tell them apart.
        texts = next(
            (
                texts
                for places in range(own.figures, 17)
                if (texts := (words(before, places), words(after, places)))[0] != texts[1]
            ),
            None,
        )
        if texts is None:
            return None
        return [texts[1], texts[0]] if back else list(texts)

    def quit_workbench(self, context: Context) -> object:
        """Stop the workbench, and its solves with it, as ``nanopnp gui --stop`` does."""
        self._side.stop()
        return None
