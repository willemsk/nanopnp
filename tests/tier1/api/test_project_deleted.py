"""A study deleted, listed while its runs are kept, and cleaned up with nothing else (VER-126)."""

from __future__ import annotations

import json
import shutil
from dataclasses import dataclass, replace
from pathlib import Path

import pytest

from nanopnp import Project
from nanopnp.api.case import Case
from nanopnp.api.project.folder import ProjectError
from nanopnp.api.project.runs import DeletedStudy
from nanopnp.api.sweep import plan_mesh_error, run_plan
from nanopnp.core.stages import CancelFlag, Cancelled
from nanopnp.io.project import PROJECT_FILENAME, ProjectFormatError, read_project
from nanopnp.io.store import ARTEFACTS, META, StoreBusy
from nanopnp.sweep.collect import read_members
from nanopnp.sweep.document import load_sweep, loads_sweep
from nanopnp.sweep.plan import build_plan, read_plan, write_plan
from nanopnp.validation.charged_tube import write_charged_tube
from tests.tier1.api.test_project_preflight import SCALE, Tube, tube

__all__ = ["tube"]

BIAS = "boundary_conditions.bias_V"
TUBE = "charged-tube"
GONE = "gone"
OTHER = "other"
SETUP = f"sweeps/{GONE}.sweep.yaml"


@dataclass
class Made:
    """A project of two solved studies, ``gone`` and ``other``, and what bears ``gone``'s name."""

    project: Project
    own: frozenset[Path]
    """The run folders of ``gone``: its run and its sweep's two points."""
    sweeps: frozenset[Path]
    """The sweeps' folders of ``gone``."""
    outside: Path
    """A run of a case beside the project, which bears the study's name."""
    elsewhere: Path
    """A sweep of that case."""
    others: frozenset[Path]
    """The run folders of ``other``."""

    def at(self, root: Path) -> Made:
        """Return the same over a copy of the project's folder at ``root``."""
        old = self.project.root

        def moved(path: Path) -> Path:
            return root / path.relative_to(old)

        return replace(
            self,
            project=Project.open(root),
            own=frozenset(map(moved, self.own)),
            sweeps=frozenset(map(moved, self.sweeps)),
            outside=moved(self.outside),
            elsewhere=moved(self.elsewhere),
            others=frozenset(map(moved, self.others)),
        )


def _points(project: Project, sweep: Path) -> frozenset[Path]:
    members = [member.directory for member in read_members(sweep)]
    return frozenset(project.runs.member(sweep, each).resolve() for each in members if each)


@pytest.fixture(scope="module")
def made(tmp_path_factory: pytest.TempPathFactory) -> Made:
    root = tmp_path_factory.mktemp("deleted").resolve()
    project = Project.create(root / "project")
    project.import_case(Case.load(write_charged_tube(root / "tube")))
    studies, session = project.studies, project.session()
    project.models.choose_physics(TUBE, "poisson")
    studies.set_value(TUBE, "numerics.continuation", "none")
    studies.set_value(TUBE, "outputs", ["fields"])
    studies.clone(TUBE, GONE)
    studies.set_value(GONE, BIAS, 0.02)
    studies.clone(TUBE, OTHER)
    studies.set_value(OTHER, BIAS, 0.03)
    own = session.run(studies.case(GONE)).directory
    others = session.run(studies.case(OTHER)).directory
    axes = f"axes:\n  - {{name: bias, path: {BIAS}, values: [0.05, 0.1]}}\n"
    head = f"schema: nanopnp/sweep/v0.5\nname: {GONE}\nbase: "
    setup = project.root / SETUP
    setup.parent.mkdir(exist_ok=True)
    setup.write_text(f"{head}../studies/{GONE}.yaml\n{axes}", encoding="utf-8")
    plan = build_plan(load_sweep(setup), source=setup, check_meshes=False)
    swept = session.store.sweep_directory(plan.name, plan.hash)
    write_plan(plan, swept)
    run_plan(plan, swept, session=session)

    # A case and a sweep that bear the study's name, and vary a file beside the project.
    beside = root / "beside"
    case = write_charged_tube(beside)
    text = case.read_text("utf-8").replace(f"name: {TUBE}", f"name: {GONE}", 1)
    renamed = beside / f"{GONE}.yaml"
    renamed.write_text(text, encoding="utf-8")
    outside = session.run(Case.load(renamed), upto="mesh").directory
    source = beside / "gone.sweep.yaml"
    plan = build_plan(loads_sweep(f"{head}{renamed}\n{axes}"), source=source, check_meshes=False)
    elsewhere = project.root / "sweeps" / f"{GONE}-elsewhere"
    write_plan(plan, elsewhere)
    return Made(
        project,
        own=frozenset({own.resolve()}) | _points(project, swept),
        sweeps=frozenset({swept.resolve()}),
        outside=outside.resolve(),
        elsewhere=elsewhere,
        others=frozenset({others.resolve()}),
    )


