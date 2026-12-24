"""FR-32: a long copy into a project holds up no other program; one that fails leaves nothing."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import threading
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
import yaml

from nanopnp import Case, Project, Session
from nanopnp.api.project import ProjectError
from nanopnp.api.project import inputs as inputs_module
from nanopnp.api.project import runs as runs_module
from nanopnp.api.project.runs import AdoptedRuns
from nanopnp.core.paths import correction_file
from nanopnp.geometry.profile import load_profile, write_profile
from nanopnp.io.case import PROFILE_FORMAT
from nanopnp.io.project import read_project
from nanopnp.io.results import Column
from nanopnp.io.runs import read_record
from nanopnp.io.store import Store
from nanopnp.pipeline.run import read_run
from nanopnp.sweep.plan import ID_LENGTH, plan_from_document

SET = "electrolyte.parameters"
SALT = "salt.yaml"

_SAVING = """
import sys
from nanopnp import Project
for root in sys.argv[1:]:
    Project.open(root).window.save_setting("significant_figures", 4)
"""


@pytest.fixture(autouse=True)
def shelf(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setenv("NANOPNP_LIBRARY", str(tmp_path / "shelf"))
    return tmp_path / "shelf"


def _case(folder: Path) -> Case:
    folder.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(correction_file("willems2020_nacl"), folder / SALT)
    return Case.cylinder(concentration_M=0.1, bias_V=0.05).with_({SET: str(folder / SALT)})


def _author(folder: Path) -> Project:
    # A project with a physics model that names a parameter set of its own.
    project = Project.create(folder / "author")
    project.import_case(_case(folder / "source"), "salty")
    return project


def _bytes(root: Path) -> dict[Path, bytes]:
    files = (path for path in root.rglob("*") if path.is_file())
    return {path: path.read_bytes() for path in files if path.parent.name != ".locks"}


def _import(folder: Path) -> tuple[Project, Callable[[], object], list[Path]]:
    case = _case(folder / "source")
    project = Project.create(folder / "project")
    return project, lambda: project.import_case(case, "salty"), []


def _take(folder: Path) -> tuple[Project, Callable[[], object], list[Path]]:
    _author(folder).library.save("physics", "salty")
    project = Project.create(folder / "project")
    return project, lambda: project.library.take("user", "physics", "salty"), []


def _save(folder: Path) -> tuple[Project, Callable[[], object], list[Path]]:
    project = _author(folder)
    # A first save makes the library, so a small one goes before it.
    project.models.new("physics", "plain")
    project.library.save("physics", "plain")
    return project, lambda: project.library.save("physics", "salty"), [folder / "shelf"]


def _update(folder: Path) -> tuple[Project, Callable[[], object], list[Path]]:
    author = _author(folder)
    author.library.save("physics", "salty")
    project = Project.create(folder / "project")
    project.library.take("user", "physics", "salty")
    shutil.copyfile(author.root / "inputs" / SALT, author.root / "inputs" / "other.yaml")
    author.models.set_value("physics", "salty", SET, "../../inputs/other.yaml")
    author.library.save("physics", "salty", replace=True)
    return project, lambda: project.library.take_update("physics", "salty"), []


def _embed(folder: Path) -> tuple[Project, Callable[[], object], list[Path]]:
    case = _case(folder / "source")
    project = Project.create(folder / "project")
    project.import_case(case, "salty", link=True)
    return project, lambda: project.inputs.embed(folder / "source" / SALT), []


def _strayed(folder: Path) -> Project:
    # A project with one run that an earlier parallel sweep left in its store.
    project = Project.create(folder / "project")
    case = _case(folder / "source").with_({"name": f"tube-{'a' * ID_LENGTH}"})
    Session(Store(project.root / "store")).run(case, upto="materials")
    assert len(project.runs.strays()) == 1
    return project


def _adopt(folder: Path) -> tuple[Project, Callable[[], object], list[Path]]:
    project = _strayed(folder)
    return project, project.runs.adopt, []


VOLTS = Column(column="V", key="bias_V", unit="mV")
AMPERES = Column(column="I", key="current_A", unit="pA")


def _measure(folder: Path) -> tuple[Project, Callable[[], object], list[Path]]:
    (folder / "iv.csv").write_text("V,I\n100,12\n", "utf-8")
    project = Project.create(folder / "project")
    return project, lambda: project.results.add_dataset(folder / "iv.csv", x=VOLTS, y=AMPERES), []


@pytest.mark.parametrize("prepare", [_import, _take, _save, _update, _embed, _adopt, _measure])
def test_fr32_another_program_saves_to_a_project_while_a_copy_into_it_goes_on(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, prepare: Callable[[Path], Any]
) -> None:
    """Copied under the project's lock, a long file refused each save made meanwhile."""
    project, action, others = prepare(tmp_path)
    monkeypatch.setattr(runs_module, "_other_disk", lambda run, place: True)
    copyfile, copytree = shutil.copyfile, shutil.copytree
    begun, go_on = threading.Event(), threading.Event()

    def held_up(source: Path, target: Path, *, follow_symlinks: bool = True) -> Path:
        begun.set()
        assert go_on.wait(120)
        return copyfile(source, target, follow_symlinks=follow_symlinks)

    def tree_held_up(*given: Any, **named: Any) -> Path:  # noqa: ANN401
        # On Windows a tree's files are copied by the system, past copyfile.
        begun.set()
        assert go_on.wait(120)
        return copytree(*given, **named)

    raised: list[BaseException] = []

    def act() -> None:
        try:
            action()
        except BaseException as error:
            raised.append(error)

    monkeypatch.setattr(shutil, "copyfile", held_up)
    monkeypatch.setattr(shutil, "copytree", tree_held_up)
    copying = threading.Thread(target=act)
    copying.start()
    try:
        assert begun.wait(60)
        saved = [project.root, *others]
        found = subprocess.run(
            [sys.executable, "-c", _SAVING, *map(str, saved)],
            capture_output=True,
            text=True,
            timeout=100,
            check=False,
        )
        assert found.returncode == 0, found.stderr
        assert copying.is_alive()
    finally:
        go_on.set()
        copying.join(120)
    assert not raised, raised
    for root in saved:
        assert read_project(root).settings == {"significant_figures": 4}
        assert not list(root.rglob("*.partial"))
    if prepare is _adopt:
        assert project.runs.strays() == ()
    elif prepare is _measure:
        assert [entry.id for entry in project.results.read().data] == ["iv"]
        assert (project.root / "inputs" / "iv.csv").read_bytes() == (
            tmp_path / "iv.csv"
        ).read_bytes()
    else:
        held = saved[-1] / "inputs" / ("other.yaml" if prepare is _update else SALT)
        assert held.read_bytes() == correction_file("willems2020_nacl").read_bytes()


