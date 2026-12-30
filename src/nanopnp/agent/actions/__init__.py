"""The named actions on a project, which the agent's server and the commands perform."""

from __future__ import annotations

import logging
from collections.abc import Mapping
from pathlib import Path

from pydantic import ValidationError

from nanopnp.agent.actions import deleting as _deleting
from nanopnp.agent.actions import models as _models
from nanopnp.agent.actions import project as _project
from nanopnp.agent.actions import reading as _reading
from nanopnp.agent.actions import results as _results
from nanopnp.agent.actions.base import (
    Action,
    ActionKind,
    Answer,
    Arguments,
    Outcome,
    Status,
    held_folder,
    outside_entries,
    own_value,
    resolved,
    within,
)
from nanopnp.api.project import Project
from nanopnp.core.errors import NanopnpError
from nanopnp.core.hashing import Canonicalisable

__all__ = [
    "ACTIONS",
    "Action",
    "ActionKind",
    "Answer",
    "Arguments",
    "Outcome",
    "Status",
    "held_folder",
    "outside_entries",
    "own_value",
    "perform",
    "resolved",
    "within",
]

logger = logging.getLogger(__name__)

ACTIONS: Mapping[str, Action] = {
    action.name: action
    for action in (
        *_project.ACTIONS,
        *_reading.ACTIONS,
        *_models.ACTIONS,
        *_results.ACTIONS,
        *_deleting.ACTIONS,
    )
}
"""Every action by its name."""


def perform(
    root: str | Path, name: str, arguments: Mapping[str, Canonicalisable] | None = None
) -> Outcome:
    """Perform one action on the project in ``root``, and return how it ended.

    Nothing is raised: a call that the library refuses, and one whose arguments do not read, are
    refused in the refusal's own words, and any other error is a failure, which is logged.
    """
    try:
        action = ACTIONS.get(name)
        if action is None:
            return Outcome("refused", message=f"There is no action {name}.")
        given = action.arguments.model_validate(dict(arguments or {}))
        # A read adds no file that the index lacks to the project file.
        project = Project.open(root, index=action.kind != "read")
        return Outcome("done", action.run(project, given).payload)
    except NanopnpError as error:
        return Outcome("refused", message=str(error))
    except ValidationError as error:
        return Outcome("refused", message=_problems(error))
    except Exception as error:
        logger.exception("The action %s failed.", name)
        return Outcome("failed", message=f"The action {name} failed: {error}")


def _problems(error: ValidationError) -> str:
    said = (
        f"{'.'.join(str(part) for part in problem['loc'])}: {problem['msg']}"
        if problem["loc"]
        else problem["msg"]
        for problem in error.errors(include_url=False)
    )
    return "; ".join(said)
