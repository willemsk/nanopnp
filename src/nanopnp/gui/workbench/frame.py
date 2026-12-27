"""The frame's Python side: the plugin ``frame``, whose reads and writes the host's frame calls."""

from __future__ import annotations

import os
import tempfile
import threading
import time
from collections.abc import Callable, Hashable
from dataclasses import replace
from pathlib import Path
from typing import Literal, cast

import yaml
from pydantic import BaseModel, JsonValue, ValidationError

from nanopnp.api.case import Case
from nanopnp.api.project import Problem, Project
from nanopnp.core.documents import load_yaml
from nanopnp.core.errors import InvalidValueError, UnknownNameError, listed
from nanopnp.core.paths import (
    LIBRARY_SETTING,
    LIBRARY_VARIABLE,
    library_root,
    recent_projects,
    structure_file,
)
from nanopnp.core.plugins import (
    WORKBENCH_PLUGINS,
    Handler,
    WorkbenchPlugin,
    plugin_kinds,
    workbench_plugins,
)
from nanopnp.core.public import __version__
from nanopnp.gui.web import settings, theme
from nanopnp.gui.web.blocked import SETUP_TOOL, setup_tool, study_blocked
from nanopnp.gui.web.builds import refusals
from nanopnp.gui.web.changes import listed_changes, unit_of
from nanopnp.gui.web.fields import label_of, plain
from nanopnp.gui.web.glossary import GLOSSARY, slug
from nanopnp.gui.web.library import free_name, ladder_line, steps_without_ladder
from nanopnp.gui.web.misread import misread_at
from nanopnp.gui.web.numbers import Style, Units, size_text, typeset
from nanopnp.gui.web.queue import Entry
from nanopnp.gui.web.route import route
from nanopnp.gui.web.study import QueuePlaces, StudyModel, named_model, text_of
from nanopnp.gui.web.tree import MarksView, TreeView, marks, named_models, project_tree
from nanopnp.gui.workbench.events import Events
from nanopnp.gui.workbench.follow import TOPICS_OF
from nanopnp.gui.workbench.held import (
    disown_runs,
    forget_project,
    forget_retry,
    making,
    move_model,
    refuse_busy,
)
from nanopnp.gui.workbench.history import TOPIC as HISTORY
from nanopnp.gui.workbench.history import Step, value_changed
from nanopnp.gui.workbench.interface import Context, Look, Upload
from nanopnp.gui.workbench.opened import Opened
from nanopnp.gui.workbench.suites import OWN
from nanopnp.gui.workbench.suites.molecular import FETCH_OFF, FETCH_SETTING
from nanopnp.gui.workbench.suites.served import ANOTHER_PROJECT, FILE_TOPICS, refused
from nanopnp.io.case import said
from nanopnp.io.defaults import Change
from nanopnp.io.models import MODEL_KINDS, ModelKind, owner_of
from nanopnp.io.project import (
    PROJECT_FILENAME,
    ItemKind,
    Workspace,
    is_own_kind,
    is_plugin_kind,
    split_item,
    split_reference,
)
from nanopnp.io.store import StoreError
from nanopnp.io.variables import typed_number
from nanopnp.structure.fetch import fetch_structure

__all__ = [
    "NAME",
    "NUMBERS",
    "RESERVED",
    "TOPICS",
    "UNRECORDED",
    "ChangedItem",
    "ColourView",
    "Folders",
    "FrameSide",
    "LogLines",
    "ProjectView",
    "QueueView",
    "SettingView",
    "Steps",
    "StoreView",
    "ThemeView",
    "look",
    "register",
]

NAME = "frame"
"""The plugin the host's frame reads and writes through."""

RESERVED: frozenset[str] = frozenset({"frame", "app", "workspace"})
"""The names the workbench keeps for itself: the frame's plugin and the host's command owners."""

NUMBERS = "frame:numbers"
"""The topic a setting of how numbers are shown names: every form and view reads again on it."""

TOPICS = (
    "frame:project",
    "frame:queue",
    "frame:log",
    "frame:problems",
    "frame:changes",
    "frame:settings",
    NUMBERS,
    "frame:store",
    HISTORY,
)
"""The topics the frame's writes and the queue's pump name."""

_PROJECT_TOPICS = (
    "frame:project",
    "frame:problems",
    "frame:changes",
    "frame:settings",
    "frame:store",
    HISTORY,
)

UNRECORDED: frozenset[tuple[str, str]] = frozenset(
    {
        (NAME, "export"),
        (NAME, "quit"),
        (NAME, "store-clean"),
        (NAME, "clear-deleted"),
        (NAME, "workspace"),
        (NAME, "setting"),
        (NAME, "open-item"),
        ("analysis", "notebook"),
        ("console", "run"),
        ("console", "interrupt"),
        ("console", "restart"),
    }
)
"""The writes the history does not record, by plugin and name: an export writes outside the
project, Quit stops the workbench, a clean-up removes stored results a run rebuilds or the runs of
deleted studies, which nothing brings back, the layout, a setting and the item open are no edits, so
that the project's files are not read for them, a notebook written is the user's own file, which no
undo takes back once Marimo has it, and the console's code runs in a process of its own, whose
changes the follower finds as another program's."""

