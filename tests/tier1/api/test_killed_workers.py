"""A sweep's worker processes: one pool serves its waves, and a killed worker's points run again."""

from __future__ import annotations

import multiprocessing
import os
import signal
import threading
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

import pytest

from nanopnp.api import sweep as api_sweep
from nanopnp.api.case import Case
from nanopnp.api.session import Session
from nanopnp.api.sweep import run_plan
from nanopnp.core.errors import EXIT_UNEXPECTED
from nanopnp.core.hashing import Canonicalisable
from nanopnp.io.store import Store
from nanopnp.sweep.collect import read_members
from nanopnp.sweep.document import loads_sweep
from nanopnp.sweep.plan import SweepPlan, build_plan, read_plan, write_plan
from nanopnp.sweep.run import MEMBERS_DIRNAME, MemberResult, pin_threads
from nanopnp.validation.charged_tube import write_charged_tube

UNSEEN_S = 120.0
"""How long a point stands beside a kill that is not seen, before it fails its test."""

_SWEEP = """
schema: nanopnp/sweep/v0.5
name: killed
base: {base}
axes:
  - {{name: bias, path: boundary_conditions.bias_V, values: [0.0, 0.02, 0.04]}}
  - {{name: salt, path: electrolyte.concentration_M, values: [0.1, 0.2, 0.4]}}
"""


def _kill_self() -> None:
    # As the operating system ends a process when memory runs out; Windows has no SIGKILL, and
    # ends the process at once for SIGTERM.
    os.kill(os.getpid(), getattr(signal, "SIGKILL", signal.SIGTERM))


def _tries(directory: Path, index: int) -> int:
    try:
        return len((directory / f"attempts-{index}").read_text(encoding="utf-8").splitlines())
    except FileNotFoundError:
        return 0


def _solved(arguments: tuple[str, int, Store, str]) -> dict[str, Canonicalisable]:
    # A point without its solve, which writes one line per attempt. ``once`` and ``always`` name
    # the points whose worker is killed on the first attempt, and on every one. ``beside`` names a
    # point that stands until each of ``once`` has started again: one that runs beside them then
    # still runs as they are killed.
    plan_path, index, _, directory = arguments
    point = read_plan(Path(plan_path)).point(index)
    attempts = Path(directory) / f"attempts-{index}"
    with attempts.open("a", encoding="utf-8") as handle:
        handle.write(f"{os.getpid()}\n")
    times = len(attempts.read_text(encoding="utf-8").splitlines())
    for name, last in (("once", 1), ("always", times)):
        listed = (Path(directory) / name).read_text(encoding="utf-8").split()
        if str(index) in listed and times <= last:
            _kill_self()
    if str(index) in (Path(directory) / "beside").read_text(encoding="utf-8").split():
        again = (Path(directory) / "once").read_text(encoding="utf-8").split()
        if any(_tries(Path(directory), int(each)) < 2 for each in again):
            # Ended with the pool. A kill seen only once this point ends must not pass, nor stall.
            threading.Event().wait(UNSEEN_S)
            raise AssertionError("the kill beside this point was not seen")
    member = MemberResult(
        index=index,
        point_id=point.point_id,
        assignments=dict(point.assignments),
        wave=point.wave,
        status="ok",
        quantities={"current_A": 1e-12 * index},
    )
    member.write(Path(directory) / MEMBERS_DIRNAME)
    return member.row()


def _planned(tmp_path: Path, *, once: str = "", always: str = "") -> tuple[SweepPlan, Path]:
    case = write_charged_tube(tmp_path / "source")
    text = _SWEEP.format(base=case.as_posix())
    plan = build_plan(loads_sweep(text), base=Case.load(case), check_meshes=False)
    directory = tmp_path / "sweep"
    directory.mkdir()
    write_plan(plan, directory)
    (directory / "once").write_text(once, encoding="utf-8")
    (directory / "always").write_text(always, encoding="utf-8")
    (directory / "beside").write_text("", encoding="utf-8")
    return plan, directory


