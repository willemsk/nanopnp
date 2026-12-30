"""An assistant's solves: what starts one, how it is followed, and what stops it (VER-143, 144)."""

from __future__ import annotations

import multiprocessing
import shutil
import threading
import time
from collections.abc import Callable
from multiprocessing.queues import Queue
from multiprocessing.synchronize import Event as EventType
from pathlib import Path

import pytest

from nanopnp.agent.actions import Call, Outcome, begin, perform
from nanopnp.agent.budget import (
    HOLD_S,
    Budget,
    BudgetError,
    Hold,
    budget_file,
    clear_budget,
    read_budget,
    set_budget,
)
from nanopnp.agent.proposal import Proposal, propose
from nanopnp.agent.record import read
from nanopnp.agent.solves import ServerSolves, SolveState
from nanopnp.api import solver
from nanopnp.api.project import project_lock
from nanopnp.api.solver import Finished, RunEvent, RunRequest, SolverProcess
from nanopnp.core.documents import load_yaml
from nanopnp.core.errors import InvalidValueError, NanopnpError
from nanopnp.io.runs import read_record
from nanopnp.sweep.collect import collect
from nanopnp.sweep.plan import read_plan
from tests.tier1.agent.test_agent_budget import config
from tests.tier1.api.test_api_study_run import (
    AMPLE_S,
    GRACE_S,
    _Clock,
    _finishes_after_its_cancel,
    _held_in_its_solve,
    _solves_one,
    _swept,
    planted,
)
from tests.tier1.api.test_project_preflight import BIAS, TUBE, Tube, tube

__all__ = ["config", "planted", "tube"]

EVERY_S = 0.02
"""How often a test's solve writes its time, so that a moved clock is read soon."""
TIME_S = 36_000.0
ROUNDED_S = 35_999.9
SOLVES = 20


