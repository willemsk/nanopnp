"""A project's results as Python: a plot group's script and notebook, and a notebook of runs."""

from __future__ import annotations

import sys
from collections.abc import Sequence
from importlib.machinery import PathFinder
from pathlib import Path
from typing import TYPE_CHECKING

from nanopnp.api.project import exports
from nanopnp.api.project.folder import ProjectError
from nanopnp.api.results import RunData
from nanopnp.core.public import __version__
from nanopnp.io.project import NAME_HINT, NOTEBOOKS_FOLDER, valid_name

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.api.project.results import ProjectResults
    from nanopnp.api.project.runs import ProjectRuns

__all__ = ["notebook", "opens_runs", "runs_notebook", "script", "write_runs_notebook"]

_OF_RUNS = ": runs of the project "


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


def runs_notebook(owner: ProjectResults, runs: Sequence[Path], *, name: str, title: str) -> str:
    """Return a Marimo notebook that opens stored runs, which finds its project from its place.

    Its cells open the project two folders above the notebook's file, table each run's recorded
    quantities, give each run's trust summary, compare the first two runs and open the first
    run's fields. Each reads through the library, and none computes. It runs in ``marimo edit``
    and as ``python <file>``.

    Parameters
    ----------
    runs
        The runs' folders, at least one, each named in the notebook by its path in the project.
    name
        The project's name, said in the notebook's first line.
    title
        The notebook's own name, said there too.
    """
    line = f"{_said(title)}{_OF_RUNS}{_said(name)}"
    listed = "".join(f"        {_relative(run, owner.root)!r},\n" for run in runs)
    compared = _COMPARED if len(runs) > 1 else ""
    return f'''"""{line}, by nanopnp {__version__}."""

import marimo

app = marimo.App(width="medium")


@app.cell
def _():
    from pathlib import Path

    import marimo as mo

    from nanopnp import Project, RunData, compare_runs

    RUNS = (
{listed}    )
    project = Project.open(Path(__file__).resolve().parent.parent)
    opened = [RunData.open(project.root / run) for run in RUNS]

    def table(rows, wide=()):
        # Each value as Python writes it, so that a small number keeps its exponent.
        names = rows[0] if rows else ()
        return mo.ui.table(
            rows,
            pagination=False,
            selection=None,
            format_mapping=dict.fromkeys(names, str),
            wrapped_columns=list(wide),
        )

    return RUNS, compare_runs, mo, opened, project, table


@app.cell
def _(RUNS, opened, table):
    # What each run recorded: the end of a quantity's name is its unit.
    names = dict.fromkeys(name for run in opened for name in run.record.quantities)
    quantities = [
        {{"quantity": name}}
        | {{run: held.record.quantities.get(name) for run, held in zip(RUNS, opened, strict=True)}}
        for name in names
    ]
    table(quantities, wide=RUNS)
    return (quantities,)


@app.cell
def _(RUNS, project, table):
    # How far to trust each run, as its files say. An entry not measured has not passed.
    trust = {{run: project.runs.trust(run).document() for run in RUNS}}
    table(
        [
            {{"run": run, "measured": entry["measured"], "entry": entry["words"]}}
            for run, entries in trust.items()
            for entry in entries.values()
        ],
        wide=["entry"],
    )
    return (trust,)
{compared}

@app.cell
def _(RUNS, project):
    fields = project.results.fields(RUNS[0])
    # Those of the whole domain, then those of the fluid alone.
    held = fields.whole[2] | fields.fluid[2]
    {{name: values.shape for name, values in held.items()}}
    return (fields,)


if __name__ == "__main__":
    app.run()
'''


