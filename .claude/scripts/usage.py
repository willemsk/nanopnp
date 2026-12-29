"""Measure a Claude Code session's cost in the units of §8.3 (§8.2.37 AM10, AM11).

Reads the session's transcript, ``<config>/projects/<project>/<session>.jsonl``, and the transcripts
of its sub-agents beside it, and prints one Markdown line for a report or a pull request:

    Measured (review): 2 sessions, 1.4 agent hours, 4 touches; claude-opus-5-5 0.20 M out, 43 M
    cached

- **Sessions** are the main transcript's context windows: one, and one more for each compaction
  (``compact_boundary``) after the window's first prompt. Where sub-agents ran, the line names
  their count after the sessions (§8.3: a carried package is one session and its helpers).
- **Agent hours** add the gaps between consecutive events of the main transcript and its
  sub-agents', taken as one timeline, less the waits for the author: the gap before a prompt the
  author typed, the time an ``AskUserQuestion`` call waits for its answer, and any gap over 30
  minutes, taken as the author away.
- **Touches** are the main transcript's: the prompts the author typed (a command, ``/compact`` or a
  message) and the answered ``AskUserQuestion`` calls.
- **Tokens** count each API message once, by model, over the main transcript and its sub-agents':
  the output tokens, thinking included, and the input read from the prompt cache.
- **Steps** split those tokens into plan, build, review, ship and other, for ``--json``, the log and
  ``--summary``. A sub-agent's step is its agent's, ``agentType`` in ``<stem>.meta.json`` beside its
  transcript: ``np-planner``, ``np-builder``, ``np-reviewer`` or ``np-shipper``. The
  ``/code-review`` hunt's agent is review, and one with a ``parentAgentId`` there takes its parent's
  step. Any other takes the main session's step at the time of its own first message, a review left
  out, since a worker can build while a review runs. The main session is in "other" until it runs
  ``/np-plan``, ``/np-implement``, ``/np-ship`` or ``/code-review``, typed or as a skill, or starts
  one of those four agents. A review ends with the last message of the agents that make it, and the
  session is then back in the step before. ``/np-carry`` changes nothing, any other ``/np-`` command
  that is typed gives "other", and a prompt that only names a command changes nothing. The message
  that makes a call counts in the step before it.

The window opens at the last prompt that ran an ``/np-`` command, or at the ``/compact`` typed just
before it; at ``--since`` (an ISO time, or a
git commit, whose author time is taken), or with ``--all`` at the session's start. The session
is ``$CLAUDE_CODE_SESSION_ID``'s, else the newest transcript of the project. Where none exists,
the line says "not measured" and the exit status is 0.

Run it as ``uv run .claude/scripts/usage.py [--label <level>] [--since <time|commit> | --all]``.

``--log`` appends one JSON line to the session's own file of the branch's log,
``.claude/measures/<branch>/<session>.jsonl``: the time, the branch, the head, the session, the
whole session's measure and each window's reading. It logs only the session that
``$CLAUDE_CODE_SESSION_ID`` names, never the newest transcript. ``just land`` runs it before the
push gate and commits the line, so no session reports its cost (RUL-p771-1).
``--summary [<branch>]`` sums a branch's log, taking each session's last line as its total and,
on the branch checked out, the running session's measure in place of its last line; it names each
first window of ``/np-implement`` over the reading limit: the ship's line for the pull request and
the plan. After the "Measured" line it prints the tokens of each step by model, on a line that
starts "By step:". A log line that was written without steps is left out of those sums, and the
line ends with how many sessions gave none.

``--reading`` measures instead what each window that an ``/np-`` command opens read before its first
``Edit``, ``Write`` or ``NotebookEdit`` (§8.2.50 AZ9): the words of project text (instructions,
records and the tree's ``CLAUDE.md``), of code and of command output, the tokens at the window's
start and at that edit, and the ten largest files of project text. A change made through a shell
command does not end the count (AZ17). A file counts when a ``Read`` or a command that only prints
files gives it: ``cat``, ``head``, ``tail`` or ``sed -n``, alone or piped through ``cut``, ``head``
or ``tail``, with ``cd``, ``echo``, ``wc``, ``ls`` and ``pwd`` between; files of code printed with
it make the result command output (AZ16). A session's first window is the one no message precedes;
the reading limit binds it for ``/np-implement`` (AZ15).
Without ``--transcript`` or ``--pages`` it reads the session's transcript and then each of its
sub-agents' by its first event's time, named by its file's stem: a helper's prompt names its
``/np-`` command, so its transcript opens a window (§8.4.4).
``--transcript`` names a transcript; ``--pages`` reads instead the transcripts of agents that paged
other sessions with the session service's ``list_events`` (AZ10), one session per paged id. A page
holds no typed prompt and no skill text, so a paged session's windows open at its first message and
after each compaction, and its window prompt is not counted. Run it
as ``uv run .claude/scripts/usage.py --reading [--transcript <jsonl> | --pages <jsonl> ...]
[--json]``.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import subprocess
from collections import Counter
from datetime import UTC, datetime
from itertools import pairwise
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
AWAY_S = 30 * 60
READING_LIMIT = 10_000
NOT_TYPED = (
    "<local-command-stdout>",
    "<local-command-caveat>",
    "<task-notification>",
    "<agent-message",
)
SKILL_TEXT = "Base directory for this skill:"
CONTINUED = "This session is being continued from a previous conversation"
EDITS = ("Edit", "Write", "NotebookEdit")
PRINTERS = ("cat", "head", "tail", "sed")
# Commands whose output is a line or two, and filters that only shorten what a printer prints.
QUIET = ("cd", "echo", "wc", "ls", "pwd")
FILTERS = ("cut", "head", "tail")
DISCARDS = ("2>/dev/null", "2>&1")
PROJECT = {"instructions", "records"}
LIST_EVENTS = "mcp__claude-code-remote__list_events"
RECORD_DIRS = ("/docs/", "/records/", "/specification/", "/knowledge/")
RECORD_NAMES = ("SPECIFICATION.md", "CHANGELOG.md", "CONTRIBUTING.md", "README.md")
CODE_DIRS = ("/src/", "/tests/", "/examples/", "/data/")
LINE_NUMBER = re.compile(r"(?m)^\s*\d+\t")
NUMBERED_CAT = re.compile(r"\bcat\s+-\w*n")
COMMAND_NAME = re.compile(r"<command-name>\s*/?([\w:-]+)\s*</command-name>")
# The command, not a path that holds its name, as `.claude/skills/np-plan/wp.md` does.
NP_COMMAND = re.compile(r"(?<![\w.])/(np-[\w-]+)")
RUNS_CLAUSE = re.compile(
    r"\buv run (?:-\S+ )*\S*clause\.py\b|\bpython3? \S*clause\.py\b|\bjust clause\b"
)
STEPS = ("plan", "build", "review", "ship", "other")
AGENT_STEPS = {
    "np-planner": "plan",
    "np-builder": "build",
    "np-reviewer": "review",
    "np-shipper": "ship",
}
COMMAND_STEPS = {
    "np-plan": "plan",
    "np-implement": "build",
    "np-ship": "ship",
    "code-review": "review",
}


def _transcript(*, own: bool = False) -> Path | None:
    config = Path(os.environ.get("CLAUDE_CONFIG_DIR", Path.home() / ".claude"))
    project = config / "projects" / re.sub(r"[^A-Za-z0-9]", "-", str(ROOT))
    session = os.environ.get("CLAUDE_CODE_SESSION_ID", "")
    if session and (project / f"{session}.jsonl").is_file():
        return project / f"{session}.jsonl"
    if own:
        return None
    found = sorted(project.glob("*.jsonl"), key=lambda path: path.stat().st_mtime)
    return found[-1] if found else None


def _events(path: Path) -> list[dict[str, Any]]:
    events = []
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(event, dict) and event.get("timestamp"):
            event["_t"] = datetime.fromisoformat(event["timestamp"]).timestamp()
            events.append(event)
    return sorted(events, key=lambda event: event["_t"])


def _blocks(event: dict[str, Any]) -> list[dict[str, Any]]:
    content = (event.get("message") or {}).get("content")
    return (
        [block for block in content if isinstance(block, dict)] if isinstance(content, list) else []
    )


def _typed(event: dict[str, Any]) -> bool:
    """Return whether ``event`` is a prompt the author typed."""
    if event.get("type") != "user" or event.get("isMeta") or event.get("isCompactSummary"):
        return False
    content = (event.get("message") or {}).get("content")
    if isinstance(content, list):
        if any(block.get("type") == "tool_result" for block in _blocks(event)):
            return False
        content = " ".join(str(block.get("text", "")) for block in _blocks(event))
    return isinstance(content, str) and not content.lstrip().startswith(NOT_TYPED)


def _start(events: list[dict[str, Any]], since: str | None, everything: bool) -> float:
    if everything or not events:
        return events[0]["_t"] if events else 0.0
    if since:
        if not re.match(r"\d{4}-\d{2}-\d{2}", since):
            since = subprocess.run(
                ["git", "log", "-1", "--format=%aI", since],
                cwd=ROOT,
                capture_output=True,
                text=True,
                check=True,
            ).stdout.strip()
        return datetime.fromisoformat(since).timestamp()
    typed = [event for event in events if _typed(event)]
    commands = [index for index, event in enumerate(typed) if "/np-" in json.dumps(event)]
    if not commands:
        return events[0]["_t"]
    first = commands[-1]
    if first and "<command-name>/compact" in json.dumps(typed[first - 1]):
        first -= 1
    return float(typed[first]["_t"])


def _subagents(path: Path) -> list[Path]:
    return sorted((path.parent / path.stem / "subagents").glob("*.jsonl"))


def _step_after(event: dict[str, Any]) -> str | None:
    # The step that an event of the main transcript moves the session to, or None.
    if _typed(event):
        text = _text((event.get("message") or {}).get("content"))
        run = COMMAND_NAME.search(text) or re.match(r"\s*/([\w:-]+)", text)
        command = run.group(1) if run else ""
        other = "other" if command.startswith("np-") and command != "np-carry" else None
        return COMMAND_STEPS.get(command, other)
    step = None
    for block in _blocks(event):
        if block.get("type") != "tool_use":
            continue
        given = block.get("input") or {}
        if block.get("name") == "Skill":
            step = COMMAND_STEPS.get(str(given.get("skill")), step)
        elif block.get("name") == "Agent":
            step = AGENT_STEPS.get(str(given.get("subagent_type")), step)
    return step


class _Steps:
    """The step of the main session at a time, and of each of its sub-agents."""

    def __init__(self, path: Path) -> None:
        # The whole transcript, because a window can open in the middle of a step.
        self.changes = [(e["_t"], step) for e in _events(path) if (step := _step_after(e))]
        self.spans: dict[Path, tuple[float, float]] = {}
        self.meta: dict[Path, dict[str, Any]] = {}
        for agent in _subagents(path):
            # The attachments before its first message can carry the main session's earlier times.
            times = [e["_t"] for e in _events(agent) if e.get("type") in ("user", "assistant")]
            if times:
                self.spans[agent] = times[0], times[-1]
            try:
                meta = json.loads(agent.with_suffix(".meta.json").read_text(encoding="utf-8"))
            except (OSError, ValueError):
                meta = None
            self.meta[agent] = meta if isinstance(meta, dict) else {}
        self.reviews = [
            self.spans[agent]
            for agent, meta in self.meta.items()
            if agent in self.spans and not meta.get("parentAgentId") and self._own(meta) == "review"
        ]

    @staticmethod
    def _own(meta: dict[str, Any]) -> str | None:
        # The hunt's agent is a `general-purpose` one, known by its description.
        if str(meta.get("description")).startswith("/code-review"):
            return "review"
        return AGENT_STEPS.get(str(meta.get("agentType")))

    def main(self, time: float) -> str:
        """Return the main session's step at ``time``."""
        began, step = next(((t, s) for t, s in reversed(self.changes) if t < time), (0.0, "other"))
        if step != "review":
            return step
        # A review made without an agent has no end that the transcript tells.
        ends = [end for start, end in self.reviews if start < time and end > began]
        return self.work(time) if ends and time > max(ends) else step

    def work(self, time: float) -> str:
        """Return the main session's step at ``time``, a review left out."""
        return next((s for t, s in reversed(self.changes) if t < time and s != "review"), "other")

    def helper(self, agent: Path, below: frozenset[Path] = frozenset()) -> str:
        """Return the step of the sub-agent whose transcript is ``agent``."""
        meta = self.meta[agent]
        if parent := meta.get("parentAgentId"):
            above = agent.with_name(f"agent-{parent}.jsonl")
            if above in self.meta and above not in below:
                return self.helper(above, below | {agent})
        if step := self._own(meta):
            return step
        return self.work(self.spans[agent][0]) if agent in self.spans else "other"


