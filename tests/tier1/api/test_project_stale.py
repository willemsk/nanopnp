"""Which runs an edit of a model leaves out of date, and which it does not (VER-119, VER-124)."""

from __future__ import annotations

import dataclasses
import json
import shutil
import sys
from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pytest
import yaml

from nanopnp import Project
from nanopnp.api.case import Case
from nanopnp.api.project.runs import ProjectRuns, Staleness
from nanopnp.api.project.runs import read as project_runs
from nanopnp.api.results import RunData
from nanopnp.api.session import Session
from nanopnp.cli import main
from nanopnp.core.errors import EXIT_OK
from nanopnp.core.paths import CORRECTIONS_DIR
from nanopnp.io.artefact import CASE_SCHEMA
from nanopnp.io.case import CaseDocument, CaseValidationError
from nanopnp.io.case_paths import input_paths, schema_default
from nanopnp.io.manifest import Manifest
from nanopnp.io.models import MODEL_KINDS, SCHEMAS, ModelKind, read_model_file
from nanopnp.io.stamps import Stamped
from nanopnp.io.store import Store
from nanopnp.pipeline.run import CORRECTIONS_DIRNAME, open_run, read_run
from nanopnp.solve.state import LostRecordError
from nanopnp.sweep.collect import read_members
from nanopnp.validation.charged_tube import write_charged_tube

BIAS = "boundary_conditions.bias_V"
SALT = "electrolyte.concentration_M"
SCALE = "numerics.mesh.size_scale"
PH = "charge.ph"
TUBE = "charged-tube"
SET = "inputs/salt.yaml"


@dataclass
class Solved:
    # A project and its runs, each by a short name; `unsolved` stopped at its mesh.
    project: Project
    runs: dict[str, str]

    def read(self, name: str) -> Staleness:
        return self.project.runs.staleness(self.runs[name])

    def stale(self) -> set[str]:
        return {name for name in self.runs if self.read(name).stale}


def _study(project: Project, name: str, models: tuple[str, str, str]) -> None:
    if name not in project.items("study"):
        project.studies.new(name, *models)
    project.studies.set_value(name, "numerics.continuation", "none")
    project.studies.set_value(name, "outputs", ["fields"])


def _run(project: Project, study: str, upto: str | None = None) -> str:
    result = project.session().run(project.studies.case(study), **({"upto": upto} if upto else {}))
    return result.directory.relative_to(project.root).as_posix()


@pytest.fixture(scope="module")
def solved(tmp_path_factory: pytest.TempPathFactory) -> Solved:
    # `own`: the tube's study, which overrides the concentration and writes the mesh's size at its
    # model's own value. `at` and `off`: the points of its sweep of the bias, `at` the model's own.
    # `forked`: a study of the tube's models but a fork of its physics model, which holds the
    # concentration. `other`: a study of copies. `wide` and `narrow`: a sweep over two copies of
    # the continuum model.
    root = tmp_path_factory.mktemp("stale")
    project = Project.create(root / "project")
    project.import_case(Case.load(write_charged_tube(root / "tube")))
    models, studies = project.models, project.studies
    models.choose_physics(TUBE, "poisson")
    for kind in MODEL_KINDS:
        models.derive(kind, TUBE, "other", {})
    models.derive("continuum", TUBE, "wide", {})
    models.derive("continuum", TUBE, "narrow", {SCALE: 6.0})
    shutil.copyfile(CORRECTIONS_DIR / "willems2020_nacl.yaml", project.root / SET)
    models.set_value("physics", TUBE, "electrolyte.parameters", "../../inputs/salt.yaml")
    models.fork("physics", TUBE, "half", {SALT: 0.5})
    _study(project, TUBE, (TUBE, TUBE, TUBE))
    studies.set_value(TUBE, SALT, 0.3)
    studies.set_value(TUBE, SCALE, 5.0)
    _study(project, "forked", (TUBE, TUBE, "half"))
    _study(project, "other", ("other", "other", "other"))
    _study(project, "sized", ("other", "wide", "other"))
    session = project.session()
    runs = {
        "own": _run(project, TUBE),
        "forked": _run(project, "forked"),
        "other": _run(project, "other"),
        "unsolved": _run(project, "other", "mesh"),
    }
    files = [f"../models/continuum/{name}.yaml" for name in ("wide", "narrow")]
    for study, axis, values, names in (
        (TUBE, BIAS, [0.05, 0.1], ("at", "off")),
        ("sized", "models.continuum", files, ("wide", "narrow")),
    ):
        swept = session.sweep(studies.case(study), axis=axis, values=values)
        for name, member in zip(names, read_members(swept.directory), strict=True):
            assert member.directory is not None, member.error
            found = project.runs.member(swept.directory, member.directory)
            runs[name] = found.resolve().relative_to(project.root).as_posix()
    return Solved(project, runs)


