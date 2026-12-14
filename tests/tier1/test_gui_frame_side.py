"""The frame's Python side on the charged tube, no browser: each project's queue, the kept reads."""

from __future__ import annotations

import asyncio
import threading
from collections.abc import Callable
from contextlib import suppress
from pathlib import Path

import pytest

from nanopnp.api.project import Project
from nanopnp.gui.run_model import RunModel
from nanopnp.gui.solver import Rung, Stage, Started
from nanopnp.gui.web import builds
from nanopnp.gui.web.continuum import ContinuumModel
from nanopnp.gui.web.queue import Entry, Queue
from nanopnp.gui.web.runs import queue_run
from nanopnp.gui.web.states import boot
from nanopnp.gui.web.study import StudyModel, listed_runs
from nanopnp.gui.workbench import frame
from nanopnp.gui.workbench import opened as opened_module
from nanopnp.gui.workbench.events import Events
from nanopnp.gui.workbench.frame import FrameSide
from nanopnp.gui.workbench.interface import Context
from nanopnp.gui.workbench.opened import Opened, pump


def _idle() -> None:
    # An entry's start that runs nothing: the entry stays running until it is set otherwise.
    return None


def _context(opened: Opened) -> Context:
    return Context(project=opened.project)


@pytest.fixture
def opened(tmp_path: Path) -> Opened:
    return Opened(boot("charged-tube", tmp_path / "work"))


