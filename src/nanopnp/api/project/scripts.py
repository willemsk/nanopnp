"""A plot group as Python: a short script, and a Marimo notebook of the same calls."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from nanopnp.api.project import exports
from nanopnp.core.public import __version__

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.api.project.results import ProjectResults
    from nanopnp.api.project.runs import ProjectRuns

__all__ = ["notebook", "script"]


def _said(text: str) -> str:
    # Text set in a docstring of the written file: one line, its quotes and backslashes escaped.
    return " ".join(text.split()).replace("\\", "\\\\").replace('"', '\\"')


def _head(owner: ProjectResults, group: str, name: str) -> tuple[str, str]:
    found = exports.group_of(owner.read(), group)
    label = found.label or found.id
    line = f"{_said(label)}: the plot group {_said(found.id)} of the project {_said(name)}"
    return f'"""{line}, by nanopnp {__version__}."""', found.export.figure


def script(
    owner: ProjectResults,
    group: str,
    *,
    name: str,
    point: int = 0,
    positive: exports.Positive = "blue",
) -> str:
    """Return a script that reads a plot group's numbers and saves its figure, by the group's id.

    The script opens the project by its folder, prints each array's name and shape and saves the
    figure in the folder it runs in, named by the group's id and its ``export`` format. It reads
    the group as the results file holds it when it runs.

    Parameters
    ----------
    name
        The project's name, said in the script's first line.
    point
        The point of a sweep a map draws, 0 for its first.
    positive
        The colour a positive value takes on a map that crosses zero, ``blue`` or ``red``.

    Raises
    ------
    ProjectError
        The results hold no such group.
    """
    head, suffix = _head(owner, group, name)
    return f"""{head}

from pathlib import Path

from nanopnp import Project

PROJECT = Path({str(owner.root)!r})
GROUP = {group!r}
POINT = {int(point)}
POSITIVE = {positive!r}

project = Project.open(PROJECT)
data = project.results.data(GROUP, point=POINT)
for name, values in data.items():
    print(name, values.shape)
figure = Path(f"{{GROUP}}.{suffix}")
print(project.results.export_figure(GROUP, figure, point=POINT, positive=POSITIVE))
"""


def notebook(
    owner: ProjectResults,
    group: str,
    *,
    name: str,
    runs: ProjectRuns,
    point: int = 0,
    positive: exports.Positive = "blue",
) -> str:
    """Return a Marimo notebook of a plot group's calls, which finds its project from its place.

    Its cells open the project two folders above the notebook's file, name the study and the first
    run the group draws, read that run's fields, read the group's numbers and end in its figure.
    It runs in ``marimo edit`` and as ``python <file>``.

    Parameters
    ----------
    name
        The project's name, said in the notebook's first line.
    runs
        The project's runs, which find the run's study.
    point
        The point of a sweep a map draws, 0 for its first.
    positive
        The colour a positive value takes on a map that crosses zero, ``blue`` or ``red``.

    Raises
    ------
    ProjectError
        The results hold no such group.
    InvalidValueError
        The group's entry reads no run.
    """
    head, _ = _head(owner, group, name)
    drawn = exports.drawn_runs(owner, group, point=point)
    first = drawn[0] if drawn else None
    run = "" if first is None else _relative(first, owner.root)
    study = "" if first is None else runs._listed_by(first)[0]
    return f"""{head}

import marimo

app = marimo.App(width="medium")


@app.cell
def _():
    from pathlib import Path

    from nanopnp import Project

    GROUP = {group!r}
    POINT = {int(point)}
    POSITIVE = {positive!r}
    STUDY = {study!r}
    RUN = {run!r}
    project = Project.open(Path(__file__).resolve().parent.parent)
    return GROUP, POINT, POSITIVE, RUN, STUDY, project


@app.cell
def _(RUN, project):
    fields = project.results.fields(RUN) if RUN else None
    return (fields,)


@app.cell
def _(GROUP, POINT, project):
    data = project.results.data(GROUP, point=POINT)
    {{name: values.shape for name, values in data.items()}}
    return (data,)


@app.cell
def _(GROUP, POINT, POSITIVE, project):
    project.results.figure(GROUP, point=POINT, positive=POSITIVE)
    return


if __name__ == "__main__":
    app.run()
"""


def _relative(run: Path, root: Path) -> str:
    try:
        return run.relative_to(root).as_posix()
    except ValueError:
        return run.as_posix()
