"""The workbench following a project's files: what another process changed is read and named."""

from __future__ import annotations

import logging
import os
import threading
import time
from collections.abc import Callable, Iterator, Mapping, Sequence
from contextlib import contextmanager
from pathlib import Path
from typing import TYPE_CHECKING

from nanopnp.api.project import ProjectError
from nanopnp.gui.web.study import linked_points
from nanopnp.gui.workbench.history import History, forget
from nanopnp.gui.workbench.suites.analysis import TOPIC as RESULTS
from nanopnp.gui.workbench.suites.continuum import TOPIC as CONTINUUM
from nanopnp.gui.workbench.suites.molecular import TOPIC as MOLECULAR
from nanopnp.gui.workbench.suites.physics import TOPIC as PHYSICS
from nanopnp.gui.workbench.suites.served import FILE_TOPICS
from nanopnp.gui.workbench.suites.study import RUN_TOPIC
from nanopnp.gui.workbench.suites.study import TOPIC as STUDY
from nanopnp.io.project import (
    FOLDERS,
    INPUTS_FOLDER,
    ITEM_KINDS,
    PLUGINS_FOLDER,
    PROJECT_FILENAME,
    RUNS_FOLDER,
    STORE_FOLDER,
    SWEEPS_FOLDER,
)
from nanopnp.io.results import RESULTS_FILENAME
from nanopnp.io.runs import record_stamp
from nanopnp.io.store import ARTEFACTS, CLEANED

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.api.project import Project
    from nanopnp.gui.workbench.opened import Opened

__all__ = ["FOLLOW_S", "STORE_FOLLOW_S", "TOPICS_OF", "Follow", "StoreFolders"]

logger = logging.getLogger(__name__)

FOLLOW_S = 1.0
"""How often the server reads the open project's files for a change no call of its own made."""

STORE_FOLLOW_S = 5.0
"""How often the store's folders are looked through, where the setting asks for it."""

_PROJECT = "project"
_RESULTS = "results"
_STORE = "store"

TOPICS_OF: Mapping[str, tuple[str, ...]] = {
    _PROJECT: (
        *("frame:project", "frame:changes", "frame:problems"),
        *("frame:settings", "frame:numbers"),
    ),
    _RESULTS: (RESULTS,),
    "molecular": (MOLECULAR, *FILE_TOPICS),
    "continuum": (CONTINUUM, *FILE_TOPICS),
    "physics": (PHYSICS, *FILE_TOPICS),
    "study": (STUDY, *FILE_TOPICS),
    "comparison": (RESULTS,),
    "plugin": FILE_TOPICS,
    "sweep-file": (STUDY,),
    "input": (*FILE_TOPICS, MOLECULAR),
    "points": (STUDY, *FILE_TOPICS),
    "run": (RUN_TOPIC, RESULTS),
    "sweep": (RUN_TOPIC, RESULTS),
    _STORE: ("frame:store",),
}
"""The topics a change of each kind of file the server follows names."""

Stamp = tuple[str, int, int]
# A path's kind, then its time in ns and its size in bytes.

Stamps = dict[Path, Stamp]


def _stamp(kind: str, path: Path) -> Stamp | None:
    try:
        stat = path.stat()
    except OSError:
        return None
    return kind, stat.st_mtime_ns, stat.st_size


