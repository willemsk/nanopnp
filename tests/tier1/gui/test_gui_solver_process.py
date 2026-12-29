"""VER-43: a real spawned solve, reporting and cancelling across the boundary."""

from __future__ import annotations

import contextlib
import json
import multiprocessing
import os
import signal
import subprocess
import sys
import threading
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from nanopnp.core.hashing import decode_floats
from nanopnp.gui import solver
from nanopnp.gui.processes import end_tree
from nanopnp.gui.run_model import RunModel
from nanopnp.gui.solver import (
    Cancelled,
    Failed,
    Finished,
    Iteration,
    Progress,
    RunEvent,
    Rung,
    RunRequest,
    SolverProcess,
    Stage,
    Started,
)
from nanopnp.gui.workbench import server
from nanopnp.gui.workbench.background import process_alive
from nanopnp.io.manifest import CASE_FILENAME, MANIFEST_FILENAME
from nanopnp.pipeline.run import RUN_RECORD_FILENAME, open_run
from nanopnp.sweep import run as sweep_run
from tests import REPOSITORY
from tests.gui.gui_server import until

if TYPE_CHECKING:
    from multiprocessing.queues import Queue
    from multiprocessing.synchronize import Event as EventType

TIMEOUT_S = 300.0
GRACE_S = 0.5
STARTED_WAIT_S = 60.0


def _settle(process: SolverProcess) -> tuple[RunEvent, ...]:
    # The run has ended once it posts its last event or its process exits; what it posted
    # before it exited stands in the queue once it has.
    found: list[RunEvent] = []

    def ended() -> bool:
        found.extend(process.drain())
        last = any(isinstance(event, (Finished, Failed, Cancelled)) for event in found)
        return last or process.ended

    until(ended, "the run's end", TIMEOUT_S)
    process.join(TIMEOUT_S)
    found.extend(process.drain())
    return tuple(found)


def test_fr27_a_spawned_run_reports_progress_and_finishes(
    cylindrical_pore_case: Path, tmp_path: Path
) -> None:
    store = tmp_path / "store"
    process = SolverProcess(RunRequest(case=str(cylindrical_pore_case), store=str(store)))
    process.start()
    events = _settle(process)

    assert isinstance(events[0], Started)
    assert any(isinstance(event, Stage) for event in events)
    assert any(isinstance(event, Progress) for event in events)
    finished = [event for event in events if isinstance(event, Finished)]
    assert finished, [type(event).__name__ for event in events]
    assert process.exit_code == 0

    stages = [event for event in events if isinstance(event, Stage)]
    assert [event.index for event in stages] == list(range(len(stages)))
    assert {event.total for event in stages} == {len(stages)}

    directory = Path(finished[0].directory)
    for name in (MANIFEST_FILENAME, CASE_FILENAME, RUN_RECORD_FILENAME):
        assert (directory / name).is_file(), name

    rungs = [event for event in events if isinstance(event, Rung)]
    steps = [event for event in events if isinstance(event, Iteration)]
    assert rungs, [type(event).__name__ for event in events]
    assert steps, "a real spawned solve reported no Newton step"
    assert [event.index for event in rungs] == list(range(len(rungs)))
    assert {event.total for event in rungs} == {len(rungs)}
    for step in steps:
        assert isinstance(step.residual, float)
        assert isinstance(step.update, float)
    manifest = decode_floats(
        json.loads((directory / MANIFEST_FILENAME).read_text(encoding="utf-8"))
    )
    recorded = {
        entry["rung"]: entry["newton"]
        for entry in manifest["solver"]["run"]["rungs"]
        if isinstance(entry["newton"], dict)
    }
    banded: dict[str, list[Iteration]] = {}
    current = ""
    for event in events:
        if isinstance(event, Rung):
            current = event.name
            banded[current] = []
        elif isinstance(event, Iteration):
            banded[current].append(event)
    reported = {name: taken for name, taken in banded.items() if taken}
    assert reported, "no rung reported a step"
    for name, taken in reported.items():
        assert taken[-1].residual == recorded[name]["residual"], name
        assert len(taken) == recorded[name]["iterations"], name

    model = RunModel()
    model.consume(events)
    assert model.state == "finished"
    assert model.fraction == 1.0
    run = open_run(directory)
    assert run.directory == directory
    assert run.stages
    record = json.loads((directory / RUN_RECORD_FILENAME).read_text(encoding="utf-8"))
    assert "current_A" in record["quantities"]
    switches = {deviation.path for deviation in run.manifest.deviations}
    assert "electrolyte.corrections.viscosity.model" in switches


