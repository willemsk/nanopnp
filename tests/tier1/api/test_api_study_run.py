"""A study, its sweep and its mesh check run apart: the limit, and what was agreed (VER-135)."""

from __future__ import annotations

import logging
import multiprocessing
import os
import shutil
import subprocess
import sys
import threading
import time
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import TYPE_CHECKING, cast

import pytest

from nanopnp import Project
from nanopnp.api import solver
from nanopnp.api.processes import own_group
from nanopnp.api.project import running
from nanopnp.api.project.runs.read import _finer_points
from nanopnp.api.solver import (
    EventCancel,
    Finished,
    Progress,
    RunEvent,
    RunRequest,
    SolverProcess,
    Stage,
    Started,
)
from nanopnp.api.sweep import BASE_FILENAME, plan_mesh_error
from nanopnp.core.errors import EXIT_CANCELLED, EXIT_CASE, EXIT_OK, EXIT_UNEXPECTED
from nanopnp.core.hashing import Canonicalisable
from nanopnp.core.stages import CancelFlag, Cancelled
from nanopnp.io.runs import read_record
from nanopnp.pipeline.case import resolve
from nanopnp.sweep.collect import DATASET_FILENAME, read_dataset
from nanopnp.sweep.plan import read_plan
from nanopnp.sweep.run import MEMBERS_DIRNAME, MemberResult
from tests.tier1.api.test_project_preflight import BIAS, SCALE, TUBE, Tube, tube

if TYPE_CHECKING:
    from multiprocessing.queues import Queue
    from multiprocessing.synchronize import Event as EventType

__all__ = ["tube"]

GRACE_S = 0.5
"""The grace of a planted worker that never ends, so that it is ended soon."""
AMPLE_S = 120.0
"""A wait that no test uses up, so that a slow machine ends no child before its own word."""
LIMIT_S = 60.0
LATE = "0123456789ab"
"""The run folder that a planted worker writes after its cancel."""


class _Clock:
    # A clock that stands until a test moves it past the limit.
    def __init__(self) -> None:
        self.now = 1000.0

    def __call__(self) -> float:
        return self.now

    def pass_the_limit(self) -> None:
        self.now += 2.0 * LIMIT_S


def _held_in_its_solve(request: RunRequest, events: Queue[RunEvent], cancel: EventType) -> None:
    own_group()
    events.put(Started(request.case, request.store))
    events.put(Stage("solve", 3, 6))
    threading.Event().wait()


def _finishes_after_its_cancel(
    request: RunRequest, events: Queue[RunEvent], cancel: EventType
) -> None:
    own_group()
    events.put(Started(request.case, request.store))
    events.put(Stage("solve", 3, 6))
    cancel.wait()
    assert request.runs is not None
    directory = Path(request.runs) / TUBE / LATE
    replaced = directory.is_dir()
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "written").write_text("late", encoding="utf-8")
    events.put(Finished(str(directory), replaced=replaced))


def _rebuilds_after_its_cancel(
    request: RunRequest, events: Queue[RunEvent], cancel: EventType
) -> None:
    # The real rebuild, which reads another cancel than the one that it was given.
    own_group()
    events.put(Started(request.case, request.store))
    events.put(Stage("solve", 3, 6))
    assert cancel.wait(AMPLE_S), "the cancel never reached the child"
    events.put(solver._rebuilt(request, events, EventCancel(multiprocessing.Event())))


class _HeldAfterAPoint:
    # A child's events: once a point's end is posted, the child stands until its cancel is set.
    def __init__(self, events: Queue[RunEvent], cancel: EventType) -> None:
        self._events = events
        self._cancel = cancel

    def put(self, event: RunEvent) -> None:
        self._events.put(event)
        if isinstance(event, Progress):
            assert self._cancel.wait(AMPLE_S), "the cancel never reached the child"


