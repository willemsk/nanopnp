"""The workbench's history of a project's edits: each write kept as one step, undone and redone.

A step is what a write changed: the project's tracked files as bytes, the keys of its project
file, and the values its tools hold before saving. No write names its inverse: the history reads
what it tracks before and after each write and keeps the difference.
"""

from __future__ import annotations

import secrets
import threading
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field, replace
from pathlib import Path
from types import TracebackType
from typing import TYPE_CHECKING, Literal

import yaml

from nanopnp.core.documents import load_yaml
from nanopnp.core.errors import InvalidValueError
from nanopnp.core.plugins import plugin_kinds
from nanopnp.gui.web.builds import dismiss_held
from nanopnp.gui.web.fields import FIELDS, label_of
from nanopnp.gui.web.queue import LOCK
from nanopnp.gui.workbench.held import busy_words, forget_retry, move_model
from nanopnp.io.case_paths import UnknownCasePathError, read_default
from nanopnp.io.models import MODEL_KINDS
from nanopnp.io.project import (
    FOLDERS,
    INPUTS_FOLDER,
    ITEM_KINDS,
    PLUGINS_FOLDER,
    PROJECT_FILENAME,
    SWEEPS_FOLDER,
    ProjectFile,
    is_own_kind,
    is_plugin_kind,
    project_lock,
    split_item,
    write_project,
)
from nanopnp.io.results import RESULTS_FILENAME
from nanopnp.io.store import atomic_write_bytes
from nanopnp.materials.corrections import own_sets

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.gui.workbench.interface import Context
    from nanopnp.gui.workbench.opened import Opened

__all__ = [
    "BYTES_LIMIT",
    "LIMIT",
    "TOPIC",
    "WINDOW_KEYS",
    "History",
    "Holder",
    "Recording",
    "Standing",
    "Step",
    "forget",
]

BYTES_LIMIT = 10**9
"""The most bytes of files that a history's steps keep, the newest step aside."""

LIMIT = 1000
"""The most steps a history keeps; the oldest goes first."""

TOPIC = "frame:history"
"""The topic named when a history's steps change."""

WINDOW_KEYS: frozenset[str] = frozenset({"open", "current", "workspace", "settings"})
"""The project file's keys of the window: a change of them alone is no edit."""

UNSTEPPED: frozenset[str] = frozenset({"schema", "deleted"})
"""The project file's keys that no step holds: the list of deleted studies follows the studies that
are there and their runs, so that a clean-up between two steps leaves both as they were."""

Standing = Literal["last", "later", "undone", "gone"]
"""How a step stands: the one an undo sets back next, one with an edit after it, one that was
undone, or one of a history that has ended."""

_SWEEP_SUFFIX = ".sweep.yaml"


_NOT_LAST: Mapping[Standing, str] = {
    "later": "Cannot undo this edit, because a later edit was made after it. Undo the later edit "
    "first.",
    "undone": "This edit is already undone.",
    "gone": "The history of this edit has ended, so it cannot be undone. Change the value back.",
}
"""Why a step that is not the last is not undone."""


class _Absent:
    # What a file or a key that is not there reads as, distinct from a key whose value is null.
    def __repr__(self) -> str:
        return "absent"


_ABSENT = _Absent()


@dataclass(frozen=True)
class Holder:
    """Values a tool holds before saving, by model, which the history sets back and forward.

    Parameters
    ----------
    title
        What a step of these values alone is called, such as ``Outline``.
    kind
        The kind of item the values are held for: a model's, or a plugin's ``<plugin>:<noun>``.
    held
        Return each value held in a project folder by its key, a model's name or
        ``<model>:<more>``; a value is frozen or a private copy, compared by ``==``.
    hold
        Set each value named in a project folder; a value given as None is removed.
    """

    title: str
    kind: str
    held: Callable[[Path], dict[str, object]]
    hold: Callable[[Path, Mapping[str, object | None]], None]


