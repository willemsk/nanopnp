"""The frame's side of the workbench, its reads and writes by name, and its registration."""

from __future__ import annotations

import threading
from collections.abc import Callable, Hashable
from pathlib import Path

from pydantic import JsonValue

from nanopnp.api.project import Project
from nanopnp.core.errors import InvalidValueError
from nanopnp.core.plugins import WORKBENCH_PLUGINS, Handler, WorkbenchPlugin
from nanopnp.core.public import __version__
from nanopnp.gui.web.study import QueuePlaces
from nanopnp.gui.workbench.events import Events
from nanopnp.gui.workbench.frame.items import _FrameItems
from nanopnp.gui.workbench.frame.projects import _FrameProjects
from nanopnp.gui.workbench.frame.settings import _FrameSettings
from nanopnp.gui.workbench.frame.shown import _FrameShown
from nanopnp.gui.workbench.frame.views import NAME
from nanopnp.gui.workbench.interface import Context
from nanopnp.gui.workbench.opened import Opened

RESERVED: frozenset[str] = frozenset({"frame", "app", "workspace"})
"""The names the workbench keeps for itself: the frame's plugin and the host's command owners."""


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
        self._shown = _FrameShown(opened, self)
        self._items = _FrameItems(opened)
        self._projects = _FrameProjects(opened, self._items)
        self._settings = _FrameSettings(opened, self)

    def project(self, context: Context) -> object:
        """Return the project open: its items by kind, the current item and the recent projects."""
        return self._shown.project(context)

    def tree(self, context: Context) -> object:
        """Return the project by study: its models, runs and sweep, and the unused count."""
        return self._shown.tree(context)

    def marks(self, context: Context) -> object:
        """Return what the run records say of each model and study: what is stale, and a current."""
        return self._shown.marks(context)

    def route(self, context: Context, study: str = "") -> object:
        """Return the guided route over ``study``, else over the project's first: its steps."""
        return self._shown.route(context, study)

    def problems(self, context: Context) -> object:
        """Return the project's problems, and the refusal of the walk it opened with."""
        return self._shown.problems(context)

    def changes(self, context: Context) -> object:
        """Return each item's changed values, shown with their units as the settings say."""
        return self._shown.changes(context)

    def queue(self, context: Context) -> object:
        """Return the queue's entries and its status line.

        A study's run is labelled by its place among the study's runs, as Study's *Runs* names it.
        """
        return self._shown.queue(context)

    def listed_settings(self, context: Context) -> object:
        """Return every declared setting with its value and whose value it is."""
        return self._shown.listed_settings(context)

    def store(self, context: Context) -> object:
        """Return the project's store's size and the part it keeps, or None with no project."""
        return self._shown.store(context)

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
        return self._settings.setting(context, id, value, scope, root)

    def save_workspace(
        self, context: Context, workspace: JsonValue, root: str | None = None
    ) -> object:
        """Save the project's workspace; with no project, save nothing and answer False."""
        return self._settings.save_workspace(context, workspace, root)

    def switched(self, context: Context, project: Project) -> str:
        """Hold ``project`` and name what changed with it."""
        return self._projects.switched(context, project)

    def import_case(
        self, context: Context, path: str, link: bool = False, root: str | None = None
    ) -> object:
        """Import a case file into the project as a study; with ``link`` its inputs are linked."""
        return self._projects.import_case(context, path, link, root)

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
        return self._items.new_study(context, name, molecular, continuum, physics, root)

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
        return self._items.first_study(context, file, path, pdb_id, example, root)

    def clone_study(
        self, context: Context, study: str, name: str, root: str | None = None
    ) -> object:
        """Copy a study and its sweep into ``name``, over the same three models, with no run."""
        return self._items.clone_study(context, study, name, root)

    def delete_study(
        self, context: Context, study: str, root: str | None = None, check: bool = False
    ) -> object:
        """Delete a study and its sweep's setup, refused while a run of it waits or runs.

        Its runs stay, listed as a deleted study's, until ``clear-deleted`` removes them. With
        ``check``, nothing is deleted. Either way it answers how many ``runs`` and ``sweeps`` stay.
        """
        return self._items.delete_study(context, study, root, check)

    def fork_for_study(
        self, context: Context, study: str, kind: str, name: str = "", root: str | None = None
    ) -> object:
        """Fork the model of ``kind`` a study names, and name the fork in that study alone.

        With no ``name`` the fork is named for its model and the study.
        """
        return self._items.fork_for_study(context, study, kind, name, root)

    def open_library(self, context: Context) -> object:
        """Open the user's library of models as the project, made empty where there is none."""
        return self._projects.open_library(context)

    def reset(self, context: Context, item: str, path: str, root: str | None = None) -> object:
        """Take one value of an item back to its default."""
        return self._settings.reset(context, item, path, root)

    def open_item(self, context: Context, item: str, root: str | None = None) -> object:
        """Make an item, ``<kind>/<name>``, the project's current one."""
        return self._items.open_item(context, item, root)

    def new_model(self, context: Context, kind: str, name: str, root: str | None = None) -> object:
        """Make a model of the defaults named ``name``; answer it.

        A molecular model is made empty: it names no structure until its first file is
        written. A plugin's kind, ``<plugin>:<noun>``, makes an item of its template.
        """
        return self._items.new_model(context, kind, name, root)

    def clone_model(
        self, context: Context, item: str, name: str, root: str | None = None
    ) -> object:
        """Copy a model's own values, or a plugin's item, into a new one named ``name``."""
        return self._items.clone_model(context, item, name, root)

    def rename_model(
        self, context: Context, item: str, name: str, root: str | None = None
    ) -> object:
        """Rename a model, and every name of it the project holds; answer it by its new name.

        A plugin's item is renamed with its place among the open items and the current one.
        """
        return self._items.rename_model(context, item, name, root)

    def delete_model(
        self, context: Context, item: str, root: str | None = None, check: bool = False
    ) -> object:
        """Delete a model that nothing in the project names, or a plugin's item.

        With ``check``, the item is refused as its deletion would be, and nothing is deleted.
        """
        return self._items.delete_model(context, item, root, check)

    def drop(self, context: Context, entry: int, root: str | None = None) -> object:
        """Drop a waiting entry of the queue, or ask a running one to stop."""
        return self._settings.drop(context, entry, root)

    def retry(self, context: Context, entry: int, root: str | None = None) -> object:
        """Queue a failed entry's work again, as a new entry, from the files as they are."""
        return self._settings.retry(context, entry, root)

    def history(self, context: Context) -> object:
        """Return the project's next steps to undo and redo, each by its label, or null."""
        return self._shown.history(context)

    def undo(self, context: Context, root: str | None = None) -> object:
        """Set the project's last edit back; answer its label, item and field."""
        return self._settings.undo(context, root)

    def redo(self, context: Context, root: str | None = None) -> object:
        """Set the project's last edit undone forward again; answer its label, item and field."""
        return self._settings.redo(context, root)

    def clean_store(self, context: Context, everything: bool, root: str | None = None) -> object:
        """Remove the stored results no run, sweep or this window uses, or every one.

        The queue's log says how many went and their size, which the write answers.
        """
        return self._projects.clean_store(context, everything, root)

    def clear_deleted(self, context: Context, root: str | None = None) -> object:
        """Remove the runs of the deleted studies, and the stored results that they alone kept.

        The queue's log says how many went, which the write answers.
        """
        return self._projects.clear_deleted(context, root)

    def reads(self) -> dict[str, Handler]:
        """Return the reads by the names the page calls them by."""
        return {
            "project": self.project,
            "tree": self.tree,
            "marks": self.marks,
            "problems": self.problems,
            "changes": self.changes,
            "queue": self.queue,
            "log": self._shown.log,
            "settings": self.listed_settings,
            "theme": self._shown.chosen_theme,
            "store": self.store,
            "workspace": self._shown.saved_workspace,
            "glossary": self._shown.glossary,
            "folders": self._shown.folders,
            "history": self.history,
            "route": self.route,
            "requests": self.opened.requests.read,
        }

    def writes(self) -> dict[str, Handler]:
        """Return the writes by the names the page calls them by."""
        return {
            "setting": self.setting,
            "theme-duplicate": self._settings.duplicate_theme,
            "theme-colour": self._settings.theme_colour,
            "store-clean": self.clean_store,
            "clear-deleted": self.clear_deleted,
            "workspace": self.save_workspace,
            "open-project": self._projects.open_project,
            "new-project": self._projects.new_project,
            "import-case": self.import_case,
            "new-study": self.new_study,
            "first-study": self.first_study,
            "clone-study": self.clone_study,
            "delete-study": self.delete_study,
            "fork-for-study": self.fork_for_study,
            "open-library": self.open_library,
            "export": self._projects.export,
            "reset": self.reset,
            "open-item": self.open_item,
            "new-model": self.new_model,
            "clone-model": self.clone_model,
            "rename-model": self.rename_model,
            "delete-model": self.delete_model,
            "drop": self.drop,
            "clear-finished": self._settings.clear_finished,
            "cancel-all": self._settings.cancel_all,
            "retry": self.retry,
            "quit": self._settings.quit_workbench,
            "undo": self.undo,
            "redo": self.redo,
            "approve-request": self.opened.requests.approve,
            "decline-request": self.opened.requests.decline,
            "agent-budget": self.opened.requests.set_limits,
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
