"""The workbench project file, its folders and the names its items are referred to by."""

from __future__ import annotations

import re
from collections.abc import Mapping
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, model_validator

from nanopnp.core.errors import EXIT_CASE, InvalidValueError, NanopnpError
from nanopnp.io.case import said
from nanopnp.io.store import atomic_write_bytes

PROJECT_SCHEMA = "nanopnp/project/v0.9"

UPGRADED_SCHEMAS: tuple[str, ...] = ("nanopnp/project/v0.6",)
"""The earlier project files read as their upgrade: each holds no ``workspace``."""

PROJECT_FILENAME = "nanopnp-project.yaml"

ITEM_NAME = r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$"
"""What an item's name may be: it is the item's file stem."""

ItemKind = Literal["molecular", "continuum", "physics", "study", "comparison"]

ITEM_KINDS: tuple[ItemKind, ...] = ("molecular", "continuum", "physics", "study", "comparison")

FOLDERS: dict[ItemKind, str] = {
    "molecular": "models/molecular",
    "continuum": "models/continuum",
    "physics": "models/physics",
    "study": "studies",
    "comparison": "comparisons",
}
"""The folder of each kind of item, beside the project file."""

INPUTS_FOLDER = "inputs"

RUNS_FOLDER = "runs"

SWEEPS_FOLDER = "sweeps"

STORE_FOLDER = "store"

Suite = Literal["molecular", "meso", "continuum", "physics", "study", "analysis"]

SUITES: tuple[Suite, ...] = ("molecular", "meso", "continuum", "physics", "study", "analysis")

ITEM_SUITES: dict[ItemKind, Suite] = {
    "molecular": "molecular",
    "continuum": "continuum",
    "physics": "physics",
    "study": "study",
    "comparison": "analysis",
}
"""The suite an item of each kind opens in; Meso edits a continuum model too, over its molecule."""


class ProjectFormatError(NanopnpError):
    """A project file is not a project file of this release."""

    exit_code = EXIT_CASE


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


RAIL_PX_LIMITS = (160, 480)
"""The narrowest and widest project rail, in pixels."""

BOTTOM_PX_LIMITS = (120, 560)
"""The lowest and highest bottom panel, in pixels."""


class SuiteLayout(_Strict):
    """How one suite's window is divided, in pixels, saved with the project."""

    rail_px: int = Field(default=240, ge=RAIL_PX_LIMITS[0], le=RAIL_PX_LIMITS[1])
    bottom_px: int = Field(default=220, ge=BOTTOM_PX_LIMITS[0], le=BOTTOM_PX_LIMITS[1])
    rail_folded: bool = False
    bottom_folded: bool = True

    @model_validator(mode="before")
    @classmethod
    def _drop_percentages(cls, data: object) -> object:
        # An earlier release saved the sizes in percent of the window; they restart at the defaults.
        if isinstance(data, Mapping):
            return {k: v for k, v in data.items() if k not in ("rail_percent", "bottom_percent")}
        return data


PROPERTIES_PX_LIMITS = (200, 560)
"""The narrowest and widest properties pane of the rebuilt workbench, in pixels."""

BottomTab = Literal["queue", "log", "problems", "changes", "probes", "quantities", "cut-values"]
"""The bottom panel's tab shown: the frame's four, or one of Analysis's three tables."""


class FrameSizes(_Strict):
    """The rebuilt workbench's frame: each side's size in pixels, the folds, the bottom's tab."""

    rail_px: int = Field(default=188, ge=RAIL_PX_LIMITS[0], le=RAIL_PX_LIMITS[1])
    bottom_px: int = Field(default=280, ge=BOTTOM_PX_LIMITS[0], le=BOTTOM_PX_LIMITS[1])
    properties_px: int = Field(default=230, ge=PROPERTIES_PX_LIMITS[0], le=PROPERTIES_PX_LIMITS[1])
    rail_folded: bool = False
    properties_folded: bool = False
    bottom_folded: bool = True
    focus: bool = False
    bottom_tab: BottomTab = "queue"


class DockTabs(_Strict):
    """One tab area of the dock: its views' ids in order, and the index of the one shown."""

    tabs: list[str] = Field(min_length=1)
    current: int = Field(default=0, ge=0)

    @model_validator(mode="after")
    def _shown(self) -> DockTabs:
        if self.current >= len(self.tabs):
            raise ValueError(
                f"The current tab is {self.current}. The area holds {len(self.tabs)} tabs."
            )
        return self


class DockSplit(_Strict):
    """One split of the dock: its areas side by side or stacked, and the share each takes."""

    split: Literal["horizontal", "vertical"]
    children: list[DockTabs | DockSplit] = Field(min_length=1)
    sizes: list[float]

    @model_validator(mode="after")
    def _shared(self) -> DockSplit:
        if len(self.sizes) != len(self.children) or any(size < 0 for size in self.sizes):
            raise ValueError("A split's sizes hold one share, at least 0, for each child.")
        return self


class Workspace(_Strict):
    """The rebuilt workbench's layout, saved with the project: the frame, the suite, each dock.

    Parameters
    ----------
    suite
        The suite shown; None where the workbench's first is.
    dock
        Each suite's areas by the ids of the views in them, by suite id; a suite with no view
        is absent.
    """

    frame: FrameSizes = Field(default_factory=FrameSizes)
    suite: str | None = None
    dock: dict[str, DockTabs | DockSplit] = Field(default_factory=dict)


