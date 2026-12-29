"""Which runs of a project are out of date, each answer kept while nothing it reads moves."""

from __future__ import annotations

import json
import threading
import time
from collections.abc import Hashable, Iterable, Iterator, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any

from nanopnp.api.project.runs import Staleness
from nanopnp.gui.web.fields import label_of
from nanopnp.gui.web.library import value_words
from nanopnp.gui.web.study import record_of
from nanopnp.gui.web.turn import TURN, WAIT_S
from nanopnp.io.manifest import MANIFEST_FILENAME
from nanopnp.io.models import MODEL_KINDS
from nanopnp.io.project import INPUTS_FOLDER, RENAMES_FILENAME, item_folder
from nanopnp.io.runs import RUN_RECORD_FILENAME
from nanopnp.io.stamps import Pauses

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from collections.abc import Callable

    from nanopnp.api.project import Project
    from nanopnp.gui.workbench.interface import Look

__all__ = ["STALE_TOPIC", "STALE_WORD", "Outdated", "stale_words"]

STALE_TOPIC = "study:stale"
"""The topic named once a run came to be out of date, or is so no more: lists of runs read again."""

STALE_WORD = "out of date"
"""The word of a run whose models changed since it ran."""

WATCH_S = 0.5
"""How often the files the answers were read from are looked at, in seconds."""

READ_S = 0.1
"""How long one read waits for answers not known yet; the watch reads the rest."""

LOOK_S = 0.25
"""How long one look of the watch reads records, before it lets the queue move on."""


type _Later = Callable[[Hashable, float, Callable[[], Iterable[str]]], None]


@dataclass(frozen=True)
class _Kept:
    signature: Hashable
    outside: tuple[Path, ...]
    answer: Staleness
    # Whether the run or one of its models did not read, so that it is read again after a pause.
    again: bool = False


