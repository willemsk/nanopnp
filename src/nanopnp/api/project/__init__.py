"""A workbench project: a plain folder of models, studies, inputs, runs and results (FR-32)."""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

from pydantic import JsonValue

from nanopnp.api.case import Case
from nanopnp.api.project import first, transfer
from nanopnp.api.project import problems as _problems
from nanopnp.api.project.folder import (
    ProjectError,
    ProjectFolder,
    create_folder,
    discard_folder,
    open_folder,
    read_file,
)
from nanopnp.api.project.inputs import ProjectInputs
from nanopnp.api.project.library import LibraryModel, ProjectLibrary, Update
from nanopnp.api.project.models import BUILD_UPTO, ProjectModels, own_outline
from nanopnp.api.project.plugins import ProjectPluginItems
from nanopnp.api.project.problems import Problem
from nanopnp.api.project.results import ProjectResults, ResultsProblem
from nanopnp.api.project.runs import ProjectRuns, RunState
from nanopnp.api.project.storage import ProjectStorage
from nanopnp.api.project.studies import Preflight, ProjectStudies, StudyValue
from nanopnp.api.project.transfer import case_files
from nanopnp.api.project.window import ProjectWindow
from nanopnp.api.session import Session
from nanopnp.io.defaults import Change
from nanopnp.io.models import MODEL_KINDS, LibrarySource, ModelKind, owner_of
from nanopnp.io.project import (
    ACTIONS_RECORD,
    PROJECT_FILENAME,
    ItemKind,
    Layer,
    ProjectFile,
    ProjectFormatError,
    Workspace,
    is_plugin_kind,
    item_reference,
    linked_record,
    project_lock,
    read_project,
    split_reference,
)
from nanopnp.io.results import Column, ErrorColumn, ResultsFile
from nanopnp.io.store import atomic_write_bytes
from nanopnp.io.variables import Variable

__all__ = [
    "ACTIONS_RECORD",
    "BUILD_UPTO",
    "MODEL_KINDS",
    "PROJECT_FILENAME",
    "Change",
    "Column",
    "ErrorColumn",
    "ItemKind",
    "Layer",
    "LibraryModel",
    "LibrarySource",
    "ModelKind",
    "Preflight",
    "Problem",
    "Project",
    "ProjectError",
    "ProjectInputs",
    "ProjectLibrary",
    "ProjectModels",
    "ProjectPluginItems",
    "ProjectResults",
    "ProjectRuns",
    "ProjectStorage",
    "ProjectStudies",
    "ProjectWindow",
    "ResultsFile",
    "ResultsProblem",
    "RunState",
    "StudyValue",
    "Update",
    "Variable",
    "Workspace",
    "atomic_write_bytes",
    "case_files",
    "linked_record",
    "own_outline",
    "owner_of",
    "project_lock",
    "split_reference",
]


