"""A study that names model files resolves to its case written inline and records its overrides."""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest
import yaml

from nanopnp.api.case import Case
from nanopnp.api.project import Project
from nanopnp.api.session import Session
from nanopnp.api.sweep import plan_sweep
from nanopnp.core.hashing import file_hash
from nanopnp.gui.web.fields import plain
from nanopnp.gui.workbench.interface import Look
from nanopnp.io.artefact import CaseArtefact
from nanopnp.io.case import CaseValidationError
from nanopnp.io.case_paths import block_paths, case_fields, substitute
from nanopnp.io.defaults import VALIDATED_CORRECTIONS, deviations, mapping_changes
from nanopnp.io.models import (
    OWNERS,
    SCHEMAS,
    leaves,
    owner_of,
    read_case,
    read_case_text,
    read_model_file,
    split_case_layers,
)
from nanopnp.io.store import Store
from nanopnp.physics.registry import MODELS, declaration
from nanopnp.pipeline.case import load_case
from nanopnp.sweep.plan import SweepPlanError, plan_from_document
from tests import REPOSITORY

EXAMPLES = REPOSITORY / "examples"
QUICKSTART = EXAMPLES / "01-quickstart" / "quickstart.case.yaml"
CHARGED = EXAMPLES / "07-pdb-to-charged-run" / "2wcd.case.yaml"
PARAMETERS = REPOSITORY / "data" / "corrections" / "willems2020_nacl.yaml"


def split_case(
    case: Path,
    directory: Path,
    *,
    models: tuple[str, ...] = ("molecular", "continuum", "physics"),
):
    """Write ``case`` as model files by ownership and a study; return the study's path."""
    raw = yaml.safe_load(case.read_text(encoding="utf-8"))
    source = raw.get("structure", {}).get("source", {})
    if "path" in source:
        source["path"] = str(case.parent / source["path"])
    kept = {path for path, _ in leaves(raw) if owner_of(path) not in models}
    layers = split_case_layers(raw, pinned=kept)
    for kind in models:
        if layers[kind]:
            (directory / f"{kind}.yaml").write_text(
                yaml.safe_dump({"schema": SCHEMAS[kind], "name": f"my-{kind}", **layers[kind]}),
                encoding="utf-8",
            )
    study = {
        "schema": raw["schema"],
        "name": raw["name"],
        **layers["study"],
        "models": {kind: f"{kind}.yaml" for kind in models if layers[kind]},
    }
    path = directory / "study.case.yaml"
    path.write_text(yaml.safe_dump(study, sort_keys=False), encoding="utf-8")
    return path


def test_fr39_every_case_leaf_has_one_owner() -> None:
    schema_paths = {reference.path for reference in case_fields()} | set(block_paths())
    for row in OWNERS:
        assert any(path == row or path.startswith(f"{row}.") for path in schema_paths), row
    for path in schema_paths:
        assert owner_of(path) in {"molecular", "continuum", "physics", "study"}
    assert owner_of("charge.ph") == "molecular"
    assert owner_of("charge.exclusion_offset_nm") == "continuum"
    assert owner_of("charge.dielectric_transition_nm") == "continuum"
    assert owner_of("charge.smearing.sharpness") == "study"
    assert owner_of("numerics.mesh.maxh_nm") == "continuum"
    assert owner_of("numerics.nonlinear.rtol") == "study"
    assert owner_of("outputs") == "study"
    for path in (
        "electrolyte.concentration_M",
        "boundary_conditions.bias_V",
        "physics.flow",
        "numerics.elements.u",
        "numerics.stabilisation",
        "numerics.wall_distance.max_distance_nm",
    ):
        assert owner_of(path) == "physics", path
    assert owner_of("numerics.mesh.wall_for_concentration_M") == "continuum"
    assert owner_of("numerics.continuation") == "study"
    assert owner_of("numerics.linear.solver") == "study"


@pytest.mark.parametrize("example", [QUICKSTART, CHARGED])
def test_fr39_a_study_resolves_to_its_case_written_inline(example: Path, tmp_path: Path) -> None:
    study = split_case(example, tmp_path)
    twin = Case.load(example)
    if example == CHARGED:
        twin = twin.with_({"structure.source.path": str(example.parent / "2wcd-prepared.pdb")})
    resolved = Case.load(study)
    assert resolved == twin.with_()
    assert CaseArtefact(resolved).hash == CaseArtefact(twin).hash
    assert resolved.overrides == {}
    assert "models" not in resolved.dumps()
    assert Case.loads(resolved.dumps(study=True)) == twin
    assert Case.loads(resolved.dumps(study=True)).overrides == {}