def _by_model(tokens: Counter[tuple[str, str]]) -> dict[str, dict[str, int]]:
    return {
        model: {kind: tokens[model, kind] for kind in ("out", "cached")}
        for model in sorted({model for model, _ in tokens})
    }


def _spent(path: Path, start: float) -> dict[str, Any]:
    # The tokens by model, and by step and model. One pass counts both, so the steps add up.
    known = _Steps(path)
    tokens: Counter[tuple[str, str]] = Counter()
    steps: dict[str, Counter[tuple[str, str]]] = {step: Counter() for step in STEPS}
    seen: set[str] = set()
    for transcript in [path, *_subagents(path)]:
        helper = None if transcript == path else known.helper(transcript)
        for event in _events(transcript):
            message = event.get("message") or {}
            usage, key = message.get("usage"), message.get("id") or event.get("uuid")
            if event.get("type") != "assistant" or not usage or key in seen or event["_t"] < start:
                continue
            seen.add(key)
            model = str(message.get("model", "unknown"))
            step = helper or known.main(event["_t"])
            for kind, field in (("out", "output_tokens"), ("cached", "cache_read_input_tokens")):
                tokens[model, kind] += usage.get(field) or 0
                steps[step][model, kind] += usage.get(field) or 0
    return {
        "tokens": _by_model(tokens),
        "steps": {step: _by_model(used) for step, used in steps.items() if used},
    }