# Set in the notebook's text whole, so its braces stand single.
_COMPARED = """

@app.cell
def _(RUNS, compare_runs, mo, opened, table):
    # The first two runs: the inputs that differ, then the quantities. A share is of the first run.
    comparison = compare_runs(opened[0], opened[1])
    inputs = [
        {"input": path, RUNS[0]: first, RUNS[1]: second} for path, first, second in comparison.case
    ]
    compared = [
        {
            "quantity": row.key,
            RUNS[0]: row.first,
            RUNS[1]: row.second,
            "difference": row.difference,
            "share": row.share,
        }
        for row in comparison.quantities
    ]
    mo.vstack([table(inputs, wide=RUNS[:2]), table(compared, wide=RUNS[:2])])
    return (comparison,)
"""


def write_runs_notebook(
    owner: ProjectResults, name: str, runs: Sequence[str | Path], *, project: str
) -> Path:
    """Write :func:`runs_notebook` as ``notebooks/<name>.py`` in the project; return the file.

    Every refusal comes before anything is written.

    Parameters
    ----------
    runs
        The runs' folders, each absolute or relative to the project.
    project
        The project's name.

    Raises
    ------
    ProjectError
        The name is none that an item may have, a plot group's, whose own notebook has that file,
        or a Python module's; the file is there already; or no run is named, one is named twice
        or one lies outside the project.
    MissingFileError, RunRecordError
        A folder holds no run record, or none that this version reads.
    """
    if not valid_name(name):
        raise ProjectError(f"{name!r} is not a notebook's name. {NAME_HINT}", rule=("FR-32",))
    # Without case, since two such names are one file on Windows and macOS.
    if name.casefold() in {group.id.casefold() for group in owner.read().plot_groups}:
        raise ProjectError(
            f"{name} is a plot group, whose own notebook has that name. Name another."
        )
    if _module(name):
        raise ProjectError(
            f"{name} is a Python module, and a notebook of that name hides it from the others. "
            "Name another."
        )
    if not runs:
        raise ProjectError("A notebook opens at least one run. Name one.")
    folders = [_held(owner.root, run) for run in runs]
    for index, folder in enumerate(folders):
        if folder in folders[:index]:
            raise ProjectError(f"{_relative(folder, owner.root)} is named twice. Name it once.")
        RunData.open(folder)
    text = runs_notebook(owner, folders, name=project, title=name).encode()
    path = owner.root / NOTEBOOKS_FOLDER / f"{name}.py"
    path.parent.mkdir(exist_ok=True)
    made = False
    try:
        with path.open("xb") as file:
            made = True
            file.write(text)
    except FileExistsError:
        raise ProjectError(
            f"{NOTEBOOKS_FOLDER}/{path.name} is there already and is not written over. "
            "Name another."
        ) from None
    except BaseException:
        # A part of it would be broken, and would keep the name from the next call.
        if made:
            path.unlink(missing_ok=True)
        raise
    return path


def opens_runs(path: Path) -> bool:
    """Return whether :func:`write_runs_notebook` wrote a notebook, by its first line."""
    try:
        with path.open(encoding="utf-8", errors="replace") as file:
            first = file.readline()
    except OSError:
        return False
    return _OF_RUNS in first and ", by nanopnp " in first


def _module(name: str) -> bool:
    # Python looks beside the notebook that it runs first, so one named as a module that Marimo
    # or nanopnp imports would stop every notebook of the folder.
    if name in sys.stdlib_module_names:
        return True
    found = PathFinder.find_spec(name) if name.isidentifier() else None
    # A folder without an __init__.py, as the project's own, has no origin and hides nothing.
    return found is not None and found.origin is not None


def _held(root: Path, run: str | Path) -> Path:
    folder = root / run
    # Not resolved, so that a project whose runs lie on another disk behind a link keeps them.
    if ".." in folder.parts or folder == root or not folder.is_relative_to(root):
        raise ProjectError(f"{run} is not a run of the project. Name one in its folder.")
    return folder


def _relative(run: Path, root: Path) -> str:
    try:
        return run.relative_to(root).as_posix()
    except ValueError:
        return run.as_posix()
