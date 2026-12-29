"""The big project, the speed measures' fixture (WP8.15's D8): 50 studies and 1,000 solved points.

    uv run python .claude/scripts/gui/big.py <folder> [--points 1000]

``build(folder)`` writes a project ``big`` into ``folder``, a missing or empty folder, and returns
its root. It is the state ``solved`` (``solved.py``) grown in this order:

- the study ``charged-tube`` is cloned 49 times, as ``study-02`` to ``study-50``, each with the
  state's sweep of two points, planned and not run;
- the first study's sweep is written anew, its bias over 1,000 even steps from -0.05 to 0.05 V,
  and run whole, which takes most of the build;
- ``study-50``'s sweep is written anew, a Latin hypercube of 5,000 points of the bias with the
  seed 7, planned and not run.

*Runs* is measured on the first study and *Points* on ``study-50``. Last it writes the file
``built``, empty, by which ``render_workbench.py`` knows a whole build. The runs' records name their
folders whole, so the project is served where it was built and never copied.
"""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

from nanopnp.api.case import Case
from nanopnp.api.project import Project
from nanopnp.api.sweep import run_plan
from nanopnp.gui.web.runs import write_sweep
from nanopnp.gui.workbench import states
from nanopnp.sweep.collect import collect
from nanopnp.sweep.document import Axis, load_sweep
from nanopnp.sweep.generate import Linear, Range, Sample
from nanopnp.sweep.plan import SweepPlan, build_plan, write_plan
from nanopnp.validation.charged_tube import write_charged_tube

NAME = "big"
STUDIES = 50
POINTS = 1000
SAMPLES = 5000
SEED = 7
BIAS = "boundary_conditions.bias_V"
SPAN_V = 0.05
BUILT = "built"


def planned(project: Project, study: str, axis: Axis | None = None) -> tuple[SweepPlan, Path]:
    """Return a study's sweep planned, over ``axis`` alone where given, and its plan's folder."""
    source = (
        project.root / "sweeps" / f"{study}.sweep.yaml"
        if axis is None
        else write_sweep(project, study, [axis])
    )
    plan = build_plan(load_sweep(source), source=source, check_meshes=False)
    directory = project.session().store.sweep_directory(plan.name, plan.hash)
    write_plan(plan, directory)
    return plan, directory


def build(folder: str | Path, points: int = POINTS) -> Path:
    """Write the big project into ``folder`` and return its root."""
    target = Path(folder)
    work = target.with_name(f".{target.name}.case")
    shutil.rmtree(work, ignore_errors=True)
    case = write_charged_tube(work)
    project = Project.create(target, NAME)
    project.import_case(Case.load(case))
    shutil.rmtree(work, ignore_errors=True)
    states._solve(project)
    first = project.items("study")[0]
    clones = [f"study-{k:02d}" for k in range(2, STUDIES + 1)]
    for name in clones:
        project.studies.clone(first, name)
        planned(project, name)
    steps = Linear(kind="linear", start=-SPAN_V, stop=SPAN_V, count=points)
    plan, directory = planned(project, first, Axis(name="bias", path=BIAS, generate=steps))
    members = run_plan(plan, directory, session=project.session())
    collect(plan, directory, members=members)
    failed = [member.point_id for member in members if member.status != "ok"]
    if failed:
        raise SystemExit(f"{len(failed)} of {points} points did not solve, {failed[0]} first")
    ranges = {BIAS: Range(min=-SPAN_V, max=SPAN_V)}
    drawn = Sample(method="latin_hypercube", count=SAMPLES, seed=SEED, ranges=ranges)
    planned(project, clones[-1], Axis(name="bias", sample=drawn))
    (project.root / BUILT).touch()
    return project.root


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="big.py")
    parser.add_argument("folder", type=Path)
    parser.add_argument("--points", type=int, default=POINTS, help="Solved points, for a trial.")
    args = parser.parse_args(argv)
    print(build(args.folder, args.points))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