def measure(path: Path, start: float) -> dict[str, Any]:
    """Return the sessions, agent hours, touches and tokens of ``path`` from ``start``.

    The tokens are given by model, and again by step and model.
    """
    events = [event for event in _events(path) if event["_t"] >= start]
    asked = {
        block["id"]
        for event in events
        for block in _blocks(event)
        if block.get("type") == "tool_use" and block.get("name") == "AskUserQuestion"
    }
    # The main transcript and its sub-agents' make one timeline: a wait on a helper is work.
    helpers = [
        [{**event, "_helper": True} for event in _events(transcript) if event["_t"] >= start]
        for transcript in _subagents(path)
    ]
    timeline = sorted(
        [*events, *(event for run in helpers for event in run)], key=lambda e: e["_t"]
    )
    seconds, touches, sessions = 0.0, 0, 1
    for before, event in zip([None, *timeline], timeline, strict=False):
        main = not event.get("_helper")
        answered = main and any(block.get("tool_use_id") in asked for block in _blocks(event))
        typed = main and _typed(event)
        touches += typed or answered
        sessions += main and event.get("subtype") == "compact_boundary"
        gap = event["_t"] - before["_t"] if before else 0.0
        if not (typed or answered or gap > AWAY_S):
            seconds += gap
    opening = next((event for event in events if _typed(event)), None)
    if opening is not None and "<command-name>/compact" in json.dumps(opening):
        sessions -= 1
    return {
        "sessions": sessions,
        "helpers": sum(1 for run in helpers if run),
        "agent_hours": round(seconds / 3600, 1),
        "touches": touches,
        **_spent(path, start),
    }