def _record(case: Path, store: Path, threads: int) -> dict[str, object]:
    process = SolverProcess(RunRequest(case=str(case), store=str(store), threads=threads))
    process.start()
    events = _settle(process)
    finished = [event for event in events if isinstance(event, Finished)]
    # A run that ends otherwise names how: the child's exit status and its events but the steps.
    told = [event for event in events if not isinstance(event, (Iteration, Progress))]
    assert len(finished) == 1, (process.exit_code, told)
    record = json.loads((Path(finished[0].directory) / RUN_RECORD_FILENAME).read_text("utf-8"))
    assert isinstance(record, dict)
    return record


def test_fr25_a_run_records_its_thread_count_and_keys_as_at_one_thread(
    cylindrical_pore_case: Path, tmp_path: Path
) -> None:
    # A count that moved a key would split the cache by machine; one unrecorded hides a cause.
    two = _record(cylindrical_pore_case, tmp_path / "two", threads=2)
    assert two["threads"] == 2
    solve = open_run(Path(str(two["directory"]))).artefacts["solve"]
    assert solve.summary["threads"] == 2
    one = _record(cylindrical_pore_case, tmp_path / "one", threads=1)
    assert one["threads"] == 1
    assert one["artefacts"] == two["artefacts"]

    served = _record(cylindrical_pore_case, tmp_path / "two", threads=1)
    stages = served["stages"]
    assert isinstance(stages, list) and all(stage["cached"] for stage in stages)
    assert served["threads"] == 2, "a served solve states the count it was solved with"


def _deaf_to_its_cancel(request: RunRequest, events: Queue[RunEvent], cancel: EventType) -> None:
    # The child's own worker, held in its first step, which checks for no cancel, having started
    # a process of its own, whose id goes to the file the request names as its case. The worker
    # runs as it is, so a worker that never takes a group of its own leaves that process alive.
    def held(count: int = 1) -> dict[str, str]:
        started = subprocess.Popen(
            [sys.executable, "-c", "import threading; threading.Event().wait()"]
        )
        Path(request.case).write_text(str(started.pid), encoding="utf-8")
        threading.Event().wait()
        return {}

    sweep_run.pin_threads = held
    solver._worker(request, events, cancel)


