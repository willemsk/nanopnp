"""A project's window: the item open, the layouts and the project's settings."""

from __future__ import annotations

from collections.abc import Mapping
from urllib.parse import parse_qsl

from pydantic import JsonValue

from nanopnp.api.project.folder import ProjectError, ProjectFolder
from nanopnp.io.project import (
    SUITES,
    DockSplit,
    DockTabs,
    Suite,
    SuiteLayout,
    Workspace,
    split_reference,
)

__all__ = ["ProjectWindow", "without_views"]


class ProjectWindow:
    """The state of a project's window, which the project file holds beside its index."""

    def __init__(self, folder: ProjectFolder) -> None:
        self._folder = folder

    @property
    def current(self) -> str | None:
        """The item last opened, as ``<kind>/<name>``."""
        return self._folder.file.current

    @property
    def layout(self) -> Mapping[Suite, SuiteLayout]:
        """The saved layout of each suite that has one."""
        return dict(self._folder.file.layout)

    @property
    def workspace(self) -> Workspace:
        """The rebuilt workbench's saved frame and dock."""
        return self._folder.file.workspace.model_copy(deep=True)

    @property
    def settings(self) -> Mapping[str, JsonValue]:
        """The project's own settings, by identifier, over the user's where a setting allows."""
        return dict(self._folder.file.settings)

    def save_setting(self, identifier: str, value: JsonValue) -> None:
        """Save one of the project's settings; ``None`` removes it, so the user's value holds."""
        if value is None:
            self._folder.file.settings.pop(identifier, None)
        else:
            self._folder.file.settings[identifier] = value
        self._folder.write()

    def open_item(self, item: str) -> None:
        """Open an item in the window and make it the current one; ``<kind>/<name>``."""
        kind, name = split_reference(item)
        file = self._folder.file
        if name not in file.names(kind):
            raise ProjectError(f"The project holds no {kind} {name!r}.")
        if item not in file.open:
            file.open.append(item)
        file.current = item
        self._folder.write()

    def close_item(self, item: str) -> None:
        """Take an item, ``<kind>/<name>``, from the open items, the current one and the views.

        The project file is written only where it named the item.
        """
        file = self._folder.file
        workspace = without_views(file.workspace, item)
        if item not in file.open and file.current != item and workspace == file.workspace:
            return
        file.open[:] = [entry for entry in file.open if entry != item]
        if file.current == item:
            file.current = None
        file.workspace = workspace
        self._folder.write()

    def save_layout(self, suite: Suite, layout: SuiteLayout) -> None:
        """Save how one suite's window is divided."""
        if suite not in SUITES:
            raise ProjectError(
                f"The project has no suite {suite!r}. The suites are {', '.join(SUITES)}."
            )
        self._folder.file.layout[suite] = layout
        self._folder.write()

    def save_workspace(self, workspace: Workspace) -> None:
        """Save the rebuilt workbench's frame and dock."""
        self._folder.file.workspace = workspace
        self._folder.write()


def without_views(workspace: Workspace, item: str) -> Workspace:
    """Return the workspace with every view of ``item`` gone, and each area left with none."""

    # A view's id is `<kind>?<key>=<value>&...`, its subject's `item` the item it shows; an area
    # or a suite left with no view goes too.
    def shows(view: str) -> bool:
        return dict(parse_qsl(view.partition("?")[2], keep_blank_values=True)).get("item") == item

    def kept(node: DockTabs | DockSplit) -> DockTabs | DockSplit | None:
        if isinstance(node, DockTabs):
            tabs = [view for view in node.tabs if not shows(view)]
            if not tabs:
                return None
            # The tab shown stays shown; else the one that took its place.
            before = sum(1 for view in node.tabs[: node.current] if not shows(view))
            return DockTabs(tabs=tabs, current=min(before, len(tabs) - 1))
        left = [
            (found, size)
            for child, size in zip(node.children, node.sizes, strict=True)
            if (found := kept(child)) is not None
        ]
        if not left:
            return None
        return DockSplit(
            split=node.split,
            children=[child for child, _ in left],
            sizes=[size for _, size in left],
        )

    dock = {suite: found for suite, area in workspace.dock.items() if (found := kept(area))}
    return workspace.model_copy(update={"dock": dock})
