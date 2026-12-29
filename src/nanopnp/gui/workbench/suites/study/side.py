"""Study's side of the workbench: its reads and writes by name, and what it holds of a study."""

from __future__ import annotations

import threading
from pathlib import Path
from typing import TYPE_CHECKING

from nanopnp.gui.workbench.held import forget_folder, rekey
from nanopnp.gui.workbench.suites.study.acts import _StudyActs
from nanopnp.gui.workbench.suites.study.read import _Held, _StudyRead
from nanopnp.gui.workbench.suites.study.shown import _StudyShown
from nanopnp.gui.workbench.suites.study.sweeps import _StudySweeps
from nanopnp.gui.workbench.suites.study.words import NAME, Key
from nanopnp.gui.workbench.suites.study.writes import _StudyWrites

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.core.plugins import Handler
    from nanopnp.gui.workbench.interface import Context
    from nanopnp.gui.workbench.opened import Opened


class StudySide:
    """Study's reads and writes, each over the project ``opened`` holds when it is called.

    A read takes the item, ``study/<name>``, or the study's name, and a write the folder of the
    project its page laid out, ``root``: one that names another project acts on nothing. What no
    file holds, the whole case shown, the run picked, the sweeps opened and the adders' typed boxes,
    is held here by project and study: every tab shares it, and a restart forgets it.
    """

    def __init__(self, opened: Opened) -> None:
        self.opened = opened
        self.lock = threading.Lock()
        self.kept: dict[Key, _Held] = {}
        self._read = _StudyRead(opened, self)
        self._shown = _StudyShown(opened, self._read)
        self._acts = _StudyActs(opened, self._read, self._shown)
        self._sweeps = _StudySweeps(opened, self._read)
        self._writes = _StudyWrites(opened, self._read, self._acts, self._sweeps)
        opened.follows(NAME, self._moved)
        opened.forgets(self._forget)

    def _moved(self, root: Path, name: str, new: str | None) -> None:
        with self.lock:
            rekey((self.kept,), root, name, new)

    def _forget(self, root: Path) -> None:
        with self.lock:
            forget_folder((self.kept,), root)

    def tools(self, context: Context) -> object:
        """Return Study's tools in their order, each with its title, case paths and topics."""
        return self._shown.tools(context)

    def pane(self, context: Context, item: str, tool: str) -> object:
        """Return the form of ``tool`` for the study ``item``."""
        return self._shown.pane(context, item, tool)

    def states(self, context: Context, item: str = "") -> object:
        """Return each tool's state for ``item``: Runs' the newest run's, the others none.

        A newest run that is out of date names the change that made it so.

        With no item, each study's, by item.
        """
        return self._shown.states(context, item)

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
        """Set ``field``, reset it, or run ``action``, in ``tool``'s form of ``item``.

        ``file`` is the :class:`~nanopnp.gui.workbench.interface.Upload` a multipart write hands
        over, a CSV of points.
        """
        return self._writes.set(context, root, item, tool, field, value, reset, action, file)

    def reads(self) -> dict[str, Handler]:
        """Return the reads by the names the page calls them by."""
        return {
            "tools": self.tools,
            "pane": self.pane,
            "states": self.states,
            "case": self._shown.case,
            "map": self._shown.map,
            "points": self._shown.points,
            "runs": self._shown.runs,
            "convergence": self._shown.convergence,
            "rungs": self._shown.rungs,
            "manifest": self._shown.manifest,
            "differences": self._shown.differences,
        }

    def writes(self) -> dict[str, Handler]:
        """Return the writes by the names the page calls them by."""
        return {
            "set": self.set,
            "shown": self._writes.shown,
            "pick": self._writes.pick,
            "fold": self._writes.fold,
            "open": self._writes.open,
            "run-unrun": self._acts.run_unrun,
        }
