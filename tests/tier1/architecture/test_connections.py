"""With nothing enabled, no process of nanopnp's reaches another host (VER-137, CON-15)."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import anyio
import pytest
from mcp import Client, StdioServerParameters
from mcp.client.session import ClientRequestContext
from mcp_types import (
    CallToolResult,
    ElicitRequestParams,
    ElicitResult,
    Implementation,
    TextContent,
)

from nanopnp import Project
from nanopnp.agent.actions import perform
from nanopnp.agent.budget import set_budget
from nanopnp.agent.record import read
from nanopnp_dev.connections import REFUSED, guarded
from tests.gui.gui_server import (
    MODULE,
    SETTLED_WAIT_S,
    _ended,
    _launched,
    _stop,
    ended,
    fetched,
    log_end,
    post,
    require_front_end,
    run_apart,
    served_at,
    until,
)
from tests.tier1.api.test_project_preflight import BIAS, TUBE, Tube, tube

__all__ = ["tube"]

COMMAND_WAIT_S = 150.0
COMMAND = ["-P", "-c", "import sys; from nanopnp.cli import main; sys.exit(main(sys.argv[1:]))"]
SOLVER = "nanopnp-solve-"

LIBRARY = f"""
import sys

from nanopnp import Project

if __name__ == "__main__":
    outcome = Project.open(sys.argv[1]).studies.run("{TUBE}")
    print(outcome.state, outcome.refusal)
