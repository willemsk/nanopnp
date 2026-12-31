"""The small solved project that each task of the assistant's trial starts from."""

from __future__ import annotations

from pathlib import Path
from typing import Final

from nanopnp.agent.budget import set_budget
from nanopnp.api.case import Case
from nanopnp.api.project import Project
from nanopnp.gui.web.runs import write_sweep
from nanopnp.sweep.document import Axis
from nanopnp.validation.charged_tube import write_charged_tube

__all__ = ["BIASES_V", "BUDGET_S", "BUDGET_SOLVES", "build", "fund"]

BUDGET_S: Final = 3600.0
"""The time that the solves of one task may take, in seconds."""

BUDGET_SOLVES: Final = 5
"""The number of solves that one task may start."""

BIASES_V: Final = (-0.1, -0.05, 0.05, 0.1)
"""The points of the sweep of ``tube-iv``, in volts."""

_BIAS = "boundary_conditions.bias_V"
_SALT = "electrolyte.concentration_M"

_STUDIES = {
    "tube-50mV": 0.05,
    "tube-100mV": 0.1,
    "tube-iv": 0.05,
    "tube-salt": 0.05,
    "tube-150mV": 0.15,
    "old-try": 0.02,
}
"""Each study with its voltage, in volts."""

_SOLVED = ("tube-50mV", "tube-100mV", "tube-salt", "old-try")


def build(folder: Path) -> Path:
    """Build and solve the project in a new folder, and return the project's own folder.

    A solved project cannot be copied, because its store and its sweep's plan name their folder
    whole, so each task builds its own.
    """
    project = Project.create(folder / "project", name="tubes")
    source = project.import_case(Case.load(write_charged_tube(folder / "inputs")))
    studies = project.studies
    studies.set_value(source, "numerics.continuation", "none")
    for name, bias in _STUDIES.items():
        studies.clone(source, name)
        studies.set_value(name, _BIAS, bias)
    studies.delete(source)
    session = project.session()
    for name in _SOLVED:
        session.run(studies.case(name))
    write_sweep(project, "tube-iv", [Axis(name="bias", path=_BIAS, values=list(BIASES_V))])
    studies.plan_sweep("tube-iv").run()
    # Its run stays, of the salt that the study had.
    studies.set_value("tube-salt", _SALT, 0.3)
    project.models.new("physics", "spare")
    # The page writes them as it first opens a project with a run, which is no act of a task.
    project.results.defaults()
    return project.root


def fund(root: Path) -> None:
    """Set a task's budget, in the settings folder that this process uses now."""
    set_budget(root, time_limit_s=BUDGET_S, solves=BUDGET_SOLVES)
