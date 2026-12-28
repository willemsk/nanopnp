"""A project is a folder: a case imported into it computes what it did, and it exports whole."""

from __future__ import annotations

import errno
import filecmp
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import TYPE_CHECKING
from urllib.parse import quote

import pytest
import yaml

from nanopnp.api.case import Case
from nanopnp.api.project import Project, ProjectError
from nanopnp.api.project import runs as project_runs
from nanopnp.api.session import Session
from nanopnp.core.threads import PINNING_VARIABLES
from nanopnp.io.artefact import CASE_SCHEMA, SWEEP_SCHEMA, CaseArtefact
from nanopnp.io.case import CaseValidationError
from nanopnp.io.models import PHYSICS_SCHEMA
from nanopnp.io.project import (
    PROJECT_FILENAME,
    PROJECT_SCHEMA,
    STORE_FOLDER,
    SWEEPS_FOLDER,
    DockSplit,
    DockTabs,
    FrameSizes,
    Layer,
    Workspace,
    read_project,
    write_project,
)
from nanopnp.io.results import RESULTS_FILENAME, ResultsFile, RunNode
from nanopnp.io.runs import read_record
from nanopnp.io.store import Store
from nanopnp.io.variables import Variable
from nanopnp.physics.registry import declaration
from nanopnp.pipeline.case import resolve
from nanopnp.pipeline.run import keyed_walk, read_run, selected_stages
from nanopnp.sweep.collect import read_members
from nanopnp.sweep.document import load_sweep
from nanopnp.validation.charged_tube import write_charged_tube
from tests import REPOSITORY
from tests.tier1.api.test_models import split_case

if TYPE_CHECKING:
    from conftest import Prepared2WCD, Seed2WCD

EXAMPLES = REPOSITORY / "examples"
QUICKSTART = EXAMPLES / "01-quickstart" / "quickstart.case.yaml"


def _keys(project: Project, case: Case, upto: str) -> dict[str, tuple[str, bool]]:
    result = project.session().run(case, upto=upto)
    return {record.name: (record.hash, record.cached) for record in result.stages}


def _same_keys_from_the_store(project: Project, original: Case, study: str, upto: str) -> None:
    before = _keys(project, original, upto)
    after = _keys(project, project.studies.case(study), upto)
    assert before.keys() == after.keys()
    for name, (digest, _) in before.items():
        if name == "case":
            continue
        assert after[name] == (digest, True), name


def test_fr32_a_case_imported_into_a_project_keys_as_it_did(tmp_path: Path) -> None:
    project = Project.create(tmp_path / "project")
    tube = Case.load(write_charged_tube(tmp_path / "tube"))
    study = project.import_case(tube)
    assert study == "charged-tube"
    assert project.items("study") == ("charged-tube",)
    assert project.items("molecular") == project.items("continuum") == ("charged-tube",)
    assert project.items("physics") == ("charged-tube",)
    assert sorted(path.name for path in (project.root / "inputs").iterdir()) == [
        "atoms.pqr",
        "profile.yaml",
    ]
    _same_keys_from_the_store(project, tube, study, "charge")

    quick = Case.load(QUICKSTART)
    quick_study = project.import_case(quick)
    _same_keys_from_the_store(project, quick, quick_study, "mesh")

    # Linked inputs are not copied; an item names the original.
    linked = Project.create(tmp_path / "linked")
    linked.import_case(tube, link=True)
    assert list((linked.root / "inputs").iterdir()) == []
    originals = {tmp_path / "tube" / "atoms.pqr", tmp_path / "tube" / "profile.yaml"}
    assert set(linked.inputs.linked()) == {path.resolve() for path in originals}
    _keys(linked, tube, "charge")
    embedded = linked.inputs.embed(tmp_path / "tube" / "atoms.pqr")
    assert embedded == linked.root / "inputs" / "atoms.pqr"
    assert set(linked.inputs.linked()) == {(tmp_path / "tube" / "profile.yaml").resolve()}
    _same_keys_from_the_store(linked, tube, "charged-tube", "charge")


def test_fr32_a_v06_project_file_reads_and_is_written_as_v09_with_its_workspace(
    tmp_path: Path,
) -> None:
    project = Project.create(tmp_path / "project")
    project.import_case(Case.load(write_charged_tube(tmp_path / "tube")))
    path = project.root / PROJECT_FILENAME
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    raw.pop("workspace")
    raw["schema"] = "nanopnp/project/v0.6"
    # Today's workbench's sizes, which an earlier release wrote and this one drops.
    raw["layout"] = {"study": {"rail_px": 240, "bottom_folded": True}}
    path.write_text(yaml.safe_dump(raw, sort_keys=False), encoding="utf-8")

    upgraded = read_project(project.root)
    assert upgraded.schema_ == PROJECT_SCHEMA == "nanopnp/project/v0.9"
    assert upgraded.workspace == Workspace()
    assert upgraded.library.studies == ["charged-tube"]
    dock = DockSplit(
        split="horizontal",
        children=[DockTabs(tabs=["a:map", "b:plot?run=1"], current=1), DockTabs(tabs=["c:x"])],
        sizes=[0.6, 0.4],
    )
    upgraded.workspace = Workspace(
        frame=FrameSizes(rail_px=300, bottom_tab="analysis:cut-values"),
        suite="study",
        dock={"study": dock, "molecular": DockTabs(tabs=["c:x"])},
    )
    write_project(project.root, upgraded)

    written = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert written["schema"] == "nanopnp/project/v0.9"
    assert "layout" not in written
    assert written["workspace"]["dock"]["study"]["children"][0] == {
        "tabs": ["a:map", "b:plot?run=1"],
        "current": 1,
    }
    assert Project.open(project.root).window.workspace == upgraded.workspace


def test_fr32_a_study_naming_model_files_imports_them_and_a_second_import_reuses_them(
    tmp_path: Path,
) -> None:
    (tmp_path / "models").mkdir()
    study_file = split_case(QUICKSTART, tmp_path / "models")
    files = (tmp_path / "models").glob("*.yaml")
    written = {path.stem for path in files if "case" not in path.stem}
    assert written
    project = Project.create(tmp_path / "project")
    first = project.import_case(Case.load(study_file), name="first")
    kinds = ("molecular", "continuum", "physics")
    held = {kind: project.items(kind) for kind in kinds}
    assert {kind for kind in held if held[kind]} == written == {"continuum", "physics"}
    assert all(held[kind] == (f"my-{kind}",) for kind in written)
    project.import_case(Case.load(study_file), name="second")
    assert {kind: project.items(kind) for kind in kinds} == held
    assert project.studies.case(first) == project.studies.case("second").with_(name=first)
    assert project.problems() == ()


def test_fr32_an_exported_project_reads_back(tmp_path: Path) -> None:
    project = Project.create(tmp_path / "project")
    assert not (project.root / "comparisons").exists()
    tube = Case.load(write_charged_tube(tmp_path / "tube"))
    project.import_case(tube, link=True)
    project.inputs.embed(tmp_path / "tube" / "profile.yaml")
    run = project.session().run(tube, upto="charge")
    assert run.directory.parent == project.root / "runs" / "charged-tube"
    # A walk that stops before the report lists no files; name one so that the copy has to carry it.
    result = project.root / "store" / "report.txt"
    result.write_text("a result\n", encoding="utf-8")
    record = json.loads((run.directory / "run.json").read_text(encoding="utf-8"))
    record["files"] = [str(result)]
    (run.directory / "run.json").write_text(json.dumps(record), encoding="utf-8")

    project.results.write(ResultsFile(data=[RunNode(id="shown", study="charged-tube")]))
    # A notebook the workbench wrote goes with the project, byte for byte.
    (project.root / "notebooks").mkdir()
    (project.root / "notebooks" / "shown.py").write_text("import marimo\n", encoding="utf-8")
    copy = project.export(tmp_path / "copy")
    assert not (copy / "store").exists()
    reopened = Project.open(copy)
    assert reopened.problems() == ()
    for kind in ("molecular", "continuum", "physics", "study", "comparison"):
        assert reopened.items(kind) == project.items(kind)
    # The copy is a project of its own, which a server tells from one it held in that folder.
    own, copied = (read_project(root) for root in (project.root, copy))
    assert own.identity and copied.identity and own.identity != copied.identity
    assert copied.model_copy(update={"identity": own.identity}) == own
    assert (copy / RESULTS_FILENAME).read_bytes() == (project.root / RESULTS_FILENAME).read_bytes()

    [original_run] = project.runs.of("charged-tube")
    [copied_run] = reopened.runs.of("charged-tube")
    assert read_run(copied_run).manifest.hash == read_run(original_run).manifest.hash
    assert (copied_run / "results" / "report.txt").read_text(encoding="utf-8") == "a result\n"

    rewritten = {"models/molecular/charged-tube.yaml"}
    for source in sorted(project.root.rglob("*")):
        relative = source.relative_to(project.root)
        if not source.is_file() or relative.parts[0] in {"store", "runs"}:
            continue
        assert (copy / relative).is_file(), relative
        if relative.as_posix() not in rewritten and relative.name != PROJECT_FILENAME:
            assert filecmp.cmp(source, copy / relative, shallow=False), relative
    moved = yaml.safe_load((copy / "models/molecular/charged-tube.yaml").read_text())
    assert moved["inputs"]["pqr"]["path"] == "../../inputs/atoms.pqr"
    pqr = (tmp_path / "tube" / "atoms.pqr").read_bytes()
    assert (copy / "inputs" / "atoms.pqr").read_bytes() == pqr

    whole = project.export(tmp_path / "whole", store=True)
    again = _keys(Project.open(whole), Project.open(whole).studies.case("charged-tube"), "charge")
    assert all(cached for name, (_, cached) in again.items() if name != "case")