@pytest.fixture
def started(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """Note each solving process that starts, by the case or the run that it is given."""
    noted: list[str] = []
    start = SolverProcess.start

    def noting(process: SolverProcess) -> None:
        noted.append(process.request.rebuild or process.request.case)
        start(process)

    monkeypatch.setattr(SolverProcess, "start", noting)
    return noted


def _budgeted(tube: Tube, *, time_s: float = TIME_S, solves: int = SOLVES) -> Path:
    set_budget(tube.project.root, time_limit_s=time_s, solves=solves)
    return tube.project.root


def _budget_in(file: Path) -> Budget:
    return Budget.model_validate(load_yaml(file.read_text(encoding="utf-8")))


def _budget(root: Path) -> Budget:
    budget = read_budget(root)
    assert budget is not None
    return budget


def _until(found: Callable[[], bool]) -> None:
    ends = time.monotonic() + AMPLE_S
    while not found():
        assert time.monotonic() < ends, "the state that the test waits for never came"
        time.sleep(0.01)


def _state(solves: ServerSolves) -> SolveState:
    return solves.states()[-1]


def _ended(solves: ServerSolves) -> SolveState:
    _until(lambda: _state(solves).state not in ("running", "stopping"))
    return _state(solves)


def _in_its_stage(solves: ServerSolves) -> None:
    _until(lambda: _state(solves).stage is not None)


def _asked(root: Path, name: str, **arguments: object) -> tuple[Call, Proposal]:
    call = begin(root, name, arguments, actor="a test")
    assert isinstance(call, Call)
    found = call.propose()
    assert not isinstance(found, Outcome), found
    return call, found[0]


def _runs(tube: Tube) -> list[Path]:
    return list(tube.project.root.glob("runs/*/*"))


def test_ver143_a_no_solve_starts_without_the_proposal_that_the_user_said_yes_to(
    tube: Tube, started: list[str]
) -> None:
    # Of the three ways to call, each lacks what the user's answer gives.
    root = _budgeted(tube)
    for solves in (None, ServerSolves()):
        outcome = perform(root, "run_study", {"study": TUBE}, actor="a test", solves=solves)
        assert outcome.status == "refused", outcome
    confirmed = perform(
        root,
        "run_study",
        {"study": TUBE, "confirmed": True},
        actor="a test",
        solves=ServerSolves(),
        agreed=propose(tube.project, "study", TUBE),
    )
    assert confirmed.status == "refused"
    assert "confirmed" in (confirmed.message or "")
    assert started == []
    assert _budget(root).spent_solves == 0


def test_ver143_d_a_solve_is_followed_to_its_stored_run_and_counted(
    tube: Tube, started: list[str]
) -> None:
    root, solves = _budgeted(tube), ServerSolves(every_s=EVERY_S)
    call, proposal = _asked(root, "run_study", study=TUBE)
    assert started == []
    outcome = call.perform(solves, proposal)
    assert outcome.status == "done", outcome
    assert outcome.payload == {"state": "running", "solve": _state(solves).id}
    end = _ended(solves)
    assert (end.state, end.message) == ("finished", None)
    read_by = perform(root, "read_solves", {}, actor="a test", solves=solves)
    assert read_by.payload is not None
    [named] = read_by.payload["solves"]
    [run] = _runs(tube)
    assert named["run"] == run.relative_to(root).as_posix()
    # The solve through the library alone, whose run the server's is.
    shutil.rmtree(root / "store")
    kept = read_record(run)
    shutil.rmtree(run)
    again, record = tube.run()
    assert again == run
    assert {name: held.hash for name, held in record.artefacts.items()} == {
        name: held.hash for name, held in kept.artefacts.items()
    }
    budget = _budget(root)
    assert (budget.spent_solves, budget.hold) == (1, None)
    # What the process took is spent, start and end included.
    assert budget.spent_s == pytest.approx(end.seconds, abs=1.0)
    assert [line["action"] for line in read(root)] == ["run_study", "read_solves"]
    assert read(root)[0]["kind"] == "solve"


def test_ver143_c_a_study_changed_after_the_question_was_made_is_not_solved(
    tube: Tube, started: list[str]
) -> None:
    root, solves = _budgeted(tube), ServerSolves(every_s=EVERY_S)
    call, proposal = _asked(root, "run_study", study=TUBE)
    tube.project.studies.set_value(TUBE, BIAS, 0.07)
    assert call.perform(solves, proposal).status == "done"
    end = _ended(solves)
    assert end.state == "failed"
    assert "has changed" in (end.message or "")
    assert (end.stage, end.run) == (None, None)
    assert _runs(tube) == []


def test_ver143_d_a_cancel_ends_the_solve_and_frees_the_budget(
    tube: Tube, planted: Callable[..., None]
) -> None:
    planted(_held_in_its_solve)
    root, solves = _budgeted(tube), ServerSolves(every_s=EVERY_S)
    solve = solves.start(tube.project, propose(tube.project, "study", TUBE))
    _in_its_stage(solves)
    # A second one is refused while the first runs, and counts nothing.
    with pytest.raises(BudgetError, match="is solving on this project's budget"):
        solves.start(tube.project, propose(tube.project, "study", TUBE))
    outcome = perform(root, "cancel_solve", {"solve": solve}, actor="a test", solves=solves)
    assert outcome.payload is not None
    assert outcome.payload["state"] == "stopping"
    assert _ended(solves).state == "cancelled"
    assert not multiprocessing.active_children()
    assert _runs(tube) == []
    assert (_budget(root).spent_solves, _budget(root).hold) == (1, None)
    for wrong in (solve, "0" * 16):
        with pytest.raises(InvalidValueError):
            solves.cancel(wrong)


def test_ver144_c_a_solve_that_never_ends_is_stopped_once_the_budgets_time_is_spent(
    tube: Tube, planted: Callable[..., None]
) -> None:
    planted(_held_in_its_solve)
    root, clock = _budgeted(tube, time_s=60.0), _Clock()
    solves = ServerSolves(clock=clock, every_s=EVERY_S)
    solves.start(tube.project, propose(tube.project, "study", TUBE))
    _in_its_stage(solves)
    clock.pass_the_limit()
    began = time.monotonic()
    end = _ended(solves)
    assert time.monotonic() - began < GRACE_S + 2.0 * solver.STOP_S
    assert end.state == "limit"
    assert "used up" in (end.message or "")
    assert end.run is None
    assert not multiprocessing.active_children()
    assert _runs(tube) == []
    assert _budget(root).spent_s >= 60.0
    with pytest.raises(BudgetError, match="used up"):
        solves.start(tube.project, propose(tube.project, "study", TUBE))


def _lower(root: Path) -> None:
    set_budget(root, time_limit_s=5.0, solves=SOLVES)


def _taken(root: Path) -> None:
    with project_lock(root):
        file, budget = budget_file(root), _budget(root)
        assert budget.hold is not None
        written = file.read_text(encoding="utf-8")
        file.write_text(written.replace(budget.hold.id, "another"), encoding="utf-8")


@pytest.mark.parametrize(
    ("change", "seconds", "state", "said"),
    [
        (_lower, 6.0, "limit", "used up"),
        (_taken, 0.0, "cancelled", "Another program"),
        (clear_budget, 0.0, "cancelled", "was cleared"),
    ],
    ids=["set-lower", "taken-over", "cleared"],
)
def test_ver144_d_a_budget_that_changes_under_a_solve_stops_it_and_leaves_no_run(
    tube: Tube,
    planted: Callable[..., None],
    change: Callable[[Path], object],
    seconds: float,
    state: str,
    said: str,
) -> None:
    # The solve's own limit is ten hours, so only what is read again can stop it. The worker ends
    # its run after the cancel, whose folder would stand beside a budget that does not hold it.
    planted(_finishes_after_its_cancel, grace_s=AMPLE_S)
    root, clock = _budgeted(tube), _Clock()
    # A start whose sum with the limit rounds to a time under it, as about one in twenty does.
    clock.now = next(
        began
        for began in (1000.0 + step / 1009.0 for step in range(10_000))
        if (began + ROUNDED_S) - began < ROUNDED_S
    )
    set_budget(root, time_limit_s=ROUNDED_S, solves=SOLVES)
    solves = ServerSolves(clock=clock, every_s=EVERY_S)
    solves.start(tube.project, propose(tube.project, "study", TUBE))
    _in_its_stage(solves)
    change(root)
    clock.now += seconds
    end = _ended(solves)
    assert end.state == state, end
    assert said in (end.message or "")
    assert _runs(tube) == []


def test_ver144_d_a_solve_whose_time_cannot_be_written_stops_before_its_hold_is_taken_for_dead(
    tube: Tube, planted: Callable[..., None], monkeypatch: pytest.MonkeyPatch
) -> None:
    # Nothing else reads the limit then, and another program may start solves on the same budget.
    planted(_held_in_its_solve)
    root, clock = _budgeted(tube), _Clock()
    solves = ServerSolves(clock=clock, every_s=EVERY_S)
    solves.start(tube.project, propose(tube.project, "study", TUBE))
    _in_its_stage(solves)
    failed: list[float] = []

    def full(_: Hold, seconds: float) -> float:
        failed.append(seconds)
        raise OSError("no space is left")

    monkeypatch.setattr(Hold, "spend", full)
    _until(lambda: len(failed) > 2)
    assert _state(solves).state == "running", "one missed write ends no solve"
    clock.now += HOLD_S
    end = _ended(solves)
    assert (end.state, "no space is left" in (end.message or "")) == ("cancelled", True)
    assert _budget(root).hold is None


def test_ver144_d_one_failed_read_of_the_budget_neither_stops_a_solve_nor_loses_its_time(
    tube: Tube, planted: Callable[..., None], monkeypatch: pytest.MonkeyPatch
) -> None:
    # Taken for a cleared budget, it ended a solve that had run for hours.
    planted(_held_in_its_solve)
    root, clock = _budgeted(tube), _Clock()
    solves = ServerSolves(clock=clock, every_s=EVERY_S)
    solve = solves.start(tube.project, propose(tube.project, "study", TUBE))
    _in_its_stage(solves)
    failed: list[str] = []
    file, read_text = budget_file(root), Path.read_text

    def fails(path: Path, *args: str | None, **more: str | None) -> str:
        thread = threading.current_thread().name
        # Each read of the thread that writes the time as the solve goes on, and the first one of
        # the thread that writes it at the end.
        if path == file and (thread.startswith("nanopnp-budget-") or thread not in failed):
            failed.append(thread)
            raise PermissionError("held by a virus scanner")
        return read_text(path, *args, **more)

    monkeypatch.setattr(Path, "read_text", fails)
    _until(lambda: len(failed) > 2)
    assert _state(solves).state == "running"
    clock.now += 7.0
    solves.cancel(solve)
    assert _ended(solves).state == "cancelled"
    monkeypatch.undo()
    assert failed[-1] == f"nanopnp-solve-{solve}"
    budget = _budget_in(file)
    assert (budget.spent_s, budget.hold) == (7.0, None)


def test_ver144_b_the_rebuild_of_a_run_whose_solve_is_stored_is_refused_and_counts_nothing(
    tube: Tube, started: list[str]
) -> None:
    root, solves = _budgeted(tube), ServerSolves(every_s=EVERY_S)
    run, _ = tube.run()
    named = run.relative_to(root).as_posix()
    call = begin(root, "rebuild_run", {"run": named}, actor="a test")
    assert isinstance(call, Call)
    refused = call.propose()
    assert isinstance(refused, Outcome)
    assert "still stored" in (call.end(refused).message or "")

    store = shutil.copytree(root / "store", root.parent / "stored")
    tube.project.storage.clean(everything=True)
    call, proposal = _asked(root, "rebuild_run", run=named)
    assert (proposal.what, proposal.points, proposal.run) == ("rebuild", 1, named)
    assert "solve" in proposal.builds
    # Solved again by the user while the question is open.
    shutil.rmtree(root / "store")
    shutil.copytree(store, root / "store")
    again = call.perform(solves, proposal)
    assert again.status == "refused"
    assert "still stored" in (again.message or "")
    assert started == []
    assert (solves.states(), _budget(root).spent_solves) == ((), 0)


def test_ver143_d_a_cleaned_run_is_solved_again_into_the_store(tube: Tube) -> None:
    root, solves = _budgeted(tube), ServerSolves(every_s=EVERY_S)
    run, _ = tube.run()
    tube.project.storage.clean(everything=True)
    named = run.relative_to(root).as_posix()
    call, proposal = _asked(root, "rebuild_run", run=named)
    assert call.perform(solves, proposal).status == "done"
    end = _ended(solves)
    assert (end.state, end.run) == ("finished", named), end
    assert tube.project.runs.state(run) == "solved"


def test_ver143_c_a_rebuild_whose_folder_holds_another_run_by_then_solves_nothing(
    tube: Tube, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Changed as the process starts, after the server's own look at the folder.
    root, solves = _budgeted(tube), ServerSolves(every_s=EVERY_S)
    run, _ = tube.run()
    tube.project.studies.set_value(TUBE, BIAS, 0.07)
    other, _ = tube.run()
    tube.project.storage.clean(everything=True)
    call, proposal = _asked(root, "rebuild_run", run=run.relative_to(root).as_posix())
    start = SolverProcess.start

    def replaced(process: SolverProcess) -> None:
        shutil.rmtree(run)
        shutil.copytree(other, run)
        start(process)

    monkeypatch.setattr(SolverProcess, "start", replaced)
    assert call.perform(solves, proposal).status == "done"
    end = _ended(solves)
    assert (end.state, end.stage) == ("failed", None), end
    assert "Another run stands" in (end.message or "")
    assert tube.project.runs.state(run) == "removed"


def _collects_one_point(request: RunRequest, events: Queue[RunEvent], cancel: EventType) -> None:
    _solves_one(request, events)
    assert request.plan is not None
    plan = Path(request.plan)
    collect(read_plan(plan), plan.parent)
    events.put(Finished(str(plan.parent)))


def test_ver143_d_a_sweep_that_ends_without_all_of_its_points_says_so(
    tube: Tube, planted: Callable[..., None]
) -> None:
    # It ends as finished, and the last point's word alone may be ok.
    planted(_collects_one_point)
    _swept(tube.project)
    _budgeted(tube)
    solves = ServerSolves(every_s=EVERY_S)
    solves.start(tube.project, propose(tube.project, "sweep", TUBE))
    end = _ended(solves)
    assert end.state == "finished"
    assert (end.message or "").startswith("1 of 3 points finished.")


def test_ver144_b_a_sweep_and_a_mesh_check_count_each_point_before_anyone_is_asked(
    tube: Tube, started: list[str]
) -> None:
    _swept(tube.project)
    for what, points in (("sweep", 3), ("mesh-check", 4)):
        root = _budgeted(tube, solves=points - 1)
        given = {"study": TUBE, "what": what}
        call = begin(root, "run_study", given, actor="a test")
        assert isinstance(call, Call)
        refused = call.propose()
        assert isinstance(refused, Outcome), what
        assert f"needs {points} solves" in (call.end(refused).message or "")
        _budgeted(tube, solves=points)
        _, proposal = _asked(root, "run_study", **given)
        assert proposal.points == points
        assert proposal.builds["solve"] == points
        words = proposal.words(_budget(root))
        assert f"{points} points" in words
        assert f"counts as {points} solves" in words
    assert started == []


def test_ver143_a_the_question_states_the_forecast_and_the_budget_and_the_command_runs_it(
    tube: Tube,
) -> None:
    root = _budgeted(tube, time_s=5400.0, solves=9)
    studies = tube.project.studies

    def question() -> tuple[Proposal, str]:
        proposal = propose(tube.project, "study", TUBE)
        return proposal, proposal.words(_budget(root))

    first, words = question()
    assert tuple(first.builds) == studies.preflight(TUBE).builds
    assert "There is no estimate of its time" in words
    assert "1 h 30 min and 9 solves left" in words
    assert first.command(_budget(root)).endswith(f"{TUBE} --time-limit 5400s")
    assert first.command().endswith(f"{TUBE} --time-limit <time>")
    tube.run()
    studies.set_value(TUBE, BIAS, 0.02)
    moved, words = question()
    timed = studies.preflight(TUBE).timed
    assert timed is not None
    assert moved.seconds == timed[0]
    assert moved.reuses
    assert "By the times of earlier runs" in words
    with pytest.raises(NanopnpError, match="holds no study"):
        propose(tube.project, "study", "absent")
