"""The named actions on a project, which the agent's server and the commands perform."""

from __future__ import annotations

import logging
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING, Any

from pydantic import ValidationError

from nanopnp.agent.actions import deleting as _deleting
from nanopnp.agent.actions import models as _models
from nanopnp.agent.actions import project as _project
from nanopnp.agent.actions import reading as _reading
from nanopnp.agent.actions import results as _results
from nanopnp.agent.actions import solving as _solving
from nanopnp.agent.actions.base import (
    Action,
    ActionKind,
    Answer,
    Arguments,
    Outcome,
    Status,
    done_by,
    outside_entries,
    own_value,
    resolved,
)
from nanopnp.agent.budget import read_budget, ready_budget
from nanopnp.agent.record import ACTIONS_SCHEMA, append, open_record
from nanopnp.api.project import PROJECT_FILENAME, Project
from nanopnp.core.errors import InvalidValueError, NanopnpError

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.agent.budget import Budget
    from nanopnp.agent.proposal import Proposal
    from nanopnp.agent.solves import Solves

__all__ = [
    "ACTIONS",
    "Action",
    "ActionKind",
    "Answer",
    "Arguments",
    "Call",
    "Outcome",
    "Status",
    "begin",
    "outside_entries",
    "own_value",
    "perform",
    "resolved",
]

logger = logging.getLogger(__name__)

ACTIONS: Mapping[str, Action] = {
    action.name: action
    for action in (
        *_project.ACTIONS,
        *_reading.ACTIONS,
        *_models.ACTIONS,
        *_results.ACTIONS,
        *_solving.ACTIONS,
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
    solves: Solves | None = None,
    agreed: Proposal | None = None,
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
    solves
        What runs the solves. An action that needs it is refused without it.
    agreed
        The proposal that the user said yes to. An action that starts a solve is refused without
        it, and starts that proposal, which :meth:`Call.propose` made of the same arguments.
    """
    if not record:
        return _performed(root, name, arguments, solves, agreed)[0]
    call = begin(root, name, arguments, actor=actor)
    return call if isinstance(call, Outcome) else call.perform(solves, agreed)


def begin(
    root: str | Path, name: str, arguments: Mapping[str, object] | None = None, *, actor: str
) -> Call | Outcome:
    """Open the project's record for one call, and return the call, or why there is none.

    The parameters are those of :func:`perform`.
    """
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
    return Call(folder, name, arguments, actor, descriptor)


@dataclass(frozen=True)
class Call:
    """One call of an action whose record is open, and which leaves its one line as it ends.

    Whoever holds it ends it once, with :meth:`perform` or with :meth:`end`.

    Parameters
    ----------
    descriptor
        The open record, which the end of the call closes.
    """

    root: Path
    name: str
    arguments: Mapping[str, object] | None
    actor: str
    descriptor: int

    def propose(self, *, funded: bool = True) -> tuple[Proposal, Budget | None] | Outcome:
        """Return what the user is asked for a yes to, with the budget, or why nobody is asked.

        The call goes on.

        Parameters
        ----------
        funded
            Whether it is refused where the budget would not let the solve start. A request that
            waits in the project is not, because the user sets the limits beside it.
        """

        def work() -> Answer:
            action, given = _read(self.name, self.arguments)
            if action.propose is None:
                raise InvalidValueError(f"The action {self.name} starts no solve.")
            proposal = action.propose(Project.open(self.root, index=False), given)
            budget = ready_budget(self.root, proposal.points) if funded else read_budget(self.root)
            return Answer({}, detail=(proposal, budget))

        outcome, answer = _tried(self.name, work)
        if answer is None or outcome.status != "done":
            return outcome
        proposal, budget = answer.detail
        return proposal, budget

    def perform(self, solves: Solves | None = None, agreed: Proposal | None = None) -> Outcome:
        """Perform the action, leave the call's line and return how it ended, as :func:`perform`."""
        outcome, answer = Outcome("failed", message="The call was broken off."), None
        try:
            outcome, answer = _performed(self.root, self.name, self.arguments, solves, agreed)
        except BaseException as error:
            answer = done_by(error)
            raise
        finally:
            # Also for a call that the program's end breaks off.
            outcome = self.end(outcome, answer)
        return outcome

    def end(self, outcome: Outcome, answer: Answer | None = None) -> Outcome:
        """Leave the call's line, and return the outcome, with what kept the line from the disk."""
        line = _line(self.name, self.arguments, outcome, answer, actor=self.actor)
        unwritten = _recorded(self.root, self.descriptor, line)
        if unwritten is None:
            return outcome
        if outcome.status == "done":
            return Outcome(
                "failed",
                message=f"The action {self.name} was done, and its line in the record of actions "
                f"was not written: {unwritten} Do not repeat the action.",
            )
        return Outcome(
            outcome.status,
            message=f"{outcome.message} The call's line in the record of actions was not written: "
            f"{unwritten}",
        )


def _performed(
    root: str | Path,
    name: str,
    arguments: Mapping[str, object] | None,
    solves: Solves | None,
    agreed: Proposal | None,
) -> tuple[Outcome, Answer | None]:
    def work() -> Answer:
        action, given = _read(name, arguments)
        if action.solves and solves is None:
            raise InvalidValueError(
                f"The action {name} is one of the assistant's server, `nanopnp agent serve`. "
                "Nothing was done."
            )
        if action.kind == "solve":
            if agreed is None:
                raise InvalidValueError(
                    "A solve starts only after the user's own yes, which nobody was asked for. "
                    "Nothing was started."
                )
            given = agreed
        # A read adds no file that the index lacks to the project file.
        project = Project.open(root, index=action.kind != "read")
        return action.run(project, given, solves) if action.solves else action.run(project, given)

    return _tried(name, work)


def _read(name: str, arguments: Mapping[str, object] | None) -> tuple[Action, Any]:
    action = ACTIONS.get(name)
    if action is None:
        raise InvalidValueError(f"There is no action {name}.")
    return action, action.arguments.model_validate(dict(arguments or {}))


def _tried(name: str, work: Callable[[], Answer]) -> tuple[Outcome, Answer | None]:
    try:
        answer = work()
        return Outcome("done", answer.payload, answer=answer), answer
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
        if answer.request is not None:
            line["request"] = answer.request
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
