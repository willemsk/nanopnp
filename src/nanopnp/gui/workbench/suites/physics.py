"""Physics' Python side: the reads that build its tools' forms and views, and its writes."""

from __future__ import annotations

from typing import TYPE_CHECKING

from nanopnp.core.errors import InvalidValueError
from nanopnp.gui.web.screens import SUITES
from nanopnp.gui.workbench.forms import ToolEntry

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.core.plugins import Handler
    from nanopnp.gui.workbench.interface import Context
    from nanopnp.gui.workbench.opened import Opened

__all__ = ["NAME", "TOPIC", "PhysicsSide"]

NAME = "physics"
"""The plugin Physics' front end reads and writes through."""

TOPIC = "physics:model"
"""The topic a write of a physics model names; Physics' forms and views read again on it."""


def _unserved(name: str) -> InvalidValueError:
    return InvalidValueError(f"Physics' {name} is not served yet.")


class PhysicsSide:
    """Physics' reads and writes, each over the project ``opened`` holds when it is called.

    A read takes the item, ``physics/<name>``, or the model's name, and a write the folder of the
    project its page laid out, ``root``: one that names another project acts on nothing.
    """

    def __init__(self, opened: Opened) -> None:
        self.opened = opened

    def tools(self, context: Context) -> object:
        """Return Physics' tools in their order, each with its title, case paths and topics."""
        suite = next(each for each in SUITES if each.id == NAME)
        return [
            ToolEntry(
                id=f"{NAME}:{tool.id}",
                title=tool.title,
                paths=[*tool.fields, *tool.parts, *tool.conditional],
                topics=[TOPIC],
            ).model_dump(mode="json")
            for tool in suite.tools
        ]

    def pane(self, context: Context, item: str, tool: str) -> object:
        """Return the form of ``tool`` for the physics model ``item``."""
        raise _unserved("form")

    def equations(self, context: Context, model: str) -> object:
        """Return the equations' scene of the physics model ``model``."""
        raise _unserved("equations' scene")

    def electrolyte(self, context: Context, model: str) -> object:
        """Return the plot's scene of the electrolyte's corrections of ``model``."""
        raise _unserved("electrolyte's plot")

    def conditions(self, context: Context, model: str) -> object:
        """Return the map's scene of the boundaries ``model`` sets, on the shown study's plane."""
        raise _unserved("conditions' map")

    def marks(self, context: Context, model: str) -> object:
        """Return the conditions map's marks: the picked boundary, its write and its context."""
        raise _unserved("conditions' marks")

    def names(self, context: Context, model: str) -> object:
        """Return the table of ``model``'s variable names."""
        raise _unserved("names' table")

    def exposed(self, context: Context, model: str) -> object:
        """Return the table of the values ``model`` exposes."""
        raise _unserved("exposed values' table")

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
        """Set ``field``, reset it, or run ``action``, in ``tool``'s form of ``item``."""
        raise _unserved("write")

    def pick(self, context: Context, root: str, model: str, id: str | None = None) -> object:
        """Pick the boundary ``id`` on ``model``'s conditions map, or none."""
        raise _unserved("pick")

    def reads(self) -> dict[str, Handler]:
        """Return the reads by the names the page calls them by."""
        return {
            "tools": self.tools,
            "pane": self.pane,
            "equations": self.equations,
            "electrolyte": self.electrolyte,
            "conditions": self.conditions,
            "marks": self.marks,
            "names": self.names,
            "exposed": self.exposed,
        }

    def writes(self) -> dict[str, Handler]:
        """Return the writes by the names the page calls them by."""
        return {"set": self.set, "pick": self.pick}