class Outdated:
    """The staleness of the runs asked for, read from their records a few at a time.

    A record takes some milliseconds to read, so that a list of a sweep's runs is given the
    answers known, and the watch reads the rest and names :data:`STALE_TOPIC` once it has.
    """

    def __init__(
        self,
        later: _Later,
        opened: Callable[[], Project | None],
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self._pauses = Pauses(clock)
        self._later = later
        self._opened = opened
        self._lock = threading.Lock()
        self._kept: dict[Path, dict[Path, _Kept]] = {}
        self._wanted: dict[Path, dict[Path, None]] = {}
        self._told: dict[Path, dict[Path, Staleness]] = {}
        self._moved: set[Path] = set()
        # Since when the watch has found the server's turn taken, None where it has not.
        self._put_off: float | None = None

    def of(self, project: Project, runs: Sequence[Path]) -> dict[Path, Staleness]:
        """Return what makes each run out of date, of those known within :data:`READ_S`.

        A run whose models moved since it was last read keeps its last answer until then. The
        runs are read in the order given, and those left are read by the watch.
        """
        files = _files(project)
        until = time.monotonic() + READ_S
        found: dict[Path, Staleness] = {}
        with self._lock:
            kept = self._kept.setdefault(project.root, {})
            wanted = self._wanted.setdefault(project.root, {})
            asked = [(run, kept.get(run)) for run in runs]
            wanted.update(dict.fromkeys(runs))
        moved: list[Path] = []
        for run, held in asked:
            if self._due(run, held, files):
                moved.append(run)
            if held is not None:
                found[run] = held.answer
        if time.monotonic() < until:
            for run, held in self._read(project, moved, files):
                found[run] = held.answer
                if time.monotonic() >= until:
                    break
        with self._lock:
            told = self._told.setdefault(project.root, {})
            for run in runs:
                now = found.get(run) or told.get(run, Staleness())
                # Another list may show the answer that this read finds changed.
                if told.setdefault(run, now) != now:
                    told[run] = now
                    self._moved.add(project.root)
        self._watch(project)
        return found

    def _due(self, run: Path, held: _Kept | None, files: Hashable) -> bool:
        if held is None or held.signature != _signature(run, files, held.outside):
            return True
        return held.again and not self._pauses.waits(run, held.signature)

    def _read(
        self, project: Project, runs: Sequence[Path], files: Hashable
    ) -> Iterator[tuple[Path, _Kept]]:
        # Each answer as it is asked for. The runs share one reading of the project's studies,
        # sweeps and models, which takes longer than comparing a run with them.
        if not runs:
            return
        # Taken before the answer is read: a file that moves meanwhile makes it read again.
        taken: dict[Path, tuple[Hashable, tuple[Path, ...]]] = {}
        # A file that several runs recorded is read for the first of them alone, so that its stamp
        # is taken then for them all: one that moves after it makes each of them read again.
        stamps: dict[Path, _Stamp] = {}

        def each() -> Iterator[Path]:
            for run in runs:
                outside = _outside(project, run)
                taken[run] = (_signature(run, files, outside, stamps), outside)
                yield run

        for run, read in project.runs.each_staleness(each(), read=record_of):
            signature, outside = taken[run]
            again = read is None or bool(read.refused)
            if again:
                self._pauses.failed(run, signature)
            else:
                self._pauses.forget(run)
            with self._lock:
                kept = self._kept.setdefault(project.root, {})
                answer = read
                if answer is None:
                    # A run that does not read says nothing new: its last answer stands.
                    answer = kept[run].answer if run in kept else Staleness()
                made = kept[run] = _Kept(signature, outside, answer, again)
            yield run, made

    def _watch(self, project: Project) -> None:
        self._later((STALE_TOPIC, project.root), WATCH_S, lambda: self._look(project))

    # Read what moved since the last look, for a while, and name the topic where an answer a page
    # was given is another now.
    def _look(self, project: Project) -> tuple[str, ...]:
        opened = self._opened()
        if opened is None or opened.root != project.root:
            # The next read of the project's runs, opened again, watches them again.
            return ()
        with self._lock:
            runs = list(self._wanted.get(project.root, {}))
            kept = dict(self._kept.get(project.root, {}))
        files = _files(project)
        asked: list[Path] = []
        for run in runs:
            held = kept.get(run)
            if not (run / RUN_RECORD_FILENAME).is_file():
                self._forget(project.root, run)
            elif self._due(run, held, files):
                asked.append(run)
        read = 0
        if not asked:
            self._put_off = None
        else:
            # The pump runs this: a wait for the turn would hold a solve's progress up.
            with TURN.taken(last=True, waits=False):
                if self._may_read():
                    until = time.monotonic() + LOOK_S
                    for _ in self._read(project, asked, files):
                        read += 1
                        if time.monotonic() >= until:
                            break
        left = read < len(asked)
        with self._lock:
            told = self._told.get(project.root, {})
            now = self._kept.get(project.root, {})
            moved = {
                run: now[run].answer
                for run, was in told.items()
                if run in now and now[run].answer != was
            }
            told.update(moved)
            if moved:
                self._moved.add(project.root)
            # Named once, when every answer is read: a page reads its whole list each time.
            named = not left and project.root in self._moved
            if named:
                self._moved.discard(project.root)
        soon = 0.0 if left and read else WATCH_S
        self._later((STALE_TOPIC, project.root), soon, lambda: self._look(project))
        return (STALE_TOPIC,) if named else ()

    def _may_read(self) -> bool:
        # In turn, or beside the calls that have kept the turn from it for the longest wait.
        now = time.monotonic()
        if not TURN.held:
            self._put_off = now if self._put_off is None else self._put_off
            if now - self._put_off < WAIT_S:
                return False
        self._put_off = None
        return True

    def forget(self, root: Path) -> None:
        """Forget every run asked for of the project at ``root``."""
        with self._lock:
            for run in self._kept.get(root, {}):
                self._pauses.forget(run)
            for held in (self._kept, self._wanted, self._told):
                held.pop(root, None)
            self._moved.discard(root)

    def _forget(self, root: Path, run: Path) -> None:
        self._pauses.forget(run)
        with self._lock:
            for held in (self._kept, self._wanted, self._told):
                held.get(root, {}).pop(run, None)


# The files every run of a project is compared with: its renames, its models and its studies by
# their bytes, since two edits may fall in one tick of the files' clock, and its inputs, some of
# them large, by their size and time. Of the project file only the items' names count, which are
# the paths': it also holds the item and the layout shown, which each selection writes.
def _files(project: Project) -> Hashable:
    root = project.root
    read: list[tuple[str, bytes | None]] = []
    paths = [root / RENAMES_FILENAME]
    for kind in (*MODEL_KINDS, "study"):
        paths += [project.path(kind, name) for name in project.items(kind)]
    for path in paths:
        try:
            read.append((str(path), path.read_bytes()))
        except OSError:
            read.append((str(path), None))
    folder = root / INPUTS_FOLDER
    inputs = sorted(folder.rglob("*")) if folder.is_dir() else []
    return hash((tuple(read), tuple(_stamp(path) for path in inputs)))


# A file's path, time and size.
type _Stamp = tuple[str, int, int]


def _stamp(path: Path) -> _Stamp:
    try:
        stat = path.stat()
    except OSError:
        return str(path), 0, -1
    return str(path), stat.st_mtime_ns, stat.st_size


def _signature(
    run: Path, files: Hashable, outside: Iterable[Path], stamps: dict[Path, _Stamp] | None = None
) -> Hashable:
    # ``stamps`` holds those taken already, and gains the others.
    held = {} if stamps is None else stamps
    try:
        stat = (run / RUN_RECORD_FILENAME).stat()
        record = (stat.st_mtime_ns, stat.st_size)
    except OSError:
        record = (0, -1)
    for path in outside:
        if path not in held:
            held[path] = _stamp(path)
    return files, str(run), record, tuple(held[path] for path in outside)


# The files a run recorded that `_files` does not read: a model kept elsewhere, or a parameter set
# beside the project's own folders. Of a project moved since, the file that stands there now too.
def _outside(project: Project, run: Path) -> tuple[Path, ...]:
    try:
        manifest: Any = json.loads((run / MANIFEST_FILENAME).read_text(encoding="utf-8"))
        files = manifest["inputs"]["files"].values()
        paths = [Path(str(entry["path"])) for entry in files]
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return ()
    root = project.root
    watched = [
        root / INPUTS_FOLDER,
        *(root / item_folder(kind) for kind in (*MODEL_KINDS, "study")),
    ]
    found: dict[Path, None] = {}
    for path in paths:
        here = [path]
        if not path.is_relative_to(root):
            tails = (Path(*path.parts[k:]) for k in range(1, len(path.parts)))
            here += [root / tail for tail in tails if (root / tail).is_file()]
        for each in here:
            if not any(each.is_relative_to(folder) for folder in watched):
                found[each] = None
    return tuple(found)


def _words(look: Look, path: str, value: object) -> str:
    # A file by its whole path, since one of its name in another folder is another file.
    if isinstance(value, str) and "/" in value:
        return value
    return value_words(look, path, value)


def stale_words(found: Staleness, look: Look) -> str:
    """Return the first thing that makes a run out of date in words, and how many more there are."""
    lines = ["the run's case is not one this version reads"] if found.unread else []
    for change in found.changes:
        kind, model, path, recorded, now = change
        name = f"{kind} model {model}"
        if change in found.refused:
            # The value now is the refusal, whole with its file, which the problems list says in
            # the workbench's words.
            lines.append(f"{name} is blocked: see Problems")
            continue
        was, new = (_words(look, path, value) for value in (recorded, now))
        lines.append(f"{name}: {label_of(path)} was {was}, now {new}")
    lines += [f"parameter set {name} changed" for name in found.sets]
    for item in found.missing:
        lines.append(f"{item.replace('/', ' model ', 1)} is no longer in the project")
    if not lines:
        return ""
    more = len(lines) - 1
    tail = "" if more == 0 else f", and {more} more change{'' if more == 1 else 's'}"
    first = lines[0].rstrip(".")
    return f"{first[0].upper()}{first[1:]}{tail}"