def _sweeps_up_to_its_cancel(
    request: RunRequest, events: Queue[RunEvent], cancel: EventType
) -> None:
    # The real worker, which only the parent's module has replaced.
    held = cast("Queue[RunEvent]", _HeldAfterAPoint(events, cancel))
    solver._worker(request, held, cancel)


def _solves_one_point(request: RunRequest, events: Queue[RunEvent], cancel: EventType) -> None:
    _solves_one(request, events)
    threading.Event().wait()


def _dies_after_one_point(request: RunRequest, events: Queue[RunEvent], cancel: EventType) -> None:
    # As one killed for want of memory: it says nothing more.
    _solves_one(request, events)
    os._exit(9)


def _solves_one(request: RunRequest, events: Queue[RunEvent]) -> None:
    own_group()
    events.put(Started(request.case, request.store))
    assert request.plan is not None and request.index is None
    point = read_plan(Path(request.plan)).point(0)
    member = MemberResult(
        index=0,
        point_id=point.point_id,
        assignments=dict(point.assignments),
        wave=point.wave,
        status="ok",
        quantities={"current_A": 1e-12},
    )
    member.write(Path(request.plan).parent / MEMBERS_DIRNAME)
    events.put(Progress(1 / 3, "point 1 of 3: ok"))


@pytest.fixture
def planted(monkeypatch: pytest.MonkeyPatch) -> Callable[..., None]:
    def plant(worker: Callable[..., None], *, grace_s: float = GRACE_S) -> None:
        monkeypatch.setattr(solver, "_worker", worker)
        monkeypatch.setattr(solver, "CANCEL_GRACE_S", grace_s)

    return plant


def _swept(
    project: Project, *, path: str = BIAS, values: Sequence[float] = (0.0, 0.02, 0.04)
) -> None:
    (project.root / "sweeps").mkdir(exist_ok=True)
    (project.root / "sweeps" / f"{TUBE}.sweep.yaml").write_text(
        f"schema: nanopnp/sweep/v0.5\nname: {TUBE}\nbase: ../studies/{TUBE}.yaml\n"
        f"axes:\n  - {{name: swept, path: {path}, values: {list(values)}}}\n",
        encoding="utf-8",
    )


def _files(root: Path) -> dict[Path, int]:
    return {path: path.stat().st_mtime_ns for path in root.rglob("*")}


def _statuses(directory: Path | None) -> list[Canonicalisable]:
    assert directory is not None
    return [row["status"] for row in read_dataset(directory).summary["rows"]]


@pytest.mark.ci
def test_ver135_c_a_study_run_apart_names_the_artefacts_of_one_run_in_this_process(
    tube: Tube, caplog: pytest.LogCaptureFixture
) -> None:
    # A process given another store or case than the study's own solves something else in silence.
    caplog.set_level(logging.INFO)
    events: list[RunEvent] = []
    outcome = tube.project.studies.run(TUBE, on_event=events.append)
    assert (outcome.state, outcome.exit_code, outcome.refusal) == ("finished", EXIT_OK, None)
    assert not outcome.limit_reached
    assert outcome.seconds > 0.0
    assert isinstance(events[0], Started)
    assert outcome.directory is not None
    assert tube.project.runs.of(TUBE) == (outcome.directory,)
    # What the solve logs was lost with its process, so a log of it held no rung and no step.
    solved = [record for record in caplog.records if record.process != os.getpid()]
    assert any(record.levelno == logging.INFO for record in solved)

    apart = read_record(outcome.directory)
    assert not any(stage.cached for stage in apart.stages)
    # In the same folder, whose path a case's key holds, with nothing left of the first run.
    for folder in ("store", "runs"):
        shutil.rmtree(tube.project.root / folder)
    _, here = tube.run()
    assert not any(stage.cached for stage in here.stages)
    assert {name: held.hash for name, held in apart.artefacts.items()} == {
        name: held.hash for name, held in here.artefacts.items()
    }