def test_ver133_an_earlier_list_of_terms_gains_migration_where_its_file_is_edited(
    tmp_path: Path,
) -> None:
    # Moved to today's identifier with its list unchanged, the file would be refused.
    project = Project.create(tmp_path / "project")
    project.import_case(Case.load(write_charged_tube(tmp_path / "tube")))
    listed = [term.name for term in declaration("pnp-ns").terms if term.name != "Advection"]
    before = [name for name in listed if name != "Migration"]
    model = project.path("physics", "charged-tube")
    study = project.path("study", "charged-tube")

    def earlier(path: Path, schema: str) -> None:
        body = yaml.safe_load(path.read_text(encoding="utf-8"))
        body.setdefault("physics", {})["terms"] = before
        body["schema"] = schema
        path.write_text(yaml.safe_dump(body, sort_keys=False), encoding="utf-8")

    project.studies.set_value("charged-tube", "numerics.continuation", "none")
    earlier(model, "nanopnp/physics-model/v0.8")
    earlier(study, "nanopnp/case/v0.8")
    project.models.set_value("physics", "charged-tube", "boundary_conditions.bias_V", 0.04)
    project.studies.set_value("charged-tube", "numerics.nonlinear.max_iter", 120)
    for path, schema in ((model, PHYSICS_SCHEMA), (study, CASE_SCHEMA)):
        written = yaml.safe_load(path.read_text(encoding="utf-8"))
        assert (written["schema"], written["physics"]["terms"]) == (schema, listed)
    resolve(Case.load(study))


def _earlier(path: Path, schema: str) -> None:
    # Written as an earlier version wrote it: its list of terms names no Migration.
    body = yaml.safe_load(path.read_text(encoding="utf-8"))
    listed = [term.name for term in declaration("pnp-ns").terms]
    body.setdefault("physics", {})["terms"] = [
        name for name in listed if name not in ("Advection", "Migration")
    ]
    body["schema"] = schema
    path.write_text(yaml.safe_dump(body, sort_keys=False), encoding="utf-8")


def _listed(project: Project, name: str) -> tuple[str, bool]:
    # The identifier of a physics model's file and whether its own list of terms names Migration.
    body = yaml.safe_load(project.path("physics", name).read_text(encoding="utf-8"))
    return body["schema"], "Migration" in body["physics"]["terms"]


def test_ver133_an_earlier_list_of_terms_gains_migration_where_it_is_imported_forked_or_sent_back(
    tmp_path: Path,
) -> None:
    # Copied as written into a file under today's identifier, the list would refuse every study.
    source = write_charged_tube(tmp_path / "tube")
    body = yaml.safe_load(source.read_text(encoding="utf-8"))
    body.setdefault("numerics", {})["continuation"] = "none"
    source.write_text(yaml.safe_dump(body, sort_keys=False), encoding="utf-8")
    _earlier(source, "nanopnp/case/v0.8")
    project = Project.create(tmp_path / "project")
    tube = project.import_case(Case.load(source))
    assert _listed(project, tube) == (PHYSICS_SCHEMA, True)

    models, study = project.models, project.studies
    models.fork("physics", tube, "first", {"boundary_conditions.bias_V": 0.04})
    _earlier(project.path("physics", "first"), "nanopnp/physics-model/v0.8")
    models.fork("physics", "first", "second")
    assert _listed(project, "second") == (PHYSICS_SCHEMA, True)

    # Read as written, the fork's list would differ from its source's.
    sent = {path: (was, now) for path, was, now in models.send_back("physics", "first").values}
    was, now = sent["physics.terms"]
    assert was == now and sent["boundary_conditions.bias_V"][1] == 0.04
    assert _listed(project, tube) == (PHYSICS_SCHEMA, True)
    for name in (tube, "first", "second"):
        study.set_value(tube, "models.physics", name)
        resolve(study.case(tube))

    # What an edit replaced is what an undo sets again, under today's identifier.
    _earlier(project.path("physics", tube), "nanopnp/physics-model/v0.8")
    replaced = models.choose_physics(tube, "epnp-ns")
    models.set_values("physics", tube, replaced)
    assert _listed(project, tube) == (PHYSICS_SCHEMA, True)


def test_fr32_a_run_an_earlier_version_recorded_is_absent_to_the_list_the_clean_up_and_export(
    tmp_path: Path,
) -> None:
    # An old record read in part would list a run that cannot open, or keep what nothing reads.
    project = Project.create(tmp_path / "project")
    study = project.import_case(Case.load(write_charged_tube(tmp_path / "tube")))
    run = project.session().run(project.studies.case(study), upto="mesh")
    store = Store(project.root / STORE_FOLDER)
    only = Session(store, write=False).run(Case.load(QUICKSTART), upto="case").artefacts["case"]
    path = run.directory / "run.json"
    record = json.loads(path.read_text(encoding="utf-8"))
    record["artefacts"]["report"] = {"schema": only.schema, "hash": only.hash}
    path.write_text(json.dumps(record), encoding="utf-8")
    assert project.runs.of(study) == (run.directory,)
    project.storage.clean()
    assert store.get(only.schema, only.hash, mark=False) is not None

    record["schema"] = "nanopnp/run/v0.5"
    path.write_text(json.dumps(record), encoding="utf-8")
    assert project.runs.of(study) == ()
    project.storage.clean()
    assert store.get(only.schema, only.hash, mark=False) is None
    copy = project.export(tmp_path / "copy")
    assert not (copy / run.directory.relative_to(project.root)).exists()
    assert Project.open(copy).problems() == ()

    again = project.session().run(project.studies.case(study), upto="mesh")
    assert again.directory == run.directory
    assert project.runs.of(study) == (run.directory,)


