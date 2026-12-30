"""The server: its tools against the actions, one call at a time, and its refusals (VER-141)."""

from __future__ import annotations

import json
import signal
import subprocess
import sys
import threading
from collections.abc import Awaitable, Callable
from pathlib import Path
from typing import Any, Literal

import anyio
import pytest
from mcp import Client
from mcp.extensions.skills.client import SkillsClientExtension
from mcp_types import CallToolResult, Implementation, TextContent, Tool

from nanopnp import Project
from nanopnp.agent import server
from nanopnp.agent.actions import ACTIONS, Outcome, perform
from nanopnp.agent.actions.coverage import NOT_OFFERED
from nanopnp.agent.record import read
from nanopnp.agent.server import INSTRUCTIONS, build
from nanopnp.agent.skill import skill_folder
from nanopnp.cli import main
from nanopnp.core.errors import EXIT_CANCELLED
from tests.gui.gui_server import run_apart
from tests.tier1.api.test_project_preflight import BIAS, TUBE, Tube, tube

__all__ = ["tube"]

PROGRAM = Implementation(name="a program", version="2.1")
SERVED_WAIT_S = 60.0


@pytest.fixture
def root(tmp_path: Path) -> Path:
    return Project.create(tmp_path / "project").root


def _connected[T](
    root: Path,
    ask: Callable[[Client], Awaitable[T]],
    mode: Literal["auto", "legacy"] = "auto",
) -> T:
    async def talk() -> T:
        async with Client(
            build(root),
            client_info=PROGRAM,
            mode=mode,
            extensions=[SkillsClientExtension()],
        ) as client:
            return await ask(client)

    return run_apart(talk)


def _words(result: CallToolResult) -> str:
    (block,) = result.content
    assert isinstance(block, TextContent)
    return block.text


def test_ver141_a_the_tools_are_the_actions_and_none_that_changes_is_announced_as_harmless(
    root: Path,
) -> None:
    async def ask(client: Client) -> tuple[list[Tool], str | None]:
        return (await client.list_tools()).tools, client.instructions

    tools, instructions = _connected(root, ask)
    assert instructions == INSTRUCTIONS
    assert [tool.name for tool in tools] == list(ACTIONS)
    for tool in tools:
        action = ACTIONS[tool.name]
        assert tool.description == action.summary, tool.name
        assert tool.input_schema == action.arguments.model_json_schema(), tool.name
        hints = tool.annotations
        assert hints is not None, tool.name
        assert hints.read_only_hint is (action.kind == "read"), tool.name
        # None would leave it to the program, whose reading of a missing hint is not ours.
        assert hints.destructive_hint is (None if action.kind == "read" else True), tool.name
        assert hints.open_world_hint is False, tool.name
    solving = {call for call, reason in NOT_OFFERED.items() if reason == "solves"}
    assert solving
    assert not solving & {call for action in ACTIONS.values() for call in action.calls}


@pytest.mark.parametrize("mode", ["auto", "legacy"])
def test_ver141_a_an_answer_is_an_object_and_a_refusal_an_error_under_either_protocol(
    root: Path, mode: Literal["auto", "legacy"]
) -> None:
    model = {"kind": "physics", "name": "fresh"}
    calls: tuple[tuple[str, dict[str, Any]], ...] = (
        ("list_project", {}),
        ("new_model", model),
        ("new_model", model),
        ("read_item", {"items": "physics/fresh"}),
        ("solve_everything", {}),
        ("delete_model", model),
    )

    async def ask(client: Client) -> list[CallToolResult]:
        return [await client.call_tool(name, arguments) for name, arguments in calls]

    results = _connected(root, ask, mode)
    lines = read(root)
    assert [line["action"] for line in lines] == [name for name, _ in calls]
    assert {line["actor"] for line in lines} == {"a program 2.1"}
    assert [result.is_error for result in results] == [False, False, True, True, True, False]
    for result, line in zip(results, lines, strict=True):
        if result.is_error:
            assert _words(result) == line["message"]
            assert result.structured_content is None
        else:
            assert isinstance(result.structured_content, dict)
            assert json.loads(_words(result)) == result.structured_content