def _text(content: object) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return " ".join(
            str(block.get("text", ""))
            for block in content
            if isinstance(block, dict) and block.get("type") == "text"
        )
    return ""


def _path_class(path: str, root: str) -> str:
    # A path outside the tree, such as a saved tool result, is commands.
    if path.startswith(("/", "~")) and not path.startswith(f"{root}/"):
        return "commands"
    path = path if path.startswith("/") else f"/{path}"
    name = path.rsplit("/", 1)[-1]
    if path.endswith((".py", ".sh", ".cjs", ".js", ".html", ".css")):
        return "code"
    if "/.claude/" in path or path.endswith("CLAUDE.md"):
        return "instructions"
    if any(part in path for part in RECORD_DIRS) or name in RECORD_NAMES:
        return "records"
    if any(part in path for part in CODE_DIRS):
        return "code"
    return "commands"


def _segments(command: str) -> list[list[str]] | None:
    try:
        words = shlex.split(command, comments=True)
    except ValueError:
        return None
    segments: list[list[str]] = [[]]
    for word in words:
        if word in ("&&", ";"):
            segments.append([])
        elif word.endswith(";") and word != ";":
            segments[-1].append(word[:-1])
            segments.append([])
        else:
            segments[-1].append(word)
    return [kept for segment in segments if (kept := [w for w in segment if w not in DISCARDS])]