@pytest.fixture
def copied(solved: Solved, tmp_path: Path) -> Solved:
    # A copy each test edits; its records keep the folder they were written in.
    shutil.copytree(solved.project.root, tmp_path / "moved")
    return Solved(Project.open(tmp_path / "moved"), solved.runs)


def test_ver119_b_a_fresh_run_is_current_where_it_was_made_and_where_its_project_moved(
    solved: Solved, copied: Solved
) -> None:
    for found in (solved, copied):
        assert {name: found.read(name) for name in found.runs} == dict.fromkeys(
            found.runs, Staleness()
        )
    # With every model's file written again, the values are compared and not the files' bytes.
    for kind in MODEL_KINDS:
        for name in copied.project.items(kind):
            path = copied.project.path(kind, name)
            path.write_text("# touched\n" + path.read_text("utf-8"), "utf-8")
    assert {name: copied.read(name).changes for name in copied.runs} == dict.fromkeys(
        copied.runs, ()
    )


def _drop(project: Project, run: str, stage: str) -> None:
    record = json.loads((project.root / run / "run.json").read_text("utf-8"))
    for entry in (project.root / "store").rglob(record["artefacts"][stage]["hash"]):
        shutil.rmtree(entry)


# QR-12, section 5.3.2
def test_a_moved_projects_run_is_read_from_the_store_that_still_shows_its_correction_file(
    copied: Solved,
) -> None:
    run, results = copied.runs["own"], copied.project.results
    _drop(copied.project, run, "materials")
    assert results.fields(run).model == "poisson"
    # With that store gone too, nothing shows what the file held at the solve.
    _drop(copied.project, copied.runs["forked"], "materials")
    record = copied.project.root / copied.runs["forked"] / "run.json"
    body = json.loads(record.read_text("utf-8"))
    record.write_text(json.dumps({**body, "store": str(record.parent / "gone")}), "utf-8")
    with pytest.raises(LostRecordError, match="no longer holds the record"):
        results.fields(copied.runs["forked"])


# FR-26
def test_a_run_whose_figure_is_refused_still_shows_its_table(copied: Solved) -> None:
    run = copied.runs["own"]
    _drop(copied.project, run, "materials")
    opened = open_run(copied.project.root / run, store=Store(copied.project.root / "store"))
    shown = opened._repr_mimebundle_()["text/html"]
    assert "10 solve" in shown
    assert "no longer holds the record" in shown


type Edit = tuple[ModelKind, str, str, object]

# Each edit of a model with the runs it leaves out of date, by hand.
EDITS: dict[str, tuple[Edit, set[str]]] = {
    "a value no study sets": (("physics", TUBE, BIAS, 0.2), {"own", "forked"}),
    "a value the study overrides, and the fork holds": (("physics", TUBE, SALT, 2.0), set()),
    "a value the study writes at its model's own": (("continuum", TUBE, SCALE, 6.0), {"forked"}),
    "a value of the fork": (("physics", "half", SALT, 0.7), {"forked"}),
    "a value of another study's model": (
        ("physics", "other", SALT, 0.7),
        {"other", "unsolved", "wide", "narrow"},
    ),
    "a value of one member's model": (("continuum", "narrow", SCALE, 7.0), {"narrow"}),
}


@pytest.mark.parametrize("name", EDITS)
def test_ver119_b_c_an_edit_leaves_stale_the_runs_it_changes_and_its_impact_names_them(
    copied: Solved, name: str
) -> None:
    (kind, model, path, value), stale = EDITS[name]
    project = copied.project
    before = {file: file.read_bytes() for file in project.root.rglob("*") if file.is_file()}
    impact = project.models.impact(kind, model, {path: value})
    assert set(impact.runs) == {copied.runs[run] for run in stale - {"unsolved"}}
    after = {file: file.read_bytes() for file in project.root.rglob("*") if file.is_file()}
    assert after == before, "the impact writes nothing"

    project.models.set_value(kind, model, path, value)
    assert copied.stale() == stale
    for run in stale:
        [change] = copied.read(run).changes
        assert (change[0], change[2], change[4]) == (kind, path, value), run
        assert change[1] == ("half" if run == "forked" and kind == "physics" else model)
    assert project.models.impact(kind, model, {path: value}).runs == (), "no run is left to reach"