@pytest.mark.parametrize("ended_by", ["limit", "cancel"])
def test_ver135_d_a_solve_that_never_ends_is_ended_at_the_limit_and_leaves_no_run(
    tube: Tube, planted: Callable[..., None], ended_by: str
) -> None:
    # A limit that only sets the cancel waits for a factorisation that checks for none.
    planted(_held_in_its_solve)
    clock, flag = _Clock(), CancelFlag()
    seen: list[float] = []

    def on_event(event: RunEvent) -> None:
        if isinstance(event, Stage):
            seen.append(time.monotonic())
            if ended_by == "limit":
                clock.pass_the_limit()
            else:
                flag.cancel()

    outcome = tube.project.studies.run(
        TUBE, time_limit_s=LIMIT_S, cancel=flag, on_event=on_event, clock=clock
    )
    took = time.monotonic() - seen[0]
    assert (outcome.state, outcome.exit_code) == ("cancelled", EXIT_CANCELLED)
    assert outcome.limit_reached is (ended_by == "limit")
    assert outcome.directory is None
    assert GRACE_S <= took < GRACE_S + 2.0 * solver.STOP_S
    assert not multiprocessing.active_children()
    assert tube.project.runs.of(TUBE) == ()


@pytest.mark.parametrize("before", ["", "started", "limit"], ids=["none", "earlier", "meanwhile"])
def test_ver135_d_a_run_that_finishes_after_the_limit_is_cancelled_and_leaves_no_run_of_its_own(
    tube: Tube, planted: Callable[..., None], before: str
) -> None:
    # One limit would give two outcomes by chance; and a study run again writes into the folder of
    # its earlier run, or of one that another program finished meanwhile: results the user has.
    planted(_finishes_after_its_cancel, grace_s=AMPLE_S)
    folder = tube.project.root / "runs" / TUBE / LATE
    if before == "started":
        folder.mkdir(parents=True)
    clock = _Clock()
    events: list[RunEvent] = []

    def on_event(event: RunEvent) -> None:
        events.append(event)
        if isinstance(event, Stage):
            if before == "limit":
                folder.mkdir(parents=True)
            clock.pass_the_limit()

    outcome = tube.project.studies.run(TUBE, time_limit_s=LIMIT_S, on_event=on_event, clock=clock)
    assert (outcome.state, outcome.exit_code) == ("cancelled", EXIT_CANCELLED)
    assert outcome.limit_reached
    assert outcome.directory is None
    # One ended after its grace wrote nothing, and would pass the rest.
    assert isinstance(events[-1], Finished)
    assert folder.is_dir() is bool(before)


def test_ver135_d_a_run_cancelled_as_its_last_stage_ends_writes_no_run_directory(
    tube: Tube,
) -> None:
    # Nothing read the cancel once the last stage had ended, so a run at its limit could be ended
    # with part of its directory written, which no one reports.
    session, case = tube.project.session(), tube.project.studies.case(TUBE)
    flag = CancelFlag()

    def on_artefact(name: str, *_: object) -> None:
        if name == "report":
            flag.cancel()

    with pytest.raises(Cancelled):
        session.run(case, cancel=flag, on_artefact=on_artefact)
    assert flag.cancelled()
    assert not list(tube.project.root.glob("runs/*/*"))
    # What tells the folder of an earlier run from one that the run made.
    assert [session.run(case).replaced for _ in range(2)] == [False, True]


def test_ver135_d_a_run_that_finishes_after_a_cancel_of_the_users_stands(
    tube: Tube, planted: Callable[..., None]
) -> None:
    planted(_finishes_after_its_cancel, grace_s=AMPLE_S)
    flag = CancelFlag()

    def on_event(event: RunEvent) -> None:
        if isinstance(event, Stage):
            flag.cancel()

    outcome = tube.project.studies.run(
        TUBE, time_limit_s=LIMIT_S, cancel=flag, on_event=on_event, clock=_Clock()
    )
    assert (outcome.state, outcome.exit_code) == ("finished", EXIT_OK)
    assert not outcome.limit_reached
    assert outcome.directory == tube.project.root / "runs" / TUBE / LATE