def _printed_files(command: str) -> list[str] | None:
    # The files of a command that only prints them. Any other command, a pipe into anything but a
    # shortening filter, or a redirection gives None.
    files: list[str] = []
    for segment in _segments(command) or []:
        head, *args = segment
        if head in QUIET:
            continue
        if "|" in args:
            args, piped = args[: args.index("|")], args[args.index("|") :]
            follows = [after for before, after in pairwise([*piped, ""]) if before == "|"]
            if any(name not in FILTERS for name in follows):
                return None
        if head not in PRINTERS or any(arg in (">", ">>", "<") for arg in args):
            return None
        if head == "sed":
            if not args or args[0] != "-n" or len(args) < 3:
                return None
            args = args[2:]
        operands, skip = [], False
        for arg in args:
            if skip:
                skip = False
            elif arg in ("-n", "-c") and head in ("head", "tail"):
                # head's and tail's count; cat's -n numbers the lines and takes no value.
                skip = True
            elif not arg.startswith("-"):
                operands.append(arg)
        if not operands:
            return None
        files += operands
    return files or None


def _classify(call: dict[str, Any], root: str) -> tuple[str, str | None]:
    # One file has one name in a window's list, read by its full path or from the tree's root.
    def shown(path: str) -> str:
        return path.removeprefix(f"{root}/")

    name, given = call.get("name"), call.get("input") or {}
    if name == "Read" and given.get("file_path"):
        return _path_class(str(given["file_path"]), root), shown(str(given["file_path"]))
    if name == "Grep" and given.get("path"):
        return _path_class(str(given["path"]), root), shown(str(given["path"]))
    if name == "Bash":
        command = str(given.get("command", ""))
        # A run of the script prints records; a command that only names its file does not.
        if RUNS_CLAUSE.search(command):
            return "records", "clause.py"
        files = _printed_files(command)
        if files:
            classes = {_path_class(path, root) for path in files}
            # Instructions and records printed together are project text. The result does not say
            # where one file ends, so the first file's class takes the words.
            if len(classes) == 1 or classes <= PROJECT:
                names = " ".join(dict.fromkeys(shown(path) for path in files))
                return _path_class(files[0], root), names
    return "commands", None


def _page_events(path: Path) -> dict[str, list[dict[str, Any]]]:
    calls: dict[str, str] = {}
    pages: list[tuple[str, str]] = []
    for event in _events(path):
        for block in _blocks(event):
            if block.get("type") == "tool_use" and block.get("name") == LIST_EVENTS:
                calls[block["id"]] = str((block.get("input") or {}).get("session_id", ""))
            elif block.get("type") == "tool_result" and block.get("tool_use_id") in calls:
                text = _text(block.get("content"))
                saved = re.search(r"saved to (\S+?\.txt)", text)
                if saved and Path(saved.group(1)).is_file():
                    text = Path(saved.group(1)).read_text(encoding="utf-8")
                pages.append((calls[block["tool_use_id"]], text))
    found: dict[str, dict[str, dict[str, Any]]] = {}
    for session, text in pages:
        start, end = text.find('{"ccr"'), text.rfind("}")
        if start < 0:
            continue
        try:
            data = json.loads(text[start : end + 1])["ccr"]["data"]
        except (json.JSONDecodeError, KeyError, TypeError):
            continue
        for raw in data:
            kind = "assistant" if "assistant" in raw else "user" if "user" in raw else None
            if kind is None:
                continue
            inner = raw[kind].get("internal_anthropic_catchall") or {}
            if inner.get("parent_tool_use_id") or not inner.get("timestamp"):
                continue
            event = {
                "type": kind,
                "message": inner.get("message") or {},
                "timestamp": inner["timestamp"],
                "_t": datetime.fromisoformat(inner["timestamp"]).timestamp(),
                "session": session,
                "page": True,
            }
            if "isMeta" in inner:
                event["isMeta"] = inner["isMeta"]
            if "tool_use_result" in inner:
                # A page's name for a transcript's ``toolUseResult``.
                event["toolUseResult"] = inner["tool_use_result"]
            key = raw[kind].get("uuid") or f"{inner['timestamp']}{json.dumps(event['message'])}"
            found.setdefault(session, {})[key] = event
    return {
        session: sorted(events.values(), key=lambda event: event["_t"])
        for session, events in found.items()
    }


