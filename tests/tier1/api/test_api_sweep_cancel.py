"""A sweep cancelled between its points, inside them and while it is planned (VER-135)."""

from __future__ import annotations

import multiprocessing
import os
import signal
import threading
from collections.abc import Callable
from pathlib import Path

import pytest

from nanopnp.api import sweep as api_sweep
from nanopnp.api.sweep import BASE_FILENAME, SWEEP_FILENAME, Sweep, plan_sweep
from nanopnp.core.hashing import Canonicalisable
from nanopnp.core.stages import CancelFlag, Cancelled
from nanopnp.io.store import Store
from nanopnp.sweep.collect import read_dataset
from nanopnp.sweep.plan import PLAN_FILENAME, read_plan
from tests.tier1.api.test_project_preflight import BIAS, SCALE, TUBE, Tube, tube

__all__ = ["tube"]


def _planned(tube: Tube, axis: str, values: list[float], *, write: bool = True) -> Sweep:
    return plan_sweep(
        tube.project.studies.case(TUBE),
        session=tube.project.session(),
        axis=axis,
        values=values,
        check_meshes=False,
        write=write,
    )


def _statuses(directory: Path) -> list[Canonicalisable]:
    return [row["status"] for row in read_dataset(directory).summary["rows"]]


class _Once:
    # A cancel set by what is on the disk, so that a test sets it at a point's own act.
    def __init__(self, condition: Callable[[], bool]) -> None:
        self._condition = condition

    def cancelled(self) -> bool:
        return self._condition()


def _marks(directory: Path, index: int) -> int:
    try:
        return len((directory / f"mark-{index}").read_text(encoding="utf-8").splitlines())
    except FileNotFoundError:
        return 0


def _endless(arguments: tuple[str, int, Store, str]) -> dict[str, Canonicalisable]:
    # A point that says that it started and never ends. The one that the file ``killed`` names is
    # killed on its first start, as the operating system does when memory runs out.
    _, index, _, directory = arguments
    with (Path(directory) / f"mark-{index}").open("a", encoding="utf-8") as handle:
        handle.write(f"{os.getpid()}\n")
    killed = Path(directory) / "killed"
    if killed.is_file() and killed.read_text() == str(index) and _marks(Path(directory), index) < 2:
        os.kill(os.getpid(), getattr(signal, "SIGKILL", signal.SIGTERM))
    threading.Event().wait()
    raise AssertionError("the point ended")


def test_ver135_e_a_sweep_cancelled_after_its_first_point_keeps_it_in_its_dataset(
    tube: Tube,
) -> None:
    # The dataset was written only once every point had ended, so a cancel lost the finished ones.
    planned = _planned(tube, BIAS, [0.0, 0.02, 0.04])
    flag = CancelFlag()
    said: list[tuple[float, str]] = []

    def progress(fraction: float, message: str) -> None:
        said.append((fraction, message))
        flag.cancel()

    with pytest.raises(Cancelled, match="after 1 of its 3 points"):
        planned.run(progress=progress, cancel=flag)
    assert said == [(1 / 3, "point 1 of 3: ok")]
    assert _statuses(planned.directory) == ["ok", "not_dispatched", "not_dispatched"]

    # The next run goes on from the point that is stored.
    result = planned.run()
    assert _statuses(planned.directory) == ["ok", "ok", "ok"]
    assert [row["cached"] for row in result.rows] == [True, False, False]


def test_ver135_e_a_sweep_cancelled_once_every_point_has_ended_is_whole(tube: Tube) -> None:
    # A whole dataset reported as cancelled would be solved again, or thrown away.
    planned = _planned(tube, BIAS, [0.0, 0.02])
    flag = CancelFlag()

    def progress(fraction: float, message: str) -> None:
        if fraction == 1.0:
            flag.cancel()

    result = planned.run(progress=progress, cancel=flag)
    assert flag.cancelled()
    assert [row["status"] for row in result.rows] == ["ok", "ok"]