def _read(root: Path) -> Stamps:
    # A stat of each followed path: a run by its record, so that a fields file written beside it
    # moves nothing, and a sweep's folder by its own time, which an entry added or removed moves.
    found: Stamps = {}

    def add(kind: str, path: Path, stamped: Path | None = None) -> None:
        stamp = _stamp(kind, path if stamped is None else stamped)
        if stamp is not None:
            found[path] = stamp

    add(_PROJECT, root / PROJECT_FILENAME)
    add(_RESULTS, root / RESULTS_FILENAME)
    add(_STORE, root / STORE_FOLDER / CLEANED)
    for kind in ITEM_KINDS:
        for path in sorted((root / FOLDERS[kind]).glob("*.yaml")):
            add(kind, path)
    for path in sorted((root / PLUGINS_FOLDER).glob("*/*/*.yaml")):
        add("plugin", path)
    for path in sorted((root / SWEEPS_FOLDER).glob("*.sweep.yaml")):
        add("sweep-file", path)
    # A hidden name is a copy on its way there, which is an input or a run once it has its own.
    for path in sorted((root / INPUTS_FOLDER).glob("[!.]*")):
        add("input", path)
    # After the inputs, so that a CSV among them which a sweep names is Study's too.
    for path in linked_points(root):
        add("points", path)
    # Through `os` alone, since a project may hold thousands of runs and this is read each second.
    for study in _listed(root / RUNS_FOLDER):
        for run in _listed(study.path):
            if run.name[0] == ".":
                continue
            stamp = record_stamp(run.path)
            if stamp is not None:
                found[Path(run.path)] = ("run", *stamp[:2])
    for path in sorted((root / SWEEPS_FOLDER).glob("*")):
        if path.is_dir():
            add("sweep", path)
    return found


def _read_own(root: Path) -> Stamps:
    # The files a served read may write and its end takes: the project file, the results file and
    # the comparisons. A look at every file costs each read some 30 ms on a project of 1,000 runs.
    paths = [(_PROJECT, root / PROJECT_FILENAME), (_RESULTS, root / RESULTS_FILENAME)]
    paths += [("comparison", path) for path in (root / FOLDERS["comparison"]).glob("*.yaml")]
    stamps = ((path, _stamp(kind, path)) for kind, path in paths)
    return {path: stamp for path, stamp in stamps if stamp is not None}


def _listed(folder: str | Path) -> list[os.DirEntry[str]]:
    try:
        with os.scandir(folder) as entries:
            return sorted(entries, key=lambda each: each.name)
    except OSError:
        return []


def _moved(held: Stamps, now: Stamps) -> list[Path]:
    return [path for path in {*held, *now} if held.get(path) != now.get(path)]


def _own_results(project: Project, before: Stamp | None, after: Stamp | None) -> bool:
    # Whether the server's project alone took the results file from one stamp to the other.
    return project.results.wrote(
        None if before is None else before[1:], None if after is None else after[1:]
    )


def _take(held: Stamps, now: Stamps, path: Path) -> None:
    stamp = now.get(path)
    if stamp is None:
        held.pop(path, None)
    else:
        held[path] = stamp


def _forget_items(opened: Opened, project: Project, moved: Sequence[Path], now: Stamps) -> None:
    # What the server holds of each item whose file moved: all of one gone, a refusal of another.
    history = History(project.root)
    removed: list[str] = []
    changed: list[str] = []
    for path in moved:
        item = history.item_of(path)
        if item is None or history.is_sweep(path):
            continue
        (changed if path in now else removed).append(item)
    if removed or changed:
        forget(opened, project.root, removed, changed)


_SETTLED_NS = 2_000_000_000
# How old a folder's time must be before an unmoved one says that nothing in it moved: a change made
# within the clock's step of the last look leaves the time as it was.


class StoreFolders:
    """The entries of a store by folder, as they last were, which tell one deleted by hand.

    Parameters
    ----------
    root
        The store's folder.
    """

    def __init__(self, root: Path) -> None:
        self.root = root
        self._held: dict[Path, tuple[int | None, frozenset[str]]] = {}

    def take(self) -> None:
        """Take the entries as they are."""
        self._held = self._listed()

    def removed(self) -> bool:
        """Take the entries as they are; return whether one held before is gone."""
        before, self._held = self._held, self._listed()
        gone = frozenset[str]()
        return any(
            names - self._held.get(folder, (0, gone))[1] for folder, (_, names) in before.items()
        )

    def _listed(self) -> dict[Path, tuple[int | None, frozenset[str]]]:
        found: dict[Path, tuple[int | None, frozenset[str]]] = {}
        for schema in _folders(self.root / ARTEFACTS):
            for folder in _folders(schema):
                try:
                    moved = folder.stat().st_mtime_ns
                except OSError:
                    continue
                held = self._held.get(folder)
                if held is not None and held[0] == moved:
                    found[folder] = held
                    continue
                names = frozenset(each.name for each in _folders(folder))
                old = time.time_ns() - moved > _SETTLED_NS
                found[folder] = (moved if old else None, names)
        return found


