"""The changing actions of the agent, each against the library's calls on a copy (VER-139)."""

from __future__ import annotations

import json
import shutil
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pytest
import yaml

from nanopnp import Project
from nanopnp.agent.actions import ACTIONS, perform
from nanopnp.api.case import Case
from nanopnp.api.project import Layer
from nanopnp.io.project import PROJECT_FILENAME, STORE_FOLDER, read_project, write_project
from nanopnp.validation.charged_tube import write_charged_tube
from tests.gui import gui_server
from tests.tier1.agent.test_agent_actions import tree
from tests.tier1.api.test_project_preflight import BIAS, TUBE, charged

SALT = "electrolyte.concentration_M"
WARM = "electrolyte.temperature_K"
LADDER = "numerics.continuation"
PQR_PATH = "inputs.pqr.path"
STUDY = f"study/{TUBE}"
PHYSICS = f"physics/{TUBE}"
MOLECULAR = f"molecular/{TUBE}"
EDITS = [{"residue": "GLU 110", "state": "neutral"}]


@dataclass(frozen=True)
class Row:
    """One changing action beside the library's calls that make the same change.

    Each side of a row is a folder that holds the project in ``project/`` and the user's library
    in ``shelf/``. The files outside both lie in ``../outside``, so that a path from either
    project to one of them is the same text.

    Parameters
    ----------
    direct
        Makes the change on the other side's project, given the folder of the files outside.
    outside
        Each path outside the project with what was done to it, the path from the side's folder.
    removed
        Reads, before the action, what it is to have taken away from the library.
    prepare
        Readies the project before it is copied for the two sides, given its side's folder.
    writes
        Whether the action changes a file of the project.
    """

    action: str
    arguments: Mapping[str, Any]
    direct: Callable[[Project, Path], object]
    item: str | None = None
    before: Mapping[str, object] | None = None
    removed: Callable[[Path], Mapping[str, object]] | None = None
    outside: tuple[tuple[str, str], ...] = ()
    prepare: Callable[[Project, Path], None] | None = None
    base: str = "tube"
    writes: bool = True
    case: str = ""


def _donate(start: Path, *kinds: str) -> None:
    # Saves from a copy, so that the project itself records no source.
    donor = shutil.copytree(start / "project", start / "donor")
    for kind in kinds:
        Project.open(donor).library.save(kind, TUBE)
    shutil.rmtree(donor)


def _shelved(_: Project, start: Path) -> None:
    # The user's library: the tube's molecular and physics models, and a fork of the physics one.
    _donate(start, "molecular", "physics")
    Project.open(start / "shelf").models.fork("physics", TUBE, "half", {SALT: 0.5})


def _saved_molecular(project: Project, _: Path) -> None:
    project.library.save("molecular", TUBE)


def _changed_physics(project: Project, start: Path) -> None:
    project.library.save("physics", TUBE)
    shelf = Project.open(start / "shelf")
    shelf.models.set_value("physics", TUBE, SALT, 0.2)
    shelf.models.set_value("physics", TUBE, WARM, 310.0)


def _changed_input(project: Project, start: Path) -> None:
    project.library.save("molecular", TUBE)
    shutil.copy(start.parent / "outside" / "more.pqr", start / "shelf" / "inputs" / "more.pqr")
    shelf = Project.open(start / "shelf")
    shelf.models.set_value("molecular", TUBE, PQR_PATH, "../../inputs/more.pqr")


def _empty_shelf(_: Project, start: Path) -> None:
    (start / "shelf").mkdir()


def _warm_fork(project: Project, _: Path) -> None:
    project.models.fork("physics", TUBE, "warm", {SALT: 0.5, WARM: 310.0})


def _linked(project: Project, start: Path) -> None:
    case = Case.load(start.parent / "outside" / "case" / "case.yaml")
    project.import_case(case, "linked", link=True)


def _other(project: Project, start: Path) -> None:
    # A project outside, whose study names a fork, to import a case of model files from.
    other = Project.open(shutil.copytree(project.root, start.parent / "outside" / "other"))
    other.models.fork("physics", TUBE, "warm", {WARM: 310.0})
    other.studies.new("over-warm", TUBE, TUBE, "warm")


