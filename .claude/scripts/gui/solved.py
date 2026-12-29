"""The solved project, Analysis's measured fixture (WP8.12's item 12): the state ``solved`` kept.

    uv run python .claude/scripts/gui/solved.py <folder>

``build(folder)`` writes into ``folder``, a missing or empty folder, the project the workbench's
state ``solved`` boots (``nanopnp.gui.workbench.states.boot``): the charged tube's study solved at
its 0.05 V, a sweep of its bias over -0.05 and 0.05 V, and the comparison ``tube-bias``. It returns
the project's root, in about 10 s. ``render_workbench.py`` builds one for each server of a states
file that names ``{"project": "solved"}``, so that the project outlives its server and
``exact.py analysis`` reads the run the page showed.
"""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

from nanopnp.api.case import Case
from nanopnp.api.project import Project
from nanopnp.gui.workbench import states
from nanopnp.validation.charged_tube import write_charged_tube


def build(folder: str | Path) -> Path:
    """Write the solved project into ``folder`` and return its root.

    The project is solved where it stands, since its store's records and its sweep's plan name
    their folders whole: a copy would point into the folder it was copied from.
    """
    target = Path(folder)
    work = target.with_name(f".{target.name}.case")
    shutil.rmtree(work, ignore_errors=True)
    case = write_charged_tube(work)
    project = Project.create(target, name=states.SOLVED)
    project.import_case(Case.load(case))
    states._solve(project)
    shutil.rmtree(work, ignore_errors=True)
    return project.root


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="solved.py")
    parser.add_argument("folder", type=Path)
    print(build(parser.parse_args(argv).folder))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
