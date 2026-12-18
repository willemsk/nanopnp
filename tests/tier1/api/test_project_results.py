"""A project's results file reads back as written, takes in the comparisons once, and evaluates."""

from __future__ import annotations

import json
import shutil
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np
import pytest
import yaml
from pydantic import ValidationError

from nanopnp.api.case import Case
from nanopnp.api.project import Project, ProjectError
from nanopnp.api.results import RunData, differences, quantity_differences
from nanopnp.core.errors import InvalidValueError, UnknownNameError
from nanopnp.core.hashing import canonical, decode_floats
from nanopnp.gui.web.states import legacy_comparison
from nanopnp.io.case_paths import input_paths
from nanopnp.io.manifest import Manifest
from nanopnp.io.project import read_project
from nanopnp.io.results import (
    RESULTS_FILENAME,
    Column,
    ComparisonNode,
    Cut,
    DatasetNode,
    ErrorColumn,
    ExportLook,
    FileDefinitions,
    GlobalGroup,
    LineGroup,
    MapGroup,
    MapLayers,
    PointGroup,
    Probe,
    ResultsFile,
    ResultsFormatError,
    RevolutionNode,
    RunNode,
    SectionGroup,
    SetNode,
    SweepNode,
    read_results,
    write_results,
)
from nanopnp.io.variables import Variable
from nanopnp.post import export
from nanopnp.post.fields import FIELDS_FILENAME
from nanopnp.sweep.collect import DATASET_FILENAME, read_members
from nanopnp.sweep.run import MEMBERS_DIRNAME, MemberResult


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
    legacy_comparison(copy, "tube-bias", first, second)
    legacy_comparison(
        copy, "side", second, first, view="maps", range=[-0.1, 0.1], colour_map="viridis"
    )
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
    waiting = legacy_comparison(copy, "waiting", first, second)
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


def _with_groups(study: str, first: str, second: str) -> ResultsFile:
    held = _every_kind(study, first, second)
    return held.model_copy(
        update={
            "data": [*held.data, SweepNode(id="points", sweep="sweeps/points")],
            "probes": [*held.probes, Probe(id="p2", r_nm=1.0, z_nm=-2.0)],
            "plot_groups": [
                *held.plot_groups,
                MapGroup(
                    id="flow",
                    data="shown",
                    quantity="u_z",
                    layers=MapLayers(contours=False, arrows="u_m_s"),
                    scale="symlog",
                ),
                LineGroup(id="axial", data="tube-bias", cut="c1", quantities=["potential", "p_Pa"]),
                PointGroup(id="at-p", data="points", quantity="c_Na+_mol_m3", probes=["p1", "p2"]),
                GlobalGroup(id="iv", data=["points", "shown"], quantities=["current_A"]),
            ],
            "defaults_written": True,
        }
    )


def test_ver112_a_each_kind_of_plot_group_reads_back_as_written_and_an_old_file_as_it_did(
    tmp_path: Path,
) -> None:
    # A layer, a scale or a group's kind dropped at the write would draw another plot than the
    # one saved, with no error.
    written = ResultsFile.model_validate(
        _with_groups("s", "runs/s/aaaa", "runs/s/bbbb").model_dump(by_alias=True)
    )
    target = write_results(tmp_path, written)
    first = target.read_bytes()
    found = read_results(tmp_path)
    assert found == written
    assert [group.kind for group in found.plot_groups] == ["map", "map", "line", "point", "global"]
    write_results(tmp_path, found)
    assert target.read_bytes() == first

    old = tmp_path / "old"
    old.mkdir()
    (old / RESULTS_FILENAME).write_text(
        "schema: nanopnp/results/v0.9\n"
        "data:\n- {id: shown, kind: run, study: s}\n"
        "plot_groups:\n- {id: m, kind: map, data: shown, quantity: potential, mesh: true}\n",
        encoding="utf-8",
    )
    held = read_results(old)
    assert held is not None
    [group] = held.plot_groups
    assert isinstance(group, MapGroup)
    assert group.layers == MapLayers() and group.scale == "linear" and group.mesh
    assert not held.defaults_written