def test_ver126_i_a_study_stands_at_the_newest_run_of_its_case_and_inputs_as_they_are_now(
    solved: Solved, copied: Solved
) -> None:
    # A run is not stale where its study's own value moved, so that alone would show a conductance
    # of another case as the study's.
    for found in (solved, copied):
        for study, name in ((TUBE, "own"), ("forked", "forked"), ("other", "other")):
            run = found.project.runs.standing(study)
            assert run == found.project.root / found.runs[name], "a stopped walk is no whole run"
    project = copied.project
    own = project.root / copied.runs["own"]
    project.studies.set_value(TUBE, SALT, 0.4)
    assert not copied.read("own").stale
    assert project.runs.standing(TUBE) is None
    project.studies.set_value(TUBE, SALT, 0.3)
    assert project.runs.standing(TUBE) == own
    location = project.root / SET
    text = location.read_text("utf-8")
    location.write_text(text + "# corrected\n", "utf-8")
    assert project.runs.standing(TUBE) is None


def test_ver133_a_run_solved_from_an_earlier_case_is_refused_and_never_stands_for_its_study(
    copied: Solved,
) -> None:
    # Its record alone reads, so a listing that opened it nowhere would show it as the study's.
    project, run = copied.project, copied.project.root / copied.runs["own"]
    manifest = Manifest.from_document(json.loads((run / "manifest.json").read_text("utf-8")))
    earlier = "nanopnp/case/v0.8"
    before = dataclasses.replace(
        manifest,
        case_text=manifest.case_text.replace(CASE_SCHEMA, earlier),
        case_hash="0" * 64,
    )
    assert before.case_text != manifest.case_text
    before.write(run)
    record = json.loads((run / "run.json").read_text("utf-8"))
    (run / "run.json").write_text(json.dumps({**record, "manifest": before.hash}), "utf-8")
    assert project.runs.standing(TUBE) is None

    def named(folder: Path) -> object:
        return RunData.open(folder).names()

    for read in (read_run, open_run, project.results.fields, named, project.runs.rebuild):
        with pytest.raises(CaseValidationError, match="in the version that solved it") as refused:
            read(run)
        assert earlier in str(refused.value) and CASE_SCHEMA in str(refused.value)

    # The physics model's edited identifier makes each run compare its case with the models.
    model = project.path("physics", TUBE)
    model.write_text("# edited\n" + model.read_text("utf-8"), "utf-8")
    assert earlier in copied.read("own").unread and not copied.read("own").changes
    assert not copied.read("forked").stale, "a run of today's version still compares"
    assert run in project.runs.stale(TUBE)
    impact = project.models.impact("physics", TUBE, {BIAS: 0.2})
    assert set(impact.runs) == {copied.runs["forked"]}
    assert project.models.impacts()["physics", TUBE].runs


def test_ver126_i_a_run_that_states_no_unknown_of_its_ions_never_stands_for_its_study(
    copied: Solved,
) -> None:
    # A version before the rule solved an unset unknown as concentrations under the hash that the
    # case still has, so the false flow of its run would show as the study's result.
    project, run = copied.project, copied.project.root / copied.runs["own"]
    assert project.runs.standing(TUBE) == run
    manifest = Manifest.from_document(json.loads((run / "manifest.json").read_text("utf-8")))
    solver = {key: value for key, value in manifest.solver.items() if key != "log_variables"}
    earlier = dataclasses.replace(manifest, solver=solver)
    assert (earlier.case_hash, len(solver)) == (manifest.case_hash, len(manifest.solver) - 1)
    earlier.write(run)
    record = json.loads((run / "run.json").read_text("utf-8"))
    (run / "run.json").write_text(json.dumps({**record, "manifest": earlier.hash}), "utf-8")
    assert read_run(run).record.manifest == earlier.hash
    assert project.runs.standing(TUBE) is None


def test_ver126_i_a_run_that_balanced_its_flow_otherwise_never_stands_for_its_study(
    copied: Solved,
) -> None:
    # An unset key moves no case hash, so a run solved under the other default of the continuity
    # would show its flow as the study's. A manifest from before the key solved without the term.
    project, run = copied.project, copied.project.root / copied.runs["own"]
    manifest = Manifest.from_document(json.loads((run / "manifest.json").read_text("utf-8")))
    record = json.loads((run / "run.json").read_text("utf-8"))
    held = manifest.solver["physics_switches"]
    assert isinstance(held, dict) and held["density_continuity"] is False
    before = {key: value for key, value in held.items() if key != "density_continuity"}
    for switches, stands in ((before, True), ({**held, "density_continuity": True}, False)):
        other = dataclasses.replace(
            manifest, solver={**manifest.solver, "physics_switches": switches}
        )
        assert other.case_hash == manifest.case_hash
        other.write(run)
        (run / "run.json").write_text(json.dumps({**record, "manifest": other.hash}), "utf-8")
        assert project.runs.standing(TUBE) == (run if stands else None)


