"""The question that an assistant's program shows the user before a solve starts."""

from __future__ import annotations

import logging
import secrets
import threading
import time
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from functools import partial
from pathlib import Path
from typing import TYPE_CHECKING, Any, Final, Literal

import anyio
import mcp_types as types
from mcp.shared.exceptions import ConnectionClosedError, MCPError
from pydantic import ValidationError

from nanopnp.agent.actions import Answer as Given
from nanopnp.agent.actions import Call, Outcome, begin
from nanopnp.agent.budget import read_budget, time_words
from nanopnp.agent.record import sendable
from nanopnp.agent.requests import ENDED, Request, answered, leave_request, shown_call, waiting
from nanopnp.core.errors import NanopnpError

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from mcp.server.context import ServerRequestContext

    from nanopnp.agent.budget import Budget
    from nanopnp.agent.proposal import Proposal
    from nanopnp.agent.solves import Solves

__all__ = ["ACTING", "ASK_WAIT_S", "SHOWN_WAIT_S", "Asking", "break_off_all"]

logger = logging.getLogger(__name__)

ASK_WAIT_S = 3600.0
"""How long the user has to answer a question, in seconds."""

SHOWN_WAIT_S = 10.0
"""How long the server waits for an open workbench to show a request, in seconds."""

_LOOK_S = 0.1

ACTING = threading.Lock()
"""Held while an action runs, by its thread, and by whoever ends a call with its question open."""

_FORM: Final[Mapping[str, Any]] = {"type": "object", "properties": {}}
"""A form with no field, whose one answer is whether the user accepts it."""

_KEY = "yes"

_FORMS = types.ClientCapabilities(
    elicitation=types.ElicitationCapability(form=types.FormElicitationCapability())
)

_BROKEN = Outcome("failed", message="The question was broken off, and nothing was started.")

Answer = Literal["accept", "decline", "cancel", "silent"]
"""What came of a question: the program's three words, or no answer in time."""


@dataclass
class _Question:
    # A call that waits for the user's answer, until whoever ends the call takes it.
    call: Call | None = None
    proposal: Proposal | None = None
    budget: Budget | None = None
    # The request that the call left in the project, which stands whatever becomes of the call.
    request: Request | None = None

    def broken_off(self) -> None:
        call = self.take()
        if call is None:
            return
        if self.request is None:
            call.end(_BROKEN)
        else:
            said = "The call was broken off. Its request waits for the user in the workbench."
            call.end(Outcome("asked", message=said), Given({}, request=self.request.id))

    def wait(self, call: Call, proposal: Proposal, budget: Budget | None) -> None:
        self.call, self.proposal, self.budget = call, proposal, budget
        _OPEN[id(self)] = self

    def take(self) -> Call | None:
        # With ACTING held, so that one of two that would end the call does.
        call, self.call = self.call, None
        _OPEN.pop(id(self), None)
        return call


_OPEN: dict[int, _Question] = {}
"""The questions whose calls have left no line yet."""


@dataclass(frozen=True)
class _Mark:
    # A question that was handed to the program with the end of its call.
    name: str
    arguments: Mapping[str, Any]
    proposal: Proposal
    budget: Budget
    at: float = field(default_factory=time.monotonic)

    @property
    def silent(self) -> bool:
        return not time.monotonic() - self.at < ASK_WAIT_S


