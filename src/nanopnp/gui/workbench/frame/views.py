"""What the frame's reads answer, as models, and the words and checks its reads and writes share."""

from __future__ import annotations

import os
from collections.abc import Hashable
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, Field, JsonValue

from nanopnp.api.project import Problem, Project
from nanopnp.core.documents import load_yaml
from nanopnp.core.errors import InvalidValueError, UnknownNameError
from nanopnp.core.paths import LIBRARY_SETTING, LIBRARY_VARIABLE
from nanopnp.core.plugins import plugin_kinds
from nanopnp.gui.web import theme
from nanopnp.gui.web.blocked import setup_tool
from nanopnp.gui.web.builds import refusals
from nanopnp.gui.web.fields import label_of, plain
from nanopnp.gui.web.misread import misread_at
from nanopnp.gui.web.numbers import Style, Units
from nanopnp.gui.web.queue import Entry
from nanopnp.gui.web.settings import Accent, Settings
from nanopnp.gui.web.study import StudyModel, named_model
from nanopnp.gui.workbench.follow import TOPICS_OF
from nanopnp.gui.workbench.history import TOPIC as HISTORY
from nanopnp.gui.workbench.interface import Context, Look
from nanopnp.gui.workbench.opened import Opened
from nanopnp.gui.workbench.requests import REQUESTS_TOPIC
from nanopnp.gui.workbench.suites.served import ANOTHER_PROJECT
from nanopnp.io.models import MODEL_KINDS, ModelKind, owner_of
from nanopnp.io.project import (
    PROJECT_FILENAME,
    ItemKind,
    is_own_kind,
    is_plugin_kind,
    split_item,
    split_reference,
)

NAME = "frame"
"""The plugin the host's frame reads and writes through."""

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
    REQUESTS_TOPIC,
)
"""The topics the frame's writes and the queue's pump name."""

UNRECORDED: frozenset[tuple[str, str]] = frozenset(
    {
        (NAME, "export"),
        (NAME, "quit"),
        (NAME, "store-clean"),
        (NAME, "clear-deleted"),
        (NAME, "workspace"),
        (NAME, "setting"),
        (NAME, "open-item"),
        (NAME, "approve-request"),
        (NAME, "decline-request"),
        (NAME, "agent-budget"),
        ("analysis", "notebook"),
        ("console", "run"),
        ("console", "interrupt"),
        ("console", "restart"),
        *(("assistant", name) for name in ("service", "enable", "disable", "key", "forget-key")),
        *(("assistant", name) for name in ("send", "stop", "undo", "answer", "new", "forget")),
    }
)
"""The writes the history does not record, by plugin and name: an export writes outside the
project, Quit stops the workbench, a clean-up removes stored results a run rebuilds or the runs of
deleted studies, which nothing brings back, the layout, a setting and the item open are no edits, so
that the project's files are not read for them, an assistant's request answered and the budget of
its solves are no part of the project's items, a notebook written is the user's own file, which no
undo takes back once Marimo has it, the console's code runs in a process of its own, whose
changes the follower finds as another program's, and the assistant's writes change its service, its
conversation and its key, which is kept nowhere, while each edit that it makes is a step already."""

LIBRARY_HELD = f"Set by the environment variable {LIBRARY_VARIABLE}."
"""Why the setting of the library's folder cannot be changed while the variable is set."""

ACCENT_HELD = (
    "Set by your theme. Your choice here is used only with themes that have no accent colour of "
    "their own."
)
"""Why the accent's setting cannot be changed while a theme of the user's own sets one."""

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
    hint: str | None = None


class ColourView(BaseModel):
    """One colour of a theme: its token, its title in the settings and its value, ``#rrggbb``."""

    token: str
    title: str
    value: str


class ThemeView(BaseModel):
    """The theme chosen: its base, whether it is the user's to edit, the user's rule and colours.

    ``css`` is the rule that sets a user's theme's colours on the root, empty for a shipped theme.
    ``accent`` is the accent the page draws with the theme.
    """

    name: str
    base: Literal["light", "dark"]
    accent: Accent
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
    """One term of the glossary: its id, which a marker names, its name and its meaning.

    ``page`` is the documentation's section on it, served only where it has one.
    """

    id: str
    name: str
    meaning: str
    page: str | None = Field(default=None, exclude_if=lambda given: given is None)


class Folders(BaseModel):
    """A folder's folders, for the dialogs that open, create, import and export."""

    path: str
    parent: str | None
    folders: list[str]
    files: list[str]
    project: bool


# Why a setting cannot be changed from the page now, or None.
def _setting_held(id: str, held: Settings) -> str | None:
    if id == LIBRARY_SETTING and os.environ.get(LIBRARY_VARIABLE):
        return LIBRARY_HELD
    if id == "accent" and theme.own_accent(held.theme):
        return ACCENT_HELD
    return None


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


# The project file's keys that say what is shown.
_SHOWN_KEYS = frozenset({"open", "current", "workspace"})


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
            f"{item} is not a model. Only a model is duplicated, renamed or deleted."
        )
    if name not in project.items(kind):
        raise UnknownNameError(f"The project has no {kind} model {name}.")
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
        raise UnknownNameError(f"The project has no {_one(kind)} {name}.")
    return kind, name


def _one(kind: str) -> str:
    # A plugin's item in words, by its kind's word for one.
    added = plugin_kinds().get(kind)
    return added.one if added is not None else kind.partition(":")[2]


def _entry(opened: Opened, number: int) -> Entry:
    for entry in opened.bench.queue.entries:
        if entry.number == number:
            return entry
    raise UnknownNameError(f"The queue has no entry {number}.")