def test_ver135_d_the_limit_counts_from_the_start_that_the_caller_took(
    tube: Tube, planted: Callable[..., None], monkeypatch: pytest.MonkeyPatch
) -> None:
    # A limit counted from this call alone forgives a command the time it took to open the project.
    # And a child ended while it still imports leads no group: a signal sent to the group alone
    # reached nothing, and the end waited out STOP_S.
    planted(_held_in_its_solve)
    monkeypatch.setattr(solver, "STOP_S", AMPLE_S)
    clock = _Clock()
    began = time.monotonic()
    outcome = tube.project.studies.run(
        TUBE, time_limit_s=LIMIT_S, started=clock() - 2.0 * LIMIT_S, clock=clock
    )
    assert time.monotonic() - began < AMPLE_S
    assert outcome.limit_reached
    assert outcome.seconds == 2.0 * LIMIT_S


@pytest.mark.parametrize("what", ["sweep", "mesh-check"])
def test_ver135_d_a_limit_reached_while_points_are_planned_starts_nothing_and_writes_nothing(
    tube: Tube, monkeypatch: pytest.MonkeyPatch, what: running.RunKind
) -> None:
    # Planning a large sweep takes minutes in this process, where no child's end could stop it.
    def started(*_: object, **__: object) -> None:
        raise AssertionError("a process was started")

    monkeypatch.setattr(running, "follow_solve", started)
    _swept(tube.project)
    before = _files(tube.project.root)
    ticks = iter([0.0])
    outcome = tube.project.studies.run(
        TUBE, what=what, time_limit_s=LIMIT_S, clock=lambda: next(ticks, 2.0 * LIMIT_S)
    )
    assert (outcome.state, outcome.exit_code) == ("cancelled", EXIT_CANCELLED)
    assert outcome.limit_reached
    assert outcome.directory is None
    assert _files(tube.project.root) == before


def test_ver135_e_a_sweep_ended_at_its_limit_keeps_the_point_that_finished(
    tube: Tube, planted: Callable[..., None]
) -> None:
    # The process ended after its grace collects nothing, so the finished points were in no dataset.
    planted(_solves_one_point)
    _swept(tube.project)
    clock = _Clock()

    def on_event(event: RunEvent) -> None:
        if isinstance(event, Progress):
            clock.pass_the_limit()

    outcome = tube.project.studies.run(
        TUBE, what="sweep", time_limit_s=LIMIT_S, on_event=on_event, clock=clock
    )
    assert (outcome.state, outcome.limit_reached) == ("cancelled", True)
    assert _statuses(outcome.directory) == ["ok", "not_dispatched", "not_dispatched"]


def test_ver135_e_a_sweep_whose_process_dies_keeps_the_point_that_finished(
    tube: Tube, planted: Callable[..., None]
) -> None:
    # The points solved before the computer ran out of memory were in no dataset.
    planted(_dies_after_one_point)
    _swept(tube.project)
    outcome = tube.project.studies.run(TUBE, what="sweep")
    assert (outcome.state, outcome.exit_code) == ("failed", EXIT_UNEXPECTED)
    assert _statuses(outcome.directory) == ["ok", "not_dispatched", "not_dispatched"]


def test_ver135_c_a_refused_study_or_sweep_is_a_failed_outcome_with_its_exit_code(
    tube: Tube,
) -> None:
    # One raised from the planning and one returned from the process would need two ways to read.
    outcome = tube.project.studies.run(TUBE, what="sweep")
    assert (outcome.state, outcome.exit_code) == ("failed", EXIT_CASE)
    assert outcome.refusal is not None
    assert "has no sweep" in outcome.refusal.message
    for name in ("absent", "../no-name"):
        absent = tube.project.studies.run(name)
        assert (absent.state, absent.exit_code) == ("failed", EXIT_CASE)


