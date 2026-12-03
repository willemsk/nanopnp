"""A workbench project: a plain folder of models, studies, inputs, runs and results (FR-32)."""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
from typing import TYPE_CHECKING, Any

from pydantic import JsonValue

from nanopnp.api.case import Case
from nanopnp.api.project import problems as _problems
from nanopnp.api.project import transfer
from nanopnp.api.project.folder import ProjectError, ProjectFolder
from nanopnp.api.project.inputs import ProjectInputs
from nanopnp.api.project.models import BUILD_UPTO, ProjectModels, own_outline
from nanopnp.api.project.problems import Problem
from nanopnp.api.project.runs import ProjectRuns, RunState
from nanopnp.api.project.storage import ProjectStorage
from nanopnp.api.project.studies import ProjectStudies, StudyValue
from nanopnp.api.project.window import ProjectWindow
from nanopnp.api.reproduce import Reproduction
from nanopnp.api.session import Session
from nanopnp.io.case import FieldValue
from nanopnp.io.defaults import Change
from nanopnp.io.models import ModelKind
from nanopnp.io.project import (
    FOLDERS,
    INPUTS_FOLDER,
    ComparisonFile,
    ItemKind,
    ProjectFile,
    ProjectFormatError,
    Suite,
    SuiteLayout,
    read_project,
)
from nanopnp.io.store import StaleEntry, StoreUsage

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.core.stages import CancelToken, Progress

__all__ = [
    "BUILD_UPTO",
    "Problem",
    "Project",
    "ProjectError",
    "ProjectInputs",
    "ProjectModels",
    "ProjectRuns",
    "ProjectStorage",
    "ProjectStudies",
    "ProjectWindow",
    "RunState",
    "StudyValue",
    "own_outline",
]


