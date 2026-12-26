"""A project folder's state: its index, its item files and its store."""

from __future__ import annotations

import copy
import json
import logging
import threading
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from contextlib import contextmanager, suppress
from functools import wraps
from pathlib import Path
from typing import Any, Concatenate, Protocol

import yaml
from pydantic import ValidationError

from nanopnp.core.documents import load_yaml
from nanopnp.core.errors import EXIT_CASE, NanopnpError
from nanopnp.io.case import CaseValidationError, said
from nanopnp.io.models import MODEL_KINDS, ModelKind
from nanopnp.io.project import (
    FOLDERS,
    INPUTS_FOLDER,
    ITEM_KINDS,
    LOCK_NAME,
    NAME_HINT,
    PLUGINS_FOLDER,
    PROJECT_FILENAME,
    RENAMES_FILENAME,
    RUNS_FOLDER,
    STORE_FOLDER,
    SWEEPS_FOLDER,
    ItemKind,
    ProjectBusyError,
    ProjectFile,
    ProjectFormatError,
    is_plugin_kind,
    item_folder,
    new_identity,
    project_lock,
    read_project,
    valid_name,
    write_project,
)
from nanopnp.io.store import LOCKS, Store, atomic_write_bytes

__all__ = ["ProjectError", "ProjectFolder"]

logger = logging.getLogger(__name__)


class ProjectError(NanopnpError):
    """A project could not be created, opened, changed or exported."""

    exit_code = EXIT_CASE


