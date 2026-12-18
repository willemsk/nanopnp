"""A plot group as Python: a short script, and a Marimo notebook of the same calls."""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path
from typing import TYPE_CHECKING

from nanopnp.api.project import exports
from nanopnp.core.public import __version__
from nanopnp.sweep.collect import SweepCollectionError, read_members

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


def script(owner: ProjectResults, group: str, *, name: str, point: int = 0) -> str:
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

project = Project.open(PROJECT)
data = project.results.data(GROUP, point=POINT)
for name, values in data.items():
    print(name, values.shape)
print(project.results.export_figure(GROUP, Path(f"{{GROUP}}.{suffix}"), point=POINT))
"""


def _study(run: Path, runs: ProjectRuns, studies: Sequence[str]) -> str:
    # The study whose own runs, or whose sweeps' points, list the run.
    for study in studies:
        if run in runs.of(study):
            return study
        for sweep in runs.sweeps(study):
            try:
                members = read_members(sweep)
            except SweepCollectionError:
                continue
            if any(
                member.directory is not None and runs.member(sweep, member.directory) == run
                for member in members
            ):
                return study
    return ""


def notebook(
    owner: ProjectResults,
    group: str,
    *,
    name: str,
    runs: ProjectRuns,
    studies: Sequence[str],
    point: int = 0,
) -> str:
    """Return a Marimo notebook of a plot group's calls, which finds its project from its place.

    Its cells open the project two folders above the notebook's file, name the study and the first
    run the group draws, read that run's fields, read the group's numbers and end in its figure.
    It runs in ``marimo edit`` and as ``python <file>``.

    Parameters
    ----------
    name
        The project's name, said in the notebook's first line.
    runs, studies
        The project's runs and its studies' names, which find the run's study.
    point
        The point of a sweep a map draws, 0 for its first.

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
    study = "" if first is None else _study(first, runs, studies)
    return f"""{head}

import marimo

app = marimo.App(width="medium")


@app.cell
def _():
    from pathlib import Path

    from nanopnp import Project

    GROUP = {group!r}
    POINT = {int(point)}
    STUDY = {study!r}
    RUN = {run!r}
    project = Project.open(Path(__file__).resolve().parent.parent)
    return GROUP, POINT, RUN, STUDY, project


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
def _(GROUP, POINT, project):
    project.results.figure(GROUP, point=POINT)
    return


if __name__ == "__main__":
    app.run()
"""


def _relative(run: Path, root: Path) -> str:
    try:
        return run.relative_to(root).as_posix()
    except ValueError:
        return run.as_posix()