@pytest.fixture
def copy(made: Made, tmp_path: Path) -> Made:
    # A copy that each test changes; its records keep the folder they were made in.
    shutil.copytree(made.project.root, tmp_path.resolve() / "moved")
    return made.at(tmp_path.resolve() / "moved")


def _entries(project: Project) -> dict[str, str]:
    held = (project.root / "store" / ARTEFACTS).glob("*/*/*/" + META)
    return {meta.parent.name: meta.parent.parent.parent.name for meta in held}


def _listed(project: Project) -> list[str]:
    return read_project(project.root).deleted


def test_ver126_d_a_studys_own_runs_are_those_whose_record_names_its_file(copy: Made) -> None:
    # Read by the folder's name alone, a clean-up took a run of a case made outside the project.
    kept = copy.project.runs.kept_of(GONE)
    assert len(copy.own) == 3
    assert (set(kept.runs), set(kept.sweeps)) == (copy.own, copy.sweeps)
    assert copy.outside in copy.project.runs.of(GONE), "listed by its folder, and not its own"
    assert copy.elsewhere in copy.project.runs.sweeps(GONE)
    assert copy.project.runs.kept_of("nothing") == DeletedStudy("nothing")


def test_ver126_d_a_deleted_study_leaves_its_runs_and_is_listed(copy: Made) -> None:
    project = copy.project
    setup = project.root / SETUP
    assert setup.is_file()
    project.window.open_item(f"study/{OTHER}")
    project.window.open_item(f"study/{GONE}")
    before = (project.root / PROJECT_FILENAME).read_bytes()
    assert b"deleted" not in before, "a project with none keeps its file as it was"
    stored, kept = _entries(project), project.runs.kept_of(GONE)

    assert project.studies.delete(GONE, check=True) == kept
    assert (project.root / PROJECT_FILENAME).read_bytes() == before
    assert project.path("study", GONE).is_file()

    assert project.studies.delete(GONE) == kept
    assert GONE not in project.items("study")
    assert not project.path("study", GONE).exists()
    assert not setup.exists()
    assert project.window.current is None
    assert read_project(project.root).open == [f"study/{OTHER}"]
    for folder in (*copy.own, *copy.sweeps, copy.outside, copy.elsewhere, *copy.others):
        assert folder.is_dir()
    assert _entries(project) == stored
    assert _listed(project) == [GONE]
    assert Project.open(project.root).runs.deleted() == (kept,)
    with pytest.raises(ProjectError, match="holds no study"):
        project.studies.delete(GONE)


def test_ver126_d_a_study_with_no_run_of_its_own_is_not_listed(copy: Made) -> None:
    project = copy.project
    project.studies.delete(TUBE)
    assert _listed(project) == []
    # The name is free again at once.
    assert project.studies.clone(OTHER, TUBE).is_file()


