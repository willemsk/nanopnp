"""The workbench project file, its folders and the names its items are referred to by."""

from __future__ import annotations

import logging
import re
import threading
import time
from collections.abc import Iterator, Mapping
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path
from typing import IO, Annotated, Any, Literal, TypeGuard
from uuid import uuid4

import yaml
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    JsonValue,
    SerializerFunctionWrapHandler,
    ValidationError,
    field_validator,
    model_serializer,
    model_validator,
)

from nanopnp.core.documents import load_yaml
from nanopnp.core.errors import EXIT_CASE, InvalidValueError, NanopnpError, RuledValueError
from nanopnp.io.case import said
from nanopnp.io.store import LOCKS, _lock, _unlock, atomic_write_bytes

logger = logging.getLogger(__name__)

PROJECT_SCHEMA = "nanopnp/project/v0.9"

UPGRADED_SCHEMAS: tuple[str, ...] = ("nanopnp/project/v0.6",)
"""The earlier project files read as their upgrade: each holds no ``workspace``."""

RETIRED_KEYS: tuple[str, ...] = ("layout",)
"""The project file's keys an earlier release wrote, dropped as the file is read."""

PROJECT_FILENAME = "nanopnp-project.yaml"

# The models' renames, beside the project file, by which a run's recorded model is found again.
RENAMES_FILENAME = "renames.yaml"

ITEM_NAME = r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$"
"""What an item's name may be: it is the item's file stem."""

NAME_HINT = "Use at most 64 letters, digits, '.', '_' or '-'. Start with a letter or a digit."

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

PLUGINS_FOLDER = "plugins"
"""The folder of the plugins' items; a kind ``<plugin>:<noun>``'s are in ``<plugin>/<noun>/``."""

PLUGIN_KIND = r"^([a-z][a-z0-9-]*):([a-z][a-z0-9-]*)$"
"""What a plugin's kind of item is: ``<plugin>:<noun>``."""

INPUTS_FOLDER = "inputs"

NOTEBOOKS_FOLDER = "notebooks"
"""The folder of the notebooks the workbench writes, each a Marimo app beside the project file."""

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


class ProjectBusyError(NanopnpError):
    """Another program held a project's lock for longer than a change of it takes."""

    exit_code = EXIT_CASE


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


RAIL_PX_LIMITS = (160, 480)
"""The narrowest and widest project rail, in pixels."""

BOTTOM_PX_LIMITS = (120, 560)
"""The lowest and highest bottom panel, in pixels."""

PROPERTIES_PX_LIMITS = (200, 560)
"""The narrowest and widest properties pane of the rebuilt workbench, in pixels."""

BOTTOM_TAB = r"^[a-z][a-z0-9-]*(:[\w-]+)?$"
"""The bottom panel's tab shown: the frame's `queue`, `log`, `problems` or `changes`, or a plugin's
`<plugin>:<noun>`."""