EXAMPLE_PORE = "clya-2wcd.pdb.gz"
"""The shipped structure of *Use the example pore*: one ring of the deposited ClyA pore."""

LIBRARY_HELD = f"The environment variable {LIBRARY_VARIABLE} names the folder in use."
"""Why the setting of the library's folder cannot be changed while the variable is set."""

NEW_STUDY_TOOL = "study:overview"
"""The tool a study just made is shown at."""

LIBRARY_KINDS: tuple[ItemKind, ...] = ("molecular", "continuum", "physics", "study")
"""The library's kinds of item the project tree lists, in its order; a comparison is a result."""


class ItemView(BaseModel):
    """One item of the project tree: whether a value of it is changed, and whether it is refused."""

    name: str
    changed: bool
    refused: bool


class ProjectView(BaseModel):
    """The project open, its items by kind, the current item and the recent projects.

    Parameters
    ----------
    made
        The mark of a project that this server made, by which a page that shows an earlier one of
        the same folder reads that it is another; None, and not sent, where it only opened it.
    """

    name: str | None
    root: str | None
    version: str
    items: dict[str, list[ItemView]]
    current: str | None
    recent: list[str]
    made: str | None = None


class ProblemView(BaseModel):
    """One problem: the item, the case path, what is wrong and the suite whose tool fixes it.

    Parameters
    ----------
    label
        The path's field as the forms label it; None where the problem names no path.
    target
        The item whose form holds the path: for a study's problem on a model's path, that
        model, unless the study sets the value itself; the item itself otherwise.
    tool
        The tool whose form holds the path, where the path alone does not say so.
    """

    item: str | None
    path: str | None
    message: str
    suite: str | None
    label: str | None = None
    target: str | None = None
    tool: str | None = None


class ChangeView(BaseModel):
    """One value away from its default, or a study's override, shown with its unit.

    Parameters
    ----------
    label
        The path's field as the forms label it.
    target
        The item whose form holds the value: for a study's value its model sets, that model.
    tool
        The tool whose form holds it, where the path alone does not say so.
    """

    path: str
    kind: Literal["value", "override"]
    owner: str
    value: str
    default: str
    label: str
    target: str
    tool: str | None = None


class ChangedItem(BaseModel):
    """An item's changed values; ``changes`` is None where the item does not load."""

    item: str
    changes: list[ChangeView] | None


class Steps(BaseModel):
    """How far a running entry is: the rung it is at, of how many."""

    done: int
    of: int


class EntryView(BaseModel):
    """One entry of the queue.

    Parameters
    ----------
    cause
        Why a failed entry ended: ``refused`` by a check, a ``fault``, or ``dropped``.
    time
        When the log last said something of it, in seconds since the epoch.
    item
        The project item it builds or runs, ``<kind>/<name>``; empty where it names none.
    result
        A study's finished run's folder, relative to the project's, which *Result* shows in
        Analysis; empty where it has none, as a build has none.
    tool
        The tool the entry's line opens under its item, ``<plugin>:<noun>``; empty where the line
        selects the item alone.
    steps
        A running run's rung, of its rungs, or a plugin's job's steps; None where it reports
        none, as a build does.
    again
        Whether *Retry* can queue the failed entry's work again.
    job
        Whether it is a plugin's job, whose label the frame shows as the plugin wrote it.
    """

    number: int
    label: str
    status: str
    cause: str | None
    suite: str
    study: str
    progress: str
    time: float | None
    item: str
    result: str
    tool: str
    steps: Steps | None = None
    again: bool = False
    job: bool = False


class QueueView(BaseModel):
    """The queue's entries, and the one line the frame always shows."""

    entries: list[EntryView]
    status: str


class LineView(BaseModel):
    """One line of the log; ``job`` where its entry is a plugin's job, its label the plugin's."""

    number: int
    time: float
    entry: int | None
    text: str
    job: bool = False


class LogLines(BaseModel):
    """The log's lines after the one a page last read, and the number to ask after next."""

    lines: list[LineView]
    next: int


class SettingView(BaseModel):
    """One declared setting: where it is listed, its value and whose value that is.

    ``held`` says why the page cannot change it now, None where it can.
    """

    id: str
    section: str
    section_title: str
    title: str
    description: str
    scope: str
    applies: str
    default: JsonValue
    value: JsonValue
    source: str
    choices: dict[str, str] | None
    terms: list[str]
    keywords: list[str]
    unit: str | None = None
    held: str | None = None


class ColourView(BaseModel):
    """One colour of a theme: its token, its title in the settings and its value, ``#rrggbb``."""

    token: str
    title: str
    value: str


class ThemeView(BaseModel):
    """The theme chosen: its base, whether it is the user's to edit, the user's rule and colours.

    ``css`` is the rule that sets a user's theme's colours on the root, empty for a shipped theme.
    """

    name: str
    base: Literal["light", "dark"]
    editable: bool
    css: str
    colours: list[ColourView]