def test_ver126_d_relisting_follows_the_studies_that_are_there(copy: Made) -> None:
    # An undo and a redo of the history write and remove the files themselves, by no delete.
    project = copy.project
    studies, path = project.studies, project.path("study", GONE)
    held = path.read_bytes()
    studies.delete(GONE)
    path.write_bytes(held)
    reopened = Project.open(project.root)
    assert GONE in reopened.items("study")
    assert reopened.runs.deleted() == (), "a study again, whatever the list says"
    reopened.studies.relist()
    assert _listed(reopened) == []

    text = (project.root / PROJECT_FILENAME).read_bytes()
    reopened.studies.relist([GONE, OTHER])
    assert (project.root / PROJECT_FILENAME).read_bytes() == text, "both are studies"

    path.unlink()
    with reopened._folder.changing() as file:
        file.library.studies.remove(GONE)
    assert _listed(reopened) == []
    for _ in range(2):
        reopened.studies.relist([GONE, "nothing"])
        assert _listed(reopened) == [GONE], "listed once, and a study with no run is not"


def test_ver126_d_a_listed_name_is_taken_by_no_other_study(copy: Made, tmp_path: Path) -> None:
    # A new study of the name would show the deleted one's runs as its own.
    project = copy.project
    models = [project.items(kind)[0] for kind in ("molecular", "continuum", "physics")]
    case = Case.load(write_charged_tube(tmp_path / "tube"))
    project.studies.delete(GONE)
    before = {path for path in project.root.rglob("*") if "/store/" not in path.as_posix()}
    for take in (
        lambda: project.studies.new(GONE, *models),
        lambda: project.studies.clone(OTHER, GONE),
        lambda: project.import_case(case, GONE),
    ):
        with pytest.raises(
            ProjectError,
            match=r"^The runs of the deleted study gone are still kept\. Restore the study from "
            r"the Edit menu, remove its runs in Settings, or choose another name\.$",
        ):
            take()
    assert {p for p in project.root.rglob("*") if "/store/" not in p.as_posix()} == before
    project.storage.clear_deleted()
    assert project.studies.clone(OTHER, GONE).is_file()


def test_ver126_d_a_listed_name_that_leads_out_of_the_project_is_refused(copy: Made) -> None:
    # The clean-up removes the folders that the list names.
    place = copy.project.root / PROJECT_FILENAME
    place.write_text(place.read_text("utf-8") + "deleted: ['../../notes']\n", encoding="utf-8")
    with pytest.raises((ProjectError, ProjectFormatError), match="is not an item name"):
        Project.open(copy.project.root)


def test_ver126_e_the_clean_up_removes_a_deleted_studys_own_and_nothing_else(copy: Made) -> None:
    project = copy.project
    # The other study's sweep names one of the deleted study's runs as its point.
    shared = min(copy.own)
    [swept] = copy.sweeps
    theirs = project.root / "sweeps" / f"{OTHER}-0"
    shutil.copytree(swept, theirs)
    plan = json.loads((theirs / "plan.json").read_text("utf-8"))
    plan["name"] = OTHER
    plan["base"]["path"] = str(project.path("study", OTHER))
    (theirs / "plan.json").write_text(json.dumps(plan), encoding="utf-8")
    members = sorted((theirs / "members").glob("*.json"))
    first = json.loads(members[0].read_text("utf-8"))
    solution = json.loads((shared / "run.json").read_text("utf-8"))["artefacts"]["solve"]["hash"]
    text = json.dumps({**first, "directory": str(shared), "solution": solution})
    members[0].write_text(text, encoding="utf-8")
    for each in members[1:]:
        each.unlink()
    unused = project.root / "store" / ARTEFACTS / "x" / "v0.8" / "unused"
    unused.mkdir(parents=True)
    (unused / META).write_text('{"schema": "nanopnp/stage/x/v0.8"}', encoding="utf-8")

    assert project.storage.clear_deleted() == (), "with no study deleted, nothing goes"
    project.studies.delete(GONE)
    stored = _entries(project)
    size = project.storage.deleted_bytes()
    assert set(project.runs.removable()) == copy.own - {shared}, "what the question counts"
    removed = project.storage.clear_deleted()

    assert not any(folder.exists() for folder in copy.own - {shared})
    assert not any(folder.exists() for folder in copy.sweeps)
    for folder in (shared, copy.outside, copy.elsewhere, theirs, *copy.others, unused):
        assert folder.is_dir(), folder
    # Two solves were the deleted study's alone; every stage that another run names stays.
    assert {entry.hash for entry in removed} == stored.keys() - _entries(project).keys()
    assert len([entry for entry in removed if "solution" in entry.schema]) == 2
    assert project.storage.kept() <= _entries(project).keys()
    assert size > sum(entry.size_bytes for entry in removed) > 0
    assert _listed(project) == []
    assert project.storage.deleted_bytes() == 0
    # The store's gate is free: a clean-up that takes its own lock follows.
    assert "unused" in {entry.hash for entry in project.storage.clean()}


