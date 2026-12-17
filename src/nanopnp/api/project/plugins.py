"""A project's items of the kinds its plugins add: files of the project, as a model is."""

from __future__ import annotations

import copy
import logging
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import yaml

from nanopnp.api.project.folder import ProjectError, ProjectFolder, _body, _text
from nanopnp.api.project.window import without_views
from nanopnp.core.errors import NanopnpError
from nanopnp.core.plugins import PluginKind, plugin_kinds
from nanopnp.io.project import is_plugin_kind, item_reference
from nanopnp.io.store import atomic_write_bytes

__all__ = ["ProjectPluginItems", "refusal_of"]

logger = logging.getLogger(__name__)


class ProjectPluginItems:
    """The items of each kind a plugin adds, ``<plugin>:<noun>``, each a file of the project.

    An item is ``plugins/<plugin>/<noun>/<name>.yaml``, indexed under the project file's
    ``library.plugins``. Each change refuses a kind no registered plugin adds; the files and the
    index of such a kind are kept as they are.
    """

    def __init__(self, folder: ProjectFolder) -> None:
        self._folder = folder

    def kinds(self) -> tuple[str, ...]:
        """Return each registered plugin's kind of item, in the order the plugins add them."""
        return tuple(plugin_kinds())

    def items(self, kind: str) -> tuple[str, ...]:
        """Return the names of the indexed items of a plugin's kind, registered or not."""
        if not is_plugin_kind(kind):
            raise ProjectError(f"{kind} is not a plugin's kind of item, <plugin>:<noun>.")
        return tuple(self._folder.file.library.plugins.get(kind, ()))

    def new(self, kind: str, name: str) -> Path:
        """Make an item of the kind's template named ``name``; return its file.

        Raises
        ------
        ProjectError
            If no registered plugin adds the kind, the name is refused, or the kind's model
            refuses the template.
        """
        found = _registered(kind)
        self._folder.free_name(kind, name, found.one)
        body = {
            "name": name,
            **{key: copy.deepcopy(value) for key, value in found.template.items()},
        }
        body["name"] = name
        return self._put(found, name, body)

    def clone(self, kind: str, name: str, new: str) -> Path:
        """Copy an item into a new item named ``new``; return the copy's file.

        Raises
        ------
        ProjectError
            As :meth:`new` does, or if the project holds no such item.
        """
        found = _registered(kind)
        body = self.read(kind, name)
        self._folder.free_name(kind, new, found.one)
        return self._put(found, new, {**body, "name": new})

    def rename(self, kind: str, old: str, new: str) -> Path:
        """Rename an item, its place among the open items and the current one; return its file.

        Its views leave the saved dock. The new file is written before the old goes.

        Raises
        ------
        ProjectError
            As :meth:`clone` does.
        """
        found = _registered(kind)
        body = self.read(kind, old)
        folder = self._folder
        folder.free_name(kind, new, found.one)
        _checked(found, new, {**body, "name": new})
        target = folder.path(kind, new)
        target.parent.mkdir(parents=True, exist_ok=True)
        atomic_write_bytes(target, _text({**body, "name": new}).encode("utf-8"))
        names = folder.names(kind)
        names[names.index(old)] = new
        file = folder.file
        before, after = item_reference(kind, old), item_reference(kind, new)
        file.open[:] = [after if entry == before else entry for entry in file.open]
        if file.current == before:
            file.current = after
        file.workspace = without_views(file.workspace, before)
        folder.write()
        folder.path(kind, old).unlink()
        return target

    def delete(self, kind: str, name: str) -> None:
        """Delete an item: its file, its index entry, its place among the open items and its views.

        Raises
        ------
        ProjectError
            If no registered plugin adds the kind, or the project holds no such item.
        """
        found = _registered(kind)
        folder = self._folder
        if name not in self.items(kind):
            raise ProjectError(f"The project holds no {found.one} {name}.")
        folder.names(kind).remove(name)
        file = folder.file
        reference = item_reference(kind, name)
        file.open[:] = [entry for entry in file.open if entry != reference]
        if file.current == reference:
            file.current = None
        file.workspace = without_views(file.workspace, reference)
        folder.write()
        folder.path(kind, name).unlink(missing_ok=True)

    def read(self, kind: str, name: str) -> dict[str, Any]:
        """Return an item's file as read.

        Raises
        ------
        ProjectError
            If no registered plugin adds the kind, the project holds no such item, or its file
            is missing or no YAML mapping.
        """
        found = _registered(kind)
        if name not in self.items(kind):
            raise ProjectError(f"The project holds no {found.one} {name}.")
        location = self._folder.path(kind, name)
        if not location.is_file():
            raise ProjectError(f"{location} is indexed, but the file does not exist.")
        try:
            return _body(location)
        except (OSError, ValueError, yaml.YAMLError) as error:
            raise ProjectError(f"{location} is not readable: {error}") from None

    def write(self, kind: str, name: str, body: Mapping[str, Any]) -> Path:
        """Write an indexed item's file, its ``name`` its own, once the kind's model takes it.

        Raises
        ------
        ProjectError
            If no registered plugin adds the kind, the project holds no such item, or the
            kind's model refuses the body; nothing is written then.
        """
        found = _registered(kind)
        if name not in self.items(kind):
            raise ProjectError(f"The project holds no {found.one} {name}.")
        return self._put(found, name, {**body, "name": name})

    def _put(self, found: PluginKind, name: str, body: dict[str, Any]) -> Path:
        _checked(found, name, body)
        folder = self._folder
        target = folder.path(found.kind, name)
        target.parent.mkdir(parents=True, exist_ok=True)
        atomic_write_bytes(target, _text(body).encode("utf-8"))
        names = folder.names(found.kind)
        if name not in names:
            names.append(name)
            folder.write()
        return target


def refusal_of(found: PluginKind, body: Mapping[str, Any]) -> str | None:
    """Return why the kind's model refuses an item's body, or None where it takes it."""
    if found.model is None:
        return None
    try:
        found.model(body)
    except (NanopnpError, ValueError, TypeError) as error:
        return str(error)
    except Exception as error:
        # A plugin's model that fails on a body, as on a key it lacks, cannot take it: the item
        # is refused alone, and the project's other items and problems are still read.
        logger.exception("The model of the kind %s failed on an item.", found.kind)
        return f"its plugin's check failed: {type(error).__name__}: {error}"
    return None


def _checked(found: PluginKind, name: str, body: Mapping[str, Any]) -> None:
    refused = refusal_of(found, body)
    if refused is not None:
        raise ProjectError(f"The {found.one} {name} is refused: {refused}")


def _registered(kind: str) -> PluginKind:
    found = plugin_kinds().get(kind)
    if found is None:
        raise ProjectError(
            f"No installed plugin adds the kind {kind}. Install the plugin to change its items."
        )
    return found