class ProjectFolder:
    """A project folder and its index, which every part of an open project reads and writes.

    Parameters
    ----------
    root
        The project folder.
    file
        The project file as read; the parts change it only inside :meth:`changing`.
    """

    def __init__(self, root: Path, file: ProjectFile) -> None:
        self.root = root
        self.file = file
        self.outside = False
        """Whether a change took in what another program saved since the last :meth:`reload`."""
        self._changes = 0
        self._gone: list[Path] = []
        self._reading = threading.RLock()

    def path(self, kind: str, name: str) -> Path:
        """Return where an item's file is, whether or not it exists.

        Raises
        ------
        ProjectError
            If ``name`` is no item name, which could lead out of the project.
        """
        if not valid_name(name):
            raise ProjectError(f"{name!r} is not an item name. {NAME_HINT}", rule=("FR-32",))
        return self.root / item_folder(kind) / f"{name}.yaml"

    def names(self, kind: str) -> list[str]:
        """Return the index's list of the items of one kind, changed only in :meth:`changing`."""
        return self.file.names(kind)

    def store(self) -> Store:
        """Return the project's store, with its runs and sweeps."""
        return Store(
            self.root / STORE_FOLDER,
            runs=self.root / RUNS_FOLDER,
            sweeps=self.root / SWEEPS_FOLDER,
        )

    @contextmanager
    def locked(self) -> Iterator[None]:
        """Hold the project for a change of its files, so that no other program changes it.

        Raises
        ------
        ProjectError
            If another program has held it for too long.
        """
        try:
            with project_lock(self.root):
                yield
        except ProjectBusyError as error:
            raise ProjectError(error.message, file=error.file, rule=error.rule) from None

    @contextmanager
    def changing(self) -> Iterator[ProjectFile]:
        """Hold the project, read its file again and yield it; save it where it was changed.

        What another program saved since this object read the file is kept: the change is made
        to the file as it is now. A change that raises leaves the file, on the disk and as this
        object holds it. A change inside another is saved with the outer one.

        Raises
        ------
        ProjectError
            If the file does not read, which nothing then replaces, or another program has held
            the project for too long.
        """
        with self.locked(), self._reading:
            outer = self._changes == 0
            if outer:
                self._read_again()
            before = self.file.model_copy(deep=True)
            self._changes += 1
            try:
                yield self.file
                if outer and _dumped(self.file) != _dumped(before):
                    write_project(self.root, self.file)
            except BaseException:
                self.file = before
                if outer:
                    self._gone.clear()
                raise
            finally:
                self._changes -= 1
            if outer:
                gone, self._gone = self._gone, []
                for path in gone:
                    path.unlink(missing_ok=True)

    def gone(self, path: Path) -> None:
        """Delete a file once the change under way is saved, so that no index names a missing one.

        Several files go in the order they were given. The project is held until they are gone, so
        no other change indexes one again.
        """
        self._gone.append(path)

    def reload(self) -> None:
        """Read the project file again, after a change of this object that is under way.

        Raises
        ------
        ProjectError
            If the folder no longer holds a project file of this release.
        """
        with self._reading:
            self.file = read_file(self.root)
            self.outside = False

    def _read_again(self) -> None:
        try:
            found = read_project(self.root)
        except ProjectFormatError as error:
            raise ProjectError(
                "The project file does not read, so the change is not saved. Repair the file "
                f"first. {error.message}",
                file=error.file or str(self.root / PROJECT_FILENAME),
                rule=("FR-32",),
            ) from None
        if _dumped(found) != _dumped(self.file):
            self.outside = True
            self.file = found

    def plugin_kinds(self) -> list[str]:
        """Return each plugin's kind the index names or a folder holds, whether or not installed."""
        found = list(self.file.library.plugins)
        place = self.root / PLUGINS_FOLDER
        for folder in sorted(place.glob("*/*")) if place.is_dir() else ():
            kind = f"{folder.parent.name}:{folder.name}"
            if folder.is_dir() and is_plugin_kind(kind) and kind not in found:
                found.append(kind)
        return found

    def index(self) -> None:
        """Append each item file the index lacks to it, reading nothing again where it lacks none.

        A plugin's item is indexed whether or not the plugin is installed.
        """
        if self._unindexed():
            with self.changing() as file:
                for kind, name in self._unindexed():
                    file.names(kind).append(name)

    def _unindexed(self) -> list[tuple[str, str]]:
        found: list[tuple[str, str]] = []
        for kind in (*ITEM_KINDS, *self.plugin_kinds()):
            files = [
                file.stem
                for file in sorted((self.root / item_folder(kind)).glob("*.yaml"))
                if valid_name(file.stem)
            ]
            if files:
                indexed = self.file.names(kind)
                found += [(kind, name) for name in files if name not in indexed]
        return found

    def bodies(self) -> list[tuple[ItemKind, str, dict[str, Any]]]:
        """Return each model's and each study's file as read, with its kind and name."""
        found: list[tuple[ItemKind, str, dict[str, Any]]] = []
        kinds: tuple[ItemKind, ...] = (*MODEL_KINDS, "study")
        for kind in kinds:
            for name in self.file.names(kind):
                location = self.path(kind, name)
                if location.is_file():
                    found.append((kind, name, _body(location)))
        return found

    def put_item(self, kind: str, name: str, body: Mapping[str, Any], written: list[Path]) -> None:
        """Write an item unless the same file is there, adding the file written to ``written``.

        Raises
        ------
        ProjectError
            If a different file has the item's name.
        """
        location = self.path(kind, name)
        if location.is_file():
            if location.read_text(encoding="utf-8") != _text(body):
                raise ProjectError(f"The project already holds a different {kind} {name!r}.")
            return
        written.append(self.write_item(kind, name, body))

    def write_item(self, kind: str, name: str, body: Mapping[str, Any]) -> Path:
        """Write an item's file and index it; return the file.

        The file is replaced whole, so that a reader never finds it half written.
        """
        location = self.path(kind, name)
        with self.changing():
            location.parent.mkdir(parents=True, exist_ok=True)
            atomic_write_bytes(location, _text(body).encode("utf-8"))
            self.add_to_index(kind, name)
        return location

    def note_rename(self, kind: ModelKind, old: str, new: str) -> None:
        """Append a model's rename to the project's ``renames.yaml``, which no undo rewrites.

        Raises
        ------
        ProjectError
            If the file of the renames cannot be read; it is left as it is.
        """
        location = self.root / RENAMES_FILENAME
        try:
            held = _renames(location)
        except (OSError, ValueError, yaml.YAMLError):
            held = None
        if held is None:
            raise ProjectError(
                f"{RENAMES_FILENAME} cannot be read as the list of the project's renamed "
                "models. Repair or remove the file first.",
                file=str(location),
            )
        text = yaml.safe_dump([*held, {"kind": kind, "from": old, "to": new}], sort_keys=False)
        atomic_write_bytes(location, text.encode("utf-8"))

    def now_named(self, kind: ModelKind, name: str) -> str | None:
        """Return the held model that a name a run recorded stands for now, or None.

        It is the model of that name where the project holds one; else the first held one that
        the renames lead to from it, forwards; else the nearest they lead to either way, as
        after a rename was undone.
        """
        held = {other for other in self.names(kind) if self.path(kind, other).is_file()}
        if name in held:
            return name
        try:
            noted = _renames(self.root / RENAMES_FILENAME) or []
        except (OSError, ValueError, yaml.YAMLError):
            return None
        forwards = [(entry["from"], entry["to"]) for entry in noted if entry.get("kind") == kind]
        either = [*forwards, *((after, before) for before, after in forwards)]
        return _reached(name, forwards, held) or _reached(name, either, held)

    def add_to_index(self, kind: str, name: str) -> None:
        """Append an item to the index where it lacks it."""
        with self.changing() as file:
            names = file.names(kind)
            if name not in names:
                names.append(name)

    def sweep_file(self, study: str) -> Path:
        """Return the file a study's sweep is kept in, whether or not it exists."""
        return self.root / SWEEPS_FOLDER / f"{study}.sweep.yaml"

    def resolved(self, kind: str, value: str) -> Path:
        """Return the file an item of ``kind`` names by ``value``."""
        path = Path(value)
        return (
            path.resolve()
            if path.is_absolute()
            else (self.root / item_folder(kind) / path).resolve()
        )

    def free_name(self, kind: str, name: str, noun: str | None = None) -> None:
        """Refuse a name that is no item name or that an item of ``kind`` holds.

        ``noun`` names an item of the kind in the refusal; a model's or a study's by default.

        Raises
        ------
        ProjectError
            If the name is refused.
        """
        if not valid_name(name):
            raise ProjectError(f"{name!r} is not an item name. {NAME_HINT}")
        if name in self.file.names(kind) or self.path(kind, name).exists():
            if noun is None:
                noun = kind if kind in ("study", "comparison") else f"{kind} model"
            raise ProjectError(
                f"The project already holds a {noun} named {name}. Choose another name."
            )

    def input_path(self, kind: str, target: Path) -> str:
        """Return the path by which an item of ``kind`` names a file of the project's inputs."""
        depth = len(Path(item_folder(kind)).parts)
        inside = target.resolve().relative_to((self.root / INPUTS_FOLDER).resolve())
        return str(Path(*[".."] * depth, INPUTS_FOLDER, inside).as_posix())