class FrameSizes(_Strict):
    """The rebuilt workbench's frame: each side's size in pixels, the folds, the bottom's tab."""

    rail_px: int = Field(default=188, ge=RAIL_PX_LIMITS[0], le=RAIL_PX_LIMITS[1])
    bottom_px: int = Field(default=280, ge=BOTTOM_PX_LIMITS[0], le=BOTTOM_PX_LIMITS[1])
    properties_px: int = Field(default=230, ge=PROPERTIES_PX_LIMITS[0], le=PROPERTIES_PX_LIMITS[1])
    rail_folded: bool = False
    properties_folded: bool = False
    bottom_folded: bool = True
    focus: bool = False
    bottom_tab: str = Field(default="queue", max_length=64, pattern=BOTTOM_TAB)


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
    """The names of a project's items, by kind; the folder is the truth.

    ``plugins`` holds the names of the plugins' items by kind, ``<plugin>:<noun>``, whether or
    not the plugin is installed; a kind with none is not written.
    """

    molecular: list[str] = Field(default_factory=list)
    continuum: list[str] = Field(default_factory=list)
    physics: list[str] = Field(default_factory=list)
    studies: list[str] = Field(default_factory=list)
    comparisons: list[str] = Field(default_factory=list)
    plugins: dict[str, list[str]] = Field(default_factory=dict)

    @field_validator("molecular", "continuum", "physics", "studies", "comparisons")
    @classmethod
    def _names(cls, value: list[str]) -> list[str]:
        # A name is a file's stem, so one such as ``../../notes`` in a project received from
        # someone else would have an export write, and a deletion remove, a file outside it.
        for name in value:
            if not valid_name(name):
                raise RuledValueError(f"{name!r} is not an item name. {NAME_HINT}", rule=("FR-32",))
        return value

    @field_validator("plugins")
    @classmethod
    def _kinds(cls, value: dict[str, list[str]]) -> dict[str, list[str]]:
        for kind, names in value.items():
            if not is_plugin_kind(kind):
                raise ValueError(f"A plugin's kind of item is <plugin>:<noun>. It is {kind!r}.")
            cls._names(names)
        return value

    @model_serializer(mode="wrap")
    def _written(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        # A kind with no item is not written, so a project with no plugin's item keeps its file.
        written: dict[str, Any] = handler(self)
        kept = {kind: names for kind, names in written.get("plugins", {}).items() if names}
        if kept:
            written["plugins"] = kept
        else:
            written.pop("plugins", None)
        return written


LIBRARY_FIELDS: dict[ItemKind, str] = {
    "molecular": "molecular",
    "continuum": "continuum",
    "physics": "physics",
    "study": "studies",
    "comparison": "comparisons",
}


MAX_LAYERS = 8
"""The most layers one molecular model draws its structure in."""

LayerDraws = Literal["all", "chain", "charged", "tool", "named"]

LayerStyle = Literal["cartoon", "backbone", "putty", "ball_and_stick", "spacefill", "surface"]

LayerColour = Literal["tool", "chain", "charge", "changed", "variation", "one"]


class Layer(_Strict):
    """One layer of a molecular model's structure: a part of it, in a style, colour and opacity.

    Parameters
    ----------
    draws
        Everything, one chain, the charged residues, the tool's residues, or residues named.
    of
        The chain, for ``chain``, or the residues named, for ``named``, such as ``GLU 57, 60-64``.
    colour
        As the tool colours, by chain, by residue charge, the changed residues, the variation
        over the frames, or ``one``, the colour ``tint``.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    draws: LayerDraws = "all"
    of: str = Field(default="", max_length=256)
    style: LayerStyle = "cartoon"
    colour: LayerColour = "tool"
    tint: str = Field(default="#b9bcc2", pattern=r"^#[0-9a-fA-F]{6}$")
    opacity: float = Field(default=1.0, ge=0.1, le=1.0)


LayerList = Annotated[list[Layer], Field(min_length=1, max_length=MAX_LAYERS)]


class ProjectFile(_Strict):
    """The project file: names, the window, the project's settings and build pairs, and no physics.

    The workbench checks ``settings`` against its declared list; this file only carries them.
    """

    schema_: str = Field(default=PROJECT_SCHEMA, alias="schema")
    name: str
    library: Library = Field(default_factory=Library)
    open: list[str] = Field(default_factory=list)
    current: str | None = None
    workspace: Workspace = Field(default_factory=Workspace)
    settings: dict[str, JsonValue] = Field(default_factory=dict)
    built_with: dict[str, str] = Field(default_factory=dict)
    """The molecular model each continuum model is built alone over, where one was chosen."""
    layers: dict[str, LayerList] = Field(default_factory=dict)
    """Each molecular model's layers, where they were set; one cartoon of everything elsewhere."""
    deleted: list[str] = Field(default_factory=list)
    """Each study that is gone while runs of its own are kept, written only where there is one."""
    identity: str | None = None
    """What tells the project from another made in its folder; None in a file made without one."""
    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    @field_validator("deleted")
    @classmethod
    def _studies(cls, value: list[str]) -> list[str]:
        # A clean-up removes the folders these names lead to, so none may lead out of the project.
        return Library._names(value)

    @model_serializer(mode="wrap")
    def _without_unset(self, write: SerializerFunctionWrapHandler) -> dict[str, Any]:
        written: dict[str, Any] = write(self)
        for key in ("deleted", "identity"):
            if not getattr(self, key):
                written.pop(key, None)
        return written

    def names(self, kind: str) -> list[str]:
        """Return the indexed names of one kind, the library's or a plugin's.

        Raises
        ------
        InvalidValueError
            If ``kind`` is neither.
        """
        if is_own_kind(kind):
            found: list[str] = getattr(self.library, LIBRARY_FIELDS[kind])
            return found
        if is_plugin_kind(kind):
            return self.library.plugins.setdefault(kind, [])
        raise InvalidValueError(_kind_refused(kind))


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


def is_own_kind(kind: str) -> TypeGuard[ItemKind]:
    """Return whether ``kind`` is one of the library's own kinds of item."""
    return kind in ITEM_KINDS


def is_plugin_kind(kind: str) -> bool:
    """Return whether ``kind`` is written as a plugin's kind of item, ``<plugin>:<noun>``."""
    return re.fullmatch(PLUGIN_KIND, kind) is not None


def item_folder(kind: str) -> str:
    """Return the folder of a kind's items, relative to the project.

    Raises
    ------
    InvalidValueError
        If ``kind`` is neither the library's nor a plugin's.
    """
    if is_own_kind(kind):
        return FOLDERS[kind]
    found = re.fullmatch(PLUGIN_KIND, kind)
    if found is None:
        raise InvalidValueError(_kind_refused(kind))
    return f"{PLUGINS_FOLDER}/{found[1]}/{found[2]}"


def in_item_folder(kind: str, path: Path) -> bool:
    """Return whether ``path`` stands, by its name alone, where a project keeps its ``kind``."""
    place = Path(item_folder(kind)).parts
    return path.parent.parts[-len(place) :] == place


def valid_name(name: str) -> bool:
    """Return whether ``name`` may name an item."""
    return re.fullmatch(ITEM_NAME, name) is not None


def new_identity() -> str:
    """Return the identity of a project made now: a random hexadecimal string."""
    return uuid4().hex


def read_project(folder: str | Path) -> ProjectFile:
    """Read the project file of ``folder``; ProjectFormatError if it is not one.

    A file of :data:`UPGRADED_SCHEMAS` reads as this release's, which the next save writes; a key
    of :data:`RETIRED_KEYS` is dropped.
    """
    path = Path(folder) / PROJECT_FILENAME
    if not path.is_file():
        raise ProjectFormatError(f"{folder} holds no {PROJECT_FILENAME}. It is not a project.")
    try:
        raw = load_yaml(path.read_text(encoding="utf-8"))
    except UnicodeDecodeError as error:
        raise ProjectFormatError(f"The file is not UTF-8 text: {error}", file=str(path)) from None
    except yaml.YAMLError as error:
        raise ProjectFormatError(
            f"The file cannot be read as YAML: {error}", file=str(path)
        ) from None
    if not isinstance(raw, Mapping):
        raise ProjectFormatError("A project file must be a YAML mapping.", file=str(path))
    raw = {key: value for key, value in raw.items() if key not in RETIRED_KEYS}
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


LOCK_WAIT_S = 10.0
"""How long a change of a project waits for another program's; a change takes a fraction of a
second."""

_LOCK_POLL_S = 0.02

LOCK_NAME = "project"
"""The project's lock file, beside the store's own locks."""


@dataclass
class _Turn:
    # One project's lock in this process: the thread that holds it may take it again.
    lock: threading.RLock = field(default_factory=threading.RLock)
    depth: int = 0
    handle: IO[bytes] | None = None


_TURNS: dict[Path, _Turn] = {}
_TURNS_GUARD = threading.Lock()


@contextmanager
def project_lock(folder: str | Path) -> Iterator[None]:
    """Hold a project for one short change of its files: no other program or thread changes it.

    The thread that holds the lock may take it again. The operating system frees the lock of a
    program that ends or is killed. Where the folder cannot be written or its file system has no
    locks, the change goes on without one.

    Raises
    ------
    ProjectBusyError
        If another program holds the lock for longer than :data:`LOCK_WAIT_S`.
    """
    root = Path(folder).resolve()
    with _TURNS_GUARD:
        turn = _TURNS.setdefault(root, _Turn())
    with turn.lock:
        if turn.depth == 0:
            turn.handle = _taken(root)
        turn.depth += 1
        try:
            yield
        finally:
            turn.depth -= 1
            if turn.depth == 0 and turn.handle is not None:
                handle, turn.handle = turn.handle, None
                _unlock(handle)
                handle.close()


def _taken(root: Path) -> IO[bytes] | None:
    if not root.is_dir():
        return None
    # Beside the store's own lock, which a walk holds for as long as it runs: a change of the
    # project waits for no walk.
    locks = root / STORE_FOLDER / LOCKS
    try:
        locks.mkdir(parents=True, exist_ok=True)
        handle = (locks / LOCK_NAME).open("a+b")
    except OSError as error:
        logger.debug("The project at %s takes no lock: %s", root, error)
        return None
    until = time.monotonic() + LOCK_WAIT_S
    try:
        while not _lock(handle, blocking=False):
            if time.monotonic() >= until:
                raise ProjectBusyError(
                    f"Another program has been changing the project for {LOCK_WAIT_S:g} s, so "
                    "nothing is saved. Try again. If this goes on, look for a stopped program that "
                    "has the project open.",
                    file=str(root),
                    rule=("FR-32",),
                )
            time.sleep(_LOCK_POLL_S)
    except OSError as error:
        handle.close()
        logger.debug("The project at %s takes no lock: %s", root, error)
        return None
    except BaseException:
        handle.close()
        raise
    return handle


def item_reference(kind: str, name: str) -> str:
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


def split_item(reference: str) -> tuple[str, str]:
    """Return the kind and name of ``<kind>/<name>``, the kind the library's or a plugin's.

    Raises
    ------
    InvalidValueError
        If the reference is neither.
    """
    kind, _, name = reference.partition("/")
    if not (is_own_kind(kind) or is_plugin_kind(kind)) or not name:
        raise InvalidValueError(
            f"{reference!r} is not of the form <kind>/<name>. The kind must be one of: "
            f"{', '.join(ITEM_KINDS)}, or a plugin's, <plugin>:<noun>."
        )
    return kind, name


def _kind_refused(kind: str) -> str:
    return (
        f"{kind!r} is no kind of item. A kind is one of: {', '.join(ITEM_KINDS)}, or a "
        "plugin's, <plugin>:<noun>."
    )
