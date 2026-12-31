"""Projects in which an assistant's requests wait for the user's answer (WP15.03's D8).

    uv run python .claude/scripts/gui/asked.py build <folder> <variant>
    NANOPNP_CONFIG=<folder> uv run python .claude/scripts/gui/asked.py budget <project> <variant>

``build(folder, variant)`` writes into ``folder``, a missing or empty folder, the charged tube's
study beside two of its own, ``tube-100mV`` at another bias and ``tube-iv`` with a sweep of 12
points, and the requests that ``variant`` names. In each variant but ``mesh-check`` each study has a
run, solved in about 6 s together, so that a request has an estimate of its time; in ``three`` the
first study's is cleaned from the store before the others are solved, and in ``none``, where nothing
waits, each run is of its study as it stands. ``plant_budget(root,
variant)`` writes the variant's budget into the settings folder of the process that calls it, under
a name made of the project's path. The build therefore stands where it is served, and
``render_workbench.py`` plants the budget in a process of its own, whose settings folder is the
server's.
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import NamedTuple

from nanopnp.agent.budget import set_budget, take
from nanopnp.agent.proposal import What
from nanopnp.agent.requests import leave_request, request_files
from nanopnp.api.case import Case
from nanopnp.api.project import Project
from nanopnp.validation.charged_tube import write_charged_tube

ACTOR = "claude-code 2.1.0"
TUBE, OTHER, SWEPT = "charged-tube", "tube-100mV", "tube-iv"
GONE = "tube-old"
BIAS = "boundary_conditions.bias_V"
BIASES = [-0.15, -0.125, -0.1, -0.075, -0.05, -0.025, 0.025, 0.05, 0.075, 0.1, 0.125, 0.15]


class Asked(NamedTuple):
    """One request: what of which study, and how long ago it was asked for."""

    what: What
    study: str
    ago: timedelta


class Variant(NamedTuple):
    """What waits, the budget's hours and solves, and the time and the solves spent of them."""

    asked: tuple[Asked, ...]
    limits: tuple[float, int] | None = (2.0, 10)
    spent: tuple[float, int] = (0.0, 0)


RUN = Asked("study", OTHER, timedelta(minutes=5))
VARIANTS = {
    "one": Variant((RUN,), spent=(1210.0, 3)),
    "three": Variant(
        (
            Asked("sweep", SWEPT, timedelta(days=9)),
            Asked("rebuild", TUBE, timedelta(hours=3)),
            RUN,
        ),
        spent=(1210.0, 3),
    ),
    "no-budget": Variant((RUN,), limits=None),
    "used-up": Variant((RUN,), spent=(4300.0, 10)),
    "gone": Variant((Asked("study", GONE, timedelta(days=2)),)),
    "sweep": Variant((Asked("sweep", SWEPT, timedelta(minutes=5)),), limits=(8.0, 20)),
    # The sweep takes longer than the time that is left.
    "over": Variant(
        (Asked("sweep", SWEPT, timedelta(minutes=5)),), limits=(2.0, 20), spent=(7196.0, 3)
    ),
    "none": Variant((), spent=(1210.0, 3)),
    "mesh-check": Variant((Asked("mesh-check", TUBE, timedelta(minutes=5)),)),
}


def build(folder: str | Path, variant: str = "three") -> Path:
    """Write the project of ``variant`` with its requests into ``folder``, and return its root."""
    target, planted = Path(folder), VARIANTS[variant]
    work = target.with_name(f".{target.name}.case")
    shutil.rmtree(work, ignore_errors=True)
    project = Project.create(target, name="asked")
    project.import_case(Case.load(write_charged_tube(work)))
    shutil.rmtree(work, ignore_errors=True)
    # No ladder of steps to the bias, which takes most of the time here.
    project.studies.set_value(TUBE, "numerics.continuation", "none")
    for name in (OTHER, SWEPT):
        project.studies.clone(TUBE, name)
    (project.root / "sweeps").mkdir(exist_ok=True)
    (project.root / "sweeps" / f"{SWEPT}.sweep.yaml").write_text(
        f"schema: nanopnp/sweep/v0.5\nname: {SWEPT}\nbase: ../studies/{SWEPT}.yaml\n"
        f"axes:\n  - {{name: bias, path: {BIAS}, values: {BIASES}}}\n",
        encoding="utf-8",
    )
    run = None
    if variant != "mesh-check":
        run = project.session().run(project.studies.case(TUBE)).directory
        if any(each.what == "rebuild" for each in planted.asked):
            project.storage.clean(everything=True)
        # A run of its own at another bias, whose times are the estimate of the next.
        for name, bias in ((OTHER, 0.1 if variant == "none" else 0.08), (SWEPT, 0.01)):
            project.studies.set_value(name, BIAS, bias)
            project.session().run(project.studies.case(name))
    project.studies.set_value(OTHER, BIAS, 0.1)
    for number, each in enumerate(planted.asked, start=1):
        named = None
        if each.what == "rebuild":
            assert run is not None
            named = run.resolve().relative_to(project.root.resolve()).as_posix()
        left = leave_request(project.root, actor=ACTOR, study=each.study, what=each.what, run=named)
        _rewrite(project.root, left.id, f"{number:016d}", datetime.now(UTC) - each.ago)
    return project.root


def _rewrite(root: Path, id_: str, to: str, at: datetime) -> None:
    # A request's own time, and an id that is the same in each build.
    path = next(path for path in request_files(root) if path.stem == id_)
    held = json.loads(path.read_text(encoding="utf-8"))
    path.unlink()
    path.with_stem(to).write_text(
        json.dumps({**held, "id": to, "at": at.isoformat()}), encoding="utf-8"
    )


def plant_budget(root: str | Path, variant: str = "three") -> None:
    """Write the budget of ``variant`` for the project at ``root``, where it has one."""
    planted = VARIANTS[variant]
    if planted.limits is None:
        return
    hours, solves = planted.limits
    set_budget(root, time_limit_s=3600.0 * hours, solves=solves)
    seconds, count = planted.spent
    if count:
        hold = take(root, count, "server")
        hold.spend(seconds)
        hold.close()


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="asked.py")
    parser.add_argument("act", choices=("build", "budget"))
    parser.add_argument("folder", type=Path)
    parser.add_argument("variant", choices=tuple(VARIANTS))
    given = parser.parse_args(argv)
    if given.act == "build":
        print(build(given.folder, given.variant))
    else:
        plant_budget(given.folder, given.variant)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