def create_folder(root: Path, name: str) -> ProjectFolder:
    """Create a project in a missing or empty folder.

    Raises
    ------
    ProjectError
        If the folder holds anything.

    One that fails after that takes away what it made.
    """
    if root.exists() and (not root.is_dir() or any(root.iterdir())):
        raise ProjectError(
            f"{root} is not empty. A project cannot be created in it. Use an empty folder."
        )
    existed = root.is_dir()
    try:
        root.mkdir(parents=True, exist_ok=True)
        # Comparisons are kept in the results file; a new project has no folder for them.
        for sub in (*(FOLDERS[kind] for kind in FOLDERS if kind != "comparison"), INPUTS_FOLDER):
            (root / sub).mkdir(parents=True, exist_ok=True)
        file = ProjectFile(name=name, identity=new_identity())
        write_project(root, file)
    except BaseException:
        if discard_folder(root) and not existed:
            with suppress(OSError):
                root.rmdir()
        raise
    return ProjectFolder(root, file)


def discard_folder(root: Path) -> bool:
    """Take away what :func:`create_folder` made of a project that holds nothing yet.

    The folder itself stays. Only the project file and empty folders go, so nothing goes from
    a project that holds any other file; return whether it went.
    """
    own = {root / PROJECT_FILENAME, root / STORE_FOLDER / LOCKS / LOCK_NAME}
    held = list(root.rglob("*"))
    if any(not place.is_dir() and place not in own for place in held):
        return False
    try:
        for place in sorted(held, reverse=True):
            if place.is_dir():
                place.rmdir()
            else:
                place.unlink()
    except OSError as error:
        logger.warning("The empty project at %s is not taken away: %s", root, error)
        return False
    return True


def open_folder(root: Path) -> ProjectFolder:
    """Read a project folder, its index completed in memory; nothing is written.

    Raises
    ------
    ProjectError
        If the folder holds no project file of this release.
    """
    folder = ProjectFolder(root, read_file(root))
    for kind, name in folder._unindexed():
        folder.file.names(kind).append(name)
    return folder


def read_file(root: Path) -> ProjectFile:
    """Return a folder's project file; ProjectError if it holds none of this release."""
    try:
        return read_project(root)
    except ProjectFormatError as error:
        raise ProjectError(
            error.message, case_paths=error.case_paths, file=error.file, rule=error.rule
        ) from None