def test_qr06_one_pool_of_spawned_pinned_workers_serves_every_wave(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A pool made for each wave imports the package again in each worker, about a second apiece.
    made: list[dict[str, Any]] = []

    class Recorded(ProcessPoolExecutor):
        def __init__(self, *args: Any, **given: Any) -> None:  # noqa: ANN401
            made.append(given)
            super().__init__(*args, **given)

    monkeypatch.setattr(api_sweep, "ProcessPoolExecutor", Recorded)
    monkeypatch.setattr(api_sweep, "_worker", _solved)
    plan, directory = _planned(tmp_path)
    assert len({point.wave for point in plan.points}) > 2

    members = run_plan(plan, directory, session=Session(Store(tmp_path / "store")), workers=2)
    assert [member.status for member in members] == ["ok"] * len(plan.points)
    (pool,) = made
    # A forked worker holds a NumPy already imported, on which the pinned thread counts do nothing.
    assert pool["mp_context"].get_start_method() == "spawn"
    assert pool["initializer"] is pin_threads
    processes = {
        (directory / f"attempts-{point.index}").read_text(encoding="utf-8") for point in plan.points
    }
    assert len(processes) <= 2


def test_fr24_a_killed_workers_points_run_again_alone_and_the_sweep_goes_on(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    # The sweep waited for ever on the point, with no message.
    monkeypatch.setattr(api_sweep, "_worker", _solved)
    plan, directory = _planned(tmp_path)
    middle = next(point.index for point in plan.points if point.wave == 1)
    wide = [point.index for point in plan.points if point.wave == 2]
    assert len(wide) == 3
    (directory / "once").write_text(f"{wide[0]}", encoding="utf-8")
    (directory / "always").write_text(f"{middle}", encoding="utf-8")
    (directory / "beside").write_text(f"{wide[1]}", encoding="utf-8")

    members = run_plan(plan, directory, session=Session(Store(tmp_path / "store")), workers=2)
    assert [member.index for member in members] == [point.index for point in plan.points]
    failed = members[middle]
    assert (failed.status, failed.exit_class) == ("failed", EXIT_UNEXPECTED)
    assert failed.quantities is None
    assert "memory" in str(failed.error) and "--workers" in str(failed.error)
    assert all(member.status == "ok" for member in members if member.index != middle)
    # The record is on the disk too, so that a collection of the files finds the same.
    assert read_members(directory) == members

    tries = {point.index: _tries(directory, point.index) for point in plan.points}
    assert tries[middle] == 2
    assert tries[wide[0]] == 2
    # Handed out one to a worker, no point waits in a queue to be interrupted with them: beside
    # each point killed at most the one other running then ran again.
    assert sum(tries.values()) <= len(plan.points) + 4
    assert tries[wide[2]] == 1
    assert f"was killed while point {wide[0]} (" in caplog.text
    assert f"was killed while point {wide[2]} (" not in caplog.text
    assert not multiprocessing.active_children()


def test_fr24_a_worker_killed_while_it_holds_no_point_costs_no_point(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The pool then refuses the next point as it is handed over, which ended the whole sweep.
    monkeypatch.setattr(api_sweep, "_worker", _solved)
    plan, directory = _planned(tmp_path)
    workers = api_sweep._Workers(
        plan, directory, 2, api_sweep._Hooks(lambda each: each, *[None] * 3)
    )
    session = Session(Store(tmp_path / "store"))
    try:
        first = workers._alone(0, session)
        assert first is not None and first.status == "ok"
        watcher = workers._pool._executor_manager_thread
        for process in list(workers._pool._processes.values()):
            process.kill()
        watcher.join(60.0)
        assert not watcher.is_alive()
        second = workers._alone(1, session)
        assert second is not None and second.status == "ok"
    finally:
        workers.stop()


def test_fr24_an_interrupted_parallel_sweep_leaves_no_worker_running(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A pool that waits for its workers kept solving after the sweep was cancelled.
    monkeypatch.setattr(api_sweep, "_worker", _solved)
    plan, directory = _planned(tmp_path)

    def cancelled(*_: object, **__: object) -> None:
        assert multiprocessing.active_children()
        raise KeyboardInterrupt

    monkeypatch.setattr(api_sweep, "member_from_row", cancelled)
    with pytest.raises(KeyboardInterrupt):
        run_plan(plan, directory, session=Session(Store(tmp_path / "store")), workers=2)
    assert not multiprocessing.active_children()
