"""An assistant's requests in the workbench: what queues one, and what stops it (VER-145)."""

from __future__ import annotations

import json
import shutil
import time
from collections.abc import Callable, Iterator
from dataclasses import replace
from datetime import timedelta
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pytest

from nanopnp.agent.actions import perform
from nanopnp.agent.budget import BudgetError, Hold, budget_file, clear_budget, set_budget, take
from nanopnp.agent.proposal import Proposal, What, propose
from nanopnp.agent.record import read
from nanopnp.agent.requests import (
    REQUESTS_FOLDER,
    Request,
    answer_request,
    answered,
    leave_request,
    read_requests,
    shown_call,
    withdraw_request,
)
from nanopnp.agent.solves import ServerSolves
from nanopnp.api.processes import own_group
from nanopnp.api.project import Project
from nanopnp.api.solver import Finished, RunEvent, RunRequest, SolverProcess, Stage, Started
from nanopnp.core.errors import InvalidValueError
from nanopnp.core.stages import STAGE_WORDS
from nanopnp.gui.run_model import RunModel
from nanopnp.gui.web.queue import Entry, Queue
from nanopnp.gui.web.runs import queue_planned, queue_run
from nanopnp.gui.workbench import requests as workbench_requests
from nanopnp.gui.workbench.interface import Context
from nanopnp.gui.workbench.opened import Opened
from nanopnp.gui.workbench.requests import ACTOR, REQUESTS_TOPIC, Requests
from nanopnp.gui.workbench.states import Workbench
from nanopnp.sweep.collect import read_dataset
from nanopnp.sweep.plan import read_plan
from nanopnp.sweep.run import MEMBERS_DIRNAME, MemberResult
from tests.gui.gui_server import until
from tests.tier1.agent.test_agent_budget import config
from tests.tier1.agent.test_agent_solving import _budget
from tests.tier1.api.test_api_study_run import (
    AMPLE_S,
    LATE,
    _Clock,
    _finishes_after_its_cancel,
    _held_in_its_solve,
    _rebuilds_after_its_cancel,
    _swept,
    planted,
)
from tests.tier1.api.test_project_preflight import BIAS, SCALE, TUBE, Tube, tube

if TYPE_CHECKING:
    from multiprocessing.queues import Queue as Events
    from multiprocessing.synchronize import Event as EventType

__all__ = ["config", "planted", "tube"]

TIME_S = 60.0


@pytest.fixture
def asked(monkeypatch: pytest.MonkeyPatch) -> list[RunRequest]:
    """Note the request of each solving process that starts."""
    noted: list[RunRequest] = []
    start = SolverProcess.start

    def noting(process: SolverProcess) -> None:
        noted.append(process.request)
        start(process)

    monkeypatch.setattr(SolverProcess, "start", noting)
    return noted


def _ended(queue: Queue) -> list[Entry]:
    def over() -> bool:
        queue.tick()
        return all(entry.ended for entry in queue.entries)

    until(over, "a queued solve never ended")
    return queue.entries


@pytest.mark.parametrize("what", ["study", "sweep", "mesh-check"])
def test_ver143_c_a_study_changed_while_its_agreed_run_waits_in_the_queue_is_not_solved(
    tube: Tube, asked: list[RunRequest], what: str
) -> None:
    # Without the key each solves the study as it is by then, which nobody agreed to.
    project, queue = tube.project, Queue(limit=0)
    _swept(project, values=(0.0, 0.02))
    studies = project.studies
    if what == "study":
        queue_run(queue, project, TUBE, agreed=studies.agreed_key(TUBE))
    elif what == "sweep":
        planned = studies.plan_sweep(TUBE)
        planned.write()
        queue_planned(queue, project, TUBE, planned, agreed=planned.plan.hash)
    else:
        key = studies.agreed_key(TUBE, "mesh-check")
        planned = studies.plan_mesh_check(TUBE)
        planned.write()
        queue_planned(queue, project, TUBE, planned, agreed=key)
    assert asked == []
    studies.set_value(TUBE, BIAS, 0.07)
    queue.limit = 4
    ended = _ended(queue)
    assert len(ended) == {"study": 1, "sweep": 2, "mesh-check": 4}[what]
    for entry in ended:
        assert entry.word == "blocked", entry.label
        assert entry.run is not None
        assert "has changed" in entry.run.diagnosis
        assert entry.run.walked == ()
    assert not list(project.root.glob("runs/*/*"))