def test_ver119_c_the_impact_without_values_names_the_studies_and_their_finished_runs(
    copied: Solved,
) -> None:
    models = copied.project.models
    impact = models.impact("physics", TUBE)
    assert impact.studies == (TUBE, "forked")
    assert set(impact.runs) == {copied.runs[name] for name in ("own", "forked", "at", "off")}
    assert set(models.impact("physics", "half").runs) == {copied.runs["forked"]}
    assert set(models.impact("physics", "other").runs) == {
        copied.runs[name] for name in ("other", "wide", "narrow")
    }, "an unsolved run holds no value to lose"


def test_ver119_c_a_studys_stale_runs_are_its_finished_ones_and_its_sweeps_points(
    copied: Solved,
) -> None:
    project = copied.project

    def stale(study: str) -> set[str]:
        return {run.relative_to(project.root).as_posix() for run in project.runs.stale(study)}

    assert not any(stale(study) for study in project.items("study"))
    project.models.set_value("continuum", "narrow", SCALE, 7.0)
    project.models.set_value("physics", "other", BIAS, 0.2)
    assert stale("other") == {copied.runs["other"]}, "the unsolved run is left out"
    assert stale("sized") == {copied.runs["wide"], copied.runs["narrow"]}
    assert stale(TUBE) == set()


def test_ver124_l_runs_compared_together_answer_as_alone_and_read_each_file_once(
    copied: Solved, monkeypatch: pytest.MonkeyPatch
) -> None:
    project = copied.project
    project.models.set_value("physics", TUBE, BIAS, 0.2)
    paths = {name: project.root / run for name, run in copied.runs.items()}
    alone = {path: copied.read(name) for name, path in paths.items()}
    assert {each.stale for each in alone.values()} == {True, False}, "one of each to compare"

    read: Counter[str] = Counter()
    for name, kept in (("read_model_file", 1), ("check_run", 0)):
        found = getattr(project_runs, name)

        def counted(*args: Any, kept: int = kept, found: Any = found, **given: Any) -> object:  # noqa: ANN401
            read[Path(args[kept]).name if kept else "run"] += 1
            return found(*args, **given)

        monkeypatch.setattr(project_runs, name, counted)
    monkeypatch.setattr(project_runs, "_RECORDED", Stamped(project_runs._run_stamp))
    assert dict(project.runs.each_staleness(paths.values())) == alone
    assert read.pop("run") == len(paths)
    # A model's file is named once for each of the two places it stands in: the three kinds.
    assert all(count <= len(MODEL_KINDS) for count in read.values())
    read.clear()
    assert dict(project.runs.each_staleness(paths.values())) == alone
    assert "run" not in read, "the runs' own files stand"

    manifest = paths["own"] / "manifest.json"
    manifest.write_text(manifest.read_text("utf-8").replace('"case"', '"kase"', 1), "utf-8")
    again = dict(project.runs.each_staleness(paths.values()))
    assert again == {**alone, paths["own"]: None}, "a run whose files disagree gives no answer"
    assert read["run"] == 1


