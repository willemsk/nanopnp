"""The frame's reads: the project, its problems and changes, the queue, the log and the settings."""

from __future__ import annotations

import threading
import time
from collections.abc import Callable
from pathlib import Path
from typing import TYPE_CHECKING, cast

from nanopnp.api.project import Project
from nanopnp.core.errors import InvalidValueError
from nanopnp.core.paths import recent_projects
from nanopnp.core.plugins import workbench_plugins
from nanopnp.core.public import __version__
from nanopnp.gui.web import settings, theme
from nanopnp.gui.web.blocked import setup_tool
from nanopnp.gui.web.changes import listed_changes, unit_of
from nanopnp.gui.web.fields import label_of
from nanopnp.gui.web.glossary import GLOSSARY, slug
from nanopnp.gui.web.numbers import size_text, typeset
from nanopnp.gui.web.route import route
from nanopnp.gui.web.study import text_of
from nanopnp.gui.web.tree import MarksView, TreeView, marks, project_tree
from nanopnp.gui.workbench.frame.views import (
    ChangedItem,
    ChangeView,
    ColourView,
    EntryView,
    Folders,
    ItemView,
    LineView,
    LogLines,
    ProblemView,
    ProjectView,
    QueueView,
    SettingView,
    StoreView,
    Term,
    ThemeView,
    _listed_kinds,
    _problems,
    _progress,
    _result_of,
    _setting_held,
    _stamps,
    _steps,
    _target,
)
from nanopnp.gui.workbench.interface import Context
from nanopnp.gui.workbench.opened import Opened
from nanopnp.io.defaults import Change
from nanopnp.io.project import PROJECT_FILENAME

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.gui.workbench.frame.side import FrameSide


# How long a kept answer of problems or changes serves, in seconds: long enough for the frame's
# reads after one write, short enough that a file the stamps do not cover (a structure under
# `inputs/`, a linked file, a run folder) changed with no event is read again soon by itself.
_KEPT_S = 3.0

# The clock a kept answer's age is measured by.
_clock = time.monotonic


