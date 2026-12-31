"""A plot group's script and notebook, and a notebook of runs, give what the library reads."""

from __future__ import annotations

import asyncio
import importlib.util
import shutil
import subprocess
import sys
import warnings
from pathlib import Path

import numpy as np
import pytest

from nanopnp.api.project import Project, ProjectError
from nanopnp.api.results import RunComparison, RunData
from nanopnp.core.errors import MissingFileError
from nanopnp.io.project import NOTEBOOKS_FOLDER
from nanopnp.post.fields import SolutionFields
from tests.tier1.agent.test_agent_actions import tree
from tests.tier1.api.test_project_exports import grouped, solved

__all__ = ["grouped", "solved"]

# A group of each kind: a map of one run and of two compared, a line, a section, a point and a
# global group.
GROUPS = ("map", "pair-relative", "line", "section", "point", "global")

_BOUND_S = 300.0


def _python(*arguments: str, cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, *arguments],
        cwd=cwd,
        capture_output=True,
        text=True,
        timeout=_BOUND_S,
        check=False,
    )


@pytest.mark.parametrize("group", GROUPS)
def test_ver115_a_a_groups_data_is_what_its_npz_holds_array_for_array(
    grouped: Project, tmp_path: Path, group: str
) -> None:
    data = grouped.results.data(group)
    with np.load(grouped.results.export_data(group, tmp_path / f"{group}.npz")) as held:
        written = {name: held[name] for name in held.files if name != "header"}
    assert list(data) == list(written)
    for name, values in data.items():
        np.testing.assert_array_equal(values, written[name], strict=True)


@pytest.mark.parametrize("group", GROUPS)
def test_ver115_a_a_groups_script_run_elsewhere_prints_its_arrays_and_saves_its_figure(
    grouped: Project, tmp_path: Path, group: str
) -> None:
    script = grouped.results.script(group)
    ran = _python("-c", script, cwd=tmp_path)
    assert ran.returncode == 0, ran.stderr
    shapes = [f"{name} {values.shape}" for name, values in grouped.results.data(group).items()]
    lines = ran.stdout.splitlines()
    assert lines[: len(shapes)] == shapes
    held = next(each for each in grouped.results.read().plot_groups if each.id == group)
    figure = tmp_path / f"{group}.{held.export.figure}"
    assert Path(lines[-1]) == Path(figure.name)
    assert figure.stat().st_size > 1000


def test_ver115_a_a_script_and_a_notebook_name_the_colour_of_a_positive_value(
    grouped: Project,
) -> None:
    # Left out, a script copied under positive red saves its signed map the other way round.
    for text in (grouped.results.script("map"), grouped.results.notebook("map")):
        assert "POSITIVE = 'blue'" in text and "positive=POSITIVE" in text
    for text in (
        grouped.results.script("map", positive="red"),
        grouped.results.notebook("map", positive="red"),
    ):
        assert "POSITIVE = 'red'" in text


def test_ver115_b_a_notebook_runs_in_its_project_moved_and_exported(
    grouped: Project, tmp_path: Path
) -> None:
    # A copy, so that the move leaves the module's project in place.
    root = tmp_path / "project"
    shutil.copytree(grouped.root, root)
    project = Project.open(root)
    written = {}
    for group in GROUPS:
        text = project.results.notebook(group)
        target = root / NOTEBOOKS_FOLDER / f"{group}.py"
        target.parent.mkdir(exist_ok=True)
        target.write_text(text, encoding="utf-8")
        written[group] = target.read_bytes()
    for group in GROUPS:
        ran = _python(str(root / NOTEBOOKS_FOLDER / f"{group}.py"), cwd=tmp_path)
        assert ran.returncode == 0, ran.stderr

    moved = root.rename(tmp_path / "moved")
    for group in ("map", "global"):
        ran = _python(str(moved / NOTEBOOKS_FOLDER / f"{group}.py"), cwd=tmp_path)
        assert ran.returncode == 0, ran.stderr

    copy = Project.open(moved).export(tmp_path / "exported")
    for group, held in written.items():
        assert (copy / NOTEBOOKS_FOLDER / f"{group}.py").read_bytes() == held


def test_a_notebook_names_the_first_run_its_group_draws_and_that_runs_study(
    grouped: Project,
) -> None:
    text = grouped.results.notebook("map")
    [run] = grouped.results.runs_of("one")
    relative = run.relative_to(grouped.root).as_posix()
    assert f"RUN = {relative!r}" in text
    assert f"STUDY = {run.parent.name!r}" in text


def _two_runs(project: Project) -> list[str]:
    [one] = project.results.runs_of("one")
    [other] = (run for run in project.results.runs_of("both") if run != one)
    return [run.relative_to(project.root).as_posix() for run in (other, one)]


