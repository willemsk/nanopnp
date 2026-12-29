"""Molecular's side of the workbench: its reads and writes by name, and what it holds of a model."""

from __future__ import annotations

import threading
from pathlib import Path
from typing import TYPE_CHECKING, Any

from nanopnp.gui.web.molecular import held_drafts, held_staged, hold_drafts, hold_staged
from nanopnp.gui.workbench.held import forget_folder, rekey
from nanopnp.gui.workbench.history import Holder
from nanopnp.gui.workbench.suites.molecular.read import Key, _MolecularRead
from nanopnp.gui.workbench.suites.molecular.scenes import _MolecularScenes
from nanopnp.gui.workbench.suites.molecular.writes import _MolecularWrites
from nanopnp.gui.workbench.suites.served import Exposing

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.core.plugins import Handler
    from nanopnp.gui.workbench.interface import Context
    from nanopnp.gui.workbench.opened import Opened


class MolecularSide:
    """Molecular's reads and writes, each over the project ``opened`` holds when it is called.

    A read takes the item, ``molecular/<name>``, or the model's name, and a write the folder of
    the project its page laid out, ``root``: one that names another project acts on nothing.
    What is shown, the look, Charge edit's edit in hand and the warnings dismissed, is held here
    by project and model: every tab shares it, and a restart forgets it. Prepare's draft and the
    staged edits are the model's own (``gui/web/molecular.py``).
    """

    def __init__(self, opened: Opened) -> None:
        self.opened = opened
        self.lock = threading.Lock()
        self.looks: dict[Key, dict[str, Any]] = {}
        self.edits: dict[Key, dict[str, Any]] = {}
        self.dismissed: dict[Key, set[str]] = {}
        self.exposing = Exposing("molecular")
        self._read = _MolecularRead(opened, self)
        self._scenes = _MolecularScenes(self._read)
        self._writes = _MolecularWrites(opened, self, self._read)
        opened.hold("prepare", Holder("Prepare's values", "molecular", held_drafts, hold_drafts))
        opened.hold("staged", Holder("Staged edits", "molecular", held_staged, hold_staged))
        opened.follows("molecular", self._moved)
        opened.forgets(self._forget)

    def _moved(self, root: Path, name: str, new: str | None) -> None:
        with self.lock:
            rekey((self.looks, self.edits, self.dismissed), root, name, new)

    def _forget(self, root: Path) -> None:
        with self.lock:
            forget_folder((self.looks, self.edits, self.dismissed), root)

    def tools(self, context: Context) -> object:
        """Return Molecular's tools in their order, each with its title, case paths and topics."""
        return self._scenes.tools(context)

    def pane(self, context: Context, item: str, tool: str) -> object:
        """Return the form of ``tool`` for the molecular model ``item``."""
        return self._scenes.pane(context, item, tool)

    def states(self, context: Context, item: str = "") -> object:
        """Return each tool's state for ``item``, by tool id; none for an item not a molecular's.

        With no item, each molecular model's, by item.
        """
        return self._scenes.states(context, item)

    def set(  # noqa: PLR0913 - a form's write names one of these
        self,
        context: Context,
        root: str,
        item: str,
        tool: str,
        field: str | None = None,
        value: object = None,
        reset: bool = False,
        action: str | None = None,
        file: object = None,
    ) -> object:
        """Set ``field``, reset it, take a ``file`` from this computer, or run ``action``.

        ``file`` is the :class:`~nanopnp.gui.workbench.interface.Upload` a multipart write hands
        over.

        Saving a variant answers ``{select: "molecular/<name>"}``, which the host selects, and a
        PQR file names *View* beside it, the first tool whose form the file does not hold.
        """
        return self._writes.set(context, root, item, tool, field, value, reset, action, file)

    def reads(self) -> dict[str, Handler]:
        """Return the reads by the names the page calls them by."""
        return {
            "tools": self.tools,
            "pane": self.pane,
            "states": self.states,
            "scene": self._scenes.scene,
            "file": self._scenes.file,
            "groups": self._scenes.groups,
            "titration": self._scenes.titration,
            "rmsd": self._scenes.rmsd,
            "exposed": self._scenes.exposed,
        }

    def writes(self) -> dict[str, Handler]:
        """Return the writes by the names the page calls them by."""
        return {
            "set": self.set,
            "shown": self._writes.shown,
            "switch": self._writes.switch,
            "pick": self._writes.pick,
            "frame": self._writes.frame,
        }