class Asking:
    """The calls that start a solve on one server, each after the user's own yes.

    Parameters
    ----------
    root
        The project's folder.
    solves
        What runs the solves.
    turn
        Held while a call reads or changes the project, and not while a question is open.
    """

    def __init__(self, root: Path, solves: Solves, turn: anyio.Lock) -> None:
        self._root = root
        self._solves = solves
        self._turn = turn
        # An answer comes back through the program, so only a mark that is held here is believed.
        self._marks: dict[str, _Mark] = {}

    async def call(
        self,
        context: ServerRequestContext[Any, Any],
        asked: types.CallToolRequestParams,
        actor: str,
    ) -> Outcome | types.InputRequiredResult:
        """Ask the user, start the solve where they say yes, and return how the call ended.

        Under the protocol of 28 July 2026 the first call ends with the question, and the program
        makes the call again with the answer. Under an earlier one the question is asked within
        the call. A program that shows no question leaves a request in the project, which waits
        for the user in the workbench. Each call leaves one line in the project's record, also
        one that is broken off.
        """
        question = _Question()
        try:
            return await self._call(context, asked, actor, question)
        except BaseException:
            # The program withdrew the call, or closed the input.
            with anyio.CancelScope(shield=True):
                await anyio.to_thread.run_sync(_break_off, question)
            raise

    async def _call(
        self,
        context: ServerRequestContext[Any, Any],
        asked: types.CallToolRequestParams,
        actor: str,
        question: _Question,
    ) -> Outcome | types.InputRequiredResult:
        opening = partial(begin, self._root, asked.name, asked.arguments, actor=actor)
        if asked.request_state is not None or asked.input_responses is not None:
            ended = await self._in_turn(partial(self._answered, opening, asked, question))
            return ended if ended is not None else await self._requested(question)
        session = context.session
        can_ask = session.check_client_capability(_FORMS)
        refused = await self._in_turn(partial(_propose, opening, question, can_ask))
        if refused is not None:
            return refused
        if not can_ask:
            return await self._requested(question)
        assert question.proposal is not None and question.budget is not None
        words = sendable(question.proposal.words(question.budget))
        if not session.can_send_request:
            return await self._in_turn(partial(self._hand_over, question, words))
        answer: Answer = "silent"
        with anyio.move_on_after(ASK_WAIT_S):
            try:
                found = await session.elicit_form(
                    words, dict(_FORM), related_request_id=context.request_id
                )
                answer = found.action
            except ConnectionClosedError:
                raise
            except (MCPError, ValidationError) as error:
                logger.warning("The program did not show the user the question: %s", error)
                return await self._requested(question)
        return await self._in_turn(partial(self._settle, question, answer))

    async def _requested(self, question: _Question) -> Outcome:
        refused = await self._in_turn(partial(_leave, question))
        if refused is not None:
            return refused
        # Neither lock is held meanwhile, so another call is answered.
        with anyio.move_on_after(SHOWN_WAIT_S):
            while not await anyio.to_thread.run_sync(_met, self._root, question.request):
                await anyio.sleep(_LOOK_S)
        return await self._in_turn(partial(_left, self._root, question))

    async def _in_turn[T](self, work: Callable[[], T]) -> T:
        async with self._turn:
            return await anyio.to_thread.run_sync(_acting, work)

    def _settle(self, question: _Question, answer: Answer) -> Outcome:
        # Ends the call, in a thread and with ACTING held, as the two below.
        proposal, budget = question.proposal, question.budget
        call = question.take()
        if call is None or proposal is None or budget is None:
            return _BROKEN
        return self._end(call, answer, proposal, budget)

    def _end(self, call: Call, answer: Answer, proposal: Proposal, budget: Budget) -> Outcome:
        if answer == "accept":
            return call.perform(self._solves, proposal)
        return call.end(Outcome("refused", message=_words(answer, proposal.command(budget))))

    def _hand_over(self, question: _Question, words: str) -> Outcome | types.InputRequiredResult:
        proposal, budget = question.proposal, question.budget
        call = question.take()
        if call is None or proposal is None or budget is None:
            return _BROKEN
        # The line stands whatever becomes of the question, which the program may never show.
        said = "The user is asked. The call with the answer has a line of its own."
        asked = Outcome("asked", message=said)
        ended = call.end(asked)
        if ended != asked:
            unwritten = (ended.message or "").removeprefix(said).strip()
            return Outcome(
                "failed", message=f"The user is not asked, and nothing was started. {unwritten}"
            )
        self._marks = {mark: held for mark, held in self._marks.items() if not held.silent}
        mark = secrets.token_urlsafe(16)
        self._marks[mark] = _Mark(call.name, dict(call.arguments or {}), proposal, budget)
        form = types.ElicitRequestFormParams(message=words, requested_schema=dict(_FORM))
        return types.InputRequiredResult(
            input_requests={_KEY: types.ElicitRequest(params=form)}, request_state=mark
        )

    def _answered(
        self,
        opening: Callable[[], Call | Outcome],
        asked: types.CallToolRequestParams,
        question: _Question,
    ) -> Outcome | None:
        # None where the program could not show the question, which is then left as a request.
        call = opening()
        if isinstance(call, Outcome):
            return call
        held = self._marks.pop(asked.request_state or "", None)
        if held is None or (held.name, held.arguments) != (asked.name, asked.arguments or {}):
            return call.end(
                Outcome(
                    "refused",
                    message="This is the answer to no question that is open, so nothing was "
                    f"started. Call {asked.name} again without an answer, and the user is asked.",
                )
            )
        given = (asked.input_responses or {}).get(_KEY)
        if held.silent:
            return self._end(call, "silent", held.proposal, held.budget)
        if not isinstance(given, types.ElicitResult):
            question.wait(call, held.proposal, held.budget)
            return None
        return self._end(call, given.action, held.proposal, held.budget)


