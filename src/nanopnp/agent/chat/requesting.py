"""A solve that the assistant in the page asks for: a request in the project, and nothing more."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

from nanopnp.agent.actions import Answer, Call, Outcome
from nanopnp.agent.requests import Request, leave_request
from nanopnp.agent.solves import SolveState
from nanopnp.core.errors import InvalidValueError, NanopnpError

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.agent.budget import Budget
    from nanopnp.agent.proposal import Proposal
    from nanopnp.api.project import Project

__all__ = ["PageSolves", "request"]

logger = logging.getLogger(__name__)


def request(
    call: Call, proposal: Proposal, budget: Budget | None
) -> tuple[Outcome, Request | None]:
    """Leave a request for the user's *Approve* in the project, and end the call.

    Parameters
    ----------
    proposal, budget
        What :meth:`~nanopnp.agent.actions.Call.propose` gave, with ``funded`` false.

    Returns
    -------
    The outcome ``asked`` with the request that waits, or ``refused`` with none where it cannot be
    written. Nothing is started.
    """
    try:
        left = leave_request(
            proposal.project,
            actor=call.actor,
            study=proposal.study,
            what=proposal.what,
            run=proposal.run,
        )
    except (NanopnpError, OSError, ValueError) as error:
        logger.warning("The request cannot be left in %s: %s", proposal.project, error)
        why = str(error).rstrip(".")
        words = f"The request for the user cannot be written ({why}). Nothing was started."
        return call.end(Outcome("refused", message=words)), None
    said = (
        "The request waits until the user presses Approve in the workbench. Nothing has started. "
        "Tell the user, and end your turn."
    )
    if budget is None or not (budget.left_s > 0.0 and proposal.points <= budget.left_solves):
        said += (
            " The budget for your solves does not cover it yet: the user sets the limits beside "
            "the request."
        )
    asked = Outcome("asked", left.document(), said)
    return call.end(asked, Answer({}, request=left.id)), left


class PageSolves:
    """The solves of the assistant in the page, which has none: the workbench solves in its queue.

    ``read_solves`` and ``cancel_solve`` read and withdraw the requests beside it.
    """

    def start(self, project: Project, proposal: Proposal) -> str:
        """Refuse, since a solve waits for the user's *Approve*."""
        raise InvalidValueError(
            "The assistant in the workbench starts no solve. It leaves a request for the user."
        )

    def states(self) -> tuple[SolveState, ...]:
        """Return no solve."""
        return ()

    def cancel(self, solve: str) -> SolveState:
        """Refuse, since no such solve was started and no such request is in the project."""
        raise InvalidValueError(
            f"There is no request {solve} in the project. read_solves gives those that there are."
        )
