"""Study's Python side: the reads that build its tools' forms and views, and its writes."""

from __future__ import annotations

from typing import TYPE_CHECKING

from nanopnp.core.errors import UnknownNameError
from nanopnp.gui.web.screens import SUITES
from nanopnp.gui.workbench.forms import ServedForm, ToolEntry

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.core.plugins import Handler
    from nanopnp.gui.web.screens import Tool
    from nanopnp.gui.workbench.interface import Context
    from nanopnp.gui.workbench.opened import Opened

__all__ = ["NAME", "RUN_TOPIC", "SCENE_TOPICS", "TOPIC", "StudySide"]

NAME = "study"
"""The plugin Study's front end reads and writes through."""

TOPIC = "study:study"
"""The topic a write of a study's file names; Study's forms and views read again on it."""

RUN_TOPIC = "study:run"
"""The topic of a followed run that moved: its state, its bands or its Newton steps."""

SCENE_TOPICS = (TOPIC, "frame:queue")
"""The topics on which Study's forms and views read again."""


class StudySide:
    """Study's reads and writes, each over the project ``opened`` holds when it is called.

    A read takes the item, ``study/<name>``, and a write the folder of the project its page laid
    out, ``root``: one that names another project acts on nothing.
    """

    def __init__(self, opened: Opened) -> None:
        self.opened = opened

    # -- the reads ---------------------------------------------------------------------------

    def tools(self, context: Context) -> object:
        """Return Study's tools in their order, each with its title, case paths and topics."""
        return [
            ToolEntry(
                id=f"{NAME}:{tool.id}",
                title=tool.title,
                paths=[*tool.fields, *tool.parts, *tool.conditional],
                topics=list(SCENE_TOPICS),
            ).model_dump(mode="json")
            for tool in _suite_tools()
        ]

    def pane(self, context: Context, item: str, tool: str) -> object:
        """Return the form of ``tool`` for the study ``item``."""
        _tool(tool)
        return ServedForm(sections=[]).model_dump(mode="json")

    def reads(self) -> dict[str, Handler]:
        """Return the reads by the names the page calls them by."""
        return {"tools": self.tools, "pane": self.pane}

    def writes(self) -> dict[str, Handler]:
        """Return the writes by the names the page calls them by."""
        return {}


def _suite_tools() -> tuple[Tool, ...]:
    return next(each for each in SUITES if each.id == NAME).tools


def _tool(tool: str) -> Tool:
    noun = tool.removeprefix(f"{NAME}:")
    for each in _suite_tools():
        if each.id == noun:
            return each
    raise UnknownNameError(f"Study has no tool {tool!r}.")
