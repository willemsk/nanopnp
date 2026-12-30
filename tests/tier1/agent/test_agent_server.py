"""The server: its tools against the actions, one call at a time, and its refusals (VER-141)."""

from __future__ import annotations

import json
import os
import shlex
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
from mcp.client.session import ClientRequestContext, ElicitationFnT
from mcp.extensions.skills.client import SkillsClientExtension
from mcp.shared.exceptions import MCPError
from mcp_types import (
    INTERNAL_ERROR,
    CallToolResult,
    ElicitRequestFormParams,
    ElicitRequestParams,
    ElicitResult,
    ErrorData,
    Implementation,
    InputRequiredResult,
    TextContent,
    Tool,
)

from nanopnp import Project
from nanopnp.agent import actions, asking, server
from nanopnp.agent.actions import ACTIONS, Outcome, perform
from nanopnp.agent.proposal import Proposal
from nanopnp.agent.record import read
from nanopnp.agent.requests import read_requests
from nanopnp.agent.server import INSTRUCTIONS, build
from nanopnp.agent.skill import skill_folder
from nanopnp.agent.solves import ServerSolves, Solves
from nanopnp.cli import main
from nanopnp.core.errors import EXIT_CANCELLED
from tests.gui.gui_server import run_apart
from tests.tier1.agent.test_agent_budget import config
from tests.tier1.agent.test_agent_solving import (
    EVERY_S,
    _budget,
    _budgeted,
    _ended,
    _in_its_stage,
    _state,
    started,
)
from tests.tier1.api.test_api_study_run import _held_in_its_solve, _swept, planted
from tests.tier1.api.test_project_preflight import BIAS, TUBE, Tube, tube

__all__ = ["config", "planted", "started", "tube"]

type Mode = Literal["auto", "legacy"]

MODES: tuple[Mode, ...] = ("auto", "legacy")
"""The protocol of 28 July 2026, and the one before it."""

PROGRAM = Implementation(name="a program", version="2.1")
SERVED_WAIT_S = 60.0


@pytest.fixture
def root(tmp_path: Path) -> Path:
    return Project.create(tmp_path / "project").root


