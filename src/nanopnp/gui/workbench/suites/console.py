"""The console's Python side: its lines, and the source sent, interrupted or restarted."""

from __future__ import annotations

from typing import TYPE_CHECKING

from nanopnp.core.errors import InvalidValueError
from nanopnp.gui.workbench.console import PLUGIN, Console
from nanopnp.gui.workbench.suites.served import project_of

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.api.project import Project
    from nanopnp.core.plugins import Handler
    from nanopnp.gui.workbench.interface import Context
    from nanopnp.gui.workbench.opened import Opened

__all__ = ["NAME", "ConsoleSide"]

NAME = PLUGIN
"""The plugin the console's tab reads and writes through."""


class ConsoleSide:
    """The console's reads and writes, over the console of the project open."""

    def __init__(self, opened: Opened) -> None:
        """Keep what the workbench has open, as every suite's side does."""
        self.opened = opened

    def _console(self, project: Project) -> Console:
        return self.opened.consoles.of(project.root, self.opened.events)

    def lines(self, context: Context, after: object = 0) -> object:
        """Return the lines numbered after ``after`` and the state, as the stream sends them."""
        try:
            first = int(str(after))
        except ValueError:
            raise InvalidValueError(f"The line number {after} is not a whole number.") from None
        project = context.project
        if project is None:
            return {"root": None, "lines": [], "state": None}
        console = self._console(project)
        return {"root": str(project.root), "lines": console.lines(first), "state": console.state()}

    def run(self, context: Context, root: str, source: str) -> object:
        """Run ``source`` in the console's process, started at need; answer its line's number."""
        console = self._console(project_of(context, root))
        return {"n": console.run(source)}

    def interrupt(self, context: Context, root: str) -> object:
        """Raise :class:`KeyboardInterrupt` in the source the console runs."""
        console = self._console(project_of(context, root))
        console.interrupt()
        return console.state()

    def restart(self, context: Context, root: str) -> object:
        """End the console's process and every name set in it; the next source starts another."""
        console = self._console(project_of(context, root))
        console.restart()
        return console.state()

    def reads(self) -> dict[str, Handler]:
        """Return the reads by the names the page calls them by."""
        return {"lines": self.lines}

    def writes(self) -> dict[str, Handler]:
        """Return the writes by the names the page calls them by."""
        return {"run": self.run, "interrupt": self.interrupt, "restart": self.restart}
