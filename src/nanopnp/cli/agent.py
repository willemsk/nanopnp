"""The command of the agent interface: the server that an assistant program connects to."""

from __future__ import annotations

import argparse
import importlib.util
from pathlib import Path
from typing import TYPE_CHECKING

from nanopnp.cli.common import _common
from nanopnp.core.errors import EXIT_OK

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.cli.common import Subparsers


def _serve(args: argparse.Namespace) -> int:
    from nanopnp.api.project import Project
    from nanopnp.core import extensions
    from nanopnp.core.stages import MissingExtraError

    if importlib.util.find_spec("mcp") is None:
        raise MissingExtraError(
            "nanopnp agent serve needs the 'mcp' extra, which is not installed. Install the extras "
            "with `uv sync --all-extras`.",
            name="mcp",
        )
    # Before the server starts, so that a folder that is no project, or an extension that is
    # refused, stops the command and not an assistant's first call.
    extensions.load()
    project = Project.open(args.project, index=False)

    from nanopnp.agent.server import serve

    serve(project.root)
    return EXIT_OK


def register(subparsers: Subparsers) -> None:
    """Add ``agent`` and its actions."""
    agent = subparsers.add_parser(
        # FR-56
        "agent",
        help="Let an AI assistant read and change a project.",
    )
    actions = agent.add_subparsers(dest="agent_command", required=True, metavar="action")

    serve = _common(
        actions.add_parser(
            "serve",
            help="Serve one project to an assistant program.",
            description="Serve one project to an assistant program over standard input and output, "
            "with the Model Context Protocol. The assistant's program starts this command and "
            "stops it. The server starts no solve and downloads nothing, and each call leaves a "
            "line in the project's record of actions. It needs the 'mcp' extra.",
        )
    )
    serve.add_argument("project", type=Path, help="The project folder.")
    serve.set_defaults(handler=_serve, parser=serve)