def test_fr39_a_study_keeps_only_the_keys_no_model_owns(tmp_path: Path) -> None:
    study = split_case(QUICKSTART, tmp_path)
    written = yaml.safe_load(study.read_text(encoding="utf-8"))
    assert set(written) == {"schema", "name", "models", "outputs", "numerics"}
    assert set(written["numerics"]) == {"continuation"}
    continuum = yaml.safe_load((tmp_path / "continuum.yaml").read_text(encoding="utf-8"))
    assert {"geometry", "numerics"} <= set(continuum)
    assert set(continuum["numerics"]) == {"mesh"}
    physics = yaml.safe_load((tmp_path / "physics.yaml").read_text(encoding="utf-8"))
    assert {"electrolyte", "boundary_conditions", "physics", "numerics"} <= set(physics)
    assert set(physics["numerics"]) == {"stabilisation"}
    assert "outputs" not in continuum and "outputs" not in physics


def test_fr39_an_override_is_recorded_beside_the_model_value_and_survives_edits(
    tmp_path: Path,
) -> None:
    case = Case.load(split_case(QUICKSTART, tmp_path))
    longer = case.with_({"geometry.pore.radius_nm": 2.5})
    assert dict(longer.overrides) == {"geometry.pore.radius_nm": (2.0, 2.5)}
    assert dict(longer.with_(outputs=["current"]).overrides) == dict(longer.overrides)
    same = case.with_({"bias_V": 0.05})
    assert dict(same.overrides) == {}, "a value equal to the model's is no override"
    assert dict(case.with_({"bias_V": 0.1}).overrides) == {
        "boundary_conditions.bias_V": (0.05, 0.1)
    }
    assert Case.loads(longer.dumps(study=True)) == longer
    assert dict(Case.loads(longer.dumps(study=True)).overrides) == dict(longer.overrides)


def test_fr39_a_model_swap_resolves_the_study_again_under_its_overrides(tmp_path: Path) -> None:
    study = split_case(QUICKSTART, tmp_path)
    case = Case.load(study).with_({"geometry.pore.radius_nm": 2.5})
    other = yaml.safe_load((tmp_path / "physics.yaml").read_text(encoding="utf-8"))
    other["name"] = "stronger"
    other["boundary_conditions"]["bias_V"] = 0.1
    (tmp_path / "stronger.yaml").write_text(yaml.safe_dump(other), encoding="utf-8")
    swapped = substitute(case, {"models.physics": str(tmp_path / "stronger.yaml")})
    assert swapped.boundary_conditions.bias_V == 0.1
    assert swapped.geometry is not None and swapped.geometry.pore is not None
    assert swapped.geometry.pore.radius_nm == 2.5
    assert dict(swapped.overrides) == {"geometry.pore.radius_nm": (2.0, 2.5)}
    assert swapped.outputs == case.outputs
    pore = yaml.safe_load((tmp_path / "continuum.yaml").read_text(encoding="utf-8"))
    pore["name"] = "wider"
    pore["geometry"]["pore"]["radius_nm"] = 3.0
    (tmp_path / "wider.yaml").write_text(yaml.safe_dump(pore), encoding="utf-8")
    both = swapped.with_({"models.continuum": "wider.yaml", "bias_V": 0.2})
    assert dict(both.overrides) == {
        "geometry.pore.radius_nm": (3.0, 2.5),
        "boundary_conditions.bias_V": (0.1, 0.2),
    }, "a relative model path reads beside the study, and the other edits apply after it"


def _rebuilt(session: Session, case: Case, upto: str = "mesh") -> set[str]:
    return {record.name for record in session.run(case, upto=upto).stages if not record.cached}


def test_fr39_a_study_reuses_every_stage_its_twin_built(tmp_path: Path) -> None:
    session = Session(Store(tmp_path / "store"), write=False)
    inline = session.run(Case.load(QUICKSTART), upto="mesh")
    study = session.run(Case.load(split_case(QUICKSTART, tmp_path)), upto="mesh")
    assert [record.name for record in study.stages] == [record.name for record in inline.stages]
    assert all(record.cached for record in study.stages)
    assert {name: a.hash for name, a in study.artefacts.items()} == {
        name: a.hash for name, a in inline.artefacts.items()
    }


