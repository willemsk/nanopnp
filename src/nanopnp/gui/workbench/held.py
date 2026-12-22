"""What the server holds of a model beside its file: its builds, its unsaved values, its queue."""

from __future__ import annotations

from typing import TYPE_CHECKING

from nanopnp.core.errors import InvalidValueError
from nanopnp.gui.web.builds import move_held
from nanopnp.gui.web.continuum import move_edits
from nanopnp.gui.web.molecular import move_drafts
from nanopnp.gui.web.physics import move_chosen
from nanopnp.gui.web.queue import LOCK

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.api.project import Project
    from nanopnp.gui.web.queue import Queue
    from nanopnp.io.models import ModelKind

__all__ = ["forget_retry", "move_model", "refuse_busy"]


def refuse_busy(queue: Queue, item: str, doing: str) -> None:
    """Refuse a change of an item while a build of it waits or runs; ``doing`` names the change."""
    if any(entry.item == item and not entry.ended for entry in queue.entries):
        raise InvalidValueError(
            f"{item.partition('/')[2]} is being built. Wait for the build to end, or cancel it, "
            f"before you {doing} the model."
        )


def forget_retry(queue: Queue, item: str) -> None:
    """Take *Retry* from an item's ended entries, which would act on its old name."""
    with LOCK:
        for entry in queue.entries:
            if entry.item == item:
                entry.again = None


def move_model(queue: Queue, project: Project, kind: ModelKind, name: str, new: str | None) -> None:
    """Hold what the server keeps of a model under its new name, or with None forget it."""
    move_held(project.root, kind, name, new)
    if kind == "molecular":
        move_drafts(project.root, name, new)
    if kind == "continuum":
        move_edits(project.root, name, new)
    if kind == "physics":
        move_chosen(project.root, name, new)
    forget_retry(queue, f"{kind}/{name}")
