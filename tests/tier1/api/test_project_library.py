"""A model taken from outside a project and the calls its screens make (VER-119, VER-120)."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from collections.abc import Iterable
from contextlib import AbstractContextManager
from pathlib import Path
from typing import Any

import pytest
import yaml

from nanopnp import LibraryModel, Project
from nanopnp.api.case import Case
from nanopnp.api.project import ProjectError
from nanopnp.api.project import folder as folder_module
from nanopnp.api.project import library as library_module
from nanopnp.api.project.folder import ProjectFolder, create_folder, discard_folder
from nanopnp.core.paths import PRESETS_DIR, SETTINGS_FILENAME, library_root
from nanopnp.io.case import CaseValidationError
from nanopnp.io.models import MODEL_KINDS, ModelKind, leaves, read_model_file
from nanopnp.io.project import (
    PROJECT_FILENAME,
    PROJECT_SCHEMA,
    STORE_FOLDER,
    ProjectFile,
    read_project,
    write_project,
)
from nanopnp.io.store import LOCKS
from nanopnp.physics.registry import declaration
from nanopnp.sweep.document import load_sweep
from nanopnp.sweep.plan import build_plan
from nanopnp.validation.charged_tube import write_charged_tube
from tests import REPOSITORY
from tests.tier1.api.test_project import _identities

BIAS = "boundary_conditions.bias_V"
SALT = "electrolyte.concentration_M"
WARM = "electrolyte.temperature_K"
TUBE = "charged-tube"
EARLIER = "nanopnp/physics-model/v0.8"


@pytest.fixture(autouse=True)
def shelf(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    # The user's library, which no test finds made.
    monkeypatch.setenv("NANOPNP_LIBRARY", str(tmp_path / "shelf"))
    return tmp_path / "shelf"


def _bytes(root: Path) -> dict[Path, bytes]:
    # A change holds the project's lock file, which no change of the project's files is.
    files = (path for path in root.rglob("*") if path.is_file())
    return {path: path.read_bytes() for path in files if path.parent.name != LOCKS}


def _body(project: Project, kind: str, name: str) -> dict[str, Any]:
    body: dict[str, Any] = yaml.safe_load(project.path(kind, name).read_text("utf-8"))
    return body


def _tube(folder: Path) -> Project:
    project = Project.create(folder / "project")
    project.import_case(Case.load(write_charged_tube(folder / "tube")))
    return project


def _saved(folder: Path) -> Project:
    # A project whose three models stand in the user's library, version 1.
    project = _tube(folder)
    for kind in MODEL_KINDS:
        project.library.save(kind, TUBE)
    return project


def test_ver119_g_a_study_of_taken_models_needs_neither_library_after(
    tmp_path: Path, shelf: Path
) -> None:
    saved = _saved(tmp_path / "a")
    assert sorted(path.name for path in (shelf / "inputs").iterdir()) == [
        "atoms.pqr",
        "profile.yaml",
    ], "the inputs a saved model names go with it"
    project = Project.create(tmp_path / "b")
    library = project.library
    for kind in MODEL_KINDS:
        assert library.take("user", kind, TUBE) == TUBE
    assert library.take("presets", "physics", "pnp-ns-nacl") == "pnp-ns-nacl"
    project.studies.new("own", TUBE, TUBE, TUBE)
    project.studies.new("shipped", TUBE, TUBE, "pnp-ns-nacl")
    keyed = {name: _identities(project, project.studies.case(name)) for name in ("own", "shipped")}
    imported = _identities(saved, saved.studies.case(TUBE))
    assert keyed["own"]["solve"] == imported["solve"], "as the project the models were saved from"

    before = _bytes(project.root)
    for kind in MODEL_KINDS:
        assert library.take("user", kind, TUBE) == TUBE, "an unchanged model again"
    assert _bytes(project.root) == before

    shutil.rmtree(shelf)
    copy = Project.open(project.export(tmp_path / "exported"))
    for each in (Project.open(project.root), copy):
        for name, key in keyed.items():
            found = _identities(each, each.studies.case(name))
            # The case's key holds where its inputs lie, and the forecast of the last two stages
            # reads the case's.
            moved = {"case", "qoi", "report"} if each is copy else set()
            assert found.keys() == key.keys()
            assert {stage: found[stage] for stage in found if stage not in moved} == {
                stage: key[stage] for stage in key if stage not in moved
            }, name
        assert library.update("physics", TUBE) is None, "its source is gone"


def _copied(folder: Path) -> Project:
    # A project whose molecular model `pore` has a full copy and a fork, each run by a study.
    project = _tube(folder)
    models = project.models
    models.new("molecular", "pore")
    held = project.inputs.add(REPOSITORY / "tests" / "data" / "structures" / "2wcd.pdb.gz")
    path = project.inputs.path_for("molecular", held)
    models.set_values(
        "molecular",
        "pore",
        {"structure.source.path": path, "structure.symmetry.point_group": "C24"},
    )
    edits = [{"residue": "GLU 18", "state": "neutral"}]
    models.save_variant("pore", "whole", edits, copy=True)
    models.save_variant("pore", "fork", edits)
    for name in ("whole", "fork"):
        project.studies.new(f"over-{name}", name, TUBE, TUBE)
    return project


@pytest.mark.parametrize("way", ["taken", "imported"])
@pytest.mark.parametrize("held", [False, True], ids=["no-parent", "another-model-of-its-name"])
def test_ver126_c_a_full_copy_from_another_project_forgets_the_model_it_was_copied_from(
    tmp_path: Path, shelf: Path, way: str, held: bool
) -> None:
    # It kept its parent's name, so its changes were read against another model of that name.
    source = _copied(tmp_path / "a")
    case = source.studies.case("over-whole")
    project = Project.create(tmp_path / "b")
    if held:
        project.models.new("molecular", "pore")
    if way == "taken":
        # A copy of the whole folder: a save into the library makes each model whole itself.
        shutil.copytree(source.root, shelf)
        assert project.library.take("user", "molecular", "whole") == "whole"
        for kind in ("continuum", "physics"):
            project.library.take("user", kind, TUBE)
        project.studies.new("over-whole", "whole", TUBE, TUBE)
    else:
        project.import_case(case)
    body = _body(project, "molecular", "whole")
    assert "variant_of" not in body
    assert body["charge"]["edits"] == [{"residue": "GLU 18", "state": "neutral"}]
    assert ("pore" in project.items("molecular")) == held, "the parent does not come along"
    # Its changes are those from the defaults, whatever the other model of the name holds.
    assert "structure.source.path" not in {
        each.path for each in project.changes("molecular", "whole")
    }
    found = _identities(project, project.studies.case("over-whole"))
    assert found["solve"] == _identities(source, case)["solve"], "the study solves as it did"


def test_ver126_c_a_copy_whose_parent_is_the_projects_own_keeps_it_and_a_fork_brings_its_source(
    tmp_path: Path,
) -> None:
    # Dropped at each import, the name would make a second model of one text.
    source = _copied(tmp_path / "a")
    before = _bytes(source.root / "models")
    for name in ("again", "and-again"):
        source.import_case(source.studies.case("over-whole"), name=name)
        assert _bytes(source.root / "models") == before
    assert _body(source, "molecular", "whole")["variant_of"] == {
        "model": "pore.yaml",
        "linked": False,
    }

    project = Project.create(tmp_path / "b")
    project.import_case(source.studies.case("over-fork"))
    assert sorted(project.items("molecular")) == ["fork", "pore"]
    assert _body(project, "molecular", "fork")["variant_of"]["model"] == "pore.yaml"


def test_ver119_g_a_different_model_or_input_of_the_same_name_is_never_overwritten(
    tmp_path: Path, shelf: Path
) -> None:
    # `sets` names two parameter sets, so that the first is copied before the second is refused.
    project = _tube(tmp_path / "a")
    for name in ("first", "second"):
        (project.root / "inputs" / f"{name}.yaml").write_text(f"{name}\n", "utf-8")
    sets = {
        "electrolyte.parameters": "../../inputs/first.yaml",
        "electrolyte.corrections.diffusivity.model": "../../inputs/second.yaml",
    }
    project.models.derive("physics", TUBE, "sets", sets)
    project.library.save("physics", "sets")
    other = Project.create(tmp_path / "b")
    (other.root / "inputs" / "second.yaml").write_text("another\n", "utf-8")
    before = _bytes(other.root)
    with pytest.raises(ProjectError, match=r"second\.yaml is a different file"):
        other.library.take("user", "physics", "sets")
    assert (_bytes(other.root), other.items("physics")) == (before, ())

    for name in ("first", "third"):
        (project.root / "inputs" / f"{name}.yaml").write_text(f"{name}\n", "utf-8")
    (project.root / "inputs" / "second.yaml").write_text("another\n", "utf-8")
    project.models.set_value("physics", "sets", "electrolyte.parameters", "../../inputs/third.yaml")
    before, kept = _bytes(shelf), _bytes(project.root)
    for named in ({"replace": True}, {"as_name": "again"}):
        with pytest.raises(ProjectError, match=r"second\.yaml is a different file"):
            project.library.save("physics", "sets", **named)
    with pytest.raises(ProjectError, match="already holds a physics model"):
        project.library.save("physics", "sets")
    assert (_bytes(shelf), _bytes(project.root)) == (before, kept)
    assert [model.name for model in project.library.models("user")] == ["sets"]
    # A model removed by hand leaves its name in the library's index, and the name free.
    (shelf / "models" / "physics" / "sets.yaml").unlink()
    project.library.save("physics", TUBE, as_name="sets")
    assert [model.version for model in project.library.models("user")] == [1]

    shutil.rmtree(shelf)
    (project.root / "inputs" / "second.yaml").unlink()
    with pytest.raises(ProjectError, match="is not a file"):
        project.library.save("physics", "sets")
    assert not shelf.exists(), "a refused first save makes no library"

    other.library.take("presets", "physics", "pnp-nacl")
    other.models.set_value("physics", "pnp-nacl", BIAS, 0.1)
    assert other.library.take("presets", "physics", "pnp-nacl") == "pnp-nacl-2"
    assert _body(other, "physics", "pnp-nacl")["boundary_conditions"]["bias_V"] == 0.1


def test_ver119_g_a_library_model_written_by_hand_and_a_fork_are_taken_whole(
    tmp_path: Path, shelf: Path
) -> None:
    project = _saved(tmp_path / "a")
    location = shelf / "models" / "physics" / f"{TUBE}.yaml"
    text = location.read_text("utf-8")
    assert "version: 1\n" in text
    location.write_text(text.replace("version: 1\n", ""), "utf-8")
    Project.open(shelf).models.fork("physics", TUBE, "half", {SALT: 0.5})
    other = Project.create(tmp_path / "b")
    assert other.library.take("user", "physics", "half") == "half"
    assert set(other.items("physics")) == {"half", TUBE}, "a fork brings the model it follows"
    for name in ("half", TUBE):
        origin = other.models.built_on("physics", name).origin
        assert origin is not None
        assert (origin.library, origin.name, origin.version) == ("user", name, 0)
        read = read_model_file("physics", other.path("physics", name), rebase=False)
        assert origin.values == read.body, "a fork's values are its source's too"

    # A saved fork holds every value, and the project's own names the saved one as its source.
    project.models.fork("physics", TUBE, "warm", {WARM: 310.0})
    project.library.save("physics", "warm", as_name="hot")
    saved = yaml.safe_load((shelf / "models" / "physics" / "hot.yaml").read_text("utf-8"))
    assert "variant_of" not in saved and saved["electrolyte"]["concentration_M"] == 1.0
    built = project.models.built_on("physics", "warm")
    assert built.source == TUBE
    assert built.origin is not None and built.origin.name == "hot"


def test_ver119_h_an_update_lists_and_takes_only_what_the_source_changed(
    tmp_path: Path, shelf: Path
) -> None:
    _saved(tmp_path / "a")
    project = Project.create(tmp_path / "b")
    library = project.library
    library.take("user", "physics", TUBE)
    project.models.set_value("physics", TUBE, BIAS, 0.2)
    project.models.set_value("physics", TUBE, WARM, 305.0)
    assert library.update("physics", TUBE) is None, "a value edited here is no update"

    # Changed by hand, its version left.
    source = Project.open(shelf)
    source.models.set_value("physics", TUBE, SALT, 0.5)
    source.models.set_value("physics", TUBE, WARM, 310.0)
    before = _bytes(project.root)
    update = library.update("physics", TUBE)
    assert update is not None
    assert update.version == 1
    warm = (WARM, None, 305.0, 310.0)
    assert set(update.rows) == {(SALT, 1.0, 1.0, 0.5), warm}, "where both changed it, all three"
    newer = {model.name: model.newer for model in library.models("project")}
    assert newer == {TUBE: True}
    assert _bytes(project.root) == before, "an update read and left writes nothing"

    with pytest.raises(ProjectError, match="lists no"):
        library.take_update("physics", TUBE, [SALT, BIAS])
    assert _bytes(project.root) == before
    library.take_update("physics", TUBE, [SALT])
    written = {path: raw for path, raw in _bytes(project.root).items() if before[path] != raw}
    assert written.keys() == {project.path("physics", TUBE)}
    values = dict(leaves(read_model_file("physics", project.path("physics", TUBE)).body))
    assert (values[SALT], values[BIAS], values[WARM]) == (0.5, 0.2, 305.0)
    update = library.update("physics", TUBE)
    assert update is not None and update.rows == (warm,)

    source.models.rename("physics", TUBE, "renamed")
    assert library.update("physics", TUBE) == update, "a renamed source is still the source"
    source.models.rename("physics", "renamed", TUBE)

    library.take_update("physics", TUBE)
    values = dict(leaves(read_model_file("physics", project.path("physics", TUBE)).body))
    assert (values[SALT], values[BIAS], values[WARM]) == (0.5, 0.2, 310.0)
    assert library.update("physics", TUBE) is None
    assert not any(model.newer for model in library.models("project"))

    source.models.set_value("physics", TUBE, WARM, None)
    library.take_update("physics", TUBE)
    values = dict(leaves(read_model_file("physics", project.path("physics", TUBE)).body))
    assert WARM not in values, "a value the source dropped is dropped"


def test_ver133_a_taken_model_edited_as_its_refusal_says_shows_no_update_of_its_terms(
    tmp_path: Path, shelf: Path
) -> None:
    # Were the list that its origin records not named too, the source would seem to have changed.
    _saved(tmp_path / "a")
    listed = [term.name for term in declaration("pnp-ns").terms if term.name != "Advection"]
    Project.open(shelf).models.set_value("physics", TUBE, "physics.terms", listed)
    project = Project.create(tmp_path / "b")
    project.library.take("user", "physics", TUBE)
    file = project.path("physics", TUBE)
    today = file.read_text("utf-8")
    text = today.replace("nanopnp/physics-model/v0.10", EARLIER)
    lines = [line for line in text.splitlines() if line.strip() != "- Migration"]
    file.write_text("\n".join(lines) + "\n", "utf-8")
    held = file.read_bytes()
    with pytest.raises(CaseValidationError, match=r"origin\.values\.physics\.terms") as refused:
        project.library.update("physics", TUBE)
    assert refused.value.file == str(file) and file.read_bytes() == held
    file.write_text(today, "utf-8")
    assert project.library.update("physics", TUBE) is None


def test_ver109_an_earlier_library_of_the_users_is_refused_unchanged_and_the_presets_stand(
    tmp_path: Path, shelf: Path
) -> None:
    # Converted by a save, the user's own library would no longer open in the version they keep.
    project = _saved(tmp_path / "a")
    file = shelf / PROJECT_FILENAME
    today = file.read_text("utf-8")
    file.write_text(today.replace(PROJECT_SCHEMA, "nanopnp/project/v0.9"), "utf-8")
    held = _bytes(shelf)
    library = project.library
    for act in (
        lambda: library.models("user"),
        lambda: library.take("user", "physics", TUBE),
        lambda: library.save("physics", TUBE, replace=True),
    ):
        with pytest.raises(ProjectError, match=r"nanopnp/project/v0\.9") as refused:
            act()
        assert refused.value.file == str(file) and PROJECT_SCHEMA in str(refused.value)
        assert _bytes(shelf) == held
    assert {model.name for model in library.models("presets")} >= {"cylinder-2nm", "pnp-nacl"}
    assert library.take("presets", "physics", "pnp-nacl") in project.items("physics")
    file.write_text(today, "utf-8")
    assert library.models("user")


def test_fr32_a_refused_source_is_named_and_not_read_as_an_unchanged_one(
    tmp_path: Path, shelf: Path
) -> None:
    project = _saved(tmp_path / "a")
    library = project.library
    assert library.take("presets", "physics", "pnp-nacl") == "pnp-nacl"
    assert library.updates() == ((), {})
    source = Project.open(shelf).path("physics", TUBE)
    whole = source.read_text("utf-8")
    source.write_text(whole.replace("schema: nanopnp/", "schema: other/"), "utf-8")
    newer, refused = library.updates()
    # Its file is refused, and the two models taken beside it are read.
    assert newer == () and set(refused) == {f"physics/{TUBE}"}
    assert str(source) in refused[f"physics/{TUBE}"]
    file = shelf / PROJECT_FILENAME
    file.write_text(
        file.read_text("utf-8").replace(PROJECT_SCHEMA, "nanopnp/project/v0.9"), "utf-8"
    )
    newer, refused = library.updates()
    # The library's own refusal stands for its models.
    assert newer == () and set(refused) == {"user"}


def test_ver119_h_an_update_brings_the_input_a_taken_row_names_and_not_a_files_new_contents(
    tmp_path: Path, shelf: Path
) -> None:
    author = _saved(tmp_path / "a")
    project = Project.create(tmp_path / "b")
    library = project.library
    for kind in MODEL_KINDS:
        library.take("user", kind, TUBE)
    project.studies.new("own", TUBE, TUBE, TUBE)
    atoms = shelf / "inputs" / "atoms.pqr"
    text = atoms.read_text("utf-8")
    atoms.write_text(text + "REMARK changed\n", "utf-8")
    assert library.update("molecular", TUBE) is None
    atoms.write_text(text, "utf-8")

    (author.root / "inputs" / "moved.pqr").write_text(text.replace("GLU", "ASP"), "utf-8")
    author.models.set_value("molecular", TUBE, "inputs.pqr.path", "../../inputs/moved.pqr")
    author.library.save("molecular", TUBE, replace=True)
    path = "../../inputs/moved.pqr"
    update = library.update("molecular", TUBE)
    assert update is not None and update.version == 2
    assert update.rows == (
        ("inputs.pqr.path", "../../inputs/atoms.pqr", "../../inputs/atoms.pqr", path),
    )

    held = project.root / "inputs" / "moved.pqr"
    held.write_text("another file\n", "utf-8")
    before = _bytes(project.root)
    with pytest.raises(ProjectError, match="is a different file"):
        library.take_update("molecular", TUBE)
    assert _bytes(project.root) == before
    held.unlink()
    library.take_update("molecular", TUBE)
    assert held.read_bytes() == (shelf / "inputs" / "moved.pqr").read_bytes()
    assert project.studies.case("own").inputs.pqr.path == held  # type: ignore[union-attr]
    origin = project.models.built_on("molecular", TUBE).origin
    assert origin is not None and origin.version == 2


def test_ver119_h_an_update_of_a_taken_fork_leaves_the_model_it_follows(
    tmp_path: Path, shelf: Path
) -> None:
    _saved(tmp_path / "a")
    source = Project.open(shelf)
    source.models.set_value("physics", TUBE, WARM, 310.0)
    source.models.fork("physics", TUBE, "half", {SALT: 0.5})
    project = Project.create(tmp_path / "b")
    project.library.take("user", "physics", "half")
    kept = project.path("physics", TUBE).read_bytes()
    source.models.set_value("physics", TUBE, WARM, None)
    project.library.take_update("physics", "half")
    # The fork reads its own source here, which still holds 310 K: it holds the default itself.
    read = read_model_file("physics", project.path("physics", "half"))
    assert read.body["electrolyte"]["temperature_K"] == 298.15
    assert project.path("physics", TUBE).read_bytes() == kept
    assert project.library.update("physics", "half") is None


NACL = [{"name": "Na+", "z": 1}, {"name": "Cl-", "z": -1}]
FITTED = ("diffusivity", "mobility", "viscosity", "permittivity", "density")


def _salt(model: str, corrections: str, steric: str) -> dict[str, object]:
    return {
        "electrolyte.species": NACL,
        SALT: 0.15,
        "electrolyte.parameters": "willems2020_nacl",
        **{f"electrolyte.corrections.{name}.model": corrections for name in FITTED},
        "electrolyte.corrections.steric.model": steric,
        BIAS: 0.0,
        "physics.model": model,
        "physics.solid_permittivities": {"protein": 20.0, "membrane": 3.2},
    }


# Each shipped model's version and values. A value changed here raises the version beside it: a
# project that took the model is offered the change by its values, and told it by its version.
PRESETS: dict[tuple[ModelKind, str], tuple[int, dict[str, object]]] = {
    ("molecular", "no-structure"): (1, {}),
    ("continuum", "cylinder-2nm"): (
        1,
        {
            "geometry.pore.shape": "cylinder",
            "geometry.pore.radius_nm": 2,
            "geometry.membrane.thickness_nm": 6,
            "geometry.reservoir.radius_nm": 10,
            "numerics.mesh.maxh_nm": 4,
            "numerics.mesh.wall_h_nm": 0.35,
        },
    ),
    ("physics", "epnp-ns-nacl"): (1, _salt("epnp-ns", "willems2020_nacl", "borukhov")),
    ("physics", "pnp-ns-nacl"): (1, _salt("pnp-ns", "none", "none")),
    ("physics", "pnp-nacl"): (
        1,
        _salt("pnp", "none", "none")
        | {f"physics.{name}": False for name in ("flow", "variable_density", "inertia")},
    ),
}


def test_ver119_i_the_shipped_models_hold_their_values_run_together_and_are_never_written(
    tmp_path: Path, shelf: Path
) -> None:
    before = _bytes(PRESETS_DIR)
    project = Project.create(tmp_path / "b")
    library = project.library
    shipped = library.models("presets")
    assert set(shipped) == {
        LibraryModel("presets", kind, name, version)
        for (kind, name), (version, _) in PRESETS.items()
    }
    for (kind, name), (_, values) in PRESETS.items():
        body = read_model_file(kind, PRESETS_DIR / "models" / kind / f"{name}.yaml").body
        assert dict(leaves(body)) == values, name
        assert library.take("presets", kind, name) == name
    for physics in project.items("physics"):
        project.studies.new(physics, "no-structure", "cylinder-2nm", physics)
        if physics == "pnp-nacl":
            # A model with no flow has no ladder to climb, and the continuation is the study's.
            project.studies.set_value(physics, "numerics.continuation", "none")
        assert project.studies.case(physics).structure is None
        mesh = project.session().run(project.studies.case(physics), upto="mesh")
        assert "mesh" in mesh.artefacts, physics
    assert project.problems() == ()

    project.models.set_value("physics", "pnp-nacl", SALT, 0.5)
    project.library.save("physics", "pnp-nacl")
    location = project.path("physics", "epnp-ns-nacl")
    location.write_text(location.read_text("utf-8").replace("borukhov", "none"), "utf-8")
    project.library.take_update("physics", "epnp-ns-nacl")
    assert _bytes(PRESETS_DIR) == before
    assert not (PRESETS_DIR / STORE_FOLDER).exists(), "a read of the shipped models takes no lock"
    assert {model.name for model in library.models("user")} == {"pnp-nacl"}


def test_fr32_forks_the_tidy_and_the_libraries_keep_what_another_program_saved(
    tmp_path: Path,
) -> None:
    # A stale index written back whole undid the items another program had made meanwhile.
    bench = _tube(tmp_path / "project")
    notebook = Project.open(bench.root)

    def physics() -> list[str]:
        return read_project(bench.root).names("physics")

    bench.models.new("physics", "one")
    notebook.models.fork("physics", TUBE, "fork", {"electrolyte.concentration_M": 0.5})
    assert physics() == [TUBE, "one", "fork"]
    bench.models.new("physics", "two")
    notebook.models.send_back("physics", "fork")
    notebook.models.tidy([("physics", "fork")])
    assert physics() == [TUBE, "one", "two"]
    bench.models.new("physics", "three")
    study = notebook.items("study")[0]
    notebook.models.fork_for_study(study, "physics", "own")
    assert physics() == [TUBE, "one", "two", "three", "own"]
    bench.models.new("physics", "four")
    notebook.library.save("physics", "own")
    assert notebook.library.take("presets", "physics", "epnp-ns-nacl") == "epnp-ns-nacl"
    assert physics() == [TUBE, "one", "two", "three", "own", "four", "epnp-ns-nacl"]
    assert all(bench.path("physics", name).is_file() for name in physics())
    assert not bench.path("physics", "fork").exists()


def test_fr32_a_refused_first_save_keeps_the_library_another_program_saved_to(
    tmp_path: Path, shelf: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The name is looked at under the library's lock, so another save may come before the look.
    mine, other = _tube(tmp_path / "a"), _tube(tmp_path / "b")

    def made(root: Path, name: str) -> ProjectFolder:
        folder = create_folder(root, name)
        monkeypatch.undo()
        monkeypatch.setenv("NANOPNP_LIBRARY", str(shelf))
        other.library.save("physics", TUBE)
        return folder

    monkeypatch.setattr(library_module, "create_folder", made)
    with pytest.raises(ProjectError, match="already holds a physics model"):
        mine.library.save("physics", TUBE)
    assert [model.name for model in mine.library.models("user")] == [TUBE]


def test_fr32_a_first_save_leaves_the_library_another_program_made_just_before(
    tmp_path: Path, shelf: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Taken for its own, the other program's library, still empty, was removed under it.
    project = _tube(tmp_path / "a")
    made: list[ProjectFolder] = []

    def second(root: Path, name: str) -> ProjectFolder:
        made.append(create_folder(root, name))
        return create_folder(root, name)

    with monkeypatch.context() as patch:
        patch.setattr(library_module, "create_folder", second)
        with pytest.raises(ProjectError, match="not empty"):
            project.library.save("physics", TUBE)
    assert len(made) == 1 and read_project(shelf) == made[0].file
    assert (shelf / "inputs").is_dir()
    project.library.save("physics", TUBE)
    assert [model.name for model in project.library.models("user")] == [TUBE]


def test_fr32_a_save_makes_the_library_again_where_a_failed_first_save_took_it_away(
    tmp_path: Path, shelf: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The save was refused, and what it left in the folder refused every later one.
    project = _tube(tmp_path / "a")
    create_folder(shelf, "library")
    staging = library_module.staging

    def after(folder: ProjectFolder, sources: Iterable[Path]) -> AbstractContextManager[Any]:
        assert discard_folder(shelf)
        shelf.rmdir()
        return staging(folder, sources)

    monkeypatch.setattr(library_module, "staging", after)
    project.library.save("molecular", TUBE)
    monkeypatch.setattr(library_module, "staging", staging)
    project.library.save("physics", TUBE)
    assert [model.name for model in project.library.models("user")] == [TUBE, TUBE]


def test_fr32_a_save_that_ends_on_a_full_disk_leaves_the_library_and_the_project_as_they_were(
    tmp_path: Path, shelf: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The saved model's file stayed without its index entry, and the retry asked for `replace`.
    project = _tube(tmp_path / "a")
    kept = _bytes(project.root)

    def fails(where: str, *, passed: int = 0, **options: bool) -> None:
        left = [write_project] * passed

        def full(root: Path, file: ProjectFile, *_: object) -> None:
            if not left:
                raise OSError("no space left")
            left.pop()(root, file)

        with monkeypatch.context() as patch:
            patch.setattr(where, full)
            with pytest.raises(OSError, match="no space"):
                project.library.save("molecular", TUBE, **options)
        assert _bytes(project.root) == kept

    index = "nanopnp.api.project.folder.write_project"
    for passed in (0, 1):  # the library's making, then the write that ends the save
        fails(index, passed=passed)
        assert not shelf.exists()
    project.library.save("physics", TUBE)
    kept, held = _bytes(project.root), _bytes(shelf)
    fails(index)
    assert _bytes(shelf) == held
    # A project's model that cannot name the saved one, after the saved one was written.
    fails("nanopnp.api.project.library.ProjectLibrary._record")
    assert _bytes(shelf) == held
    project.library.save("molecular", TUBE)
    assert [model.version for model in project.library.models("user")] == [1, 1]

    project.models.set_value("molecular", TUBE, "inputs.pqr", None)
    kept, held = _bytes(project.root), _bytes(shelf)
    fails("nanopnp.api.project.library.ProjectLibrary._record", replace=True)
    assert _bytes(shelf) == held, "the replaced model has its text again"


@pytest.mark.skipif(sys.platform == "win32", reason="a link needs a privilege there")
def test_fr32_a_library_folder_that_is_a_link_takes_nothing_from_itself(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Opened, the project has the folder's own path, which was compared with the link's.
    kept, config = tmp_path / "kept", tmp_path / "config"
    for folder in (kept, config):
        folder.mkdir()
    (config / "library").symlink_to(kept, target_is_directory=True)
    monkeypatch.delenv("NANOPNP_LIBRARY")
    monkeypatch.setenv("NANOPNP_CONFIG", str(config))
    _tube(tmp_path / "a").library.save("physics", TUBE)
    library = Project.open(config / "library")
    before = _bytes(kept)
    with pytest.raises(ProjectError, match="is your own library"):
        library.library.save("physics", TUBE, as_name="again")
    with pytest.raises(ProjectError, match="is your own library"):
        library.library.take("user", "physics", TUBE)
    assert _bytes(kept) == before


def test_fr32_a_save_is_refused_for_a_fork_the_librarys_index_lacks(
    tmp_path: Path, shelf: Path
) -> None:
    project = _tube(tmp_path / "a")
    project.models.set_value("physics", TUBE, SALT, 0.15)
    project.library.save("physics", TUBE)
    source = shelf / "models" / "physics" / f"{TUBE}.yaml"
    fork = {
        "schema": yaml.safe_load(source.read_text("utf-8"))["schema"],
        "name": "half",
        "exposes": [{"name": "salt", "path": SALT, "range": [0.1, 0.2]}],
        "variant_of": {"model": f"{TUBE}.yaml", "linked": True},
    }
    source.with_name("half.yaml").write_text(yaml.safe_dump(fork), "utf-8")
    before = _bytes(shelf)
    project.models.set_value("physics", TUBE, SALT, 0.5)
    with pytest.raises(CaseValidationError, match="The linked copy half of physics model"):
        project.library.save("physics", TUBE, replace=True)
    assert _bytes(shelf) == before


def test_ver120_a_the_differences_of_two_models_are_the_paths_they_read_apart(
    tmp_path: Path,
) -> None:
    project = _saved(tmp_path / "a")
    models, library = project.models, project.library
    models.derive("physics", TUBE, "same", {})
    assert library.differences("physics", TUBE, "same") == ()
    # The fork holds the salt alone; the tube's file holds no temperature, whose default is 298.15.
    models.derive("physics", TUBE, "warm", {WARM: 310.0, BIAS: 0.2})
    models.fork("physics", "warm", "salted", {SALT: 0.5})
    assert set(library.differences("physics", TUBE, "salted")) == {
        (WARM, 298.15, 310.0),
        (BIAS, 0.05, 0.2),
        (SALT, 1.0, 0.5),
    }, "a fork is read with its source's values"
    assert set(library.differences("physics", "salted", "warm")) == {(SALT, 0.5, 1.0)}
    models.derive("physics", TUBE, "written", {WARM: 298.15})
    assert library.differences("physics", TUBE, "written") == (), "the default, written out"

    for kind in MODEL_KINDS:
        assert library.differences(kind, TUBE, TUBE, source="user") == (), "as it was saved"
    models.set_value("physics", TUBE, SALT, 2.0)
    assert library.differences("physics", TUBE, TUBE, source="user") == ((SALT, 2.0, 1.0),)

    library.take("presets", "physics", "pnp-ns-nacl")
    models.set_value("physics", "pnp-ns-nacl", SALT, 0.15)
    assert library.differences("physics", "pnp-ns-nacl", "epnp-ns-nacl", source="presets") == (
        *((f"electrolyte.corrections.{name}.model", "none", "willems2020_nacl") for name in FITTED),
        ("electrolyte.corrections.steric.model", "none", "borukhov"),
        ("physics.model", "pnp-ns", "epnp-ns"),
    )
    with pytest.raises(ProjectError, match="holds no physics model 'gone'"):
        library.differences("physics", TUBE, "gone", source="presets")


def _swept(project: Project, study: str, salts: list[float]) -> Path:
    sweep = project.root / "sweeps" / f"{study}.sweep.yaml"
    sweep.parent.mkdir(exist_ok=True)
    body = {
        "schema": "nanopnp/sweep/v0.5",
        "name": study,
        "base": f"../studies/{study}.yaml",
        "axes": [{"name": "salt", "path": SALT, "values": salts}],
    }
    sweep.write_text(yaml.safe_dump(body, sort_keys=False), "utf-8")
    return sweep


def test_ver120_a_a_cloned_study_solves_as_its_source_and_has_its_sweep(tmp_path: Path) -> None:
    project = _tube(tmp_path)
    project.studies.set_value(TUBE, BIAS, 0.1)
    sweep = _swept(project, TUBE, [0.1, 0.2])
    project.session().run(project.studies.case(TUBE), upto="mesh")
    assert len(project.runs.of(TUBE)) == 1
    keyed = _identities(project, project.studies.case(TUBE))
    before = _bytes(project.root)

    copy = project.studies.clone(TUBE, "copy")
    assert project.items("study") == (TUBE, "copy")
    held = yaml.safe_load(copy.read_text("utf-8"))
    assert held == {**_body(project, "study", TUBE), "name": "copy"}, "the same three models"
    assert project.runs.of("copy") == ()
    found = _identities(project, project.studies.case("copy"))
    # The case's own key holds the study's name, and the last two stages read the case's.
    named = {"case", "qoi", "report"}
    assert {stage: key for stage, key in found.items() if stage not in named} == {
        stage: key for stage, key in keyed.items() if stage not in named
    }

    copied = project.root / "sweeps" / "copy.sweep.yaml"
    document = load_sweep(copied)
    assert (document.name, document.base_path(copied)) == ("copy", copy)
    plans = [build_plan(load_sweep(file), source=file) for file in (sweep, copied)]
    values = [[point.assignments for point in plan.points] for plan in plans]
    assert values[0] == values[1] == [{SALT: 0.1}, {SALT: 0.2}]
    after = _bytes(project.root)
    moved = {path for path in after if before.get(path) != after[path]}
    assert moved == {copy, copied, project.root / "nanopnp-project.yaml"}

    # A sweep written by hand that varies another case varies that case in the copy too.
    project.studies.new("other", TUBE, TUBE, TUBE)
    _swept(project, "other", [0.3])
    named = project.root / "sweeps" / "other.sweep.yaml"
    named.write_text(sweep.read_text("utf-8"), "utf-8")
    project.studies.clone("other", "second")
    copied = project.root / "sweeps" / "second.sweep.yaml"
    document = load_sweep(copied)
    assert (document.name, document.base_path(copied)) == ("second", project.path("study", TUBE))


def test_ver120_a_a_refused_clone_leaves_every_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    project = _tube(tmp_path)
    project.studies.new("other", TUBE, TUBE, TUBE)
    _swept(project, TUBE, [0.1, 0.2])
    # Left by a study since removed: it is no sweep of the copy's.
    stood = _swept(project, "copy", [0.7])
    before = _bytes(project.root)
    with pytest.raises(ProjectError, match="already holds a study named other"):
        project.studies.clone(TUBE, "other")
    assert _bytes(project.root) == before

    # Refused after the study and its sweep are written, as where the disk is full.
    def full(*_: object) -> None:
        assert stood.read_bytes() != before[stood]
        raise OSError("No space left on device")

    with monkeypatch.context() as patched:
        patched.setattr(folder_module, "write_project", full)
        with pytest.raises(OSError, match="No space"):
            project.studies.clone(TUBE, "copy")
    assert _bytes(project.root) == before
    assert project.items("study") == (TUBE, "other")

    project.studies.clone("other", "copy")
    assert not stood.exists(), "a study with no sweep is copied with none"


def test_ver120_a_a_taken_model_is_named_in_the_study_or_not_taken(tmp_path: Path) -> None:
    project = _saved(tmp_path / "a")
    taken = project.library.take("presets", "physics", "epnp-ns-nacl", study=TUBE)
    assert _body(project, "study", TUBE)["models"]["physics"] == f"../models/physics/{taken}.yaml"

    # The study overrides the pore the taken model does not draw, so the two form no case.
    project.library.take("presets", "continuum", "cylinder-2nm", study=TUBE)
    project.studies.set_value(TUBE, "geometry.pore.radius_nm", 1.5)
    project.library.save("continuum", TUBE, as_name="shelved")
    before = _bytes(project.root)
    with pytest.raises(CaseValidationError):
        project.library.take("user", "continuum", "shelved", study=TUBE)
    assert _bytes(project.root) == before
    assert "shelved" not in project.items("continuum")
    with pytest.raises(ProjectError, match="holds no study 'gone'"):
        project.library.take("presets", "physics", "pnp-nacl", study="gone")
    assert _bytes(project.root) == before


def test_ver120_a_a_study_over_a_model_with_no_ladder_sets_continuation_off(
    tmp_path: Path,
) -> None:
    project = _tube(tmp_path)
    for name in ("pnp-nacl", "pnp-ns-nacl"):
        project.library.take("presets", "physics", name)

    def own(study: str) -> object:
        return _body(project, "study", study).get("numerics", {}).get("continuation")

    studies = project.studies
    studies.new("plain", TUBE, TUBE, "pnp-nacl")
    studies.new("laddered", TUBE, TUBE, "pnp-ns-nacl")
    assert (own("plain"), own("laddered")) == ("none", None)
    assert studies.case("plain").numerics.continuation == "none"
    studies.set_value("laddered", "models.physics", "pnp-nacl")
    assert own("laddered") == "none"
    assert not studies.ladder_off("laddered")
    assert studies.ladder_off("laddered", "epnp-ns")
    # A composed model takes no ladder, though the model it is composed from does (VER-127).
    without = [term.name for term in declaration("epnp-ns").terms if term.name != "Advection"]
    assert not studies.ladder_off("laddered", "epnp-ns", without)
    assert not studies.ladder_off("laddered", "epnp-ns", ["Poisson"]), "a refused list"
    studies.set_value("laddered", "models.physics", "pnp-ns-nacl")
    assert own("laddered") == "none", "no change of model removes the key"
    assert studies.ladder_off("laddered")

    studies.new("explicit", TUBE, TUBE, "pnp-ns-nacl")
    studies.set_value("explicit", "numerics.continuation", "default_ladder")
    studies.set_value("explicit", "models.physics", TUBE)
    assert own("explicit") == "default_ladder", "the strategy the model admits stays"

    project.library.take("presets", "physics", "epnp-ns-nacl")
    project.models.set_value("physics", "epnp-ns-nacl", "physics.terms", without)
    studies.new("composed", TUBE, TUBE, "epnp-ns-nacl")
    assert own("composed") == "none", "a composed model admits no ladder (VER-127)"

    # A study whose model is gone takes one while another of its values is refused, and that
    # model's strategy with it.
    studies.new("refused", TUBE, TUBE, TUBE)
    body = _body(project, "study", "refused")
    body["models"]["physics"] = "../models/physics/gone.yaml"
    body["numerics"] = {"log_variables": "perhaps"}
    project.path("study", "refused").write_text(yaml.safe_dump(body, sort_keys=False), "utf-8")
    studies.set_value("refused", "models.physics", "pnp-nacl")
    assert own("refused") == "none"


def test_ver120_b_the_library_is_the_variables_folder_then_the_settings_then_the_default(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    config = (tmp_path / "config").resolve()
    config.mkdir()
    monkeypatch.setenv("NANOPNP_CONFIG", str(config))
    settings, named = config / SETTINGS_FILENAME, (tmp_path / "named").resolve()

    def printed() -> Path:
        entry = "import sys; from nanopnp.cli import main; sys.exit(main(['--env']))"
        command = [sys.executable, "-c", entry]
        ran = subprocess.run(command, capture_output=True, text=True, check=True, timeout=120)
        (line,) = (line for line in ran.stdout.splitlines() if line.startswith("library "))
        return Path(line.removeprefix("library").split(" (NANOPNP_LIBRARY=")[0].strip())

    settings.write_text(yaml.safe_dump({"library_folder": str(named)}), "utf-8")
    shelf = Path(os.environ["NANOPNP_LIBRARY"]).resolve()
    assert library_root() == printed() == shelf, "the variable wins"
    monkeypatch.delenv("NANOPNP_LIBRARY")
    assert library_root() == printed() == named
    for held in ("library_folder: shelf\n", "library_folder: 3\n", "a: [\n", "- a\n", ""):
        settings.write_text(held, "utf-8")
        assert library_root() == config / "library", held
    settings.unlink()
    assert library_root() == printed() == config / "library"