def test_ver124_l_a_study_whose_folder_does_not_read_leaves_the_others_runs_their_answers(
    copied: Solved, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Raised, one folder's error stopped every list of runs; taken as listed by no study, a
    # sweep's point reads as out of date by the value its sweep gave it.
    project = copied.project
    project.models.set_value("physics", TUBE, BIAS, 0.2)
    paths = {name: project.root / run for name, run in copied.runs.items()}
    alone = {name: copied.read(name) for name in paths}
    sweeps = ProjectRuns.sweeps

    def refused(self: ProjectRuns, study: str) -> tuple[Path, ...]:
        if study == TUBE:
            raise PermissionError("no access to the sweeps")
        return sweeps(self, study)

    monkeypatch.setattr(ProjectRuns, "sweeps", refused)
    found = dict(project.runs.each_staleness(paths.values()))
    unlisted = {"at", "off"}
    assert {name: found[path] for name, path in paths.items()} == {
        name: None if name in unlisted else answer for name, answer in alone.items()
    }


def test_ver124_l_a_file_that_does_not_open_once_is_opened_again(
    copied: Solved, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Kept as read while the file stands, a sweep would be in no study until the server restarts.
    project = copied.project
    sweeps = project.runs.sweeps(TUBE)
    impacts = project.models.impacts()
    assert sweeps and any(each.runs for each in impacts.values())
    monkeypatch.setattr(project_runs, "_SWEPT", Stamped())
    monkeypatch.setattr(project_runs, "_MANIFEST_FILES", Stamped())
    text = Path.read_text

    def refused(self: Path, *args: Any, **given: Any) -> str:  # noqa: ANN401
        if self.name in ("plan.json", "manifest.json"):
            raise PermissionError("the file is held open")
        return text(self, *args, **given)

    with monkeypatch.context() as held:
        held.setattr(Path, "read_text", refused)
        assert project.runs.sweeps(TUBE) == ()
        project.models.impacts()
    assert project.runs.sweeps(TUBE) == sweeps
    assert project.models.impacts() == impacts


@pytest.mark.parametrize("deleted", [False, True])
def test_ver119_b_a_changed_parameter_set_of_the_project_leaves_its_runs_stale(
    copied: Solved, deleted: bool
) -> None:
    location = copied.project.root / SET
    if deleted:
        location.unlink()
    else:
        location.write_text(location.read_text("utf-8") + "# corrected\n", "utf-8")
    for name in ("own", "at", "off", "forked"):
        assert copied.read(name) == Staleness(sets=(SET,)), name
    assert copied.stale() == {"own", "at", "off", "forked"}


def test_ver119_b_an_exported_projects_runs_read_the_copys_own_parameter_set(
    solved: Solved, tmp_path: Path
) -> None:
    # An export writes each record's folder anew and keeps its manifest's paths, so the set read
    # by its recorded path is the original's, which here stays as it was.
    copy = Solved(Project.open(solved.project.export(tmp_path / "copy")), solved.runs)
    assert copy.stale() == set()
    location = copy.project.root / SET
    location.write_text(location.read_text("utf-8") + "# corrected\n", "utf-8")
    assert copy.stale() == {"own", "at", "off", "forked"}
    assert copy.read("own") == Staleness(sets=(SET,))


def test_ver119_b_a_run_stale_by_its_parameter_set_is_still_read_with_its_own(
    copied: Solved, tmp_path: Path
) -> None:
    # Its runs and its sweep's points, in the project and in an export of it: each keeps the set
    # as it read it, so the edit that leaves the run out of date changes none of its numbers.
    exported = Project.open(copied.project.export(tmp_path / "copy", store=True))
    for project in (copied.project, exported):
        location = project.root / SET
        read = location.read_bytes()
        location.write_text(location.read_text("utf-8").replace("78.15", "39.07"), "utf-8")
        assert location.read_bytes() != read
        for name in ("own", "at"):
            assert project.runs.staleness(copied.runs[name]) == Staleness(sets=(SET,)), name
            run = project.root / copied.runs[name]
            assert (run / CORRECTIONS_DIRNAME / Path(SET).name).read_bytes() == read
            opened = open_run(run, store=project.session().store)
            assert opened.resolved is not None
            assert opened.resolved.electrolyte.permittivity_0 == 78.15
            assert opened.fields.whole[0].size


def test_ver119_b_a_model_file_outside_the_project_is_read_where_the_run_recorded_it(
    copied: Solved, tmp_path: Path
) -> None:
    project = copied.project
    shared = tmp_path / "shared" / "models" / "physics" / "half.yaml"
    shared.parent.mkdir(parents=True)
    body = read_model_file("physics", project.path("physics", "other"), rebase=False).body
    whole = {"schema": SCHEMAS["physics"], "name": "half", **body}
    shared.write_text(yaml.safe_dump(whole), "utf-8")
    study = project.path("study", "other")
    named = yaml.safe_load(study.read_text("utf-8"))
    named["models"]["physics"] = str(shared)
    study.write_text(yaml.safe_dump(named), "utf-8")
    forked = copied.runs["forked"]
    copied.runs = {"shared": _run(project, "other")}
    # The project's own model of the name is another one.
    assert copied.stale() == set()
    assert project.models.impact("physics", "half").runs == (forked,)
    whole["boundary_conditions"] = {"bias_V": 0.2}
    shared.write_text(yaml.safe_dump(whole), "utf-8")
    [change] = copied.read("shared").changes
    assert change[:3] == ("physics", shared.as_posix(), BIAS)


def _inputs(document: CaseDocument) -> list[Path]:
    # Each file that a run's case names, by its absolute path.
    return [Path(value) for value in input_paths(document).values() if Path(value).is_absolute()]


def test_ver119_b_a_run_that_read_another_projects_input_is_read_from_there(
    tmp_path: Path,
) -> None:
    # Both projects hold a file of the input's name, so a reader that took one for the other named
    # an input that the run never read, with no word.
    project, other = (Project.create(tmp_path / name) for name in ("project", "other"))
    for each in (project, other):
        each.import_case(Case.load(write_charged_tube(tmp_path / each.root.name / "tube")))
        each.models.choose_physics(TUBE, "poisson")
        shutil.copyfile(CORRECTIONS_DIR / "willems2020_nacl.yaml", each.root / SET)
    other.models.set_value("physics", TUBE, "electrolyte.parameters", "../../inputs/salt.yaml")
    with (project.root / SET).open("a", encoding="utf-8") as own:
        own.write("# another file\n")
    _study(project, TUBE, (TUBE, TUBE, TUBE))
    named = yaml.safe_load(project.path("study", TUBE).read_text("utf-8"))
    named["models"]["physics"] = str(other.path("physics", TUBE))
    project.path("study", TUBE).write_text(yaml.safe_dump(named), "utf-8")
    run = project.root / _run(project, TUBE)
    read = other.root.resolve() / SET
    assert read in _inputs(Session.read(run).document)
    moved = Project.open(shutil.move(project.root, tmp_path / "moved"))
    [run] = moved.runs.of(TUBE)
    assert read in _inputs(Session.read(run).document)


def test_ver119_b_a_run_of_another_projects_model_is_compared_with_that_model(
    copied: Solved, tmp_path: Path
) -> None:
    # Compared with this project's own model of its name, a run just made read as out of date, and
    # a change of the model that it did read went unsaid.
    project = copied.project
    other = Project.create(tmp_path / "another")
    other.import_case(Case.load(write_charged_tube(tmp_path / "tube")))
    other.models.choose_physics(TUBE, "poisson")
    other.models.set_value("physics", TUBE, SALT, 0.7)
    study = project.path("study", "other")
    named = yaml.safe_load(study.read_text("utf-8"))
    named["models"]["physics"] = str(other.path("physics", TUBE))
    study.write_text(yaml.safe_dump(named), "utf-8")
    copied.runs = {"another": _run(project, "other"), "own": copied.runs["own"]}
    assert copied.stale() == set()
    # A change of the project's own model reaches the runs that read it, and this one is not among
    # them.
    changed = {"electrolyte.temperature_K": 310.0}
    assert copied.runs["another"] not in project.models.impact("physics", TUBE, changed).runs
    moved = Solved(Project.open(shutil.move(project.root, tmp_path / "again")), copied.runs)
    moved.project.models.set_values("physics", TUBE, changed)
    assert moved.stale() == {"own"}
    other.models.set_value("physics", TUBE, SALT, 0.8)
    theirs = other.path("physics", TUBE).as_posix()
    assert [change[:3] for change in moved.read("another").changes] == [("physics", theirs, SALT)]
    # Gone, it is missing, whatever model of its name the project holds.
    shutil.rmtree(other.root)
    [(_, name, _, _, now)] = moved.read("another").refused
    assert name == theirs
    assert theirs in str(now).replace("\\", "/")


@pytest.mark.skipif(sys.platform == "win32", reason="a link needs a privilege there")
@pytest.mark.parametrize("far", [("runs",), ("runs", "store")], ids=["runs", "runs-and-store"])
def test_ver119_b_a_run_kept_elsewhere_by_a_link_is_still_its_studys(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], far: tuple[str, ...]
) -> None:
    project = Project.create(tmp_path / "project")
    project.import_case(Case.load(write_charged_tube(tmp_path / "tube")))
    models = project.models
    models.choose_physics(TUBE, "poisson")
    for folder in far:
        # The target has the folder's own name, beside no project.
        shutil.rmtree(project.root / folder, ignore_errors=True)
        (tmp_path / folder).mkdir()
        (project.root / folder).symlink_to(tmp_path / folder, target_is_directory=True)
    shutil.copyfile(CORRECTIONS_DIR / "willems2020_nacl.yaml", project.root / SET)
    models.set_value("physics", TUBE, "electrolyte.parameters", "../../inputs/salt.yaml")
    _study(project, TUBE, (TUBE, TUBE, TUBE))
    # The study writes the value at its model's own, which no manifest says.
    project.studies.set_value(TUBE, SCALE, 5.0)
    project.session().run(project.studies.case(TUBE))
    [run] = project.runs.of(TUBE)
    linked = Solved(project, {"own": run.relative_to(project.root).as_posix()})
    project.session().sweep(project.studies.case(TUBE), axis=BIAS, values=[0.1])
    models.set_value("continuum", TUBE, SCALE, 6.0)
    assert linked.stale() == set()
    models.set_value("physics", TUBE, "electrolyte.temperature_K", 310.0)
    assert linked.stale() == {"own"}
    assert main(["model", "stale", str(project.root), "--json"]) == EXIT_OK
    listed = json.loads(capsys.readouterr().out)["runs"]
    assert [run["study"] for run in listed] == [TUBE, TUBE], "its own run and its sweep's point"

    # A study whose models are all beside the project, its parameter set the project's own.
    models.set_value("physics", TUBE, "electrolyte.temperature_K", 298.15)
    named = yaml.safe_load(project.path("study", TUBE).read_text("utf-8"))
    for kind in MODEL_KINDS:
        # A file beside the project may have a name no item of a project takes.
        shared = tmp_path / f"shared {kind}.yaml"
        body = read_model_file(kind, project.path(kind, TUBE)).body
        whole = {"schema": SCHEMAS[kind], "name": kind, **body}
        shared.write_text(yaml.safe_dump(whole), "utf-8")
        named["models"][kind] = str(shared)
    named |= {"name": "shared", "electrolyte": {"parameters": "../inputs/salt.yaml"}}
    project.path("study", "shared").write_text(yaml.safe_dump(named), "utf-8")
    project = Project.open(project.root)
    project.session().run(project.studies.case("shared"))
    assert len(project.runs.of("shared")) == 1

    # Moved with its link, which its records' own folders, behind the link, do not say.
    moved = Project.open(shutil.move(project.root, tmp_path / "moved"))
    assert moved.runs.stale(TUBE) == ()
    assert moved.runs.stale("shared") == ()
    # Every other reader of a run finds its inputs in the moved project too: they were read in the
    # old folder, and refused as missing.
    listed_runs = [*moved.runs.of(TUBE), *moved.runs.of("shared")]
    assert len(listed_runs) == 2
    for run in listed_runs:
        for document in (Session.read(run).document, read_run(run, project=moved.root).document):
            assert _inputs(document)
            assert all(path.is_relative_to(moved.root) for path in _inputs(document))
        opened = open_run(run, store=moved.session().store)
        assert opened.resolved is not None and "solve" in opened.artefacts
        # By its own place, behind the link, only the caller knows the project.
        assert _inputs(Session.read(run.resolve(), project=moved.root).document) == _inputs(
            Session.read(run).document
        )
    exported = Project.open(moved.export(tmp_path / "exported"))
    for run in exported.runs.of(TUBE):
        inputs = _inputs(Session.read(run).document)
        assert inputs and all(path.is_relative_to(exported.root) for path in inputs)
    moved.models.set_value("physics", TUBE, "electrolyte.temperature_K", 310.0)
    assert len(moved.runs.stale(TUBE)) == 2
    location = moved.root / SET
    location.write_text(location.read_text("utf-8") + "# corrected\n", "utf-8")
    [run] = moved.runs.of("shared")
    assert moved.runs.staleness(run) == Staleness(sets=(SET,))


@pytest.mark.skipif(sys.platform == "win32", reason="a link needs a privilege there")
def test_ver119_b_a_moved_project_whose_runs_were_then_linked_elsewhere_leaves_none_stale(
    copied: Solved, tmp_path: Path
) -> None:
    project = copied.project
    runs = project.root / "runs"
    shutil.move(runs, tmp_path / "scratch")
    runs.symlink_to(tmp_path / "scratch", target_is_directory=True)
    # Files of other bytes, so that the values are compared, the inputs' paths among them.
    for kind in MODEL_KINDS:
        for name in project.items(kind):
            path = project.path(kind, name)
            path.write_text("# touched\n" + path.read_text("utf-8"), "utf-8")
    assert {name: copied.read(name) for name in copied.runs} == dict.fromkeys(
        copied.runs, Staleness()
    )
    assert not any(project.runs.stale(study) for study in project.items("study"))
    location = project.root / SET
    location.write_text(location.read_text("utf-8") + "# corrected\n", "utf-8")
    assert copied.stale() == {"own", "at", "off", "forked"}
    assert copied.read("at") == Staleness(sets=(SET,))


def test_ver119_b_a_deleted_model_leaves_its_run_stale_and_a_study_renamed_from_it_does_not(
    copied: Solved,
) -> None:
    project = copied.project
    for study in ("other", "sized"):
        project.studies.set_value(study, "models.physics", TUBE)
    assert copied.stale() == set(), "a study that names another model keeps its runs"
    project.models.delete("physics", "other")
    assert copied.read("other") == Staleness(missing=("physics/other",))
    assert copied.stale() == {"other", "unsolved", "wide", "narrow"}


def test_ver119_b_models_that_form_no_case_together_or_no_longer_read_are_named_and_not_raised(
    copied: Solved,
) -> None:
    project = copied.project
    # A mesh beside the outline: each model reads alone, and the case they form is refused.
    project.models.set_values(
        "continuum",
        TUBE,
        {"inputs.mesh.path": "../../inputs/none.msh", "inputs.mesh.format": "gmsh"},
    )
    for name in ("own", "forked", "at", "off"):
        [(kind, model, _, recorded, now)] = copied.read(name).changes
        assert (kind, model, recorded) == ("continuum", TUBE, None), name
        assert "inputs.profile and inputs.mesh are both supplied" in str(now)
        assert copied.read(name).refused == copied.read(name).changes, name

    project.path("physics", "other").write_text("schema: [", "utf-8")
    [(kind, model, path, _, now)] = copied.read("other").changes
    assert (kind, model, path) == ("physics", "other", "models/physics/other.yaml")
    assert "not valid YAML" in str(now)
    assert copied.read("other").refused == copied.read("other").changes


def test_ver119_b_an_input_newly_named_in_a_folder_with_a_space_is_a_change_and_no_refusal(
    copied: Solved,
) -> None:
    # A text with a space where no value was recorded was taken for the model's refusal.
    folder = copied.project.root / "inputs" / "My pores"
    folder.mkdir()
    shutil.copyfile(copied.project.root / SET, folder / "salt.yaml")
    named = "../../inputs/My pores/salt.yaml"
    copied.project.models.set_value("physics", "other", "electrolyte.parameters", named)
    found = copied.read("other")
    assert [change[2] for change in found.changes] == ["electrolyte.parameters"]
    assert "My pores" in str(found.changes[0][4])
    assert found.refused == ()
    assert set(found.summary()) == {"stale", "changes", "sets", "missing", "unread"}


def _renamed(copied: Solved) -> None:
    for kind in MODEL_KINDS:
        copied.project.models.rename(kind, TUBE, f"{kind}-tube")


def _imported_again(copied: Solved) -> None:
    # Another model under the old name, and a run of it.
    project = copied.project
    project.models.rename("physics", "other", "salt")
    project.models.derive("physics", "salt", "other", {SALT: 0.9})
    project.studies.set_value("other", "models.physics", "other")
    copied.runs = {"new": _run(project, "other")}


KEPT: dict[str, Callable[[Solved], object]] = {
    "a value of the study's own": lambda c: c.project.studies.set_value(TUBE, SALT, 0.6),
    "a value the study did not set": lambda c: c.project.studies.set_value(TUBE, BIAS, 0.4),
    "the exposed list": lambda c: c.project.models.set_exposed("physics", TUBE, BIAS, False),
    "renamed": _renamed,
    "another imported under the old name and run": _imported_again,
}


@pytest.mark.parametrize("name", KEPT)
def test_ver119_b_what_changes_no_recorded_value_leaves_no_run_stale(
    copied: Solved, name: str
) -> None:
    KEPT[name](copied)
    assert copied.stale() == set()


def test_ver119_b_a_block_the_models_share_counts_where_every_value_in_it_is_its_default(
    copied: Solved,
) -> None:
    # A charge block switches the charge's stages on by standing there.
    project, default = copied.project, schema_default(PH)[1]
    impact = project.models.impact("molecular", "other", {PH: default})
    assert set(impact.runs) == {copied.runs[name] for name in ("other", "wide", "narrow")}
    project.models.set_value("molecular", "other", PH, default)
    [change] = copied.read("other").changes
    assert change[:4] == ("molecular", "other", "charge", None)

    again = Solved(project, {"again": _run(project, "other", "mesh")})
    assert again.stale() == set()
    path = project.path("molecular", "other")
    body = yaml.safe_load(path.read_text("utf-8"))
    del body["charge"]
    path.write_text(yaml.safe_dump(body), "utf-8")
    [change] = again.read("again").changes
    assert change[:3] == ("molecular", "other", "charge") and change[4] is None
    # Once the study writes the block itself, at any value, the block is the study's.
    project.studies.set_value("other", PH, default)
    assert again.stale() == set()
