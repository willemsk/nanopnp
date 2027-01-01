"""The workbench's plugins: each one's front end by its folder, and its named reads and writes."""

from __future__ import annotations

import re
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from pathlib import Path
from types import MappingProxyType
from typing import Literal

from nanopnp.core import extensions
from nanopnp.core.errors import InvalidValueError
from nanopnp.core.registry import Registry

__all__ = [
    "KIND",
    "NAME",
    "WORKBENCH_PLUGINS",
    "Handler",
    "PluginHolder",
    "PluginKind",
    "PluginSetting",
    "PluginSuite",
    "PluginTerm",
    "WorkbenchPlugin",
    "plugin_kinds",
    "workbench_plugins",
]

Handler = Callable[..., object]
"""A plugin's read or write: called as ``handler(context, **parameters)``; returns its value."""

NAME = re.compile(r"[a-z][a-z0-9-]*")
"""A plugin's name: the first part of each of its view kinds and command ids."""

KIND = re.compile(r"([a-z][a-z0-9-]*):([a-z][a-z0-9-]*)")
"""A plugin's kind of item, ``<plugin>:<noun>``: its files are ``plugins/<plugin>/<noun>/``."""

_HANDLER_NAME = re.compile(r"[a-z][a-z0-9_-]*")

_NOUN = re.compile(r"[a-z][a-z0-9-]*")

# The longest text a text setting holds, as Settings checks it.
_TEXT_MOST = 4096


@dataclass(frozen=True)
class PluginSuite:
    """A suite of the suite bar a plugin adds.

    Parameters
    ----------
    id
        ``<plugin>`` or ``<plugin>-<noun>``; the suite's command is ``app:suite-<id>``.
    group
        Whether the suite builds a model or uses one, as its place in the bar says; ``library``
        is the workbench's own, over every model.
    icon
        A host icon's name, or the path of an ``.svg`` file in the plugin's folder.
    kind
        The kind of item the suite edits, or None.
    """

    id: str
    title: str
    group: Literal["library", "build", "use"]
    icon: str
    kind: str | None = None


@dataclass(frozen=True)
class PluginKind:
    """A kind of item a plugin adds: files of the project, in a branch of the project tree.

    Parameters
    ----------
    kind
        ``<plugin>:<noun>``; its items are ``plugins/<plugin>/<noun>/<name>.yaml``.
    title, one, more
        The branch's heading, and the words for one item and for several.
    icon
        As a suite's.
    suite
        The suite the kind's items open in.
    add
        The command the branch's + runs, or None for no +.
    managed
        Whether an item's menu offers *Duplicate*, *Rename* and *Delete*.
    model
        Check an item's body, raising where it refuses it; what it returns is not kept, and the
        body is written as given. None checks nothing.
    template
        The body a new item is made of; its ``name`` is the item's.
    """

    kind: str
    title: str
    one: str
    more: str
    icon: str
    suite: str
    add: str | None = "app:new-item"
    managed: bool = True
    model: Callable[[Mapping[str, object]], object] | None = None
    template: Mapping[str, object] = field(default_factory=lambda: MappingProxyType({}))

    def __post_init__(self) -> None:
        """Keep the template read-only."""
        object.__setattr__(self, "template", MappingProxyType(dict(self.template)))


@dataclass(frozen=True)
class PluginSetting:
    """A setting a plugin declares, listed in Settings under the plugin's title.

    Parameters
    ----------
    name
        Its name; the setting's id is ``<plugin>.<name>``.
    scope
        ``user``, saved for the user, or ``project``, which a project's value overrides.
    applies
        When a change takes effect: ``at once``, at the ``next run`` or at the ``next start``.
    choices, minimum, maximum
        A choice's values; a number's bounds.
    """

    name: str
    title: str
    description: str
    kind: Literal["boolean", "number", "text", "choice"]
    default: bool | float | str
    scope: Literal["user", "project"] = "user"
    applies: Literal["at once", "next run", "next start"] = "at once"
    choices: tuple[str, ...] | None = None
    minimum: float | None = None
    maximum: float | None = None


@dataclass(frozen=True)
class PluginTerm:
    """A term a plugin adds to the glossary, in words, and what it means.

    Its id is ``<plugin>:<slug>``, the slug its name in lower case with hyphens.
    """

    name: str
    meaning: str