class Project:
    """A project folder, open: its items, inputs, runs and the store beside them.

    The folder is the truth. The project file indexes the items in it and holds the window's
    layout and no physics. Its parts are reached as attributes: :attr:`models`,
    :attr:`library`, :attr:`studies`, :attr:`runs`, :attr:`results`, :attr:`inputs`,
    :attr:`storage`, :attr:`window` and :attr:`plugin_items`.
    """

    def __init__(self, root: Path, document: ProjectFile) -> None:
        self._folder = ProjectFolder(root, document)
        self.inputs = ProjectInputs(self._folder)
        """The input files the items read."""
        self.models = ProjectModels(self._folder)
        """The molecular, continuum and physics models, and the cases built of them."""
        self.studies = ProjectStudies(self._folder)
        """The studies, each pairing one model of each kind."""
        self.library = ProjectLibrary(self._folder, self.inputs, self.models, self.studies)
        """The models the project may use: its own, the user's library's and the shipped ones."""
        self.runs = ProjectRuns(self._folder)
        """The runs and sweeps the studies recorded."""
        self.results = ProjectResults(self._folder, self.runs)
        """The results file: the data the tree of results shows, its definitions and plots."""
        self.storage = ProjectStorage(self._folder, self.models)
        """The store: what the project keeps in it, its size and its clean-up."""
        self.window = ProjectWindow(self._folder)
        """The window's state: the item open, each suite's layout and the settings."""
        self.plugin_items = ProjectPluginItems(self._folder)
        """The items of the kinds the plugins add."""

    @property
    def root(self) -> Path:
        """The project folder."""
        return self._folder.root

    @property
    def name(self) -> str:
        """The project's name."""
        return self._folder.file.name

    @property
    def identity(self) -> str | None:
        """What tells the project from another made in its folder; None where its file has none."""
        return self._folder.file.identity

    @classmethod
    def create(cls, folder: str | Path, name: str | None = None) -> Project:
        """Create a project in a missing or empty folder.

        Raises
        ------
        ProjectError
            If the folder holds anything.
        """
        root = Path(folder).expanduser().resolve()
        made = create_folder(root, name if name is not None else root.name or "project")
        return cls(root, made.file)

    def discard(self) -> bool:
        """Take away what :meth:`create` made of a project that holds nothing yet.

        The folder itself stays. Only the project file and empty folders go, so nothing goes from
        a project that holds any other file; return whether it went.
        """
        return discard_folder(self.root)

    @classmethod
    def open(cls, folder: str | Path, *, index: bool = True) -> Project:
        """Open a project folder; a file in an item folder the index lacks is appended to it.

        With ``index=False`` it is appended in memory alone, so that a caller that only reads the
        project writes nothing to it.

        Raises
        ------
        ProjectError
            If the folder holds no project file of this release.
        """
        root = Path(folder).expanduser().resolve()
        if not index:
            return cls(root, open_folder(root).file)
        project = cls(root, read_file(root))
        project._folder.index()
        return project

    def reload(self) -> None:
        """Read the project file again, after it was written outside this object.

        Raises
        ------
        ProjectError
            If the folder no longer holds a project file of this release.
        """
        self._folder.reload()

    def reads_back(self) -> bool:
        """Whether the project file on disk reads as this object holds it; False where it fails.

        False too where a change took in what another program saved, until :meth:`reload`.
        """
        try:
            return not self._folder.outside and read_project(self.root) == self._folder.file
        except (ProjectFormatError, OSError):
            return False

    def items(self, kind: str) -> tuple[str, ...]:
        """Return the names of the indexed items of one kind, the library's or a plugin's."""
        if is_plugin_kind(kind):
            return self.plugin_items.items(kind)
        return tuple(self._folder.names(kind))

    def path(self, kind: str, name: str) -> Path:
        """Return where an item's file is, whether or not it exists."""
        return self._folder.path(kind, name)

    def session(self) -> Session:
        """Return a session over the project's store, runs and sweeps."""
        return Session(self._folder.store())

    def import_case(self, case: Case, name: str | None = None, *, link: bool = False) -> str:
        """Import a case as a study and the models it is made of; return the study's name.

        A case that names model files brings them along. Each input file is copied into
        ``inputs/``, or with ``link`` is left where it lies.

        Raises
        ------
        ProjectError
            If the name is not an item name, a deleted study of the name still has runs, a
            different file has an input's name, or the items written would resolve to another
            case than the one given.
        """
        return transfer.import_case(self._folder, self.inputs, case, name, link=link)

    def first_study(self, structure: str | Path, *, name: str | None = None) -> str:
        """Make a study from a structure file, in a project of no model and no study yet.

        The file is copied into ``inputs/``. The study is made of a molecular model of the file,
        whose point group is C*n* of its *n* protein chains, a continuum model of the defaults
        and the shipped ePNP-NS model in NaCl. The study and the first two models are named
        after the file, or ``name``. Return that name.

        Raises
        ------
        ProjectError
            If the project holds a model or a study, the file is absent or a PQR file, the name
            is not an item name or is a deleted study's whose runs are kept, or a different file
            has an input's name; nothing is then written.
        StructureInputError
            If the file is no structure file by its suffix, or does not read as one; nothing is
            then written.
        InvalidValueError
            If the file holds no protein chain; nothing is then written.
        """
        return first.first_study(self, structure, name=name)

    def export(self, destination: str | Path, *, store: bool = False) -> Path:
        """Copy the project, as readable files, to a missing or empty folder.

        Every input an item names is copied into the copy's ``inputs/`` at its path there, with
        the items that name a linked one rewritten. Each run's record, resolved case and manifest
        come with its results, each at its path in the report it belongs to, and the copied
        record names the copy's files, its case the copy's inputs; the store comes only with
        ``store``. The record of the actions that an assistant took goes with the copy as it is,
        and names each. The copy is written beside the destination and moved into place whole, so
        a refused or failed export leaves nothing.

        Raises
        ------
        ProjectError
            If an input is missing, two inputs take one path, or the destination holds files.
        """
        return transfer.export(self._folder, self.runs, destination, store=store)

    def problems(self) -> tuple[Problem, ...]:
        """Return each missing file, mismatched name, refused item and missing input."""
        return _problems.problems(self._folder, self.studies)

    def changes(self, kind: ItemKind, name: str) -> tuple[Change, ...]:
        """Return each value of an item away from its default, and each override of a study.

        A variant's changes are its differences from its parent, each ``default`` the parent's
        value. A correction that a physics model reads and leaves unset is listed as ``none``.
        """
        return _problems.changes(self._folder, self.studies, kind, name)

    def problems_since(
        self, stood: Sequence[Problem], kind: ItemKind, name: str, path: str
    ) -> tuple[Problem, ...]:
        """Return the problems that a change of one value of an item gave the project.

        A refusal that the change only made shorter, or that stood behind the value it put right,
        is not of its making.

        Parameters
        ----------
        stood
            What :meth:`problems` gave before the change.
        """
        now = self.problems()
        return _problems.caused(stood, now, item_reference(kind, name), path)

    def value(self, kind: ItemKind, name: str, path: str) -> JsonValue:
        """Return the value an item reads at a case path: its own, its source's, or the default.

        A study's is the one it runs with, and ``models.<kind>`` gives the model's name. A block of
        a model holds each field of its kind.

        Raises
        ------
        ProjectError
            If the path belongs to another kind of model, or it has no value and no default.
        CaseValidationError
            If the item is refused.
        UnknownCasePathError
            If the path names no field, or lies in a block that the study's case leaves out.
        """
        return _problems.value(self._folder, self.studies, kind, name, path)

    def reset(self, kind: ItemKind, name: str, path: str) -> None:
        """Remove a value from the item that sets it, so that it reads its default again.

        A correction that a physics model reads takes its validated value, written into the model.

        Raises
        ------
        ProjectError
            If no item sets the path.
        """
        _problems.reset(self._folder, self.studies, kind, name, path)