def test_fr39_an_override_moves_only_the_stages_that_read_it(tmp_path: Path) -> None:
    session = Session(Store(tmp_path / "store"), write=False)
    case = Case.load(split_case(QUICKSTART, tmp_path))
    assert _rebuilt(session, case) == {"case", "region", "mesh"}
    wider = case.with_({"geometry.pore.radius_nm": 2.5})
    assert _rebuilt(session, wider) == {"case", "region", "mesh"}
    assert _rebuilt(session, wider.with_(outputs=["current"])) == {"case"}
    assert _rebuilt(session, case.with_({"bias_V": 0.1})) == {"case"}, "the bias reaches no mesh"
    assert _rebuilt(session, case.with_({"bias_V": 0.05})) == set(), "a value at the model's"


def test_fr39_a_run_records_its_model_files_and_overrides(tmp_path: Path) -> None:
    session = Session(Store(tmp_path / "store"), write=False)
    inline = session.run(Case.load(QUICKSTART), upto="mesh")
    assert "overrides" not in inline.manifest.inputs
    study_path = split_case(QUICKSTART, tmp_path)
    case = Case.load(study_path).with_({"bias_V": 0.1})
    result = session.run(case, upto="mesh")
    files = result.manifest.inputs["files"]
    assert files["models.continuum"]["sha256"] == file_hash(tmp_path / "continuum.yaml")
    assert files["models.physics"]["sha256"] == file_hash(tmp_path / "physics.yaml")
    assert result.manifest.inputs["overrides"] == {
        "boundary_conditions.bias_V": {"model": 0.05, "study": 0.1}
    }
    assert result.manifest.case_text == case.dumps()


def test_fr39_a_sweep_over_models_resolves_each_member(tmp_path: Path) -> None:
    study_path = split_case(QUICKSTART, tmp_path)
    case = Case.load(study_path).with_({"geometry.pore.radius_nm": 2.5})
    other = yaml.safe_load((tmp_path / "physics.yaml").read_text(encoding="utf-8"))
    other["name"] = "stronger"
    other["boundary_conditions"]["bias_V"] = 0.1
    (tmp_path / "stronger.yaml").write_text(yaml.safe_dump(other), encoding="utf-8")
    models = [str(tmp_path / "physics.yaml"), str(tmp_path / "stronger.yaml")]

    session = Session(Store(tmp_path / "store"), write=False)
    planned = plan_sweep(
        case, session=session, axis="models.physics", values=models, check_meshes=False
    )
    members = [planned.plan.case(point.index) for point in planned.plan.points]
    assert [member.boundary_conditions.bias_V for member in members] == [0.05, 0.1]
    assert all(
        member.models_record is not None
        and dict(member.models_record.overrides) == dict(case.overrides)
        for member in members
    )
    assert planned.plan.files.keys() >= set(models)

    (tmp_path / "base.case.yaml").write_text(case.dumps(study=True), encoding="utf-8")
    (tmp_path / "sweep.yaml").write_text(
        yaml.safe_dump(
            {
                "schema": "nanopnp/sweep/v0.5",
                "name": case.name,
                "base": "base.case.yaml",
                "axes": [{"name": "physics", "path": "models.physics", "values": models}],
            }
        ),
        encoding="utf-8",
    )
    from_file = plan_from_document(tmp_path / "sweep.yaml", check_meshes=False)
    assert [dict(point.assignments) for point in from_file.points] == [
        dict(point.assignments) for point in planned.plan.points
    ]
    assert from_file.files.keys() >= set(models)
    assert all(point.parent is None for point in from_file.points), "each model is its own root"

    with pytest.raises(SweepPlanError, match="not a file"):
        plan_from_document(
            _sweep_over(tmp_path, ["physics.yaml", "absent.yaml"]), check_meshes=False
        )


def _sweep_over(directory: Path, values: list[str]) -> Path:
    path = directory / "absent.sweep.yaml"
    path.write_text(
        yaml.safe_dump(
            {
                "schema": "nanopnp/sweep/v0.5",
                "name": "absent",
                "base": "base.case.yaml",
                "axes": [{"name": "physics", "path": "models.physics", "values": values}],
            }
        ),
        encoding="utf-8",
    )
    return path


def _exposed(case: Case) -> dict[str, dict[str, tuple[object, ...]]]:
    record = case.models_record
    assert record is not None
    return {
        file.kind: {
            value.name: (value.path, value.unit, value.low, value.high, value.default)
            for value in file.exposed
        }
        for file in record.files
    }


