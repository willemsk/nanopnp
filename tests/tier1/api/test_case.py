"""FR-27, FR-25: a Case edits by copy and a file case records its file."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
import yaml
from pydantic import ValidationError

from nanopnp.api.case import Case
from nanopnp.api.session import Session
from nanopnp.case import Mesh
from nanopnp.cli import main
from nanopnp.core.errors import InvalidValueError
from nanopnp.io.case import SCHEMA
from nanopnp.io.case_paths import UnknownCasePathError, input_paths, rebase_inputs
from nanopnp.io.store import Store
from tests import REPOSITORY

ROOT = REPOSITORY
CASE = ROOT / "examples" / "02-charged-pore" / "epnpns.case.yaml"
QUICKSTART = ROOT / "examples" / "01-quickstart" / "quickstart.case.yaml"
CHARGED = ROOT / "examples" / "07-pdb-to-charged-run" / "2wcd.case.yaml"
PARAMETERS = ROOT / "data" / "corrections" / "willems2020_nacl.yaml"


def test_fr27_a_block_edit_equals_its_leaf_edits() -> None:
    case = Case.load(CASE)
    by_block = case.with_(numerics={"mesh": {"size_scale": 0.5}}, bias_V=0.1)
    by_leaves = case.with_(**{"numerics.mesh.size_scale": 0.5, "boundary_conditions.bias_V": 0.1})
    assert by_block == by_leaves
    # A mapping sets the leaves it names: the example's own element sizes stay.
    assert by_block["numerics.mesh.maxh_nm"] == 4.0
    # A typed block replaces the block whole, so the sizes return to their defaults.
    replaced = (
        case.with_(mesh=case.numerics.mesh)
        if False
        else case.with_(**{"numerics.mesh": Mesh(size_scale=0.5)})
    )
    assert replaced["numerics.mesh.maxh_nm"] is None
    assert case.charge is None
    assert case.with_(charge={}).charge is not None
    # The original is unchanged, and its blocks refuse assignment.
    assert case.numerics.mesh.size_scale == 1.0
    with pytest.raises(ValidationError):
        case.numerics.mesh.size_scale = 0.5  # type: ignore[misc]


def test_fr27_a_leaf_name_resolves_to_its_one_field_and_two_fields_are_refused() -> None:
    case = Case.load(CASE)
    assert case.with_(bias_V=0.1)["bias_V"] == 0.1
    assert case["bias_V"] != 0.1
    with pytest.raises(UnknownCasePathError, match="more than one field"):
        case.with_(grid_spacing_nm=1.0)


def test_fr25_an_unedited_loaded_case_records_its_file_and_an_edited_one_does_not(
    tmp_path: Path,
) -> None:
    store = tmp_path / "store"
    assert main(["run", str(CASE), "--upto", "case", "--store", str(store), "--json"]) == 0
    loaded = Case.load(CASE)
    run = Session(store, write=False).run(loaded, upto="case")
    recorded = json.loads((next((store / "runs").iterdir()) / "manifest.json").read_text())
    assert run.manifest.case_hash == recorded["case"]["hash"]
    assert run.manifest.case_text == CASE.read_bytes().decode("utf-8")
    assert run.manifest.inputs["files"]["case"]["path"] == str(CASE)
    edited = Session(store, write=False).run(loaded.with_(bias_V=0.1), upto="case")
    assert "case" not in edited.manifest.inputs["files"]
    assert edited.manifest.case_text == loaded.with_(bias_V=0.1).dumps()
    assert edited.manifest.case_hash != run.manifest.case_hash


def test_fr25_a_case_preset_round_trips_through_its_text() -> None:
    built = Case.cylinder(concentration_M=0.1, bias_V=0.05, pore_radius_nm=1.5)
    assert Case.loads(built.dumps()) == built
    assert built.geometry is not None and built.geometry.pore is not None
    assert built.geometry.pore.radius_nm == 1.5
    assert built.inputs.mesh is None
    assert isinstance(built.with_(bias_V=0.1), Case)


def test_fr27_cylinder_wall_charge_is_a_boundary_condition_of_the_preset() -> None:
    plain = Case.cylinder(concentration_M=0.1, bias_V=0.0)
    charged = Case.cylinder(concentration_M=0.1, bias_V=0.0, wall_charge_C_m2=-0.01)
    assert plain.boundary_conditions.wall_charge_C_m2 == 0.0
    assert charged.boundary_conditions.wall_charge_C_m2 == -0.01


def test_fr27_from_structure_names_an_unknown_orient_key() -> None:
    with pytest.raises(InvalidValueError, match="registration"):
        Case.from_structure(
            "2wcd",
            point_group="C7",
            concentration_M=0.1,
            bias_V=0.0,
            orient={"cis_end": "wider", "registration": (1, 2)},
        )


def test_fr27_a_session_stores_in_its_store_not_the_default(tmp_path: Path) -> None:
    session = Session(tmp_path / "held", write=False)
    assert isinstance(session.store, Store)
    assert session.store.root == tmp_path / "held"


def test_fr25_a_relative_input_path_is_read_beside_the_case_file(
    cylindrical_pore_case: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from nanopnp.io.artefact import CaseArtefact

    folder = tmp_path / "case"
    folder.mkdir()
    (folder / "pore.vol").write_bytes((cylindrical_pore_case.parent / "pore.vol").read_bytes())
    text = cylindrical_pore_case.read_text(encoding="utf-8").replace(
        str(cylindrical_pore_case.parent / "pore.vol"), "pore.vol"
    )
    (folder / "case.yaml").write_text(text, encoding="utf-8")
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    monkeypatch.chdir(elsewhere)
    loaded = Case.load(folder / "case.yaml")
    session = Session(tmp_path / "store", write=False)
    unedited = session.run(loaded, upto="mesh")
    edited = session.run(loaded.with_(bias_V=0.07), upto="mesh")
    expected = str((folder / "pore.vol").resolve())
    assert unedited.manifest.inputs["files"]["mesh"]["path"] == expected
    assert edited.manifest.inputs["files"]["mesh"]["path"] == expected
    # The case hash covers the paths as written, so moving a case and its files moves no key.
    assert unedited.manifest.case_hash == CaseArtefact(loaded).hash
    assert loaded.inputs.mesh is not None and loaded.inputs.mesh.path == Path("pore.vol")
    # A path the edit itself names is read beside the case, not in the working directory.
    renamed = folder / "other.vol"
    renamed.write_bytes((folder / "pore.vol").read_bytes())
    moved = session.run(loaded.with_(**{"inputs.mesh.path": "other.vol"}), upto="mesh")
    assert moved.manifest.inputs["files"]["mesh"]["path"] == str(renamed.resolve())


def _with_params(folder: Path) -> Path:
    # The quick-start naming a copy of the shipped parameters by a relative path, twice.
    folder.mkdir()
    (folder / "params.yaml").write_bytes(PARAMETERS.read_bytes())
    raw = yaml.safe_load(QUICKSTART.read_text(encoding="utf-8"))
    raw["electrolyte"]["parameters"] = "params.yaml"
    raw["electrolyte"]["corrections"]["diffusivity"]["model"] = "params.yaml"
    path = folder / "case.yaml"
    path.write_text(yaml.safe_dump(raw, sort_keys=False), encoding="utf-8")
    return path


def test_fr25_a_case_and_its_mapping_name_the_same_input_files(tmp_path: Path) -> None:
    params = _with_params(tmp_path / "params")
    for path in (params, CHARGED):
        mapping = yaml.safe_load(path.read_text(encoding="utf-8"))
        named = input_paths(Case.load(path))
        assert named == input_paths(mapping)
        assert "willems2020_nacl" not in named.values()
    assert input_paths(Case.load(params)) == {
        "electrolyte.parameters": "params.yaml",
        "electrolyte.corrections.diffusivity.model": "params.yaml",
    }
    assert input_paths(Case.load(CHARGED)) == {"structure.source.path": "2wcd-prepared.pdb"}
    # A study's model files are not its inputs.
    study = {
        "schema": SCHEMA,
        "models": {"continuum": "continuum.yaml", "physics": "physics.yaml"},
        "electrolyte": {"parameters": "params.yaml"},
    }
    assert input_paths(study) == {"electrolyte.parameters": "params.yaml"}
    absolute = str(PARAMETERS)
    body = {"electrolyte": {"parameters": "params.yaml"}, "inputs": {"mesh": {"path": absolute}}}
    rebased = rebase_inputs(body, tmp_path / "params")
    assert rebased is body
    assert body["electrolyte"]["parameters"] == str((tmp_path / "params" / "params.yaml").resolve())
    assert body["inputs"]["mesh"]["path"] == absolute


def test_ver124_m_a_cases_text_is_written_only_where_it_is_asked_for(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # A study's text is written as YAML, which took longer than its reading, for its folder alone.
    case = Case.cylinder(concentration_M=0.1, bias_V=0.0, maxh_nm=4.0, wall_h_nm=1.0)
    case = case.with_(bias_V=0.05)  # an edited case keeps no text
    text = case.dumps()
    written: list[Case] = []

    def counted(self: Case) -> str:
        written.append(self)
        return text

    monkeypatch.setattr(Case, "dumps", counted)
    source = case.source
    assert (source.path, source.base, written) == (None, None, [])
    assert (source.text, source.text) == (text, text) and len(written) == 1