class StoreView(BaseModel):
    """The project's store: its results, its size and the part the project and the window keep.

    Each size is in bytes and as the reader reads it; ``unused`` is what removing the unused
    results frees. ``deleted`` counts the deleted studies whose runs are kept, ``deleted_runs``
    the runs that removing them takes, and ``deleted_size`` is what that frees.
    """

    entries: int
    total_bytes: int
    kept_bytes: int
    total: str
    kept: str
    unused: str
    deleted: int
    deleted_runs: int
    deleted_size: str


class Term(BaseModel):
    """One term of the glossary: its id, which a marker names, its name and its meaning."""

    id: str
    name: str
    meaning: str


class Folders(BaseModel):
    """A folder's folders, for the dialogs that open, create, import and export."""

    path: str
    parent: str | None
    folders: list[str]
    files: list[str]
    project: bool


# Why a setting cannot be changed from the page now, or None.
def _setting_held(id: str) -> str | None:
    named = id == LIBRARY_SETTING and os.environ.get(LIBRARY_VARIABLE)
    return LIBRARY_HELD if named else None


def _numeric(value: object) -> bool:
    return isinstance(value, int | float) and not isinstance(value, bool)


def _project(context: Context, root: str | None) -> Project:
    current = context.project
    if current is None:
        raise InvalidValueError("No project is open. Open or create one first.")
    # A write that names no project cannot be told from a stale tab's, so it is refused too.
    if root != str(current.root):
        raise InvalidValueError(ANOTHER_PROJECT)
    return current


def _queue_of(context: Context, root: str | None) -> None:
    # The queue is there with no project open too, so a write of it that names none is taken.
    if root is not None:
        _project(context, root)


# The item whose form holds a path of an item: for a study's own value of a model's path, the
# model the study names; an override is the study's own.
def _target(project: Project, item: str, path: str | None, *, override: bool = False) -> str:
    kind, _, name = item.partition("/")
    owner = None if path is None else owner_of(path)
    model_kind = next((each for each in MODEL_KINDS if each == owner), None)
    if kind != "study" or override or model_kind is None:
        return item
    model = named_model(StudyModel(project, name), model_kind)
    return item if model is None else f"{model_kind}/{model}"


def _problems(opened: Opened) -> tuple[ProblemView, ...]:
    bench, shown = opened.bench, look(opened)
    found: list[ProblemView] = []
    if bench.project is not None:
        project = bench.project
        every: tuple[Problem, ...] = (*project.problems(), *refusals(project))
        for p in every:
            tool = None if p.item is None else setup_tool(project, p.item, p.path)
            own = tool is not None
            found.append(
                ProblemView(
                    item=p.item,
                    path=p.path,
                    message=_message(project, p, shown, own=own),
                    suite=p.suite,
                    label=None if p.path is None else label_of(p.path),
                    target=None
                    if p.item is None
                    else _target(project, p.item, p.path, override=own),
                    tool=tool,
                )
            )
        # The refusal of the opening walk may be a build's too: compared by the library's words,
        # since the workbench may say it in its own.
        if any(p.message == bench.refusal for p in every):
            return tuple(found)
    if bench.refusal is not None:
        found.append(
            ProblemView(item=None, path=None, message=plain(bench.refusal, shown), suite=None)
        )
    return tuple(found)


def _message(project: Project, problem: Problem, look: Look, *, own: bool) -> str:
    # A value of another type than its field's says what the field takes; else the library's words,
    # as for a study's ``own`` value, which may be an expression.
    if problem.item is not None and problem.path is not None and not own:
        held = _target(project, problem.item, problem.path) or problem.item
        kind, name = split_item(held)
        if is_own_kind(kind) and kind in MODEL_KINDS and name in project.items(kind):
            wrong = misread_at(project.path(kind, name), project.root, (problem.path,))
            if wrong is not None:
                return wrong.said(look)
    return plain(problem.message, look, () if problem.path is None else (problem.path,))


def _refused(opened: Opened) -> frozenset[str]:
    return frozenset(p.item for p in _problems(opened) if p.item is not None)


def look(opened: Opened) -> Look:
    """Return the user's figures, number style, units and charge colours, as the settings are."""
    figures = int(str(opened.settings.value("significant_figures")))
    style: Style = "powers" if opened.settings.value("number_style") == "powers" else "prefixes"
    positive: Literal["blue", "red"] = (
        "red" if opened.settings.value("charge_colours") == "red-positive" else "blue"
    )
    units: Units = "si" if opened.settings.value("units") == "si" else "natural"
    return Look(figures=figures, style=style, positive=positive, units=units)


def _result_of(entry: Entry, project: Project | None) -> str:
    # A study's run alone has a result Analysis shows; a build's folder is none.
    ran = entry.run is not None and entry.status == "done" and entry.study != ""
    folder = entry.run.directory if ran and entry.run is not None else None
    if folder is None:
        return ""
    if project is not None and folder.is_relative_to(project.root):
        return folder.relative_to(project.root).as_posix()
    return folder.as_posix()