def test_fr32_an_export_keeps_every_result_and_points_its_records_at_the_copy(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A copy that loses a result, points back at its original, or is left half-written misleads.
    project = Project.create(tmp_path / "project")
    tube = Case.load(write_charged_tube(tmp_path / "tube"))
    project.import_case(tube)
    (project.root / "inputs" / "sub").mkdir()
    (project.root / "inputs" / "atoms.pqr").rename(project.root / "inputs/sub/atoms.pqr")
    model = project.path("molecular", "charged-tube")
    model.write_text(model.read_text("utf-8").replace("inputs/atoms.pqr", "inputs/sub/atoms.pqr"))
    run = project.session().run(project.studies.case("charged-tube"), upto="charge")
    record = json.loads((run.directory / "run.json").read_text(encoding="utf-8"))
    report = {"schema": "nanopnp/report/v1", "hash": "ab" * 32}
    stored = Store(project.root / STORE_FOLDER).location(report["schema"], report["hash"])
    for folder in ("a", "b"):
        (stored / folder).mkdir(parents=True)
        (stored / folder / "out.txt").write_text(folder, encoding="utf-8")
    record["artefacts"]["report"] = report
    record["files"] = [str(stored / "a" / "out.txt"), str(stored / "b" / "out.txt")]
    (run.directory / "run.json").write_text(json.dumps(record), encoding="utf-8")

    copy = project.export(tmp_path / "copy")
    copied_run = copy / run.directory.relative_to(project.root)
    results = copied_run / "results"
    assert [(results / f / "out.txt").read_text("utf-8") for f in "ab"] == ["a", "b"]
    copied = json.loads((copied_run / "run.json").read_text(encoding="utf-8"))
    assert (copied["directory"], copied["store"]) == (str(copied_run), None)
    assert copied["files"] == [str(results / "a" / "out.txt"), str(results / "b" / "out.txt")]
    assert (copy / "inputs/sub/atoms.pqr").is_file() and not (copy / "inputs/atoms.pqr").exists()
    assert Project.open(copy).problems() == ()
    whole = project.export(tmp_path / "whole", store=True)
    assert json.loads((whole / copied_run.relative_to(copy) / "run.json").read_text())[
        "store"
    ] == str(whole / STORE_FOLDER)

    # An input no item names, at the path a linked input takes, is refused before any write.
    linked = Project.create(tmp_path / "linked")
    linked.import_case(tube, link=True)
    (linked.root / "inputs" / "profile.yaml").write_text("another file\n", encoding="utf-8")
    with pytest.raises(ProjectError, match=r"profile\.yaml and .*profile\.yaml both go to"):
        linked.export(tmp_path / "refused")
    assert not (tmp_path / "refused").exists()

    # A failure part-way leaves no destination and no partial copy.
    (project.root / "sweeps").mkdir()

    def broken(*_: object, **__: object) -> None:
        raise OSError("disk full")

    monkeypatch.setattr("nanopnp.api.project.transfer.shutil.copytree", broken)
    with pytest.raises(OSError, match="disk full"):
        project.export(tmp_path / "failed")
    assert sorted(p.name for p in tmp_path.iterdir()) == [
        "copy",
        "linked",
        "project",
        "tube",
        "whole",
    ]


CONTINUUM = """\
schema: nanopnp/continuum-model/v0.6
name: tube
geometry:
  pore: {shape: cylinder, radius_nm: 2}
  membrane: {thickness_nm: 2.8}
  reservoir: {radius_nm: 250.0}
numerics: {mesh: {size_scale: 2}}
"""

PHYSICS = """\
schema: nanopnp/physics-model/v0.10
name: tube
electrolyte:
  species: [{name: Na+, z: 1}, {name: Cl-, z: -1}]
  concentration_M: 0.1
  parameters: willems2020_nacl
  corrections:
    diffusivity: {model: willems2020_nacl}
    mobility: {model: willems2020_nacl}
    viscosity: {model: willems2020_nacl}
    permittivity: {model: willems2020_nacl}
    density: {model: willems2020_nacl}
    steric: {model: borukhov}
boundary_conditions: {bias_V: 0.05, ground: cis}
physics: {model: epnp-ns, flow: false, inertia: true, solid_permittivities: {membrane: 3.2}}
"""

STUDY = """\
schema: nanopnp/case/v0.10
name: tube-study
models: {continuum: ../models/continuum/tube.yaml, physics: ../models/physics/tube.yaml}
boundary_conditions: {bias_V: 0.3}
numerics: {continuation: none}
"""


def test_fr34_the_changed_list_holds_every_value_away_from_its_default_and_every_override(
    tmp_path: Path,
) -> None:
    project = Project.create(tmp_path / "project")
    (project.root / "models/continuum/tube.yaml").write_text(CONTINUUM, encoding="utf-8")
    (project.root / "models/physics/tube.yaml").write_text(PHYSICS, encoding="utf-8")
    (project.root / "studies/tube-study.yaml").write_text(STUDY, encoding="utf-8")
    project = Project.open(project.root)
    assert project.problems() == ()

    found = {change.path: change for change in project.changes("study", "tube-study")}
    # The permittivity and the single rung make the study one that resolves.
    assert set(found) == {
        "physics.flow",
        "physics.solid_permittivities",
        "numerics.mesh.size_scale",
        "numerics.continuation",
        "boundary_conditions.bias_V",
    }
    flow = found["physics.flow"]
    assert (flow.kind, flow.owner, flow.value, flow.default) == ("value", "physics", False, True)
    scale = found["numerics.mesh.size_scale"]
    assert (scale.kind, scale.value, scale.default) == ("value", 2.0, 1.0)
    bias = found["boundary_conditions.bias_V"]
    assert (bias.kind, bias.value, bias.model, bias.default) == ("override", 0.3, 0.05, None)
    assert {change.path for change in project.changes("continuum", "tube")} == {
        "numerics.mesh.size_scale",
    }
    assert {change.path for change in project.changes("physics", "tube")} == {
        "physics.flow",
        "physics.solid_permittivities",
    }

    remaining = set(found)
    for path in sorted(found):
        project.reset("study", "tube-study", path)
        remaining.discard(path)
        assert {c.path for c in project.changes("study", "tube-study")} == remaining
    assert project.studies.case("tube-study")["bias_V"] == 0.05


def test_fr32_a_case_with_an_expression_at_a_models_value_imports_as_the_same_case(
    tmp_path: Path,
) -> None:
    raw = yaml.safe_load(QUICKSTART.read_text(encoding="utf-8"))
    raw["variables"] = {"v": {"value": 50, "unit": "mV"}, "zz": {"value": 1}}
    raw["boundary_conditions"]["bias_V"] = "v"
    raw["electrolyte"]["species"][0]["z"] = "zz"
    path = tmp_path / "case.yaml"
    path.write_text(yaml.safe_dump(raw, sort_keys=False), encoding="utf-8")
    case = Case.load(path)
    project = Project.create(tmp_path / "project")
    study = project.import_case(case)
    physics = yaml.safe_load(project.path("physics", study).read_text(encoding="utf-8"))
    assert physics["boundary_conditions"]["bias_V"] == 0.05, "the model holds the number"
    assert physics["electrolyte"]["species"][0]["z"] == 1
    written = yaml.safe_load(project.path("study", study).read_text(encoding="utf-8"))
    assert written["boundary_conditions"]["bias_V"] == "v", "the study keeps the expression"
    assert written["electrolyte"]["species"][0]["z"] == "zz"
    imported = project.studies.case(study)
    assert CaseArtefact(imported).hash == CaseArtefact(case).hash
    edited = imported.with_({"variables.v": {"value": 80, "unit": "mV"}})
    assert edited.boundary_conditions.bias_V == 0.08, "a variable edit still reaches the field"
    assert project.problems() == ()


MOLECULAR = """schema: nanopnp/molecular-model/v0.6
name: pore
structure:
  source: {path: pore.pdb}
  symmetry: {point_group: C12}
charge: {ph: 7.5}
"""


def test_fr38_a_linked_variant_follows_its_parent_and_a_copy_does_not(tmp_path: Path) -> None:
    project = Project.create(tmp_path / "project")
    (project.root / "models" / "molecular" / "pore.yaml").write_text(MOLECULAR, encoding="utf-8")
    project = Project.open(project.root)
    edits = [{"residue": "ASP 21", "state": "neutral"}]
    project.models.save_variant("pore", "pore-d21n", edits)
    project.models.save_variant("pore", "pore-copy", edits, copy=True)

    def resolved(name: str) -> dict[str, object]:
        dumped = project.models.build_case("molecular", name).model_dump(by_alias=True, mode="json")
        return {"structure": dumped["structure"], "charge": dumped["charge"]}

    parent, linked = resolved("pore"), resolved("pore-d21n")
    assert linked["charge"]["edits"] != parent["charge"]["edits"] == []
    linked["charge"]["edits"] = []
    assert linked == parent, "a variant resolves to its parent plus its edits"
    assert yaml.safe_load(project.path("molecular", "pore-d21n").read_text("utf-8")) == {
        "schema": "nanopnp/molecular-model/v0.6",
        "name": "pore-d21n",
        "variant_of": {"model": "pore.yaml", "linked": True},
        "charge": {"edits": edits},
    }

    project.models.set_value("molecular", "pore", "charge.ph", 4.5)
    assert resolved("pore")["charge"]["ph"] == 4.5, "a set value reads back"
    assert resolved("pore-d21n")["charge"]["ph"] == 4.5, "the parent's pH reaches a linked variant"
    assert resolved("pore-copy")["charge"]["ph"] == 7.5, "and never a full copy"

    assert [(c.path, c.value, c.default) for c in project.changes("molecular", "pore-d21n")] == [
        ("charge.edits", edits, None)
    ]
    assert [(c.path, c.default) for c in project.changes("molecular", "pore-copy")] == [
        ("charge.edits", None),
        ("charge.ph", 4.5),
    ]

    before = project.path("molecular", "pore").read_bytes()
    for path, value in (("charge.ph", "acid"), ("charge.ph", 99.0)):
        with pytest.raises(CaseValidationError):
            project.models.set_value("molecular", "pore", path, value)
    with pytest.raises(ProjectError, match="electrolyte"):
        project.models.set_value("molecular", "pore", "electrolyte.concentration_M", 1.0)
    assert project.path("molecular", "pore").read_bytes() == before, "a refusal writes nothing"
    project.models.set_value("molecular", "pore-d21n", "charge.ph", 3.0)
    assert resolved("pore-d21n")["charge"]["ph"] == 3.0, "a variant holds any value of its kind"
    assert project.path("molecular", "pore").read_bytes() == before
    project.models.set_value("molecular", "pore", "charge.edits", edits)
    assert resolved("pore")["charge"]["edits"], "a variant's parent may hold edits"
    assert sorted(p.name for p in project.path("molecular", "pore").parent.iterdir()) == [
        "pore-copy.yaml",
        "pore-d21n.yaml",
        "pore.yaml",
    ]


def _view(kind: str, item: str) -> str:
    # A view's id as the page's `viewId` writes it: its subject's keys sorted and encoded.
    return f"{kind}?item={quote(item, safe='')}&title={quote('Mesh, x', safe='')}"


def _named_project(tmp_path: Path) -> Project:
    # The charged tube imported, `pore` with a linked and a copied variant, a pairing, the open
    # items, a saved dock whose areas show each kind of model, and the study's sweep naming a
    # continuum model by `values` and molecular models by `assignments`.
    project = Project.create(tmp_path / "project")
    project.import_case(Case.load(write_charged_tube(tmp_path / "tube")))
    (project.root / "models" / "molecular" / "pore.yaml").write_text(MOLECULAR, encoding="utf-8")
    project = Project.open(project.root)
    edits = [{"residue": "ASP 21", "state": "neutral"}]
    project.models.save_variant("pore", "pore-d21n", edits)
    project.models.save_variant("pore", "pore-copy", edits, copy=True)
    project.models.set_built_with("charged-tube", "charged-tube")
    for item in ("continuum/charged-tube", "molecular/charged-tube", "molecular/pore"):
        project.window.open_item(item)
    shown = DockTabs(
        tabs=[_view("structure", "molecular/charged-tube"), _view("mesh", "continuum/x")],
        current=0,
    )
    alone = DockTabs(tabs=[_view("structure", "molecular/charged-tube")])
    split = DockSplit(split="horizontal", children=[shown, alone], sizes=[0.5, 0.5])
    pore = DockTabs(tabs=[_view("structure", "molecular/pore")])
    project.window.save_workspace(Workspace(dock={"molecular": split, "meso": pore}))
    sweep = {
        "schema": SWEEP_SCHEMA,
        "name": "charged-tube",
        "base": "../studies/charged-tube.yaml",
        "axes": [
            {
                "name": "mesh",
                "path": "models.continuum",
                "values": ["../models/continuum/charged-tube.yaml"],
            },
            {
                "name": "atoms",
                "assignments": [
                    {"models.molecular": "../models/molecular/charged-tube.yaml"},
                    {"models.molecular": "../models/molecular/pore-copy.yaml"},
                ],
            },
        ],
    }
    (project.root / SWEEPS_FOLDER).mkdir()
    _sweep(project).write_text(yaml.safe_dump(sweep, sort_keys=False), encoding="utf-8")
    return project


def _sweep(project: Project) -> Path:
    return project.root / SWEEPS_FOLDER / "charged-tube.sweep.yaml"


def _names(project: Project) -> str:
    # Every file that may name a model, as text.
    files = [project.root / PROJECT_FILENAME, *(project.root / "studies").glob("*.yaml")]
    files += (project.root / SWEEPS_FOLDER).glob("*.yaml")
    files += (project.root / "models").rglob("*.yaml")
    return "\n".join(path.read_text(encoding="utf-8") for path in sorted(files))


def test_ver110_a_a_renamed_model_is_named_by_its_new_name_everywhere_and_by_its_old_nowhere(
    tmp_path: Path,
) -> None:
    project = _named_project(tmp_path)
    before = project.studies.case("charged-tube").model_dump(mode="json")
    project.models.rename("molecular", "charged-tube", "tube-atoms")
    project.models.rename("continuum", "charged-tube", "tube-mesh")
    project.models.rename("molecular", "pore", "barrel")
    project = Project.open(project.root)

    assert project.items("molecular") == ("tube-atoms", "barrel", "pore-d21n", "pore-copy")
    study = yaml.safe_load(project.path("study", "charged-tube").read_text("utf-8"))
    assert study["models"]["molecular"] == "../models/molecular/tube-atoms.yaml"
    assert study["models"]["continuum"] == "../models/continuum/tube-mesh.yaml"
    for variant in ("pore-d21n", "pore-copy"):
        body = yaml.safe_load(project.path("molecular", variant).read_text("utf-8"))
        assert body["variant_of"]["model"] == "barrel.yaml", variant
    sweep = load_sweep(_sweep(project))
    assert [axis.points() for axis in sweep.axes] == [
        ({"models.continuum": "../models/continuum/tube-mesh.yaml"},),
        (
            {"models.molecular": "../models/molecular/tube-atoms.yaml"},
            {"models.molecular": "../models/molecular/pore-copy.yaml"},
        ),
    ], "the sweep's values and assignments follow the renamed models"
    file = read_project(project.root)
    assert file.built_with == {"tube-mesh": "tube-atoms"}
    assert file.open == ["continuum/tube-mesh", "molecular/tube-atoms", "molecular/barrel"]
    assert file.current == "molecular/barrel"
    assert file.workspace.dock == {
        "molecular": DockSplit(
            split="horizontal",
            children=[DockTabs(tabs=[_view("mesh", "continuum/x")])],
            sizes=[0.5],
        )
    }, "the renamed model's views close; an area and a suite left empty go"
    assert yaml.safe_load(project.path("molecular", "tube-atoms").read_text("utf-8"))["name"] == (
        "tube-atoms"
    )
    assert not project.path("molecular", "charged-tube").exists()
    assert not project.path("molecular", "pore").exists()
    text = _names(project)
    for old in ("molecular/charged-tube", "continuum/charged-tube", "pore.yaml", "name: pore\n"):
        assert old not in text, old

    after = project.studies.case("charged-tube").model_dump(mode="json")
    assert after == before, "the study resolves to the case it did"
    assert project.models.build_case("molecular", "pore-d21n").charge.edits

    project.models.derive("physics", "charged-tube", "physics-copy", {})
    parent = yaml.safe_load(project.path("physics", "charged-tube").read_text("utf-8"))
    clone = yaml.safe_load(project.path("physics", "physics-copy").read_text("utf-8"))
    assert clone == {**parent, "name": "physics-copy"}, "a clone holds its parent's own values"


def test_ver119_b_a_recorded_name_leads_to_the_model_it_was_renamed_to(tmp_path: Path) -> None:
    project = Project.create(tmp_path / "project")
    folder = project._folder
    project.models.new("physics", "first")
    project.models.rename("physics", "first", "second")
    project.models.rename("physics", "second", "third")
    assert folder.now_named("physics", "first") == "third", "a chain of renames is followed"
    assert folder.now_named("continuum", "first") is None, "a rename is its own kind's"
    project.models.new("physics", "first")
    assert folder.now_named("physics", "first") == "first", "a model holding the name is itself"
    # An undo puts the file and the index back and leaves the noted renames.
    project.path("physics", "third").rename(project.path("physics", "second"))
    project = Project.open(project.root)
    project._folder.names("physics").remove("third")
    assert project._folder.now_named("physics", "third") == "second", "an undone rename leads back"
    copy = project.export(tmp_path / "copy")
    assert (copy / "renames.yaml").read_bytes() == (project.root / "renames.yaml").read_bytes()


def test_ver110_b_a_model_in_use_is_refused_deletion_and_an_unused_one_leaves_no_name(
    tmp_path: Path,
) -> None:
    project = _named_project(tmp_path)
    project.models.derive("continuum", "charged-tube", "spare", {})
    project.models.set_built_with("spare", "pore-copy")
    files = {path: path.read_bytes() for path in project.root.rglob("*") if path.is_file()}

    refusals = {
        ("molecular", "charged-tube"): (
            "charged-tube is used by the study charged-tube, the sweep of the study charged-tube "
            "and the continuum model charged-tube."
        ),
        ("continuum", "charged-tube"): (
            "charged-tube is used by the study charged-tube and the sweep of the study "
            "charged-tube."
        ),
        ("physics", "charged-tube"): "charged-tube is used by the study charged-tube.",
        ("molecular", "pore"): "pore is used by the linked variant pore-d21n.",
        ("molecular", "pore-copy"): (
            "pore-copy is used by the sweep of the study charged-tube and the continuum model "
            "spare."
        ),
    }
    for (kind, name), said in refusals.items():
        for check in (True, False):
            with pytest.raises(ProjectError) as refused:
                project.models.delete(kind, name, check=check)  # type: ignore[arg-type]
            assert refused.value.message == f"{said} Choose another model there first.", check
    project.models.delete("continuum", "spare", check=True)
    after = {path: path.read_bytes() for path in project.root.rglob("*") if path.is_file()}
    assert after == files, "a refused deletion, or one only checked, writes nothing"

    project.models.delete("continuum", "spare")
    project.models.delete("molecular", "pore-d21n")
    project.models.delete("molecular", "pore")
    project = Project.open(project.root)
    assert project.items("continuum") == ("charged-tube",)
    assert project.items("molecular") == ("charged-tube", "pore-copy")
    for kind, name in (("continuum", "spare"), ("molecular", "pore-d21n"), ("molecular", "pore")):
        assert not project.path(kind, name).exists(), name  # type: ignore[arg-type]
    copied = yaml.safe_load(project.path("molecular", "pore-copy").read_text("utf-8"))
    assert "variant_of" not in copied and copied["charge"]["ph"] == 7.5
    assert project.models.build_case("molecular", "pore-copy").charge.edits
    file = read_project(project.root)
    assert file.built_with == {"charged-tube": "charged-tube"}
    assert file.open == ["continuum/charged-tube", "molecular/charged-tube"]
    assert file.current is None
    assert file.workspace.dock.keys() == {"molecular"}, "the deleted model's views close"
    # The sweep still names the copied variant, whose name the deleted model's begins.
    assert "molecular/pore" not in _names(project).replace("molecular/pore-copy", "")


GEOMETRY = ("structure", "density", "symmetry", "contour", "region", "mesh")

CASE_2WCD = """\
schema: nanopnp/case/v0.10
name: 2wcd
structure:
  source: {{path: {pdb}}}
  symmetry: {{point_group: C12}}
{geometry}electrolyte:
  species: [{{name: Na+, z: +1}}, {{name: Cl-, z: -1}}]
  concentration_M: 0.15
  parameters: willems2020_nacl
boundary_conditions: {{bias_V: 0.05, ground: cis}}
physics: {{model: epnp-ns, solid_permittivities: {{protein: 20.0, membrane: 3.2}}}}
"""


def _identities(project: Project, case: Case) -> dict[str, tuple[str, bool]]:
    resolved = resolve(case, base=case.source.base)
    found = keyed_walk(resolved, store=Store(project.root / STORE_FOLDER), planned=set())
    return {name: (found[name].hash, found[name].built) for name in found}


def test_fr39_a_continuum_model_built_alone_keys_as_a_study_at_its_salt(
    prepared_2wcd: Prepared2WCD, seeded_2wcd: Seed2WCD, tmp_path: Path
) -> None:
    case = tmp_path / "2wcd.case.yaml"
    case.write_text(
        CASE_2WCD.format(pdb=prepared_2wcd.path, geometry=seeded_2wcd.geometry), encoding="utf-8"
    )
    project = Project.create(tmp_path / "project")
    seeded_2wcd(project.root / STORE_FOLDER)
    study = project.import_case(Case.load(case), link=True)
    (continuum,) = project.items("continuum")
    (molecular,) = project.items("molecular")
    assert project.models.molecular_for(continuum) == molecular

    built = _identities(project, project.models.build_case("continuum", continuum))
    at_015 = _identities(project, project.studies.case(study))
    for name in GEOMETRY:
        assert built[name] == at_015[name], name
        assert not built[name][1], f"{name} is held by the seeded store"

    (physics,) = project.items("physics")
    # The wall is min(0.05 nm, lambda_D / 5), so it follows the salt only above about 1.5 M.
    project.models.set_value("physics", physics, "electrolyte.concentration_M", 3.0)
    at_3 = _identities(project, project.studies.case(study))
    assert at_3["region"] == built["region"]
    assert at_3["mesh"][0] != built["mesh"][0]

    cylinder = Project.create(tmp_path / "cylinder")
    cylinder.models.new("continuum", "cyl")
    cylinder.models.set_value(
        "continuum", "cyl", "geometry.pore", {"shape": "cylinder", "radius_nm": 2.0}
    )
    assert cylinder.models.molecular_for("cyl") is None
    alone = cylinder.models.build_case("continuum", "cyl")
    assert selected_stages(resolve(alone, base=alone.source.base), "mesh") == (
        "case",
        "region",
        "mesh",
    )

    tube = Project.create(tmp_path / "tube")
    tube.import_case(Case.load(write_charged_tube(tmp_path / "charged")))
    result = tube.session().run(tube.models.build_case("continuum", "charged-tube"), upto="mesh")
    kept = tube.storage.kept()
    assert {result.artefacts[name].hash for name in ("region", "mesh")} <= kept


def test_fr39_a_continuum_models_charge_keys_as_its_study_and_is_kept(tmp_path: Path) -> None:
    project = Project.create(tmp_path / "tube")
    study = project.import_case(Case.load(write_charged_tube(tmp_path / "charged")))
    (continuum,) = project.items("continuum")
    case = project.models.charge_case(continuum)
    # Walked as the meso suite walks it: its record under the store's own runs/, not the project's.
    walked = Session(Store(project.root / STORE_FOLDER)).run(case, upto="charge")
    assert walked.directory is not None
    assert walked.directory.is_relative_to(project.root / STORE_FOLDER)
    at_study = _identities(project, project.studies.case(study))
    assert walked.artefacts["charge"].hash == at_study["charge"][0]
    assert walked.artefacts["protonation"].hash == at_study["protonation"][0]

    built = {artefact.hash for name, artefact in walked.artefacts.items() if name != "case"}
    assert built <= project.storage.kept()
    project.storage.clean()
    store = Store(project.root / STORE_FOLDER)
    for artefact in walked.artefacts.values():
        if artefact.hash in built:
            assert store.contains(artefact, mark=False), artefact.schema_id


def test_ver116_o_a_cases_dielectric_width_is_its_continuum_models_and_a_studys_overrides_it(
    tmp_path: Path,
) -> None:
    # A width left in the study would never reach the charge Meso builds for the model alone,
    # and a study's own width lost on import would run another dielectric than it names.
    tube = write_charged_tube(
        tmp_path / "tube", charge_block="{dielectric_transition_nm: 0.2, exclusion_offset_nm: 0.3}"
    )
    project = Project.create(tmp_path / "project")
    study = project.import_case(Case.load(tube))
    (continuum,) = project.items("continuum")
    model_file = project.root / "models" / "continuum" / f"{continuum}.yaml"
    study_file = project.root / "studies" / f"{study}.yaml"
    assert yaml.safe_load(model_file.read_text(encoding="utf-8"))["charge"] == {
        "exclusion_offset_nm": 0.3,
        "dielectric_transition_nm": 0.2,
    }
    assert "charge" not in yaml.safe_load(study_file.read_text(encoding="utf-8"))
    alone = project.models.charge_case(continuum)
    assert resolve(alone, base=alone.source.base).dielectric_transition_nm == 0.2

    kept = model_file.read_bytes()
    project.studies.set_value(study, "charge.dielectric_transition_nm", 0.1)
    assert model_file.read_bytes() == kept
    case = project.studies.case(study)
    assert case.overrides["charge.dielectric_transition_nm"] == (0.2, 0.1)
    assert resolve(case, base=case.source.base).dielectric_transition_nm == 0.1


@pytest.fixture(scope="module")
def solved_tube(tmp_path_factory: pytest.TempPathFactory) -> tuple[Project, str, Path, Path]:
    root = tmp_path_factory.mktemp("solved")
    project = Project.create(root / "project")
    study = project.import_case(Case.load(write_charged_tube(root / "tube")))
    first = project.session().run(project.studies.case(study)).directory
    project.studies.set_value(study, "boundary_conditions.bias_V", -0.05)
    second = project.session().run(project.studies.case(study)).directory
    return project, study, first, second


def test_fr32_qr08_a_run_cleaned_from_the_store_is_rebuilt_to_its_record(
    solved_tube: tuple[Project, str, Path, Path], monkeypatch: pytest.MonkeyPatch
) -> None:
    # A rebuild that served its solve from the store, or walked another case, would claim a run
    # it never re-entered; its solve hash and every recorded scalar must come back. The study was
    # edited after the first run, which reads its own case.yaml and so does not drift. The rebuild
    # assembles on four threads whatever the record ran on, so its last digits differ from the
    # record's and every scalar must still come back within the tolerance.
    for variable in PINNING_VARIABLES:
        monkeypatch.setenv(variable, "4")
    project, study, first, second = solved_tube
    stopped = project.session().run(project.studies.case(study), upto="mesh").directory
    assert [project.runs.state(run) for run in (first, second, stopped)] == [
        "solved",
        "solved",
        "unsolved",
    ]
    project.storage.clean(everything=True)
    assert [project.runs.state(run) for run in (first, second)] == ["removed", "removed"]

    reproduction = project.runs.rebuild(first)
    assert reproduction.reproduced, [drift.summary() for drift in reproduction.drifts]
    assert reproduction.quantities
    assert reproduction.worst is not None and reproduction.worst <= 1e-6
    recorded = json.loads((first / "run.json").read_text(encoding="utf-8"))
    assert reproduction.run.artefacts["solve"].hash == recorded["artefacts"]["solve"]["hash"]
    assert [project.runs.state(run) for run in (first, second)] == ["solved", "removed"]


def test_ver116_g_a_models_layers_stand_in_the_project_file_through_rename_delete_and_export(
    tmp_path: Path,
) -> None:
    # VER-116 (g): a list dropped at a rename, kept for a deleted model or lost from an export
    # would draw a project's structure otherwise than it was left.
    project = Project.create(tmp_path / "project")
    project.models.new("molecular", "first")
    project.models.new("molecular", "second")
    drawn = [
        Layer(),
        Layer(draws="named", of="GLU 57, 60-64", style="ball_and_stick", colour="charge"),
        Layer(draws="chain", of="B", style="surface", colour="one", tint="#3366cc", opacity=0.4),
    ]
    project.models.set_layers("first", drawn)
    assert Project.open(project.root).models.layers("first") == drawn
    assert project.models.layers("second") == [Layer()]
    with pytest.raises(ProjectError, match="no molecular 'third'"):
        project.models.set_layers("third", drawn)

    project.models.rename("molecular", "first", "renamed")
    reopened = Project.open(project.root)
    assert reopened.models.layers("renamed") == drawn
    assert "first" not in read_project(project.root).layers

    exported = Project.open(project.export(tmp_path / "exported"))
    assert exported.models.layers("renamed") == drawn

    project.models.delete("molecular", "renamed")
    assert read_project(project.root).layers == {}
    project.models.set_layers("second", drawn[:1])
    project.models.set_layers("second", None)
    assert read_project(project.root).layers == {}


def test_ver116_g_a_project_file_written_before_the_layers_reads_as_it_did(tmp_path: Path) -> None:
    project = Project.create(tmp_path / "project")
    project.models.new("molecular", "pore")
    path = project.root / PROJECT_FILENAME
    current = read_project(project.root)
    body = yaml.safe_load(path.read_text(encoding="utf-8"))
    del body["layers"]
    path.write_text(yaml.safe_dump(body, sort_keys=False), encoding="utf-8")
    assert read_project(project.root) == current
    assert Project.open(project.root).models.layers("pore") == [Layer()]


def test_fr32_two_open_copies_of_a_project_changed_in_turn_keep_each_others_changes(
    tmp_path: Path,
) -> None:
    # A notebook that opened the project an hour ago saved its stale copy over the workbench's.
    bench = Project.create(tmp_path / "project")
    bench.models.new("continuum", "pore")
    bench.models.new("molecular", "wild")
    notebook = Project.open(bench.root)
    bench.models.new("molecular", "mutant")
    bench.models.set_built_with("pore", "mutant")
    bench.models.set_layers("wild", [Layer(style="surface")])
    bench.window.save_setting("significant_figures", 3)
    bench.window.save_workspace(Workspace(frame=FrameSizes(rail_px=300)))
    bench.window.open_item("continuum/pore")
    held = read_project(bench.root)

    notebook.models.new("physics", "high-salt")
    notebook.window.save_setting("number_style", "powers")
    saved = read_project(bench.root)
    assert saved.names("physics") == ["high-salt"]
    assert saved.names("molecular") == ["wild", "mutant"]
    assert saved.built_with == {"pore": "mutant"}
    assert saved.layers == held.layers
    assert saved.workspace == held.workspace
    assert saved.settings == {"significant_figures": 3, "number_style": "powers"}
    assert (saved.open, saved.current) == (held.open, held.current)

    # The other way round, with a deletion: no stale index names the file that went.
    bench.models.delete("physics", "high-salt")
    notebook.models.new("physics", "low-salt")
    assert read_project(bench.root).names("physics") == ["low-salt"]


_SAVING = """
import sys
from nanopnp.api.project import Project
from nanopnp.io.variables import Variable
project = Project.open(sys.argv[1])
print("open", flush=True)
sys.stdin.readline()
for number in range(25):
    project.window.save_setting(f"{sys.argv[2]}.{number}", number)
    project.results.set_definition(f"{sys.argv[2]}{number}", Variable(value=1.0))
"""


def test_fr32_two_programs_saving_at_once_lose_no_change(tmp_path: Path) -> None:
    # Without a lock each reads, changes and writes over what the other wrote between.
    root = Project.create(tmp_path / "project").root
    programs = [
        subprocess.Popen(
            [sys.executable, "-c", _SAVING, str(root), name],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
        )
        for name in ("a", "b")
    ]
    try:
        for program in programs:
            assert program.stdout is not None
            assert program.stdout.readline().strip() == "open"
        for program in programs:
            assert program.stdin is not None
            program.stdin.write("\n")
            program.stdin.flush()
        assert [program.wait(timeout=120) for program in programs] == [0, 0]
    finally:
        for program in programs:
            program.kill()
            program.communicate()
    project = Project.open(root)
    assert set(project.window.settings) == {f"{n}.{k}" for n in "ab" for k in range(25)}
    own = project.results.read().definitions.own
    assert set(own) == {f"{n}{k}" for n in "ab" for k in range(25)}


_HOLDING = """
import sys
from nanopnp.io.project import project_lock
with project_lock(sys.argv[1]):
    print("held", flush=True)
    sys.stdin.readline()
"""


def test_fr32_a_program_that_holds_a_project_refuses_a_save_and_killed_frees_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A lock left by a killed program must not stop every later save, nor a held one be ignored.
    monkeypatch.setattr("nanopnp.io.project.LOCK_WAIT_S", 0.2)
    project = Project.create(tmp_path / "project")
    program = subprocess.Popen(
        [sys.executable, "-c", _HOLDING, str(project.root)],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
    )
    try:
        assert program.stdout is not None
        assert program.stdout.readline().strip() == "held"
        with pytest.raises(ProjectError, match="Another program"):
            project.window.save_setting("significant_figures", 3)
        assert read_project(project.root).settings == project.window.settings == {}
    finally:
        program.kill()
        program.communicate()
    project.window.save_setting("significant_figures", 3)
    assert read_project(project.root).settings == {"significant_figures": 3}


def test_fr32_a_project_file_that_does_not_read_is_replaced_by_no_save_and_is_a_problem(
    tmp_path: Path,
) -> None:
    # A hand edit with a slip was replaced by the next save of the copy held in memory.
    project = Project.create(tmp_path / "project")
    project.models.new("physics", "salt")
    path = project.root / PROJECT_FILENAME
    good = path.read_text(encoding="utf-8")
    slip = good.replace("settings: {}", "settings: {significant_figures: 3")
    assert slip != good
    path.write_text(slip, encoding="utf-8")
    for change in (
        lambda: project.window.save_setting("number_style", "powers"),
        lambda: project.window.save_workspace(Workspace()),
        lambda: project.models.new("physics", "other"),
        lambda: project.models.rename("physics", "salt", "other"),
        lambda: project.models.delete("physics", "salt"),
    ):
        with pytest.raises(ProjectError, match=PROJECT_FILENAME):
            change()
        assert path.read_text(encoding="utf-8") == slip
    assert [file.name for file in (project.root / "models/physics").iterdir()] == ["salt.yaml"]
    first = project.problems()[0]
    assert (first.item, first.path, first.suite) == (None, None, None)
    assert PROJECT_FILENAME in first.message
    path.write_text(good, encoding="utf-8")
    assert all(problem.item is not None for problem in project.problems())
    project.window.save_setting("number_style", "powers")
    assert read_project(project.root).settings == {"number_style": "powers"}


def test_fr32_a_results_file_changed_elsewhere_is_written_over_by_no_stale_copy(
    tmp_path: Path,
) -> None:
    # The results a program read an hour ago, written back whole, undid what the other added.
    bench = Project.create(tmp_path / "project")
    notebook = Project.open(bench.root)
    stale = notebook.results.read()
    bench.results.set_definition("k", Variable(value=2.0))
    with pytest.raises(ProjectError, match="another program"):
        notebook.results.write(stale.model_copy(update={"quantities": ["current_A"]}))
    assert list(bench.results.read().definitions.own) == ["k"]
    with notebook.results.changing():
        held = notebook.results.read()
        notebook.results.write(held.model_copy(update={"quantities": ["current_A"]}))
    found = bench.results.read()
    assert (list(found.definitions.own), found.quantities) == (["k"], ["current_A"])


def test_fr32_a_write_of_results_is_checked_against_the_callers_own_read(tmp_path: Path) -> None:
    # Checked against the object's newest read, a stale copy passed once any method had read.
    bench = Project.create(tmp_path / "project")
    notebook = Project.open(bench.root)
    changed = notebook.results.read()
    changed.quantities.append("current_A")
    notebook.results.write(changed)
    assert bench.results.read().quantities == ["current_A"]
    stale = notebook.results.read()
    bench.results.set_definition("k", Variable(value=2.0))
    assert notebook.results.problems() == ()
    with pytest.raises(ProjectError, match="another program"):
        notebook.results.write(stale)
    assert list(bench.results.read().definitions.own) == ["k"]


@pytest.fixture(scope="module")
def strayed(tmp_path_factory: pytest.TempPathFactory) -> tuple[Path, str]:
    # A project as an earlier release left it: its parallel sweep's workers held the store's root
    # alone, so the sweep is the project's and its runs are not.
    folder = tmp_path_factory.mktemp("strayed")
    project = Project.create(folder / "project")
    study = project.import_case(Case.load(write_charged_tube(folder / "source")))
    store = Store(project.root / STORE_FOLDER, sweeps=project.root / SWEEPS_FOLDER)
    Session(store).sweep(project.studies.case(study), axis="bias_V", values=[0.02, 0.05])
    return project.root, study


def test_fr32_runs_left_in_the_store_are_adopted_exported_and_kept_by_a_clean_up(
    strayed: tuple[Path, str], tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    # The project neither exports nor keeps a run it does not know, and a clean-up empties it.
    source, study = strayed
    root = tmp_path / "moved" / "project"
    shutil.copytree(source, root)
    strays = sorted((root / STORE_FOLDER / "runs").iterdir())
    assert len(strays) == 2
    charge = root / STORE_FOLDER / "runs" / f"{study}-upto-charge-{'0' * 12}"
    shutil.copytree(strays[0], charge)
    before = {path: path.read_bytes() for path in root.rglob("*") if path.is_file()}
    with caplog.at_level("WARNING"):
        project = Project.open(root)
        Project.open(root)
    assert sum("adopt-runs" in record.getMessage() for record in caplog.records) == 1
    assert {path: path.read_bytes() for path in before} == before, "an opening moves nothing"
    assert any("adopt-runs" in problem.message for problem in project.problems())
    assert project.storage.clean() == ()

    named = strays[1].relative_to(root).as_posix()
    project.results.write(ResultsFile(data=[RunNode(id="shown", study=study, run=named)]))
    times = {path.name: (path / "run.json").stat().st_mtime_ns for path in strays}
    adopted = project.runs.adopt()
    assert (len(adopted.moved), adopted.without_results, adopted.skipped) == (2, (), ())
    assert sorted((root / STORE_FOLDER / "runs").iterdir()) == [charge]
    assert project.runs.strays() == ()
    for run in adopted.moved:
        assert read_run(run).directory == run
        assert (run / "run.json").stat().st_mtime_ns == times[f"{run.parent.name}-{run.name}"]
    (sweep,) = project.runs.sweeps(study)
    rows = json.loads((sweep / "dataset.json").read_bytes())["rows"]
    members = [json.loads(path.read_bytes()) for path in sorted(sweep.glob("members/*.json"))]
    for held in (rows, members):
        assert sorted(row["directory"] for row in held) == sorted(map(str, adopted.moved))
    (shown,) = project.results.runs_of("shown")
    assert shown in adopted.moved
    assert project.storage.clean() == ()
    copy = project.export(tmp_path / "copy")
    assert len(list(copy.glob("runs/*/*/run.json"))) == 2


def test_fr32_an_interrupted_adoption_loses_no_run_and_the_next_one_ends_it(
    strayed: tuple[Path, str], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    source, study = strayed
    root = tmp_path / "project"
    shutil.copytree(source, root)
    project = Project.open(root)
    first, second = project.runs.strays()
    solve = read_record(second).artefacts["solve"]
    shutil.rmtree(project.session().store.location(solve.schema_, solve.hash))
    move = project_runs._move

    def stopped(run: Path, place: Path) -> None:
        if run == second:
            raise OSError("the disk is full")
        move(run, place)

    with monkeypatch.context() as patch:
        patch.setattr(project_runs, "_move", stopped)
        with pytest.raises(OSError, match="full"):
            project.runs.adopt()
    assert not first.exists()
    assert project.runs.strays() == (second,)
    assert read_record(second).directory == str(second)
    (sweep,) = project.runs.sweeps(study)
    held = [Path(member.directory or "") for member in read_members(sweep)]
    assert second in held
    assert all((run / "run.json").is_file() for run in held)

    with project.session().store.using(), pytest.raises(ProjectError, match="another program"):
        project.runs.adopt()
    assert project.runs.strays() == (second,)
    adopted = project.runs.adopt()
    assert adopted.moved == adopted.without_results != ()
    # A run the project holds already is never written over.
    (moved,) = adopted.moved
    shutil.copytree(moved, second)
    kept = {path: path.read_bytes() for path in moved.iterdir() if path.is_file()}
    assert project.runs.adopt().skipped == (second,)
    assert second.is_dir()
    assert {path: path.read_bytes() for path in kept} == kept


def test_fr32_an_adoption_that_meets_a_file_it_cannot_read_changes_no_name(
    strayed: tuple[Path, str], tmp_path: Path
) -> None:
    # Found after the sweeps were written, the file left them naming folders that did not exist.
    source, study = strayed
    root = tmp_path / "project"
    shutil.copytree(source, root)
    project = Project.open(root)
    (sweep,) = project.runs.sweeps(study)
    members = sorted(sweep.glob("members/*.json"))
    for path, text in ((root / RESULTS_FILENAME, "- a list"), (members[-1], "{}")):
        held = path.read_bytes() if path.exists() else None
        path.write_text(text, encoding="utf-8")
        before = {each: each.read_bytes() for each in root.rglob("*") if each.is_file()}
        with pytest.raises(ProjectError, match=path.name):
            project.runs.adopt()
        assert {each: each.read_bytes() for each in before} == before
        path.unlink() if held is None else path.write_bytes(held)
    assert len(project.runs.adopt().moved) == 2


def test_fr32_an_adoption_to_another_disk_stopped_as_it_deletes_names_the_whole_copy(
    strayed: tuple[Path, str], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Taken for a run that had not moved, the half-deleted source got every name back.
    source, study = strayed
    root = tmp_path / "project"
    shutil.copytree(source, root)
    project = Project.open(root)
    rename, remove = Path.rename, shutil.rmtree

    def across(self: Path, target: Path) -> Path:
        if self.parent == root / STORE_FOLDER / "runs" and not Path(target).is_relative_to(
            self.parent
        ):
            raise OSError(errno.EXDEV, "Invalid cross-device link")
        return rename(self, target)

    def stopped(path: Path, ignore_errors: bool = False) -> None:
        if Path(path).parent == root / STORE_FOLDER / "runs":
            (Path(path) / "run.json").unlink()
            raise KeyboardInterrupt
        remove(path, ignore_errors=ignore_errors)

    with monkeypatch.context() as patch:
        patch.setattr(Path, "rename", across)
        patch.setattr(shutil, "rmtree", stopped)
        with pytest.raises(KeyboardInterrupt):
            project.runs.adopt()
    (sweep,) = project.runs.sweeps(study)
    held = [Path(member.directory or "") for member in read_members(sweep)]
    assert all(read_run(run).directory == run for run in held)
    assert len(project.runs.strays()) == 1
    assert len(project.runs.adopt().moved) == 1
    assert list((root / STORE_FOLDER / "runs").iterdir()) == []


def test_fr32_a_projects_parallel_sweep_puts_its_runs_in_the_project(tmp_path: Path) -> None:
    # The workers were given the store's root alone, so the project never saw their runs.
    project = Project.create(tmp_path / "project")
    study = project.import_case(Case.load(write_charged_tube(tmp_path / "source")))
    project.session().sweep(
        project.studies.case(study), axis="bias_V", values=[0.02, 0.05], workers=2
    )
    assert len(list(project.root.glob("runs/*/*/run.json"))) == 2
    assert not (project.root / STORE_FOLDER / "runs").exists()


def test_fr32_a_renamed_projects_export_holds_every_result_file(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    # A run names its results by absolute paths: once the folder moved, the copy silently had none.
    source = write_charged_tube(tmp_path / "source")
    source.write_text(source.read_text(encoding="utf-8") + "outputs: [current, fields]\n")
    project = Project.create(tmp_path / "before")
    study = project.import_case(Case.load(source))
    run = project.session().run(project.studies.case(study))
    whole = {path.name: path.read_bytes() for path in map(Path, read_record(run.directory).files)}
    assert whole
    project.root.rename(tmp_path / "after")
    moved = Project.open(tmp_path / "after")
    copy = moved.export(tmp_path / "copy")
    found = {path.name: path.read_bytes() for path in copy.glob("runs/*/*/results/**/*.*")}
    assert found == whole
    (record,) = (read_record(path.parent) for path in copy.glob("runs/*/*/run.json"))
    assert all(Path(file).is_file() for file in record.files)

    # A result no store holds any more is left out aloud.
    (own,) = moved.runs.of(study)
    report = read_record(own).artefacts["report"]
    shutil.rmtree(moved.session().store.location(report.schema_, report.hash))
    with caplog.at_level("WARNING"):
        moved.export(tmp_path / "less")
    assert sum("lacks its result" in line.getMessage() for line in caplog.records) == len(whole)


def test_fr32_each_project_made_has_an_identity_and_a_file_without_one_gains_none(
    tmp_path: Path,
) -> None:
    # Two projects made one after the other in a folder were one project to a running workbench.
    made = [Project.create(tmp_path / name) for name in ("first", "second")]
    assert made[0].identity and made[1].identity and made[0].identity != made[1].identity
    root = made[0].root
    path = root / PROJECT_FILENAME
    body = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert body.pop("identity") == made[0].identity
    path.write_text(yaml.safe_dump(body, sort_keys=False), encoding="utf-8")
    earlier = Project.open(root)
    earlier.window.save_workspace(Workspace(suite="physics"))
    assert earlier.identity is None
    assert "identity" not in yaml.safe_load(path.read_text(encoding="utf-8"))


@pytest.mark.parametrize("kind", ["physics", "plugins"])
def test_fr32_an_item_name_that_leads_out_of_a_received_project_is_refused_on_opening(
    tmp_path: Path, kind: str
) -> None:
    # Such a name had an export write, and a deletion remove, a file outside the project.
    root = Project.create(tmp_path / "project").root
    path = root / PROJECT_FILENAME
    body = yaml.safe_load(path.read_text(encoding="utf-8"))
    names = ["../../../outside/planted"]
    body["library"][kind] = {"notes:note": names} if kind == "plugins" else names
    path.write_text(yaml.safe_dump(body, sort_keys=False), encoding="utf-8")
    with pytest.raises(ProjectError, match="not an item name"):
        Project.open(root)
    with pytest.raises(ProjectError, match="not an item name"):
        Project.create(tmp_path / "other").path("physics", names[0])


def test_fr32_a_copy_of_an_input_that_fails_leaves_no_half_file_that_refuses_the_next(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    source = tmp_path / "big.pqr"
    source.write_text("ATOM\n" * 1000, encoding="utf-8")
    project = Project.create(tmp_path / "project")

    def full(found: Path, target: Path) -> None:
        Path(target).write_bytes(Path(found).read_bytes()[:100])
        raise OSError(errno.ENOSPC, "No space left on device")

    with monkeypatch.context() as patch:
        patch.setattr(shutil, "copyfile", full)
        with pytest.raises(OSError, match="No space"):
            project.inputs.add(source)
    assert list((project.root / "inputs").iterdir()) == []
    assert project.inputs.add(source).read_bytes() == source.read_bytes()


def test_fr32_a_project_a_failed_import_left_empty_goes_and_one_that_holds_a_file_stays(
    tmp_path: Path,
) -> None:
    # The empty project refused the second try; taking it away must take no file of the user's.
    project = Project.create(tmp_path / "project")
    project.window.save_setting("significant_figures", 3)
    kept = project.root / "inputs" / "mine.pqr"
    kept.write_text("ATOM\n", encoding="utf-8")
    before = sorted(project.root.rglob("*"))
    assert not project.discard()
    assert sorted(project.root.rglob("*")) == before
    kept.unlink()
    assert project.discard()
    assert Project.create(project.root).problems() == ()


def test_fr32_a_file_refused_for_two_values_is_corrected_one_at_a_time(tmp_path: Path) -> None:
    # Each correction was refused for the other value, so neither could be made.
    project = Project.create(tmp_path / "p")
    study = project.import_case(Case.load(write_charged_tube(tmp_path / "tube")))
    bias, thickness = "boundary_conditions.bias_V", "geometry.membrane.thickness_nm"
    location = project.path("study", study)
    body = yaml.safe_load(location.read_text(encoding="utf-8"))
    body["geometry"] = {"membrane": {"thickness_nm": "wide"}}
    body["boundary_conditions"] = {**body.get("boundary_conditions", {}), "bias_V": [1]}
    location.write_text(yaml.safe_dump(body), encoding="utf-8")
    held = location.read_bytes()
    # A value still refused, or a third one, is written no more than before.
    for path, value in ((thickness, "far"), ("numerics.continuation", "none")):
        with pytest.raises(CaseValidationError):
            project.studies.set_value(study, path, value)
        assert location.read_bytes() == held
    project.studies.set_value(study, thickness, 3.0)
    with pytest.raises(CaseValidationError):
        project.studies.case(study)
    project.studies.set_value(study, bias, 0.1)
    case = project.studies.case(study)
    assert case.boundary_conditions.bias_V == 0.1

    [model] = project.items("continuum")
    radius, scale = "geometry.reservoir.radius_nm", "numerics.mesh.size_scale"
    location = project.path("continuum", model)
    body = yaml.safe_load(location.read_text(encoding="utf-8"))
    body["geometry"]["reservoir"]["radius_nm"] = "wide"
    body["numerics"] = {"mesh": {"size_scale": "coarse"}}
    location.write_text(yaml.safe_dump(body), encoding="utf-8")
    # The value the file is refused for first goes first, as its form asks.
    project.models.set_value("continuum", model, radius, 30.0)
    project.models.set_value("continuum", model, scale, 5.0)
    assert project.studies.case(study).boundary_conditions.bias_V == 0.1
