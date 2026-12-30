"""The agent's changes and deletions, each against the library's calls on a copy (VER-139)."""

from __future__ import annotations

import json
import shutil
import threading
from collections.abc import Callable, Iterator, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pytest
import yaml

from nanopnp import Project
from nanopnp.agent.actions import ACTIONS
from nanopnp.agent.record import RECORD, read
from nanopnp.api.case import Case
from nanopnp.api.project import Layer, ResultsFile, Variable, Workspace
from nanopnp.core.plugins import WORKBENCH_PLUGINS
from nanopnp.io.project import (
    PROJECT_FILENAME,
    STORE_FOLDER,
    project_lock,
    read_project,
    write_project,
)
from nanopnp.io.results import (
    Column,
    Cut,
    ErrorColumn,
    FileDefinitions,
    LineGroup,
    MapGroup,
    Probe,
    RunNode,
)
from nanopnp.io.store import ARTEFACTS, CLEANED, META
from nanopnp.validation.charged_tube import write_charged_tube
from tests.gui import gui_server
from tests.tier1.agent.test_agent_actions import asked, tree
from tests.tier1.api.test_api_study_run import _swept
from tests.tier1.api.test_project_preflight import BIAS, TUBE, charged
from tests.tier1.gui.test_plugin_items import KIND, PLUGIN

SALT = "electrolyte.concentration_M"
WARM = "electrolyte.temperature_K"
LADDER = "numerics.continuation"
PQR_PATH = "inputs.pqr.path"
STUDY = f"study/{TUBE}"
PHYSICS = f"physics/{TUBE}"
MOLECULAR = f"molecular/{TUBE}"
EDITS = [{"residue": "GLU 110", "state": "neutral"}]
NOTE = f"{KIND}/first"
X = {"column": "V", "key": "bias_V", "unit": "mV"}
Y = {"column": "I", "key": "current_A", "unit": "pA"}


@dataclass(frozen=True)
class Row:
    """One changing or deleting action beside the library's calls that make the same change.

    Each side of a row is a folder that holds the project in ``project/`` and the user's library
    in ``shelf/``. The files outside both lie in ``../outside``, so that a path from either
    project to one of them is the same text.

    Parameters
    ----------
    arguments
        The action's arguments, or what makes them of the folder of the side that it runs on.
    direct
        Makes the change on the other side's project, given the folder of the files outside.
    outside
        Each path outside the project with what was done to it, the path from the side's folder.
    removed
        Reads, before the action and in its side's folder, what it is to have taken away.
    prepare
        Readies the project before it is copied for the two sides, given its side's folder.
    writes
        Whether the action changes a file of the project.
    exported
        Each file or folder outside both projects that the call writes, from the side's folder.
    again
        Whether the library's call is made on the same project as the action, not on its copy.
    also
        Each other item that the call makes or changes and that its arguments do not name.
    """

    action: str
    arguments: Mapping[str, Any] | Callable[[Path], Mapping[str, Any]]
    direct: Callable[[Project, Path], object]
    item: str | None = None
    before: Mapping[str, object] | None = None
    removed: Callable[[Path], Mapping[str, object]] | None = None
    outside: tuple[tuple[str, str], ...] = ()
    prepare: Callable[[Project, Path], None] | None = None
    base: str = "tube"
    writes: bool = True
    case: str = ""
    exported: tuple[str, ...] = ()
    again: bool = False
    also: tuple[str, ...] = ()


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


def _changed_source(project: Project, start: Path) -> None:
    # A fork taken from the library, which follows a model that the library then changes.
    _shelved(project, start)
    project.library.take("user", "physics", "half")
    shelf = Project.open(start / "shelf")
    shelf.models.set_value("physics", TUBE, WARM, 310.0)
    shelf.models.set_value("physics", "half", SALT, 0.2)


def _full_copy(project: Project, _: Path) -> None:
    project.models.save_variant("pore", "whole", EDITS, copy=True)