def _copied(grouped: Project, tmp_path: Path) -> Project:
    # A copy, so that what a test writes leaves the module's project as it was.
    return Project.open(shutil.copytree(grouped.root, tmp_path / "project"))


def _import_marimo() -> None:
    # On Windows, importing Marimo makes the selector loop the process's, which starts no
    # subprocess: each browser test that ran after it in this process would fail as Playwright
    # starts. Python 3.14 deprecates the calls that set it and put it back.
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", r"'asyncio\.\w+' is deprecated", DeprecationWarning)
        policy = asyncio.get_event_loop_policy()
        try:
            importlib.import_module("marimo")
        finally:
            asyncio.set_event_loop_policy(policy)


def _defined(notebook: Path) -> dict[str, object]:
    # What the notebook's cells define, run here as Marimo runs them.
    _import_marimo()
    spec = importlib.util.spec_from_file_location("a_notebook_of_runs", notebook)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    _, defined = module.app.run()
    return dict(defined)


def test_ver146_a_notebook_of_two_runs_gives_their_records_in_its_project_and_after_a_move(
    grouped: Project, tmp_path: Path
) -> None:
    project = _copied(grouped, tmp_path)
    runs = _two_runs(project)
    records = [RunData.open(project.root / run).record.quantities for run in runs]
    trust = {run: project.runs.trust(run).document() for run in runs}
    assert records[0] != records[1]

    written = project.results.write_notebook("chosen", runs)
    assert written == project.root / NOTEBOOKS_FOLDER / "chosen.py"
    ran = _python(str(written), cwd=tmp_path)
    assert ran.returncode == 0, ran.stderr

    moved = project.root.rename(tmp_path / "moved")
    ran = _python(str(moved / NOTEBOOKS_FOLDER / "chosen.py"), cwd=tmp_path)
    assert ran.returncode == 0, ran.stderr

    defined = _defined(moved / NOTEBOOKS_FOLDER / "chosen.py")
    table = defined["quantities"]
    assert isinstance(table, list)
    for run, quantities in zip(runs, records, strict=True):
        assert {row["quantity"]: row[run] for row in table} == quantities
    assert defined["trust"] == trust
    comparison = defined["comparison"]
    assert isinstance(comparison, RunComparison)
    single = {key: value for key, value in records[0].items() if not isinstance(value, dict)}
    compared = {row.key: (row.first, row.second) for row in comparison.quantities}
    assert single
    assert {key: compared[key] for key in single} == {
        key: (value, records[1][key]) for key, value in single.items()
    }
    fields = defined["fields"]
    assert isinstance(fields, SolutionFields)
    held = Project.open(moved).results.fields(runs[0])
    assert held.whole[2]
    for read, stored in ((fields.whole[2], held.whole[2]), (fields.fluid[2], held.fluid[2])):
        assert read.keys() == stored.keys()
        for name, values in stored.items():
            np.testing.assert_array_equal(read[name], values, strict=True)


def test_ver146_a_notebook_of_one_run_compares_nothing(grouped: Project, tmp_path: Path) -> None:
    project = _copied(grouped, tmp_path)
    run = _two_runs(project)[0]
    defined = _defined(project.results.write_notebook("one-run", [project.root / run]))
    assert "comparison" not in defined
    assert defined["RUNS"] == (run,)


@pytest.mark.parametrize(
    ("name", "words"),
    [
        ("chosen", "is there already"),
        *((name, "is a plot group") for name in ("line", "LINE")),
        *((name, "is a Python module") for name in ("json", "scipy")),
        *(
            (name, "is not a notebook's name")
            for name in ("../x", "a/b", "a\\b", "..", ".hidden", "", "x" * 65, "{root}/x", "x\n")
        ),
    ],
)
def test_ver146_a_notebooks_name_that_is_taken_or_leaves_the_folder_is_refused(
    name: str, words: str, grouped: Project, tmp_path: Path
) -> None:
    project = _copied(grouped, tmp_path)
    runs = _two_runs(project)
    project.results.write_notebook("chosen", runs)
    before = tree(tmp_path)
    with pytest.raises(ProjectError, match=words):
        project.results.write_notebook(name.format(root=project.root), runs[:1])
    assert tree(tmp_path) == before


def test_ver146_a_run_that_is_not_one_of_the_projects_is_refused(
    grouped: Project, tmp_path: Path
) -> None:
    project = _copied(grouped, tmp_path)
    run = _two_runs(project)[0]
    before = tree(tmp_path)
    outside = grouped.root / run
    for runs in ([outside], [f"../project/{run}"], ["."], [], [run, f"./{run}"], [run, outside]):
        with pytest.raises(ProjectError):
            project.results.write_notebook("chosen", runs)
    with pytest.raises(MissingFileError):
        project.results.write_notebook("chosen", [f"{run}-lost"])
    assert tree(tmp_path) == before