"""

# A documentation address of RFC 5737 and a name of RFC 2606, which no network answers.
ADDRESS, NAME = "192.0.2.1", "example.invalid"
PLANTED = {
    "connect": (ADDRESS, f'socket.socket().connect(("{ADDRESS}", 9))'),
    "sendto": (ADDRESS, f'socket.socket(type=socket.SOCK_DGRAM).sendto(b"x", ("{ADDRESS}", 9))'),
    "getaddrinfo": (NAME, f'socket.getaddrinfo("{NAME}", 443)'),
    "gethostbyname": (NAME, f'socket.gethostbyname("{NAME}")'),
    "gethostbyaddr": (ADDRESS, f'socket.gethostbyaddr("{ADDRESS}")'),
    "getnameinfo": (ADDRESS, f'socket.getnameinfo(("{ADDRESS}", 9), 0)'),
}


@dataclass(frozen=True)
class Log:
    outside: list[str]
    watching: dict[str, str]  # each watched process and its parent
    named: dict[str, str]


class Guard:
    # The watch's environment, and what its log holds.
    def __init__(self, folder: Path) -> None:
        folder.mkdir()
        self._log = folder / "connections.log"
        self.environment = {**os.environ, **guarded(folder, self._log)}

    def run(self, *arguments: str) -> tuple[int, str]:
        with subprocess.Popen(
            [sys.executable, *arguments],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            env=self.environment,
        ) as process:
            try:
                output, _ = process.communicate(timeout=COMMAND_WAIT_S)
            finally:
                process.kill()
        assert process.returncode == 0, output
        return process.pid, output

    def read(self) -> Log:
        lines = [line.split(" ", 2) for line in self._log.read_text(encoding="utf-8").splitlines()]
        return Log(
            outside=[" ".join(line) for line in lines if line[0] == "outside"],
            watching={line[1]: line[2] for line in lines if line[0] == "watching"},
            named={
                line[1]: line[2]
                for line in lines
                if line[0] == "named" and line[2].startswith(SOLVER)
            },
        )


@pytest.fixture
def guard(tmp_path: Path) -> Guard:
    return Guard(tmp_path / "guard")


# On Windows, python.exe of a virtual environment is a launcher that runs the interpreter as its
# child, so the watched process is not the one that was started but the one whose parent it is.
def _interpreter(log: Log, started: int) -> str:
    if str(started) in log.watching or sys.platform != "win32":
        return str(started)
    behind = [process for process, parent in log.watching.items() if parent == str(started)]
    assert len(behind) == 1, f"no single watched interpreter behind {started}: {log.watching}"
    return behind[0]


def _in_silence(guard: Guard, started: int) -> Log:
    log = guard.read()
    assert log.outside == []
    assert _interpreter(log, started) in log.watching
    return log


def _solved_in_silence(guard: Guard, started: int) -> None:
    log = _in_silence(guard, started)
    assert log.named, "no process that solves was watched"
    assert log.named.keys() <= log.watching.keys()


@pytest.mark.ci
def test_ver137_a_a_study_run_through_the_library_reaches_no_other_host(
    tube: Tube, guard: Guard, tmp_path: Path
) -> None:
    script = tmp_path / "study.py"
    script.write_text(LIBRARY, encoding="utf-8")
    started, output = guard.run(str(script), str(tube.project.root))
    assert output.splitlines()[-1] == "finished None", output
    _solved_in_silence(guard, started)


@pytest.mark.ci
def test_ver137_b_a_run_and_its_reading_from_the_command_reach_no_other_host(
    tube: Tube, guard: Guard, tmp_path: Path
) -> None:
    ran, _ = guard.run(*COMMAND, "project", "run", str(tube.project.root), TUBE)
    (run,) = tube.project.runs.of(TUBE)
    # A log of its own: the system may give this process the number of one of the run's.
    reading = Guard(tmp_path / "reading")
    read, _ = reading.run(*COMMAND, "inspect", str(run))
    _solved_in_silence(guard, ran)
    _in_silence(reading, read)


@pytest.mark.ci
def test_ver137_c_the_server_reaches_no_other_host_from_its_start_to_its_stop(
    tube: Tube, guard: Guard, tmp_path: Path
) -> None:
    require_front_end()
    config = tmp_path / "config"
    config.mkdir()
    root = str(tube.project.root)
    process, line = _launched(
        [sys.executable, *MODULE, "--no-browser", "--project", root],
        {
            **guard.environment,
            "NANOPNP_CONFIG": str(config),
            "NANOPNP_LIBRARY": str(config / "library"),
        },
    )
    try:
        served = served_at(line.split()[-1], config)
        # A service that the user named and did not switch on is asked nothing.
        given = {"address": f"https://{NAME}/v1", "format": "openai", "model": "large"}
        state = post(served, "assistant", "service", {"root": root, **given})
        assert (state["address"], state["on"]) == (f"https://{NAME}/v1/chat/completions", False)
        key = {"address": state["address"], "key": "sk-planted-0123456789abcdef"}
        post(served, "assistant", "key", {"root": root, **key})
        words = {"root": root, "text": "Which studies have no run?"}
        status, _, refusal = fetched(served, "POST", "/api/write/assistant/send", words)
        assert status == 422 and b"off for this project" in refusal
        run = {"root": root, "item": f"study/{TUBE}", "tool": "study:runs", "action": "run"}
        post(served, "study", "set", run)
        until(lambda: _ended(served), "the study's run ending", SETTLED_WAIT_S)
        assert len(tube.project.runs.of(TUBE)) == 1, log_end(served)
        _stop(process)
    finally:
        ended(process)
    _solved_in_silence(guard, process.pid)


@pytest.mark.ci
def test_ver137_e_ver141_b_the_agents_server_answers_over_its_pipes_and_reaches_no_other_host(
    tube: Tube, guard: Guard, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    config = str(tmp_path / "config")
    monkeypatch.setenv("NANOPNP_CONFIG", config)
    root = tube.project.root
    set_budget(root, time_limit_s=COMMAND_WAIT_S, solves=1)
    study = f"study/{TUBE}"
    tube.project.studies.clone(TUBE, "second")
    calls: tuple[tuple[str, dict[str, object], str | None], ...] = (
        ("read_item", {"item": study, "path": BIAS}, None),
        ("set_value", {"item": study, "path": BIAS, "value": 0.02}, None),
        ("set_value", {"item": study, "path": BIAS, "value": "steep"}, BIAS),
        ("solve_everything", {}, "There is no action"),
        ("delete_study", {"study": "second"}, None),
    )
    twin = shutil.copytree(root, tmp_path / "twin")
    server = StdioServerParameters(
        command=sys.executable,
        args=[*COMMAND, "agent", "serve", str(root)],
        env={**guard.environment, "NANOPNP_CONFIG": config},
    )

    async def accepts(context: ClientRequestContext, params: ElicitRequestParams) -> ElicitResult:
        return ElicitResult(action="accept", content={})

    async def solved(client: Client) -> dict[str, Any]:
        assert not (await client.call_tool("run_study", {"study": TUBE})).is_error
        while True:
            answer = (await client.call_tool("read_solves", {})).structured_content
            assert isinstance(answer, dict)
            [solve] = answer["solves"]
            if solve["state"] != "running":
                return dict(solve)
            await anyio.sleep(0.1)

    async def talk() -> tuple[list[CallToolResult], dict[str, Any]]:
        with anyio.fail_after(COMMAND_WAIT_S):
            program = Implementation(name="a program", version="2.1")
            async with Client(server, client_info=program, elicitation_callback=accepts) as client:
                answers = [await client.call_tool(name, given) for name, given, _ in calls]
                return answers, await solved(client)

    results, solve = run_apart(talk)
    lines = read(root)[: len(calls)]
    assert [line["action"] for line in lines] == [name for name, _, _ in calls]
    assert {line["actor"] for line in lines} == {"a program 2.1"}
    for result, line, (name, given, refusal) in zip(results, lines, calls, strict=True):
        alone = perform(twin, name, given, actor="a test")
        assert line["outcome"] == alone.status, name
        assert result.is_error is (refusal is not None), name
        if alone.payload is not None and "project" in alone.payload:
            alone.payload["project"] = str(root)
        assert result.structured_content == alone.payload, name
        if refusal is not None:
            (block,) = result.content
            assert isinstance(block, TextContent)
            assert refusal in block.text, name
            assert block.text == line["message"], name
    project = Project.open(root)
    assert project.value("study", TUBE, BIAS) == 0.02
    assert not project.path("study", "second").exists()
    assert solve["state"] == "finished", solve
    assert [run.relative_to(root).as_posix() for run in project.runs.of(TUBE)] == [solve["run"]]
    log = guard.read()
    assert log.outside == []
    assert log.named, "no process that solves was watched"
    # The client does not tell the server's number, but the server starts the process that solves.
    # Any other watched process may be a helper of multiprocessing's.
    servers = {log.watching[process] for process in log.named}
    assert servers <= log.watching.keys() - log.named.keys(), log


@pytest.mark.parametrize("event", PLANTED)
@pytest.mark.parametrize("place", ["process", "child"])
def test_ver137_d_a_planted_request_leaves_its_line_and_is_refused(
    guard: Guard, place: str, event: str
) -> None:
    # A watch that sees nothing passes every other test of this file.
    host, request = PLANTED[event]
    code = f"import socket\ntry:\n    {request}\nexcept OSError as error:\n    print(error)"
    if place == "child":
        code = f"import subprocess, sys\nsubprocess.run([sys.executable, '-P', '-c', {code!r}])"
    started, output = guard.run("-c", code)
    assert output.startswith(REFUSED), output
    log = guard.read()
    (outside,) = log.outside
    _, sender, *seen = outside.split()
    assert seen == [f"socket.{event}", host]
    assert sender in log.watching
    assert (sender == _interpreter(log, started)) is (place == "process")