def _with_a_ladder(project: Project, _: Path) -> None:
    # A study of a physics model that admits the ladder, which sets no continuation.
    project.models.derive("physics", TUBE, "full", {})
    project.models.choose_physics("full", "pnp-ns")
    project.studies.set_value(TUBE, "models.physics", "full")
    project.studies.set_value(TUBE, LADDER, None)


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


def _replaced_model(side: Path) -> Mapping[str, object]:
    held = (side / "shelf" / "models" / "molecular" / f"{TUBE}.yaml").read_text("utf-8")
    return {"model": yaml.safe_load(held)}


def _plain(results: ResultsFile) -> dict[str, Any]:
    return results.model_dump(mode="json", by_alias=True)


def _dropped(held: ResultsFile) -> ResultsFile:
    # One entry changed under its id, and one of every other branch left out.
    return held.model_copy(
        update={
            "data": [held.data[0].model_copy(update={"label": "First"})],
            "definitions": held.definitions.model_copy(update={"own": {}}),
            "probes": [],
            "cuts": held.cuts[:1],
            "quantities": [],
            "plot_groups": held.plot_groups[:1],
        }
    )


def _added(held: ResultsFile) -> ResultsFile:
    return held.model_copy(update={"cuts": [*held.cuts, Cut(id="added", axis="r", at_nm=1.0)]})


def _written_over(
    change: Callable[[ResultsFile], ResultsFile],
) -> Callable[[Path], Mapping[str, Any]]:
    # As an assistant makes them: the file and its stamp as read_results gives them.
    def arguments(side: Path) -> Mapping[str, Any]:
        outcome = asked(side / "project", "read_results")
        assert outcome.payload is not None, outcome.message
        held = ResultsFile.model_validate(outcome.payload["results"])
        return {"results": _plain(change(held)), "stamp": outcome.payload["stamp"]}

    return arguments


def _write(change: Callable[[ResultsFile], ResultsFile]) -> Callable[[Project, Path], object]:
    return lambda project, _: project.results.write(change(project.results.read()))


def _taken_out(side: Path) -> Mapping[str, object]:
    held = _plain(Project.open(side / "project").results.read())
    return {
        "data": held["data"],
        "probes": held["probes"],
        "cuts": held["cuts"][1:],
        "quantities": held["quantities"],
        "plot_groups": held["plot_groups"][1:],
        "definitions": held["definitions"]["own"],
    }


def _outside_file(name: str) -> Callable[[Project, Path], None]:
    # A file that stands where an export is to write.
    def prepare(_: Project, start: Path) -> None:
        (start.parent / "outside" / name).write_bytes(b"what stood")

    return prepare


def _set_up(project: Project, _: Path) -> None:
    project.window.save_setting("significant_figures", 4)


def _opened(project: Project, _: Path) -> None:
    project.window.open_item(MOLECULAR)


def _noted(project: Project, _: Path) -> None:
    project.plugin_items.new(KIND, "first")
    project.window.open_item(NOTE)


def _with_a_sweep(project: Project, _: Path) -> None:
    _swept(project)


def _copied_twice(project: Project, _: Path) -> None:
    # A model that nothing uses and a fork of it, which alone would keep the other.
    project.models.derive("physics", TUBE, "spare", {SALT: 0.5})
    project.models.fork("physics", "spare", "leaf", {WARM: 310.0})


def _unnamed(project: Project, _: Path) -> None:
    # No run is left to name the solution, whose stages the models' builds do not reach.
    shutil.rmtree(project.root / "runs")


def _deleted(project: Project, _: Path) -> None:
    # Two deleted studies: one whose run is kept, and one with a run and a planned sweep.
    project.studies.clone(TUBE, "away")
    setup = project.root / "sweeps" / "away.sweep.yaml"
    _swept(project)
    (project.root / "sweeps" / f"{TUBE}.sweep.yaml").rename(setup)
    setup.write_text(setup.read_text("utf-8").replace(TUBE, "away"), encoding="utf-8")
    project.studies.plan_sweep("away").write()
    project.session().run(project.studies.case("away"))
    project.studies.delete("away")
    project.studies.relist(["gone"])


