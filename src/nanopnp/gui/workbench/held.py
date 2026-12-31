"""What the server holds of a model beside its file: its builds, its unsaved values, its queue."""

from __future__ import annotations

from collections.abc import Iterable, Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import TYPE_CHECKING, Any

from nanopnp.core.errors import InvalidValueError
from nanopnp.gui.web.builds import forget_held, move_held
from nanopnp.gui.web.continuum import forget_edits, move_edits
from nanopnp.gui.web.meso import forget_renders
from nanopnp.gui.web.molecular import forget_drafts, move_drafts
from nanopnp.gui.web.physics import forget_chosen, move_chosen
from nanopnp.gui.web.queue import LOCK
from nanopnp.io.models import MODEL_KINDS

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.api.project import Project
    from nanopnp.gui.web.queue import Queue
    from nanopnp.gui.workbench.opened import Opened
    from nanopnp.io.project import ItemKind

__all__ = [
    "busy_words",
    "disown_runs",
    "forget_folder",
    "forget_project",
    "forget_retry",
    "making",
    "move_model",
    "refuse_busy",
    "rekey",
]


def refuse_busy(queue: Queue, item: str, doing: str) -> None:
    """Refuse a change of an item while a build or a run of it waits or runs.

    ``doing`` names the change.
    """
    with LOCK:
        busy = any(entry.item == item and not entry.ended for entry in queue.entries)
    if busy:
        noun = "study" if item.startswith("study/") else "model"
        raise InvalidValueError(f"{busy_words(item)}, before you {doing} the {noun}.")


def busy_words(item: str) -> str:
    """Return why an item in the queue is not changed, up to what the change is."""
    kind, _, name = item.partition("/")
    if kind == "study":
        return f"A run of {name} is queued or running. Wait for it to end, or cancel it"
    return f"{name} is being built. Wait for the build to end, or cancel it"


def forget_retry(queue: Queue, item: str) -> None:
    """Take *Retry* from an item's ended entries, which would act on its old name."""
    with LOCK:
        for entry in queue.entries:
            if entry.item == item:
                entry.again = None


def disown_runs(queue: Queue, study: str) -> None:
    """Take a study's ended entries from it, so that no later study of its name lists them."""
    with LOCK:
        for entry in queue.entries:
            if entry.study == study and entry.ended:
                entry.study, entry.counted = "", False


def move_model(opened: Opened, root: Path, kind: ItemKind, name: str, new: str | None) -> None:
    """Hold what the server keeps of a model or a study under its new name, or with None forget it.

    It is called with None too where an item is made, since another program may have deleted one of
    that name, and what is held of it is not the new one's.
    """
    move_held(root, kind, name, new)
    if kind == "molecular":
        move_drafts(root, name, new)
    if kind == "continuum":
        move_edits(root, name, new)
    if kind == "physics":
        move_chosen(root, name, new)
    for moved in opened.followers.get(kind, ()):
        moved(root, name, new)
    forget_retry(opened.queues_for(root), f"{kind}/{name}")


@contextmanager
def making(opened: Opened, project: Project) -> Iterator[None]:
    """Forget what is held by the name of each model that the block adds to the project."""
    before = {(kind, name) for kind in MODEL_KINDS for name in project.items(kind)}
    yield
    for kind in MODEL_KINDS:
        for name in project.items(kind):
            if (kind, name) not in before:
                move_model(opened, project.root, kind, name, None)


def forget_project(opened: Opened, root: Path) -> None:
    """Forget everything held for the folder of an earlier project, where another is made in it.

    What still waits or runs for the earlier one is stopped.
    """
    opened.forget(root)
    forget_held(root)
    forget_drafts(root)
    forget_edits(root)
    forget_chosen(root)
    forget_renders(root)
    # What a plugin's tools hold; the suites' own holders read the tables emptied above.
    for holder in list(opened.holders.values()):
        held = holder.held(root)
        if held:
            holder.hold(root, dict.fromkeys(held))


def forget_folder(tables: Iterable[dict[Any, Any] | set[Any]], root: Path) -> None:
    """Drop each entry of ``tables`` whose key names the project's folder just before its last part.

    The folder is a path or its text.
    """
    for table in tables:
        _drop(table, [key for key in table if key[-2] in (root, str(root))])


def rekey(
    tables: Iterable[dict[Any, Any] | set[Any]], root: Path, name: str, new: str | None
) -> None:
    """Move each entry of ``tables`` held for an item to its new name, or with None drop it.

    A key ends in the project's folder as text and the item's name; what stands before them, as a
    browser tab, stays.
    """
    at, then = (str(root), name), (str(root), new)
    for table in tables:
        if new is not None:
            _drop(table, [key for key in table if key[-2:] == then])
        found = [key for key in table if key[-2:] == at]
        if new is not None:
            for key in found:
                if isinstance(table, dict):
                    table[*key[:-1], new] = table[key]
                else:
                    table.add((*key[:-1], new))
        _drop(table, found)


def _drop(table: dict[Any, Any] | set[Any], keys: Iterable[Any]) -> None:
    for key in keys:
        if isinstance(table, dict):
            del table[key]
        else:
            table.discard(key)
