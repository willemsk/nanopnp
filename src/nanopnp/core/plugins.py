"""The workbench's plugins: each one's front end by its folder, and its named reads and writes."""

from __future__ import annotations

import re
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from pathlib import Path
from types import MappingProxyType

from nanopnp.core import extensions
from nanopnp.core.errors import InvalidValueError
from nanopnp.core.registry import Registry

__all__ = ["NAME", "WORKBENCH_PLUGINS", "Handler", "WorkbenchPlugin", "workbench_plugins"]

Handler = Callable[..., object]
"""A plugin's read or write: called as ``handler(context, **parameters)``; returns its value."""

NAME = re.compile(r"[a-z][a-z0-9-]*")
"""A plugin's name: the first part of each of its view kinds and command ids."""

_HANDLER_NAME = re.compile(r"[a-z][a-z0-9_-]*")


@dataclass(frozen=True)
class WorkbenchPlugin:
    """One plugin of the workbench.

    Parameters
    ----------
    name
        Its name, ``[a-z][a-z0-9-]*``, unique among the plugins.
    package, version
        The distribution that registered it; ``nanopnp`` for the project's own.
    folder
        The folder the server serves its front end's files from.
    api
        The version of the plugin interface its front end is written for; the page refuses
        another.
    module
        Its front end's ES module, relative to ``folder``.
    styles
        Its style sheets, relative to ``folder``, which the page links before it activates.
    reads, writes
        Its Python side: each function by the name the page calls it by.
    """

    name: str
    package: str
    version: str
    folder: Path
    api: int
    module: str = "index.js"
    styles: tuple[str, ...] = ()
    reads: Mapping[str, Handler] = field(default_factory=lambda: MappingProxyType({}))
    writes: Mapping[str, Handler] = field(default_factory=lambda: MappingProxyType({}))

    def __post_init__(self) -> None:
        """Refuse a name the page cannot address, and keep the handlers read-only."""
        if NAME.fullmatch(self.name) is None:
            raise InvalidValueError(
                f"The workbench plugin name {self.name!r} is not lower-case letters, digits and "
                "hyphens, starting with a letter."
            )
        if isinstance(self.api, bool) or not isinstance(self.api, int):
            raise InvalidValueError(
                f"The workbench plugin {self.name!r} states its interface version as "
                f"{self.api!r}, not as a whole number."
            )
        for kind in ("reads", "writes"):
            handlers: Mapping[str, Handler] = getattr(self, kind)
            for each, handler in handlers.items():
                if _HANDLER_NAME.fullmatch(each) is None or not callable(handler):
                    raise InvalidValueError(
                        f"The workbench plugin {self.name!r} hands {kind} {each!r}, which is not "
                        "a function under a lower-case name of letters, digits, '_' and '-'."
                    )
            object.__setattr__(self, kind, MappingProxyType(dict(handlers)))
        object.__setattr__(self, "styles", tuple(self.styles))


WORKBENCH_PLUGINS: Registry[WorkbenchPlugin] = Registry("workbench plugin")
"""The plugins registered through ``Registrar.workbench_plugin`` and the project's own.

It has no ``door``: no case selects a plugin and no run records one. Its reads therefore do not
load the installed extensions; read it after :func:`workbench_plugins`, which does.
"""


def workbench_plugins() -> tuple[WorkbenchPlugin, ...]:
    """Return every registered plugin, the installed extensions loaded first, in order."""
    extensions.load()
    return tuple(plugin for _, plugin in WORKBENCH_PLUGINS.items())