@dataclass(frozen=True)
class Step:
    """One write's change: what it was called, what *Show* opens, and each value before and after.

    Parameters
    ----------
    label
        The step in words, as the *Edit* menu names it.
    item
        The item *Show* opens, ``<kind>/<name>``, or None.
    path
        The field *Show* opens in the item, or None.
    files
        Each tracked file's bytes before and after; None where it is not there.
    keys
        Each project file key's value before and after; absent where it is not there.
    held
        Each held value before and after, by holder and key; None where none is held.
    topics
        The topics the write named, which its undo and redo name again.
    id
        What names the step for as long as the server runs, and no other step after it.
    """

    label: str
    item: str | None
    path: str | None
    files: dict[Path, tuple[bytes | None, bytes | None]]
    keys: dict[str, tuple[object, object]]
    held: dict[str, dict[str, tuple[object | None, object | None]]]
    topics: tuple[str, ...] = ()
    id: str = field(default_factory=lambda: secrets.token_hex(8), compare=False)

    @property
    def size(self) -> int:
        """The bytes of the files that the step keeps, before and after."""
        return sum(len(each) for pair in self.files.values() for each in pair if each is not None)


@dataclass(frozen=True)
class _Snapshot:
    files: dict[Path, bytes]
    keys: dict[str, object]
    held: dict[str, dict[str, object]]


class Recording:
    """One write recorded by a history: entered around the write, its step ``kept`` once left.

    The history's lock is held from entering to leaving, so that a project's writes run one at a
    time. A write that raises is recorded too: what it wrote before raising is an edit. A write
    around which the tracked files cannot be read runs unrecorded, and the history is emptied.
    """

    def __init__(
        self,
        history: History,
        context: Context | None,
        values: Mapping[str, object] | None,
        label: str | None,
        by: str | None = None,
    ) -> None:
        self.history = history
        self.context = context
        self.values = dict(values or {})
        self.label = label
        self.by = by
        self.kept: Step | None = None
        self._before: _Snapshot | None = None
        self._turns = 0

    def __enter__(self) -> Recording:
        """Take the history's lock and read what it tracks."""
        history = self.history
        history.lock.acquire()
        try:
            self._turns = history.turns
            self._before = self._read()
        except BaseException:
            history.lock.release()
            raise
        return self

    def _read(self) -> _Snapshot | None:
        # A project file or a tracked file unreadable, as one half typed in an editor, must not
        # refuse the write: the write runs unrecorded and the history, which no longer matches
        # the files, is emptied.
        try:
            return self.history.snapshot()
        except (OSError, UnicodeDecodeError, yaml.YAMLError):
            self.history.clear()
            if self.context is not None:
                self.context.changed(TOPIC)
            return None

    def __exit__(
        self,
        kind: type[BaseException] | None,
        error: BaseException | None,
        trace: TracebackType | None,
    ) -> None:
        """Keep what changed as one step, unless an undo or a redo ran inside; free the lock.

        The step takes the recording's label, else the name the write gave it last, else the
        name of what it changed, with whose edit it is before it where the recording says.
        """
        history = self.history
        try:
            if self._before is None or history.turns != self._turns:
                return
            topics = () if self.context is None else tuple(self.context.topics)
            after = self._read()
            if after is None:
                return
            named = (
                None if self.context is None or not self.context.steps else self.context.steps[-1]
            )
            label = self.label or named
            step = history.step_of(self._before, after, self.values, label, topics)
            if step is None:
                return
            if self.by is not None:
                step = replace(step, label=f"{self.by}: {step.label}")
            history.keep(step)
            self.kept = step
            if self.context is not None:
                self.context.changed(TOPIC)
        finally:
            history.lock.release()


