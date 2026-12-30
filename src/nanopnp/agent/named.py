"""What an assistant names in a project, a study, a model or a run's folder, read and checked."""

from __future__ import annotations

from pathlib import Path

from nanopnp.api.project import ItemKind, Project, ProjectError
from nanopnp.core.errors import listed

__all__ = ["held", "held_folder", "held_study", "within"]


def held(project: Project, kind: ItemKind, name: str) -> str:
    """Return the name of an item that the project holds.

    Raises
    ------
    ProjectError
        If it holds no such item; the refusal names those it holds.
    """
    names = project.items(kind)
    if name not in names:
        noun = "study" if kind == "study" else f"{kind} model"
        others = f"It holds {listed(names)}." if names else "It holds none."
        raise ProjectError(f"The project holds no {noun} {name}. {others}")
    return name


def held_study(project: Project, given: str) -> str:
    """Return the name of a study that the project holds, given as its name or ``study/<name>``."""
    # A list of the project prints a study as study/<name>, and no item's name holds a slash.
    return held(project, "study", given.removeprefix("study/"))


def held_folder(project: Project, path: str) -> Path:
    """Return the project's folder of a run or a sweep.

    Raises
    ------
    ProjectError
        If the path leaves the project.
    """
    folder = project.root / path
    # Not resolved, so that a project whose runs lie on another disk behind a link keeps them.
    if ".." in folder.parts or folder == project.root or not folder.is_relative_to(project.root):
        raise ProjectError(
            f"{path} is not a folder of the project. Name a run or a sweep by its path in the "
            "project, as the list of the project gives it."
        )
    return folder


def within(project: Project, path: Path) -> str:
    """Return a path as an answer gives it: from the project folder, or whole outside it."""
    root = project.root
    return (path.relative_to(root) if path.is_relative_to(root) else path).as_posix()