def test_fr32_a_refused_import_removes_its_copies_and_no_other_programs(tmp_path: Path) -> None:
    """Every new file of the inputs folder was removed, another program's copy among them."""
    case = _case(tmp_path / "source")
    project = Project.create(tmp_path / "project")
    before = _bytes(project.root)
    theirs = project.root / "inputs" / f".long.xtc.{os.getpid()}.0123abcd.partial"
    changed = Project.open(project.root)

    def refused(*_: object) -> None:
        theirs.write_bytes(b"half a trajectory")
        changed.inputs.add(correction_file("willems2020_nacl"))
        raise ProjectError("The items are refused.")

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr("nanopnp.api.project.transfer._verify", refused)
        with pytest.raises(ProjectError, match="items are refused"):
            project.import_case(case, "salty")
    added = project.root / "inputs" / "willems2020_nacl.yaml"
    assert _bytes(project.root).keys() == {*before, theirs, added}


def test_fr32_a_project_file_that_is_not_saved_leaves_nothing_of_the_import(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Raised after the clean-up, a full disk left the items and inputs of an import in place."""
    case = _case(tmp_path / "source")
    project = Project.create(tmp_path / "project")
    before = _bytes(project.root)

    def full(*_: object) -> None:
        raise OSError("the disk is full")

    with monkeypatch.context() as patch:
        patch.setattr("nanopnp.api.project.folder.write_project", full)
        with pytest.raises(OSError, match="full"):
            project.import_case(case, "salty")
    assert _bytes(project.root) == before
    assert project.items("study") == ()
    assert project.import_case(case, "salty") == "salty"


def test_fr32_a_copy_a_killed_import_left_is_no_input_and_the_next_import_clears_it(
    tmp_path: Path,
) -> None:
    project = Project.create(tmp_path / "project")
    kept = project.root / "inputs"
    left, under_way = kept / ".old.pdb.41.partial", kept / ".new.pdb.42.89abcdef.partial"
    own = kept / ".notes.partial"
    for path in (left, under_way, own):
        path.write_bytes(b"half")
    week_ago = time.time() - 7 * 24 * 3600
    for path in (left, own):
        os.utime(path, (week_ago, week_ago))
    copy = project.export(tmp_path / "copy")
    assert {path.name for path in (copy / "inputs").iterdir()} == {own.name}
    project.import_case(_case(tmp_path / "source"), "salty")
    assert {path.name for path in kept.iterdir()} == {SALT, under_way.name, own.name}


def test_fr32_an_input_changed_since_its_copy_was_made_is_compared_again(tmp_path: Path) -> None:
    """The held file's hash, taken before the lock, passed another program's edit as the same."""
    source = tmp_path / "source" / SALT
    _case(source.parent)
    project = Project.create(tmp_path / "project")
    held = project.root / "inputs" / SALT
    shutil.copyfile(source, held)
    with inputs_module.staging(project._folder, [source]) as copies:
        time_ns = held.stat().st_mtime_ns
        held.write_bytes(b"x" * source.stat().st_size)
        os.utime(held, ns=(time_ns, time_ns + 4 * 10**9))
        with pytest.raises(ProjectError, match="is a different file"):
            copies.place(source)
        held.unlink()
        assert copies.place(source).read_bytes() == source.read_bytes()


def test_fr32_a_run_changed_since_it_was_copied_is_copied_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Moved as it was copied, the run lost what another program wrote to it before the lock."""
    project = _strayed(tmp_path)
    (run,) = project.runs.strays()
    rename, copied = Path.rename, runs_module._copied

    def across(self: Path, target: Path) -> Path:
        if self == run and not Path(target).is_relative_to(run.parent):
            raise OSError(runs_module.errno.EXDEV, "Invalid cross-device link")
        return rename(self, target)

    made: list[Path] = []

    def then_changed(source: Path, place: Path) -> Path:
        found = copied(source, place)
        if not made:
            assert project.runs.of(place.parent.name) == (), "a run under way is listed"
            (source / "note.txt").write_text("written meanwhile", "utf-8")
        made.append(found)
        return found

    monkeypatch.setattr(runs_module, "_other_disk", lambda run, place: True)
    monkeypatch.setattr(runs_module, "_copied", then_changed)
    monkeypatch.setattr(Path, "rename", across)
    adopted: AdoptedRuns = project.runs.adopt()
    (moved,) = adopted.moved
    assert len(made) == 2
    assert (moved / "note.txt").is_file()
    assert read_run(moved).directory == moved
    assert read_record(moved).directory == str(moved)
    assert [path.name for path in moved.parent.iterdir()] == [moved.name]


def test_fr32_an_adoption_refused_after_its_copies_leaves_none(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    project = _strayed(tmp_path)
    monkeypatch.setattr(runs_module, "_other_disk", lambda run, place: True)
    before = _bytes(project.root)
    with project.session().store.using(), pytest.raises(ProjectError, match="another program"):
        project.runs.adopt()
    assert _bytes(project.root) == before


@pytest.mark.parametrize("held", [False, True])
def test_fr32_a_measured_file_whose_entry_is_not_written_leaves_only_a_copy_that_was_there(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, held: bool
) -> None:
    """A copy left without its entry held the name; one there before may be another item's."""
    project, action, _ = _measure(tmp_path)
    copy = project.root / "inputs" / "iv.csv"
    if held:
        shutil.copyfile(tmp_path / "iv.csv", copy)

    def full(*_: object) -> None:
        raise OSError("no space left")

    with monkeypatch.context() as patch:
        patch.setattr("nanopnp.api.project.results.write_results", full)
        with pytest.raises(OSError, match="no space"):
            action()
    assert copy.is_file() is held
    assert not list(copy.parent.glob(".*"))
    assert action() == "iv" and copy.is_file()


# -- a sweep's linked CSV of points -------------------------------------------


def _identities(project: Project, study: str) -> list[str]:
    source = project.root / "sweeps" / f"{study}.sweep.yaml"
    return [point.point_id for point in plan_from_document(source, check_meshes=False).points]


def _swept(project: Project, csv: str) -> None:
    folder = project.root / "sweeps"
    folder.mkdir(exist_ok=True)
    (folder / "salty.sweep.yaml").write_text(
        "schema: nanopnp/sweep/v0.5\nname: salty\nbase: ../studies/salty.yaml\n"
        f"axes:\n  - {{name: points, csv: {csv}}}\n",
        encoding="utf-8",
    )


def _points(path: Path) -> Path:
    path.write_text("boundary_conditions.bias_V\n0.05\n0.1\n", encoding="utf-8")
    return path


def test_ver123_a_sweeps_linked_csv_is_listed_exported_and_embedded_with_its_sweep(
    tmp_path: Path,
) -> None:
    project = _author(tmp_path)
    csv = _points(tmp_path / "bias.csv")
    _swept(project, csv.as_posix())
    before = _identities(project, "salty")
    assert len(before) == 2
    assert csv.resolve() in project.inputs.linked()

    exported = Project.open(project.export(tmp_path / "copy"))
    assert (exported.root / "inputs" / "bias.csv").read_bytes() == csv.read_bytes()
    assert exported.inputs.linked() == ()

    copy = project.inputs.embed(csv)
    assert copy == project.root / "inputs" / "bias.csv"
    assert project.inputs.linked() == ()
    csv.unlink()
    for held in (project, exported):
        text = (held.root / "sweeps" / "salty.sweep.yaml").read_text(encoding="utf-8")
        assert "csv: ../inputs/bias.csv" in text
        assert _identities(held, "salty") == before


def _text_as_windows(monkeypatch: pytest.MonkeyPatch) -> None:
    # Text mode ends lines with CRLF, as it does on Windows.
    written = Path.write_text

    def as_windows(self: Path, data: str, *args: Any, **kwargs: Any) -> int:  # noqa: ANN401
        return written(self, data, *args, **{"newline": "\r\n", **kwargs})

    monkeypatch.setattr(Path, "write_text", as_windows)


def test_fr25_a_value_set_back_and_an_export_write_no_crlf_that_would_move_a_plan(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A plan holds each file's sha256: an item saved with CRLF plans its sweep into a second folder.
    project = _author(tmp_path)
    csv = _points(tmp_path / "bias.csv")
    _swept(project, csv.as_posix())
    sweep = project.root / "sweeps" / "salty.sweep.yaml"
    _text_as_windows(monkeypatch)
    radius = "geometry.reservoir.radius_nm"
    items = [project.path(kind, "salty") for kind in ("continuum", "study")]
    before = [item.read_bytes() for item in items]
    planned = plan_from_document(sweep, check_meshes=False).hash
    was = yaml.safe_load(before[0])["geometry"]["reservoir"]["radius_nm"]
    project.models.set_value("continuum", "salty", radius, 31.0)
    assert plan_from_document(sweep, check_meshes=False).hash != planned
    project.models.set_value("continuum", "salty", radius, was)
    project.studies.set_value("salty", radius, 31.0)
    project.studies.set_value("salty", radius, None)
    assert [item.read_bytes() for item in items] == before
    assert plan_from_document(sweep, check_meshes=False).hash == planned

    # The physics model and the sweep are written anew, each with its linked file's new place.
    project.models.set_value("physics", "salty", SET, str(tmp_path / "source" / SALT))
    exported = project.export(tmp_path / "copy")
    texts = {
        path.relative_to(exported).as_posix(): path.read_bytes()
        for path in exported.rglob("*.yaml")
    }
    assert b"../inputs/bias.csv" in texts["sweeps/salty.sweep.yaml"]
    model = exported / project.path("physics", "salty").relative_to(project.root)
    assert model.read_bytes() != project.path("physics", "salty").read_bytes()
    assert [name for name, held in texts.items() if b"\r" in held] == []


def test_fr25_an_outline_saved_again_writes_no_crlf_that_would_move_a_plan(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Its name is made from its values, so a second save writes over the file a plan holds the
    # sha256 of.
    project = _author(tmp_path)
    outline = load_profile("clya_reference_profile")
    saved = project.root / "inputs" / "drawn.yaml"
    saved.parent.mkdir(exist_ok=True)
    write_profile(outline, saved)
    saved.write_bytes(saved.read_bytes().replace(b"\r\n", b"\n"))
    drawn = {
        "geometry.pore": None,
        "inputs.profile": {
            "path": project.inputs.path_for("continuum", saved),
            "format": PROFILE_FORMAT,
        },
    }
    project.models.derive("continuum", "salty", "drawn", drawn)
    project.studies.set_value("salty", "models.continuum", "drawn")
    _swept(project, _points(tmp_path / "bias.csv").as_posix())
    sweep = project.root / "sweeps" / "salty.sweep.yaml"
    before, planned = saved.read_bytes(), plan_from_document(sweep, check_meshes=False).hash
    # The plan does read the outline.
    saved.write_bytes(before + b"\n")
    assert plan_from_document(sweep, check_meshes=False).hash != planned

    _text_as_windows(monkeypatch)
    write_profile(outline, saved)
    assert saved.read_bytes() == before
    assert plan_from_document(sweep, check_meshes=False).hash == planned


def test_ver123_an_export_leaves_a_csv_beside_its_sweep_and_refuses_one_that_is_gone(
    tmp_path: Path,
) -> None:
    project = _author(tmp_path)
    _swept(project, "bias.csv")
    beside = _points(project.root / "sweeps" / "bias.csv")
    exported = Project.open(project.export(tmp_path / "copy"))
    assert _identities(exported, "salty") == _identities(project, "salty")
    assert not (exported.root / "inputs" / "bias.csv").exists()
    beside.unlink()
    # The listing says what the sweep names, and the copy is refused rather than left without it.
    assert beside.resolve() in project.inputs.linked()
    with pytest.raises(ProjectError, match=r"bias\.csv"):
        project.export(tmp_path / "second")
    assert not (tmp_path / "second").exists()


def test_ver123_a_mistake_elsewhere_in_a_sweep_hides_no_csv_from_an_export_or_an_embed(
    tmp_path: Path,
) -> None:
    project = _author(tmp_path)
    csv = _points(tmp_path / "bias.csv")
    _swept(project, csv.as_posix())
    sweep = Path("sweeps") / "salty.sweep.yaml"
    with (project.root / sweep).open("a", encoding="utf-8") as handle:
        handle.write("  - {name: salt, genrate: {kind: log}}\n")
    assert csv.resolve() in project.inputs.linked()
    exported = Project.open(project.export(tmp_path / "copy"))
    project.inputs.embed(csv)
    for held in (project, exported):
        assert (held.root / "inputs" / "bias.csv").read_bytes() == csv.read_bytes()
        text = (held.root / sweep).read_text(encoding="utf-8")
        assert "csv: ../inputs/bias.csv" in text
        assert "genrate" in text