@pytest.mark.parametrize(
    "group",
    [
        "{id: g, kind: line, data: shown, cut: lost}",
        "{id: g, kind: line, data: lost, cut: c1}",
        "{id: g, kind: point, data: shown, probes: [p1]}",
        "{id: g, kind: point, data: points, probes: [lost]}",
        "{id: g, kind: global, data: [points, lost]}",
        "{id: g, kind: map, data: lost}",
    ],
)
def test_ver112_a_a_group_naming_what_the_file_lacks_is_refused_and_the_file_kept(
    group: str, tmp_path: Path
) -> None:
    # A group over a lost cut, probe or entry would draw nothing, or a sweep's plot over one run.
    project = Project.create(tmp_path / "project")
    target = project.root / RESULTS_FILENAME
    target.write_text(
        "schema: nanopnp/results/v0.9\n"
        "data:\n- {id: shown, kind: run, study: s}\n- {id: points, kind: sweep, sweep: sweeps/a}\n"
        "probes:\n- {id: p1, r_nm: 0.0, z_nm: 0.0}\ncuts:\n- {id: c1, axis: r, at_nm: 0.0}\n"
        f"plot_groups:\n- {group}\n",
        encoding="utf-8",
    )
    held = target.read_bytes()
    with pytest.raises(ProjectError, match=r"plot_groups|lost|sweep"):
        project.results.read()
    with pytest.raises(ProjectError):
        project.results.write(ResultsFile())
    assert target.read_bytes() == held


def test_ver112_a_a_comparison_moves_into_a_file_holding_a_line_group_over_its_cut(
    solved: _Solved, tmp_path: Path
) -> None:
    # The move checked the two lists alone: a line group's cut was missing from that check, so
    # every waiting comparison stayed an item for good.
    copy = Project.open(Project.open(solved.root).export(tmp_path / "copy"))
    copy.results.write(
        ResultsFile(
            data=[RunNode(id="shown", study=solved.study)],
            cuts=[Cut(id="c1", axis="z", at_nm=0.0)],
            plot_groups=[LineGroup(id="radial", data="shown", cut="c1")],
        )
    )
    first, second = copy.runs.of(solved.study)
    legacy_comparison(copy, "waiting", first, second)
    results = Project.open(copy.root).results.read()
    assert {node.id for node in results.data} == {"shown", "waiting"}
    assert {group.id for group in results.plot_groups} == {"radial", "waiting"}
    assert not (copy.root / "comparisons").exists()


def test_ver112_b_the_defaults_are_written_once_by_what_the_model_declares(
    solved: _Solved, tmp_path: Path
) -> None:
    # Defaults written at each read would put back a group the user deleted; ones not keyed by
    # the model would map a flow a model without flow never solved.
    copy = Project.open(Project.open(solved.root).export(tmp_path / "copy", store=True))
    copy.results.write(
        ResultsFile(
            data=[RunNode(id="shown", study=solved.study, run=solved.relative(solved.first))],
            plot_groups=[MapGroup(id="potential", data="shown", quantity="c_Cl-_mol_m3")],
        )
    )
    assert copy.results.defaults()
    results = copy.results.read()
    assert results.defaults_written
    [shown] = results.data
    assert shown == RunNode(id="shown", study=solved.study, run=solved.relative(solved.first))
    groups = {group.id: group for group in results.plot_groups}
    # The id the file held keeps its own group.
    assert isinstance(groups["potential"], MapGroup)
    assert groups["potential"].quantity == "c_Cl-_mol_m3"
    fields = RunData.open(solved.second).fields(write=True)
    assert fields is not None
    ions = {key.replace("+", "-"): key for key in fields.bulk_mol_m3}
    for name, key in ions.items():
        group = groups[name]
        assert isinstance(group, MapGroup) and group.quantity == key and group.data == "shown"
    # The case solves flow, so its velocity is mapped with its arrows.
    assert "u_m_s" in fields.fluid[2]
    flow = groups["u_z"]
    assert isinstance(flow, MapGroup) and flow.layers.arrows == "u_m_s"
    assert groups["axial"] == LineGroup(id="axial", data="shown", cut="axis")
    assert results.cuts == [Cut(id="axis", axis="r", at_nm=0.0)]
    assert "current-bias" not in groups  # no sweep varies the bias
    record = RunData.open(solved.second).record
    assert results.quantities == [
        key
        for key in ("current_A", "conductance_S", "transport_number", "currents_A", "bias_V")
        if key in record.quantities
    ]
    assert "current_A" in results.quantities

    held = (copy.root / RESULTS_FILENAME).read_bytes()
    assert not copy.results.defaults()
    copy.results.read()
    assert (copy.root / RESULTS_FILENAME).read_bytes() == held