def test_ver126_e_an_emptied_folder_of_runs_goes_too(copy: Made) -> None:
    project = copy.project
    shutil.rmtree(copy.outside)
    shutil.rmtree(copy.elsewhere)
    left = project.root / "runs" / GONE / ".half.removed"
    left.mkdir()  # what a removal that was stopped leaves
    project.studies.delete(GONE)
    project.storage.clear_deleted()
    assert [folder.name for folder in (project.root / "runs").iterdir()] == [OTHER]


def test_ver126_e_the_clean_up_waits_for_no_walk_and_removes_nothing(copy: Made) -> None:
    project = copy.project
    project.studies.delete(GONE)
    stored = _entries(project)
    with project.session().store.using(), pytest.raises(StoreBusy, match="removed nothing"):
        project.storage.clear_deleted()
    assert all(folder.is_dir() for folder in (*copy.own, *copy.sweeps))
    assert _entries(project) == stored
    assert _listed(project) == [GONE]


def test_ver126_d_e_a_deleted_studys_mesh_check_is_its_own_and_no_other_ladder_is(
    tube: Tube,
) -> None:
    # The check's plan varies a copy of the study's file: a new study of the name showed the
    # check as its own, and no clean-up took its runs.
    project, studies = tube.project, tube.project.studies
    studies.set_value(TUBE, SCALE, 8.0)
    planned = studies.plan_mesh_check(TUBE)
    # Another study's, whose case bears the deleted one's name.
    path = studies.clone(TUBE, OTHER)
    text = path.read_text("utf-8")
    assert f"name: {OTHER}\n" in text
    path.write_text(text.replace(f"name: {OTHER}\n", f"name: {TUBE}\n", 1), encoding="utf-8")
    theirs = studies.plan_mesh_check(OTHER)
    # The same ladder of the same case, held in memory; its plan reads as one of an earlier build.
    memory = plan_mesh_error(studies.case(TUBE), session=project.session(), write=False)
    stay = [theirs.write(), memory.write()]
    assert "study" not in json.loads(stay[1].read_text("utf-8"))
    assert (read_plan(stay[1]).study, read_plan(stay[1]).hash) == (None, memory.plan.hash)
    assert theirs.plan.name == memory.plan.name == TUBE

    # The two coarsest meshes are enough, and the finer two take most of the time.
    flag = CancelFlag()
    with pytest.raises(Cancelled):
        planned.run(progress=lambda share, _: flag.cancel() if share >= 0.5 else None, cancel=flag)
    points = _points(project, planned.directory)
    assert len(points) == 2
    assert set(project.runs.sweeps(TUBE)) == {planned.directory, memory.directory}
    assert project.runs.sweeps(OTHER) == (theirs.directory,)
    kept = studies.delete(TUBE)
    assert (set(kept.runs), kept.sweeps) == (points, (planned.directory,))
    assert project.runs.deleted() == (kept,)
    with pytest.raises(ProjectError, match="are still kept"):
        studies.clone(OTHER, TUBE)

    project.storage.clear_deleted()
    assert not any(folder.exists() for folder in (*points, planned.directory))
    assert all(plan.is_file() for plan in stay)
    assert _listed(project) == []