def _steps(entry: Entry) -> Steps | None:
    if entry.status != "running":
        return None
    if entry.job is not None:
        said = entry.job.progress
        return None if said is None else Steps(done=said[0], of=said[1])
    rung = entry.run.rung if entry.run is not None else None
    return None if rung is None else Steps(done=rung.index + 1, of=rung.total)


def _progress(entry: Entry) -> str:
    # A run says its stage; a plugin's job the line it said last.
    if entry.run is not None:
        return entry.run.progress_line()
    return entry.job.last if entry.job is not None else ""


# How long a kept answer of problems or changes serves, in seconds: long enough for the frame's
# reads after one write, short enough that a file the stamps do not cover (a structure under
# `inputs/`, a linked file, a run folder) changed with no event is read again soon by itself.
_KEPT_S = 3.0

# The project file's keys that say what is shown.
_SHOWN_KEYS = frozenset({"open", "current", "workspace"})

# The clock a kept answer's age is measured by.
_clock = time.monotonic


def _indexed(file: Path) -> str | None:
    # The project file without what a selection writes; whole where it does not read.
    try:
        text = file.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return None
    try:
        body = load_yaml(text)
    except yaml.YAMLError:
        return text
    if not isinstance(body, dict):
        return text
    return repr({key: value for key, value in body.items() if key not in _SHOWN_KEYS})


def _stamps(project: Project) -> Hashable:
    # What the project's problems, changes, tree and marks are worked out from: the project file,
    # but for the item and the layout shown, which each selection writes, and every item file, each
    # by its name, time and size; a stat each.
    files = [project.path(kind, name) for kind in _listed_kinds() for name in project.items(kind)]
    found: list[Hashable] = [_indexed(project.root / PROJECT_FILENAME)]
    for file in files:
        try:
            stat = file.stat()
        except OSError:
            found.append((str(file), None, None))
            continue
        found.append((str(file), stat.st_mtime_ns, stat.st_size))
    return tuple(found)


def _files_changed(context: Context, *kinds: str) -> None:
    # A write that adds, removes or renames an item's file names its kind's topics, as the
    # follower names them for another process's change, so that no catch-up names them again.
    for kind in kinds:
        for topic in TOPICS_OF[kind]:
            context.changed(topic)


def _model_item(project: Project, item: str) -> tuple[ModelKind, str]:
    kind, name = split_reference(item)
    if kind not in MODEL_KINDS:
        raise InvalidValueError(
            f"{item} is not a model. Only a model is cloned, renamed or deleted."
        )
    if name not in project.items(kind):
        raise UnknownNameError(f"The project holds no {kind} model {name}.")
    return kind, name


def _listed_kinds() -> tuple[str, ...]:
    # The library's kinds, then each kind a registered plugin adds.
    return (*LIBRARY_KINDS, *plugin_kinds())


def _plugin_item(project: Project, item: str) -> tuple[str, str] | None:
    # A plugin's item, ``<plugin>:<noun>/<name>``, by its kind and name; None for the library's.
    kind, name = split_item(item)
    if not is_plugin_kind(kind):
        return None
    if name not in project.plugin_items.items(kind):
        raise UnknownNameError(f"The project holds no {_one(kind)} {name}.")
    return kind, name


def _one(kind: str) -> str:
    # A plugin's item in words, by its kind's word for one.
    added = plugin_kinds().get(kind)
    return added.one if added is not None else kind.partition(":")[2]


def _entry(opened: Opened, number: int) -> Entry:
    for entry in opened.bench.queue.entries:
        if entry.number == number:
            return entry
    raise UnknownNameError(f"The queue holds no entry {number}.")