def test_ver112_b_the_shown_run_follows_the_newest_run_whichever_study_solved_it(
    solved: _Solved, tmp_path: Path, cylindrical_pore_case: Path
) -> None:
    # A shown run tied to the first study's name would stay on that study once another is solved.
    copy = Project.open(Project.open(solved.root).export(tmp_path / "copy", store=True))
    # The shared project's results may hold another test's file, whose entry shown names a study.
    (copy.root / RESULTS_FILENAME).unlink(missing_ok=True)
    assert copy.results.defaults()
    shown = next(node for node in copy.results.read().data if node.id == "shown")
    assert shown == RunNode(id="shown")
    assert copy.results.runs_of("shown") == (copy.root / solved.relative(solved.second),)
    other = copy.import_case(Case.load(cylindrical_pore_case), "other")
    last = copy.session().run(copy.studies.case(other)).directory
    assert copy.results.runs_of("shown") == (last,)
    assert copy.results.problems() == ()


def test_ver112_e_a_moved_project_reads_its_runs_fields_from_its_own_store(
    tmp_path: Path, cylindrical_pore_case: Path
) -> None:
    # The record names the store it was written into; a moved project's run would say its solve
    # was removed, and no definition could be evaluated over it. The mesh is linked where it lies:
    # a run's case names its inputs by their absolute paths, which a move of a copied one breaks.
    project = Project.create(tmp_path / "built")
    study = project.import_case(Case.load(cylindrical_pore_case), link=True)
    run = project.session().run(project.studies.case(study)).directory
    relative = run.relative_to(project.root)
    (run / FIELDS_FILENAME).unlink(missing_ok=True)
    moved = Path(shutil.move(project.root, tmp_path / "moved"))
    reopened = Project.open(moved)
    data = RunData.open(moved / relative)
    with pytest.raises(UnknownNameError):
        data.write_fields()

    fields = reopened.results.fields(relative)
    assert (moved / relative / FIELDS_FILENAME).is_file()
    assert fields.model == RunData.open(moved / relative).fields().model  # type: ignore[union-attr]
    reopened.results.write(
        ResultsFile(data=[RunNode(id="shown", study=study, run=relative.as_posix())])
    )
    reopened.results.set_definition("bowl", Variable(expression="2*r + z", unit="nm"))
    r, z = np.array([0.0, 0.5, 1.0]), np.array([0.0, 1.0, -3.0])
    [bowl] = reopened.results.values("shown", "bowl", r, z)
    np.testing.assert_allclose(bowl, 2 * r + z, rtol=1e-12, atol=0.0)