def _paged(pages: list[Path]) -> dict[str, list[dict[str, Any]]]:
    # Several agents can page one session, so the events of one session are merged.
    sessions: dict[str, list[dict[str, Any]]] = {}
    for page in pages:
        for session, events in _page_events(page).items():
            merged = {
                json.dumps(event, sort_keys=True): event
                for event in [*sessions.get(session, []), *events]
            }
            sessions[session] = sorted(merged.values(), key=lambda event: event["_t"])
    return sessions


def _np_command(text: str) -> re.Match[str] | None:
    # A prompt that runs a command names it in a tag, and its arguments may name another: a
    # /compact prompt that carries the next step holds `/np-` and opens no window.
    named = COMMAND_NAME.search(text)
    if named and not named.group(1).startswith("np-"):
        return None
    return NP_COMMAND.search(text)


def _window_name(event: dict[str, Any]) -> str:
    text = _text((event.get("message") or {}).get("content"))
    command = _np_command(text)
    args = re.search(r"<command-args>(.*?)</command-args>", text, re.DOTALL)
    rest = args.group(1) if args else text[command.end() :] if command else ""
    return " ".join([command.group(1) if command else "np-", *rest.split()[:2]])


def _tokens(event: dict[str, Any]) -> int:
    usage = (event.get("message") or {}).get("usage") or {}
    return sum(
        usage.get(field) or 0
        for field in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens")
    )


def reading(events: list[dict[str, Any]], claude_md: int) -> list[dict[str, Any]]:
    """Return what each ``/np-`` window of one session's ``events`` read before its first edit."""
    if events and events[0].get("page"):
        continued = {
            index
            for index, event in enumerate(events)
            if event.get("type") == "user"
            and _text((event.get("message") or {}).get("content")).startswith(CONTINUED)
        }
        opens = sorted({0} | continued)
    else:
        opens = [
            index
            for index, event in enumerate(events)
            if _typed(event)
            and _np_command(_text((event.get("message") or {}).get("content")))
            and not _text((event.get("message") or {}).get("content"))
            .lstrip()
            .startswith(SKILL_TEXT)
        ]
    # The session's own checkout, which a transcript measured from another one names in `cwd`.
    root = next((str(event["cwd"]) for event in events if event.get("cwd")), str(ROOT))
    windows = []
    for number, first in enumerate(opens):
        last = opens[number + 1] if number + 1 < len(opens) else len(events)
        before = [
            event for event in events[:first] if event.get("type") == "assistant" and _tokens(event)
        ]
        words: Counter[str] = Counter()
        files: Counter[str] = Counter()
        calls: dict[str, dict[str, Any]] = {}
        page = bool(events[first].get("page"))
        if not page:
            words["instructions"] += len(_text(events[first]["message"].get("content")).split())
        start_tokens, edit_tokens, edited = None, None, False
        for event in events[first + (not page) : last]:
            if event.get("type") == "assistant" and _tokens(event):
                start_tokens = start_tokens if start_tokens is not None else _tokens(event)
                edit_tokens = _tokens(event)
            text = _text((event.get("message") or {}).get("content"))
            if event.get("type") == "user" and text.lstrip().startswith(SKILL_TEXT):
                # The project's own skill: the user's and a plug-in's also sit in a `.claude/`.
                own = f"{root}/.claude/" in text.split("\n", 1)[0]
                words["instructions" if own else "commands"] += len(text.split())
            for block in _blocks(event):
                if block.get("type") == "tool_use":
                    calls[block.get("id", "")] = block
                    edited = edited or block.get("name") in EDITS
                elif block.get("type") == "tool_result" and block.get("tool_use_id") in calls:
                    call = calls[block["tool_use_id"]]
                    kind, path = _classify(call, root)
                    result = _text(block.get("content"))
                    command = str((call.get("input") or {}).get("command", ""))
                    if call.get("name") == "Read" or (path and NUMBERED_CAT.search(command)):
                        result = LINE_NUMBER.sub("", result)
                    count = len(result.split())
                    words[kind] += count
                    if path and kind in ("instructions", "records"):
                        files[path] += count
            if edited:
                break
        project = words["instructions"] + words["records"] + claude_md
        windows.append(
            {
                "session": events[first].get("session", ""),
                "window": (
                    ("after compaction" if first else "start")
                    if events[first].get("page")
                    else _window_name(events[first])
                ),
                "first": start_tokens is not None and not before,
                "edit": edited,
                "project": project,
                "instructions": words["instructions"],
                "records": words["records"],
                "claude_md": claude_md,
                "code": words["code"],
                "commands": words["commands"],
                "tokens_start": start_tokens or 0,
                "tokens_edit": edit_tokens or 0,
                "files": dict(files.most_common()),
                "read_order": list(files),
            }
        )
    return windows