@dataclass
class History:
    """One project folder's history, kept for the server's life and shared by its tabs.

    Parameters
    ----------
    root
        The project folder.
    holders
        The holders of the tools' values, by name; the same mapping the sides register on.
    """

    root: Path
    holders: Mapping[str, Holder] = field(default_factory=dict)
    lock: threading.RLock = field(default_factory=threading.RLock, repr=False)
    done: list[Step] = field(default_factory=list)
    undone: list[Step] = field(default_factory=list)
    turns: int = 0
    """How many undos and redos ran: a recording around one keeps nothing."""
    dropped: set[str] = field(default_factory=set, repr=False)
    """The ids of the steps that were undone and that no redo brings back any more."""

    def recording(
        self,
        context: Context | None,
        values: Mapping[str, object] | None = None,
        label: str | None = None,
        by: str | None = None,
    ) -> Recording:
        """Return a recording of one write, called with ``values``; ``label`` names its step.

        ``by`` is put before the name of a step that is not the user's own edit.

        With no ``context`` the step's topics are none, and the caller names :data:`TOPIC` where
        the recording's ``kept`` is a step.
        """
        return Recording(self, context, values, label, by)

    def next_undo(self) -> Step | None:
        """Return the step an undo would set back, or None."""
        with self.lock:
            return self.done[-1] if self.done else None

    def next_redo(self) -> Step | None:
        """Return the step a redo would set forward, or None."""
        with self.lock:
            return self.undone[-1] if self.undone else None

    def stands(self, step: str) -> Standing:
        """Return how the step of an id stands."""
        with self.lock:
            if self.done and self.done[-1].id == step:
                return "last"
            if any(each.id == step for each in self.done):
                return "later"
            undone = step in self.dropped or any(each.id == step for each in self.undone)
            return "undone" if undone else "gone"

    def clear(self) -> None:
        """Forget every step, done and undone."""
        with self.lock:
            self.done.clear()
            self._drop_undone()

    def _drop_undone(self) -> None:
        self.dropped.update(step.id for step in self.undone)
        self.undone.clear()

    def keep(self, step: Step) -> None:
        """Keep a step as the last done: the steps undone go, and the oldest beyond a limit.

        The step itself stays, also where its files alone pass :data:`BYTES_LIMIT`.
        """
        with self.lock:
            self._drop_undone()
            self.done.append(step)
            del self.done[:-LIMIT]
            held = sum(each.size for each in self.done)
            gone = 0
            while held > BYTES_LIMIT and gone < len(self.done) - 1:
                held -= self.done[gone].size
                gone += 1
            del self.done[:gone]

    # -- what is read ---------------------------------------------------------------------------

    def tracked(self) -> list[Path]:
        """Return each tracked file there now: the results, each item's and each sweep's.

        A plugin's item is tracked whether or not its plugin is installed, and so is each of the
        project's own parameter sets in its inputs; every other input is not.
        """
        found = [self.root / RESULTS_FILENAME]
        for kind in ITEM_KINDS:
            found += sorted((self.root / FOLDERS[kind]).glob("*.yaml"))
        found += sorted((self.root / PLUGINS_FOLDER).glob("*/*/*.yaml"))
        found += sorted((self.root / SWEEPS_FOLDER).glob(f"*{_SWEEP_SUFFIX}"))
        found += own_sets(self.root / INPUTS_FOLDER)
        return [path for path in found if path.is_file()]

    def snapshot(self) -> _Snapshot:
        """Read every tracked file, the project file's keys and each holder's values."""
        files = {path: path.read_bytes() for path in self.tracked()}
        held = {name: dict(holder.held(self.root)) for name, holder in self.holders.items()}
        return _Snapshot(files, self._keys(), held)

    def step_of(
        self,
        before: _Snapshot,
        after: _Snapshot,
        values: Mapping[str, object],
        label: str | None,
        topics: tuple[str, ...],
    ) -> Step | None:
        """Return what changed between two readings as a step, or None where no edit did.

        An input a write added stays through its undo, so it is no part of the step.
        """
        inputs = self.root / INPUTS_FOLDER
        files = {
            path: (before.files.get(path), after.files.get(path))
            for path in sorted({*before.files, *after.files})
            if before.files.get(path) != after.files.get(path)
            and not (path.parent == inputs and path not in before.files)
        }
        keys = {
            key: (before.keys.get(key, _ABSENT), after.keys.get(key, _ABSENT))
            for key in [*before.keys, *(k for k in after.keys if k not in before.keys)]
            if key not in UNSTEPPED
            and before.keys.get(key, _ABSENT) != after.keys.get(key, _ABSENT)
        }
        held: dict[str, dict[str, tuple[object | None, object | None]]] = {}
        for name in [*before.held, *(n for n in after.held if n not in before.held)]:
            was, now = before.held.get(name, {}), after.held.get(name, {})
            changed = {
                key: (was.get(key), now.get(key))
                for key in [*was, *(k for k in now if k not in was)]
                if was.get(key) != now.get(key)
            }
            if changed:
                held[name] = changed
        if not files and not held and all(key in WINDOW_KEYS for key in keys):
            return None
        named, item, path = self._named(files, held, values)
        return Step(label or named, item, path, files, keys, held, topics)

    # -- what a step is called ------------------------------------------------------------------

    def is_sweep(self, path: Path) -> bool:
        """Return whether a tracked file is a study's sweep, which goes and comes with its axes."""
        return path.name.endswith(_SWEEP_SUFFIX) and path.parent == self.root / SWEEPS_FOLDER

    def item_of(self, path: Path) -> str | None:
        """Return the item a tracked file is, ``<kind>/<name>``; a sweep's is its study."""
        if self.is_sweep(path):
            return f"study/{path.name.removesuffix(_SWEEP_SUFFIX)}"
        for kind in ITEM_KINDS:
            if path.parent == self.root / FOLDERS[kind] and path.suffix == ".yaml":
                return f"{kind}/{path.stem}"
        if path.suffix == ".yaml" and path.parent.parent.parent == self.root / PLUGINS_FOLDER:
            added = f"{path.parent.parent.name}:{path.parent.name}"
            if is_plugin_kind(added):
                return f"{added}/{path.stem}"
        return None

    def _named(
        self,
        files: Mapping[Path, tuple[bytes | None, bytes | None]],
        held: Mapping[str, Mapping[str, object]],
        values: Mapping[str, object],
    ) -> tuple[str, str | None, str | None]:
        given = values.get("item")
        item = given if isinstance(given, str) and _is_item(given) else None
        # A suite's write names its field `field`; the frame's reset names it `path`.
        field_path = values.get("field", values.get("path"))
        if isinstance(field_path, str) and field_path in FIELDS and item is not None:
            return f"{label_of(field_path)} of {_words(item)}", item, field_path
        # A sweep's file made or gone is a change of its study, which stays.
        made = [
            self.item_of(path)
            for path, (was, now) in files.items()
            if was is None and not self.is_sweep(path)
        ]
        gone = [
            self.item_of(path)
            for path, (was, now) in files.items()
            if now is None and not self.is_sweep(path)
        ]
        made_items = [each for each in made if each is not None]
        gone_items = [each for each in gone if each is not None]
        if (
            len(made_items) == 1
            and len(gone_items) == 1
            and made_items[0].partition("/")[0] == gone_items[0].partition("/")[0]
        ):
            new, old = made_items[0], gone_items[0]
            return f"Rename of {_words(old)} to {new.partition('/')[2]}", new, None
        if made_items:
            first = made_items[0]
            return f"New {_and([_words(each) for each in made_items])}", item or first, None
        if gone_items:
            return f"Deletion of {_and([_words(each) for each in gone_items])}", item, None
        changed = list(dict.fromkeys(self.item_of(path) for path in files))
        if changed:
            words = [_words(each) if each is not None else "the results" for each in changed]
            single = [each for each in changed if each is not None]
            return (
                f"Change of {_and(words)}",
                item or (single[0] if len(single) == 1 else None),
                None,
            )
        for name, keyed in held.items():
            holder = self.holders.get(name)
            if holder is None or not keyed:
                continue
            model = next(iter(keyed)).partition(":")[0]
            reference = f"{holder.kind}/{model}"
            return f"{holder.title} of {_words(reference)}", item or reference, None
        return "Change of the project", item, None

    # -- undo and redo --------------------------------------------------------------------------

    def undo(
        self, opened: Opened, context: Context | None = None, *, expected: str | None = None
    ) -> Step | None:
        """Set the last step done back, and answer it; None where no step is done.

        Parameters
        ----------
        expected
            The id of the step that the caller means, or None for whichever is the last.

        Raises
        ------
        InvalidValueError
            If a file or key of the step changed outside the history, which empties it, the undo
            would remove a model whose build has not ended, which keeps it, or another step than
            the one expected is the last.
        """
        with self.lock:
            if expected is not None and (stands := self.stands(expected)) != "last":
                raise InvalidValueError(_NOT_LAST[stands])
            if not self.done:
                return None
            step = self.done[-1]
            with project_lock(self.root):
                self._apply(opened, step, context, back=True)
            self.done.pop()
            self.undone.append(step)
            self._said(opened, context, step, "undid")
            return step

    def redo(self, opened: Opened, context: Context | None = None) -> Step | None:
        """Set the last step undone forward again, and answer it; None where none is undone.

        Raises
        ------
        InvalidValueError
            As :meth:`undo` does.
        """
        with self.lock:
            if not self.undone:
                return None
            step = self.undone[-1]
            with project_lock(self.root):
                self._apply(opened, step, context, back=False)
            self.undone.pop()
            self.done.append(step)
            self._said(opened, context, step, "redid")
            return step

    def _said(self, opened: Opened, context: Context | None, step: Step, verb: str) -> None:
        self.turns += 1
        opened.queues_for(self.root).say(f"{verb} {step.label[:1].lower()}{step.label[1:]}")
        if context is not None:
            for topic in (*step.topics, TOPIC, "frame:log"):
                context.changed(topic)

    def _apply(self, opened: Opened, step: Step, context: Context | None, *, back: bool) -> None:
        # ``back`` sets each value to the one before the step, else to the one after it.
        verb = "undone" if back else "redone"
        try:
            keys = self._keys()
        except (OSError, UnicodeDecodeError, yaml.YAMLError):
            self._emptied(context)
            raise InvalidValueError(
                f"{PROJECT_FILENAME} cannot be read, so this edit cannot be {verb}. The history "
                "is cleared."
            ) from None
        self._check(step, keys, context, back=back)
        # A study whose sweep file goes stays: only an item's own file removes it.
        removed = [
            item
            for path, pair in step.files.items()
            if _wanted(pair, back) is None
            and not self.is_sweep(path)
            and (item := self.item_of(path)) is not None
        ]
        queue = opened.queues_for(self.root)
        with LOCK:
            busy = [
                entry.item for entry in queue.entries if entry.item in removed and not entry.ended
            ]
        if busy:
            raise InvalidValueError(
                f"{busy_words(str(busy[0]))}, before you {'undo' if back else 'redo'} this."
            )
        try:
            self._set(opened, step, keys, removed, back=back)
        except BaseException:
            # Set partway, the files match neither side of any step: the history is emptied,
            # and the recording around this undo keeps nothing of it.
            self.turns += 1
            self._emptied(context)
            raise

    def _set(
        self,
        opened: Opened,
        step: Step,
        keys: dict[str, object],
        removed: list[str],
        *,
        back: bool,
    ) -> None:
        for path, pair in step.files.items():
            target = _wanted(pair, back)
            if isinstance(target, bytes):
                path.parent.mkdir(parents=True, exist_ok=True)
                atomic_write_bytes(path, target)
            else:
                path.unlink(missing_ok=True)
        if step.keys:
            for key, key_pair in step.keys.items():
                # A window key the user moved on since is left as it is.
                if key in WINDOW_KEYS and keys.get(key, _ABSENT) != _wanted(key_pair, not back):
                    continue
                value = _wanted(key_pair, back)
                if value is _ABSENT:
                    keys.pop(key, None)
                else:
                    keys[key] = value
            write_project(self.root, ProjectFile.model_validate(keys))
        project = opened.project
        if project is not None and project.root == self.root:
            project.reload()
            for item in removed:
                project.window.close_item(item)
            gone = [name for kind, name in map(split_item, removed) if kind == "study"]
            project.studies.relist(gone)
        for name, keyed in step.held.items():
            holder = self.holders.get(name)
            if holder is not None:
                holder.hold(self.root, {key: _wanted(pair, back) for key, pair in keyed.items()})
        # Last, since a holder may keep a place for a value it is told to drop.
        self._forget(opened, step, removed, back=back)

    def _emptied(self, context: Context | None) -> None:
        self.clear()
        if context is not None:
            context.changed(TOPIC)

    def _keys(self) -> dict[str, object]:
        document = self.root / PROJECT_FILENAME
        raw = load_yaml(document.read_text(encoding="utf-8")) if document.is_file() else {}
        return dict(raw) if isinstance(raw, dict) else {}

    def _check(
        self, step: Step, keys: Mapping[str, object], context: Context | None, *, back: bool
    ) -> None:
        # What the history last left of the step must still be there. A history emptied names
        # its topic, so that every page's Edit menu offers no step the refusal took away.
        verb = "undone" if back else "redone"
        for path, pair in step.files.items():
            now = path.read_bytes() if path.is_file() else None
            if now != _wanted(pair, not back):
                self._emptied(context)
                raise InvalidValueError(
                    f"{path.relative_to(self.root).as_posix()} was changed outside the workbench "
                    f"since this edit, so it cannot be {verb}. The history is cleared."
                )
        for key, key_pair in step.keys.items():
            if key not in WINDOW_KEYS and keys.get(key, _ABSENT) != _wanted(key_pair, not back):
                self._emptied(context)
                raise InvalidValueError(
                    f"The project file's {key} was changed outside the workbench since this edit, "
                    f"so it cannot be {verb}. The history is cleared."
                )

    def _forget(self, opened: Opened, step: Step, removed: list[str], *, back: bool) -> None:
        changed = [
            item
            for path, pair in step.files.items()
            if _wanted(pair, back) is not None and (item := self.item_of(path)) is not None
        ]
        forget(opened, self.root, removed, changed)


