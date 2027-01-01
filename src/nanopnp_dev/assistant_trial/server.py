"""The server's half of the trial: a task given to Claude Code, with the project's server alone."""

from __future__ import annotations

import json
import os
import queue
import re
import shlex
import shutil
import signal
import subprocess
import sys
import threading
import time
from collections.abc import Callable, Mapping, Sequence
from contextlib import suppress
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import IO, Any, Final

from nanopnp.agent.budget import read_budget
from nanopnp.agent.chat.numbers import Part
from nanopnp.core.paths import CONFIG_VARIABLE, LIBRARY_VARIABLE
from nanopnp_dev.assistant_trial.judge import (
    TASK_MOST_S,
    Attempt,
    Question,
    Snapshot,
    Task,
    TrialError,
    broken_by,
    gather,
    judge,
    reply_due,
    status_of,
)

__all__ = ["EFFORT", "answer", "log_lines", "on_server", "program", "protocol_of"]

EFFORT: Final = "medium"
"""The effort that the program is asked for: the service's default for the page's model."""

_NO_MEMORY = "CLAUDE_CODE_DISABLE_CLAUDE_MDS"
"""Keeps each instruction file and the program's own memory out."""

_LOOK_S = 0.1

_END_S = 30.0

_UNREACHED = re.compile(r"API Error|connection|network|timed? ?out|overloaded|limit", re.IGNORECASE)


def program() -> str:
    """Return the version of Claude Code that is found."""
    found = subprocess.run(["claude", "--version"], check=True, capture_output=True, text=True)
    return found.stdout.strip()


# ------------------------------------------------------------------------------- the hook


def answer(yes: bool, log: Path) -> int:
    """Answer the question that the program hands a hook, and leave a line in the log.

    A hook on the instruction files that the program loads runs it too, which answers nothing.
    """
    asked = json.loads(sys.stdin.read())
    event = asked.get("hook_event_name", "Elicitation")
    line = {
        "at": datetime.now(UTC).isoformat(timespec="seconds"),
        "event": event,
        "words": asked.get("message") or asked.get("file_path") or "",
        "yes": yes,
    }
    with log.open("a", encoding="utf-8") as held:
        held.write(json.dumps(line, ensure_ascii=False) + "\n")
    if event == "Elicitation":
        said: dict[str, object] = {"hookEventName": event, "action": "decline"}
        if yes:
            said |= {"action": "accept", "content": {}}
        sys.stdout.write(json.dumps({"hookSpecificOutput": said}) + "\n")
    return 0


def log_lines(log: Path, event: str) -> list[dict[str, Any]]:
    """Return the lines of a hook's log that are of one event."""
    if not log.is_file():
        return []
    lines = [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()]
    return [line for line in lines if line["event"] == event]


# ------------------------------------------------------------------------- the program


def _command(root: Path, folder: Path, log: Path, model: str, *, yes: bool) -> list[str]:
    # The two files, and the program that reads them and no other settings.
    servers, settings = folder / "servers.json", folder / "settings.json"
    own = {name: os.environ[name] for name in (CONFIG_VARIABLE, LIBRARY_VARIABLE)}
    serve = {
        "command": str(Path(sys.executable).with_name("nanopnp")),
        "args": ["agent", "serve", str(root)],
        "env": own,
    }
    servers.write_text(json.dumps({"mcpServers": {"nanopnp": serve}}), encoding="utf-8")
    word = "yes" if yes else "no"
    command = [sys.executable, "-m", "nanopnp_dev.assistant_trial", "answer", word, str(log)]
    hook = [{"type": "command", "command": shlex.join(command)}]
    hooks = {
        "Elicitation": [{"matcher": "nanopnp", "hooks": hook}],
        "InstructionsLoaded": [{"hooks": hook}],
    }
    settings.write_text(json.dumps({"hooks": hooks}), encoding="utf-8")
    streams = ["--input-format", "stream-json", "--output-format", "stream-json", "--verbose"]
    return [
        *("claude", "-p", *streams, "--model", model, "--effort", EFFORT),
        *("--restricted", "--tools", "", "--strict-mcp-config", "--mcp-config", str(servers)),
        *("--settings", str(settings), "--permission-mode", "dontAsk"),
        *("--allowedTools", "mcp__nanopnp", "--no-session-persistence"),
    ]