def break_off_all() -> None:
    """End each call whose question is open, with its line in the record; :data:`ACTING` is held."""
    for question in tuple(_OPEN.values()):
        question.broken_off()


def _acting[T](work: Callable[[], T]) -> T:
    with ACTING:
        return work()


def _break_off(question: _Question) -> None:
    with ACTING:
        question.broken_off()


def _propose(
    opening: Callable[[], Call | Outcome], question: _Question, funded: bool
) -> Outcome | None:
    # Fills in the question; the outcome is that of a call that asks nothing.
    call = opening()
    if isinstance(call, Outcome):
        return call
    found = call.propose(funded=funded)
    if isinstance(found, Outcome):
        return call.end(found)
    question.wait(call, *found)
    return None


def _leave(question: _Question) -> Outcome | None:
    # Leaves the request in the project; the outcome is that of a call that could not.
    call, proposal = question.call, question.proposal
    if call is None or proposal is None:
        return _BROKEN
    try:
        question.request = leave_request(
            proposal.project,
            actor=call.actor,
            study=proposal.study,
            what=proposal.what,
            run=proposal.run,
        )
    except (NanopnpError, OSError, ValueError) as error:
        logger.warning("The request cannot be left in %s: %s", proposal.project, error)
        question.take()
        why = (
            "Your program did not show the user the question, and the request for the workbench "
            f"cannot be written ({str(error).rstrip('.')})"
        )
        return call.end(
            Outcome("refused", message=_by_command(why, proposal.command(question.budget)))
        )
    return None


def _met(root: Path, request: Request | None) -> bool:
    # Whether a page has read the request since the call, or it waits no more.
    if request is None:
        return True
    try:
        now = waiting(root, request.id)
        return now is None or shown_call(root, request.id) in (request.call, now.call)
    except (NanopnpError, OSError) as error:
        logger.debug("The request %s does not read yet: %s", request.id, error)
        return False


def _left(root: Path, question: _Question) -> Outcome:
    # Ends the call of a request, as it stands after the wait, in a thread with ACTING held.
    proposal, request = question.proposal, question.request
    call = question.take()
    if call is None or proposal is None or request is None:
        return _BROKEN
    try:
        answer = answered(root, request.id)
        stands = answer is not None or waiting(root, request.id) is not None
        shown = _met(root, request)
        budget = read_budget(root)
    except (NanopnpError, OSError) as error:
        logger.warning("The request %s does not read: %s", request.id, error)
        answer, stands, shown, budget = None, True, False, question.budget
    if not stands:
        return call.end(Outcome("refused", message="The request was withdrawn. Nothing waits."))
    if answer is not None and answer.state == "declined":
        return call.end(
            Outcome("refused", message=_words("decline", "")), Given({}, request=request.id)
        )
    if answer is not None:
        payload = answer.document()
        if answer.state in ENDED:
            ended = "finished" if answer.state == "finished" else "ended without a result"
            why = "" if answer.message is None else f" {answer.message}"
            said = f"The user approved it in the workbench, where its solve has {ended}.{why}"
        else:
            said = (
                "The user approved it in the workbench, which solves it. Follow it with "
                "read_solves."
            )
    else:
        payload = request.document()
        why = "Your program did not show the user the question, so the request waits for them"
        if shown:
            said = f"{why}. A workbench that is open shows it now."
        else:
            until = f"{why} until they open the project in the workbench"
            said = (
                f"{_by_command(until, proposal.command(budget))} If they use it, withdraw the "
                "request with cancel_solve."
            )
        if budget is None or not (budget.left_s > 0.0 and proposal.points <= budget.left_solves):
            said += (
                " The budget for your solves does not cover it yet: the user sets the limits "
                "beside the request."
            )
    return call.end(
        Outcome("asked", {**payload, "message": said}, said), Given({}, request=request.id)
    )


def _by_command(why: str, command: str) -> str:
    return (
        f"{why}. The user can start it in a terminal: {command}. Give them this command, and do "
        "not run it yourself."
    )


def _words(answer: Answer, command: str) -> str:
    if answer == "decline":
        return "The user declined. Nothing was started. Do not ask again until the user wants it."
    why = {
        "cancel": "The user closed the question without an answer",
        "silent": f"Nobody answered the question within {time_words(ASK_WAIT_S)}",
    }[answer]
    return _by_command(f"{why}, so nothing was started", command)