def test_ver141_a_a_number_that_is_not_finite_is_still_json(
    root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    answer = Outcome("done", {"share": float("nan"), "count": 2})
    monkeypatch.setattr(server, "perform", lambda *_, **__: answer)
    result = _connected(root, lambda client: client.call_tool("list_project", {}))
    assert result.structured_content == {"share": "nan", "count": 2}
    assert json.loads(_words(result)) == result.structured_content


def test_ver141_a_a_name_that_is_not_utf_8_ends_no_server(
    root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # What Python reads for a file name's byte E9, and the two halves that YAML gives for a letter.
    said = "caf\udce9 \ud83d\ude00"
    answers = [
        Outcome("done", {"file": said, "share": 0.1 + 0.2}),
        Outcome("refused", message=said),
    ]
    monkeypatch.setattr(server, "perform", lambda *_, **__: answers.pop(0))

    async def ask(client: Client) -> list[CallToolResult]:
        return [await client.call_tool("list_project", {}) for _ in range(2)]

    done, refused = _connected(root, ask)
    for result in (done, refused):
        # As the library writes it to the pipe.
        assert result.model_dump_json()
    assert done.structured_content == {"file": "caf\ufffd \U0001f600", "share": 0.1 + 0.2}
    assert json.loads(_words(done)) == done.structured_content
    assert _words(refused) == "caf\ufffd \U0001f600"


def test_ver141_a_of_two_calls_at_once_the_second_finds_what_the_first_left(
    tube: Tube, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = tube.project.root
    tube.project.studies.set_value(TUBE, BIAS, 0.01)
    together = threading.Barrier(2)
    overlapped = []

    def watched(*given: Any, **named: Any) -> Outcome:  # noqa: ANN401 - whatever perform takes
        # Two calls that the server let run at once would meet here.
        try:
            together.wait(1.0)
            overlapped.append(given)
        except threading.BrokenBarrierError:
            together.reset()
        return perform(*given, **named)

    monkeypatch.setattr(server, "perform", watched)

    async def ask(client: Client) -> None:
        async def change(value: float) -> None:
            arguments = {"item": f"study/{TUBE}", "path": BIAS, "value": value}
            assert not (await client.call_tool("set_value", arguments)).is_error

        async with anyio.create_task_group() as group:
            group.start_soon(change, 0.02)
            group.start_soon(change, 0.03)

    _connected(root, ask)
    assert overlapped == []
    first, second = read(root)
    assert {first["arguments"]["value"], second["arguments"]["value"]} == {0.02, 0.03}
    assert first["before"] == {BIAS: 0.01}
    assert second["before"] == {BIAS: first["arguments"]["value"]}


@pytest.mark.parametrize("linked", [False, True])
def test_ver141_d_the_server_lists_the_skill_and_returns_its_file_byte_for_byte(
    root: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, linked: bool
) -> None:
    shipped = skill_folder()
    if linked:
        # As an installer that links each file to its cache leaves the package.
        folder = tmp_path / shipped.name
        folder.mkdir()
        try:
            (folder / "SKILL.md").symlink_to(shipped / "SKILL.md")
        except OSError:
            pytest.skip("this account may make no link")
        monkeypatch.setattr(server, "skill_folder", lambda: folder)

    async def ask(client: Client) -> tuple[list[object], bytes]:
        skills = client.extension(SkillsClientExtension)
        (skill,) = (await skills.list_skills()).skills
        return [skill.name, skill.description], (await skills.read_file(skill)).content

    named, content = _connected(root, ask)
    assert content == (shipped / "SKILL.md").read_bytes()
    assert named[0] == "nanopnp"
    assert named[1]


def test_ver141_d_a_release_that_takes_no_skill_still_serves_the_actions(
    root: Path, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    monkeypatch.setitem(sys.modules, "mcp.extensions.skills.catalog", None)
    result = _connected(root, lambda client: client.call_tool("list_project", {}))
    assert not result.is_error
    assert "without the skill" in caplog.text


# The second stands for a release of the library that lacks what the server imports.
@pytest.mark.parametrize("absent", ["mcp", "nanopnp.agent.server"])
def test_ver141_c_without_the_extra_the_command_names_it_and_the_actions_need_none_of_it(
    root: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], absent: str
) -> None:
    monkeypatch.setitem(sys.modules, absent, None)
    assert main(["agent", "serve", str(root)]) != 0
    assert "the 'mcp' extra" in capsys.readouterr().err
    code = "import sys, nanopnp.agent.actions, nanopnp.cli.agent; print('mcp' in sys.modules)"
    ran = subprocess.run(
        [sys.executable, "-P", "-c", code], capture_output=True, text=True, check=True, timeout=120
    )
    assert ran.stdout.strip() == "False"


def test_ver141_c_a_folder_that_is_no_project_is_refused_before_anything_is_served(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main(["agent", "serve", str(tmp_path)]) != 0
    assert "It is not a project" in capsys.readouterr().err
    assert list(tmp_path.iterdir()) == []


@pytest.mark.skipif(sys.platform == "win32", reason="a process there is sent no interrupt alone")
@pytest.mark.parametrize("ending", ["SIGINT", "SIGHUP"])
def test_an_interrupt_ends_the_server_while_its_input_is_open(root: Path, ending: str) -> None:
    code = "import sys; from nanopnp.cli import main; sys.exit(main(sys.argv[1:]))"
    with subprocess.Popen(
        [sys.executable, "-P", "-c", code, "agent", "serve", "-v", str(root)],
        stdin=subprocess.PIPE,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        text=True,
    ) as process:
        try:
            assert process.stderr is not None
            assert any("Serving the project" in line for line in process.stderr)
            process.send_signal(getattr(signal, ending))
            assert process.wait(SERVED_WAIT_S) == EXIT_CANCELLED
        finally:
            process.kill()