def test_ver135_e_a_cancel_is_read_while_the_points_are_planned_and_forecast(
    tube: Tube, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Both take minutes over thousands of points, and the sweep went on to the end of each.
    def solved(*_: object, **__: object) -> None:
        raise AssertionError("a point ran")

    monkeypatch.setattr(api_sweep, "run_point", solved)
    project, asked = tube.project, 0

    def after(count: int) -> _Once:
        nonlocal asked
        asked = 0

        def passed() -> bool:
            nonlocal asked
            asked += 1
            return asked > count

        return _Once(passed)

    with pytest.raises(Cancelled, match="planned"):
        project.session().sweep(
            project.studies.case(TUBE), axis=BIAS, values=[0.0, 0.02, 0.04], cancel=after(1)
        )
    assert not (project.root / "sweeps").exists()
    planned = _planned(tube, BIAS, [0.0, 0.02, 0.04])
    with pytest.raises(Cancelled, match="after 0 of its 3 points"):
        planned.run(cancel=after(1))
    # Two reads in the forecast, one before the first wave and one for the error.
    assert asked == 4


def test_ver135_e_a_sweep_cancelled_inside_a_point_stops_that_point(tube: Tube) -> None:
    # The cancel reached no stage of a point, so a sweep of one long solve could not be stopped.
    planned = _planned(tube, BIAS, [0.0, 0.02, 0.04])
    flag = CancelFlag()

    def on_stage(name: str, index: int, total: int) -> None:
        if name == "solve":
            flag.cancel()

    with pytest.raises(Cancelled, match="after 0 of its 3 points"):
        planned.run(cancel=flag, on_stage=on_stage)
    assert _statuses(planned.directory) == ["cancelled", "not_dispatched", "not_dispatched"]


@pytest.mark.parametrize("killed", [False, True], ids=["two at once", "one again alone"])
def test_ver135_e_a_cancel_ends_the_workers_and_the_points_they_run(
    tube: Tube, monkeypatch: pytest.MonkeyPatch, killed: bool
) -> None:
    # The pool waited for its points with no time limit, so the cancel was read when they ended;
    # a point that the cancel ends must not read as one killed for want of memory, and run again.
    monkeypatch.setattr(api_sweep, "_worker", _endless)
    planned = _planned(tube, SCALE, [5.0, 6.0])
    assert [point.wave for point in planned.plan.points] == [0, 0]
    folder = planned.directory
    if killed:
        (folder / "killed").write_text("0")

    def started() -> bool:
        if killed:
            return _marks(folder, 0) == 2
        return _marks(folder, 0) == _marks(folder, 1) == 1

    with pytest.raises(Cancelled, match="after 0 of its 2 points"):
        planned.run(workers=2, cancel=_Once(started))
    assert not multiprocessing.active_children()
    assert _statuses(folder) == ["not_dispatched", "not_dispatched"]
    assert _marks(folder, 0) == (2 if killed else 1)


def test_ver135_d_a_plan_that_is_not_written_leaves_the_store_as_it_was(tube: Tube) -> None:
    # A forecast that left its plan behind lists a sweep in the project that nobody ran.
    root = tube.project.root
    before = {path: path.stat().st_mtime_ns for path in root.rglob("*")}
    planned = _planned(tube, BIAS, [0.0, 0.02], write=False)
    foreseen = planned.forecast()
    assert {path: path.stat().st_mtime_ns for path in root.rglob("*")} == before
    assert not planned.directory.exists()

    written = _planned(tube, BIAS, [0.0, 0.02])
    assert written.directory == planned.directory
    assert foreseen == written.forecast()
    beside = {name: (written.directory / name).read_bytes() for name in _written_names(written)}
    for name in beside:
        (written.directory / name).unlink()
    plan = planned.write()
    assert plan == planned.directory / PLAN_FILENAME
    assert {name: (planned.directory / name).read_bytes() for name in beside} == beside
    assert read_plan(plan).hash == written.plan.hash
    assert read_plan(plan).base_path == written.plan.base_path


def _written_names(planned: Sweep) -> list[str]:
    names = sorted(path.name for path in planned.directory.iterdir())
    assert names == sorted([BASE_FILENAME, SWEEP_FILENAME])
    return names
