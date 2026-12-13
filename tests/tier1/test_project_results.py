"""A project's results file reads back as written, takes in the comparisons once, and evaluates."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pytest

from nanopnp.api.case import Case
from nanopnp.api.project import Project, ProjectError
from nanopnp.io.project import read_project
from nanopnp.io.results import (
    RESULTS_FILENAME,
    ComparisonNode,
    Cut,
    FileDefinitions,
    MapGroup,
    Probe,
    ResultsFile,
    ResultsFormatError,
    RevolutionNode,
    RunNode,
    SweepNode,
    read_results,
    write_results,
)
from nanopnp.io.variables import Variable


@dataclass(frozen=True)
class _Solved:
    root: Path
    study: str
    first: Path
    second: Path

    def relative(self, run: Path) -> str:
        return run.relative_to(self.root).as_posix()


@pytest.fixture(scope="module")
def solved(tmp_path_factory: pytest.TempPathFactory, cylindrical_pore_case: Path) -> _Solved:
    project = Project.create(tmp_path_factory.mktemp("results") / "project")
    study = project.import_case(Case.load(cylindrical_pore_case))
    first = project.session().run(project.studies.case(study)).directory
    project.studies.set_value(study, "boundary_conditions.bias_V", -0.02)
    second = project.session().run(project.studies.case(study)).directory
    assert first != second
    return _Solved(project.root, study, first, second)


def _every_kind(study: str, first: str, second: str) -> ResultsFile:
    return ResultsFile(
        data=[
            RunNode(id="shown", study=study),
            RunNode(id="named", label="The first run", study=study, run=first),
            SweepNode(id="bias", sweep="sweeps/absent"),
            ComparisonNode(id="tube-bias", runs=(first, second)),
            RevolutionNode(id="turned", of="shown"),
        ],
        definitions=FileDefinitions(
            shown=["space_charge"],
            own={
                "k": Variable(value=2.0, unit="1/nm"),
                "bowl": Variable(expression="k*r**2 + z", unit="nm"),
            },
        ),
        probes=[Probe(id="p1", r_nm=0.0, z_nm=0.0)],
        cuts=[Cut(id="c1", axis="r", at_nm=0.0)],
        quantities=["current_A", "conductance_S"],
        plot_groups=[
            MapGroup(id="tube-bias", data="tube-bias", view="difference", range=(-0.1, 0.1)),
        ],
    )


def test_ver109_a_the_results_file_reads_back_as_written_and_writes_the_same_bytes(
    tmp_path: Path,
) -> None:
    written = _every_kind("run-probe", "runs/run-probe/aaaa", "runs/run-probe/bbbb")
    target = write_results(tmp_path, written)
    first = target.read_bytes()
    assert read_results(tmp_path) == written
    write_results(tmp_path, read_results(tmp_path) or ResultsFile())
    assert target.read_bytes() == first


def test_ver109_a_each_entry_reads_its_runs_and_a_lost_sweep_is_one_problem(
    solved: _Solved,
) -> None:
    project = Project.open(solved.root)
    written = _every_kind(
        solved.study, solved.relative(solved.first), solved.relative(solved.second)
    )
    target = project.results.write(written)
    first = target.read_bytes()
    assert project.results.read() == written
    project.results.write(project.results.read())
    assert target.read_bytes() == first

    assert project.results.runs_of("shown") == (solved.second,)
    assert project.results.runs_of("named") == (solved.first,)
    assert project.results.runs_of("tube-bias") == (solved.first, solved.second)
    assert project.results.runs_of("turned") == (solved.second,)
    [problem] = project.results.problems()
    assert problem.where == "bias"


def test_ver109_b_the_comparisons_are_read_in_once_at_the_first_read_and_not_at_opening(
    solved: _Solved, tmp_path: Path
) -> None:
    copy = Project.open(Project.open(solved.root).export(tmp_path / "copy"))
    first, second = copy.runs.of(solved.study)
    copy.runs.new_comparison("tube-bias", first, second)
    copy.runs.new_comparison("side", second, first)
    copy.runs.set_comparison("side", view="maps", range=[-0.1, 0.1], colour_map="viridis")
    folder = copy.root / "comparisons"
    target = copy.root / RESULTS_FILENAME

    reopened = Project.open(copy.root)
    assert sorted(path.name for path in folder.iterdir()) == ["side.yaml", "tube-bias.yaml"]
    assert not target.exists()

    results = reopened.results.read()
    one, two = (run.relative_to(copy.root).as_posix() for run in (first, second))
    nodes = {node.id: node for node in results.data}
    groups = {group.id: group for group in results.plot_groups}
    assert nodes == {
        "side": ComparisonNode(id="side", runs=(two, one)),
        "tube-bias": ComparisonNode(id="tube-bias", runs=(one, two)),
    }
    assert {group.data for group in groups.values()} == {"side", "tube-bias"}
    assert groups["side"].quantity == groups["tube-bias"].quantity == "potential"
    assert (groups["side"].view, groups["tube-bias"].view) == ("side_by_side", "difference")
    assert (groups["side"].colour_map, groups["tube-bias"].colour_map) == ("viridis", None)
    assert (groups["side"].range, groups["tube-bias"].range) == ((-0.1, 0.1), None)
    assert not folder.exists()
    assert read_project(copy.root).library.comparisons == []
    held = target.read_bytes()
    assert Project.open(copy.root).results.read() == results
    assert target.read_bytes() == held

    folder.mkdir()
    listed = folder / "listed.yaml"
    listed.write_text("- side\n- tube-bias\n", encoding="utf-8")
    again = Project.open(copy.root)
    assert again.results.read() == results
    assert listed.is_file()
    assert target.read_bytes() == held
    assert again.items("comparison") == ("listed",)
    held_by = [problem.item for problem in again.problems()]
    assert held_by.count("comparison/listed") == 1


def test_ver109_d_a_refused_results_file_is_never_written_over_and_the_project_opens(
    solved: _Solved, tmp_path: Path
) -> None:
    copy = Project.open(Project.open(solved.root).export(tmp_path / "copy"))
    target = copy.root / RESULTS_FILENAME
    target.write_text("schema: nanopnp/results/v0.1\n", encoding="utf-8")
    first, second = copy.runs.of(solved.study)
    waiting = copy.runs.new_comparison("waiting", first, second)
    held = target.read_bytes(), waiting.read_bytes()
    reopened = Project.open(copy.root)
    with pytest.raises(ProjectError, match=r"v0\.1") as refused:
        reopened.results.write(ResultsFile())
    assert refused.value.file == str(target)
    with pytest.raises(ProjectError, match=r"v0\.1"):
        reopened.results.read()
    assert (target.read_bytes(), waiting.read_bytes()) == held


def test_ver109_d_a_results_file_of_another_schema_is_refused_naming_the_file(
    tmp_path: Path,
) -> None:
    target = tmp_path / RESULTS_FILENAME
    target.write_text("schema: nanopnp/results/v0.1\n", encoding="utf-8")
    with pytest.raises(ResultsFormatError, match=r"nanopnp/results/v0\.1") as refused:
        read_results(tmp_path)
    assert refused.value.file == str(target)
    assert read_results(tmp_path / "none") is None