@dataclass(frozen=True)
class PluginHolder:
    """Values a plugin's tool holds before saving, which the history sets back and forward.

    Parameters
    ----------
    name
        Its name; the history holds it as ``<plugin>:<name>``.
    title
        What a step of these values alone is called.
    kind
        The kind of item the values are held for.
    held
        Return each value held in a project folder by its key, an item's name or
        ``<item>:<more>``; a value is frozen or a private copy, compared by ``==``.
    hold
        Set each value named in a project folder; a value given as None is removed.
    """

    name: str
    title: str
    kind: str
    held: Callable[[Path], dict[str, object]]
    hold: Callable[[Path, Mapping[str, object | None]], None]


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
    title
        Its name in words; its name where empty.
    suites, kinds, settings, terms, holders
        What it adds to the suite bar, the project, Settings, the glossary and the history.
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
    title: str = ""
    suites: tuple[PluginSuite, ...] = ()
    kinds: tuple[PluginKind, ...] = ()
    settings: tuple[PluginSetting, ...] = ()
    terms: tuple[PluginTerm, ...] = ()
    holders: tuple[PluginHolder, ...] = ()

    def __post_init__(self) -> None:
        """Refuse a name the page cannot address, and keep the handlers read-only."""
        if NAME.fullmatch(self.name) is None:
            raise InvalidValueError(
                f"The workbench plugin name {self.name!r} is not lower-case letters, digits and "
                "hyphens, starting with a letter."
            )
        for each in ("suites", "kinds", "settings", "terms", "holders"):
            object.__setattr__(self, each, tuple(getattr(self, each)))
        if not self.title:
            object.__setattr__(self, "title", self.name)
        self._check_owned()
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

    def _check_owned(self) -> None:
        # An installed plugin's suites and kinds are named under its own name, so that no two
        # plugins take one; the project's own declare the library's kinds.
        own = self.package == "nanopnp"
        for suite in self.suites:
            if not own and suite.id != self.name and not _owned(suite.id, f"{self.name}-"):
                raise InvalidValueError(
                    f"The workbench plugin {self.name!r} adds the suite {suite.id!r}. A plugin's "
                    f"suite is named {self.name} or {self.name}-<noun>."
                )
            if not own and suite.group == "library":
                raise InvalidValueError(
                    f"The workbench plugin {self.name!r} puts the suite {suite.id!r} in the group "
                    "library, which is the workbench's own. Choose build or use."
                )
        for kind in self.kinds:
            if not own and not _owned(kind.kind, f"{self.name}:"):
                raise InvalidValueError(
                    f"The workbench plugin {self.name!r} adds the kind {kind.kind!r}. A plugin's "
                    f"kind of item is named {self.name}:<noun>."
                )
        for named, what in (
            *((setting.name, "setting") for setting in self.settings),
            *((holder.name, "holder") for holder in self.holders),
        ):
            if _NOUN.fullmatch(named) is None:
                raise InvalidValueError(
                    f"The workbench plugin {self.name!r} names a {what} {named!r}, which is not "
                    "lower-case letters, digits and hyphens, starting with a letter."
                )
        for what, names in (
            ("suite", [suite.id for suite in self.suites]),
            ("kind", [kind.kind for kind in self.kinds]),
            ("setting", [setting.name for setting in self.settings]),
            ("holder", [holder.name for holder in self.holders]),
        ):
            if twice := sorted({each for each in names if names.count(each) > 1}):
                raise InvalidValueError(
                    f"The workbench plugin {self.name!r} adds the {what} {' and '.join(twice)} "
                    "twice. Give each its own name."
                )
        for setting in self.settings:
            if (refused := _setting_refused(setting)) is not None:
                raise InvalidValueError(
                    f"The workbench plugin {self.name!r} declares the setting {setting.name}: "
                    f"{refused}"
                )


def _setting_refused(setting: PluginSetting) -> str | None:
    # Checked at the door, so that a plugin's setting the workbench cannot list refuses its
    # extension by name rather than stopping the workbench as it starts.
    default, low, high = setting.default, setting.minimum, setting.maximum
    if setting.kind == "boolean":
        return None if isinstance(default, bool) else "its default is true or false."
    if setting.kind == "number":
        if isinstance(default, bool) or not isinstance(default, int | float):
            return "its default is a number."
        if low is not None and high is not None and low > high:
            return f"its minimum {low} is above its maximum {high}."
        if (low is not None and default < low) or (high is not None and default > high):
            return f"its default {default} is outside its minimum and maximum."
        return None
    if setting.kind == "text":
        if isinstance(default, str) and len(default) <= _TEXT_MOST:
            return None
        return f"its default is a text of at most {_TEXT_MOST:,} characters."
    if not setting.choices:
        return "a choice offers at least one value."
    if default not in setting.choices:
        return f"its default {default} is none of its choices: {', '.join(setting.choices)}."
    return None


def _owned(identifier: str, prefix: str) -> bool:
    return identifier.startswith(prefix) and _NOUN.fullmatch(identifier[len(prefix) :]) is not None


WORKBENCH_PLUGINS: Registry[WorkbenchPlugin] = Registry("workbench plugin")
"""The plugins registered through ``Registrar.workbench_plugin`` and the project's own.

It has no ``door``: no case selects a plugin and no run records one. Its reads therefore do not
load the installed extensions; read it after :func:`workbench_plugins`, which does.
"""


def workbench_plugins() -> tuple[WorkbenchPlugin, ...]:
    """Return every registered plugin, the installed extensions loaded first, in order."""
    extensions.load()
    return tuple(plugin for _, plugin in WORKBENCH_PLUGINS.items())


def plugin_kinds() -> dict[str, PluginKind]:
    """Return each kind of item a plugin adds, ``<plugin>:<noun>``, by its id.

    The installed extensions are loaded first. The library's own kinds, which the project's own
    plugins declare, are not among them.
    """
    return {
        kind.kind: kind
        for plugin in workbench_plugins()
        for kind in plugin.kinds
        if KIND.fullmatch(kind.kind) is not None
    }