class _FrameShown:
    def __init__(self, opened: Opened, side: FrameSide) -> None:
        self.opened = opened
        self._side = side

    def _once(self, what: str, work: Callable[[], object]) -> object:
        # Kept until an event is sent, a file of the project changes or ``_KEPT_S`` passes: the
        # frame's reads after one write ask for the same problems and changes three times.
        project = self.opened.bench.project
        if self._side.events is None or project is None:
            return work()
        key = (self._side.events.published, project.root, id(self.opened.bench), _stamps(project))
        now = _clock()
        with self._side._kept_lock:
            working = self._side._working.setdefault(what, threading.Lock())
        # A start asks for one answer several times at once: the first works it out for them all.
        with working:
            with self._side._kept_lock:
                kept = self._side._kept.get(what)
            if kept is not None and kept[0] == key and now - kept[1] < _KEPT_S:
                return kept[2]
            found = work()
            with self._side._kept_lock:
                self._side._kept[what] = (key, now, found)
        return found

    def _problems(self) -> tuple[ProblemView, ...]:
        return cast(
            "tuple[ProblemView, ...]", self._once("problems", lambda: _problems(self.opened))
        )

    def _refused(self) -> frozenset[str]:
        return frozenset(p.item for p in self._problems() if p.item is not None)

    def _listed(self, current: Project) -> list[tuple[str, tuple[Change, ...] | None]]:
        return cast(
            "list[tuple[str, tuple[Change, ...] | None]]",
            self._once("changes", lambda: listed_changes(current, self._refused())),
        )

    def project(self, context: Context) -> object:
        """Return the project open: its items by kind, the current item and the recent projects."""
        current = context.project
        refused = self._refused() if current is not None else frozenset()
        changed = (
            frozenset(item for item, found in self._listed(current) if found)
            if current is not None
            else frozenset()
        )
        items: dict[str, list[ItemView]] = {
            kind: [
                ItemView(
                    name=name,
                    changed=f"{kind}/{name}" in changed,
                    refused=f"{kind}/{name}" in refused,
                )
                for name in (current.items(kind) if current is not None else ())
            ]
            for kind in _listed_kinds()
        }
        made = None if current is None else self.opened.made.get(current.root)
        return ProjectView(
            name=None if current is None else current.name,
            root=None if current is None else str(current.root),
            version=__version__,
            items=items,
            current=None if current is None else current.window.current,
            recent=[str(folder) for folder in recent_projects()],
            made=made,
        ).model_dump(mode="json", exclude={"made"} if made is None else None)

    def tree(self, context: Context) -> object:
        """Return the project by study: its models, runs and sweep, and the unused count."""
        current = context.project
        refused = self._refused() if current is not None else frozenset()
        found = self._once("tree", lambda: project_tree(current, refused))
        return cast("TreeView", found).model_dump(mode="json")

    def marks(self, context: Context) -> object:
        """Return what the run records say of each model and study: what is stale, and a current."""
        look = context.look
        found = self._once(f"marks {look}", lambda: marks(context.project, look))
        return cast("MarksView", found).model_dump(mode="json")

    def route(self, context: Context, study: str = "") -> object:
        """Return the guided route over ``study``, else over the project's first: its steps."""
        current = context.project
        if current is None:
            raise InvalidValueError("No project is open. Open or create one first.")
        held = self.opened
        found = route(current, held.bench.queue, study, context.look, cleaned=held.cleaned)
        return found.model_dump(mode="json")

    def problems(self, context: Context) -> object:
        """Return the project's problems, and the refusal of the walk it opened with."""
        return [problem.model_dump(mode="json") for problem in self._problems()]

    def changes(self, context: Context) -> object:
        """Return each item's changed values, shown with their units as the settings say."""
        current = context.project
        if current is None:
            return []
        listed: list[ChangedItem] = []
        for item, found in self._listed(current):
            if found is None:
                listed.append(ChangedItem(item=item, changes=None))
                continue
            rows = []
            for change in found:
                unit = unit_of(change.path)
                was = change.model if change.kind == "override" else change.default
                rows.append(
                    ChangeView(
                        path=change.path,
                        kind=change.kind,
                        owner=change.owner,
                        value=context.look.words(change.value, unit, exact=True),
                        default=context.look.words(was, unit, exact=True),
                        label=label_of(change.path),
                        target=_target(
                            current, item, change.path, override=change.kind == "override"
                        ),
                        tool=setup_tool(current, item, change.path),
                    )
                )
            listed.append(ChangedItem(item=item, changes=rows))
        return [each.model_dump(mode="json") for each in listed]

    def queue(self, context: Context) -> object:
        """Return the queue's entries and its status line.

        A study's run is labelled by its place among the study's runs, as Study's *Runs* names it.
        """
        held = self.opened.bench.queue
        project = self.opened.bench.project
        # Read once, for every word of an entry's line and the status line to agree.
        found = held.snapshot()
        places = {} if project is None else self._side.places(project, held)
        entries = [
            EntryView(
                number=entry.number,
                label=f"{entry.study} run {places[entry.number]}"
                if entry.number in places
                else entry.label,
                status=entry.status,
                cause=entry.cause,
                suite=entry.suite,
                study=entry.study,
                progress=_progress(entry),
                time=entry.said,
                item=entry.item,
                result=_result_of(entry, self.opened.bench.project),
                tool=entry.tool,
                steps=_steps(entry),
                again=entry.status == "failed" and entry.again is not None,
                job=entry.job is not None,
            )
            for entry in found
            if not entry.cleared
        ]
        return QueueView(entries=entries, status=held.status_line(found)).model_dump(mode="json")

    def log(self, context: Context, after: str = "0") -> object:
        """Return the log's lines from the ``after``-th on."""
        if not after.isdecimal():
            raise InvalidValueError(
                f"The log's lines are read after a line's number, not {text_of(after)}."
            )
        start = int(after)
        held = self.opened.bench.queue
        lines = held.lines
        jobs = {entry.number for entry in list(held.entries) if entry.job is not None}
        shown_lines = [
            LineView(
                number=number,
                time=line.time,
                entry=line.entry,
                text=typeset(line.text),
                job=line.entry in jobs,
            )
            for number, line in enumerate(lines[start:], start=start)
        ]
        return LogLines(lines=shown_lines, next=len(lines)).model_dump(mode="json")

    def listed_settings(self, context: Context) -> object:
        """Return every declared setting with its value and whose value it is."""
        held = self.opened.reload_settings()
        own = {name: f"{name} (yours)" for name in theme.user_themes()}
        return [
            SettingView(
                id=each.id,
                section=each.section,
                section_title=settings.SECTIONS[each.section],
                title=each.title,
                description=each.description,
                scope=each.scope,
                applies=each.applies,
                default=each.default,
                value=held.value(each.id),
                source=held.source(each.id),
                choices=None
                if each.choices is None
                else {**each.choices, **own}
                if each.id == "theme"
                else dict(each.choices),
                terms=list(each.terms),
                keywords=list(each.keywords),
                unit=each.unit,
                hint=each.hint,
                held=_setting_held(each.id, held),
            ).model_dump(mode="json")
            for each in settings.SETTINGS.values()
        ]

    def chosen_theme(self, context: Context) -> object:
        """Return the theme chosen, or None where the system's is followed or the theme is gone."""
        held = self.opened.reload_settings()
        # A theme that sets an accent of its own leaves the rest of its colours to violet.
        accent = "violet" if _setting_held("accent", held) else held.accent
        chosen = None if held.theme == "system" else theme.load(held.theme, accent)
        if chosen is None:
            return None
        shipped = theme.shipped(accent)
        editable = chosen.name not in shipped
        colours = {**shipped[chosen.base].colours, **chosen.colours}
        return ThemeView(
            name=chosen.name,
            base=chosen.base,
            accent=accent,
            editable=editable,
            css=theme.css(chosen) if editable else "",
            colours=[
                ColourView(token=token, title=theme.COLOUR_TITLES.get(token, token), value=value)
                for token, value in colours.items()
            ],
        ).model_dump(mode="json")

    def store(self, context: Context) -> object:
        """Return the project's store's size and the part it keeps, or None with no project."""
        current = context.project
        if current is None:
            return None
        usage = current.storage.usage(self.opened.bench.held)
        gone = current.runs.deleted()
        return StoreView(
            entries=usage.entries,
            total_bytes=usage.total_bytes,
            kept_bytes=usage.kept_bytes,
            total=size_text(usage.total_bytes),
            kept=size_text(usage.kept_bytes),
            unused=size_text(usage.total_bytes - usage.kept_bytes),
            deleted=len(gone),
            deleted_runs=len(current.runs.removable()),
            deleted_size=size_text(current.storage.deleted_bytes(self.opened.bench.held)),
        ).model_dump(mode="json")

    def saved_workspace(self, context: Context) -> object:
        """Return the project's saved workspace, or None with no project."""
        current = context.project
        return None if current is None else current.window.workspace.model_dump(mode="json")

    def glossary(self, context: Context) -> object:
        """Return the terms of the glossary: the workbench's, then each plugin's."""
        own = [
            Term(
                id=term.id, name=term.name, meaning=term.meaning, page=term.page or None
            ).model_dump()
            for term in GLOSSARY
        ]
        added = [
            Term(id=f"{plugin.name}:{slug(term.name)}", name=term.name, meaning=term.meaning)
            for plugin in workbench_plugins()
            for term in plugin.terms
        ]
        return [*own, *(term.model_dump() for term in added)]

    def folders(self, context: Context, path: str = "") -> object:
        """Return a folder's folders and files; the home folder's where ``path`` is empty."""
        folder = Path(path).expanduser() if path else Path.home()
        if not folder.is_dir():
            raise InvalidValueError(f"{folder} is not a folder.")
        folder = folder.resolve()
        try:
            children = sorted(folder.iterdir(), key=lambda each: each.name.lower())
        except OSError as error:
            raise InvalidValueError(f"{folder} cannot be listed: {error.strerror}.") from None
        visible = [each for each in children if not each.name.startswith(".")]
        return Folders(
            path=str(folder),
            parent=None if folder.parent == folder else str(folder.parent),
            folders=[each.name for each in visible if each.is_dir()],
            files=[each.name for each in visible if each.is_file()],
            project=(folder / PROJECT_FILENAME).is_file(),
        ).model_dump(mode="json")

    def history(self, context: Context) -> object:
        """Return the project's next steps to undo and redo, each by its label, or null."""
        found = self.opened.history()
        undo = None if found is None else found.next_undo()
        redo = None if found is None else found.next_redo()
        return {
            "undo": None if undo is None else undo.label,
            "redo": None if redo is None else redo.label,
        }
