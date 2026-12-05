"""The workbench project file, its folders and the names its items are referred to by."""

from __future__ import annotations

import re
from collections.abc import Mapping
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, model_validator

from nanopnp.core.errors import EXIT_CASE, InvalidValueError, NanopnpError
from nanopnp.io.store import atomic_write_bytes

PROJECT_SCHEMA = "nanopnp/project/v0.6"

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
    """The project file: names, a layout, the project's settings and build pairs, and no physics.

    The workbench checks ``settings`` against its declared list; this file only carries them.
    """

    schema_: str = Field(default=PROJECT_SCHEMA, alias="schema")
    name: str
    library: Library = Field(default_factory=Library)
    open: list[str] = Field(default_factory=list)
    current: str | None = None
    layout: dict[Suite, SuiteLayout] = Field(default_factory=dict)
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
            raise ValueError(f"A range runs from low to high. {list(self.range)} does not.")
        return self


def valid_name(name: str) -> bool:
    """Return whether ``name`` may name an item."""
    return re.fullmatch(ITEM_NAME, name) is not None


def read_project(folder: str | Path) -> ProjectFile:
    """Read the project file of ``folder``; ProjectFormatError if it is not one."""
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
        raise ProjectFormatError(f"{where}: {first['msg']}", file=str(path)) from None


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