@pytest.fixture
def copied_in(
    tmp_path: Path, cylindrical_pore_case: Path, monkeypatch: pytest.MonkeyPatch
) -> tuple[Path, Path, Path]:
    # A project whose mesh is copied into it, exported with its store, then moved: the copy and
    # the moved project each stand where no run of theirs was solved, the original gone.
    project = Project.create(tmp_path / "built")
    study = project.import_case(Case.load(cylindrical_pore_case))
    run = project.session().run(project.studies.case(study)).directory
    relative = run.relative_to(project.root)
    (run / FIELDS_FILENAME).unlink(missing_ok=True)
    exported = project.export(tmp_path / "exported", store=True)
    moved = Path(shutil.move(project.root, tmp_path / "moved"))
    # Fields restored from the same solve, by another test or this one's run, are kept in memory
    # by the solve's hash and would be read without the mesh.
    monkeypatch.setattr(export, "_RESTORED_FIELDS", {})
    return moved, exported, relative


def test_ver112_e_a_moved_projects_run_restores_its_fields_from_the_mesh_copied_into_it(
    copied_in: tuple[Path, Path, Path],
) -> None:
    # The run's case names the mesh at the original's folder, which no longer exists.
    moved, _, relative = copied_in
    Project.open(moved).results.fields(relative)
    assert (moved / relative / FIELDS_FILENAME).is_file()


def test_ver112_e_an_exported_copys_run_restores_its_fields_with_the_original_gone(
    copied_in: tuple[Path, Path, Path],
) -> None:
    _, exported, relative = copied_in
    Project.open(exported).results.fields(relative)
    assert (exported / relative / FIELDS_FILENAME).is_file()


def test_ver112_e_an_exported_copys_case_names_the_copys_mesh(
    copied_in: tuple[Path, Path, Path],
) -> None:
    # A copy whose case still named the original's mesh would read it while the original stood.
    _, exported, relative = copied_in
    meshes = set(
        input_paths(yaml.safe_load((exported / relative / "case.yaml").read_text())).values()
    )
    assert meshes and all(Path(each).is_relative_to(exported) for each in meshes)


def test_ver112_e_an_exported_copys_manifest_keeps_its_hash_and_embeds_the_case_beside_it(
    copied_in: tuple[Path, Path, Path],
) -> None:
    # A case rewritten in one file alone is refused by the run reader; a hash moved would no
    # longer be the record's.
    _, exported, relative = copied_in
    record = RunData.open(exported / relative).record
    manifest = Manifest.from_document(
        json.loads((exported / relative / "manifest.json").read_bytes())
    )
    assert manifest.hash == record.manifest
    assert manifest.case_text == (exported / relative / "case.yaml").read_text(encoding="utf-8")


def test_ver112_e_two_runs_differing_in_their_bias_alone_list_that_one_path(
    solved: _Solved,
) -> None:
    # A comparison names what its two runs differ in; a path left out, or one listed that both
    # share, would tell the user the wrong cause of the difference drawn.
    one, two = RunData.open(solved.first), RunData.open(solved.second)
    [(path, first, second)] = differences(one, two)
    assert path == "boundary_conditions.bias_V"
    assert (first, second) == (one.record.quantities["bias_V"], -0.02)
    assert differences(one, one) == ()


def test_ver114_two_runs_quantities_differ_by_second_less_first_with_its_share_of_the_first(
    solved: _Solved,
) -> None:
    # A comparison's table: each number both runs record and each species' current, in the first
    # record's order. A swapped pair flips every sign; a switch read as a number, or a species'
    # current dropped, changes the rows; a share of the second run's size misses the hand value.
    one, two = RunData.open(solved.first), RunData.open(solved.second)
    found = quantity_differences(one, two)
    expected = []
    for key, value in one.record.quantities.items():
        held = value if key == "currents_A" else {"": value}
        assert isinstance(held, dict)
        for name, each in held.items():
            path = f"{key}.{name}" if name else key
            other = two.record.quantities[key]
            other = other[name] if name else other
            if type(each) in (int, float) and type(other) in (int, float):
                expected.append((path, float(each), float(other)))
    assert [(row.key, row.first, row.second) for row in found] == expected
    keys = [row.key for row in found]
    assert "bias_V" in keys and "routes_checked" not in keys
    species = one.record.quantities["currents_A"]
    assert isinstance(species, dict)
    assert {f"currents_A.{name}" for name in species} <= set(keys)
    for row in found:
        assert row.difference == row.second - row.first
        assert row.share == (None if row.first == 0.0 else row.difference / abs(row.first))
    bias = next(row for row in found if row.key == "bias_V")
    assert bias.second == -0.02 and bias.difference != 0.0
    assert all(row.difference == 0.0 for row in quantity_differences(one, one))


