"""The writes of a whole project: opened, made, imported into, exported, its store cleaned."""

from __future__ import annotations

from pathlib import Path

from nanopnp.api.case import Case
from nanopnp.api.project import Project
from nanopnp.core.errors import InvalidValueError
from nanopnp.core.paths import library_root
from nanopnp.gui.web.numbers import size_text
from nanopnp.gui.workbench.frame.items import _PROJECT_TOPICS, _FrameItems
from nanopnp.gui.workbench.frame.views import _files_changed, _project
from nanopnp.gui.workbench.held import disown_runs, forget_project, making
from nanopnp.gui.workbench.interface import Context
from nanopnp.gui.workbench.opened import Opened
from nanopnp.io.models import MODEL_KINDS
from nanopnp.io.project import PROJECT_FILENAME
from nanopnp.io.store import StoreError


class _FrameProjects:
    def __init__(self, opened: Opened, items: _FrameItems) -> None:
        self.opened = opened
        self._items = items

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
        self._items._study_new(current.root, name)
        self.opened.bench.queue.say(f"imported {Path(path).name} as study {name}")
        for topic in (*_PROJECT_TOPICS, "frame:log"):
            context.changed(topic)
        _files_changed(context, *MODEL_KINDS, "study", "input")
        return name

    def open_library(self, context: Context) -> object:
        """Open the user's library of models as the project, made empty where there is none."""
        folder = library_root()
        if not (folder / PROJECT_FILENAME).is_file():
            self._created(folder, "library")
        return self.switched(context, Project.open(folder))

    def export(
        self, context: Context, path: str, store: bool = False, root: str | None = None
    ) -> object:
        """Export the project to the empty or missing folder ``path``; ``store`` adds its store."""
        written = _project(context, root).export(path, store=store)
        self.opened.bench.queue.say(f"exported the project to {written}")
        context.changed("frame:log")
        return str(written)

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
        line = f"deleted {len(removed)} stored results, {size_text(freed)}"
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
            f"deleted {runs} run{'' if runs == 1 else 's'} of deleted studies and "
            f"{len(removed)} stored results"
        )
        self.opened.bench.queue.say(line)
        context.changed("frame:log")
        context.changed("frame:queue")
        _files_changed(context, "project", "run", "store")
        return line