def test_the_points_of_a_mesh_check_are_named_as_its_meshes_also_when_they_are_queued_again(
    tube: Tube, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Under a sweep's label they took the states of the study's own sweep in its form.
    project, queue = tube.project, Queue(limit=0)
    started: list[RunRequest] = []
    monkeypatch.setattr(SolverProcess, "start", lambda process: started.append(process.request))
    key = project.studies.agreed_key(TUBE, "mesh-check")
    planned = project.studies.plan_mesh_check(TUBE)
    planned.write()
    entries = queue_planned(queue, project, TUBE, planned, agreed=key)
    labels = [f"{TUBE} mesh check, mesh {k} of 4" for k in (1, 2, 3, 4)]
    assert [entry.label for entry in entries] == labels
    queue.drop(entries[1])
    queue.retry(entries[1])
    assert queue.entries[-1].label == labels[1]
    queue.limit = 4
    queue.pump()
    # The entry that the user queued again is their own run, of the study as it is.
    assert {request.index: request.agreed for request in started} == {
        0: key,
        2: key,
        3: key,
        1: None,
    }


def test_a_finished_run_says_whether_its_folder_stood_before(tmp_path: Path) -> None:
    # A run that the budget stops is removed only where it made its folder.
    model = RunModel()
    model.consume([Finished(str(tmp_path), replaced=True)])
    assert model.replaced


class Desk:
    """The workbench on one project, as the server's handlers and its pump drive it."""

    def __init__(self, project: Project) -> None:
        self.project = project
        self.root = project.root
        self.clock = _Clock()
        self.opened = Opened(Workbench(project.name, project=project, queue=Queue()))
        self.opened.requests = Requests(self.opened, clock=self.clock)

    @property
    def queue(self) -> Queue:
        return self.opened.bench.queue

    def context(self) -> Context:
        return Context(project=self.project)

    def shown(self) -> dict[str, dict[str, Any]]:
        """Return each request as the page is given it, once all are worked out."""
        found: dict[str, dict[str, Any]] = {}

        def known() -> bool:
            view: Any = self.opened.requests.read(self.context())
            found.clear()
            found.update({each["id"]: each for each in view["requests"]})
            return not any(each["working"] for each in found.values())

        until(known, "a request was never worked out")
        return found

    def approve(self, request: Request, key: str | None = None) -> list[str]:
        """Press *Approve*, and return the topics that the write names."""
        given, context = self.shown()[request.id]["key"] if key is None else key, self.context()
        self.opened.requests.approve(context, request.id, given, str(self.root))
        return context.topics

    def tick(self, limit: int = 2) -> None:
        self.opened.tick(limit)
        self.opened.run_due(time.monotonic() + 10.0)

    def until(self, found: Callable[[], bool], limit: int = 2) -> None:
        def over() -> bool:
            self.tick(limit)
            return found()

        until(over, "what the workbench solves never came so far")

    def in_their_stages(self, count: int) -> None:
        def staged() -> bool:
            runs = [entry.run for entry in self.queue.entries if entry.status == "running"]
            return sum(run is not None and run.stage is not None for run in runs) == count

        self.until(staged)


@pytest.fixture
def desk(tube: Tube, config: Path) -> Iterator[Desk]:
    desk = Desk(tube.project)
    yield desk
    desk.queue.stop()

    def over() -> bool:
        desk.queue.tick()
        return not desk.queue.running()

    until(over, "a solve never ended")


def _leave(desk: Desk, what: What = "study", run: str | None = None) -> Request:
    return leave_request(desk.root, actor="a program 2.1", study=TUBE, what=what, run=run)


def _limits(desk: Desk, time_s: float = TIME_S, solves: int = 20) -> None:
    set_budget(desk.root, time_limit_s=time_s, solves=solves)


@pytest.mark.parametrize("what", ["study", "sweep", "mesh-check"])
def test_ver145_a_a_request_shows_the_workbenchs_own_forecast(desk: Desk, what: What) -> None:
    _swept(desk.project)
    request = _leave(desk, what)
    _limits(desk)
    [view] = desk.shown().values()
    own = propose(desk.project, what, TUBE)
    for shown, counted in ((view["builds"], own.builds), (view["reuses"], own.reuses)):
        assert shown == {STAGE_WORDS[stage]: count for stage, count in counted.items()}
    assert "quantities" in view["builds"]
    assert "qoi" not in view["forecast"]
    computed, _, reused = view["forecast"].partition(" Reuses: ")
    assert computed.startswith("Computes: ")
    for stage, count in own.builds.items():
        word = STAGE_WORDS[stage]
        assert (word if own.points == 1 else f"{word} \N{MULTIPLICATION SIGN}{count}") in computed
        assert word not in reused
    assert (view["points"], view["key"]) == (own.points, own.key)
    assert (view["time"], view["blocked"]) == (None, None)
    assert (view["actor"], view["study"], view["what"]) == (request.actor, TUBE, what)
    # A change of the study is worked out anew, with another key.
    desk.project.studies.set_value(TUBE, BIAS, 0.07)
    [moved] = desk.shown().values()
    assert moved["key"] != view["key"]


@pytest.mark.parametrize(
    ("time_s", "solves", "over"),
    [
        (
            600.0,
            20,
            "The sweep is expected to take longer than the 10 min left in the budget. It will be "
            "stopped when the time runs out.",
        ),
        (10_800.0, 20, None),
        # Why it cannot be approved stands alone.
        (600.0, 1, None),
    ],
    ids=["too-long", "fits", "blocked"],
)
def test_ver145_a_a_request_says_where_its_estimate_is_longer_than_the_time_left(
    desk: Desk,
    monkeypatch: pytest.MonkeyPatch,
    time_s: float,
    solves: int,
    over: str | None,
) -> None:
    # Approved unwarned, a long solve is stopped partway, with its solves counted.
    def slow(project: Project, what: What, name: str) -> Proposal:
        return replace(propose(project, what, name), seconds=10_800.0)

    monkeypatch.setattr(workbench_requests, "propose", slow)
    _swept(desk.project)
    _limits(desk, time_s=time_s, solves=solves)
    _leave(desk, "sweep")
    [view] = desk.shown().values()
    assert (view["time"], view["over"]) == ("3 h", over)
    assert (view["blocked"] is None) is (solves > 1)


def test_ver145_a_a_rebuild_under_another_studys_name_is_not_shown(desk: Desk) -> None:
    # The user would approve the solve of one study under the title of another.
    run, _ = Tube(desk.project).run()
    desk.project.storage.clean(everything=True)
    request = _leave(desk, "rebuild", run.relative_to(desk.root).as_posix())
    assert list(desk.shown()) == [request.id]
    file = desk.root / REQUESTS_FOLDER / f"{request.id}.json"
    named = {**json.loads(file.read_text(encoding="utf-8")), "study": "small-test"}
    file.write_text(json.dumps(named), encoding="utf-8")
    assert desk.shown() == {}


def test_ver145_a_no_file_in_the_folder_starts_a_solve(desk: Desk) -> None:
    # An answer is the workbench's own word, so one that another program writes queues nothing.
    _limits(desk)
    folder = desk.root / REQUESTS_FOLDER
    for state in ("queued", "finished"):
        request = _leave(desk)
        answer = answer_request(desk.root, request.id, "queued").model_copy(update={"state": state})
        text = answer.model_dump_json(by_alias=True, exclude_none=True)
        (folder / f"{request.id}.answer.json").write_text(text, encoding="utf-8")
    _leave(desk)
    for _ in range(3):
        desk.shown()
        desk.tick()
    assert desk.queue.entries == []
    assert _budget(desk.root).spent_solves == 0


def test_ver145_b_an_approved_request_queues_its_study_once_and_is_followed_to_its_run(
    desk: Desk,
) -> None:
    _limits(desk, time_s=36_000.0)
    request = _leave(desk)
    assert desk.approve(request) == [REQUESTS_TOPIC, "frame:queue", "frame:log"]
    assert [entry.study for entry in desk.queue.entries] == [TUBE]
    with pytest.raises(InvalidValueError, match="request is closed"):
        desk.approve(request, "0")
    assert len(desk.queue.entries) == 1
    held = _budget(desk.root)
    assert held.spent_solves == 1
    assert held.hold is not None
    assert held.hold.program == "workbench"
    # An assistant's own server solves nothing meanwhile.
    with pytest.raises(BudgetError, match="nanopnp in the browser is solving"):
        take(desk.root, 1, "server")
    desk.until(lambda: _budget(desk.root).hold is None)
    answer = answered(desk.root, request.id)
    assert answer is not None
    assert (answer.state, answer.message) == ("finished", None)
    [run] = desk.project.runs.of(TUBE)
    assert answer.run == run.relative_to(desk.root).as_posix()
    solves = perform(desk.root, "read_solves", {}, actor="a test", solves=ServerSolves())
    assert solves.payload is not None
    assert '"finished"' in json.dumps(solves.payload["requests"])
    [line] = [each for each in read(desk.root) if each["actor"] == ACTOR]
    assert (line["action"], line["outcome"]) == ("approve-request", "done")
    assert line["request"] == request.id


@pytest.mark.parametrize(
    ("why", "said"),
    [
        ("changed", "has changed"),
        ("no-budget", "No budget is set"),
        ("time-used-up", "is used up"),
        ("too-few-solves", "the budget has only 2 left. Set the limits again, with enough solves."),
        ("server-solves", "Another program is using"),
        ("study-gone", f"The study {TUBE} is no longer in the project. Decline the request."),
        ("answered", "request is closed"),
        ("withdrawn", "request is closed"),
    ],
)
def test_ver145_b_an_approval_that_does_not_hold_queues_nothing_and_counts_nothing(
    desk: Desk, why: str, said: str
) -> None:
    root = desk.root
    _swept(desk.project)
    _limits(desk, solves=2 if why == "too-few-solves" else 20)
    request = _leave(desk, "sweep" if why == "too-few-solves" else "study")
    key = desk.shown()[request.id]["key"]
    counted = 0
    if why == "changed":
        desk.project.studies.set_value(TUBE, BIAS, 0.07)
    elif why == "no-budget":
        clear_budget(root)
    elif why == "time-used-up":
        hold = take(root, 1, "server")
        hold.spend(TIME_S)
        hold.close()
        counted = 1
    elif why == "server-solves":
        take(root, 1, "server")
        counted = 1
    elif why == "study-gone":
        desk.project.studies.delete(TUBE)
    elif why == "answered":
        answer_request(root, request.id, "declined")
    elif why == "withdrawn":
        withdraw_request(root, request.id)
    with pytest.raises(InvalidValueError, match=said):
        desk.approve(request, key)
    assert desk.queue.entries == []
    if why != "no-budget":
        assert _budget(root).spent_solves == counted
    waits = why not in ("answered", "withdrawn")
    assert [each.id for each in read_requests(root)] == ([request.id] if waits else [])
    if waits and why != "changed":
        assert desk.shown()[request.id]["blocked"]


def test_ver145_b_a_page_hears_that_another_program_let_the_budget_go(desk: Desk) -> None:
    # No file of the project tells it, and the request stayed blocked until it was opened again.
    _limits(desk)
    request = _leave(desk)
    hold = take(desk.root, 1, "server")
    assert "Another program" in desk.shown()[request.id]["blocked"]
    late = time.monotonic() + 10.0
    assert desk.opened.run_due(late) == ()
    hold.close()
    assert desk.opened.run_due(late) == (REQUESTS_TOPIC,)
    assert desk.opened.run_due(late) == ()
    assert desk.shown()[request.id]["blocked"] is None


def test_ver145_b_a_run_replaced_after_the_page_showed_its_rebuild_is_not_solved(
    desk: Desk, asked: list[RunRequest]
) -> None:
    # Without the manifest's hash the process solves whichever run stands there by then.
    studies, made = desk.project.studies, Tube(desk.project)
    run, _ = made.run()
    studies.set_value(TUBE, BIAS, 0.07)
    other, _ = made.run()
    desk.project.storage.clean(everything=True)
    kept = desk.root.parent / "kept"
    shutil.copytree(run, kept)

    def stands(source: Path) -> None:
        shutil.rmtree(run)
        shutil.copytree(source, run)

    _limits(desk)
    request = _leave(desk, "rebuild", run.relative_to(desk.root).as_posix())
    key = desk.shown()[request.id]["key"]
    asked.clear()
    stands(other)
    with pytest.raises(InvalidValueError, match="The run has changed"):
        desk.approve(request, key)
    assert desk.queue.entries == []
    # Replaced once more after the press, while the rebuild waits in the queue.
    stands(kept)
    desk.queue.limit = 0
    desk.approve(request, key)
    assert asked == []
    stands(other)
    desk.until(lambda: _budget(desk.root).hold is None)
    [entry] = desk.queue.entries
    assert (entry.word, entry.run and entry.run.walked) == ("blocked", ())
    assert [each.agreed for each in asked] == [key]
    answer = answered(desk.root, request.id)
    assert answer is not None
    assert answer.state == "failed"
    assert "Another run stands" in (answer.message or "")
    assert desk.project.runs.state(run) == "removed"


def test_ver145_c_a_request_stands_after_the_workbench_is_started_again_and_whatever_its_age(
    desk: Desk, planted: Callable[..., None]
) -> None:
    planted(_held_in_its_solve)
    _limits(desk)
    request = _leave(desk)
    desk.shown()
    desk.shown()
    file = desk.root / REQUESTS_FOLDER / f"{request.id}.json"
    old = request.model_copy(update={"at": request.at - timedelta(days=365)})
    file.write_text(old.model_dump_json(by_alias=True, exclude_none=True), encoding="utf-8")
    again = Desk(Project.open(desk.root))
    again.tick()
    again.approve(request)
    assert len(again.queue.entries) == 1
    again.queue.stop()
    again.until(lambda: _budget(desk.root).hold is None)
    answer = answered(desk.root, request.id)
    assert answer is not None
    assert answer.state == "stopped"


def test_ver145_c_an_answer_left_by_a_workbench_that_is_gone_ends_as_the_project_is_opened(
    desk: Desk,
) -> None:
    request = _leave(desk)
    answer_request(desk.root, request.id, "queued")
    Desk(Project.open(desk.root)).tick()
    answer = answered(desk.root, request.id)
    assert answer is not None
    assert answer.state == "stopped"


def test_ver145_c_an_answer_left_is_ended_though_the_first_tries_to_write_it_fail(
    desk: Desk, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The assistant would read of a solve that runs for as long as the project stays open.
    request = _leave(desk)
    answer_request(desk.root, request.id, "queued")
    settle, left = workbench_requests.settle_answers, [2]

    def fails(root: Path) -> None:
        if left[0] > 0:
            left[0] -= 1
            raise PermissionError("held by a virus scanner")
        settle(root)

    monkeypatch.setattr(workbench_requests, "settle_answers", fails)
    again = Desk(Project.open(desk.root))
    for wait_s in (1.0, 40.0, 40.0):
        again.opened.run_due(time.monotonic() + wait_s)
    answer = answered(desk.root, request.id)
    assert answer is not None
    assert (left, answer.state) == ([0], "stopped")


def test_ver145_c_a_solves_end_that_cannot_be_written_yet_is_written_later(
    desk: Desk, planted: Callable[..., None], monkeypatch: pytest.MonkeyPatch
) -> None:
    planted(_held_in_its_solve)
    _limits(desk)
    request = _leave(desk)
    desk.approve(request)
    desk.in_their_stages(1)
    move, left = workbench_requests.move_answer, [2]

    def fails(*args: Any, **more: Any) -> object:  # noqa: ANN401 - as it was called
        if left[0] > 0 and args[2] == "stopped":
            left[0] -= 1
            raise PermissionError("held by a virus scanner")
        return move(*args, **more)

    monkeypatch.setattr(workbench_requests, "move_answer", fails)
    desk.queue.drop(desk.queue.entries[0])
    desk.until(lambda: _budget(desk.root).hold is None)
    answer = answered(desk.root, request.id)
    assert answer is not None
    assert (left, answer.state) == ([0], "stopped")


def test_a_declined_request_starts_nothing_and_leaves_its_line(desk: Desk) -> None:
    request = _leave(desk)
    context = desk.context()
    desk.opened.requests.decline(context, request.id, str(desk.root))
    assert context.topics == [REQUESTS_TOPIC]
    answer = answered(desk.root, request.id)
    assert answer is not None
    assert answer.state == "declined"
    [line] = read(desk.root)
    assert (line["actor"], line["action"], line["request"]) == (
        ACTOR,
        "decline-request",
        request.id,
    )
    assert desk.queue.entries == []


def test_ver145_d_the_times_of_points_that_run_at_once_are_added_up_and_stop_them_all(
    desk: Desk, planted: Callable[..., None]
) -> None:
    # Timed by the wall clock alone, two solves at once would take twice what the user gave.
    planted(_held_in_its_solve)
    # On four meshes, no point starts from another's result, so that two run at once.
    _swept(desk.project, path=SCALE, values=(5.0, 6.0, 7.0, 8.0))
    _limits(desk, time_s=60.0)
    request = _leave(desk, "sweep")
    desk.approve(request)
    desk.in_their_stages(2)
    before = _budget(desk.root).spent_s
    desk.clock.now += 10.0
    desk.tick()
    assert _budget(desk.root).spent_s - before == pytest.approx(20.0)
    assert [entry.status for entry in desk.queue.entries].count("running") == 2
    view: Any = desk.opened.requests.read(desk.context())
    assert (view["budget"]["solving"], view["stopped"]) == (True, [])
    desk.clock.now += 21.0
    desk.tick()
    desk.until(lambda: _budget(desk.root).hold is None)
    assert [entry.word for entry in desk.queue.entries] == ["stopped"] * 4
    # The user is told why too, once: the queue says of each point only that it was stopped.
    said = f"The sweep of {TUBE} was stopped, because the time budget ran out."
    view = desk.opened.requests.read(desk.context())
    assert view["budget"]["solving"] is False
    assert view["stopped"] == [{"id": request.id, "said": said}]
    assert desk.queue.log.count(said) == 1
    answer = answered(desk.root, request.id)
    assert answer is not None
    assert answer.state == "stopped"
    assert "ran out" in (answer.message or "")
    assert _budget(desk.root).left_s == 0.0


def test_ver145_d_two_requests_share_one_hold_and_a_lower_budget_stops_both(
    desk: Desk, planted: Callable[..., None]
) -> None:
    planted(_held_in_its_solve)
    desk.project.studies.clone(TUBE, "other")
    _limits(desk, time_s=36_000.0)
    first = _leave(desk)
    second = leave_request(desk.root, actor="a program 2.1", study="other", what="study")
    desk.approve(first)
    held = _budget(desk.root).hold
    desk.approve(second)
    desk.in_their_stages(2)
    now = _budget(desk.root)
    assert (now.spent_solves, now.hold and now.hold.id) == (2, held and held.id)
    desk.clock.now += 5.0
    desk.tick()
    assert all(entry.status == "running" for entry in desk.queue.entries)
    desk.opened.requests.set_limits(desk.context(), "4s", "3", str(desk.root))
    desk.tick()
    desk.clock.now += 2.5
    desk.tick()
    desk.until(lambda: _budget(desk.root).hold is None)
    assert [entry.word for entry in desk.queue.entries] == ["stopped"] * 2
    # The user's own run again, which no budget stops and none counts.
    desk.queue.retry(desk.queue.entries[0])
    desk.in_their_stages(1)
    desk.clock.now += 1000.0
    desk.tick()
    assert desk.queue.entries[-1].status == "running"
    assert (_budget(desk.root).spent_solves, _budget(desk.root).hold) == (0, None)


def test_ver145_d_a_solve_that_the_user_stopped_is_not_told_as_stopped_by_the_budget(
    desk: Desk, planted: Callable[..., None]
) -> None:
    # The budget's reason took the place of the user's own stop once it stopped another solve.
    planted(_held_in_its_solve)
    desk.project.studies.clone(TUBE, "other")
    _limits(desk, time_s=36_000.0)
    first = _leave(desk)
    second = leave_request(desk.root, actor="a program 2.1", study="other", what="study")
    desk.approve(first)
    desk.approve(second)
    desk.in_their_stages(2)
    desk.queue.drop(desk.queue.entries[0])
    desk.until(lambda: desk.queue.entries[0].ended)
    desk.tick()
    told = answered(desk.root, first.id)
    assert told is not None
    assert (told.state, told.message) == ("stopped", "It was stopped in nanopnp's queue.")
    desk.clock.now += 40_000.0
    desk.until(lambda: _budget(desk.root).hold is None)
    assert answered(desk.root, first.id) == told
    other = answered(desk.root, second.id)
    assert other is not None
    assert "ran out" in (other.message or "")


def test_ver145_d_a_budget_cleared_stops_its_solves_and_says_so(
    desk: Desk, planted: Callable[..., None]
) -> None:
    planted(_held_in_its_solve)
    _limits(desk)
    request = _leave(desk)
    desk.approve(request)
    desk.in_their_stages(1)
    desk.opened.requests.set_limits(desk.context(), None, None, str(desk.root))
    desk.until(lambda: desk.queue.entries[0].word == "stopped")
    view: Any = desk.opened.requests.read(desk.context())
    why = "the budget was cleared, or another program took it"
    said = f"The run of {TUBE} was stopped, because {why}."
    assert (view["budget"], view["stopped"]) == (None, [{"id": request.id, "said": said}])
    # A project made anew in the folder is told nothing of it.
    desk.opened.requests.forget(desk.root)
    view = desk.opened.requests.read(desk.context())
    assert view["stopped"] == []


def test_ver145_d_a_failed_read_of_the_budget_neither_stops_a_solve_nor_loses_its_time(
    desk: Desk, planted: Callable[..., None], monkeypatch: pytest.MonkeyPatch
) -> None:
    planted(_held_in_its_solve)
    monkeypatch.setattr(workbench_requests, "SPEND_S", 0.01)
    _limits(desk, time_s=36_000.0)
    desk.approve(_leave(desk))
    desk.in_their_stages(1)
    before = _budget(desk.root).spent_s
    file, read_text = budget_file(desk.root), Path.read_text
    left = [2]

    def fails(path: Path, *args: str | None, **more: str | None) -> str:
        if path == file and left[0] > 0:
            left[0] -= 1
            raise PermissionError("held by a virus scanner")
        return read_text(path, *args, **more)

    monkeypatch.setattr(Path, "read_text", fails)
    desk.clock.now += 7.0
    desk.until(lambda: left == [0])
    desk.tick()
    assert [entry.status for entry in desk.queue.entries] == ["running"]
    assert _budget(desk.root).spent_s - before == pytest.approx(7.0)
    # The last write as the workbench ends has no later one to make up for it.
    left[0] = 1
    desk.clock.now += 5.0
    desk.opened.requests.stop()
    budget = _budget(desk.root)
    assert (budget.spent_s - before, budget.hold) == (pytest.approx(12.0), None)


def test_ver145_d_a_budget_that_does_not_read_as_a_solve_starts_is_not_left_held(
    desk: Desk, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Held by nothing that runs, it refused every solve for 30 s.
    def fails(hold: Hold, seconds: float) -> float:
        raise PermissionError("held by a virus scanner")

    _limits(desk)
    request = _leave(desk)
    monkeypatch.setattr(Hold, "spend", fails)
    with pytest.raises(InvalidValueError, match="virus scanner"):
        desk.approve(request)
    assert desk.queue.entries == []
    # What never started stays free to be approved again.
    assert (_budget(desk.root).hold, _budget(desk.root).spent_solves) == (None, 0)
    assert [each.id for each in read_requests(desk.root)] == [request.id]


@pytest.mark.parametrize("shared", [False, True], ids=["alone", "beside-another"])
def test_ver145_b_an_approval_that_fails_as_it_is_queued_counts_nothing(
    desk: Desk, planted: Callable[..., None], monkeypatch: pytest.MonkeyPatch, shared: bool
) -> None:
    # Counted all the same, solves that never ran used the budget up.
    planted(_held_in_its_solve)
    _limits(desk, time_s=36_000.0)
    if shared:
        desk.approve(_leave(desk))
    desk.project.studies.clone(TUBE, "other")
    request = leave_request(desk.root, actor="a program 2.1", study="other", what="study")
    key = desk.shown()[request.id]["key"]

    def fails(*args: object, **more: object) -> Entry:
        raise PermissionError("held by a virus scanner")

    monkeypatch.setattr(workbench_requests, "queue_run", fails)
    with pytest.raises(InvalidValueError, match="virus scanner"):
        desk.approve(request, key)
    budget = _budget(desk.root)
    assert (budget.spent_solves, budget.hold is not None) == (int(shared), shared)
    answer = answered(desk.root, request.id)
    assert answer is not None
    assert answer.state == "failed"


@pytest.mark.parametrize("stood", [False, True], ids=["made", "stood-before"])
def test_ver145_d_a_study_run_that_finishes_after_the_limit_leaves_no_folder_of_its_own(
    desk: Desk, planted: Callable[..., None], stood: bool
) -> None:
    planted(_finishes_after_its_cancel, grace_s=AMPLE_S)
    folder = desk.root / "runs" / TUBE / LATE
    if stood:
        folder.mkdir(parents=True)
    _limits(desk)
    request = _leave(desk)
    desk.approve(request)
    desk.in_their_stages(1)
    desk.clock.pass_the_limit()
    desk.until(lambda: _budget(desk.root).hold is None)
    assert desk.queue.entries[0].word == "stopped"
    assert folder.is_dir() is stood
    answer = answered(desk.root, request.id)
    assert answer is not None
    assert (answer.state, answer.run) == ("stopped", None)


def _point_finishes_after_its_cancel(
    request: RunRequest, events: Events[RunEvent], cancel: EventType
) -> None:
    own_group()
    events.put(Started(request.case, request.store))
    events.put(Stage("solve", 3, 6))
    assert cancel.wait(AMPLE_S), "the cancel never reached the child"
    assert request.plan is not None and request.index is not None
    folder = Path(request.plan).parent
    point = read_plan(Path(request.plan)).point(request.index)
    run = folder / f"run-{request.index}"
    run.mkdir()
    MemberResult(
        index=point.index,
        point_id=point.point_id,
        assignments=dict(point.assignments),
        wave=point.wave,
        status="ok",
        quantities={"current_A": 1e-12},
        directory=str(run),
    ).write(folder / MEMBERS_DIRNAME)
    events.put(Finished(str(run)))


def test_ver145_d_a_sweeps_point_that_finishes_after_the_limit_keeps_its_folder_and_row(
    desk: Desk, planted: Callable[..., None]
) -> None:
    planted(_point_finishes_after_its_cancel, grace_s=AMPLE_S)
    _swept(desk.project)
    _limits(desk)
    request = _leave(desk, "sweep")
    desk.approve(request)
    desk.in_their_stages(1)
    desk.clock.pass_the_limit()
    desk.until(lambda: _budget(desk.root).hold is None)
    assert sorted(entry.word for entry in desk.queue.entries) == ["done", "stopped", "stopped"]
    answer = answered(desk.root, request.id)
    assert answer is not None
    assert (answer.state, answer.run) == ("stopped", None)
    assert answer.sweep is not None
    folder = desk.root / answer.sweep
    assert len(list(folder.glob("run-*"))) == 1
    rows = read_dataset(folder).summary["rows"]
    assert sorted(row["status"] for row in rows) == ["not_dispatched", "not_dispatched", "ok"]


def test_ver145_d_a_rebuilt_runs_folder_stands_where_its_solve_ends_after_the_limit(
    desk: Desk, planted: Callable[..., None]
) -> None:
    # A rebuild names the user's own folder, which a limit that removed it would delete.
    run, _ = Tube(desk.project).run()
    shutil.rmtree(desk.root / "store")
    held = {path: path.read_bytes() for path in run.rglob("*") if path.is_file()}
    planted(_rebuilds_after_its_cancel, grace_s=AMPLE_S)
    _limits(desk)
    request = _leave(desk, "rebuild", run.relative_to(desk.root).as_posix())
    desk.approve(request)
    desk.in_their_stages(1)
    desk.clock.pass_the_limit()
    desk.until(lambda: _budget(desk.root).hold is None)
    assert {path: path.read_bytes() for path in run.rglob("*") if path.is_file()} == held
    answer = answered(desk.root, request.id)
    assert answer is not None
    assert answer.run == request.run


def test_ver145_e_a_read_says_once_for_each_call_that_a_page_shows_the_request(desk: Desk) -> None:
    first = _leave(desk)
    file = desk.root / REQUESTS_FOLDER / f"{first.id}.shown.json"
    desk.shown()
    assert shown_call(desk.root, first.id) == first.call
    text = file.read_bytes()
    desk.shown()
    assert file.read_bytes() == text
    second = _leave(desk)
    assert shown_call(desk.root, first.id) == first.call
    desk.shown()
    assert shown_call(desk.root, first.id) == second.call != first.call


def test_the_limits_are_set_as_typed_both_or_neither(desk: Desk) -> None:
    write, root = desk.opened.requests.set_limits, str(desk.root)
    for time_limit, solves in (("2h", None), (None, "10"), ("", ""), ("2", "3"), ("2h", "0.5")):
        with pytest.raises(InvalidValueError):
            write(desk.context(), time_limit, solves, root)
    with pytest.raises(InvalidValueError, match=r"^“soon” is not a time"):
        write(desk.context(), "soon", "3", root)
    view: Any = desk.opened.requests.read(desk.context())
    assert view == {"budget": None, "requests": [], "stopped": []}
    write(desk.context(), "90 min", "10", root)
    view = desk.opened.requests.read(desk.context())
    assert (view["budget"]["time_limit"], view["budget"]["solves"]) == ("90min", 10)
    assert (view["budget"]["limit"], view["budget"]["solving"]) == ("1 h 30 min", False)
    assert (view["budget"]["left"], view["budget"]["left_solves"]) == ("1 h 30 min", 10)
    write(desk.context(), None, None, root)
    view = desk.opened.requests.read(desk.context())
    assert view["budget"] is None


def test_the_servers_end_writes_the_time_and_lets_the_budget_go(
    desk: Desk, planted: Callable[..., None]
) -> None:
    planted(_held_in_its_solve)
    _limits(desk)
    request = _leave(desk)
    desk.approve(request)
    desk.in_their_stages(1)
    desk.clock.now += 7.0
    desk.opened.requests.stop()
    budget = _budget(desk.root)
    assert budget.hold is None
    assert budget.spent_s >= 7.0
    answer = answered(desk.root, request.id)
    assert answer is not None
    assert answer.state == "stopped"
