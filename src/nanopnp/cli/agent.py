"""The commands of the agent interface: the server for an assistant program, and the skill."""

from __future__ import annotations

import argparse
import importlib.util
from pathlib import Path
from typing import TYPE_CHECKING

from nanopnp.agent.skill import copy_skill, held_copy, skill_folder
from nanopnp.cli.common import _common, _emit, _refuse
from nanopnp.core.errors import EXIT_OK, InvalidValueError

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.cli.common import Subparsers

# Where each program looks for skills, below the working folder and below the home folder.
_SKILLS = {
    "--claude": (Path(".claude/skills"), "Claude Code"),
    "--agents": (Path(".agents/skills"), "Codex, Gemini CLI, Antigravity and Cursor"),
}
_HELD = {"absent": "no copy", "same": "a copy", "differs": "a copy that differs"}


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


def _skill(args: argparse.Namespace) -> int:
    as_json = bool(getattr(args, "json", False))
    if args.skills is None:
        if args.user or args.force:
            _refuse(args, "--user and --force need one of --claude, --agents and --to.")
        return _skill_places(as_json=as_json)
    folder = _below(args.skills, user=args.user)
    held = held_copy(folder)
    if held == "differs" and not args.force:
        raise InvalidValueError(
            f"{folder} holds a copy of the skill that differs from this one. Give --force to "
            "replace it."
        )
    if held != "same":
        copy_skill(folder)
    did = {"absent": "written", "same": "unchanged", "differs": "replaced"}[held]
    said = {
        "written": f"copied the skill to {folder}",
        "unchanged": f"{folder} holds the skill already",
        "replaced": f"replaced the skill in {folder}",
    }[did]
    _emit({"folder": str(folder), "did": did}, [said], as_json=as_json)
    return EXIT_OK


def _skill_places(*, as_json: bool) -> int:
    places = [
        {
            "option": f"{option} --user" if user else option,
            "programs": programs,
            "folder": str(_below(skills, user=user)),
            "holds": held_copy(_below(skills, user=user)),
        }
        for option, (skills, programs) in _SKILLS.items()
        for user in (False, True)
    ]
    lines = [
        f"{each['option']:<15}  {_HELD[each['holds']]:<19}  {each['folder']}  ({each['programs']})"
        for each in places
    ]
    lines.append("nothing was copied. Choose one of these, or give --to another skills folder")
    _emit({"places": places}, lines, as_json=as_json)
    return EXIT_OK


def _below(skills: Path, *, user: bool) -> Path:
    base = Path.home() if user else Path.cwd()
    # A program takes a skill only from a folder of the skill's own name.
    return base / skills.expanduser() / skill_folder().name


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

    skill = _common(
        actions.add_parser(
            "skill",
            help="Copy the skill that teaches an assistant these commands.",
            description="Copy the skill that teaches an assistant the commands of nanopnp to a "
            "folder where the assistant's program looks for skills. With no option, list the "
            "folders and what each holds, and copy nothing.",
        )
    )
    where = skill.add_mutually_exclusive_group()
    for option, (skills, programs) in _SKILLS.items():
        where.add_argument(
            option,
            dest="skills",
            action="store_const",
            const=skills,
            help=f"Copy it to {skills.as_posix()}, for {programs}.",
        )
    where.add_argument(
        "--to",
        dest="skills",
        type=Path,
        metavar="FOLDER",
        help="Copy it into this folder of skills, as a folder of its own.",
    )
    skill.add_argument(
        "--user",
        action="store_true",
        help="Start from the home folder and not from the working folder, for all of the user's "
        "projects.",
    )
    skill.add_argument("--force", action="store_true", help="Replace a copy that differs.")
    skill.set_defaults(handler=_skill, parser=skill)