def _reading_line(window: dict[str, Any]) -> str:
    largest = ", ".join(f"{path} {count:,}" for path, count in list(window["files"].items())[:10])
    edit = "the first edit" if window["edit"] else "the window's end (no edit)"
    return (
        f"Reading ({window['session']}, {window['window']}, "
        f"{'first window' if window['first'] else 'later window'}): "
        f"{window['project']:,} words of project text before {edit} "
        f"(instructions {window['instructions']:,}; records {window['records']:,}; "
        f"CLAUDE.md {window['claude_md']:,}); code {window['code']:,}; "
        f"commands {window['commands']:,}; {window['tokens_start']:,} tokens at the start, "
        f"{window['tokens_edit']:,} at the {'edit' if window['edit'] else 'end'}; "
        f"largest: {largest or 'none'}"
    )


def _count(number: int, noun: str) -> str:
    return f"{number} {noun}" + ("" if number == 1 else "es" if noun.endswith("ch") else "s")


def main() -> int:
    """Print the measured line, or "not measured" where there is no transcript."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--label", default="session", help="the level measured, for the line")
    window = parser.add_mutually_exclusive_group()
    window.add_argument("--since", help="an ISO time or a git commit that opens the window")
    window.add_argument("--all", action="store_true", help="measure the whole session")
    parser.add_argument("--json", action="store_true", help="print the measurement as JSON")
    parser.add_argument("--reading", action="store_true", help="measure the reading (AZ9)")
    parser.add_argument("--transcript", type=Path, help="the transcript to read with --reading")
    parser.add_argument(
        "--pages", type=Path, nargs="+", help="transcripts of agents that paged sessions"
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--log", action="store_true", help="append the session's line to the log")
    mode.add_argument("--summary", nargs="?", const="", help="sum a branch's log (default: this)")
    args = parser.parse_args()
    if args.log:
        return _main_log()
    if args.summary is not None:
        return _main_summary(args.summary or None)
    if (args.transcript or args.pages) and not args.reading:
        parser.error("--transcript and --pages need --reading")
    if args.transcript and args.pages:
        parser.error("--reading takes --transcript or --pages, not both")
    if args.reading:
        if args.since or args.all:
            parser.error("--reading takes no --since or --all")
        return _main_reading(args.transcript, args.pages, args.json)
    path = _transcript()
    if path is None:
        print(f"Measured ({args.label}): not measured, no Claude Code transcript on this host.")
        return 0
    result = measure(path, _start(_events(path), args.since, args.all))
    if args.json:
        print(json.dumps(result, indent=2))
        return 0
    print(_line(args.label, result))
    return 0


def _spend(tokens: dict[str, dict[str, int]]) -> str:
    return ", ".join(
        f"{model} {use['out'] / 1e6:.2f} M out, {use['cached'] / 1e6:.0f} M cached"
        for model, use in tokens.items()
    )


def _step_line(entries: list[dict[str, Any]]) -> str:
    logged = [entry["steps"] for entry in entries if "steps" in entry]
    if not logged:
        return "By step: not logged"
    spent: dict[str, Counter[tuple[str, str]]] = {step: Counter() for step in STEPS}
    for steps in logged:
        for step, models in steps.items():
            for model, use in models.items():
                spent[step].update({(model, kind): count for kind, count in use.items()})
    parts = "; ".join(f"{step}: {_spend(_by_model(used))}" for step, used in spent.items() if used)
    missing = len(entries) - len(logged)
    note = f"; {missing} of {_count(len(entries), 'session')} gave no steps" if missing else ""
    return f"By step: {parts or 'no tokens'}{note}"


def _line(label: str, result: dict[str, Any]) -> str:
    spend = _spend(result["tokens"])
    helpers = f"{_count(result['helpers'], 'sub-agent')}, " if result["helpers"] else ""
    return (
        f"Measured ({label}): {_count(result['sessions'], 'session')}, {helpers}"
        f"{result['agent_hours']} agent hours, {_count(result['touches'], 'touch')}; "
        f"{spend or 'no tokens'}"
    )


def _main_reading(transcript: Path | None, pages: list[Path] | None, as_json: bool) -> int:
    windows = _windows(transcript, pages)
    if windows is None:
        print("Reading: not measured, no Claude Code transcript on this host.")
        return 0
    if as_json:
        print(json.dumps(windows, indent=2))
    else:
        print("\n".join(_reading_line(window) for window in windows) or "Reading: no /np- window")
    return 0


def _windows(
    transcript: Path | None, pages: list[Path] | None, *, helpers: bool = False
) -> list[dict[str, Any]] | None:
    """Return the reading of each window, or None where there is no transcript."""
    claude_md = len((ROOT / "CLAUDE.md").read_text(encoding="utf-8").split())
    sessions: dict[str, list[dict[str, Any]]] = {}
    if pages:
        sessions = _paged(pages)
    else:
        found = transcript or _transcript()
        if found is None:
            return None
        sessions[found.stem] = [{**event, "session": found.stem} for event in _events(found)]
        if transcript is None or helpers:
            # A helper's prompt names its command, so its transcript opens a window of its own.
            runs = [
                [{**event, "session": helper.stem} for event in _events(helper)]
                for helper in _subagents(found)
            ]
            for run in sorted((run for run in runs if run), key=lambda run: run[0]["_t"]):
                sessions[run[0]["session"]] = run
    return [window for events in sessions.values() for window in reading(events, claude_md)]


def _log_dir(branch: str) -> Path:
    # One file per session, so that two checkouts landing on one branch never touch one file.
    return ROOT / ".claude" / "measures" / re.sub(r"[^A-Za-z0-9._-]", "-", branch)


def _git(*args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=ROOT, capture_output=True, text=True, check=True
    ).stdout.strip()


def _branch() -> str:
    return _git("branch", "--show-current") or "detached"


def _entry(path: Path, branch: str) -> dict[str, Any]:
    windows = _windows(path, None, helpers=True) or []
    return {
        "time": datetime.now(UTC).isoformat(timespec="seconds"),
        "branch": branch,
        "head": _git("rev-parse", "--short", "HEAD"),
        "session": path.stem,
        **measure(path, _start(_events(path), None, True)),
        "reading": [
            {key: window[key] for key in ("session", "window", "first", "edit", "project")}
            for window in windows
        ],
    }


def _main_log() -> int:
    path = _transcript(own=True)
    if path is None:
        print("usage: not logged, no transcript of this session ($CLAUDE_CODE_SESSION_ID)")
        return 0
    branch = _branch()
    log = _log_dir(branch) / f"{path.stem}.jsonl"
    log.parent.mkdir(parents=True, exist_ok=True)
    with log.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(_entry(path, branch), separators=(",", ":")) + "\n")
    print(f"usage: logged to {log.relative_to(ROOT)}")
    return 0


def _main_summary(branch: str | None) -> int:
    current = _branch()
    branch = branch or current
    # Each line holds its session's whole cost so far: the last line of a session is its total.
    last: dict[str, dict[str, Any]] = {}
    for log in sorted(_log_dir(branch).glob("*.jsonl")):
        lines = log.read_text(encoding="utf-8").splitlines()
        if lines:
            entry = json.loads(lines[-1])
            last[entry["session"]] = entry
    live = _transcript(own=True) if branch == current else None
    if live is not None:
        last[live.stem] = _entry(live, branch)
    if not last:
        print(f"Measured: not measured, no log at {_log_dir(branch).relative_to(ROOT)}")
        return 0
    tokens: Counter[tuple[str, str]] = Counter()
    for entry in last.values():
        for model, use in entry["tokens"].items():
            tokens[model, "out"] += use["out"]
            tokens[model, "cached"] += use["cached"]
    total = {
        key: sum(entry[key] for entry in last.values())
        for key in ("sessions", "helpers", "touches")
    }
    total["agent_hours"] = round(sum(entry["agent_hours"] for entry in last.values()), 1)
    total["tokens"] = _by_model(tokens)
    print(_line(branch, total))
    print(_step_line(list(last.values())))
    # The limit binds the first window of /np-implement, a helper's included (§8.4.4).
    over = [
        window
        for entry in last.values()
        for window in entry.get("reading", [])
        if window["first"]
        and window["window"].startswith("np-implement")
        and window["project"] > READING_LIMIT
    ]
    print(
        "Reading: "
        + (
            "; ".join(f"{w['session']}, {w['window']}: {w['project']:,} words" for w in over)
            + f" over the {READING_LIMIT:,}-word limit"
            if over
            else f"no first window of /np-implement over the {READING_LIMIT:,}-word limit"
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