# The folders in a folder, a hidden one, a copy or a removal under way, left out.
def _folders(folder: Path) -> list[Path]:
    try:
        with os.scandir(folder) as entries:
            return [Path(each.path) for each in entries if each.name[0] != "." and each.is_dir()]
    except OSError:
        return []


class Follow:
    """The stamps of the open project's files, by project folder, and what moved them.

    A served write calls :meth:`catch_up` before its handler and :meth:`settle` after it, holding
    :attr:`lock` between; a served read runs inside :meth:`reading`; the pump calls :meth:`poll`.
    What the server's own call wrote is taken silently, so no page reads it twice; what another
    process wrote is named by the next catch-up.

    Parameters
    ----------
    clock
        The time in seconds that the look through the store's folders is paced by.
    """

    def __init__(self, clock: Callable[[], float] = time.monotonic) -> None:
        self._clock = clock
        self._folders: StoreFolders | None = None
        self._looked = 0.0
        self.lock = threading.RLock()
        """Held by a write from its catch-up to its settle; the poll passes while it is held."""
        self._guard = threading.Lock()
        self._stamps: dict[Path, Stamps] = {}
        self._root: Path | None = None
        self._reads = 0

    def catch_up(self, opened: Opened) -> tuple[str, ...]:
        """Read the open project's files; return the topics of each that changed since.

        Where the project file changed the project is read again, with the settings; what the
        server holds of an item whose file went or changed is forgotten. A project first seen, or
        open again after another, is taken as it is. While a read is in flight the results file
        is left to it. A clean-up of the store is read by the mark it writes, and with the setting
        ``watch_store_folders`` by a look through the store's folders. No file is written.
        """
        project = opened.project
        if project is None:
            return ()
        root = project.root
        with self.lock:
            now = _read(root)
            with self._guard:
                held = self._stamps.get(root)
                if held is None or self._root != root:
                    self._stamps[root] = now
                    self._root = root
                    return ()
                moved = _moved(held, now)
                if self._reads:
                    moved = [path for path in moved if path != root / RESULTS_FILENAME]
                was = {path: held.get(path) for path in moved}
                for path in moved:
                    _take(held, now, path)
            topics = self._named(opened, project, moved, was, now)
            marked = root / STORE_FOLDER / CLEANED in moved
            if self._deleted(opened, root / STORE_FOLDER, marked=marked):
                opened.cleaned += 1
                topics += tuple(each for each in TOPICS_OF[_STORE] if each not in topics)
            return topics

    def _deleted(self, opened: Opened, store: Path, *, marked: bool) -> bool:
        # Whether an entry of the store went since the last look, where the setting asks for one.
        # What a clean-up's mark names is taken as it is, so that it is not named again.
        if opened.settings.value("watch_store_folders") is not True:
            self._folders = None
            return False
        now = self._clock()
        if marked or self._folders is None or self._folders.root != store:
            if self._folders is None or self._folders.root != store:
                self._folders = StoreFolders(store)
            self._folders.take()
            self._looked = now
            return False
        if now - self._looked < STORE_FOLLOW_S:
            return False
        self._looked = now
        return self._folders.removed()

    def seen(self, opened: Opened) -> None:
        """Take the open project's files as they are, where no stamp of them is held yet.

        Holds no write's lock, so that a call that waits on no other write still has what
        another process changes after it found by the next catch-up.
        """
        project = opened.project
        if project is None:
            return
        root = project.root
        with self._guard:
            if root in self._stamps and self._root == root:
                return
        now = _read(root)
        with self._guard:
            if root not in self._stamps or self._root != root:
                self._stamps[root] = now
                self._root = root

    def forget(self, root: Path) -> None:
        """Forget the stamps of the project at ``root``: its files are taken anew as they are."""
        with self.lock, self._guard:
            self._stamps.pop(root, None)
            if self._folders is not None and self._folders.root == root / STORE_FOLDER:
                self._folders = None

    def _named(
        self,
        opened: Opened,
        project: Project,
        moved: Sequence[Path],
        was: Mapping[Path, Stamp | None],
        now: Stamps,
    ) -> tuple[str, ...]:
        topics: list[str] = []
        kinds = [(path, (now.get(path) or was[path] or ("", 0, 0))[0]) for path in moved]
        for _, kind in kinds:
            topics += [topic for topic in TOPICS_OF.get(kind, ()) if topic not in topics]
        if any(kind == _PROJECT for _, kind in kinds):
            try:
                project.reload()
            except ProjectError as error:
                logger.warning("The project file changed and does not read: %s", error)
            opened.reload_settings()
        if any(kind == _STORE for _, kind in kinds):
            opened.cleaned += 1
        _forget_items(opened, project, moved, now)
        return tuple(topics)

    def settle(self, opened: Opened, topics: Sequence[str]) -> None:
        """Take what a served write wrote, of the open project, since its catch-up.

        The project file is taken where it reads as the server holds it, and another path where
        ``topics``, the write's, hold every topic of its kind, since each page reads those again.
        What the server holds of an item whose file it takes, changed or gone, is forgotten, as
        :meth:`catch_up` forgets it: another process may have changed it during the write. Any
        other change stays for the next catch-up.
        """
        project = opened.project
        if project is None:
            return
        root = project.root
        now = _read(root)
        named = set(topics)
        cleaned = False
        changed: list[Path] = []
        with self._guard:
            held = self._stamps.get(root)
            if held is None or self._root != root:
                return
            for path in _moved(held, now):
                kind = (now.get(path) or held[path])[0]
                if kind == _PROJECT:
                    taken = project.reads_back()
                else:
                    taken = set(TOPICS_OF.get(kind, ())) <= named
                if taken:
                    # A file added is the write's own item, as a rename's, which brings what is
                    # held of it along.
                    if path in held:
                        changed.append(path)
                    _take(held, now, path)
                    cleaned = cleaned or kind == _STORE
        if cleaned and self._folders is not None:
            self._folders.take()
        _forget_items(opened, project, changed, now)

    @contextmanager
    def reading(self, opened: Opened) -> Iterator[None]:
        """Run a served read, then take what it wrote of the open project.

        Of what moved between entry and exit, the results file is taken where the server's
        project alone wrote it, the project file where it reads as the server holds it, and a
        comparison file's removal where the server's project no longer indexes it. A path another
        process changed, before the read or during it, stays for the next catch-up.
        """
        project = opened.project
        if project is None:
            yield
            return
        root = project.root
        with self._guard:
            self._reads += 1
        before = _read_own(root)
        try:
            yield
        finally:
            after = _read_own(root)
            with self._guard:
                self._reads -= 1
                held = self._stamps.get(root)
                if held is not None and self._root == root:
                    for path in _moved(before, after):
                        if held.get(path) != before.get(path):
                            continue
                        kind = (after.get(path) or before[path])[0]
                        if (
                            (
                                kind == _RESULTS
                                and _own_results(project, before.get(path), after.get(path))
                            )
                            or (kind == _PROJECT and project.reads_back())
                            or (
                                kind == "comparison"
                                and path not in after
                                and path.stem not in project.items("comparison")
                            )
                        ):
                            _take(held, after, path)

    def poll(self, opened: Opened) -> tuple[str, ...]:
        """Catch up for the pump; nothing while a write holds the lock or a read is in flight."""
        if not self.lock.acquire(blocking=False):
            return ()
        try:
            with self._guard:
                if self._reads:
                    return ()
            return self.catch_up(opened)
        finally:
            self.lock.release()