def _connected[T](
    root: Path,
    ask: Callable[[Client], Awaitable[T]],
    mode: Mode = "auto",
    *,
    answer: ElicitationFnT | None = None,
    solves: Solves | None = None,
) -> T:
    async def talk() -> T:
        async with Client(
            build(root, solves),
            client_info=PROGRAM,
            mode=mode,
            extensions=[SkillsClientExtension()],
            elicitation_callback=answer,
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


def _says(action: Literal["accept", "decline", "cancel"]) -> ElicitationFnT:
    async def answer(context: ClientRequestContext, params: ElicitRequestParams) -> ElicitResult:
        return ElicitResult(action=action, content={} if action == "accept" else None)

    return answer


async def _refuses_to_ask(context: ClientRequestContext, params: ElicitRequestParams) -> ErrorData:
    return ErrorData(code=INTERNAL_ERROR, message="no window is open")


@pytest.mark.parametrize("mode", MODES)
def test_ver143_a_an_accepted_question_starts_one_solve_and_the_question_names_it(
    tube: Tube, planted: Callable[..., None], started: list[str], mode: Mode
) -> None:
    planted(_held_in_its_solve)
    root, solves = _budgeted(tube), ServerSolves(every_s=EVERY_S)
    shown: list[str] = []

    async def answer(context: ClientRequestContext, params: ElicitRequestParams) -> ElicitResult:
        assert isinstance(params, ElicitRequestFormParams)
        assert params.requested_schema == {"type": "object", "properties": {}}
        assert started == [], "a solve started while the question was open"
        shown.append(params.message)
        return ElicitResult(action="accept", content={})

    async def ask(client: Client) -> CallToolResult:
        result = await client.call_tool("run_study", {"study": TUBE})
        # Another call is answered while the solve runs, and the solve is ended by its cancel.
        read_by = await client.call_tool("read_solves", {})
        assert isinstance(read_by.structured_content, dict)
        [running] = read_by.structured_content["solves"]
        assert running["state"] == "running"
        assert not (await client.call_tool("cancel_solve", {"solve": running["solve"]})).is_error
        return result

    result = _connected(root, ask, mode, answer=answer, solves=solves)
    assert result.structured_content == {"state": "running", "solve": _state(solves).id}
    assert _ended(solves).state == "cancelled"
    assert len(started) == 1
    [question] = shown
    for words in (TUBE, "It builds", "no estimate", "1 solve", "10 h and 20 solves left"):
        assert words in question, words
    outcomes = [(line["action"], line["outcome"]) for line in read(root)]
    asked = [("run_study", "asked")] if mode == "auto" else []
    rest = [("run_study", "done"), ("read_solves", "done"), ("cancel_solve", "done")]
    assert outcomes == [*asked, *rest]


@pytest.mark.parametrize("mode", MODES)
@pytest.mark.parametrize(
    ("answer", "said"),
    [
        (_says("decline"), "declined"),
        (_says("cancel"), "closed the question"),
        (_refuses_to_ask, "did not show"),
        (None, "did not show"),
    ],
    ids=["declined", "closed", "an-error", "no-forms"],
)
def test_ver143_a_no_other_answer_starts_a_solve_and_the_command_is_given_where_none_came(
    tube: Tube,
    started: list[str],
    monkeypatch: pytest.MonkeyPatch,
    mode: Mode,
    answer: ElicitationFnT | None,
    said: str,
) -> None:
    monkeypatch.setattr(asking, "SHOWN_WAIT_S", 0.05)
    root = _budgeted(tube)

    async def ask(client: Client) -> CallToolResult | None:
        try:
            return await client.call_tool("run_study", {"study": TUBE})
        except MCPError:
            return None  # the client's own end of a call whose question it could not show

    result = _connected(root, ask, mode, answer=answer)
    assert started == []
    assert _budget(root).spent_solves == 0
    line = read(root)[-1]
    if result is None:
        assert (mode, answer) == ("auto", _refuses_to_ask)
        assert line["outcome"] == "asked"
        return
    # A question that the program did not show waits in the project, and any other end leaves none.
    waits = said == "did not show"
    assert result.is_error is not waits
    assert line["outcome"] == ("asked" if waits else "refused")
    assert [held.id for held in read_requests(root)] == ([line["request"]] if waits else [])
    assert said in _words(result)
    command = f"nanopnp project run {shlex.quote(str(root))} {TUBE} --time-limit 36000s"
    assert (command in _words(result)) == (said != "declined") or sys.platform == "win32"


@pytest.mark.parametrize("mode", MODES)
def test_ver143_a_a_question_that_nobody_answers_in_time_starts_nothing(
    tube: Tube, started: list[str], monkeypatch: pytest.MonkeyPatch, mode: Mode
) -> None:
    monkeypatch.setattr(asking, "ASK_WAIT_S", 0.05 if mode == "legacy" else 0.0)

    async def answer(context: ClientRequestContext, params: ElicitRequestParams) -> ElicitResult:
        if mode == "legacy":
            await anyio.sleep_forever()  # until the server withdraws the question
        return ElicitResult(action="accept", content={})

    result = _connected(
        _budgeted(tube),
        lambda client: client.call_tool("run_study", {"study": TUBE}),
        mode,
        answer=answer,
    )
    assert result.is_error
    assert "Nobody answered" in _words(result)
    assert "nanopnp project run" in _words(result)
    assert started == []


@pytest.mark.parametrize("mode", MODES)
def test_ver143_b_a_yes_that_the_assistant_gives_starts_nothing(
    tube: Tube, started: list[str], mode: Mode
) -> None:
    root = _budgeted(tube)
    given = {"study": TUBE, "confirmed": True}
    result = _connected(
        root, lambda client: client.call_tool("run_study", given), mode, answer=_says("accept")
    )
    assert result.is_error
    assert "confirmed" in _words(result)
    assert started == []


def test_ver143_b_only_the_answer_to_an_open_question_starts_its_solve_and_only_once(
    tube: Tube,
    planted: Callable[..., None],
    started: list[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    planted(_held_in_its_solve)
    monkeypatch.setattr(asking, "SHOWN_WAIT_S", 0.05)
    tube.project.studies.clone(TUBE, "other")
    root, solves = _budgeted(tube), ServerSolves(every_s=EVERY_S)
    yes = {"yes": ElicitResult(action="accept", content={})}

    async def ask(client: Client) -> None:
        async def call(study: str, mark: str | None, **more: Any) -> CallToolResult:  # noqa: ANN401
            result = await client.session.call_tool(
                "run_study",
                {"study": study},
                request_state=mark,
                allow_input_required=True,
                **more,
            )
            assert isinstance(result, CallToolResult)
            return result

        async def question(study: str) -> str:
            result = await client.session.call_tool(
                "run_study", {"study": study}, allow_input_required=True
            )
            assert isinstance(result, InputRequiredResult)
            assert result.request_state is not None
            return result.request_state

        for mark in ("made-up", None):
            assert (await call(TUBE, mark, input_responses=yes)).is_error
        # An answer to a question about another study, which also uses the question up.
        mark = await question(TUBE)
        assert (await call("other", mark, input_responses=yes)).is_error
        assert (await call(TUBE, mark, input_responses=yes)).is_error
        # A mark that comes back with no answer: nobody saw the question, so the request waits.
        unshown = await call(TUBE, await question(TUBE))
        assert "did not show" in _words(unshown)
        [held] = read_requests(root)
        assert (read(root)[-1]["outcome"], read(root)[-1]["request"]) == ("asked", held.id)
        assert started == []
        mark = await question(TUBE)
        assert not (await call(TUBE, mark, input_responses=yes)).is_error
        _in_its_stage(solves)
        again = await call(TUBE, mark, input_responses=yes)
        assert again.is_error
        assert "no question that is open" in _words(again)
        solves.cancel(_state(solves).id)

    _connected(root, ask, answer=_says("accept"), solves=solves)
    assert _ended(solves).state == "cancelled"
    assert len(started) == 1
    assert _budget(root).spent_solves == 1


@pytest.mark.parametrize("mode", MODES)
@pytest.mark.parametrize("what", ["study", "sweep", "mesh-check"])
def test_ver143_c_a_study_changed_while_its_question_is_open_is_not_solved(
    tube: Tube, mode: Mode, what: str
) -> None:
    _swept(tube.project)
    root, solves = _budgeted(tube), ServerSolves(every_s=EVERY_S)

    async def answer(context: ClientRequestContext, params: ElicitRequestParams) -> ElicitResult:
        tube.project.studies.set_value(TUBE, BIAS, 0.07)
        return ElicitResult(action="accept", content={})

    given = {"study": TUBE, "what": what}
    _connected(
        root,
        lambda client: client.call_tool("run_study", given),
        mode,
        answer=answer,
        solves=solves,
    )
    end = _ended(solves)
    assert end.state == "failed"
    assert "has changed" in (end.message or "")
    assert end.stage is None
    assert not list(root.glob("runs/*/*"))


@pytest.mark.parametrize("mode", MODES)
def test_ver143_d_another_call_is_answered_while_a_question_is_open(tube: Tube, mode: Mode) -> None:
    # A question within the lock on the calls would hold every other for as long as it is open.
    root = _budgeted(tube)
    inner: list[CallToolResult] = []

    async def ask(client: Client) -> CallToolResult:
        async def answer(
            context: ClientRequestContext, params: ElicitRequestParams
        ) -> ElicitResult:
            with anyio.fail_after(SERVED_WAIT_S):
                inner.append(await client.call_tool("list_project", {}))
            return ElicitResult(action="decline")

        answers.append(answer)
        return await client.call_tool("run_study", {"study": TUBE})

    answers: list[ElicitationFnT] = []

    async def relay(
        context: ClientRequestContext, params: ElicitRequestParams
    ) -> ElicitResult | ErrorData:
        return await answers[0](context, params)

    result = _connected(root, ask, mode, answer=relay)
    assert "declined" in _words(result)
    assert [each.is_error for each in inner] == [False]
    names = [(line["action"], line["outcome"]) for line in read(root)]
    assert names[-2:] == [("list_project", "done"), ("run_study", "refused")]


def test_ver143_d_a_question_whose_line_cannot_be_written_is_not_shown(
    tube: Tube, started: list[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    # The program shows it after the call has ended, when the record can no longer hold the call.
    def full(_: Path, descriptor: int, __: object) -> None:
        os.close(descriptor)
        raise OSError("no space is left")

    monkeypatch.setattr(actions, "append", full)
    shown: list[str] = []

    async def answer(context: ClientRequestContext, params: ElicitRequestParams) -> ElicitResult:
        shown.append(params.message)
        return ElicitResult(action="accept", content={})

    result = _connected(
        _budgeted(tube),
        lambda client: client.call_tool("run_study", {"study": TUBE}),
        answer=answer,
    )
    assert result.is_error
    assert "no space is left" in _words(result)
    assert (shown, started) == ([], [])


@pytest.mark.parametrize("mode", MODES)
def test_ver141_a_a_question_that_names_a_folder_that_is_not_utf_8_is_sent(
    tube: Tube, monkeypatch: pytest.MonkeyPatch, mode: Mode
) -> None:
    # The library ends the server on a lone surrogate, and a solve that runs with it.
    said = Proposal.words
    monkeypatch.setattr(Proposal, "words", lambda *given: f"{said(*given)} caf\udce9")
    shown: list[str] = []

    async def answer(context: ClientRequestContext, params: ElicitRequestParams) -> ElicitResult:
        # As the library writes it to the pipe.
        assert params.model_dump_json()
        shown.append(params.message)
        return ElicitResult(action="decline")

    result = _connected(
        _budgeted(tube),
        lambda client: client.call_tool("run_study", {"study": TUBE}),
        mode,
        answer=answer,
    )
    assert "declined" in _words(result)
    assert [words.endswith("caf\ufffd") for words in shown] == [True]


def _broken_off(root: Path) -> None:
    [line] = read(root)
    assert (line["action"], line["outcome"]) == ("run_study", "failed")
    assert line["message"] == "The question was broken off, and nothing was started."
    assert _budget(root).spent_solves == 0


@pytest.mark.parametrize("by", ["the-call-withdrawn", "the-input-closed"])
def test_ver143_d_a_question_that_the_program_breaks_off_leaves_its_line_and_starts_nothing(
    tube: Tube, started: list[str], by: str
) -> None:
    root = _budgeted(tube)

    async def ask(client: Client) -> None:
        async with anyio.create_task_group() as calls:

            async def answer(
                context: ClientRequestContext, params: ElicitRequestParams
            ) -> ElicitResult:
                calls.cancel_scope.cancel()
                with anyio.CancelScope(shield=by == "the-call-withdrawn"):
                    # The answer comes after the call was withdrawn.
                    while not read(root):
                        await anyio.sleep(0.01)
                return ElicitResult(action="accept", content={})

            answers.append(answer)
            calls.start_soon(client.call_tool, "run_study", {"study": TUBE})
        if by == "the-call-withdrawn":
            with anyio.fail_after(SERVED_WAIT_S):
                while not read(root):
                    await anyio.sleep(0.01)

    answers: list[ElicitationFnT] = []

    async def relay(
        context: ClientRequestContext, params: ElicitRequestParams
    ) -> ElicitResult | ErrorData:
        return await answers[0](context, params)

    _connected(root, ask, "legacy", answer=relay)
    _broken_off(root)
    assert started == []


@pytest.mark.skipif(sys.platform == "win32", reason="a process there is sent no signal alone")
def test_ver143_d_a_signal_while_a_question_is_open_leaves_its_line_and_starts_nothing(
    tube: Tube, config: Path
) -> None:
    root = _budgeted(tube)
    code = "import sys; from nanopnp.cli import main; sys.exit(main(sys.argv[1:]))"
    asked: tuple[dict[str, Any], ...] = (
        {
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2025-06-18",
                "capabilities": {"elicitation": {}},
                "clientInfo": {"name": "a program", "version": "2.1"},
            },
        },
        {"method": "notifications/initialized"},
        {
            "id": 2,
            "method": "tools/call",
            "params": {"name": "run_study", "arguments": {"study": TUBE}},
        },
    )
    with subprocess.Popen(
        [sys.executable, "-P", "-c", code, "agent", "serve", str(root)],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
        env={**os.environ, "NANOPNP_CONFIG": str(config)},
    ) as process:
        try:
            assert process.stdin is not None and process.stdout is not None
            for message in asked:
                process.stdin.write(json.dumps({"jsonrpc": "2.0", **message}) + "\n")
                process.stdin.flush()
            sent = (json.loads(line) for line in process.stdout)
            assert any(message.get("method") == "elicitation/create" for message in sent)
            assert read(root) == ()
            process.send_signal(signal.SIGTERM)
            assert process.wait(SERVED_WAIT_S) == EXIT_CANCELLED
        finally:
            process.kill()
    _broken_off(root)
    assert not list(root.glob("runs/*/*"))