class Library(_Strict):
    """The names of a project's items, by kind; the folder is the truth."""

    molecular: list[str] = Field(default_factory=list)
    continuum: list[str] = Field(default_factory=list)
    physics: list[str] = Field(default_factory=list)
    studies: list[str] = Field(default_factory=list)
    comparisons: list[str] = Field(default_factory=list)


LIBRARY_FIELDS: dict[ItemKind, str] = {
    "molecular": "molecular",
    "continuum": "continuum",
    "physics": "physics",
    "study": "studies",
    "comparison": "comparisons",
}


class ProjectFile(_Strict):
    """The project file: names, the layouts, the project's settings and build pairs, and no physics.

    The workbench checks ``settings`` against its declared list; this file only carries them.
    """

    schema_: str = Field(default=PROJECT_SCHEMA, alias="schema")
    name: str
    library: Library = Field(default_factory=Library)
    open: list[str] = Field(default_factory=list)
    current: str | None = None
    layout: dict[Suite, SuiteLayout] = Field(default_factory=dict)
    workspace: Workspace = Field(default_factory=Workspace)
    settings: dict[str, JsonValue] = Field(default_factory=dict)
    built_with: dict[str, str] = Field(default_factory=dict)
    """The molecular model each continuum model is built alone over, where one was chosen."""
    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    def names(self, kind: ItemKind) -> list[str]:
        """Return the indexed names of one kind."""
        found: list[str] = getattr(self.library, LIBRARY_FIELDS[kind])
        return found


COMPARISON_SCHEMA = "nanopnp/comparison/v0.6"

ComparisonView = Literal["difference", "maps", "mirrored", "mesh"]

COMPARISON_VIEWS: tuple[ComparisonView, ...] = ("difference", "maps", "mirrored", "mesh")
"""The difference over the fluids' overlap, the two maps side by side, the two as one map mirrored
about the axis, the two fields in 3D."""


class ComparisonFile(_Strict):
    """A comparison: two runs, the quantity drawn and how, and no physics.

    Parameters
    ----------
    runs
        The two run folders, relative to the project, first then second.
    colour_map
        A colour map's name; None takes the default.
    range
        The colour scale's fixed ``(low, high)`` in SI; None spans the values drawn.
    """

    schema_: str = Field(default=COMPARISON_SCHEMA, alias="schema")
    name: str
    runs: tuple[str, str]
    quantity: str = "potential"
    view: ComparisonView = "difference"
    colour_map: str | None = None
    range: tuple[float, float] | None = None
    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    @model_validator(mode="after")
    def _checked(self) -> ComparisonFile:
        if self.schema_ != COMPARISON_SCHEMA:
            raise ValueError(f"The schema must be {COMPARISON_SCHEMA!r}. It is {self.schema_!r}.")
        for run in self.runs:
            if Path(run).is_absolute() or ".." in Path(run).parts:
                raise ValueError(f"A run is named relative to the project. {run!r} is not.")
        if self.range is not None and not self.range[0] < self.range[1]:
            low, high = self.range
            raise ValueError(f"A range runs from low to high: low < high. It is {low} to {high}.")
        return self


def valid_name(name: str) -> bool:
    """Return whether ``name`` may name an item."""
    return re.fullmatch(ITEM_NAME, name) is not None


def read_project(folder: str | Path) -> ProjectFile:
    """Read the project file of ``folder``; ProjectFormatError if it is not one.

    A file of :data:`UPGRADED_SCHEMAS` reads as this release's, which the next save writes.
    """
    path = Path(folder) / PROJECT_FILENAME
    if not path.is_file():
        raise ProjectFormatError(f"{folder} holds no {PROJECT_FILENAME}. It is not a project.")
    try:
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as error:
        raise ProjectFormatError(
            f"The file cannot be read as YAML: {error}", file=str(path)
        ) from None
    if not isinstance(raw, Mapping):
        raise ProjectFormatError("A project file must be a YAML mapping.", file=str(path))
    if raw.get("schema") in UPGRADED_SCHEMAS:
        raw = {**raw, "schema": PROJECT_SCHEMA}
    if raw.get("schema") != PROJECT_SCHEMA:
        raise ProjectFormatError(
            f"The schema must be {PROJECT_SCHEMA!r}. It is {raw.get('schema')!r}.",
            file=str(path),
        )
    try:
        return ProjectFile.model_validate(raw)
    except ValidationError as error:
        first = error.errors()[0]
        where = ".".join(str(part) for part in first["loc"])
        raise ProjectFormatError(f"{where}: {said(first)}", file=str(path)) from None


def write_project(folder: str | Path, project: ProjectFile) -> Path:
    """Write the project file of ``folder`` atomically, and return its path."""
    target = Path(folder) / PROJECT_FILENAME
    target.parent.mkdir(parents=True, exist_ok=True)
    text = yaml.safe_dump(project.model_dump(by_alias=True, mode="json"), sort_keys=False)
    atomic_write_bytes(target, text.encode("utf-8"))
    return target


def item_reference(kind: ItemKind, name: str) -> str:
    """Return an item as the project file writes it: ``<kind>/<name>``."""
    return f"{kind}/{name}"


def split_reference(reference: str) -> tuple[ItemKind, str]:
    """Return the kind and name of ``<kind>/<name>``; InvalidValueError if it is neither."""
    kind, _, name = reference.partition("/")
    if kind not in ITEM_KINDS or not name:
        raise InvalidValueError(
            f"{reference!r} is not of the form <kind>/<name>. The kind must be one of: "
            f"{', '.join(ITEM_KINDS)}."
        )
    return kind, name