def _one_byte_less(side: Path) -> Mapping[str, Any]:
    store = side / "project" / STORE_FOLDER / ARTEFACTS
    held = sum(path.stat().st_size for path in store.rglob("*") if path.is_file())
    return {"cap_bytes": held - 1}


def _gone(
    change: Callable[[Project], object], *folders: str
) -> Callable[[Path], Mapping[str, object]]:
    # What the library's call takes from the disk of a copy, read from its files alone.
    def removed(side: Path) -> Mapping[str, object]:
        copy = shutil.copytree(side / "project", side.parent / "scratch" / "project")
        store = copy / STORE_FOLDER / ARTEFACTS
        entries = {
            meta.parent: sum(file.stat().st_size for file in meta.parent.rglob("*"))
            for meta in store.rglob(META)
        }
        kept = {name: _run_folders(copy, name) for name in folders}
        change(Project.open(copy))
        went = [size for entry, size in entries.items() if not entry.exists()]
        assert went
        return {
            **{name: sorted(kept[name] - _run_folders(copy, name)) for name in folders},
            "stored_results": {"entries": len(went), "bytes": sum(went)},
        }

    return removed


def _first_run(root: Path) -> str:
    node = Project.open(root).results.read().data[0]
    assert isinstance(node, RunNode)
    assert node.run is not None
    return node.run