def test_ver110_d_each_project_keeps_its_queue_and_solves_at_once_caps_them_together(
    opened: Opened, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A switch that carried one queue over every project, a pump that ticked the open project's
    # alone, or a cap counted per queue would lose or overrun a project's builds.
    first = opened.bench.queue
    root = opened.bench.project.root if opened.bench.project is not None else None
    for label in ("a1", "a2"):
        first.add(label, start=_idle)
    second = Project.create(tmp_path / "second")
    opened.switch(second)
    other = opened.bench.queue
    assert other is not first
    for label in ("b1", "b2"):
        other.add(label, start=_idle)
    other.say("said in the second project")
    assert root is not None
    opened.switch(Project.open(root))
    assert opened.bench.queue is first
    assert opened.queues[second.root] is other
    assert "said in the second project" not in first.log
    assert "said in the second project" in other.log

    opened.settings = opened.settings.with_user("solves_at_once", 3)
    monkeypatch.setattr(opened_module, "PUMP_S", 0.01)
    ticks = 0
    tick = opened.tick

    def counted(limit: int) -> None:
        nonlocal ticks
        ticks += 1
        tick(limit)

    monkeypatch.setattr(opened, "tick", counted)

    async def three() -> None:
        task = asyncio.create_task(pump(opened, Events()))
        while ticks < 3:
            await asyncio.sleep(0.005)
        task.cancel()
        with suppress(asyncio.CancelledError):
            await task

    asyncio.run(three())
    assert first.running() == 2 and other.running() == 1, "both ticked, three running in all"
    assert first.limit + other.running() == 3 and other.limit + first.running() == 3


def test_ver110_d_a_thread_adding_entries_while_the_queue_ticks_raises_nothing(
    opened: Opened,
) -> None:
    # Writes add entries and hold builds in worker threads while the pump ticks on the loop: an
    # iteration over the queue or the builds held must not see them change under it.
    project = opened.project
    assert project is not None
    queue = opened.bench.queue
    failures: list[BaseException] = []
    names = [f"held-{index}" for index in range(200)]

    def add() -> None:
        try:
            for name in names:
                model = ContinuumModel(project, name, queue)
                builds._MODELS.setdefault((project.root, "continuum", name), builds._Held())
                queue.add(name, start=_idle, poll=model.poll)
        except BaseException as error:
            failures.append(error)

    thread = threading.Thread(target=add)
    thread.start()
    try:
        for _ in range(200):
            queue.limit = 4
            queue.tick()
            builds.refusals(project)
    finally:
        thread.join()
        for name in names:
            builds.move_held(project.root, "continuum", name, None)
    assert failures == []
    assert len(queue.entries) >= 200


def test_ver110_e_one_write_walks_the_problems_once_and_lists_the_changes_once(
    opened: Opened, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The frame reads project, problems and changes after each write: each walked the problems
    # and listed the changes again, three walks of every item where one serves.
    calls = {"problems": 0, "changes": 0}

    def counting(name: str, work: Callable[..., object]) -> Callable[..., object]:
        def counted(*args: object, **kwargs: object) -> object:
            calls[name] += 1
            return work(*args, **kwargs)

        return counted

    monkeypatch.setattr(frame, "_problems", counting("problems", frame._problems))
    monkeypatch.setattr(frame, "listed_changes", counting("changes", frame.listed_changes))
    now = [0.0]
    monkeypatch.setattr(frame, "_clock", lambda: now[0])
    events = Events()
    side = FrameSide(opened, _idle, events)
    project = opened.project
    assert project is not None

    def write_then_read() -> None:
        context = _context(opened)
        side.open_item(context, f"study/{project.items('study')[0]}", str(project.root))
        events.publish(context.topics)
        for read in (side.project, side.problems, side.changes):
            read(_context(opened))

    write_then_read()
    assert calls == {"problems": 1, "changes": 1}
    for read in (side.project, side.problems, side.changes):
        read(_context(opened))
    assert calls == {"problems": 1, "changes": 1}, "no event and no file changed: kept"
    write_then_read()
    assert calls == {"problems": 2, "changes": 2}, "worked out again after the next write"
    path = project.path("physics", project.items("physics")[0])
    path.write_text(path.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    side.problems(_context(opened))
    assert calls["problems"] == 3, "a file changed with no event is read again"
    # A file the stamps do not cover, such as a structure under `inputs/` replaced before a page
    # reload, is read again once the kept answer is a few seconds old.
    now[0] += frame._KEPT_S / 2
    side.problems(_context(opened))
    assert calls["problems"] == 3, "kept within its window"
    now[0] += frame._KEPT_S
    side.problems(_context(opened))
    assert calls["problems"] == 4, "no event and no file changed: worked out again after its window"


def test_ver110_f_cleared_runs_stay_in_runs_a_retry_queues_anew_and_a_run_names_its_rung(
    opened: Opened,
) -> None:
    # Clear finished that dropped the entries would lose a failed run from Study's Runs; a retry
    # that restarted the failed entry would lose its record; a bar with no rung shows no progress.
    project = opened.project
    assert project is not None
    study = project.items("study")[0]
    queue: Queue = opened.bench.queue
    queue.limit = 0
    side = FrameSide(opened, _idle)
    failed = queue_run(queue, project, study)
    queue.set(failed, "failed", "refused")

    side.clear_finished(_context(opened))
    shown = side.queue(_context(opened))
    assert isinstance(shown, dict)
    assert all(row["number"] != failed.number for row in shown["entries"])
    listed = listed_runs(StudyModel(project, study, queue), queue)
    assert any(row.entry is failed for row in listed), "Runs keeps the failed run"

    before = len(queue.entries)
    side.retry(_context(opened), failed.number)
    again: Entry = queue.entries[-1]
    assert len(queue.entries) == before + 1 and again is not failed
    assert (again.label, again.status, again.study, again.counted) == (
        failed.label,
        "waiting",
        study,
        True,
    )
    assert failed.status == "failed"

    run = RunModel()
    run.consume(
        [
            Started(case="case.yaml", store=None),
            Stage(name="solve", index=8, total=10),
            Rung(name="bias", stage=8, index=6, total=20, reporting=True, tolerance=1e-8),
        ]
    )
    again.run = run
    again.status = "running"
    shown = side.queue(_context(opened))
    assert isinstance(shown, dict)
    row = next(row for row in shown["entries"] if row["number"] == again.number)
    assert row["steps"] == {"done": 7, "of": 20}
    assert "rung 7 of 20" in row["progress"]
    again.status = "failed"
