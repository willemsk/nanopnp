"""Molecular's Python side: the reads that build its tools' forms and views, and its writes."""

from __future__ import annotations

import threading
from typing import TYPE_CHECKING

from nanopnp.core.errors import InvalidValueError, UnknownNameError
from nanopnp.gui.web.builds import tool_states
from nanopnp.gui.web.molecular import MolecularModel
from nanopnp.gui.web.screens import SUITES
from nanopnp.gui.workbench.forms import ToolEntry, ToolState
from nanopnp.gui.workbench.suites.served import Exposing

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.core.plugins import Handler
    from nanopnp.gui.web.screens import Tool
    from nanopnp.gui.workbench.interface import Context
    from nanopnp.gui.workbench.opened import Opened

__all__ = ["NAME", "SCENE_TOPICS", "TOPIC", "MolecularSide"]

NAME = "molecular"
"""The plugin Molecular's front end reads and writes through."""

TOPIC = "molecular:model"
"""The topic a write of a molecular model names; Molecular's forms and views read again on it."""

SCENE_TOPICS = (TOPIC, "frame:queue", "frame:settings")
"""The topics on which Molecular's views read their scenes again."""

Key = tuple[str, str]

# Until the suite's forms and views are served, each of their calls is refused.
UNSERVED = "Molecular's tools are not served yet: open them with nanopnp gui --classic."


class MolecularSide:
    """Molecular's reads and writes, each over the project ``opened`` holds when it is called.

    A read takes the item, ``molecular/<name>``, or the model's name, and a write the folder of
    the project its page laid out, ``root``: one that names another project acts on nothing.
    What is shown, the look, Prepare's draft and Charge edit's staged edits, is held here by
    project and model: every tab shares it, and a restart forgets it.
    """

    def __init__(self, opened: Opened) -> None:
        self.opened = opened
        self.lock = threading.Lock()
        self.exposing = Exposing("molecular")

    # -- the model a call names ------------------------------------------------------------

    def model(self, context: Context, item: str) -> MolecularModel:
        """Return the molecular model ``item`` names, over the window's queue."""
        project = context.project
        if project is None:
            raise InvalidValueError("No project is open. Open or create one first.")
        name = item.removeprefix(f"{NAME}/")
        if name not in project.items("molecular"):
            raise UnknownNameError(f"The project has no molecular model {name!r}.")
        return MolecularModel(project, name, self.opened.bench.queue)

    def _key(self, model: MolecularModel) -> Key:
        return str(model.project.root), model.name

    # -- the reads ---------------------------------------------------------------------------

    def tools(self, context: Context) -> object:
        """Return Molecular's tools in their order, each with its title, case paths and topics."""
        return [
            ToolEntry(
                id=f"{NAME}:{tool.id}",
                title=tool.title,
                paths=[*tool.fields, *tool.parts, *tool.conditional],
                topics=[TOPIC, "frame:queue"],
            ).model_dump(mode="json")
            for tool in _suite_tools()
        ]

    def pane(self, context: Context, item: str, tool: str) -> object:
        """Return the form of ``tool`` for the molecular model ``item``."""
        raise InvalidValueError(UNSERVED)

    def states(self, context: Context, item: str) -> object:
        """Return each tool's state for ``item``, by tool id; none for an item not a molecular's."""
        if not item.startswith(f"{NAME}/"):
            return {}
        model = self.model(context, item)
        with model.keyed_once():
            found = tool_states(model, _suite_tools())
        return {
            f"{NAME}:{tool}": ToolState(state=state, word=word).model_dump(mode="json")
            for tool, (state, word) in found.items()
        }

    def scene(self, context: Context, model: str, part: str = "structure", **_view: str) -> object:
        """Return the molecule's scene: ``orientation`` for Prepare, else ``structure``."""
        raise InvalidValueError(UNSERVED)

    def file(
        self,
        context: Context,
        model: str,
        what: str,
        frame: str = "0",
        by: str = "chain",
        v: str = "",
    ) -> object:
        """Return a file a molecule's scene names: a frame's structure, or its colours."""
        raise InvalidValueError(UNSERVED)

    def groups(self, context: Context, model: str, **_view: str) -> object:
        """Return the table of the titratable groups of the model's first frame."""
        raise InvalidValueError(UNSERVED)

    def exposed(self, context: Context, model: str, **_view: str) -> object:
        """Return the table of the values ``model`` exposes: each field's label, then its name."""
        return self.exposing.table(context, self.model(context, model), SCENE_TOPICS)

    # -- the writes --------------------------------------------------------------------------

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
        file: dict[str, str] | None = None,
    ) -> object:
        """Set ``field``, reset it, take a ``file`` from this computer, or run ``action``."""
        raise InvalidValueError(UNSERVED)

    def pick(self, context: Context, root: str, model: str, key: str | None = None) -> object:
        """Pick the residue ``key``, or none; the one picked again unpicks."""
        raise InvalidValueError(UNSERVED)

    def reads(self) -> dict[str, Handler]:
        """Return the reads by the names the page calls them by."""
        return {
            "tools": self.tools,
            "pane": self.pane,
            "states": self.states,
            "scene": self.scene,
            "file": self.file,
            "groups": self.groups,
            "exposed": self.exposed,
        }

    def writes(self) -> dict[str, Handler]:
        """Return the writes by the names the page calls them by."""
        return {"set": self.set, "pick": self.pick}


def _suite_tools() -> tuple[Tool, ...]:
    return next(each for each in SUITES if each.id == NAME).tools


def _tool(tool: str) -> Tool:
    noun = tool.removeprefix(f"{NAME}:")
    found = next((each for each in _suite_tools() if each.id == noun), None)
    if found is None:
        raise UnknownNameError(f"Molecular has no tool {tool!r}.")
    return found
