"""The requests that wait in the project for the user's answer, on the server's side (VER-145)."""

from __future__ import annotations

import itertools
import json
import threading
from collections.abc import Awaitable, Callable
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import anyio
import pytest
from mcp import Client
from mcp_types import CallToolResult

from nanopnp import Project
from nanopnp.agent import asking, requests
from nanopnp.agent.actions import Outcome, perform
from nanopnp.agent.budget import read_budget, set_budget, take
from nanopnp.agent.record import read
from nanopnp.agent.requests import (
    ANSWERS_KEPT,
    REQUESTS_FOLDER,
    Request,
    RequestError,
    answer_request,
    answered,
    leave_request,
    move_answer,
    read_answers,
    read_requests,
    settle_answers,
    show_request,
    shown_call,
)
from nanopnp.agent.solves import ServerSolves
from nanopnp.api.project import project_lock
from nanopnp.core.errors import InvalidValueError
from tests.tier1.agent.test_agent_budget import config
from tests.tier1.agent.test_agent_server import SERVED_WAIT_S, _connected
from tests.tier1.agent.test_agent_solving import _budgeted, started
from tests.tier1.api.test_project_preflight import TUBE, Tube, tube

__all__ = ["config", "started", "tube"]


@pytest.fixture
def root(tmp_path: Path) -> Path:
    return Project.create(tmp_path / "project").root


def _request(root: Path, study: str = "tube", actor: str = "a program 1.0") -> Request:
    return leave_request(root, actor=actor, study=study, what="study")


def test_ver145_e_an_answer_that_names_a_file_whose_name_is_not_utf8_is_still_written(
    root: Path,
) -> None:
    # The file has no form for a lone surrogate, and the assistant would read an old state for ever.
    said = "caf\udce9 does not read"
    for ended in (False, True):
        request = _request(root, actor="caf\udce9 1.0")
        answer_request(root, request.id, "queued", None if ended else said)
        if ended:
            move_answer(root, request.id, "failed", message=said)
        answer = answered(root, request.id)
        assert answer is not None
        assert (answer.actor, answer.message) == ("caf\ufffd 1.0", "caf\ufffd does not read")


def _files(root: Path) -> list[str]:
    return sorted(path.name for path in (root / REQUESTS_FOLDER).iterdir())


def _cancelled(root: Path, id_: str) -> Outcome:
    given = {"solve": id_}
    return perform(root, "cancel_solve", given, actor="a test", solves=ServerSolves())


def _asked(root: Path, meanwhile: Callable[[], Awaitable[None]] | None = None) -> dict[str, Any]:
    # A call of a program that shows no question, with what happens while its request waits.
    async def ask(client: Client) -> CallToolResult:
        async with anyio.create_task_group() as others:
            if meanwhile is not None:
                others.start_soon(meanwhile)
            return await client.call_tool("run_study", {"study": TUBE})

    result = _connected(root, ask)
    assert isinstance(result.structured_content, dict), result
    return result.structured_content


async def _newer_than(root: Path, call: str | None) -> Request:
    with anyio.fail_after(SERVED_WAIT_S):
        while True:
            for held in read_requests(root):
                if held.call != call:
                    return held
            await anyio.sleep(0.01)


