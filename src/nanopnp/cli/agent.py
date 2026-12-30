"""The commands of the agent interface: the server, the skill and the record of actions."""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from collections.abc import Mapping
from pathlib import Path
from typing import TYPE_CHECKING

from nanopnp.agent.skill import copy_skill, held_copy, skill_folder
from nanopnp.cli.common import _common, _emit, _refuse
from nanopnp.core.errors import EXIT_OK, InvalidValueError, worded

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.cli.common import Subparsers

# Where each program looks for skills, below the working folder and below the home folder.
_SKILLS = {
    "--claude": (Path(".claude/skills"), "Claude Code"),
    "--agents": (Path(".agents/skills"), "Codex, Gemini CLI, Antigravity and Cursor"),
}
# The longest argument, earlier value or removed part that a line of words gives.
_WIDTH = 120
_HELD = {"absent": "no copy", "same": "a copy", "differs": "a copy that differs"}


def _serve(args: argparse.Namespace) -> int:
    from nanopnp.api.project import Project
    from nanopnp.core import extensions
    from nanopnp.core.stages import MissingExtraError

    missing = MissingExtraError(
        "nanopnp agent serve needs the 'mcp' extra, which is not installed or holds another "
        "release of mcp than nanopnp needs. Install the extras with `uv sync --all-extras`.",
        name="mcp",
    )
    if importlib.util.find_spec("mcp") is None:
        raise missing
    try:
        from nanopnp.agent.server import serve
    except ImportError as error:
        # The first major release, which another package may bring, lacks parts that this needs.
        raise missing from error
    # Before the server starts, so that a folder that is no project, or an extension that is
    # refused, stops the command and not an assistant's first call.
    extensions.load()
    project = Project.open(args.project, index=False)
    serve(project.root)
    return EXIT_OK


def _skill(args: argparse.Namespace) -> int:
    as_json = bool(getattr(args, "json", False))
    if args.skills is None:
        if args.user or args.force:
            _refuse(args, "--user and --force need one of --claude, --agents and --to.")
        return _skill_places(as_json=as_json)
    folder = _below(args.skills, user=args.user)
    try:
        held = held_copy(folder)
        if held == "differs" and not args.force:
            raise InvalidValueError(
                f"{folder} holds a copy of the skill that differs from this one. Give --force to "
                "replace it."
            )
        if held != "same":
            copy_skill(folder)
    except OSError as error:
        raise InvalidValueError(
            f"The skill cannot be copied to {folder}: {error.strerror or error}."
        ) from error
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
    try:
        base = Path.home() if user else Path.cwd()
        # A program takes a skill only from a folder of the skill's own name.
        return base / skills.expanduser() / skill_folder().name
    except RuntimeError as error:
        raise InvalidValueError(
            f"{skills} names no folder of this computer. {str(error).rstrip('.')}."
        ) from error


def _record(args: argparse.Namespace) -> int:
    from nanopnp.api.project import ACTIONS_RECORD, Project, linked_record

    root = Project.open(args.project, index=False).root
    if (link := linked_record(root)) is not None:
        raise InvalidValueError(
            "The record of a project is not kept behind a link.", file=str(link)
        )
    file = root / ACTIONS_RECORD
    held = file.read_bytes() if file.is_file() else b""
    if getattr(args, "json", False):
        # As written, which a text stream would not leave a line's end on Windows.
        sys.stdout.flush()
        sys.stdout.buffer.write(held)
        return EXIT_OK
    lines = [
        _line_words(number, line)
        for number, line in enumerate(held.split(b"\n"), start=1)
        if line.strip()
    ]
    # A file or a pipe on Windows takes the letters of one code page alone.
    encoding = sys.stdout.encoding or "utf-8"
    for said in lines or ["no action is recorded"]:
        print(said.encode(encoding, "backslashreplace").decode(encoding))
    return EXIT_OK


def _line_words(number: int, written: bytes) -> str:
    try:
        line = json.loads(written)
    except ValueError:
        line = None
    if not isinstance(line, dict):
        return f"line {number} does not read"
    head = [str(line.get(key, "unknown")) for key in ("at", "actor", "action", "outcome")]
    said = [_plain(word) for word in head]
    # A deletion is final, so its line names all that went.
    width = None if line.get("kind") == "delete" else _WIDTH
    arguments = line.get("arguments")
    if not isinstance(arguments, Mapping):
        arguments = {}
    if arguments:
        said.append(", ".join(f"{_plain(key)} {_brief(arguments[key])}" for key in arguments))
    if line.get("message"):
        said.append(_plain(line["message"]))
    # A change can fall on another item than its arguments name, such as a study's model.
    if "item" in line and line["item"] != arguments.get("item"):
        said.append(f"item: {_brief(line['item'], None)}")
    if "before" in line:
        said.append(f"before: {_brief(line['before'])}")
    # A call that broke off names what it had done by then, which its outcome alone would deny.
    when = "" if line.get("outcome") == "done" else " before it stopped"
    if "removed" in line:
        said.append(f"removed{when}: {_brief(line['removed'], width)}")
    if "outside" in line:
        said.append(f"outside the project{when}: {_brief(line['outside'], None)}")
    if "also" in line:
        said.append(f"also made or changed: {_brief(line['also'], None)}")
    return "  ".join(said)


def _brief(value: object, width: int | None = _WIDTH) -> str:
    if isinstance(value, Mapping):
        value = {key: "not set" if held is None else held for key, held in value.items()}
    said = _plain("not set" if value is None else worded(value))
    return said if width is None or len(said) <= width else f"{said[: width - 3]}..."


def _plain(value: object) -> str:
    # The words are another program's: a line's end or a terminal's own code among them would
    # hide what stands beside it.
    return "".join(
        letter if letter.isprintable() else "?" for letter in " ".join(str(value).split())
    )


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

    record = _common(
        actions.add_parser(
            "record",
            help="Print the actions that an assistant took in a project.",
            description="Print one line for each call that an assistant made in a project, the "
            "oldest first. It gives the time, the assistant's program, the action, how it ended, "
            "and what it changed or deleted. With --json, print the lines as they are written, "
            "each a JSON object. An exported copy of a project carries the same record.",
        )
    )
    record.add_argument("project", type=Path, help="The project folder.")
    record.set_defaults(handler=_record, parser=record)