def test_fr39_a_model_exposes_its_kinds_list_unless_its_file_replaces_it(tmp_path: Path) -> None:
    study = split_case(QUICKSTART, tmp_path)
    case = Case.load(study)
    assert _exposed(case) == {
        "continuum": {"size_scale": ("numerics.mesh.size_scale", "dimensionless", 0.0, None, 1.0)},
        "physics": {
            "concentration": ("electrolyte.concentration_M", "molar", None, None, 0.1),
            "bias": ("boundary_conditions.bias_V", "volt", None, None, 0.05),
        },
    }
    physics = yaml.safe_load((tmp_path / "physics.yaml").read_text(encoding="utf-8"))
    physics["exposes"] = [
        {"name": "salt", "path": "electrolyte.concentration_M", "range": [0.05, 3.0]}
    ]
    (tmp_path / "physics.yaml").write_text(yaml.safe_dump(physics), encoding="utf-8")
    declared = Case.load(study)
    assert _exposed(declared)["physics"] == {
        "salt": ("electrolyte.concentration_M", "molar", 0.05, 3.0, 0.1)
    }
    assert CaseArtefact(declared).hash == CaseArtefact(case).hash, "exposes: keys nothing"
    assert declared.overrides == {}


@pytest.mark.parametrize(
    ("kind", "path", "span", "ends"),
    [
        ("physics", "electrolyte.concentration_M", [0.1, None], (0.1, None)),
        ("continuum", "numerics.mesh.size_scale", [None, 4.0], (0.0, 4.0)),
    ],
)
def test_ver118_l_a_range_with_one_end_reads_back_the_other_as_the_schema_bound(
    tmp_path: Path, kind: str, path: str, span: list[float | None], ends: tuple[object, object]
) -> None:
    # A range refused unless both ends were numbers forced a typed end to wait off the file.
    study = split_case(QUICKSTART, tmp_path)
    body = yaml.safe_load((tmp_path / f"{kind}.yaml").read_text(encoding="utf-8"))
    body["exposes"] = [{"name": "value", "path": path, "range": span}]
    (tmp_path / f"{kind}.yaml").write_text(yaml.safe_dump(body), encoding="utf-8")
    (value,) = read_model_file(kind, tmp_path / f"{kind}.yaml").exposed
    assert (value.low, value.high) == ends
    assert value.span == tuple(span)
    assert _exposed(Case.load(study))[kind]["value"][2:4] == ends


@pytest.mark.parametrize("span", [[None, None], [2.0, 1.0], [None, float("inf")], [1.0]])
def test_ver118_l_a_range_with_no_number_or_out_of_order_is_refused(
    tmp_path: Path, span: list[float | None]
) -> None:
    split_case(QUICKSTART, tmp_path)
    body = yaml.safe_load((tmp_path / "physics.yaml").read_text(encoding="utf-8"))
    body["exposes"] = [{"name": "salt", "path": "electrolyte.concentration_M", "range": span}]
    (tmp_path / "physics.yaml").write_text(yaml.safe_dump(body), encoding="utf-8")
    with pytest.raises(CaseValidationError, match="range"):
        read_model_file("physics", tmp_path / "physics.yaml")


def test_ver125_f_a_range_refused_states_each_number_with_its_unit(tmp_path: Path) -> None:
    # The workbench shows a concentration in mol/m³ by its unit: a bare bound would stay in M.
    split_case(QUICKSTART, tmp_path)
    file = tmp_path / "physics.yaml"
    body = yaml.safe_load(file.read_text(encoding="utf-8"))
    body["exposes"] = [{"name": "salt", "path": "electrolyte.concentration_M", "range": [0.5, 3]}]
    file.write_text(yaml.safe_dump(body), encoding="utf-8")
    with pytest.raises(CaseValidationError, match=r"0\.1 M of .* range 0\.5 M to 3 M\. ") as raised:
        read_model_file("physics", file)
    assert "100\u202fmol m⁻³ of" in plain(str(raised.value), Look(units="si"))
    body["exposes"][0]["path"] = "boundary_conditions.bias_V"
    body["exposes"][0]["range"] = [None, 0.01]
    file.write_text(yaml.safe_dump(body), encoding="utf-8")
    with pytest.raises(CaseValidationError, match=r"0\.05 V of .* range up to 0\.01 V\. "):
        read_model_file("physics", file)


