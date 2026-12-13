"""A project's results file reads back as written, takes in the comparisons once, and evaluates."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pytest

from nanopnp.api.case import Case
from nanopnp.api.project import Project, ProjectError
from nanopnp.api.results import RunData
from nanopnp.io.project import read_project
from nanopnp.io.results import (
    RESULTS_FILENAME,
    ComparisonNode,
    Cut,
    FileDefinitions,
    MapGroup,
    Probe,
    ResultsFile,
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


def test_ver109_a_the_following_entry_passes_over_a_walk_stopped_before_its_solve(
    solved: _Solved, tmp_path: Path
) -> None:
    copy = Project.open(Project.open(solved.root).export(tmp_path / "copy"))
    stopped = copy.session().run(copy.studies.case(solved.study), upto="mesh").directory
    assert copy.runs.newest_first(solved.study)[0] == stopped
    copy.results.write(ResultsFile(data=[RunNode(id="shown", study=solved.study)]))
    assert copy.results.runs_of("shown") == (copy.root / solved.relative(solved.second),)
    assert copy.results.problems() == ()


def test_ver109_a_a_run_entry_naming_no_study_of_the_project_is_one_problem(
    solved: _Solved, tmp_path: Path
) -> None:
    copy = Project.open(Project.open(solved.root).export(tmp_path / "copy"))
    copy.results.write(
        ResultsFile(
            data=[
                RunNode(id="shown", study=solved.study),
                RunNode(id="lost", study="no-such-study"),
            ]
        )
    )
    [problem] = copy.results.problems()
    assert problem.where == "lost"
    assert "no-such-study" in problem.message


def test_ver109_a_a_run_entry_following_a_study_not_yet_run_is_no_problem(
    solved: _Solved, tmp_path: Path, cylindrical_pore_case: Path
) -> None:
    copy = Project.open(Project.open(solved.root).export(tmp_path / "copy"))
    fresh = copy.import_case(Case.load(cylindrical_pore_case), "fresh")
    assert copy.runs.of(fresh) == ()
    copy.results.write(ResultsFile(data=[RunNode(id="waiting", study=fresh)]))
    assert copy.results.problems() == ()
    assert copy.results.runs_of("waiting") == ()


def test_ver109_b_the_comparisons_are_read_in_once_at_the_first_read_and_not_at_opening(
    solved: _Solved, tmp_path: Path
) -> None:
    original = Project.open(solved.root)
    copy = Project.open(original.export(tmp_path / "copy"))
    # A following entry of the copy follows the run the original's does: each record keeps its time.
    for run in original.runs.of(solved.study):
        copied = copy.root / solved.relative(run) / "run.json"
        assert copied.stat().st_mtime_ns == (run / "run.json").stat().st_mtime_ns
    first, second = copy.runs.of(solved.study)
    copy.runs.new_comparison("tube-bias", first, second)
    copy.runs.new_comparison("side", second, first)
    copy.runs.set_comparison("side", view="maps", range=[-0.1, 0.1], colour_map="viridis")
    folder = copy.root / "comparisons"
    target = copy.root / RESULTS_FILENAME
    # Another test may have written the original's results; this one starts with none.
    target.unlink(missing_ok=True)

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


def _same(actual: np.ndarray, expected: np.ndarray) -> None:
    np.testing.assert_array_equal(np.isnan(actual), np.isnan(expected))
    held = ~np.isnan(expected)
    assert held.any()
    np.testing.assert_allclose(actual[held], expected[held], rtol=1e-12, atol=0.0)


def test_ver109_c_a_definition_of_the_file_is_evaluated_and_a_refused_one_is_named(
    solved: _Solved,
) -> None:
    project = Project.open(solved.root)
    project.results.write(
        ResultsFile(
            data=[
                RunNode(id="named", study=solved.study, run=solved.relative(solved.first)),
                ComparisonNode(
                    id="tube-bias",
                    runs=(solved.relative(solved.first), solved.relative(solved.second)),
                ),
            ]
        )
    )
    project.results.set_definition("k", Variable(value=2.0, unit="1/nm"))
    project.results.set_definition("bowl", Variable(expression="k*r**2 + z", unit="nm"))
    project.results.set_definition("sodium", Variable(expression="c_Na*k*r", unit="mol/m^3"))
    project.results.set_definition("potassium", Variable(expression="c_K", unit="mol/m^3"))

    fields = RunData.open(solved.first).fields(write=True)
    assert fields is not None
    points_nm = fields.whole[0] * 1e9
    generator = np.random.default_rng(109)
    r = generator.uniform(points_nm[:, 0].min(), points_nm[:, 0].max(), 1_000)
    z = generator.uniform(points_nm[:, 1].min(), points_nm[:, 1].max(), 1_000)

    [bowl] = project.results.values("named", "bowl", r, z)
    _same(bowl, 2.0 * r**2 + z)
    first, second = project.results.values("tube-bias", "sodium", r, z)
    for run, found in ((solved.first, first), (solved.second, second)):
        located = RunData.open(run).fields()
        assert located is not None
        _same(found, located.locate(r, z).read("c_Na+_mol_m3") * 2.0 * r)
    # The membrane's points hold no fluid field.
    assert np.isnan(first).any()
    assert not np.array_equal(first, second, equal_nan=True)

    definitions, problems = project.results.definitions(solved.first)
    assert [problem.where for problem in problems] == ["potassium"]
    assert "c_K" in problems[0].message
    assert {"k", "bowl", "sodium"} <= set(definitions.names)
    with pytest.raises(ProjectError, match="c_K"):
        project.results.values("named", "potassium", r, z)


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
        reopened.results.set_definition("k", Variable(value=1.0, unit="1/nm"))
    with pytest.raises(ProjectError, match=r"v0\.1"):
        reopened.results.read()
    assert (target.read_bytes(), waiting.read_bytes()) == held
