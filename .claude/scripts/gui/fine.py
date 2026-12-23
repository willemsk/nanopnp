"""The finely meshed project, the speed measures' fixture (WP8.15's D9): 100,000 triangles or more.

    uv run python .claude/scripts/gui/fine.py <folder>

``build(folder)`` writes a project ``fine`` into ``folder``, a missing or empty folder, and returns
its root, in about a minute. It imports the charged tube with its mesh's ``size_scale`` at 0.15, and
its store holds the continuum model ``charged-tube`` built to its mesh, about 110,000 triangles.
It holds no run, so a copy of the folder is as good as the folder.
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

from nanopnp.api.case import Case
from nanopnp.api.project import Project
from nanopnp.validation.charged_tube import write_charged_tube

NAME = "fine"
MODEL = "charged-tube"
SIZE_SCALE = 0.15
TRIANGLES = 100_000
"""The fewest triangles that the measures' mesh may hold."""


def build(folder: str | Path) -> Path:
    """Write the finely meshed project into ``folder`` and return its root."""
    target = Path(folder)
    work = target.with_name(f".{target.name}.case")
    shutil.rmtree(work, ignore_errors=True)
    case = write_charged_tube(work, size_scale=SIZE_SCALE)
    project = Project.create(target, NAME)
    project.import_case(Case.load(case))
    shutil.rmtree(work, ignore_errors=True)
    session = project.session()
    session.write = False
    run = session.run(project.models.build_case("continuum", MODEL), upto="mesh")
    count = int(run.artefacts["mesh"].summary["elements"])
    if count < TRIANGLES:
        raise SystemExit(f"the mesh holds {count} triangles, under {TRIANGLES}")
    return project.root


if __name__ == "__main__":
    print(build(sys.argv[1]))