class FrameSide:
    """The frame's reads and writes, each over the project ``opened`` holds when it is called.

    Each write that acts on the project open takes ``root``, the folder of the project the page laid
    out, and acts on nothing where it is not the folder of the project open: the server holds one
    project for every tab. ``stop`` asks the server to stop as ``nanopnp gui --stop`` does.
    """

    def __init__(
        self, opened: Opened, stop: Callable[[], None], events: Events | None = None
    ) -> None:
        self.opened = opened
        self.stop = stop
        self.events = events
        self.places = QueuePlaces()
        self._kept_lock = threading.Lock()
        self._kept: dict[str, tuple[Hashable, float, object]] = {}
        self._working: dict[str, threading.Lock] = {}

    def _once(self, what: str, work: Callable[[], object]) -> object:
        # Kept until an event is sent, a file of the project changes or ``_KEPT_S`` passes: the
        # frame's reads after one write ask for the same problems and changes three times.
        project = self.opened.bench.project
        if self.events is None or project is None:
            return work()
        key = (self.events.published, project.root, id(self.opened.bench), _stamps(project))
        now = _clock()
        with self._kept_lock:
            working = self._working.setdefault(what, threading.Lock())
        # A start asks for one answer several times at once: the first works it out for them all.
        with working:
            with self._kept_lock:
                kept = self._kept.get(what)
            if kept is not None and kept[0] == key and now - kept[1] < _KEPT_S:
                return kept[2]
            found = work()
            with self._kept_lock:
                self._kept[what] = (key, now, found)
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
                        value=context.look.words(change.value, unit),
                        default=context.look.words(was, unit),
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
        places = {} if project is None else self.places(project, held)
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
                held=_setting_held(each.id),
            ).model_dump(mode="json")
            for each in settings.SETTINGS.values()
        ]

    def chosen_theme(self, context: Context) -> object:
        """Return the theme chosen, or None where the system's is followed or the theme is gone."""
        name = self.opened.reload_settings().theme
        chosen = None if name == "system" else theme.load(name)
        if chosen is None:
            return None
        shipped = theme.shipped()
        editable = chosen.name not in shipped
        colours = {**shipped[chosen.base].colours, **chosen.colours}
        return ThemeView(
            name=chosen.name,
            base=chosen.base,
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
            Term(id=term.id, name=term.name, meaning=term.meaning).model_dump() for term in GLOSSARY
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
        reason = _setting_held(id)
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
        source = theme.load(name)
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

    def switched(self, context: Context, project: Project) -> str:
        """Hold ``project`` and name what changed with it."""
        self.opened.switch(project)
        for topic in _PROJECT_TOPICS:
            context.changed(topic)
        return str(project.root)

    def open_project(self, context: Context, path: str) -> object:
        """Open the project folder at ``path``."""
        project = Project.open(path)
        if self.opened.replaces(project):
            # Another program made it, and the earlier one's solves must not write into it.
            self.opened.vacate(project.root)
            forget_project(self.opened, project.root)
        return self.switched(context, project)

    def new_project(
        self, context: Context, path: str, name: str = "", case: str = "", link: bool = False
    ) -> object:
        """Create a project in the empty or missing folder at ``path``, from the case file ``case``.

        The case's inputs are copied into the project, or with ``link`` left where they lie.
        """
        loaded = Case.load(Path(case)) if case else None
        project = self._created(path, name or None)
        try:
            study = None if loaded is None else project.import_case(loaded, link=link)
        except BaseException:
            # A second try with the case put right finds the folder empty again.
            project.discard()
            raise
        root = self.switched(context, project)
        if study is not None:
            # Said in the new project's own log, which its queue keeps.
            self.opened.bench.queue.say(f"imported {Path(case).name} as study {study}")
            context.changed("frame:log")
        return root

    def _created(self, folder: str | Path, name: str | None) -> Project:
        root = Path(folder).expanduser().resolve()
        if not root.exists() or (root.is_dir() and not any(root.iterdir())):
            # An earlier project of the folder is gone, and its solves must not write into this one.
            self.opened.vacate(root)
        project = Project.create(root, name)
        try:
            forget_project(self.opened, project.root)
        except BaseException:
            # As a case that does not import: a second try finds the folder empty again.
            project.discard()
            raise
        return project

    def import_case(
        self, context: Context, path: str, link: bool = False, root: str | None = None
    ) -> object:
        """Import a case file into the project as a study; with ``link`` its inputs are linked."""
        current = _project(context, root)
        with making(self.opened, current):
            name = current.import_case(Case.load(Path(path)), link=link)
        self._study_new(current.root, name)
        self.opened.bench.queue.say(f"imported {Path(path).name} as study {name}")
        for topic in (*_PROJECT_TOPICS, "frame:log"):
            context.changed(topic)
        _files_changed(context, *MODEL_KINDS, "study", "input")
        return name

    def new_study(
        self,
        context: Context,
        name: str,
        molecular: str,
        continuum: str,
        physics: str,
        root: str | None = None,
    ) -> object:
        """Create the study ``name`` over one model of each kind; answer it and its Overview."""
        current = _project(context, root)
        with refused(current, context.look):
            current.studies.new(name, molecular, continuum, physics)
        made = self._study_made(context, current.root, f"created study {name}", name)
        if steps_without_ladder(current, name):
            self.opened.bench.queue.say(ladder_line(name, physics))
        return made

    def first_study(
        self,
        context: Context,
        file: object = None,
        path: str = "",
        pdb_id: str = "",
        example: bool = False,
        root: str | None = None,
    ) -> object:
        """Make a project's first study of one structure; answer it, and its model to prepare.

        The structure is a ``file`` sent from the user's computer, the ``path`` of one on the
        workbench's, the entry of a ``pdb_id``, or with ``example`` the shipped pore.
        """
        current = _project(context, root)
        if sum(map(bool, (file, path, pdb_id.strip(), example))) != 1:
            raise InvalidValueError(
                "A first study is made of one structure: a file, a PDB ID or the example pore."
            )
        if pdb_id and self.opened.settings.value(FETCH_SETTING) is not True:
            raise InvalidValueError(FETCH_OFF)
        with (
            tempfile.TemporaryDirectory(prefix="nanopnp-first-") as folder,
            refused(current, context.look),
        ):
            # Sent or fetched beside the project, so that a file refused leaves nothing in it.
            if isinstance(file, Upload):
                structure = file.save(Path(folder) / file.name)
            elif file:
                raise InvalidValueError(
                    "A file from this computer is sent as a part of the write, not as a value."
                )
            elif pdb_id:
                structure = fetch_structure(pdb_id.strip(), folder)
            else:
                structure = structure_file(EXAMPLE_PORE) if example else Path(path)
            with making(self.opened, current):
                name = current.first_study(structure)
        self._study_made(context, current.root, f"created study {name} from {structure.name}", name)
        _files_changed(context, *MODEL_KINDS, "input")
        return {"select": f"molecular/{name}", "tool": "molecular:prepare", "study": name}

    def clone_study(
        self, context: Context, study: str, name: str, root: str | None = None
    ) -> object:
        """Copy a study and its sweep into ``name``, over the same three models, with no run."""
        current = _project(context, root)
        with refused(current, context.look):
            current.studies.clone(study, name)
        return self._study_made(context, current.root, f"cloned study {study} as {name}", name)

    def delete_study(
        self, context: Context, study: str, root: str | None = None, check: bool = False
    ) -> object:
        """Delete a study and its sweep's setup, refused while a run of it waits or runs.

        Its runs stay, listed as a deleted study's, until ``clear-deleted`` removes them. With
        ``check``, nothing is deleted. Either way it answers how many ``runs`` and ``sweeps`` stay.
        """
        current = _project(context, root)
        refuse_busy(self.opened.bench.queue, f"study/{study}", "delete")
        gone = current.studies.delete(study, check=check)
        kept = {"runs": len(gone.runs), "sweeps": len(gone.sweeps)}
        if check:
            return kept
        move_model(self.opened, current.root, "study", study, None)
        self._model_changed(context, f"deleted study {study}", None, "study")
        # Analysis's tree lists its runs under another name, and the store's size its runs.
        _files_changed(context, "run", "store")
        return kept

    def fork_for_study(
        self, context: Context, study: str, kind: str, name: str = "", root: str | None = None
    ) -> object:
        """Fork the model of ``kind`` a study names, and name the fork in that study alone.

        With no ``name`` the fork is named for its model and the study.
        """
        current = _project(context, root)
        model_kind = next((each for each in MODEL_KINDS if each == kind), None)
        if model_kind is None:
            raise InvalidValueError(f"{kind} is no kind of model.")
        if study not in current.items("study"):
            raise UnknownNameError(f"The project holds no study {study}.")
        named = named_models(current, study).get(model_kind)
        source = kind if named is None else named.name
        wanted = name or free_name(current, model_kind, f"{source}-{study}")
        with refused(current, context.look):
            current.models.fork_for_study(study, model_kind, wanted)
        move_model(self.opened, current.root, model_kind, wanted, None)
        _files_changed(context, "study")
        line = f"forked {kind}/{source} as {wanted} for study {study}"
        return self._model_changed(context, line, f"{kind}/{wanted}", kind)

    def open_library(self, context: Context) -> object:
        """Open the user's library of models as the project, made empty where there is none."""
        folder = library_root()
        if not (folder / PROJECT_FILENAME).is_file():
            self._created(folder, "library")
        return self.switched(context, Project.open(folder))

    def _study_new(self, root: Path, name: str) -> None:
        # What is held of an earlier study of the name is not the new one's.
        move_model(self.opened, root, "study", name, None)
        disown_runs(self.opened.queues_for(root), name)

    def _study_made(self, context: Context, root: Path, line: str, name: str) -> object:
        self._study_new(root, name)
        self.opened.bench.queue.say(line)
        for topic in (*_PROJECT_TOPICS, "frame:log"):
            context.changed(topic)
        _files_changed(context, "study")
        return {"select": f"study/{name}", "tool": NEW_STUDY_TOOL}

    def export(
        self, context: Context, path: str, store: bool = False, root: str | None = None
    ) -> object:
        """Export the project to the empty or missing folder ``path``; ``store`` adds its store."""
        written = _project(context, root).export(path, store=store)
        self.opened.bench.queue.say(f"exported the project to {written}")
        context.changed("frame:log")
        return str(written)

    def reset(self, context: Context, item: str, path: str, root: str | None = None) -> object:
        """Take one value of an item back to its default."""
        current = _project(context, root)
        kind, name = split_reference(item)
        current.reset(kind, name, path)
        self.opened.bench.queue.say(f"reset {path} of {item}")
        for topic in ("frame:project", "frame:changes", "frame:problems", "frame:log"):
            context.changed(topic)
        return None

    def open_item(self, context: Context, item: str, root: str | None = None) -> object:
        """Make an item, ``<kind>/<name>``, the project's current one."""
        _project(context, root).window.open_item(item)
        context.changed("frame:project")
        return item

    def new_model(self, context: Context, kind: str, name: str, root: str | None = None) -> object:
        """Make a model of the defaults named ``name``; answer it.

        A molecular model is made empty: it names no structure until its first file is
        written. A plugin's kind, ``<plugin>:<noun>``, makes an item of its template.
        """
        current = _project(context, root)
        if is_plugin_kind(kind):
            current.plugin_items.new(kind, name)
            return self._model_changed(context, f"made {_one(kind)} {name}", f"{kind}/{name}", kind)
        made = [k.kind for _, kinds in OWN.values() for k in kinds if k.add == "app:new-model"]
        model_kind = next((each for each in MODEL_KINDS if each == kind and each in made), None)
        if model_kind is None:
            makes = listed([f"a {each}" for each in made], "or")
            raise InvalidValueError(f"The tree makes {makes} model, not a {kind} model.")
        current.models.new(model_kind, name)
        move_model(self.opened, current.root, model_kind, name, None)
        return self._model_changed(context, f"made {kind} model {name}", f"{kind}/{name}", kind)

    def clone_model(
        self, context: Context, item: str, name: str, root: str | None = None
    ) -> object:
        """Copy a model's own values, or a plugin's item, into a new one named ``name``."""
        current = _project(context, root)
        plugin_item = _plugin_item(current, item)
        if plugin_item is not None:
            current.plugin_items.clone(*plugin_item, name)
            kind = plugin_item[0]
            return self._model_changed(context, f"cloned {item} as {name}", f"{kind}/{name}", kind)
        kind, parent = _model_item(current, item)
        current.models.derive(kind, parent, name, {})
        move_model(self.opened, current.root, kind, name, None)
        return self._model_changed(context, f"cloned {item} as {name}", f"{kind}/{name}", kind)

    def rename_model(
        self, context: Context, item: str, name: str, root: str | None = None
    ) -> object:
        """Rename a model, and every name of it the project holds; answer it by its new name.

        A plugin's item is renamed with its place among the open items and the current one.
        """
        current = _project(context, root)
        plugin_item = _plugin_item(current, item)
        if plugin_item is not None:
            refuse_busy(self.opened.bench.queue, item, "rename")
            current.plugin_items.rename(*plugin_item, name)
            forget_retry(self.opened.bench.queue, item)
            self._move_plugin_held(current.root, *plugin_item, name)
            renamed = f"{plugin_item[0]}/{name}"
            return self._model_changed(
                context, f"renamed {item} to {name}", renamed, plugin_item[0]
            )
        kind, old = _model_item(current, item)
        refuse_busy(self.opened.bench.queue, item, "rename")
        current.models.rename(kind, old, name)
        move_model(self.opened, current.root, kind, old, name)
        # The studies that name the model are written with its new name.
        _files_changed(context, "study")
        return self._model_changed(context, f"renamed {item} to {name}", f"{kind}/{name}", kind)

    def delete_model(
        self, context: Context, item: str, root: str | None = None, check: bool = False
    ) -> object:
        """Delete a model that nothing in the project names, or a plugin's item.

        With ``check``, the item is refused as its deletion would be, and nothing is deleted.
        """
        current = _project(context, root)
        plugin_item = _plugin_item(current, item)
        if plugin_item is not None:
            refuse_busy(self.opened.bench.queue, item, "delete")
            if check:
                return None
            current.plugin_items.delete(*plugin_item)
            forget_retry(self.opened.bench.queue, item)
            self._move_plugin_held(current.root, *plugin_item, None)
            self._model_changed(context, f"deleted {item}", None, plugin_item[0])
            return None
        kind, name = _model_item(current, item)
        refuse_busy(self.opened.bench.queue, item, "delete")
        current.models.delete(kind, name, check=check)
        if check:
            return None
        move_model(self.opened, current.root, kind, name, None)
        self._model_changed(context, f"deleted {item}", None, kind)
        return None

    def _move_plugin_held(self, root: Path, kind: str, name: str, new: str | None) -> None:
        # What a plugin's holders hold of the item goes with its file, as a model's draft does:
        # each value keyed by its name, or by ``<name>:<more>``, moves to the new name, or goes.
        for holder in list(self.opened.holders.values()):
            if holder.kind != kind:
                continue
            held = holder.held(root)
            keys = [key for key in held if key == name or key.startswith(f"{name}:")]
            if not keys:
                continue
            moved: dict[str, object | None] = dict.fromkeys(keys)
            if new is not None:
                moved.update({f"{new}{key[len(name) :]}": held[key] for key in keys})
            holder.hold(root, moved)

    def _model_changed(self, context: Context, line: str, select: str | None, kind: str) -> object:
        self.opened.bench.queue.say(line)
        for topic in (*FILE_TOPICS, "frame:log"):
            context.changed(topic)
        _files_changed(context, "plugin" if is_plugin_kind(kind) else kind)
        return None if select is None else {"select": select}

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

    def history(self, context: Context) -> object:
        """Return the project's next steps to undo and redo, each by its label, or null."""
        found = self.opened.history()
        undo = None if found is None else found.next_undo()
        redo = None if found is None else found.next_redo()
        return {
            "undo": None if undo is None else undo.label,
            "redo": None if redo is None else redo.label,
        }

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
            return replace(own, figures=places).words(value, unit)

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

    def clean_store(self, context: Context, everything: bool, root: str | None = None) -> object:
        """Remove the stored results no run, sweep or this window uses, or every one.

        The queue's log says how many went and their size, which the write answers.
        """
        current = _project(context, root)
        try:
            removed = current.storage.clean(everything=everything, holding=self.opened.bench.held)
        except (StoreError, OSError) as error:
            raise InvalidValueError(str(error)) from None
        self.opened.cleaned += 1
        freed = sum(entry.size_bytes for entry in removed)
        line = f"removed {len(removed)} stored results, {size_text(freed)}"
        self.opened.bench.queue.say(line)
        context.changed("frame:log")
        context.changed("frame:store")
        return line

    def clear_deleted(self, context: Context, root: str | None = None) -> object:
        """Remove the runs of the deleted studies, and the stored results that they alone kept.

        The queue's log says how many went, which the write answers.
        """
        current = _project(context, root)
        gone = current.runs.deleted()
        try:
            removed = current.storage.clear_deleted(holding=self.opened.bench.held)
        except (StoreError, OSError) as error:
            raise InvalidValueError(str(error)) from None
        self.opened.cleaned += 1
        runs = sum(not run.exists() for each in gone for run in each.runs)
        left = {each.name for each in current.runs.deleted()}
        for each in gone:
            # The queue's entries of the runs that went, which an undone deletion would list again.
            if each.name not in left:
                disown_runs(self.opened.queues_for(current.root), each.name)
        line = (
            f"removed {runs} run{'' if runs == 1 else 's'} of deleted studies and "
            f"{len(removed)} stored results"
        )
        self.opened.bench.queue.say(line)
        context.changed("frame:log")
        context.changed("frame:queue")
        _files_changed(context, "project", "run", "store")
        return line

    def quit_workbench(self, context: Context) -> object:
        """Stop the workbench, and its solves with it, as ``nanopnp gui --stop`` does."""
        self.stop()
        return None

    def reads(self) -> dict[str, Handler]:
        """Return the reads by the names the page calls them by."""
        return {
            "project": self.project,
            "tree": self.tree,
            "marks": self.marks,
            "problems": self.problems,
            "changes": self.changes,
            "queue": self.queue,
            "log": self.log,
            "settings": self.listed_settings,
            "theme": self.chosen_theme,
            "store": self.store,
            "workspace": self.saved_workspace,
            "glossary": self.glossary,
            "folders": self.folders,
            "history": self.history,
            "route": self.route,
        }

    def writes(self) -> dict[str, Handler]:
        """Return the writes by the names the page calls them by."""
        return {
            "setting": self.setting,
            "theme-duplicate": self.duplicate_theme,
            "theme-colour": self.theme_colour,
            "store-clean": self.clean_store,
            "clear-deleted": self.clear_deleted,
            "workspace": self.save_workspace,
            "open-project": self.open_project,
            "new-project": self.new_project,
            "import-case": self.import_case,
            "new-study": self.new_study,
            "first-study": self.first_study,
            "clone-study": self.clone_study,
            "delete-study": self.delete_study,
            "fork-for-study": self.fork_for_study,
            "open-library": self.open_library,
            "export": self.export,
            "reset": self.reset,
            "open-item": self.open_item,
            "new-model": self.new_model,
            "clone-model": self.clone_model,
            "rename-model": self.rename_model,
            "delete-model": self.delete_model,
            "drop": self.drop,
            "clear-finished": self.clear_finished,
            "cancel-all": self.cancel_all,
            "retry": self.retry,
            "quit": self.quit_workbench,
            "undo": self.undo,
            "redo": self.redo,
        }


def register(
    opened: Opened, folder: Path, stop: Callable[[], None], events: Events | None = None
) -> WorkbenchPlugin:
    """Register the plugin ``frame``, its reads and writes over ``opened``; it has no module.

    ``stop`` asks the server to stop, which *Quit* calls; ``events`` are the server's, whose
    count keeps the problems and changes worked out once between two. An installed plugin of a
    name in :data:`RESERVED` is refused.
    """
    for name in sorted(RESERVED):
        found = WORKBENCH_PLUGINS.find(name)
        if found is not None and found.package != "nanopnp":
            raise InvalidValueError(
                f"The workbench plugin {name} of {found.package} {found.version} takes a name "
                "the workbench keeps for itself."
            )
    if WORKBENCH_PLUGINS.find(NAME) is not None:
        WORKBENCH_PLUGINS.remove(NAME)
    side = FrameSide(opened, stop, events)
    plugin = WorkbenchPlugin(
        name=NAME,
        package="nanopnp",
        version=__version__,
        folder=folder,
        api=0,
        module="",
        reads=side.reads(),
        writes=side.writes(),
    )
    WORKBENCH_PLUGINS.register(NAME, plugin)
    return plugin
