"""VER-123: how long a sweep will take, from recorded stage times."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import replace
from pathlib import Path

import pytest

from nanopnp.io.runs import RunRecord, StageRecord, write_record
from nanopnp.sweep.estimate import (
    Estimate,
    StageTimes,
    duration,
    estimate,
    store_times,
    times_of,
    words,
)
from nanopnp.sweep.forecast import Forecast
from nanopnp.sweep.plan import SweepPlan, plan_from_document, write_plan
from nanopnp.sweep.run import MEMBERS_DIRNAME, MemberResult
from tests.tier1.sweep.test_sweep_plan import BASE

CHAIN = "{name: bias, path: boundary_conditions.bias_V, values: [0.0, 0.05, 0.1]}"
SAMPLE = (
    "{name: bias, sample: {method: sobol, count: 4, seed: 1, "
    "ranges: {boundary_conditions.bias_V: {min: 0.0, max: 0.1}}}}"
)


def _plan(folder: Path, axis: str = CHAIN) -> SweepPlan:
    base = BASE.format(mesh=folder / "pore.vol", outputs="[current]")
    (folder / "base.yaml").write_text(base, encoding="utf-8")
    source = folder / "timed.sweep.yaml"
    source.write_text(
        f"schema: nanopnp/sweep/v0.5\nname: timed\nbase: base.yaml\naxes:\n  - {axis}\n",
        encoding="utf-8",
    )
    return plan_from_document(source, check_meshes=False)


def _forecast(*points: tuple[str, ...]) -> Forecast:
    return Forecast(builds={}, reused={}, points=points, axes={})


def _times(
    seconds: Mapping[str, tuple[float, ...]] | None = None,
    *,
    warm: tuple[float, ...] = (),
    cold: tuple[float, ...] = (),
) -> StageTimes:
    return StageTimes(seconds=seconds or {}, warm=warm, cold=cold, runs=max(len(warm + cold), 1))


def _near(value: float) -> object:
    return pytest.approx(value, rel=1e-12)


# -- the figure ---------------------------------------------------------------


def test_ver123_a_point_takes_the_median_of_each_stage_it_builds_and_of_its_own_solves(
    tmp_path: Path,
) -> None:
    plan = _plan(tmp_path)
    assert [point.parent for point in plan.points] == [None, 0, 1]
    times = _times({"mesh": (2.0, 4.0, 60.0)}, warm=(10.0, 12.0), cold=(100.0, 101.0, 500.0))
    found = estimate(plan, _forecast(("mesh", "solve"), ("solve",), ()), times, workers=1)
    # A root's cold solve and the shared mesh, a child's warm solve, a point already solved.
    assert found.seconds == _near(4.0 + 101.0 + 11.0)
    assert found.longest_seconds == _near(105.0)
    assert found.solves == 5
    assert found.untimed == ()
    assert not found.cold_for_warm


def test_ver123_each_kind_of_solve_falls_back_to_the_other_and_a_cold_one_is_said(
    tmp_path: Path,
) -> None:
    plan = _plan(tmp_path)
    solves = _forecast(("solve",), ("solve",), ("solve",))
    cold = estimate(plan, solves, _times(cold=(7.0,)), workers=1)
    assert (cold.seconds, cold.cold_for_warm) == (_near(21.0), True)
    warm = estimate(plan, solves, _times(warm=(3.0,)), workers=1)
    assert (warm.seconds, warm.cold_for_warm) == (_near(9.0), False)
    root = estimate(plan, _forecast(("solve",), (), ()), _times(cold=(7.0,)), workers=1)
    assert (root.seconds, root.cold_for_warm) == (_near(7.0), False)


@pytest.mark.parametrize(("workers", "expected"), [(1, 30.0), (2, 20.0), (3, 10.0), (8, 10.0)])
def test_ver123_a_wave_waits_for_its_last_point_at_the_workers_given(
    tmp_path: Path, workers: int, expected: float
) -> None:
    plan = _plan(tmp_path, SAMPLE)
    assert plan.waves() == ((0, 4),)
    three = _forecast(("solve",), ("solve",), ("solve",), ())
    assert estimate(plan, three, _times(cold=(10.0,)), workers=workers).seconds == _near(expected)


def test_ver123_points_of_unlike_time_go_to_the_worker_free_first_in_plan_order(
    tmp_path: Path,
) -> None:
    plan = _plan(tmp_path, SAMPLE)
    times = _times({"mesh": (30.0,)}, cold=(10.0,))
    built = _forecast(("solve",), ("mesh", "solve"), ("solve",), ("mesh", "solve"))
    # 10 then 10 then 40 on the first worker, 40 on the second.
    assert estimate(plan, built, times, workers=2).seconds == _near(60.0)


def test_ver123_waves_run_one_after_another_whatever_the_workers(tmp_path: Path) -> None:
    solves = _forecast(("solve",), ("solve",), ("solve",))
    found = estimate(_plan(tmp_path), solves, _times(warm=(4.0,), cold=(10.0,)), workers=8)
    assert found.seconds == _near(18.0)


def test_ver123_a_stage_never_timed_gives_no_figure_and_is_named(tmp_path: Path) -> None:
    built = _forecast(("mesh", "solve"), ("solve",), ())
    found = estimate(_plan(tmp_path), built, _times(cold=(1.0,)), workers=1)
    assert (found.seconds, found.longest_seconds) == (None, None)
    assert found.untimed == ("mesh",)


# -- the sentence -------------------------------------------------------------

FOUND = Estimate(
    seconds=7800.0,
    longest_seconds=540.0,
    workers=4,
    solves=12,
    runs=12,
    untimed=(),
    cold_for_warm=False,
)


@pytest.mark.parametrize(
    ("found", "expected"),
    [
        (FOUND, "About 2 h 10 min at 4 solves at once, from 12 earlier solves of this study."),
        (
            replace(FOUND, workers=1, solves=1, cold_for_warm=True),
            "About 2 h 10 min at 1 solve at once, from 1 earlier solve of this study. Points that "
            "start from a neighbour are counted as first runs, so it is likely less.",
        ),
        (
            replace(FOUND, seconds=20.0, solves=0),
            "Under 1 min at 4 solves at once, from 12 earlier runs of this study.",
        ),
        (replace(FOUND, seconds=0.0, longest_seconds=0.0), "Nothing is left to solve."),
        (
            replace(FOUND, seconds=None, longest_seconds=None, runs=0, untimed=("mesh", "solve")),
            "No estimate yet: run the study once.",
        ),
        (
            replace(FOUND, seconds=None, longest_seconds=None, untimed=("mesh",)),
            "No estimate yet: no run on record holds a time for the mesh.",
        ),
    ],
)
def test_ver123_the_sentence_says_the_figure_its_basis_or_why_there_is_none(
    found: Estimate, expected: str
) -> None:
    assert words(found, at="solves at once", of="this study") == expected


@pytest.mark.parametrize(
    ("seconds", "expected"),
    [
        (59.0, "under 1 min"),
        (61.0, "1 min"),
        (3560.0, "59 min"),
        (3590.0, "1 h"),
        (7800.0, "2 h 10 min"),
        (35_900.0, "10 h"),
        (90_000.0, "25 h"),
    ],
)
def test_ver123_a_time_is_rounded_without_an_hour_of_sixty_minutes(
    seconds: float, expected: str
) -> None:
    assert duration(seconds) == expected


# -- the times on record ------------------------------------------------------


def _record(directory: Path, *stages: StageRecord, case: str = "c", solved: bool = True) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    solve = {"solve": {"schema": "s", "hash": "h"}} if solved else {}
    record = RunRecord.model_validate(
        {
            "case": case,
            "manifest": "m",
            "directory": str(directory),
            "store": None,
            "stages": stages,
            "artefacts": solve,
            "quantities": {},
            "field_norms": {},
            "files": (),
            "threads": 1,
        }
    )
    write_record(directory, record)


def _stage(
    name: str, seconds: float, *, cached: bool = False, built: float | None = None
) -> StageRecord:
    return StageRecord(
        stage=name,
        number=1,
        schema="s",
        hash=name,
        cached=cached,
        seconds=seconds,
        built_seconds=built,
    )


def _member(plan: SweepPlan, index: int, run: Path, folder: Path, status: str) -> None:
    point = plan.points[index]
    MemberResult(
        index=index,
        point_id=point.point_id,
        assignments=point.assignments,
        wave=point.wave,
        status="ok",
        directory=str(run),
        warm_start={"status": status},
    ).write(folder / MEMBERS_DIRNAME)


def test_ver123_the_times_of_a_plans_own_folder_count_once_and_by_how_each_solve_started(
    tmp_path: Path,
) -> None:
    plan = _plan(tmp_path)
    folder = tmp_path / "phase1"
    write_plan(plan, folder)
    first, second = tmp_path / "runs" / "a", tmp_path / "runs" / "b"
    _record(first, _stage("mesh", 5.0), _stage("solve", 50.0))
    # The mesh is the first run's; the solve was made earlier in this same folder.
    _record(
        second, _stage("mesh", 0.01, cached=True), _stage("solve", 0.02, cached=True, built=8.0)
    )
    _member(plan, 0, first, folder, "cold")
    _member(plan, 1, second, folder, "warm")
    (folder / MEMBERS_DIRNAME / "000002.json").write_text("{", encoding="utf-8")

    found = store_times([folder, folder / ".." / "phase1", tmp_path / "none"], plan)
    assert found == StageTimes(seconds={"mesh": (5.0,)}, warm=(8.0,), cold=(50.0,), runs=2)

    other = tmp_path / "other"
    other.mkdir()
    assert store_times([folder], _plan(other)) == times_of(())


def test_ver123_the_base_cases_own_run_is_a_basis_and_another_cases_is_not(tmp_path: Path) -> None:
    plan = _plan(tmp_path)
    runs = tmp_path / "store" / "runs"
    _record(runs / "base-1", _stage("solve", 30.0), case=plan.base_hash)
    _record(runs / "base-upto-mesh-2", _stage("mesh", 3.0), case=plan.base_hash, solved=False)
    _record(runs / "else-3", _stage("solve", 90.0), case="another")
    found = store_times([], plan, runs=runs)
    assert found == StageTimes(seconds={}, warm=(), cold=(30.0,), runs=1)
