"""Meso's Python side: the reads that build its tools' forms and views, and its writes."""

from __future__ import annotations

from typing import TYPE_CHECKING

from nanopnp.gui.web.screens import SUITES
from nanopnp.gui.workbench.forms import ToolEntry
from nanopnp.gui.workbench.suites.continuum import TOPIC

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.core.plugins import Handler
    from nanopnp.gui.web.screens import Tool
    from nanopnp.gui.workbench.interface import Context
    from nanopnp.gui.workbench.opened import Opened

__all__ = ["NAME", "SCENE_TOPICS", "TOPIC", "MesoSide"]

NAME = "meso"
"""The plugin Meso's front end reads and writes through."""

SCENE_TOPICS = (TOPIC, "frame:queue", "frame:settings", "meso:look")
"""The topics on which Meso's views read their scenes again; ``meso:look`` names a change of
what the views show that no file holds, as the tool shown, a pick or a probe."""


class MesoSide:
    """Meso's reads and writes over the opened project: its tools of a continuum model."""

    def __init__(self, opened: Opened) -> None:
        self.opened = opened

    def tools(self, context: Context) -> object:
        """Return Meso's tools in their order, each with its title, case paths and topics."""
        return [
            ToolEntry(
                id=f"{NAME}:{tool.id}",
                title=tool.title,
                paths=[*tool.fields, *tool.parts, *tool.conditional],
                topics=[TOPIC, "frame:queue", "meso:look"],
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