def test_fr39_a_continuum_models_wall_follows_the_physics_salt_unless_pinned(
    tmp_path: Path,
) -> None:
    split_case(QUICKSTART, tmp_path)
    continuum = yaml.safe_load((tmp_path / "continuum.yaml").read_text(encoding="utf-8"))
    assert continuum["numerics"]["mesh"]["wall_h_nm"] == 0.35
    continuum["numerics"]["mesh"]["wall_h_nm"] = "auto"
    (tmp_path / "continuum.yaml").write_text(yaml.safe_dump(continuum), encoding="utf-8")
    physics = yaml.safe_load((tmp_path / "physics.yaml").read_text(encoding="utf-8"))
    salts: dict[float, str] = {}
    for molar in (0.1, 0.5, 3.0, 5.0):
        physics["name"] = f"salt-{molar}"
        physics["electrolyte"]["concentration_M"] = molar
        location = tmp_path / f"salt-{molar}.yaml"
        location.write_text(yaml.safe_dump(physics), encoding="utf-8")
        salts[molar] = str(location)
    case = Case.load(tmp_path / "study.case.yaml")

    def meshes(base: Case, *molars: float) -> int:
        session = Session(Store(tmp_path / "store"), write=False)
        values = [salts[molar] for molar in molars]
        planned = plan_sweep(
            base, session=session, axis="models.physics", values=values, check_meshes=False
        )
        return planned.forecast().builds["mesh"]

    assert meshes(case, 0.1, 0.5) == 1, "below the wall's threshold the salts share a mesh"
    assert meshes(case, 3.0, 5.0) == 2, "above it the wall size follows each salt"
    continuum["numerics"]["mesh"]["wall_for_concentration_M"] = 3.0
    (tmp_path / "continuum.yaml").write_text(yaml.safe_dump(continuum), encoding="utf-8")
    pinned = Case.load(tmp_path / "study.case.yaml")
    assert meshes(pinned, 3.0, 5.0) == 1, "a pinned continuum model keeps one wall size"


def _params(folder: Path) -> str:
    # A copy of the shipped parameters beside the case, named by a relative path.
    folder.mkdir(exist_ok=True)
    (folder / "params.yaml").write_bytes(PARAMETERS.read_bytes())
    return str((folder / "params.yaml").resolve())


def _quickstart(folder: Path, **extra: object) -> Path:
    raw = yaml.safe_load(QUICKSTART.read_text(encoding="utf-8"))
    raw["electrolyte"]["parameters"] = "params.yaml"
    raw["electrolyte"]["corrections"]["diffusivity"]["model"] = "params.yaml"
    raw = {"schema": raw.pop("schema"), "name": raw.pop("name"), **extra, **raw}
    path = folder / "case.yaml"
    path.write_text(yaml.safe_dump(raw, sort_keys=False), encoding="utf-8")
    return path


def test_fr25_every_edit_reads_a_relative_path_beside_its_case(tmp_path: Path) -> None:
    plain_folder = tmp_path / "plain"
    absolute = _params(plain_folder)
    plain = Case.load(_quickstart(plain_folder))
    assert plain.with_().electrolyte.parameters == absolute
    assert substitute(plain, {}).electrolyte.parameters == "params.yaml"

    named_folder = tmp_path / "variables"
    absolute = _params(named_folder)
    path = _quickstart(named_folder, variables={"v": {"value": 50, "unit": "mV"}})
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    raw["boundary_conditions"]["bias_V"] = "v"
    path.write_text(yaml.safe_dump(raw, sort_keys=False), encoding="utf-8")
    named = Case.load(path).with_(outputs=["current"])
    assert named.electrolyte.parameters == absolute
    assert dict(named.expressions) == {"boundary_conditions.bias_V": "v"}

    study_folder = tmp_path / "study"
    study_folder.mkdir()
    absolute = _params(study_folder)
    study_path = split_case(QUICKSTART, study_folder)
    written = yaml.safe_load(study_path.read_text(encoding="utf-8"))
    written["electrolyte"] = {"corrections": {"diffusivity": {"model": "params.yaml"}}}
    study_path.write_text(yaml.safe_dump(written, sort_keys=False), encoding="utf-8")
    continuum = yaml.safe_load((study_folder / "continuum.yaml").read_text(encoding="utf-8"))
    continuum["name"] = "twin"
    (study_folder / "twin.yaml").write_text(yaml.safe_dump(continuum), encoding="utf-8")
    study = Case.load(study_path)
    assert study.electrolyte.corrections.diffusivity.model == "params.yaml"
    swapped = study.with_({"models.continuum": "twin.yaml"})
    assert swapped.electrolyte.corrections.diffusivity.model == absolute
    assert study.with_(bias_V=0.1).electrolyte.corrections.diffusivity.model == absolute