def test_ver135_f_the_mesh_check_plans_four_meshes_the_studys_own_first_and_writes_nothing(
    tube: Tube,
) -> None:
    # A ladder that starts on another mesh than the study's estimates the error of other numbers.
    tube.project.studies.set_value(TUBE, SCALE, 6.0)
    before = _files(tube.project.root)
    planned = tube.project.studies.plan_mesh_check(TUBE)
    assert _files(tube.project.root) == before
    assert planned.directory.parent == tube.project.root / "sweeps"
    assert [point.assignments[SCALE] for point in planned.plan.points] == [
        6.0,
        6.0 / 1.5,
        6.0 / 1.5**2,
        6.0 / 1.5**3,
    ]
    assert planned.plan.ladders == ((0, 1, 2, 3),)


def test_ver135_f_a_mesh_check_leaves_the_other_outputs_of_a_sweep_out(tube: Tube) -> None:
    # Such an output reads several biases, and the ladder of a study that asks for one was refused.
    studies, session = tube.project.studies, tube.project.session()
    case = studies.case(TUBE)
    alone = studies.plan_mesh_check(TUBE).plan
    wanted = ["fields", "rectification", "reversal_crossing"]
    studies.set_value(TUBE, "outputs", wanted)
    checked = studies.plan_mesh_check(TUBE).plan
    assert (checked.rectification, checked.crossing, checked.mesh_error) == (False, False, True)
    assert checked.hash == alone.hash, "the same solves as without them"
    library = plan_mesh_error(case.with_(outputs=wanted), session=session, write=False).plan
    assert library.hash == plan_mesh_error(case, session=session, write=False).plan.hash
    assert library.ladders == ((0, 1, 2, 3),)


def test_ver135_f_a_written_ladder_counts_its_point_on_the_studys_own_mesh(tube: Tube) -> None:
    # A ladder of the user's own may start at a coarser mesh, whose short times stood for the
    # study's.
    tube.project.studies.set_value(TUBE, SCALE, 6.0)
    tube.project.studies.set_value(TUBE, "outputs", ["fields", "mesh_error"])
    _swept(tube.project, path=SCALE, values=[12.0, 6.0, 4.0])
    planned = tube.project.studies.plan_sweep(TUBE)
    assert planned.plan.ladders == ((0, 1, 2),)
    assert _finer_points(planned.write()) == {0, 2}