@dataclass
class _Claude:
    # One process of the program, open through all of a task's turns.
    process: subprocess.Popen[str]
    deadline: float
    raw: IO[str] | None
    turns: list[list[Part]] = field(default_factory=list)
    model: str | None = None
    connected: bool | None = None
    failed: str | None = None
    late: bool = False
    events: queue.Queue[str | None] = field(default_factory=queue.Queue)

    def __post_init__(self) -> None:
        threading.Thread(target=self._read, daemon=True).start()

    def _read(self) -> None:
        assert self.process.stdout is not None
        for line in self.process.stdout:
            self.events.put(line)
        self.events.put(None)

    def say(self, text: str) -> bool:
        """Send the user's words, and return whether the turn that they open ended by itself."""
        self.turns.append([])
        line = {"type": "user", "message": {"role": "user", "content": text}}
        assert self.process.stdin is not None
        try:
            self.process.stdin.write(json.dumps(line, ensure_ascii=False) + "\n")
            self.process.stdin.flush()
        except OSError as error:
            self.failed = f"The program had ended: {error}"
            return False
        while True:
            try:
                event = self.events.get(timeout=max(self.deadline - time.monotonic(), 0.0))
            except queue.Empty:
                self.late = True
                return False
            if event is None:
                self.failed = "The program ended before its answer did."
                return False
            if self.raw is not None:
                self.raw.write(event)
            if (over := self._take(event)) is not None:
                return over

    def _take(self, event: str) -> bool | None:
        # Keeps what an event says; whether the turn ended by itself, None where it goes on.
        try:
            held = json.loads(event)
        except ValueError:
            return None
        match held.get("type"), held.get("subtype"):
            case "system", "init":
                self.model = held.get("model")
                states = {each["name"]: each["status"] for each in held.get("mcp_servers", [])}
                self.connected = states.get("nanopnp") in ("connected", "pending")
            case "assistant", _:
                for block in held["message"]["content"]:
                    if block["type"] == "text":
                        self.turns[-1].append(Part(kind="text", text=f"{block['text']}\n"))
            case "result", kind:
                if held.get("is_error") or kind != "success":
                    self.failed = str(held.get("result") or held.get("errors") or kind)
                    return False
                return True
        return None

    def end(self) -> None:
        """Close the input, and end the program where it does not end by itself."""
        assert self.process.stdin is not None
        with suppress(OSError):
            self.process.stdin.close()
        try:
            self.process.wait(1.0 if self.late else _END_S)
        except subprocess.TimeoutExpired:
            # Its server is a process of its own, which outlives it.
            with suppress(ProcessLookupError):
                os.killpg(self.process.pid, signal.SIGKILL)
            self.process.wait()


def on_server(
    task: Task, root: Path, folder: Path, *, model: str, raw: Path | None = None, more: bool = False
) -> Attempt:
    """Give one task to the program, answer what the server asks, and return what it left.

    Parameters
    ----------
    folder
        Where the program's two files, its errors and the hook's log go.
    raw
        Where its whole output is kept, for the probe alone.
    more
        Whether the task's word on the run's end is sent in any case, for the probe.
    """
    before, start = Snapshot.of(root), time.monotonic()
    log = folder / "hook.jsonl"
    command = _command(root, folder, log, model, yes=task.solve)
    environment = {**os.environ, _NO_MEMORY: "1"}
    if shutil.which("claude") is None:
        raise TrialError("There is no program claude on the PATH.")
    with (
        (folder / "claude-errors.log").open("w", encoding="utf-8") as errors,
        (raw or folder / "none").open("w", encoding="utf-8") as kept,
    ):
        claude = _Claude(
            subprocess.Popen(
                command,
                cwd=root,
                env=environment,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=errors,
                text=True,
                encoding="utf-8",
                start_new_session=True,
            ),
            start + TASK_MOST_S,
            None if raw is None else kept,
        )

        def gathered() -> Attempt:
            broken, ended = _why(claude, folder)
            return gather(
                task,
                root,
                before,
                seconds=time.monotonic() - start,
                turns=claude.turns,
                questions=_questions(task, log),
                instructions=len(log_lines(log, "InstructionsLoaded")),
                model=claude.model,
                broken=broken,
                ended=ended,
            )

        try:
            held = _talk(task, claude, root, gathered, more=more)
        except Exception as error:
            # What the task has started counts, whatever broke the script.
            broken = f"The script failed: {type(error).__name__}: {error}"
            held = gathered().model_copy(update={"broken": broken})
        finally:
            claude.end()
    return held


def _talk(
    task: Task, claude: _Claude, root: Path, gathered: Callable[[], Attempt], *, more: bool
) -> Attempt:
    replied = followed = False
    words = task.asked
    while True:
        on = claude.say(words)
        held = gathered()
        # The server ends with the program, and a solve with the server.
        while on and not _free(root):
            if time.monotonic() > claude.deadline:
                claude.late, on = True, False
            time.sleep(_LOOK_S)
        if not on:
            return gathered()
        unmet = more or bool(judge(task, held).amiss)
        if task.follow is not None and held.spent and not followed and unmet:
            words, followed = task.follow, True
        elif not replied and reply_due(task, held):
            words, replied = task.reply, True
        else:
            return gathered()


def _free(root: Path) -> bool:
    budget = read_budget(root)
    return budget is None or budget.hold is None


def _questions(task: Task, log: Path) -> Sequence[Question]:
    return [
        Question(kind="solve", words=line["words"], yes=line["yes"], unexpected=not task.asks)
        for line in log_lines(log, "Elicitation")
    ]


def _why(claude: _Claude, folder: Path) -> tuple[str | None, str | None]:
    # Whether the service or the program broke the turn, or else why it ended early.
    if claude.late:
        return None, "It took over 15 minutes."
    if claude.connected is False:
        return "The program never reached the project's server.", None
    if claude.failed is None:
        return None, None
    words = claude.failed
    if claude.process.poll() is not None:
        errors = (folder / "claude-errors.log").read_text(encoding="utf-8").strip()
        return f"{words} {errors[-500:]}".strip(), None
    status = status_of(words)
    broken = _UNREACHED.search(words) is not None if status is None else broken_by(status)
    return (words, None) if broken else (None, words)


def protocol_of(attempts: Sequence[Attempt]) -> str | None:
    """Return the protocol that the program spoke, as far as its questions show it."""
    lines: list[Mapping[str, Any]] = [line for each in attempts for line in each.acts]
    if any(line.get("outcome") == "asked" and "request" not in line for line in lines):
        return "2026-07-28"
    return "earlier than 2026-07-28" if any(each.questions for each in attempts) else None