def forget(opened: Opened, root: Path, removed: list[str], changed: list[str]) -> None:
    """Forget what the server holds of items whose files went or changed, each ``<kind>/<name>``.

    All that is held by a removed model's or study's name goes, and a failed build's *Retry* of a
    removed item; a changed model has its refusal forgotten, as a value's change does.
    """
    for item in removed:
        kind, name = split_item(item)
        if is_own_kind(kind) and (kind in MODEL_KINDS or kind == "study"):
            move_model(opened, root, kind, name, None)
        else:
            forget_retry(opened.queues_for(root), item)
    for item in changed:
        kind, name = split_item(item)
        if is_own_kind(kind) and kind in MODEL_KINDS:
            dismiss_held(root, kind, name)


def value_changed(step: Step) -> tuple[str, object, object] | None:
    """Return the one value a step changed: its path, and its value before and after.

    None for a step of more values than one, of a file made or gone, or of a value that is
    neither a number, a word nor a switch. A value a model's file does not hold is its default's.
    """
    if step.held or any(key not in WINDOW_KEYS for key in step.keys) or len(step.files) != 1:
        return None
    ((path, (before, after)),) = step.files.items()
    if before is None or after is None:
        return None
    try:
        was, now = (_leaves(load_yaml(each.decode("utf-8"))) for each in (before, after))
    except (UnicodeDecodeError, yaml.YAMLError):
        return None
    changed = [key for key in {**was, **now} if was.get(key, _ABSENT) != now.get(key, _ABSENT)]
    if len(changed) != 1:
        return None
    # A study's override is held under its path, which holds dots of its own.
    name = changed[0][-1] if "." in changed[0][-1] else ".".join(changed[0])
    results = path.name == RESULTS_FILENAME
    values = []
    for held in (was, now):
        stated = {".".join(key): each for key, each in held.items()}
        value = held.get(changed[0], _ABSENT)
        if value is _ABSENT:
            if results or changed[0][0] == "overrides":
                return None
            value = _default_of(name, stated.get)
        numeric = isinstance(value, int | float) and not isinstance(value, bool)
        if not numeric and (results or not isinstance(value, bool | str)):
            return None
        values.append(value)
    return name, values[0], values[1]