def test_fr39_every_case_reader_resolves_a_study_and_its_variables(tmp_path: Path) -> None:
    study = split_case(QUICKSTART, tmp_path)
    raw = yaml.safe_load(QUICKSTART.read_text(encoding="utf-8"))
    raw = {"schema": raw.pop("schema"), "name": raw.pop("name"), **raw}
    raw["variables"] = {"a": {"value": 1, "unit": "nm"}}
    raw["geometry"]["pore"]["radius_nm"] = "2*a"
    inline = tmp_path / "inline.case.yaml"
    inline.write_text(yaml.safe_dump(raw, sort_keys=False), encoding="utf-8")
    hashes = set()
    for path in (study, inline):
        text = path.read_text(encoding="utf-8")
        documents = [
            read_case(path),
            read_case_text(text, base=path.parent, source=str(path)),
            load_case(path),
        ]
        assert documents[1:] == documents[:-1]
        loaded = Case.load(path)
        assert loaded == read_case(path, model=Case)
        hashes |= {CaseArtefact(document).hash for document in (*documents, loaded)}
        records = [document.models_record for document in (*documents, loaded)]
        variables = [document.variables_record for document in (*documents, loaded)]
        if path == study:
            assert all(
                record is not None
                and record.paths
                == {
                    "continuum": str(tmp_path / "continuum.yaml"),
                    "physics": str(tmp_path / "physics.yaml"),
                }
                for record in records
            )
            assert all(variable is None for variable in variables)
        else:
            assert all(record is None for record in records)
            assert all(
                variable is not None
                and dict(variable.expressions) == {"geometry.pore.radius_nm": "2*a"}
                for variable in variables
            )
            assert loaded.geometry is not None and loaded.geometry.pore is not None
            assert loaded.geometry.pore.radius_nm == 2.0
    assert len(hashes) == 1, "a study, its variables and the case inline key alike"


def test_fr39_a_model_file_carries_the_body_its_study_merges(tmp_path: Path) -> None:
    absolute = _params(tmp_path)
    study = split_case(_quickstart(tmp_path), tmp_path)
    location = tmp_path / "physics.yaml"
    raw = yaml.safe_load(location.read_text(encoding="utf-8"))
    raw["exposes"] = [{"name": "salt", "path": "electrolyte.concentration_M"}]
    raw["version"] = 2
    raw["origin"] = {
        "library": "presets",
        "name": "nacl",
        "version": 0,
        "values": {"electrolyte": {"concentration_M": 3.0}},
    }
    location.write_text(yaml.safe_dump(raw), encoding="utf-8")
    found = read_model_file("physics", location)
    assert not {"schema", "name", "version", "exposes", "origin"} & set(found.body)
    assert found.version == 2 and found.origin is not None
    assert found.origin.summary() == raw["origin"]
    assert found.body["electrolyte"]["parameters"] == absolute
    assert found.body["electrolyte"]["corrections"]["diffusivity"]["model"] == absolute
    written = read_model_file("physics", location, rebase=False)
    assert written.body["electrolyte"]["parameters"] == "params.yaml"
    assert Case.load(study).electrolyte.parameters == absolute, "the study merges the body"
    # The header and models: are metadata: the file and its body list the same changes.
    listed = mapping_changes(raw)
    assert listed == mapping_changes(written.body)
    assert "electrolyte.parameters" in {change.path for change in listed}
    assert mapping_changes({"models": {"physics": "x.yaml"}}) == ()


def test_fr39_a_model_built_alone_keys_as_its_study_walk(protonated_2wcd, tmp_path: Path) -> None:
    from nanopnp.api.project import BUILD_UPTO, Project
    from nanopnp.pipeline.case import resolve
    from nanopnp.pipeline.run import keyed_walk

    project = Project.create(tmp_path / "project")
    study = project.import_case(Case.load(protonated_2wcd.case), link=True)
    (model,) = project.items("molecular")
    shutil.copytree(protonated_2wcd.store / "artefacts", project.root / "store" / "artefacts")
    store = project.session().store

    def identities(case: Case) -> dict[str, str]:
        found = keyed_walk(resolve(case, base=case.source.base), store=store, planned=set())
        return {name: found[name].hash for name in ("structure", "protonation")}

    alone = project.models.build_case("molecular", model)
    assert BUILD_UPTO["molecular"] == "protonation"
    walked = project.studies.case(study)
    assert alone.boundary_conditions.bias_V != walked.boundary_conditions.bias_V, (
        "the build layer differs from the study, so equal keys are not equal cases"
    )
    assert identities(alone) == identities(walked)
    assert identities(alone) == {
        "structure": protonated_2wcd.structure,
        "protonation": protonated_2wcd.protonation,
    }
    # The clean-up keeps a model's built stages though no run record names them.
    assert set(identities(alone).values()) <= project.storage.kept()


