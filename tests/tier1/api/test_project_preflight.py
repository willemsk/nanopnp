"""What a study's run will build, reuse and take, against the record of that run (VER-121)."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

import pytest

from nanopnp import Project
from nanopnp.api.case import Case
from nanopnp.core.errors import NanopnpError
from nanopnp.io.runs import RUN_RECORD_FILENAME, RunRecord, read_record
from nanopnp.validation.charged_tube import write_charged_tube

BIAS = "boundary_conditions.bias_V"
SCALE = "numerics.mesh.size_scale"
TUBE = "charged-tube"
OWN = {"numerics.continuation", "outputs"}
"""The paths the fixture's study sets."""


@dataclass
class Tube:
    project: Project

    def run(self) -> tuple[Path, RunRecord]:
        result = self.project.session().run(self.project.studies.case(TUBE))
        return result.directory, read_record(result.directory)

    def dated(self, run: Path, second: int) -> None:
        # Two runs of one test may end within a file system's step of time.
        os.utime(run / RUN_RECORD_FILENAME, (1_700_000_000 + second,) * 2)


def charged(folder: Path) -> Tube:
    project = Project.create(folder / "project")
    project.import_case(Case.load(write_charged_tube(folder / "tube")))
    project.models.choose_physics(TUBE, "poisson")
    project.studies.set_value(TUBE, "numerics.continuation", "none")
    project.studies.set_value(TUBE, "outputs", ["fields"])
    return Tube(project)


@pytest.fixture
def tube(tmp_path: Path) -> Tube:
    return charged(tmp_path)


def _built(record: RunRecord) -> tuple[str, ...]:
    return tuple(stage.name for stage in record.stages if not stage.cached)


def _reused(record: RunRecord) -> tuple[str, ...]:
    return tuple(stage.name for stage in record.stages if stage.cached)


def test_ver121_c_preflight_names_what_the_next_run_builds_reuses_and_took(tube: Tube) -> None:
    studies = tube.project.studies
    first = studies.preflight(TUBE)
    assert first.reuses == ()
    assert first.timed is None
    assert set(first.own) == OWN
    assert first.outputs == ("fields",)
    run, record = tube.run()
    tube.dated(run, 0)
    assert first.builds == tuple(stage.name for stage in record.stages)
    assert first.builds == _built(record)
    after = studies.preflight(TUBE)
    assert after.builds == ()
    assert after.reuses == first.builds
    # Nothing is left to build, so no run says how long that takes.
    assert after.timed is None

    studies.set_value(TUBE, BIAS, 0.02)
    moved = studies.preflight(TUBE)
    assert set(moved.own) == {*OWN, BIAS}
    assert moved.builds
    assert moved.reuses
    seconds = {stage.name: stage.seconds for stage in record.stages}
    assert moved.timed is not None
    assert moved.timed[0] == pytest.approx(sum(seconds[each] for each in moved.builds), rel=1e-12)
    assert moved.timed[1] == run
    second, again = tube.run()
    tube.dated(second, 10)
    assert moved.builds == _built(again)
    assert moved.reuses == _reused(again)

    # The mesh is built anew too, which the newest run did not do and the first one did.
    studies.set_value(TUBE, SCALE, 6.0)
    remeshed = studies.preflight(TUBE)
    assert set(remeshed.builds) > set(moved.builds)
    assert remeshed.timed is not None
    assert remeshed.timed[1] == run
    # A third bias needs what the second run built alone.
    studies.set_value(TUBE, SCALE, None)
    studies.set_value(TUBE, BIAS, 0.03)
    newest = studies.preflight(TUBE)
    assert newest.builds == moved.builds
    assert newest.timed is not None
    assert newest.timed[1] == second


def test_ver123_g_a_run_made_again_keeps_the_times_an_estimate_rests_on(tube: Tube) -> None:
    project = tube.project
    empty = project.runs.stage_times(TUBE)
    assert (empty.seconds, empty.warm, empty.cold, empty.runs) == ({}, (), (), 0)

    run, first = tube.run()
    tube.dated(run, 0)
    took = {stage.name: stage.seconds for stage in first.stages}
    once = project.runs.stage_times(TUBE)
    assert once.cold == (took.pop("solve"),)
    assert once.warm == ()
    assert once.seconds == {name: (seconds,) for name, seconds in took.items()}

    project.studies.set_value(TUBE, BIAS, 0.02)
    second, _ = tube.run()
    tube.dated(second, 10)
    twice = project.runs.stage_times(TUBE)
    assert len(twice.cold) == 2
    assert (twice.warm, twice.runs) == ((), 2)
    project.studies.set_value(TUBE, BIAS, 0.03)
    before = project.studies.preflight(TUBE).timed

    # The first bias again: nothing is built, and the record stands in the first one's folder.
    project.studies.set_value(TUBE, BIAS, None)
    third, again = tube.run()
    assert third == run
    assert _built(again) == ()
    assert [stage.built_seconds for stage in again.stages] == [
        stage.seconds for stage in first.stages
    ]
    assert project.runs.stage_times(TUBE) == twice
    tube.dated(third, 0)
    project.studies.set_value(TUBE, BIAS, 0.03)
    assert project.studies.preflight(TUBE).timed == before


def test_ver121_c_preflight_of_a_refused_study_raises_its_refusal_and_writes_nothing(
    tube: Tube,
) -> None:
    before = {path for path in tube.project.root.rglob("*") if path.is_file()}
    tube.project.studies.preflight(TUBE)
    assert {path for path in tube.project.root.rglob("*") if path.is_file()} == before
    file = tube.project.path("study", TUBE)
    file.write_text(file.read_text("utf-8").replace("fields", "no-such-output"), "utf-8")
    with pytest.raises(NanopnpError, match="no-such-output"):
        tube.project.studies.preflight(TUBE)
