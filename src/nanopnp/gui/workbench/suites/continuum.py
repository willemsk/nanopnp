"""Continuum's Python side: the reads that build its tools' forms and views, and its writes."""

from __future__ import annotations

from typing import TYPE_CHECKING

from nanopnp.core.errors import UnknownNameError
from nanopnp.gui.web.screens import SUITES
from nanopnp.gui.workbench.forms import ToolEntry

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.core.plugins import Handler
    from nanopnp.gui.web.screens import Tool
    from nanopnp.gui.workbench.interface import Context
    from nanopnp.gui.workbench.opened import Opened

__all__ = ["NAME", "REBUILD_PAUSE_S", "SCENE_TOPICS", "TOPIC", "ContinuumSide"]

NAME = "continuum"
"""The plugin Continuum's front end reads and writes through."""

TOPIC = "continuum:model"
"""The topic a write of a continuum model names; Continuum's forms and views read again on it."""

SCENE_TOPICS = (TOPIC, "frame:queue")
"""The topics on which Continuum's views read their scenes again."""

REBUILD_PAUSE_S = 0.5
"""How long after a grip's last move Region's build starts, in seconds."""


class ContinuumSide:
    """Continuum's reads and writes, each over the project ``opened`` holds when it is called."""

    def __init__(self, opened: Opened) -> None:
        self.opened = opened

    def tools(self, context: Context) -> object:
        """Return Continuum's tools in their order, each with its title, case paths and topics."""
        return [
            ToolEntry(
                id=f"{NAME}:{tool.id}",
                title=tool.title,
                paths=[*tool.fields, *tool.parts, *tool.conditional],
                topics=[TOPIC, "frame:queue"],
            ).model_dump(mode="json")
            for tool in _suite_tools()
        ]

    def reads(self) -> dict[str, Handler]:
        """Return the reads by the names the page calls them by."""
        return {"tools": self.tools}

    def writes(self) -> dict[str, Handler]:
        """Return the writes by the names the page calls them by."""
        return {}


def _suite_tools() -> tuple[Tool, ...]:
    return next(each for each in SUITES if each.id == NAME).tools


def _tool(tool: str) -> Tool:
    noun = tool.removeprefix(f"{NAME}:")
    found = next((each for each in _suite_tools() if each.id == noun), None)
    if found is None:
        raise UnknownNameError(f"Continuum has no tool {tool!r}.")
    return found