@pytest.fixture
def swept_copy(solved: _Solved, tmp_path: Path) -> tuple[Path, list[str]]:
    # An export of solved holding a sweep whose two members name its two runs absolute, as a sweep
    # writes them, and a sweep entry over it; then exported again.
    first = Project.open(Project.open(solved.root).export(tmp_path / "first"))
    runs = [solved.relative(solved.first), solved.relative(solved.second)]
    sweep = first.root / "sweeps" / "bias"
    rows = []
    for index, run in enumerate(runs):
        member = MemberResult(
            index=index,
            point_id=f"p{index}",
            assignments={"boundary_conditions.bias_V": -0.01 * index},
            wave=0,
            status="ok",
            directory=str(first.root / run),
        )
        member.write(sweep / MEMBERS_DIRNAME)
        rows.append(member.row())
    (sweep / DATASET_FILENAME).write_bytes(canonical({"schema": "test", "rows": rows}) + b"\n")
    first.results.write(ResultsFile(data=[SweepNode(id="bias", sweep="sweeps/bias")]))
    second = first.export(tmp_path / "second")
    shutil.rmtree(first.root)
    return second, runs


def test_ver112_e_an_exported_sweeps_members_name_the_copys_runs(
    swept_copy: tuple[Path, list[str]],
) -> None:
    # A member left naming the first copy's run would read it, and nothing once it is gone.
    second, runs = swept_copy
    sweep = second / "sweeps" / "bias"
    named = [member.directory for member in read_members(sweep)]
    assert named == [str(second / run) for run in runs]
    dataset = decode_floats(json.loads((sweep / DATASET_FILENAME).read_bytes()))
    assert isinstance(dataset, dict)
    assert [row["directory"] for row in dataset["rows"]] == [str(second / run) for run in runs]


def test_ver112_e_a_moved_projects_sweep_reads_its_own_runs(
    swept_copy: tuple[Path, list[str]], tmp_path: Path
) -> None:
    # A move rewrites no member; one read as written would name a folder that no longer exists.
    second, runs = swept_copy
    moved = Path(shutil.move(second, tmp_path / "moved"))
    assert Project.open(moved).results.runs_of("bias") == tuple(moved / run for run in runs)


