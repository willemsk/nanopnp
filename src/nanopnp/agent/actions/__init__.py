"""The named actions on a project, which the agent's server and the commands perform."""

from __future__ import annotations

import logging
from collections.abc import Mapping
from datetime import UTC, datetime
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
    done_by,
    held_folder,
    outside_entries,
    own_value,
    resolved,
    within,
)
from nanopnp.agent.record import ACTIONS_SCHEMA, append, open_record
from nanopnp.api.project import PROJECT_FILENAME, Project
from nanopnp.core.errors import InvalidValueError, NanopnpError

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
    root: str | Path,
    name: str,
    arguments: Mapping[str, object] | None = None,
    *,
    actor: str,
    record: bool = True,
) -> Outcome:
    """Perform one action on the project in ``root``, record the call, and return how it ended.

    Nothing is raised: a call that the library refuses, and one whose arguments do not read, are
    refused in the refusal's own words, and any other error is a failure, which is logged. The
    record is opened first, so a call that cannot be recorded does nothing and is refused. Where
    the line of an action that is done cannot be written, the outcome is a failure that says so.
    A folder that holds no project is refused with no record, so that nothing is written into it.

    Parameters
    ----------
    actor
        Who asks for the action: the connecting program's name and version, as it gives them.
    record
        Whether the call leaves its line in the project's record.
    """
    if not record:
        return _performed(root, name, arguments)[0]
    folder = Path(root).expanduser()
    try:
        if not (folder / PROJECT_FILENAME).is_file():
            return Outcome(
                "refused",
                message=f"{folder} is no project, because it holds no {PROJECT_FILENAME}. "
                "Nothing was done.",
            )
        descriptor = open_record(folder)
    except (OSError, InvalidValueError) as error:
        logger.warning("The record of actions of %s cannot be opened: %s", folder, error)
        return Outcome(
            "refused",
            message=f"The record of actions cannot be written ({str(error).rstrip('.')}). "
            "Nothing was done.",
        )
    outcome = Outcome("failed", message="The call was broken off.")
    answer: Answer | None = None
    try:
        outcome, answer = _performed(folder, name, arguments)
    except BaseException as error:
        answer = done_by(error)
        raise
    finally:
        # Also for a call that the program's end breaks off.
        unwritten = _recorded(
            folder, descriptor, _line(name, arguments, outcome, answer, actor=actor)
        )
    if unwritten is None:
        return outcome
    if outcome.status == "done":
        return Outcome(
            "failed",
            message=f"The action {name} was done, and its line in the record of actions was not "
            f"written: {unwritten} Do not repeat the action.",
        )
    return Outcome(
        outcome.status,
        message=f"{outcome.message} The call's line in the record of actions was not written: "
        f"{unwritten}",
    )


def _performed(
    root: str | Path, name: str, arguments: Mapping[str, object] | None
) -> tuple[Outcome, Answer | None]:
    try:
        action = ACTIONS.get(name)
        if action is None:
            return Outcome("refused", message=f"There is no action {name}."), None
        given = action.arguments.model_validate(dict(arguments or {}))
        # A read adds no file that the index lacks to the project file.
        project = Project.open(root, index=action.kind != "read")
        answer = action.run(project, given)
        return Outcome("done", answer.payload), answer
    except NanopnpError as error:
        return Outcome("refused", message=str(error)), done_by(error)
    except ValidationError as error:
        return Outcome("refused", message=_problems(error)), None
    except Exception as error:
        logger.exception("The action %s failed.", name)
        return Outcome("failed", message=f"The action {name} failed: {error}"), done_by(error)


def _line(
    name: str,
    arguments: Mapping[str, object] | None,
    outcome: Outcome,
    answer: Answer | None,
    *,
    actor: str,
) -> dict[str, object]:
    action = ACTIONS.get(name)
    line: dict[str, object] = {
        "schema": ACTIONS_SCHEMA,
        "at": datetime.now(UTC).isoformat(timespec="seconds"),
        "actor": actor,
        "action": name,
        "kind": None if action is None else action.kind,
        "arguments": {} if arguments is None else arguments,
        "outcome": outcome.status,
    }
    if outcome.message is not None:
        line["message"] = outcome.message
    if answer is not None:
        named = {"item": answer.item, "before": answer.before, "removed": answer.removed}
        line |= {key: held for key, held in named.items() if held is not None}
        if answer.outside:
            line["outside"] = answer.outside
        if answer.also:
            line["also"] = answer.also
    return line


def _recorded(root: Path, descriptor: int, line: Mapping[str, object]) -> str | None:
    # Why the line was not written, None where it was.
    try:
        append(root, descriptor, line)
    except Exception as error:
        logger.exception("The record of actions of %s lacks a line.", root)
        return f"{str(error).rstrip('.')}."
    return None


def _problems(error: ValidationError) -> str:
    said = (
        f"{'.'.join(str(part) for part in problem['loc'])}: {problem['msg']}"
        if problem["loc"]
        else problem["msg"]
        for problem in error.errors(include_url=False)
    )
    return "; ".join(said)
