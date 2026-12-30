"""The server that offers a project's actions to an assistant program over a pipe."""

from __future__ import annotations

import json
import logging
import os
import signal
from pathlib import Path
from types import FrameType
from typing import Any

import anyio
import mcp_types as types
from mcp.server.context import ServerRequestContext
from mcp.server.lowlevel import Server
from mcp.server.stdio import stdio_server

from nanopnp.agent.actions import ACTIONS, Action, Outcome, perform
from nanopnp.agent.asking import ACTING, Asking, break_off_all
from nanopnp.agent.record import json_ready
from nanopnp.agent.skill import skill_folder
from nanopnp.agent.solves import ServerSolves, Solves
from nanopnp.core.errors import EXIT_CANCELLED
from nanopnp.core.public import __version__

__all__ = ["INSTRUCTIONS", "build", "serve"]

logger = logging.getLogger(__name__)

INSTRUCTIONS = """\
nanopnp simulates the ionic current and the flow through a nanopore. This server reads and changes
one nanopnp project: a folder of models, studies, runs and results. Start with list_project.

- Give the user a number only as an action returned it, with its unit. Never estimate, complete or
  recall one. Beside a run's numbers, say what read_run says of how far to trust them. A check that
  was not measured is not a check that passed.
- A deletion is final: nothing in nanopnp brings back what it takes. Tell the user what will go
  before you delete. An export replaces a file of the same name without a question, and the user's
  model library is shared by all of their projects.
- A solve starts only after the user's own yes. run_study and rebuild_run ask the user themselves,
  in your program. A yes that you report starts nothing, and a no stands until the user asks for
  the solve again. Never answer the question for the user, and never look for a way round it.
- Solves stop at a time and a number that the user sets, with `nanopnp agent budget` in a terminal.
  You cannot set them. After a solve has started, go on with other work and look at read_solves now
  and then. Do not wait for it in a loop. A solve of this server's ends when the server ends.
- This server downloads nothing.
- A relative path is read from the project folder. Every call leaves a line in the project's record
  of actions, agent/actions.jsonl.
"""
"""What the server tells an assistant when it connects."""

UNKNOWN = "unknown"
"""The actor of a call whose program gives no name."""


def build(root: Path, solves: Solves | None = None) -> Server[Any]:
    """Return the server of one project, whose tools are the named actions, with the skill.

    Where the installed library has changed how a skill is offered, the server goes without it.

    Parameters
    ----------
    root
        The project's folder.
    solves
        What runs the solves that the user says yes to; the server's own processes by default.
    """
    runner = ServerSolves() if solves is None else solves
    # Two calls at once could each read the value that the other replaces.
    one_at_a_time = anyio.Lock()
    asking = Asking(root, runner, one_at_a_time)
    tools = [_tool(action) for action in ACTIONS.values()]

    async def list_tools(
        _: ServerRequestContext[Any, Any], __: types.PaginatedRequestParams | None
    ) -> types.ListToolsResult:
        return types.ListToolsResult(tools=tools)

    async def call_tool(
        context: ServerRequestContext[Any, Any], asked: types.CallToolRequestParams
    ) -> types.CallToolResult | types.InputRequiredResult:
        action, actor = ACTIONS.get(asked.name), _actor(context)
        if action is not None and action.kind == "solve":
            outcome = await asking.call(context, asked, actor)
            if isinstance(outcome, types.InputRequiredResult):
                return outcome
        else:
            given = (root, asked.name, asked.arguments, actor, runner)
            async with one_at_a_time:
                outcome = await anyio.to_thread.run_sync(_performed, *given)
        if outcome.payload is None:
            return types.CallToolResult(content=[_text(outcome.message or "")], is_error=True)
        payload = json_ready(outcome.payload)
        words = _sendable(json.dumps(payload, allow_nan=False, ensure_ascii=False))
        return types.CallToolResult(content=[_text(words)], structured_content=json.loads(words))

    server: Server[Any] = Server(
        "nanopnp",
        version=__version__,
        instructions=INSTRUCTIONS,
        on_list_tools=list_tools,
        on_call_tool=call_tool,
    )
    _offer_skill(server)
    return server


def _offer_skill(server: Server[Any]) -> None:
    # The library may change this part in a minor release, which the actions do not depend on.
    try:
        from mcp.extensions.skills.catalog import SkillCatalog
        from mcp.extensions.skills.server import Skills
        from mcp.server import apply_extensions

        # An installer may link each installed file to its cache, which the library else refuses.
        skill = SkillCatalog(skill_folder(), follow_symlinks=True)
        apply_extensions(server, [Skills(skill)])
    except Exception:
        logger.warning(
            "The server offers the actions without the skill, because the installed release of mcp "
            "does not take it. Copy the skill with `nanopnp agent skill`.",
            exc_info=True,
        )


def serve(root: Path) -> None:
    """Serve one project over standard input and output, until the input closes.

    Parameters
    ----------
    root
        The project's folder.
    """
    # The library's thread that reads the input would hold the process until the input closes, so
    # a signal ends it here, and not before each call that runs or asks has left its line.
    for ending in _endings():
        if ending == getattr(signal, "SIGHUP", None) and signal.getsignal(ending) is signal.SIG_IGN:
            continue  # started to outlive its terminal
        signal.signal(ending, _ended)
    anyio.run(_serve, root)


def _endings() -> list[signal.Signals]:
    names = ("SIGINT", "SIGTERM", "SIGHUP", "SIGBREAK")  # each platform lacks one
    return [getattr(signal, name) for name in names if hasattr(signal, name)]


def _ended(_: int, __: FrameType | None) -> None:
    for ending in _endings():
        # A second one's handler would wait for the lock that this one holds.
        signal.signal(ending, signal.SIG_IGN)
    # The thread of the event loop, which this runs in, takes the lock nowhere else.
    with ACTING:
        break_off_all()
        os._exit(EXIT_CANCELLED)


def _performed(
    root: Path, name: str, arguments: dict[str, Any] | None, actor: str, solves: Solves
) -> Outcome:
    with ACTING:
        return perform(root, name, arguments, actor=actor, solves=solves)


async def _serve(root: Path) -> None:
    server = build(root)
    async with stdio_server() as (read, write):
        logger.info("Serving the project %s.", root)
        await server.run(read, write, server.create_initialization_options())


def _tool(action: Action) -> types.Tool:
    reads = action.kind == "read"
    return types.Tool(
        name=action.name,
        description=action.summary,
        input_schema=action.arguments.model_json_schema(),
        annotations=types.ToolAnnotations(
            read_only_hint=reads,
            # A program takes a change that is not marked so as one that only adds, which none is.
            destructive_hint=None if reads else True,
            open_world_hint=False,
        ),
    )


def _actor(context: ServerRequestContext[Any, Any]) -> str:
    client = context.session.client_params
    if client is None:
        return UNKNOWN
    named = client.client_info
    return f"{named.name} {named.version}".strip() or UNKNOWN


def _text(words: str) -> types.TextContent:
    return types.TextContent(text=_sendable(words))


def _sendable(words: str) -> str:
    # A file name that is not UTF-8 reads as a lone surrogate, which the protocol has no form for:
    # the library would end the server on it. Two that pair are one letter.
    return words.encode("utf-16-le", "surrogatepass").decode("utf-16-le", "replace")