def _run_folders(root: Path, name: str) -> set[str]:
    found = {"runs": "runs/*/*/run.json", "sweeps": "sweeps/*/plan.json"}[name]
    return {path.parent.relative_to(root).as_posix() for path in root.glob(found)}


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
        "set_value",
        {"item": STUDY, "path": "models.physics", "value": TUBE},
        lambda project, _: project.studies.set_value(TUBE, "models.physics", TUBE),
        item=STUDY,
        # The model given admits no ladder, so the call sets the study's continuation too.
        before={"models.physics": "full", LADDER: None},
        prepare=_with_a_ladder,
        case="that-ends-the-ladder",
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
        also=("continuum/imported", "molecular/imported", "physics/imported"),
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
        also=("continuum/imported", "molecular/imported", "physics/imported"),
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
        also=("physics/warm",),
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
        also=(f"{PHYSICS}-2",),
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
        also=(f"{PHYSICS}-2",),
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
        {"kind": "physics", "name": "half"},
        lambda project, _: project.library.take_update("physics", "half"),
        item="physics/half",
        # The fork holds no temperature itself, and reads its source's.
        before={SALT: 0.5, WARM: None},
        outside=(
            ("shelf/models/physics/half.yaml", "read"),
            (f"shelf/models/physics/{TUBE}.yaml", "read"),
        ),
        prepare=_changed_source,
        case="of-a-fork",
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
    Row(
        "write_results",
        _written_over(_dropped),
        _write(_dropped),
        removed=_taken_out,
        base="solved",
        case="dropping",
    ),
    Row(
        "write_results",
        _written_over(_added),
        _write(_added),
        base="solved",
        case="adding",
    ),
    Row(
        "set_definition",
        {"name": "bowl", "variable": {"expression": "k*r**2", "unit": "nm"}},
        lambda project, _: project.results.set_definition(
            "bowl", Variable(expression="k*r**2", unit="nm")
        ),
        before={"bowl": None},
        base="solved",
        case="new",
    ),
    Row(
        "set_definition",
        {"name": "k", "variable": {"value": 3.0, "unit": "1/nm"}},
        lambda project, _: project.results.set_definition("k", Variable(value=3.0, unit="1/nm")),
        before={"k": {"value": 2.0, "expression": None, "unit": "1/nm"}},
        base="solved",
        case="over-another",
    ),
    Row(
        "set_definition",
        {"name": "k"},
        lambda project, _: project.results.set_definition("k", None),
        before={"k": {"value": 2.0, "expression": None, "unit": "1/nm"}},
        base="solved",
        case="removing",
    ),
    Row(
        "add_dataset",
        {"path": "../../outside/iv.csv", "x": X, "y": Y},
        lambda project, outside: project.results.add_dataset(
            outside / "iv.csv", x=Column(**X), y=Column(**Y)
        ),
        outside=(("../outside/iv.csv", "read"),),
    ),
    Row(
        "add_dataset",
        {
            "path": "../../outside/iv.csv",
            "x": X,
            "y": Y,
            "error": {"column": "dI", "unit": "pA"},
            "id": "measured",
            "label": "Measured",
        },
        lambda project, outside: project.results.add_dataset(
            outside / "iv.csv",
            x=Column(**X),
            y=Column(**Y),
            error=ErrorColumn(column="dI", unit="pA"),
            id="measured",
            label="Measured",
        ),
        outside=(("../outside/iv.csv", "read"),),
        case="with-its-errors",
    ),
    Row(
        "write_default_results",
        {},
        lambda project, _: project.results.defaults(),
        base="solved",
    ),
    Row(
        "export_figure",
        {"group": "line", "path": "../../outside/line.png", "width_mm": 100, "dpi": 150},
        lambda project, outside: project.results.export_figure(
            "line", outside / "line.png", width_mm=100, dpi=150
        ),
        outside=(("../outside/line.png", "written"),),
        exported=("../outside/line.png",),
        base="solved",
        writes=False,
        case="outside",
    ),
    Row(
        "export_figure",
        {"group": "map", "path": "../../outside/map.png", "positive": "red"},
        lambda project, outside: project.results.export_figure(
            "map", outside / "map.png", positive="red"
        ),
        outside=(("../outside/map.png", "replaced"),),
        exported=("../outside/map.png",),
        prepare=_outside_file("map.png"),
        base="solved",
        writes=False,
        case="over-a-file",
    ),
    Row(
        "export_data",
        {"group": "line", "path": "exports/line.csv"},
        lambda project, _: project.results.export_data("line", project.root / "exports/line.csv"),
        base="solved",
        case="into-the-project",
    ),
    Row(
        "export_data",
        {"group": "map", "path": "../../outside/map.npz"},
        lambda project, outside: project.results.export_data("map", outside / "map.npz"),
        outside=(("../outside/map.npz", "replaced"),),
        exported=("../outside/map.npz",),
        prepare=_outside_file("map.npz"),
        base="solved",
        writes=False,
        case="npz",
    ),
    Row(
        "export_data",
        {"group": "map", "path": "../../outside/map.vtu"},
        lambda project, outside: project.results.export_data("map", outside / "map.vtu"),
        outside=(("../outside/map.vtu", "written"), ("../outside/map.json", "written")),
        exported=("../outside/map.vtu", "../outside/map.json"),
        base="solved",
        writes=False,
        case="vtu",
    ),
    Row(
        "write_notebook",
        lambda side: {"name": "chosen", "runs": [_first_run(side / "project")]},
        lambda project, _: project.results.write_notebook("chosen", [_first_run(project.root)]),
        base="solved",
    ),
    Row(
        "export_project",
        {"destination": "../../outside/copy"},
        lambda project, outside: project.export(outside / "copy"),
        outside=(
            ("../outside/copy", "written"),
            ("../outside/case/atoms.pqr", "read"),
            ("../outside/case/profile.yaml", "read"),
        ),
        exported=("../outside/copy",),
        prepare=_linked,
        base="solved",
        writes=False,
        again=True,
        case="with-linked-inputs",
    ),
    Row(
        "export_project",
        {"destination": "../../outside/copy", "store": True},
        lambda project, outside: project.export(outside / "copy", store=True),
        outside=(("../outside/copy", "written"),),
        exported=("../outside/copy",),
        base="solved",
        writes=False,
        again=True,
        case="with-the-store",
    ),
    Row(
        "save_setting",
        {"identifier": "significant_figures", "value": 4},
        lambda project, _: project.window.save_setting("significant_figures", 4),
        case="setting",
    ),
    Row(
        "save_setting",
        {"identifier": "significant_figures", "value": None},
        lambda project, _: project.window.save_setting("significant_figures", None),
        prepare=_set_up,
        case="removing",
    ),
    Row(
        "open_item",
        {"item": MOLECULAR},
        lambda project, _: project.window.open_item(MOLECULAR),
        item=MOLECULAR,
    ),
    Row(
        "close_item",
        {"item": MOLECULAR},
        lambda project, _: project.window.close_item(MOLECULAR),
        item=MOLECULAR,
        prepare=_opened,
    ),
    Row(
        "save_workspace",
        {"workspace": {"suite": "physics"}},
        lambda project, _: project.window.save_workspace(Workspace(suite="physics")),
    ),
    Row(
        "new_plugin_item",
        {"kind": KIND, "name": "first"},
        lambda project, _: project.plugin_items.new(KIND, "first"),
        item=NOTE,
    ),
    Row(
        "clone_plugin_item",
        {"kind": KIND, "name": "first", "new": "second"},
        lambda project, _: project.plugin_items.clone(KIND, "first", "second"),
        item=f"{KIND}/second",
        prepare=_noted,
    ),
    Row(
        "rename_plugin_item",
        {"kind": KIND, "old": "first", "new": "third"},
        lambda project, _: project.plugin_items.rename(KIND, "first", "third"),
        item=f"{KIND}/third",
        prepare=_noted,
    ),
    Row(
        "write_plugin_item",
        {"kind": KIND, "name": "first", "body": {"count": 3, "text": "Bye"}},
        lambda project, _: project.plugin_items.write(KIND, "first", {"count": 3, "text": "Bye"}),
        item=NOTE,
        prepare=_noted,
    ),
    Row(
        "delete_study",
        {"study": STUDY},
        lambda project, _: project.studies.delete(TUBE),
        item=STUDY,
        removed=lambda _: {"files": [f"studies/{TUBE}.yaml", f"sweeps/{TUBE}.sweep.yaml"]},
        prepare=_with_a_sweep,
        base="solved",
    ),
    Row(
        "delete_model",
        {"kind": "physics", "name": "warm"},
        lambda project, _: project.models.delete("physics", "warm"),
        item="physics/warm",
        removed=lambda _: {"files": ["models/physics/warm.yaml"]},
        prepare=_warm_fork,
        case="a-fork",
    ),
    Row(
        "delete_model",
        {"kind": "molecular", "name": "pore"},
        lambda project, _: project.models.delete("molecular", "pore"),
        item="molecular/pore",
        removed=lambda _: {"files": ["models/molecular/pore.yaml"]},
        prepare=_full_copy,
        case="that-a-copy-was-made-of",
        # The copy no longer says what it was made of.
        also=("molecular/whole",),
    ),
    Row(
        "tidy_models",
        {"models": ["physics/spare", "physics/leaf"]},
        lambda project, _: project.models.tidy([("physics", "spare"), ("physics", "leaf")]),
        removed=lambda _: {"files": ["models/physics/spare.yaml", "models/physics/leaf.yaml"]},
        prepare=_copied_twice,
    ),
    Row(
        "delete_plugin_item",
        {"kind": KIND, "name": "first"},
        lambda project, _: project.plugin_items.delete(KIND, "first"),
        item=NOTE,
        removed=lambda side: {
            "files": [
                Project.open(side / "project")
                .path(KIND, "first")
                .relative_to(side / "project")
                .as_posix()
            ]
        },
        prepare=_noted,
    ),
    Row(
        "clean_store",
        {},
        lambda project, _: project.storage.clean(),
        removed=_gone(lambda project: project.storage.clean()),
        prepare=_unnamed,
        base="solved",
        case="what-nothing-names",
    ),
    Row(
        "clean_store",
        _one_byte_less,
        lambda project, outside: project.storage.clean(**_one_byte_less(outside.parent / "start")),
        removed=_gone(lambda project: project.storage.clean(**_one_byte_less(project.root.parent))),
        prepare=_unnamed,
        base="solved",
        case="to-a-size",
    ),
    Row(
        "clean_store",
        {"everything": True},
        lambda project, _: project.storage.clean(everything=True),
        removed=_gone(lambda project: project.storage.clean(everything=True)),
        base="solved",
        case="everything",
    ),
    Row(
        "clear_deleted",
        {},
        lambda project, _: project.storage.clear_deleted(),
        removed=_gone(lambda project: project.storage.clear_deleted(), "runs", "sweeps"),
        prepare=_deleted,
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
        _solve(Project.open(shutil.copytree(project.root, folder / "solved")))
    return folder


def _solve(project: Project) -> None:
    # The one stored run that every row of the results reads, and a results file over it. Its
    # fields are read once here, because the first read writes their file into the run.
    directory = project.session().run(project.studies.case(TUBE)).directory
    run = directory.relative_to(project.root).as_posix()
    project.results.fields(run)
    project.results.write(
        ResultsFile(
            data=[RunNode(id="one", run=run), RunNode(id="spare", label="Spare", run=run)],
            definitions=FileDefinitions(own={"k": Variable(value=2.0, unit="1/nm")}),
            probes=[Probe(id="p1", r_nm=0.0, z_nm=0.0)],
            cuts=[Cut(id="c1", axis="r", at_nm=0.5), Cut(id="c2", axis="r", at_nm=1.0)],
            quantities=["current_A"],
            plot_groups=[
                LineGroup(id="line", data="one", cut="c1", quantities=["potential"]),
                MapGroup(id="map", data="one", quantity="potential"),
            ],
        )
    )


@pytest.fixture(autouse=True)
def plugins() -> Iterator[None]:
    with WORKBENCH_PLUGINS.scoped():
        WORKBENCH_PLUGINS.register(PLUGIN.name, PLUGIN)
        yield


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
    (outside / "iv.csv").write_text("V,I,dI\n100,12,1\n", encoding="utf-8")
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


def _files(root: Path) -> dict[str, str]:
    # Without what differs between the two sides: the record, and the time of the last clean-up.
    apart = {RECORD, f"{STORE_FOLDER}/{CLEANED}"}
    return {path: held for path, held in tree(root).items() if path not in apart}


def _taken(path: Path) -> dict[str, bytes]:
    # What an export wrote, a file or a copy of a project, and then gone for the next one.
    if not path.is_dir():
        held = {"": path.read_bytes()}
        path.unlink()
        return held
    held = {}
    for each in sorted(path.rglob("*")):
        # The record gains the first export's own line before the second.
        if each.is_file() and each.relative_to(path).as_posix() != RECORD:
            lines = each.read_bytes()
            if each.name == PROJECT_FILENAME:
                lines = b"\n".join(
                    line for line in lines.splitlines() if not line.startswith(b"identity:")
                )
            held[each.relative_to(path).as_posix()] = lines
    shutil.rmtree(path)
    return held


def test_ver139_e_no_change_is_left_without_a_row() -> None:
    # One that starts or stops a solve changes no file by itself: test_agent_solving.py reads it.
    changing = {
        name for name, action in ACTIONS.items() if action.kind != "read" and not action.solves
    }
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
    removed = None if row.removed is None else row.removed(one)
    started = _files(one / "project")
    # A relative path of an argument is to be read from the project folder, and not from here.
    (tmp_path / "elsewhere").mkdir()
    monkeypatch.chdir(tmp_path / "elsewhere")

    monkeypatch.setenv("NANOPNP_LIBRARY", str(one / "shelf"))
    arguments = row.arguments(one) if callable(row.arguments) else row.arguments
    outcome = asked(one / "project", row.action, arguments, record=True)
    assert outcome.status == "done", outcome.message
    exported = [_taken((one / path).resolve()) for path in row.exported]
    monkeypatch.setenv("NANOPNP_LIBRARY", str(two / "shelf"))
    row.direct(Project.open((one if row.again else two) / "project"), outside)

    assert [_taken((one / path).resolve()) for path in row.exported] == exported
    assert _files(one / "project") == _files(two / "project")
    assert _library(one / "shelf") == _library(two / "shelf")
    assert (_files(one / "project") != started) == row.writes
    assert isinstance(outcome.payload, dict)
    assert json.dumps(outcome.payload)
    assert outcome.payload.get("item") == row.item
    # The line of the record names what the action did (VER-140).
    [line] = read(one / "project")
    assert (line["action"], line["arguments"]) == (row.action, arguments)
    assert (line.get("item"), line.get("before")) == (row.item, row.before)
    assert line.get("removed") == removed
    assert tuple(line.get("also", ())) == row.also
    expected = [(str((one / path).resolve()), did) for path, did in row.outside]
    found = [(entry["path"], entry["did"]) for entry in line.get("outside", ())]
    assert sorted(found) == sorted(expected)


@pytest.mark.parametrize("name", ["take_library_model", "save_to_library", "take_library_update"])
def test_no_project_is_held_while_an_input_is_copied_from_or_to_the_library(
    name: str, base: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _outside(base, tmp_path)
    prepare = {
        "take_library_model": _shelved,
        "save_to_library": None,
        "take_library_update": _changed_input,
    }[name]
    start = _started(base, tmp_path, monkeypatch, prepare)
    given = {"kind": "molecular", "name": TUBE}
    copied, free = shutil.copyfile, []

    def taken(folder: Path) -> None:
        with project_lock(folder):
            free.append(folder)

    def copying(source: Path, target: Path) -> object:
        # Another thread is held off as another program is.
        for folder in (start / "project", start / "shelf"):
            other = threading.Thread(target=taken, args=(folder,), daemon=True)
            other.start()
            other.join(5)
        return copied(source, target)

    monkeypatch.setattr("nanopnp.api.project.inputs.shutil.copyfile", copying)
    source = {"source": "user"} if name == "take_library_model" else {}
    if name == "take_library_model":
        (start / "project" / "inputs" / "atoms.pqr").unlink()
    outcome = asked(start / "project", name, {**given, **source})
    assert free[:2] == [start / "project", start / "shelf"]
    assert outcome.status == "done", outcome.message


def test_ver139_e_the_deleted_studies_are_named_as_they_are_listed_afterwards(
    base: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = _started(base, tmp_path, monkeypatch, None) / "project"
    outcome = asked(root, "relist_deleted_studies", {"gone": ["gone", "never-there"]})
    assert (outcome.status, outcome.payload) == ("done", {"deleted": ["gone"]})


@pytest.mark.parametrize(
    ("action", "arguments", "prepare", "words", "start_from"),
    [
        ("clone_study", {"study": TUBE, "name": TUBE}, None, "already holds", "tube"),
        (
            "derive_model",
            {"kind": "continuum", "parent": TUBE, "name": "salty", "values": {SALT: 0.5}},
            None,
            "belongs to",
            "tube",
        ),
        (
            "save_to_library",
            {"kind": "molecular", "name": TUBE},
            _saved_molecular,
            "already holds",
            "tube",
        ),
        ("add_input", {"path": "../../outside/atoms.pqr"}, None, "different file", "tube"),
        ("import_case", {"path": "../../outside/none.yaml"}, None, "is not a file", "tube"),
        ("write_results", {"results": {}, "stamp": "0" * 64}, None, "results again", "solved"),
        ("set_definition", {"name": "none"}, None, "They hold k.", "solved"),
        ("open_item", {"item": "study/none"}, None, "holds no study", "tube"),
        ("delete_study", {"study": "none"}, None, "holds no study", "tube"),
        ("delete_model", {"kind": "physics", "name": TUBE}, None, TUBE, "tube"),
        (
            "tidy_models",
            {"models": ["physics/leaf", f"physics/{TUBE}"]},
            _copied_twice,
            "No model was deleted",
            "tube",
        ),
        ("tidy_models", {"models": [STUDY]}, None, "is a study", "tube"),
        ("delete_plugin_item", {"kind": KIND, "name": "none"}, None, "holds no", "tube"),
        ("clean_store", {"everything": True, "cap_bytes": 1}, None, "one of the two", "solved"),
        (
            "write_plugin_item",
            {"kind": KIND, "name": "first", "body": {"count": "many"}},
            _noted,
            "is refused",
            "tube",
        ),
        (
            "export_data",
            {"group": "line", "path": "../../outside/line.txt"},
            None,
            "is saved as",
            "solved",
        ),
        ("export_project", {"destination": "../../outside"}, None, "is not empty", "solved"),
    ],
    ids=[
        "studies",
        "models",
        "library",
        "inputs",
        "a-missing-case",
        "results",
        "a-definition-they-lack",
        "window",
        "a-study-it-lacks",
        "a-used-model",
        "a-used-model-among-others",
        "a-study-among-models",
        "a-plugins-item-it-lacks",
        "a-clean-up-of-two-kinds",
        "a-plugins-item",
        "a-plot-groups-export",
        "a-projects-export",
    ],
)
def test_ver139_e_a_refused_change_leaves_every_file_as_it_was(
    base: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    action: str,
    arguments: dict[str, Any],
    prepare: Callable[[Project, Path], None] | None,
    words: str,
    start_from: str,
) -> None:
    outside = _outside(base, tmp_path)
    shutil.copy(outside / "more.pqr", outside / "atoms.pqr")
    start = _started(base, tmp_path, monkeypatch, prepare, start_from)
    before = tree(start / "project"), _library(start / "shelf"), tree(outside)
    outcome = asked(start / "project", action, arguments)
    assert (outcome.status, outcome.payload) == ("refused", None), outcome.message
    assert words in (outcome.message or "")
    assert (tree(start / "project"), _library(start / "shelf"), tree(outside)) == before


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


def test_ver139_e_write_results_does_not_write_over_what_was_saved_since_the_file_was_read(
    base: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = _started(base, tmp_path, monkeypatch, None, "solved") / "project"
    read = asked(root, "read_results").payload
    assert read is not None
    second = Project.open(root)
    held = second.results.read()
    added = MapGroup(id="since", data="one", quantity="potential")
    second.results.write(held.model_copy(update={"plot_groups": [*held.plot_groups, added]}))
    stale = asked(root, "write_results", {"results": read["results"], "stamp": read["stamp"]})
    assert stale.status == "refused", stale.message
    assert "Read the results again" in (stale.message or "")
    assert added in Project.open(root).results.read().plot_groups

    # The stamp that a write answers with is the one that the next read gives, and serves a write.
    fresh = asked(root, "read_results").payload
    assert fresh is not None
    given = {"results": fresh["results"], "stamp": fresh["stamp"]}
    done = asked(root, "write_results", given)
    assert done.payload is not None, done.message
    again = asked(root, "read_results").payload
    assert again is not None
    assert done.payload["stamp"] == again["stamp"]


def test_ver139_e_an_export_lands_below_the_project_or_at_home_and_not_in_the_working_folder(
    base: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = _started(base, tmp_path, monkeypatch, None, "solved") / "project"
    home, elsewhere = tmp_path / "home", tmp_path / "elsewhere"
    home.mkdir()
    elsewhere.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("USERPROFILE", str(home))
    monkeypatch.chdir(elsewhere)
    project = Project.open(root)
    action = ACTIONS["export_data"]
    for path, made in (("out/line.csv", root / "out"), ("~/line.csv", home)):
        given = action.arguments.model_validate({"group": "line", "path": path})
        answer = action.run(project, given)
        assert (made / "line.csv").is_file(), path
        shown = "out/line.csv" if made != home else (home / "line.csv").resolve().as_posix()
        assert answer.payload == {"files": [{"path": shown, "did": "written"}]}, path
        outside = () if made != home else ({"path": str(Path(shown).resolve()), "did": "written"},)
        assert answer.outside == outside, path
    assert not list(elsewhere.iterdir())
    assert not (root / "~").exists()


def test_ver139_e_a_vtu_export_names_the_file_beside_it_and_a_second_one_that_it_wrote_over(
    base: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    outside = _outside(base, tmp_path).resolve()
    root = _started(base, tmp_path, monkeypatch, None, "solved") / "project"
    action = ACTIONS["export_data"]
    given = action.arguments.model_validate({"group": "map", "path": str(outside / "map.vtu")})
    for did in ("written", "replaced"):
        answer = action.run(Project.open(root), given)
        files = [outside / "map.vtu", outside / "map.json"]
        assert answer.outside == tuple({"path": str(each), "did": did} for each in files)
        assert answer.payload == {
            "files": [{"path": each.as_posix(), "did": did} for each in files]
        }
        assert all(each.is_file() for each in files)
