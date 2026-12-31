"""What an action is, what it answers with, and how it reads the paths it is given."""

from __future__ import annotations

from collections.abc import Callable, Iterable, Iterator, Mapping
from contextlib import contextmanager, suppress
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal

import yaml
from pydantic import BaseModel, ConfigDict

from nanopnp.api.project import ItemKind, Project, ProjectError
from nanopnp.core.documents import load_yaml
from nanopnp.core.errors import NanopnpError
from nanopnp.core.hashing import Canonicalisable

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.agent.proposal import Proposal

ActionKind = Literal["read", "change", "delete", "solve"]
"""What an action does to the project; ``solve`` starts a solve, once the user has said yes."""

Status = Literal["done", "refused", "failed", "asked"]
"""How a call of an action ended; ``asked`` ended with the question to the user still open."""


class Arguments(BaseModel):
    """The arguments of an action; one that takes none takes this."""

    model_config = ConfigDict(extra="forbid")


@dataclass(frozen=True)
class Answer:
    """What an action gives back.

    Parameters
    ----------
    payload
        The answer as JSON-ready data.
    detail
        What a command's text needs and the payload does not hold.
    item
        The item changed or deleted, as ``<kind>/<name>``; None where the change is of none.
    before
        Each value that the call replaced or removed, by its path or name, None where the item
        held none; None itself for an action that keeps none.
    removed
        What a call took away; None where it takes nothing.
    outside
        Each path outside the project that the call read or wrote, as its ``path`` and what it
        ``did``: ``read``, ``written`` or ``replaced``.
    also
        Each other item that the call made or changed beside ``item`` and that the arguments do
        not name, as ``<kind>/<name>``.
    request
        The request in the project that the call left or withdrew; None for none.
    """

    payload: dict[str, Canonicalisable]
    detail: Any = None
    item: str | None = None
    before: Mapping[str, Canonicalisable] | None = None
    removed: Mapping[str, Canonicalisable] | None = None
    outside: tuple[Mapping[str, str], ...] = ()
    also: tuple[str, ...] = ()
    request: str | None = None


@dataclass(frozen=True)
class Action:
    """One thing that an assistant may do in a project.

    Parameters
    ----------
    summary
        What it does, in a sentence or two for the assistant.
    arguments
        The model of its arguments.
    calls
        The library's calls that it stands on, each as ``<class>.<method>``.
    run
        Performs it on an open project with the arguments read. One that takes the solves is given
        them last. One of the kind ``solve`` is given the proposal in place of the arguments.
    solves
        Whether it starts, reads or stops solves, and so needs what runs them.
    propose
        Returns what the user is asked for a yes to, of the arguments read. An action of the kind
        ``solve`` has it, and no other.
    """

    name: str
    kind: ActionKind
    summary: str
    arguments: type[Arguments]
    calls: tuple[str, ...]
    run: Callable[..., Answer]
    solves: bool = False
    propose: Callable[[Project, Any], Proposal] | None = None


@dataclass(frozen=True)
class Outcome:
    """How a call of an action ended: its answer, or why there is none.

    Parameters
    ----------
    payload
        The answer of a call that is done, or that left its request in the project; else None.
    message
        Why a call was refused or failed, or what a question still waits for; else None.
    answer
        All that a call that is done gave back, for a caller that shows what it changed.
    """

    status: Status
    payload: dict[str, Canonicalisable] | None = None
    message: str | None = None
    answer: Answer | None = field(default=None, compare=False, repr=False)


_DONE = "nanopnp_done"
"""The attribute of an error that holds what its call had done."""


@contextmanager
def noted(done: Callable[[], Answer | None]) -> Iterator[None]:
    """Keep with an error what the call had already done, for its line of the record.

    Parameters
    ----------
    done
        Reads it from the disk once the call has broken off; None where it did nothing.
    """
    try:
        yield
    except BaseException as error:
        with suppress(Exception):
            setattr(error, _DONE, done())
        raise


def done_by(error: BaseException) -> Answer | None:
    """Return what a call had done when it raised, as :func:`noted` kept it, else None."""
    found: Answer | None = getattr(error, _DONE, None)
    return found


def resolved(project: Project, path: str | Path) -> Path:
    """Return the file or folder that a path names, a relative one read from the project folder.

    Raises
    ------
    ProjectError
        If the path starts at the home folder of a user that the computer does not know.
    """
    try:
        return (project.root / Path(path).expanduser()).resolve()
    except RuntimeError as error:
        raise ProjectError(f"{path} names no folder of this computer. {error}") from None


def outside_entries(
    project: Project, paths: Iterable[Path], did: str = "read"
) -> tuple[dict[str, str], ...]:
    """Return an entry of :attr:`Answer.outside` for each path, once, that leaves the project."""
    return tuple(
        {"path": str(path), "did": did}
        for path in dict.fromkeys(paths)
        if not path.is_relative_to(project.root)
    )


def own_value(project: Project, kind: ItemKind, name: str, path: str) -> Canonicalisable:
    """Return the value that an item's own file holds at a path, None where it holds none.

    A study's ``models.<kind>`` gives the model's name, as the study's calls take it. The file is
    read as written, since a call may put right a value that an item is refused for.
    """
    try:
        found = load_yaml(project.path(kind, name).read_text(encoding="utf-8"))
    except (OSError, ValueError, yaml.YAMLError):
        # The call that would change the file refuses it and says why.
        return None
    for part in path.split("."):
        if isinstance(found, dict):
            found = found.get(part)
        elif isinstance(found, list) and part.isdigit() and int(part) < len(found):
            found = found[int(part)]
        else:
            return None
    if kind == "study" and found is not None and path.startswith("models."):
        with suppress(NanopnpError):
            return project.value(kind, name, path)
    return found
