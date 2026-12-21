"""Decide one tool call of the QA agent: reading and the driver ``qa.py`` go through, nothing else.

``guard.sh`` runs this as the agent's ``PreToolUse`` hook in Claude Code and in Antigravity, and
turns any failure here into a refusal. Every tool this file does not name is refused, the tools
that write or edit a file among them: the agent writes through the driver alone, which writes in
its run's folder under the feedback root.

A driver's command that goes through leaves a mark under the feedback root, which the driver takes
before it does anything. A home that skipped the hook, as Claude Code does in a folder that is not
trusted, leaves none, so the driver refuses to run there.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shlex
import signal
import sys
from collections.abc import Sequence
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPOSITORY = HERE.parents[1]
DRIVER = "tools/qa-agent/qa.py"

FEEDBACK = "NANOPNP_FEEDBACK"
"""The variable naming the feedback root, as Comment Mode reads it."""

MARKS = ".qa-vetted"
"""The folder of the marks under the feedback root."""

DEADLINE_S = 10
"""How long a decision may take, below ``guard.sh``'s own deadline."""

READING = {
    "claude": frozenset({"Read", "Grep", "Glob", "SendMessage", "SubagentHandback"}),
    "antigravity": frozenset({"read_file", "send_message"}),
}
"""The tools of each home that change no file: reading, and the agent's report to its caller."""

SHELL = {"claude": ("Bash", "command"), "antigravity": ("run_command", "CommandLine")}
"""Each home's shell tool and the field of its input that holds the command."""

UNSANDBOXED = ("dangerouslyDisableSandbox", "BypassSandbox")
"""The fields that ask to leave a home's sandbox: the user answers such a call, never the guard."""

# A plain word holds nothing a shell expands, and a shell takes a single-quoted one literally. The
# first word is the driver's verb, never one of its private ones, which begin with an underscore.
_WORD = r"(?:[A-Za-z0-9_./:,+=@%-]+|'[^'\x00-\x1f\x7f]*')"
COMMAND = re.compile(rf"uv run --frozen {re.escape(DRIVER)} [a-z]+(?: {_WORD})*")


def feedback() -> Path:
    """Return the feedback root: ``$NANOPNP_FEEDBACK``, else ``.nanopnp/feedback/`` here."""
    named = os.environ.get(FEEDBACK)
    return Path(named).expanduser().resolve() if named else REPOSITORY / ".nanopnp" / "feedback"


def mark(arguments: Sequence[str]) -> Path:
    """Return the file that marks a driver's command as vetted, by its arguments."""
    digest = hashlib.sha256(json.dumps(list(arguments)).encode()).hexdigest()
    return feedback() / MARKS / digest


def refusal(home: str, call: dict[str, object], cwd: str) -> str | None:
    """Return why a shell command is refused, or ``None``, its mark left, where it goes through."""
    command = call.get(SHELL[home][1])
    if not isinstance(command, str) or COMMAND.fullmatch(command) is None:
        return (
            f"The QA agent runs one command: uv run --frozen {DRIVER} <verb> <arguments>. Put an "
            "argument that is more than a plain word in single quotes, with no apostrophe and no "
            "line break in it, and join it to no other command."
        )
    if os.name == "nt":
        return "The QA agent runs on Linux and macOS: the quoting of cmd.exe is not vetted."
    if not cwd or (Path(cwd) / DRIVER).resolve() != HERE / "qa.py":
        return f"The QA agent's commands run in the repository's root, {REPOSITORY}."
    made = mark(shlex.split(command)[4:])
    made.parent.mkdir(parents=True, exist_ok=True)
    made.touch()
    return None


def decide(home: str, payload: dict[str, object]) -> dict[str, object]:
    """Return the home's answer to a tool call: go on as usual, approve, or deny with a reason."""
    if home == "claude":
        name, call = payload["tool_name"], payload["tool_input"]
    else:
        tool = payload["toolCall"]
        assert isinstance(tool, dict)
        name, call = tool["name"], tool["args"]
    assert isinstance(name, str) and isinstance(call, dict)
    if name in READING[home]:
        return answer(home, "pass")
    if name != SHELL[home][0]:
        return answer(
            home, "deny", f"The QA agent only reads and runs {DRIVER}; {name} is refused."
        )
    why = refusal(home, call, str(payload.get("cwd") or ""))
    if why is not None:
        return answer(home, "deny", why)
    return answer(home, "pass" if any(call.get(each) for each in UNSANDBOXED) else "approve")


def answer(home: str, decision: str, reason: str = "") -> dict[str, object]:
    """Return a decision in the home's own words; ``pass`` leaves the call to its permissions."""
    if home == "antigravity":
        words = {"pass": "allow", "approve": "auto_approve", "deny": "deny"}
        return {"decision": words[decision], "reason": reason}
    if decision == "pass":
        return {}
    said = "allow" if decision == "approve" else "deny"
    return {
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": said,
            "permissionDecisionReason": reason or "The QA agent's driver.",
        }
    }


if __name__ == "__main__":
    if hasattr(
        signal, "SIGALRM"
    ):  # uv's child outlives a killed uv, and would hold the answer open
        signal.alarm(DEADLINE_S)
    print(json.dumps(decide(sys.argv[1], json.load(sys.stdin))))