def test_ver145_e_the_server_says_that_a_workbench_shows_a_request_only_once_a_page_read_it(
    tube: Tube, started: list[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    root = _budgeted(tube)
    monkeypatch.setattr(asking, "SHOWN_WAIT_S", 0.05)
    unseen = _asked(root)
    assert unseen["state"] == "waiting"
    assert "nanopnp project run" in unseen["message"]
    assert "shows it now" not in unseen["message"]
    [first] = read_requests(root)
    assert unseen["solve"] == first.id
    # A page that read it for the first call says nothing of the second.
    assert show_request(root, first)
    assert not show_request(root, first)
    assert "shows it now" not in _asked(root)["message"]
    [second] = read_requests(root)
    assert second.call != first.call

    async def shown() -> None:
        show_request(root, await _newer_than(root, second.call))

    monkeypatch.setattr(asking, "SHOWN_WAIT_S", SERVED_WAIT_S)
    seen = _asked(root, shown)
    assert (seen["state"], seen["solve"]) == ("waiting", first.id)
    assert "shows it now" in seen["message"]
    lines = read(root)
    assert [line["outcome"] for line in lines] == ["asked"] * 3
    assert {line["request"] for line in lines} == {first.id}
    assert started == []


@pytest.mark.parametrize("state", ["declined", "queued", "failed"])
def test_ver145_e_an_answer_within_the_wait_is_what_the_call_returns(
    tube: Tube, started: list[str], monkeypatch: pytest.MonkeyPatch, state: str
) -> None:
    root = _budgeted(tube)
    monkeypatch.setattr(asking, "SHOWN_WAIT_S", SERVED_WAIT_S)

    async def ask(client: Client) -> CallToolResult:
        async with anyio.create_task_group() as others:

            async def press() -> None:
                held = await _newer_than(root, None)
                # In one hold, so that the call sees no state between the two.
                with project_lock(root):
                    answer_request(root, held.id, "declined" if state == "declined" else "queued")
                    if state == "failed":
                        move_answer(root, held.id, "failed", message="The study has changed.")

            others.start_soon(press)
            return await client.call_tool("run_study", {"study": TUBE})

    result = _connected(root, ask)
    [line] = read(root)
    if state == "declined":
        assert result.is_error
        assert line["outcome"] == "refused"
    else:
        assert isinstance(result.structured_content, dict)
        payload = result.structured_content
        assert payload["state"] == state
        # An ended solve gives why, and is not said to run.
        assert ("The study has changed." in payload["message"]) == (state == "failed")
        assert ("which solves it" in payload["message"]) == (state == "queued")
        assert line["outcome"] == "asked"
    assert started == []


def test_ver145_e_a_call_withdrawn_while_its_request_waits_leaves_one_line_and_the_request(
    tube: Tube, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = _budgeted(tube)
    monkeypatch.setattr(asking, "SHOWN_WAIT_S", SERVED_WAIT_S)

    async def ask(client: Client) -> None:
        async with anyio.create_task_group() as calls:
            calls.start_soon(client.call_tool, "run_study", {"study": TUBE})
            await _newer_than(root, None)
            calls.cancel_scope.cancel()
        with anyio.fail_after(SERVED_WAIT_S):
            while not read(root):
                await anyio.sleep(0.01)

    _connected(root, ask)
    [line] = read(root)
    [held] = read_requests(root)
    assert (line["outcome"], line["request"]) == ("asked", held.id)


def test_ver145_c_a_request_needs_no_budget_and_stands_after_its_server_and_a_page_that_read_it(
    tube: Tube, monkeypatch: pytest.MonkeyPatch
) -> None:
    # With no budget nothing could start, and the user sets one beside the request.
    monkeypatch.setattr(asking, "SHOWN_WAIT_S", 0.05)
    root = tube.project.root
    first = _asked(root)
    assert "<time>" in first["message"]
    assert "does not cover it" in first["message"]
    [held] = read_requests(root)
    show_request(root, held)
    assert read_requests(root) == (held,)
    # A server that starts anew, with another program, finds the one that waits.
    again = leave_request(root, actor="another program", study=TUBE, what="study")
    assert (again.id, again.at, again.actor) == (held.id, held.at, held.actor)
    assert again.call != held.call
    assert len(read_requests(root)) == 1
    other = leave_request(root, actor="another program", study=TUBE, what="mesh-check")
    states = perform(root, "read_solves", {}, actor="a test", solves=ServerSolves())
    assert states.payload is not None
    named = states.payload["requests"]
    assert isinstance(named, list)
    assert {each["solve"]: each["state"] for each in named} == {
        held.id: "waiting",
        other.id: "waiting",
    }


def test_ver145_c_an_assistant_withdraws_what_waits_and_not_what_the_user_approved(
    root: Path,
) -> None:
    held = _request(root)
    show_request(root, held)
    withdrawn = _cancelled(root, held.id)
    assert withdrawn.payload is not None
    assert withdrawn.payload["state"] == "withdrawn"
    assert _files(root) == []
    approved = _request(root)
    answer_request(root, approved.id, "queued")
    for state in ("queued", "running"):
        move_answer(root, approved.id, state)
        refused = _cancelled(root, approved.id)
        assert refused.status == "refused"
        assert "workbench's queue" in (refused.message or "")
    move_answer(root, approved.id, "finished", run="runs/tube/0ae439f2320a")
    assert "finished" in (_cancelled(root, approved.id).message or "")
    kept = answered(root, approved.id)
    assert kept is not None
    assert (kept.state, kept.run, kept.study) == ("finished", "runs/tube/0ae439f2320a", "tube")
    # A name that is a path reaches no file.
    assert _cancelled(root, f"../requests/{approved.id}").status == "refused"


def test_ver145_c_of_two_answers_at_once_one_is_taken(root: Path) -> None:
    held = _request(root)
    show_request(root, held)
    both = threading.Barrier(2)
    ends: list[str] = []

    def press() -> None:
        both.wait()
        try:
            answer_request(root, held.id, "queued")
        except RequestError:
            ends.append("refused")
        else:
            ends.append("taken")

    presses = [threading.Thread(target=press) for _ in range(2)]
    for each in presses:
        each.start()
    for each in presses:
        each.join()
    assert sorted(ends) == ["refused", "taken"]
    assert _files(root) == [f"{held.id}.answer.json"]


def test_ver145_a_a_file_that_is_no_request_of_its_own_name_is_passed_over(root: Path) -> None:
    held = _request(root)
    folder = root / REQUESTS_FOLDER
    text = (folder / f"{held.id}.json").read_text(encoding="utf-8")
    (folder / f"{'1' * 16}.json").write_text(text, encoding="utf-8")  # names another
    (folder / f"{'2' * 16}.json").write_text(text[:40], encoding="utf-8")
    worded = {**json.loads(text), "id": "3" * 16, "forecast": "Nothing to compute."}
    (folder / f"{'3' * 16}.json").write_text(json.dumps(worded), encoding="utf-8")
    assert read_requests(root) == (held,)


def test_ver145_a_a_request_behind_a_link_is_neither_read_nor_written(
    root: Path, tmp_path: Path
) -> None:
    held = _request(root)
    folder = root / REQUESTS_FOLDER
    outside = tmp_path / "outside"
    folder.rename(outside)
    try:
        folder.symlink_to(outside, target_is_directory=True)
    except OSError:
        pytest.skip("this account may make no link")
    assert read_requests(root) == ()
    with pytest.raises(InvalidValueError, match="behind a link"):
        _request(root)
    folder.unlink()
    folder.mkdir()
    (folder / f"{held.id}.json").symlink_to(outside / f"{held.id}.json")
    assert read_requests(root) == ()


def test_ver145_c_an_answer_whose_workbench_is_gone_is_stopped_and_the_newest_are_kept(
    root: Path, config: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A clock of its own, since two answers may fall on one step of the computer's.
    steps = itertools.count()
    began = datetime.now(UTC)
    monkeypatch.setattr(requests, "_now", lambda: began + timedelta(seconds=next(steps)))
    set_budget(root, time_limit_s=3600.0, solves=5)
    hold = take(root, 1, "workbench")
    held = _request(root)
    answer_request(root, held.id, "queued")
    settle_answers(root)
    assert [each.state for each in read_answers(root)] == ["queued"]
    hold.close()
    settle_answers(root)
    [stopped] = read_answers(root)
    assert (stopped.state, stopped.study) == ("stopped", "tube")
    budget = read_budget(root)
    assert budget is not None
    assert budget.spent_solves == 1
    ids = [_request(root, study=f"study-{k}").id for k in range(ANSWERS_KEPT + 1)]
    for id_ in ids:
        answer_request(root, id_, "declined")
    assert {each.id for each in read_answers(root)} == set(ids[1:])
    assert shown_call(root, ids[-1]) is None