class Project:
    """A project folder, open: its items, inputs, runs and the store beside them.

    The folder is the truth. The project file indexes the items in it and holds the window's
    layout and no physics. Its parts are reached as attributes: :attr:`models`,
    :attr:`studies`, :attr:`runs`, :attr:`inputs`, :attr:`storage` and :attr:`window`.
    """

    def __init__(self, root: Path, document: ProjectFile) -> None:
        self._folder = ProjectFolder(root, document)
        self.models = ProjectModels(self._folder)
        """The molecular, continuum and physics models, and the cases built of them."""
        self.studies = ProjectStudies(self._folder)
        """The studies, each pairing one model of each kind."""
        self.runs = ProjectRuns(self._folder)
        """The runs and sweeps the studies recorded, and the comparisons between runs."""
        self.inputs = ProjectInputs(self._folder)
        """The input files the items read."""
        self.storage = ProjectStorage(self._folder, self.models)
        """The store: what the project keeps in it, its size and its clean-up."""
        self.window = ProjectWindow(self._folder)
        """The window's state: the item open, each suite's layout and the settings."""

    @property
    def root(self) -> Path:
        """The project folder."""
        return self._folder.root

    @property
    def name(self) -> str:
        """The project's name."""
        return self._folder.file.name

    @classmethod
    def create(cls, folder: str | Path, name: str | None = None) -> Project:
        """Create a project in a missing or empty folder.

        Raises
        ------
        ProjectError
            If the folder holds anything.
        """
        root = Path(folder).expanduser().resolve()
        if root.exists() and (not root.is_dir() or any(root.iterdir())):
            raise ProjectError(
                f"{root} is not empty. A project cannot be created in it. Use an empty folder."
            )
        root.mkdir(parents=True, exist_ok=True)
        for sub in (*FOLDERS.values(), INPUTS_FOLDER):
            (root / sub).mkdir(parents=True, exist_ok=True)
        document = ProjectFile(name=name if name is not None else root.name or "project")
        project = cls(root, document)
        project._folder.write()
        return project

    @classmethod
    def open(cls, folder: str | Path) -> Project:
        """Open a project folder; a file in an item folder the index lacks is appended to it.

        Raises
        ------
        ProjectError
            If the folder holds no project file of this release.
        """
        root = Path(folder).expanduser().resolve()
        try:
            document = read_project(root)
        except ProjectFormatError as error:
            raise ProjectError(
                error.message, case_paths=error.case_paths, file=error.file
            ) from None
        project = cls(root, document)
        if project._folder.index():
            project._folder.write()
        return project

    def items(self, kind: ItemKind) -> tuple[str, ...]:
        """Return the names of the indexed items of one kind."""
        return tuple(self._folder.names(kind))

    def path(self, kind: ItemKind, name: str) -> Path:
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
            If the name is not an item name, a different file has an input's name, or the items
            written would resolve to another case than the one given.
        """
        return transfer.import_case(self._folder, self.inputs, case, name, link=link)

    def export(self, destination: str | Path, *, store: bool = False) -> Path:
        """Copy the project, as readable files, to a missing or empty folder.

        Every input an item names is copied into the copy's ``inputs/`` at its path there, with
        the items that name a linked one rewritten. Each run's record, resolved case and manifest
        come with its results, each at its path in the report it belongs to, and the copied
        record names the copy's files; the store comes only with ``store``. The copy is written
        beside the destination and moved into place whole, so a refused or failed export leaves
        nothing.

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
        value.
        """
        return _problems.changes(self._folder, self.studies, kind, name)

    def reset(self, kind: ItemKind, name: str, path: str) -> None:
        """Remove a value from the item that sets it, so that it reads its default again.

        Raises
        ------
        ProjectError
            If no item sets the path.
        """
        _problems.reset(self._folder, self.studies, kind, name, path)

    # -- the calls that moved to a part, until their callers name the part -----

    @property
    def current(self) -> str | None:
        """Read ``window.current``."""
        return self.window.current

    @property
    def layout(self) -> Mapping[Suite, SuiteLayout]:
        """Read ``window.layout``."""
        return self.window.layout

    @property
    def settings(self) -> Mapping[str, JsonValue]:
        """Read ``window.settings``."""
        return self.window.settings

    def save_setting(self, identifier: str, value: JsonValue) -> None:
        """Call ``window.save_setting``."""
        self.window.save_setting(identifier, value)

    def open_item(self, item: str) -> None:
        """Call ``window.open_item``."""
        self.window.open_item(item)

    def save_layout(self, suite: Suite, layout: SuiteLayout) -> None:
        """Call ``window.save_layout``."""
        self.window.save_layout(suite, layout)

    def study(self, name: str) -> Case:
        """Call ``studies.case``."""
        return self.studies.case(name)

    def new_study(self, name: str, molecular: str, continuum: str, physics: str) -> Path:
        """Call ``studies.new``."""
        return self.studies.new(name, molecular, continuum, physics)

    def set_study_value(self, name: str, path: str, value: FieldValue) -> None:
        """Call ``studies.set_value``."""
        self.studies.set_value(name, path, value)

    def set_variable(
        self,
        name: str,
        variable: str,
        *,
        value: float | None = None,
        expression: str | None = None,
        unit: str = "dimensionless",
    ) -> None:
        """Call ``studies.set_variable``."""
        self.studies.set_variable(name, variable, value=value, expression=expression, unit=unit)

    def study_values(self, name: str) -> tuple[StudyValue, ...]:
        """Call ``studies.values``."""
        return self.studies.values(name)

    def sweeps(self, study: str) -> tuple[Path, ...]:
        """Call ``runs.sweeps``."""
        return self.runs.sweeps(study)

    def run_state(self, run: str | Path) -> RunState:
        """Call ``runs.state``."""
        return self.runs.state(run)

    def rebuild(
        self,
        run: str | Path,
        *,
        progress: Progress | None = None,
        cancel: CancelToken | None = None,
    ) -> Reproduction:
        """Call ``runs.rebuild``."""
        return self.runs.rebuild(run, progress=progress, cancel=cancel)

    def new_comparison(self, name: str, first: str | Path, second: str | Path) -> Path:
        """Call ``runs.new_comparison``."""
        return self.runs.new_comparison(name, first, second)

    def comparison(self, name: str) -> ComparisonFile:
        """Call ``runs.comparison``."""
        return self.runs.comparison(name)

    def set_comparison(self, name: str, **values: JsonValue) -> ComparisonFile:
        """Call ``runs.set_comparison``."""
        return self.runs.set_comparison(name, **values)

    def kept_artefacts(self, holding: frozenset[str] = frozenset()) -> frozenset[str]:
        """Call ``storage.kept``."""
        return self.storage.kept(holding)

    def store_usage(self, holding: frozenset[str] = frozenset()) -> StoreUsage:
        """Call ``storage.usage``."""
        return self.storage.usage(holding)

    def clean_store(
        self,
        *,
        everything: bool = False,
        cap_bytes: int | None = None,
        holding: frozenset[str] = frozenset(),
    ) -> tuple[StaleEntry, ...]:
        """Call ``storage.clean``."""
        return self.storage.clean(everything=everything, cap_bytes=cap_bytes, holding=holding)

    def add_input(self, path: str | Path, *, link: bool = False) -> Path:
        """Call ``inputs.add``."""
        return self.inputs.add(path, link=link)

    def linked(self) -> tuple[Path, ...]:
        """Call ``inputs.linked``."""
        return self.inputs.linked()

    def embed(self, path: str | Path) -> Path:
        """Call ``inputs.embed``."""
        return self.inputs.embed(path)

    def input_path(self, kind: ItemKind, target: Path) -> str:
        """Call ``inputs.path_for``."""
        return self.inputs.path_for(kind, target)

    def build_case(self, kind: ModelKind, name: str) -> Case:
        """Call ``models.build_case``."""
        return self.models.build_case(kind, name)

    def charge_case(self, name: str) -> Case:
        """Call ``models.charge_case``."""
        return self.models.charge_case(name)

    def molecular_for(self, name: str) -> str | None:
        """Call ``models.molecular_for``."""
        return self.models.molecular_for(name)

    def physics_case(self, name: str, study: str | None = None) -> Case:
        """Call ``models.physics_case``."""
        return self.models.physics_case(name, study)

    def choose_physics(self, name: str, model: str) -> dict[str, FieldValue | None]:
        """Call ``models.choose_physics``."""
        return self.models.choose_physics(name, model)

    def set_built_with(self, name: str, molecular: str | None) -> None:
        """Call ``models.set_built_with``."""
        self.models.set_built_with(name, molecular)

    def new_model(self, kind: ModelKind, name: str) -> Path:
        """Call ``models.new``."""
        return self.models.new(kind, name)

    def set_value(self, kind: ModelKind, name: str, path: str, value: FieldValue) -> None:
        """Call ``models.set_value``."""
        self.models.set_value(kind, name, path, value)

    def set_exposed(
        self,
        kind: ModelKind,
        name: str,
        path: str,
        on: bool,
        *,
        label: str | None = None,
        span: tuple[float, float] | None = None,
    ) -> None:
        """Call ``models.set_exposed``."""
        self.models.set_exposed(kind, name, path, on, label=label, span=span)

    def save_variant(
        self, parent: str, name: str, edits: list[dict[str, Any]], *, copy: bool = False
    ) -> Path:
        """Call ``models.save_variant``."""
        return self.models.save_variant(parent, name, edits, copy=copy)

    def derive_model(
        self, kind: ModelKind, parent: str, name: str, values: Mapping[str, FieldValue | None]
    ) -> Path:
        """Call ``models.derive``."""
        return self.models.derive(kind, parent, name, values)