def test_ver116_f_a_new_models_structure_and_point_group_go_in_one_write(tmp_path: Path) -> None:
    # VER-116 (f): neither value forms a case alone, so a new model could take its first
    # structure only through one write of both; a refused pair must leave the file as it was.
    from nanopnp.api.project import Project, ProjectError
    from nanopnp.io.case import CaseValidationError

    project = Project.create(tmp_path / "project")
    model = project.models.new("molecular", "pore")
    copy = project.inputs.add(REPOSITORY / "tests" / "data" / "structures" / "2wcd.pdb.gz")
    path = project.inputs.path_for("molecular", copy)
    empty = model.read_bytes()

    for alone in ({"structure.source.path": path}, {"structure.symmetry.point_group": "C24"}):
        with pytest.raises(CaseValidationError, match="Field required"):
            project.models.set_values("molecular", "pore", alone)
        assert model.read_bytes() == empty
    with pytest.raises(CaseValidationError):
        project.models.set_values(
            "molecular",
            "pore",
            {
                "structure.source.path": path,
                "structure.symmetry.point_group": "C24",
                "structure.symmetry.axis": "sideways",
            },
        )
    with pytest.raises(ProjectError, match="not to the molecular model"):
        project.models.set_values(
            "molecular", "pore", {"structure.source.path": path, "mesh.maxh_nm": 1.0}
        )
    assert model.read_bytes() == empty

    project.models.set_values(
        "molecular",
        "pore",
        {"structure.source.path": path, "structure.symmetry.point_group": "C24"},
    )
    case = project.models.build_case("molecular", "pore")
    assert case.structure is not None
    assert case.structure.symmetry.point_group == "C24"
    assert Path(case.structure.source.path).resolve() == copy.resolve()


IONS = [{"name": "Na+", "z": 1}, {"name": "Cl-", "z": -1}]
DIFFUSIVITY = "electrolyte.corrections.diffusivity.model"


def _salted(project: Project, name: str) -> None:
    # The values that a new physics model leaves to the user, without which no study resolves.
    project.models.set_values(
        "physics",
        name,
        {
            "electrolyte.species": IONS,
            "electrolyte.concentration_M": 0.15,
            "boundary_conditions.bias_V": 0.05,
            "physics.solid_permittivities": {"membrane": 3.2},
        },
    )


def _held(project: Project, name: str) -> dict[str, object]:
    # The model's own file, read from the disk, and nothing of what it follows.
    text = project.path("physics", name).read_text(encoding="utf-8")
    return dict(leaves({k: v for k, v in yaml.safe_load(text).items() if k != "exposes"}))


def _marked(project: Project, name: str) -> dict[str, object]:
    listed = project.changes("physics", name)
    return {change.path: change.value for change in listed if change.path in VALIDATED_CORRECTIONS}


def test_ver126_b_a_new_physics_model_runs_with_every_validated_correction(tmp_path: Path) -> None:
    # Written empty, it solved classical transport, and only the run's record said so.
    project = Project.create(tmp_path / "project")
    project.library.take("presets", "continuum", "cylinder-2nm")
    project.models.new("physics", "salt")
    held = _held(project, "salt")
    assert len(VALIDATED_CORRECTIONS) == 6
    assert {path: held.get(path) for path in VALIDATED_CORRECTIONS} == VALIDATED_CORRECTIONS
    assert project.changes("physics", "salt") == ()
    _salted(project, "salt")
    away = {each.path for each in deviations(project.models.physics_case("salt"))}
    assert not away & VALIDATED_CORRECTIONS.keys()


@pytest.mark.parametrize("model", MODELS.names())
def test_ver126_b_an_unset_correction_is_marked_as_none_where_the_equations_read_it(
    tmp_path: Path, model: str
) -> None:
    project = Project.create(tmp_path / "project")
    path = project.models.new("physics", "blank")
    read = VALIDATED_CORRECTIONS.keys() - declaration(model).unread
    body = {"schema": SCHEMAS["physics"], "name": "blank", "physics": {"model": model}}
    path.write_text(yaml.safe_dump(body), encoding="utf-8")
    assert _marked(project, "blank") == dict.fromkeys(read, "none")
    for each in read:
        project.reset("physics", "blank", each)
    assert _marked(project, "blank") == {}
    held = _held(project, "blank")
    assert {each: held[each] for each in read} == {
        each: VALIDATED_CORRECTIONS[each] for each in read
    }
    for each in VALIDATED_CORRECTIONS.keys() - read:
        assert each not in held, "a value that the equations do not read is never written"