class _Part(Protocol):
    @property
    def _folder(self) -> ProjectFolder: ...


def _changing[S: _Part, **P, R](
    method: Callable[Concatenate[S, P], R],
) -> Callable[Concatenate[S, P], R]:
    # The method changes the project: its file is read again first, and saved after if it moved.
    @wraps(method)
    def held(self: S, /, *args: P.args, **kwargs: P.kwargs) -> R:
        with self._folder.changing():
            return method(self, *args, **kwargs)

    return held


def _dumped(file: ProjectFile) -> dict[str, Any]:
    return file.model_dump(by_alias=True, mode="json")


def _first_error(error: Exception) -> str:
    if isinstance(error, ValidationError):
        first = error.errors()[0]
        where = ".".join(str(part) for part in first["loc"])
        message = said(first)
        return f"{where}: {message}" if where else message
    return str(error)


def _json_object(path: Path) -> dict[str, Any]:
    try:
        return _json_opened(path)
    except OSError:
        return {}


def _json_opened(path: Path) -> dict[str, Any]:
    # A record a crash cut short names nothing; the clean-up keeps what the others name. One that
    # does not open raises, so that nothing keeps it as one that names nothing.
    try:
        found = json.loads(path.read_text(encoding="utf-8"))
    except ValueError:
        return {}
    return found if isinstance(found, dict) else {}


def _renames(location: Path) -> list[dict[str, str]] | None:
    # The noted renames in the order they were made; None where the file is no list of them.
    if not location.is_file():
        return []
    raw = load_yaml(location.read_text(encoding="utf-8"))
    if raw is None:
        return []
    if not isinstance(raw, list) or not all(
        isinstance(entry, dict)
        and set(entry) == {"kind", "from", "to"}
        and all(isinstance(value, str) for value in entry.values())
        for entry in raw
    ):
        return None
    return raw


def _reached(name: str, links: list[tuple[str, str]], held: set[str]) -> str | None:
    # Breadth first, so the fewest renames away wins, and of two as near the earlier noted.
    queue = [name]
    for at in queue:
        for before, after in links:
            if before == at and after not in queue:
                if after in held:
                    return after
                queue.append(after)
    return None


def _text(body: Mapping[str, Any]) -> str:
    return str(yaml.safe_dump(dict(body), sort_keys=False))


def _body(location: Path) -> dict[str, Any]:
    try:
        raw = load_yaml(location.read_text(encoding="utf-8"))
    except (ValueError, yaml.YAMLError) as error:
        raise ProjectError(f"{location} is not readable: {error}") from None
    if not isinstance(raw, dict):
        raise ProjectError(f"{location} must be a YAML mapping.")
    return raw


def _corrected(
    edited: Iterable[str], read: Callable[[], object], left: CaseValidationError
) -> bool:
    # Whether an edit of the paths ``edited`` puts right a value the file, as ``read`` reads it, is
    # refused for, ``left`` being its refusal for another. A file written by hand may hold two
    # refused values, and an edit writes one: neither could else be changed.
    paths = tuple(edited)

    def among(refused: Sequence[str]) -> bool:
        return any(
            path == each or path.startswith(f"{each}.") or each.startswith(f"{path}.")
            for path in paths
            for each in refused
        )

    if not left.case_paths or among(left.case_paths):
        return False
    try:
        read()
    except CaseValidationError as before:
        return among(before.case_paths)
    except (NanopnpError, OSError, ValueError):
        return False
    return False


def _linked(body: Mapping[str, Any]) -> bool:
    link = body.get("variant_of")
    return isinstance(link, dict) and link.get("linked") is True


def _copied[T](value: T) -> T:
    return copy.deepcopy(value)


def _holds(body: Mapping[str, Any], dotted: str) -> bool:
    cursor: object = body
    for part in dotted.split("."):
        if not isinstance(cursor, Mapping) or part not in cursor:
            return False
        cursor = cursor[part]
    return cursor is not None


def _delete(body: dict[str, Any], dotted: str) -> bool:
    *parents, last = dotted.split(".")
    chain: list[dict[str, Any]] = [body]
    for part in parents:
        child = chain[-1].get(part)
        if not isinstance(child, dict):
            return False
        chain.append(child)
    if last not in chain[-1]:
        return False
    del chain[-1][last]
    for depth in range(len(parents), 0, -1):
        if chain[depth]:
            break
        del chain[depth - 1][parents[depth - 1]]
    return True
