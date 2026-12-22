"""A sweep's points read from its folder alone, each with what its member's file says (VER-121)."""

from __future__ import annotations

from pathlib import Path

import pytest

from nanopnp import Case, Project
from nanopnp.core.errors import EXIT_CANCELLED, EXIT_CASE, EXIT_CONVERGENCE, EXIT_GATE
from nanopnp.sweep.document import loads_sweep
from nanopnp.sweep.plan import PLAN_FILENAME, SweepPlan, SweepPlanError, build_plan, write_plan
from nanopnp.sweep.run import MEMBERS_DIRNAME, MemberResult
from nanopnp.validation.charged_tube import write_charged_tube

BIAS = "boundary_conditions.bias_V"
BIASES = [0.0, 0.02, 0.04, 0.06, 0.08, 0.1, 0.12]


@pytest.fixture
def swept(tmp_path: Path) -> tuple[Project, SweepPlan, Path]:
    project = Project.create(tmp_path / "project")
    project.import_case(Case.load(write_charged_tube(tmp_path / "tube")))
    text = (
        "schema: nanopnp/sweep/v0.5\nname: swept\nbase: ../studies/charged-tube.yaml\n"
        f"axes:\n  - {{name: bias, path: {BIAS}, values: {BIASES}}}\n"
    )
    source = project.root / "sweeps" / "swept.yaml"
    plan = build_plan(loads_sweep(text), source=source, check_meshes=False)
    folder = project.root / "sweeps" / "swept-0"
    write_plan(plan, folder)
    return project, plan, folder


def _member(plan: SweepPlan, index: int, status: str, **held: object) -> MemberResult:
    point = plan.point(index)
    return MemberResult(
        index=index,
        point_id=point.point_id,
        assignments=dict(point.assignments),
        wave=point.wave,
        status=status,
        **held,  # type: ignore[arg-type]
    )


def test_ver121_a_a_sweeps_points_are_its_plans_each_with_its_members_status(
    swept: tuple[Project, SweepPlan, Path],
) -> None:
    # A sweep read by its member files alone hides each point never run, and one torn file hides
    # them all; a refusal read as a crash sends the user to the solver for a fault of the case.
    project, plan, folder = swept
    members = folder / MEMBERS_DIRNAME
    numbers = {"current_A": 1.25e-12, "bias_V": 0.0}
    for member in (
        _member(plan, 0, "ok", quantities=numbers, directory="../run-0", seconds=2.5),
        _member(plan, 1, "failed", exit_class=EXIT_CONVERGENCE, error="No step converged."),
        _member(plan, 2, "failed", exit_class=EXIT_CASE, error="The case is refused."),
        _member(plan, 3, "failed", exit_class=EXIT_GATE, error="The mesh is refused."),
        _member(plan, 4, "cancelled", exit_class=EXIT_CANCELLED),
    ):
        member.write(members)
    (members / "000005.json").write_text("[1, 2", encoding="utf-8")
    points = project.runs.sweep_points(folder)
    assert points == project.runs.sweep_points("sweeps/swept-0")
    assert [(point.index, point.point_id, point.wave) for point in points] == [
        (point.index, point.point_id, point.wave) for point in plan.points
    ]
    assert [point.assignments[BIAS] for point in points] == BIASES
    assert [point.status for point in points] == [
        "ok",
        "failed",
        "failed",
        "failed",
        "cancelled",
        "unread",
        "not_run",
    ]
    assert [point.refused for point in points] == [False, False, True, True, False, False, False]
    solved, broken, *_, unread, never = points
    assert solved.quantities == numbers
    assert (solved.run, solved.seconds) == (folder / "../run-0", 2.5)
    assert (broken.error, broken.run) == ("No step converged.", None)
    assert unread.error is not None and "000005.json" in unread.error
    assert (never.error, never.quantities, never.run, never.seconds) == (None, None, None, None)


@pytest.mark.parametrize(
    "text", [None, "{", '{"schema": "nanopnp/sweep/v0.5"}'], ids=["none", "torn", "bare"]
)
def test_ver121_a_a_sweep_whose_plan_does_not_read_is_refused_as_that(
    swept: tuple[Project, SweepPlan, Path], text: str | None
) -> None:
    # A reader that lists sweeps catches one refusal; any other ends the whole list.
    project, _, folder = swept
    (folder / PLAN_FILENAME).unlink()
    if text is not None:
        (folder / PLAN_FILENAME).write_text(text, encoding="utf-8")
    with pytest.raises(SweepPlanError, match="plan"):
        project.runs.sweep_points(folder)