def test_ver126_b_a_reset_repairs_a_physics_model_that_is_refused(tmp_path: Path) -> None:
    # Read whole before the reset, a refused file refused the one write that repairs it.
    project = Project.create(tmp_path / "project")
    path, salt = project.models.new("physics", "salt"), "electrolyte.concentration_M"
    body = yaml.safe_load(path.read_text(encoding="utf-8"))
    body["electrolyte"]["concentration_M"] = "2*c"
    path.write_text(yaml.safe_dump(body), encoding="utf-8")
    with pytest.raises(CaseValidationError, match="an expression belongs to the study"):
        read_model_file("physics", path)
    project.reset("physics", "salt", salt)
    assert salt not in _held(project, "salt")
    assert read_model_file("physics", path).name == "salt"


@pytest.mark.parametrize("source", ["validated", "none", "unset"])
def test_ver126_b_a_reset_gives_a_correction_its_validated_value_and_writes_no_source(
    tmp_path: Path, source: str
) -> None:
    # A reset once took the key away, which left the correction off and took its mark with it.
    project = Project.create(tmp_path / "project")
    models, path, validated = project.models, DIFFUSIVITY, VALIDATED_CORRECTIONS[DIFFUSIVITY]
    cylinder = project.library.take("presets", "continuum", "cylinder-2nm")
    models.new("molecular", "blank")
    models.new("physics", "source")
    _salted(project, "source")
    if source != "validated":
        models.set_value("physics", "source", path, "none" if source == "none" else None)
    before = project.path("physics", "source").read_bytes()
    for name in ("fork", "own"):
        models.fork("physics", "source", name)
        project.studies.new(f"over-{name}", "blank", cylinder, name)
    other = "none" if source == "validated" else validated
    models.set_value("physics", "own", path, other)

    # A fork's own value goes back to its source's, as every value of a fork does.
    project.reset("physics", "own", path)
    assert path not in _held(project, "own")
    models.set_value("physics", "own", path, other)
    models.set_values("physics", "own", {}, resets=(path,))
    assert path not in _held(project, "own")

    # Through a study, the study reads the validated value, whatever the source holds.
    models.set_value("physics", "own", path, other)
    for name in ("fork", "own"):
        project.reset("study", f"over-{name}", path)
        case = project.studies.case(f"over-{name}")
        assert case.electrolyte.corrections.diffusivity.model == validated, name
        assert (path in _held(project, name)) == (source != "validated"), name
    models.fork("physics", "source", "reader")
    models.set_values("physics", "reader", {}, resets=(path,))
    assert (path in _held(project, "reader")) == (source != "validated")
    assert project.path("physics", "source").read_bytes() == before

    # A full copy follows nothing, so it holds the value itself; so does the source.
    copied = models.derive("physics", "source", "copied", {}).stem
    location = project.path("physics", copied)
    text = location.read_text(encoding="utf-8")
    header = yaml.safe_dump({"variant_of": {"model": "source.yaml", "linked": False}})
    location.write_text(text + header, encoding="utf-8")
    project.studies.new("over-source", "blank", cylinder, "source")
    project.reset("physics", copied, path)
    project.reset("study", "over-source", path)
    for name in (copied, "source"):
        assert _held(project, name)[path] == validated, name
    models.set_value("physics", "source", path, "none")
    models.set_values("physics", "source", {}, resets=(path,))
    assert _held(project, "source")[path] == validated


def test_ver127_choosing_another_model_drops_the_list_and_returns_it(tmp_path: Path) -> None:
    # A list is one model's: kept beside another it is refused, or names the wrong terms.
    project = Project.create(tmp_path / "project")
    project.import_case(Case.load(QUICKSTART))
    (name,) = project.items("physics")
    models = project.models
    terms = [term.name for term in declaration("epnp-ns").terms if term.name != "Advection"]
    models.set_value("physics", name, "physics.terms", terms)
    location = project.path("physics", name)
    before = location.read_bytes()
    assert models.choose_physics(name, "epnp-ns") == {}
    assert location.read_bytes() == before, "the same model keeps its list"
    earlier = models.choose_physics(name, "pnp-ns")
    assert earlier["physics.terms"] == terms
    assert "physics.terms" not in dict(leaves(read_model_file("physics", location).body))
    for path, value in earlier.items():
        models.set_value("physics", name, path, value)
    held = dict(leaves(read_model_file("physics", location).body))
    assert (held["physics.model"], held["physics.terms"]) == ("epnp-ns", terms)