def _default_of(path: str, stated: Callable[[str], object]) -> object:
    try:
        has_default, found = read_default(path, stated)
    except UnknownCasePathError:
        return None
    return found if has_default else None


def _leaves(found: object, at: tuple[str, ...] = ()) -> dict[tuple[str, ...], object]:
    if isinstance(found, Mapping) and found:
        entries = [(str(key), value) for key, value in found.items()]
    elif isinstance(found, list) and found:
        entries = [(str(k), value) for k, value in enumerate(found)]
    else:
        return {at: found}
    return {
        leaf: value for key, each in entries for leaf, value in _leaves(each, (*at, key)).items()
    }


def _wanted[T](pair: tuple[T, T], back: bool) -> T:
    # The value a step sets: the one before it going back, else the one after it.
    return pair[0] if back else pair[1]


def _is_item(reference: str) -> bool:
    kind, _, name = reference.partition("/")
    return (is_own_kind(kind) or is_plugin_kind(kind)) and bool(name)


def _words(item: str) -> str:
    kind, _, name = item.partition("/")
    if is_plugin_kind(kind):
        added = plugin_kinds().get(kind)
        noun = added.one if added is not None else kind.partition(":")[2]
    else:
        noun = kind if kind == "study" else f"{kind} model"
    return f"{noun} {name}"


def _and(words: list[str]) -> str:
    return words[0] if len(words) == 1 else f"{', '.join(words[:-1])} and {words[-1]}"
