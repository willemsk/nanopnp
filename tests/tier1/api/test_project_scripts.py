"""A plot group's script and notebook give what the library samples, each run on its own."""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from nanopnp.api.project import Project
from nanopnp.io.project import NOTEBOOKS_FOLDER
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
