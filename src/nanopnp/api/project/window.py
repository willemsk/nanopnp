"""A project's window: the item open, the layouts and the project's settings."""

from __future__ import annotations

from collections.abc import Mapping

from pydantic import JsonValue

from nanopnp.api.project.folder import ProjectError, ProjectFolder
from nanopnp.io.project import SUITES, Suite, SuiteLayout, Workspace, split_reference

__all__ = ["ProjectWindow"]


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