def test_fr27_a_child_deaf_to_its_cancel_is_ended_whole_after_the_grace_and_reads_cancelled(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(solver, "_worker", _deaf_to_its_cancel)
    monkeypatch.setattr(solver, "CANCEL_GRACE_S", GRACE_S)
    told = tmp_path / "started.pid"
    process = SolverProcess(RunRequest(case=str(told)))
    process.start()
    started = 0
    try:
        until(
            lambda: told.is_file() and told.read_text(encoding="utf-8"), "the start", STARTED_WAIT_S
        )
        started = int(told.read_text(encoding="utf-8"))
        process.cancel()
        until(lambda: process.ended, "the child's end", STARTED_WAIT_S)
        until(lambda: not process_alive(started), "the end of what it started", STARTED_WAIT_S)
        events = process.drain()
        assert process.stopped
        assert isinstance(events[-1], Cancelled), events
        model = RunModel()
        model.consume(events)
        assert model.state == "cancelled"
    finally:
        # Ended whole whatever the test found: the child, and what it started with it.
        if process._process is not None:
            end_tree(process._process, STARTED_WAIT_S)


ASKED = 7
"""The exit code of a worker that heard its signal and ended what it had started itself."""


def _late_worker(told: str) -> None:
    # A --dev worker past its grace, whose own stop ends what it started, as it does its notebook
    # servers.
    started = subprocess.Popen([sys.executable, "-c", "import threading; threading.Event().wait()"])

    def stop(*_: object) -> None:
        started.kill()
        started.wait()
        os._exit(ASKED)

    signal.signal(signal.SIGTERM, stop)
    Path(told).write_text(str(started.pid), encoding="utf-8")
    threading.Event().wait()


def test_fr27_a_dev_worker_past_its_grace_leaves_nothing_it_started_running(
    tmp_path: Path,
) -> None:
    # On Windows a plain terminate ended the worker outright and left its notebook server running.
    told = tmp_path / "started.pid"
    worker = multiprocessing.get_context("spawn").Process(target=_late_worker, args=(str(told),))
    worker.start()
    started = 0
    try:
        until(
            lambda: told.is_file() and told.read_text(encoding="utf-8"), "the start", STARTED_WAIT_S
        )
        started = int(told.read_text(encoding="utf-8"))
        server._end_worker(worker)
        worker.join(STARTED_WAIT_S)
        until(lambda: not process_alive(started), "the end of what it started", STARTED_WAIT_S)
        if sys.platform != "win32":
            assert worker.exitcode == ASKED, "the worker was ended, and not asked to stop"
    finally:
        worker.kill()
        worker.join(STARTED_WAIT_S)
        if started and process_alive(started):
            _end_whole(started)


# A workbench holding a solve in its first step, as `_deaf_to_its_cancel` holds one; the child's
# process id goes to the second file named, and what the child starts names itself in the first.
HOLDER = """
import sys
import threading
from pathlib import Path

from nanopnp.gui import solver
from tests.tier1.gui.test_gui_solver_process import _deaf_to_its_cancel

solver._worker = _deaf_to_its_cancel
process = solver.SolverProcess(solver.RunRequest(case=sys.argv[1]))
process.start()
Path(sys.argv[2]).write_text(str(process._process.pid), encoding="utf-8")
threading.Event().wait()
"""


def _end_whole(pid: int) -> None:
    if sys.platform == "win32":
        subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], check=False, capture_output=True)
    else:
        # The group outlives its leader while a process it started runs; a process that leads
        # no group is killed alone.
        with contextlib.suppress(ProcessLookupError, PermissionError):
            os.killpg(pid, signal.SIGKILL)
        if process_alive(pid):
            with contextlib.suppress(ProcessLookupError, PermissionError):
                os.kill(pid, signal.SIGKILL)


def test_fr27_a_solve_whose_workbench_dies_ends_with_what_it_started(tmp_path: Path) -> None:
    told, child_file = tmp_path / "started.pid", tmp_path / "child.pid"
    holder = subprocess.Popen(
        [sys.executable, "-c", HOLDER, str(told), str(child_file)], cwd=REPOSITORY
    )
    child = started = 0
    try:
        until(
            lambda: told.is_file() and told.read_text(encoding="utf-8"), "the start", STARTED_WAIT_S
        )
        child = int(child_file.read_text(encoding="utf-8"))
        started = int(told.read_text(encoding="utf-8"))
        # Killed outright, as a closed terminal or a supervisor ends a workbench: no clean-up runs.
        holder.kill()
        holder.wait(STARTED_WAIT_S)
        until(lambda: not process_alive(child), "the solve's end", STARTED_WAIT_S)
        until(lambda: not process_alive(started), "the end of what it started", STARTED_WAIT_S)
    finally:
        holder.kill()
        holder.wait(STARTED_WAIT_S)
        if not child and child_file.is_file():
            child = int(child_file.read_text(encoding="utf-8") or 0)
        if not started and told.is_file():
            started = int(told.read_text(encoding="utf-8") or 0)
        # The child's group is ended even once the child has gone: what it started stays in it.
        if child:
            _end_whole(child)
        if started and process_alive(started):
            _end_whole(started)
