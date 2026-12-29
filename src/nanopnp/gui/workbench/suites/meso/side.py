"""Meso's side of the workbench: its reads and writes by name, and what it holds of a model."""

from __future__ import annotations

import shutil
import threading
from collections.abc import Mapping
from pathlib import Path
from typing import TYPE_CHECKING

from nanopnp.gui.geometry import EditorState
from nanopnp.gui.web.continuum import held_edits, hold_edits
from nanopnp.gui.web.meso import MesoModel
from nanopnp.gui.workbench.held import rekey
from nanopnp.gui.workbench.history import Holder
from nanopnp.gui.workbench.interface import Context
from nanopnp.gui.workbench.suites.meso.outline import _MesoOutline
from nanopnp.gui.workbench.suites.meso.read import Key, _Held, _MesoRead
from nanopnp.gui.workbench.suites.meso.shown import _MesoShown
from nanopnp.gui.workbench.suites.meso.writes import _MesoWrites

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.core.plugins import Handler
    from nanopnp.gui.workbench.opened import Opened


class MesoSide:
    """Meso's reads and writes, each over the project ``opened`` holds when it is called.

    A read takes the item, ``continuum/<name>``, or the model's name, and a write the folder of
    the project its page laid out, ``root``: one that names another project acts on nothing.
    What is shown, the tool, the picture, the residue picked, Density's point, the overlay, the
    charge map's layer and range and the vertex chosen, is held here by project and model: every
    tab shares it, and a restart forgets it. The held edit of the outline is the model's own.
    """

    def __init__(self, opened: Opened) -> None:
        self.opened = opened
        self.lock = threading.Lock()
        self.kept: dict[Key, _Held] = {}
        self._read = _MesoRead(opened, self)
        self._shown = _MesoShown(opened, self._read)
        self._editing = _MesoOutline(opened, self, self._read)
        self._writes = _MesoWrites(opened, self._read, self._editing)
        opened.hold("outline", Holder("Outline", "continuum", held_edits, self._hold_outline))
        opened.follows("continuum", self._moved)
        opened.forgets(self._forget)

    def _moved(self, root: Path, name: str, new: str | None) -> None:
        with self.lock:
            held = self.kept.get((str(root), name))
            rekey((self.kept,), root, name, new)
        if held is None or held.assess is None:
            return
        if new is None:
            held.assess.terminate()
            if held.folder is not None:
                shutil.rmtree(held.folder, ignore_errors=True)
            return
        # The measure under way is read on under the new name.
        self._editing._watch_assess(str(root), new)

    def _forget(self, root: Path) -> None:
        with self.lock:
            names = [name for folder, name in self.kept if folder == str(root)]
        for name in names:
            self._moved(root, name, None)

    def model(self, context: Context, item: str) -> MesoModel:
        """Return the continuum model ``item`` names, over the window's queue."""
        return self._read.model(context, item)

    def tools(self, context: Context) -> object:
        """Return Meso's tools in their order, each with its title, case paths and topics."""
        return self._shown.tools(context)

    def pane(self, context: Context, item: str, tool: str) -> object:
        """Return the form of ``tool`` for the continuum model ``item``."""
        return self._shown.pane(context, item, tool)

    def states(self, context: Context, item: str = "") -> object:
        """Return each tool's state for ``item``, by tool id; none for an item not a continuum's.

        With no item, each continuum model's, by item.
        """
        return self._shown.states(context, item)

    def scene(self, context: Context, model: str, **_view: str) -> object:
        """Return the molecule from the side, cut at the axis, or one subunit with its wedge."""
        return self._shown.scene(context, model, **_view)

    def set(
        self,
        context: Context,
        root: str,
        item: str,
        tool: str,
        field: str | None = None,
        value: object = None,
        reset: bool = False,
        action: str | None = None,
    ) -> object:
        """Set ``field``, reset it, or run ``action``, in ``tool``'s form of ``item``.

        Saving the held edit answers ``{select: "continuum/<name>"}``, which the host selects.
        """
        return self._writes.set(context, root, item, tool, field, value, reset, action)

    def vertex(
        self, context: Context, root: str, model: str, index: int, r_nm: float, z_nm: float
    ) -> object:
        """Move vertex ``index`` of the held edit to (r, z), and choose it."""
        return self._editing.vertex(context, root, model, index, r_nm, z_nm)

    def tool(self, context: Context, root: str, model: str, id: str) -> object:
        """Press a tool of Outline's map strip on the held edit's selection."""
        return self._editing.tool(context, root, model, id)

    def insert(self, context: Context, root: str, model: str, edge: int) -> object:
        """Insert a vertex at the middle of edge ``edge`` of the held edit, and choose it."""
        return self._editing.insert(context, root, model, edge)

    def remove(self, context: Context, root: str, model: str, index: int) -> object:
        """Delete vertex ``index`` of the held edit; a loop of three keeps it."""
        return self._editing.remove(context, root, model, index)

    def reads(self) -> dict[str, Handler]:
        """Return the reads by the names the page calls them by."""
        return {
            "tools": self.tools,
            "pane": self.pane,
            "states": self.states,
            "scene": self.scene,
            "file": self._shown.file,
            "map": self._shown.map,
            "marks": self._shown.marks,
            "value": self._shown.value,
            "residues": self._shown.residues,
            "vertices": self._shown.vertices,
        }

    def writes(self) -> dict[str, Handler]:
        """Return the writes by the names the page calls them by."""
        return {
            "set": self.set,
            "shown": self._writes.shown,
            "pick": self._writes.pick,
            "probe": self._writes.probe,
            "switch": self._writes.switch,
            "vertex": self.vertex,
            "choose": self._editing.choose,
            "insert": self.insert,
            "remove": self.remove,
            "select": self._editing.select,
            "shift": self._editing.shift,
            "tool": self.tool,
            "paste": self._editing.paste,
            "pick-vertex": self._editing.pick_vertex,
            "edit-vertex": self._editing.edit_vertex,
        }

    def _hold_outline(self, root: Path, states: Mapping[str, object | None]) -> None:
        # An outline set back by the history moves as an edit does: its last measure no longer
        # holds, and the vertex chosen stays inside the loop. A step that changes the vertex
        # count leaves the chosen vertex alone selected, so no index comes to name another.
        before = held_edits(root)
        hold_edits(root, states)
        after = held_edits(root)
        for name in states:
            with self.lock:
                held = self.kept.setdefault((str(root), name), _Held())
            state, old = after.get(name), before.get(name)
            held.edits += 1
            if held.assess is None:
                held.assessed = None
            if not isinstance(state, EditorState) or held.chosen is None:
                held.choose(None)
                continue
            count = len(state.vertices)
            same = isinstance(old, EditorState) and len(old.vertices) == count
            chosen = min(held.chosen, count - 1)
            held.choose(chosen, held.selected if same else (chosen,))