def _replaced_model(shelf: Path) -> Mapping[str, object]:
    held = (shelf / "models" / "molecular" / f"{TUBE}.yaml").read_text("utf-8")
    return {"model": yaml.safe_load(held)}


CASE_READ = tuple(
    (f"../outside/case/{name}", "read") for name in ("case.yaml", "atoms.pqr", "profile.yaml")
)

ROWS: tuple[Row, ...] = (
    Row(
        "set_value",
        {"item": STUDY, "path": BIAS, "value": 0.02},
        lambda project, _: project.studies.set_value(TUBE, BIAS, 0.02),
        item=STUDY,
        before={BIAS: None},
    ),
    Row(
        "reset_value",
        {"kind": "study", "name": TUBE, "path": BIAS},
        lambda project, _: project.reset("study", TUBE, BIAS),
        # The study sets no bias, so the reset is of its physics model.
        item=PHYSICS,
        before={BIAS: 0.05},
        case="through-its-model",
    ),
    Row(
        "reset_value",
        {"kind": "study", "name": STUDY, "path": LADDER},
        lambda project, _: project.reset("study", TUBE, LADDER),
        item=STUDY,
        before={LADDER: "none"},
        case="of-the-study",
    ),
    Row(
        "reset_value",
        {"kind": "physics", "name": TUBE, "path": "physics.flow"},
        lambda project, _: project.reset("physics", TUBE, "physics.flow"),
        item=PHYSICS,
        before={"physics.flow": False},
        case="of-a-model",
    ),
    Row(
        "new_study",
        {"name": "second", "molecular": TUBE, "continuum": TUBE, "physics": TUBE},
        lambda project, _: project.studies.new("second", TUBE, TUBE, TUBE),
        item="study/second",
    ),
    Row(
        "clone_study",
        {"study": STUDY, "name": "twin"},
        lambda project, _: project.studies.clone(TUBE, "twin"),
        item="study/twin",
    ),
    Row(
        "relist_deleted_studies",
        {"gone": ["gone"]},
        lambda project, _: project.studies.relist(["gone"]),
    ),
    Row(
        "import_case",
        {"path": "../../outside/case/case.yaml", "name": "imported"},
        lambda project, outside: project.import_case(
            Case.load(outside / "case" / "case.yaml"), "imported"
        ),
        item="study/imported",
        outside=CASE_READ,
        case="copying",
    ),
    Row(
        "import_case",
        {"path": "../../outside/case/case.yaml", "name": "imported", "link": True},
        lambda project, outside: project.import_case(
            Case.load(outside / "case" / "case.yaml"), "imported", link=True
        ),
        item="study/imported",
        outside=CASE_READ,
        case="linking",
    ),
    Row(
        "import_case",
        {"path": "../../outside/other/studies/over-warm.yaml"},
        lambda project, outside: project.import_case(
            Case.load(outside / "other" / "studies" / "over-warm.yaml")
        ),
        item="study/over-warm",
        # The fork brings the model that it follows.
        outside=tuple(
            (f"../outside/other/{name}", "read")
            for name in (
                "studies/over-warm.yaml",
                f"models/molecular/{TUBE}.yaml",
                f"models/continuum/{TUBE}.yaml",
                "models/physics/warm.yaml",
                f"models/physics/{TUBE}.yaml",
                "inputs/atoms.pqr",
                "inputs/profile.yaml",
            )
        ),
        prepare=_other,
        case="of-model-files",
    ),
    Row(
        "first_study",
        {"structure": "../../outside/ring.pdb"},
        lambda project, outside: project.first_study(outside / "ring.pdb"),
        item="study/ring",
        outside=(("../outside/ring.pdb", "read"),),
        base="empty",
    ),
    Row(
        "new_model",
        {"kind": "physics", "name": "fresh"},
        lambda project, _: project.models.new("physics", "fresh"),
        item="physics/fresh",
    ),
    Row(
        "fork_model",
        {"kind": "physics", "source": TUBE, "name": "warm", "values": {WARM: 310.0}},
        lambda project, _: project.models.fork("physics", TUBE, "warm", {WARM: 310.0}),
        item="physics/warm",
    ),
    Row(
        "fork_model_for_study",
        {"study": TUBE, "kind": "physics", "name": "own"},
        lambda project, _: project.models.fork_for_study(TUBE, "physics", "own"),
        item=STUDY,
        before={"models.physics": TUBE},
    ),
    Row(
        "derive_model",
        {"kind": "physics", "parent": TUBE, "name": "dilute", "values": {SALT: 0.5}},
        lambda project, _: project.models.derive("physics", TUBE, "dilute", {SALT: 0.5}),
        item="physics/dilute",
    ),
    Row(
        "rename_model",
        {"kind": "continuum", "old": TUBE, "new": "renamed"},
        lambda project, _: project.models.rename("continuum", TUBE, "renamed"),
        item="continuum/renamed",
    ),
    Row(
        "choose_physics",
        {"name": TUBE, "model": "pnp-ns"},
        lambda project, _: project.models.choose_physics(TUBE, "pnp-ns"),
        item=PHYSICS,
        before={"physics.model": "poisson", "physics.variable_density": False},
    ),
    Row(
        "set_model_values",
        {
            "kind": "physics",
            "name": TUBE,
            "values": {SALT: 0.5, WARM: 300.0},
            "defaults": ["boundary_conditions.bias_V"],
        },
        lambda project, _: project.models.set_values(
            "physics", TUBE, {SALT: 0.5, WARM: 300.0}, defaults=[BIAS]
        ),
        item=PHYSICS,
        before={SALT: 1.0, WARM: None, BIAS: 0.05},
    ),
    Row(
        "pair_model",
        {"name": TUBE, "molecular": "pore"},
        lambda project, _: project.models.set_built_with(TUBE, "pore"),
        item=f"continuum/{TUBE}",
    ),
    Row(
        "set_layers",
        {"name": "pore", "layers": [{"draws": "chain", "of": "A"}]},
        lambda project, _: project.models.set_layers("pore", [Layer(draws="chain", of="A")]),
        item="molecular/pore",
    ),
    Row(
        "expose_value",
        {
            "kind": "physics",
            "name": TUBE,
            "path": SALT,
            "on": True,
            "label": "salt",
            "span": [0.1, 2.0],
        },
        lambda project, _: project.models.set_exposed(
            "physics", TUBE, SALT, True, label="salt", span=(0.1, 2.0)
        ),
        item=PHYSICS,
    ),
    Row(
        "save_variant",
        {"parent": "pore", "name": "neutral", "edits": EDITS},
        lambda project, _: project.models.save_variant("pore", "neutral", EDITS),
        item="molecular/neutral",
        case="linked",
    ),
    Row(
        "save_variant",
        {"parent": "pore", "name": "whole", "edits": EDITS, "copy": True},
        lambda project, _: project.models.save_variant("pore", "whole", EDITS, copy=True),
        item="molecular/whole",
        case="copied",
    ),
    Row(
        "send_back_model",
        {"kind": "physics", "name": "warm"},
        lambda project, _: project.models.send_back("physics", "warm"),
        item=PHYSICS,
        before={SALT: 1.0, WARM: None},
        prepare=_warm_fork,
    ),
    Row(
        "take_library_model",
        {"source": "user", "kind": "molecular", "name": TUBE},
        lambda project, _: project.library.take("user", "molecular", TUBE),
        item=f"molecular/{TUBE}-2",
        outside=(
            (f"shelf/models/molecular/{TUBE}.yaml", "read"),
            ("shelf/inputs/atoms.pqr", "read"),
        ),
        prepare=_shelved,
        case="with-its-input",
    ),
    Row(
        "take_library_model",
        {"source": "user", "kind": "physics", "name": "half"},
        lambda project, _: project.library.take("user", "physics", "half"),
        item="physics/half",
        outside=(
            ("shelf/models/physics/half.yaml", "read"),
            (f"shelf/models/physics/{TUBE}.yaml", "read"),
        ),
        prepare=_shelved,
        case="a-fork",
    ),
    Row(
        "take_library_model",
        {"source": "user", "kind": "physics", "name": TUBE, "study": TUBE},
        lambda project, _: project.library.take("user", "physics", TUBE, study=TUBE),
        item=STUDY,
        before={"models.physics": TUBE},
        outside=((f"shelf/models/physics/{TUBE}.yaml", "read"),),
        prepare=_shelved,
        case="for-a-study",
    ),
    Row(
        "take_library_model",
        {"source": "presets", "kind": "physics", "name": "pnp-ns-nacl"},
        lambda project, _: project.library.take("presets", "physics", "pnp-ns-nacl"),
        item="physics/pnp-ns-nacl",
        case="shipped",
    ),
    Row(
        "save_to_library",
        {"kind": "molecular", "name": TUBE},
        lambda project, _: project.library.save("molecular", TUBE),
        item=MOLECULAR,
        outside=(
            (f"shelf/{PROJECT_FILENAME}", "written"),
            (f"shelf/models/molecular/{TUBE}.yaml", "written"),
            ("shelf/inputs/atoms.pqr", "written"),
        ),
        case="first",
    ),
    Row(
        "save_to_library",
        {"kind": "molecular", "name": TUBE},
        lambda project, _: project.library.save("molecular", TUBE),
        item=MOLECULAR,
        outside=(
            (f"shelf/{PROJECT_FILENAME}", "written"),
            (f"shelf/models/molecular/{TUBE}.yaml", "written"),
            ("shelf/inputs/atoms.pqr", "written"),
        ),
        # A lock taken in the empty folder would leave it not empty, and refuse the save.
        prepare=_empty_shelf,
        case="into-an-empty-folder",
    ),
    Row(
        "save_to_library",
        {"kind": "molecular", "name": TUBE, "replace": True},
        lambda project, _: project.library.save("molecular", TUBE, replace=True),
        item=MOLECULAR,
        removed=_replaced_model,
        outside=((f"shelf/models/molecular/{TUBE}.yaml", "replaced"),),
        prepare=_saved_molecular,
        case="replacing",
    ),
    Row(
        "save_to_library",
        {"kind": "physics", "name": TUBE, "as_name": "shared", "replace": True},
        lambda project, _: project.library.save("physics", TUBE, as_name="shared", replace=True),
        item=PHYSICS,
        outside=(
            (f"shelf/{PROJECT_FILENAME}", "replaced"),
            ("shelf/models/physics/shared.yaml", "written"),
        ),
        prepare=_saved_molecular,
        case="a-new-name",
    ),
    Row(
        "take_library_update",
        {"kind": "physics", "name": TUBE},
        lambda project, _: project.library.take_update("physics", TUBE),
        item=PHYSICS,
        before={SALT: 1.0, WARM: None},
        outside=((f"shelf/models/physics/{TUBE}.yaml", "read"),),
        prepare=_changed_physics,
        case="every-row",
    ),
    Row(
        "take_library_update",
        {"kind": "physics", "name": TUBE, "paths": [SALT]},
        lambda project, _: project.library.take_update("physics", TUBE, [SALT]),
        item=PHYSICS,
        before={SALT: 1.0},
        outside=((f"shelf/models/physics/{TUBE}.yaml", "read"),),
        prepare=_changed_physics,
        case="one-row",
    ),
    Row(
        "take_library_update",
        {"kind": "molecular", "name": TUBE},
        lambda project, _: project.library.take_update("molecular", TUBE),
        item=MOLECULAR,
        before={PQR_PATH: "../../inputs/atoms.pqr"},
        outside=(
            (f"shelf/models/molecular/{TUBE}.yaml", "read"),
            ("shelf/inputs/more.pqr", "read"),
        ),
        prepare=_changed_input,
        case="another-input",
    ),
    Row(
        "add_input",
        {"path": "../../outside/more.pqr"},
        lambda project, outside: project.inputs.add(outside / "more.pqr"),
        outside=(("../outside/more.pqr", "read"),),
        case="copying",
    ),
    Row(
        "add_input",
        {"path": "../../outside/more.pqr", "link": True},
        lambda project, outside: project.inputs.add(outside / "more.pqr", link=True),
        outside=(("../outside/more.pqr", "read"),),
        writes=False,
        case="linking",
    ),
    Row(
        "embed_input",
        {"path": "../../outside/case/atoms.pqr"},
        lambda project, outside: project.inputs.embed(outside / "case" / "atoms.pqr"),
        outside=(("../outside/case/atoms.pqr", "read"),),
        prepare=_linked,
    ),
)