def test_ver112_b_a_comparison_named_shown_is_read_in_under_another_id_and_said(
    solved: _Solved, tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    # A comparison taking the shown run's id leaves no run to show and no defaults to write.
    copy = Project.open(Project.open(solved.root).export(tmp_path / "copy", store=True))
    (copy.root / RESULTS_FILENAME).unlink(missing_ok=True)
    first, second = copy.runs.of(solved.study)
    legacy_comparison(copy, "shown", first, second)
    with caplog.at_level("WARNING", logger="nanopnp.api.project.results"):
        results = Project.open(copy.root).results.read()
    assert [node.id for node in results.data] == ["shown-comparison"]
    assert [group.data for group in results.plot_groups] == ["shown-comparison"]
    assert "read in as shown-comparison" in caplog.text


def test_ver112_b_a_held_entry_shown_that_is_no_run_is_renamed_with_its_group(
    solved: _Solved, tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    # A file read in before shown was reserved keeps the fault unless its read renames the entry.
    copy = Project.open(Project.open(solved.root).export(tmp_path / "copy", store=True))
    runs = (solved.relative(solved.first), solved.relative(solved.second))
    copy.results.write(
        ResultsFile(
            data=[ComparisonNode(id="shown", runs=runs)],
            plot_groups=[
                MapGroup(id="shown", data="shown", view="difference"),
                MapGroup(id="other", data="shown", view="mirrored"),
            ],
        )
    )
    with caplog.at_level("WARNING", logger="nanopnp.api.project.results"):
        results = copy.results.read()
    assert results.data == [ComparisonNode(id="shown-comparison", runs=runs)]
    groups = {group.id: group.data for group in results.plot_groups}
    assert groups == {"shown-comparison": "shown-comparison", "other": "shown-comparison"}
    assert "comparison shown is read in as shown-comparison" in caplog.text


def test_ver112_b_the_defaults_write_the_shown_run_once_shown_is_renamed(
    solved: _Solved, tmp_path: Path
) -> None:
    copy = Project.open(Project.open(solved.root).export(tmp_path / "copy", store=True))
    runs = (solved.relative(solved.first), solved.relative(solved.second))
    copy.results.write(ResultsFile(data=[ComparisonNode(id="shown", runs=runs)]))
    assert copy.results.defaults()
    shown = next(node for node in copy.results.read().data if node.id == "shown")
    assert shown == RunNode(id="shown")


def _extended_kinds(study: str, first: str, second: str) -> ResultsFile:
    held = _with_groups(study, first, second)
    return held.model_copy(
        update={
            "data": [
                *held.data,
                SetNode(id="overlaid", runs=[first, second]),
                DatasetNode(
                    id="measured",
                    file="inputs/iv.csv",
                    x=Column(column="V (mV)", key="bias_V", unit="mV"),
                    y=Column(column="I", key="current_A", unit="pA"),
                    error=ErrorColumn(column="dI", unit="pA"),
                ),
            ],
            "cuts": [*held.cuts, Cut(id="slant", axis="points", ends_nm=((0.0, -3.0), (1.5, 3.0)))],
            "plot_groups": [
                *held.plot_groups,
                MapGroup(
                    id="flow-lines",
                    data="tube-bias",
                    quantity="u_z",
                    view="relative",
                    relative_floor=1e-6,
                    layers=MapLayers(streamlines="u_m_s"),
                    export=ExportLook(figure="png", width_mm=175, dpi=600, data="vtu"),
                ),
                LineGroup(id="slanted", data="overlaid", cut="slant"),
                SectionGroup(
                    id="sections",
                    data="overlaid",
                    quantities=["potential", "c_K+_mol_m3"],
                    measure="integral",
                    current=True,
                    export=ExportLook(figure="svg", data="npz"),
                ),
                GlobalGroup(
                    id="measured-iv", data=["points", "overlaid", "measured"], residuals=False
                ),
            ],
        }
    )


def test_ver114_h_each_new_key_reads_back_as_written_and_writes_the_same_bytes(
    tmp_path: Path,
) -> None:
    # A key dropped or defaulted at the write would draw another plot than the one saved.
    written = ResultsFile.model_validate(
        _extended_kinds("s", "runs/s/aaaa", "runs/s/bbbb").model_dump(by_alias=True)
    )
    target = write_results(tmp_path, written)
    first = target.read_bytes()
    found = read_results(tmp_path)
    assert found == written
    assert [node.kind for node in found.data][-2:] == ["set", "dataset"]
    assert [group.kind for group in found.plot_groups][-4:] == ["map", "line", "section", "global"]
    write_results(tmp_path, found)
    assert target.read_bytes() == first


def test_ver114_h_a_file_written_before_the_new_keys_reads_as_it_did(tmp_path: Path) -> None:
    # A tightened check would refuse a project's results written by the release before, and a
    # line group over a revolution is one such file.
    (tmp_path / RESULTS_FILENAME).write_text(
        "schema: nanopnp/results/v0.9\n"
        "data:\n- {id: shown, kind: run, study: s}\n- {id: turned, kind: revolution, of: shown}\n"
        "cuts:\n- {id: c1, axis: z, at_nm: 1.5}\n"
        "plot_groups:\n"
        "- {id: m, kind: map, data: shown, quantity: potential,"
        " layers: {surface: true, contours: true, outline: true, arrows: u_m_s}}\n"
        "- {id: l, kind: line, data: turned, cut: c1}\n"
        "- {id: g, kind: global, data: [shown]}\n",
        encoding="utf-8",
    )
    held = read_results(tmp_path)
    assert held is not None
    assert held.cuts == [Cut(id="c1", axis="z", at_nm=1.5)]
    assert held.cuts[0].ends_nm is None
    mapped, lined, plotted = held.plot_groups
    assert isinstance(mapped, MapGroup) and isinstance(lined, LineGroup)
    assert isinstance(plotted, GlobalGroup)
    assert mapped.layers == MapLayers(arrows="u_m_s") and mapped.layers.streamlines is None
    assert mapped.relative_floor is None
    assert lined.data == "turned"
    assert plotted.residuals
    assert all(group.export == ExportLook() for group in held.plot_groups)


@pytest.mark.parametrize(
    "group",
    [
        "{id: g, kind: map, data: overlaid}",
        "{id: g, kind: map, data: measured}",
        "{id: g, kind: line, data: measured, cut: c1}",
        "{id: g, kind: section, data: turned}",
        "{id: g, kind: section, data: measured}",
        "{id: g, kind: line, data: shown, cut: c1, export: {data: vtu}}",
    ],
)
def test_ver114_h_a_group_the_new_kinds_cannot_draw_is_refused(group: str, tmp_path: Path) -> None:
    # A map over a set or a line over a measured file would draw one run of many, or nothing.
    (tmp_path / RESULTS_FILENAME).write_text(
        "schema: nanopnp/results/v0.9\n"
        "data:\n- {id: shown, kind: run, study: s}\n- {id: turned, kind: revolution, of: shown}\n"
        "- {id: overlaid, kind: set, runs: [runs/s/a, runs/s/b]}\n"
        "- {id: measured, kind: dataset, file: inputs/iv.csv,"
        " x: {column: V, key: bias_V, unit: V}, y: {column: I, key: current_A, unit: A}}\n"
        "cuts:\n- {id: c1, axis: r, at_nm: 0.0}\n"
        f"plot_groups:\n- {group}\n",
        encoding="utf-8",
    )
    with pytest.raises(ResultsFormatError):
        read_results(tmp_path)


@pytest.mark.parametrize(
    "cut",
    [
        {"axis": "points", "ends_nm": ((0.0, 1.0), (0.0, 1.0))},
        {"axis": "points", "ends_nm": ((-0.5, 1.0), (1.0, 1.0))},
        {"axis": "points", "at_nm": 0.0, "ends_nm": ((0.0, 0.0), (1.0, 1.0))},
        {"axis": "r"},
        {"axis": "z", "at_nm": 0.0, "ends_nm": ((0.0, 0.0), (1.0, 1.0))},
    ],
)
def test_ver114_h_a_cut_placed_twice_or_off_the_half_plane_is_refused(
    cut: dict[str, object],
) -> None:
    # A cut with both a position and two ends would be drawn by one and sampled by the other.
    with pytest.raises(ValidationError):
        Cut.model_validate({"id": "c", **cut})


def test_ver114_h_a_sets_run_with_no_record_and_a_dataset_with_no_file_are_each_a_problem(
    solved: _Solved, tmp_path: Path
) -> None:
    copy = Project.open(Project.open(solved.root).export(tmp_path / "copy"))
    first, second = (solved.relative(run) for run in (solved.first, solved.second))
    copy.results.write(
        ResultsFile(
            data=[
                RunNode(id="shown", study=solved.study),
                SetNode(id="overlaid", runs=[first, second]),
                SetNode(id="half-lost", runs=[first, "runs/lost"]),
                DatasetNode(
                    id="measured",
                    file="inputs/absent.csv",
                    x=Column(column="V", key="bias_V", unit="V"),
                    y=Column(column="I", key="current_A", unit="A"),
                ),
            ]
        )
    )
    assert copy.results.runs_of("overlaid") == (copy.root / first, copy.root / second)
    assert copy.results.runs_of("measured") == ()
    problems = copy.results.problems()
    assert [problem.where for problem in problems] == ["half-lost", "measured"]
    assert "runs/lost" in problems[0].message
    assert "inputs/absent.csv" in problems[1].message


def test_ver114_h_a_measured_file_refused_on_its_read_leaves_no_copy_so_a_corrected_one_is_taken(
    tmp_path: Path,
) -> None:
    # A copy left behind by a refused read would hold the name in inputs/, and the corrected
    # file, different, would be refused as another file of that name.
    project = Project.create(tmp_path / "project")
    x = Column(column="V", key="bias_V", unit="mV")
    y = Column(column="I", key="current_A", unit="pA")
    measured = tmp_path / "upload" / "iv.csv"
    measured.parent.mkdir()
    measured.write_text("V,I\n100,abc\n", encoding="utf-8")
    with pytest.raises(InvalidValueError, match="line 2 of the column I"):
        project.results.add_dataset(measured, x=x, y=y)
    assert not (project.root / "inputs" / "iv.csv").exists()
    assert project.results.read().data == []
    measured.write_text("V,I\n100,12\n", encoding="utf-8")
    assert project.results.add_dataset(measured, x=x, y=y, label="Measured") == "iv"
    [node] = project.results.read().data
    assert node == DatasetNode(id="iv", label="Measured", file="inputs/iv.csv", x=x, y=y)
    assert (project.root / "inputs" / "iv.csv").read_bytes() == measured.read_bytes()
    found = project.results.dataset("iv")
    np.testing.assert_allclose([found.x[0], found.y[0]], [0.1, 12e-12], rtol=1e-12)


def test_ver114_f_measured_files_residuals_are_read_against_each_swept_line_it_shares_keys_with(
    swept_copy: tuple[Path, list[str]], tmp_path: Path
) -> None:
    # The library's residuals of a global group: at the bias each run recorded, so a point read at
    # the assigned bias, or a sweep over another key, misses the hand value of the line between
    # the two runs; a point beyond them is left out.
    second, _ = swept_copy
    project = Project.open(second)
    sweep = second / "sweeps" / "bias"
    records = []
    for member in read_members(sweep):
        assert member.directory is not None
        quantities = RunData.open(member.directory).record.quantities
        replace(member, quantities=quantities).write(sweep / MEMBERS_DIRNAME)
        bias, current = quantities["bias_V"], quantities["current_A"]
        assert isinstance(bias, float) and isinstance(current, float)
        records.append((bias, current))
    (b1, i1), (b2, i2) = records
    middle = 0.5 * (b1 + b2)
    measured = tmp_path / "iv.csv"
    measured.write_text(f"V,I\n{middle!r},0.0\n{max(b1, b2) + 1.0!r},0.0\n", encoding="utf-8")
    project.results.add_dataset(
        measured,
        x=Column(column="V", key="bias_V", unit="V"),
        y=Column(column="I", key="current_A", unit="A"),
        id="iv",
    )
    held = project.results.read()
    project.results.write(
        held.model_copy(update={"plot_groups": [GlobalGroup(id="iv-bias", data=["bias", "iv"])]})
    )
    [found] = project.results.residuals("iv-bias")
    assert (found.dataset, found.sweep, found.line) == ("iv", "bias", "")
    assert (found.residuals.count, found.residuals.left_out) == (1, 1)
    hand = i1 + (i2 - i1) * (middle - b1) / (b2 - b1)
    np.testing.assert_allclose(found.residuals.residual, [hand], rtol=1e-12)
    no_current = GlobalGroup(id="iv-bias", data=["bias", "iv"], quantities=["conductance_S"])
    project.results.write(held.model_copy(update={"plot_groups": [no_current]}))
    assert project.results.residuals("iv-bias") == ()