@pytest.mark.ci
def test_ver135_e_a_studys_sweep_runs_whole_in_one_process(
    tube: Tube, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Python lets a daemon process start no process of its own, so a pool in it would fail.
    _swept(tube.project)
    studies = tube.project.studies
    planned = studies.plan_sweep(TUBE)
    flag = CancelFlag()
    events: list[RunEvent] = []

    def on_event(event: RunEvent) -> None:
        events.append(event)
        if isinstance(event, Progress):
            flag.cancel()

    # A child that went on would be inside another point, or done, when it read the cancel.
    with monkeypatch.context() as patched:
        patched.setattr(solver, "_worker", _sweeps_up_to_its_cancel)
        patched.setattr(solver, "CANCEL_GRACE_S", AMPLE_S)
        stopped = studies.run(TUBE, what="sweep", cancel=flag, on_event=on_event)
    assert stopped.state == "cancelled"
    # The child's own word: one ended after its grace names no point.
    assert isinstance(events[-1], solver.Cancelled)
    assert "after 1 of its 3 points" in events[-1].where
    assert stopped.directory == planned.directory
    assert _statuses(stopped.directory) == ["ok", "not_dispatched", "not_dispatched"]

    outcome = studies.run(TUBE, what="sweep")
    assert (outcome.state, outcome.exit_code) == ("finished", EXIT_OK)
    assert outcome.directory == planned.directory
    assert _statuses(outcome.directory) == ["ok", "ok", "ok"]
    assert studies.sweep_estimate(TUBE, planned).seconds == 0.0


@pytest.mark.ci
def test_ver135_f_a_mesh_check_leaves_its_finer_meshes_out_of_the_studys_times(tube: Tube) -> None:
    # The finer meshes take many times longer, and raised every estimate of the study's sweep.
    studies, runs = tube.project.studies, tube.project.runs
    tube.run()
    before = runs.stage_times(TUBE)
    # Nor do the times of the study's mesh stand for the finer ones'.
    foreseen = studies.sweep_estimate(TUBE, studies.plan_mesh_check(TUBE))
    assert foreseen.seconds is None
    assert "solve" in foreseen.untimed
    outcome = studies.run(TUBE, what="mesh-check")
    assert outcome.state == "finished"
    assert _statuses(outcome.directory) == ["ok"] * 4
    assert outcome.directory in runs.sweeps(TUBE)
    assert runs.stage_times(TUBE).runs == before.runs + 1


def test_ver135_c_a_script_with_no_main_guard_is_told_of_it(tube: Tube, tmp_path: Path) -> None:
    # The process ended with no word, which reads as a crash of the solver.
    script = tmp_path / "script.py"
    script.write_text(
        "import sys\n"
        "from nanopnp import Project\n"
        f"outcome = Project.open(sys.argv[1]).studies.run({TUBE!r})\n"
        "print(outcome.state, outcome.exit_code, outcome.refusal.message)\n",
        encoding="utf-8",
    )
    told = subprocess.run(
        [sys.executable, str(script), str(tube.project.root)],
        capture_output=True,
        text=True,
        check=True,
        timeout=120.0,
    )
    assert told.stdout.startswith(f"failed {EXIT_UNEXPECTED} ")
    assert '`if __name__ == "__main__":`' in told.stdout


def _change_a_value(tube: Tube) -> None:
    tube.project.studies.set_value(TUBE, BIAS, 0.07)


def _change_an_input_files_bytes(tube: Tube) -> None:
    file = resolve(tube.project.studies.case(TUBE)).pqr
    assert file is not None and file.path is not None
    file.path.write_bytes(file.path.read_bytes() + b"REMARK moved\n")


KINDS: tuple[running.RunKind, ...] = ("study", "sweep", "mesh-check")


@pytest.mark.parametrize(
    ("what", "change"),
    [
        ("study", _change_a_value),
        ("study", _change_an_input_files_bytes),
        ("sweep", _change_a_value),
        ("sweep", _change_an_input_files_bytes),
        ("mesh-check", _change_a_value),
        ("mesh-check", _change_an_input_files_bytes),
    ],
)
def test_ver143_c_a_study_changed_as_its_process_starts_is_refused_and_nothing_is_solved(
    tube: Tube,
    monkeypatch: pytest.MonkeyPatch,
    what: running.RunKind,
    change: Callable[[Tube], None],
) -> None:
    # Read by the parent alone, a study changed in the seconds in which the process starts was
    # solved under a yes that was given for another.
    _swept(tube.project)
    agreed = tube.project.studies.agreed_key(TUBE, what)
    start = SolverProcess.start
    started: list[RunRequest] = []

    def changed(process: SolverProcess) -> None:
        started.append(process.request)
        change(tube)
        start(process)

    monkeypatch.setattr(SolverProcess, "start", changed)
    events: list[RunEvent] = []
    outcome = tube.project.studies.run(TUBE, what=what, agreed=agreed, on_event=events.append)
    assert len(started) == 1
    if what == "mesh-check":
        # The plan reads this copy, in which the change is not.
        assert started[0].plan is not None
        assert (Path(started[0].plan).parent / BASE_FILENAME).is_file()
    assert (outcome.state, outcome.exit_code) == ("failed", EXIT_CASE)
    assert outcome.refusal is not None
    assert outcome.refusal.kind == "StudyChangedError", outcome.refusal
    assert outcome.directory is None
    assert not any(isinstance(event, Stage) for event in events)
    assert not list(tube.project.root.glob("runs/*/*"))
    assert not list(tube.project.root.glob(f"sweeps/*/{DATASET_FILENAME}"))


@pytest.mark.parametrize("what", ["sweep", "mesh-check"])
def test_ver143_c_a_study_changed_before_its_points_are_planned_starts_and_writes_nothing(
    tube: Tube, monkeypatch: pytest.MonkeyPatch, what: running.RunKind
) -> None:
    def started(*_: object, **__: object) -> None:
        raise AssertionError("a process was started")

    monkeypatch.setattr(running, "follow_solve", started)
    _swept(tube.project)
    agreed = tube.project.studies.agreed_key(TUBE, what)
    _change_a_value(tube)
    before = _files(tube.project.root)
    outcome = tube.project.studies.run(TUBE, what=what, agreed=agreed)
    assert outcome.refusal is not None
    assert outcome.refusal.kind == "StudyChangedError"
    assert _files(tube.project.root) == before


@pytest.mark.parametrize("what", KINDS)
def test_ver143_c_a_study_that_is_as_it_was_agreed_to_goes_on_to_its_stages(
    tube: Tube, what: running.RunKind
) -> None:
    # A key that differs between two programs would refuse every run that a user said yes to.
    _swept(tube.project)
    agreed = tube.project.studies.agreed_key(TUBE, what)
    flag = CancelFlag()
    stages: list[str] = []

    def on_event(event: RunEvent) -> None:
        if isinstance(event, Stage):
            stages.append(event.name)
            flag.cancel()

    outcome = tube.project.studies.run(
        TUBE, what=what, agreed=agreed, cancel=flag, on_event=on_event
    )
    assert outcome.refusal is None, outcome.refusal
    assert stages


def test_ver143_c_a_studys_key_moves_with_what_it_solves_and_not_with_what_the_store_holds(
    tube: Tube,
) -> None:
    # A key over the stages' hashes changes as another run builds a mesh that the two share.
    studies = tube.project.studies
    _swept(tube.project)
    studies.clone(TUBE, "other")
    studies.set_value("other", BIAS, 0.05)
    before = {what: studies.agreed_key(TUBE, what) for what in KINDS}
    assert before["study"] == before["mesh-check"] != before["sweep"]
    assert studies.agreed_key("other") != before["study"]
    builds = studies.preflight(TUBE).builds
    tube.project.session().run(studies.case("other"))
    assert len(studies.preflight(TUBE).builds) < len(builds), "the two share no stage"
    assert {what: studies.agreed_key(TUBE, what) for what in KINDS} == before
    _change_an_input_files_bytes(tube)
    moved = {what: studies.agreed_key(TUBE, what) for what in KINDS}
    assert all(moved[what] != before[what] for what in KINDS)


def test_ver144_c_a_rebuild_that_finishes_after_the_limit_leaves_the_runs_folder_as_it_was(
    tube: Tube, planted: Callable[..., None]
) -> None:
    # A run's folder is removed where its run made it after the limit. A rebuild's is the user's.
    run, _ = tube.run()
    tube.project.storage.clean(everything=True)
    assert tube.project.runs.state(run) == "removed"
    stood = {path: path.read_bytes() for path in run.rglob("*") if path.is_file()}
    planted(_rebuilds_after_its_cancel, grace_s=AMPLE_S)
    clock = _Clock()
    events: list[RunEvent] = []

    def on_event(event: RunEvent) -> None:
        events.append(event)
        if isinstance(event, Stage):
            clock.pass_the_limit()

    outcome = tube.project.runs.rebuild_apart(
        run, time_limit_s=LIMIT_S, on_event=on_event, clock=clock
    )
    assert (outcome.state, outcome.limit_reached) == ("cancelled", True)
    assert outcome.directory is None
    # One that was ended, or refused, would leave the folder too.
    assert events[-1] == Finished(str(run), replaced=True)
    assert {path: path.read_bytes() for path in run.rglob("*") if path.is_file()} == stood
    assert tube.project.runs.state(run) == "solved"