@pytest.fixture(scope="module")
def base(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Return the folder of what every row starts from: two projects and a structure file."""
    folder = tmp_path_factory.mktemp("changes")
    with pytest.MonkeyPatch.context() as patch:
        patch.setenv("NANOPNP_LIBRARY", str(folder / "shelf"))
        ring = folder / "ring.pdb"
        ring.write_text(gui_server.pore().cut(gui_server.RESIDUES), encoding="ascii")
        tube = charged(folder / "made")
        project = tube.project
        # A deleted study whose run is kept, which the list of deleted studies has lost.
        project.studies.clone(TUBE, "gone")
        project.session().run(project.studies.case("gone"))
        project.studies.delete("gone")
        document = read_project(project.root)
        document.deleted.remove("gone")
        write_project(project.root, document)
        # A molecular model with residues, which the charged tube's two atoms do not give.
        project.models.new("molecular", "pore")
        held = project.inputs.path_for("molecular", project.inputs.add(ring))
        project.models.set_values(
            "molecular",
            "pore",
            {"structure.source.path": held, "structure.symmetry.point_group": "C12"},
        )
        shutil.copytree(project.root, folder / "tube")
        Project.create(folder / "empty", "project")
    return folder


@pytest.fixture(autouse=True)
def shelf(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("NANOPNP_LIBRARY", str(tmp_path / "shelf"))


def _outside(base: Path, folder: Path) -> Path:
    # The files outside the projects, written for this test: the case names its inputs whole.
    outside = folder / "outside"
    write_charged_tube(outside / "case")
    shutil.copy(base / "ring.pdb", outside / "ring.pdb")
    atoms = (outside / "case" / "atoms.pqr").read_text("utf-8")
    (outside / "more.pqr").write_text(atoms + "END\n", encoding="utf-8")
    return outside


def _started(
    base: Path,
    folder: Path,
    monkeypatch: pytest.MonkeyPatch,
    prepare: Callable[[Project, Path], None] | None,
    name: str = "tube",
) -> Path:
    # One side's folder as the change finds it.
    start = folder / "start"
    shutil.copytree(base / name, start / "project")
    monkeypatch.setenv("NANOPNP_LIBRARY", str(start / "shelf"))
    if prepare is not None:
        prepare(Project.open(start / "project"), start)
    return start


def _library(root: Path) -> dict[str, bytes]:
    # A library's files without its locks; the first save gives each an identity of its own.
    found: dict[str, bytes] = {}
    for path in root.rglob("*"):
        place = path.relative_to(root)
        if path.is_file() and place.parts[0] != STORE_FOLDER:
            lines = path.read_bytes().splitlines()
            if path.name == PROJECT_FILENAME:
                lines = [line for line in lines if not line.startswith(b"identity:")]
            found[place.as_posix()] = b"\n".join(lines)
    return found


def test_ver139_e_no_change_is_left_without_a_row() -> None:
    changing = {name for name, action in ACTIONS.items() if action.kind != "read"}
    assert {row.action for row in ROWS} == changing


@pytest.mark.parametrize(
    "row", ROWS, ids=[f"{row.action}-{row.case}" if row.case else row.action for row in ROWS]
)
def test_ver139_e_an_action_changes_what_the_librarys_calls_change_and_names_what_it_did(
    row: Row, base: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    outside = _outside(base, tmp_path)
    start = _started(base, tmp_path, monkeypatch, row.prepare, row.base)
    one, two = (Path(shutil.copytree(start, tmp_path / side)) for side in ("a", "b"))
    removed = None if row.removed is None else row.removed(one / "shelf")
    started = tree(one / "project")
    # A relative path of an argument is to be read from the project folder, and not from here.
    (tmp_path / "elsewhere").mkdir()
    monkeypatch.chdir(tmp_path / "elsewhere")

    monkeypatch.setenv("NANOPNP_LIBRARY", str(one / "shelf"))
    action = ACTIONS[row.action]
    given = action.arguments.model_validate(dict(row.arguments))
    answer = action.run(Project.open(one / "project"), given)
    monkeypatch.setenv("NANOPNP_LIBRARY", str(two / "shelf"))
    row.direct(Project.open(two / "project"), outside)

    assert tree(one / "project") == tree(two / "project")
    assert _library(one / "shelf") == _library(two / "shelf")
    assert (tree(one / "project") != started) == row.writes
    assert (answer.item, answer.before, answer.removed) == (row.item, row.before, removed)
    expected = [(str((one / path).resolve()), did) for path, did in row.outside]
    assert sorted((entry["path"], entry["did"]) for entry in answer.outside) == sorted(expected)
    assert isinstance(answer.payload, dict)
    assert json.dumps(answer.payload)
    assert answer.payload.get("item") == row.item


def test_ver139_e_the_deleted_studies_are_named_as_they_are_listed_afterwards(
    base: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = _started(base, tmp_path, monkeypatch, None) / "project"
    outcome = perform(root, "relist_deleted_studies", {"gone": ["gone", "never-there"]})
    assert (outcome.status, outcome.payload) == ("done", {"deleted": ["gone"]})


@pytest.mark.parametrize(
    ("action", "arguments", "prepare", "words"),
    [
        ("clone_study", {"study": TUBE, "name": TUBE}, None, "already holds"),
        (
            "derive_model",
            {"kind": "continuum", "parent": TUBE, "name": "salty", "values": {SALT: 0.5}},
            None,
            "belongs to",
        ),
        ("save_to_library", {"kind": "molecular", "name": TUBE}, _saved_molecular, "already holds"),
        ("add_input", {"path": "../../outside/atoms.pqr"}, None, "different file"),
        ("import_case", {"path": "../../outside/none.yaml"}, None, "is not a file"),
    ],
    ids=["studies", "models", "library", "inputs", "a-missing-case"],
)
def test_ver139_e_a_refused_change_leaves_every_file_as_it_was(
    base: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    action: str,
    arguments: dict[str, Any],
    prepare: Callable[[Project, Path], None] | None,
    words: str,
) -> None:
    outside = _outside(base, tmp_path)
    shutil.copy(outside / "more.pqr", outside / "atoms.pqr")
    start = _started(base, tmp_path, monkeypatch, prepare)
    before = tree(start / "project"), _library(start / "shelf")
    outcome = perform(start / "project", action, arguments)
    assert (outcome.status, outcome.payload) == ("refused", None), outcome.message
    assert words in (outcome.message or "")
    assert (tree(start / "project"), _library(start / "shelf")) == before


def test_ver139_e_a_path_from_home_is_not_read_as_a_folder_of_the_project(
    base: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    home = write_charged_tube(tmp_path / "home" / "case").parent.parent
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("USERPROFILE", str(home))
    root = _started(base, tmp_path, monkeypatch, None) / "project"
    project = Project.open(root)
    for name, arguments in (
        ("add_input", {"path": "~/case/atoms.pqr", "link": True}),
        ("import_case", {"path": "~/case/case.yaml", "name": "from-home"}),
    ):
        action = ACTIONS[name]
        answer = action.run(project, action.arguments.model_validate(arguments))
        read = {entry["path"] for entry in answer.outside}
        assert str((home / "case" / "atoms.pqr").resolve()) in read, name
    assert not (root / "~").exists()
