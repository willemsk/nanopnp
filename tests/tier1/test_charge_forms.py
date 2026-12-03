"""A fixed-charge form written in the case at ``inputs.charge.form`` (D4 of WP7.08)."""

from __future__ import annotations

import re
from collections.abc import Iterator
from pathlib import Path

import pytest
from pydantic import ValidationError

from nanopnp.charge.dielectric import load_solid_fraction
from nanopnp.charge.fields import CHARGE_FORMS, FieldDocumentError, load_field
from nanopnp.charge.stage import read_fields
from nanopnp.core import extensions
from nanopnp.core.extensions import ExtensionState
from nanopnp.io.artefact import CaseArtefact
from nanopnp.io.case import SuppliedCharge
from nanopnp.pipeline.case import loads_case, read_case, resolve
from nanopnp.pipeline.registrar import Registrar

EXAMPLES = Path(__file__).resolve().parents[2] / "examples"

FORM = (
    "{name: gaussian_ring, quantity: areal_charge_density, "
    "parameters: {centre_r_nm: 3.0, centre_z_nm: 0.0, width_nm: 0.5, charge_e: -2.0}, "
    "origin_nm: [0.0, -3.0], spacing_nm: [0.05, 0.05], shape: [161, 121], q_net_e: -2.0}"
)

DOCUMENT = """
schema: nanopnp/field/v0.5
name: ring
quantity: areal_charge_density
units: C/m^2
q_net_e: -2.0
provenance: {source: analytic}
form:
  name: gaussian_ring
  parameters: {centre_r_nm: 3.0, centre_z_nm: 0.0, width_nm: 0.5, charge_e: -2.0}
  origin_nm: [0.0, -3.0]
  spacing_nm: [0.05, 0.05]
  shape: [161, 121]
"""

CASE = """
schema: nanopnp/case/v0.8
name: form-probe
geometry:
  pore: {{shape: cylinder, radius_nm: 2}}
  membrane: {{thickness_nm: 6}}
  reservoir: {{radius_nm: 10}}
inputs:
  charge: {charge}
electrolyte:
  species: [{{name: Na+, z: +1}}, {{name: Cl-, z: -1}}]
  concentration_M: 0.1
  parameters: willems2020_nacl
boundary_conditions: {{bias_V: 0.05, ground: cis}}
physics: {{model: pnp-ns, solid_permittivities: {{membrane: 3.2}}}}
numerics: {{mesh: {{maxh_nm: 4, wall_h_nm: 0.35}}}}
"""

EXAMPLE_CASE_HASHES = {
    "02-charged-pore/classical.case.yaml": (
        "d7677d06e6f4c6c02ace60b838607d3315aa551ae40b5d4e2b89f5a245243b0b"
    ),
    "02-charged-pore/epnpns.case.yaml": (
        "c685301f7c9e8afef1a9a937983631856cbb2bfe111a727100594a12b8126144"
    ),
    "03-iv-sweep/charged.case.yaml": (
        "db6d96bee959b14c68ca7dbd1d6bb3ff96c4c103a8c6d424ffbc82446fcfb19a"
    ),
}
"""Each example's case hash as recorded before a form could be written in the case."""


def _ring(r_nm: object, z_nm: object, parameters: object) -> object:
    raise AssertionError("never evaluated")


@pytest.fixture
def installed(monkeypatch: pytest.MonkeyPatch) -> Iterator[str]:
    monkeypatch.setattr(extensions, "_STATE", ExtensionState(list))
    with CHARGE_FORMS.scoped():
        registrar = Registrar("nanopnp-test-forms", "1.0", "e = forms:register")
        registrar.written_for(Registrar.API_VERSION)
        registrar.charge_form("installed-ring", _ring, charge_parameter="charge_e")
        yield "installed-ring"


def _document(directory: Path, form: str) -> Path:
    path = directory / "field.yaml"
    path.write_text(DOCUMENT.replace("gaussian_ring", form), encoding="utf-8")
    return path


def test_if05_a_case_form_reads_the_grid_and_stage_seven_key_of_its_document_twin(
    tmp_path: Path,
) -> None:
    import numpy as np

    path = _document(tmp_path, "gaussian_ring")
    written = read_fields(resolve(loads_case(CASE.format(charge=f"{{form: {FORM}}}"))))
    supplied = read_fields(
        resolve(loads_case(CASE.format(charge=f"{{path: {path}, format: field1}}")))
    )
    assert written.charge is not None
    assert supplied.charge is not None
    assert np.array_equal(written.charge.grid.values, supplied.charge.grid.values)
    assert written.parameters() == supplied.parameters()
    assert "document" not in written.summary()["charge"]


@pytest.mark.parametrize(
    "sources",
    [
        {},
        {"path": "field.yaml", "artefact": "0" * 64},
        {"path": "field.yaml", "form": "FORM"},
        {"path": "field.yaml", "artefact": "0" * 64, "form": "FORM"},
        {"form": "FORM", "format": "field1"},
    ],
    ids=["none", "path-and-artefact", "path-and-form", "all-three", "format-beside-form"],
)
def test_fr27_a_supplied_charge_names_exactly_one_source(sources: dict[str, str]) -> None:
    form = loads_case(CASE.format(charge=f"{{form: {FORM}}}")).inputs.charge
    assert form is not None
    given = {key: form.form if value == "FORM" else value for key, value in sources.items()}
    with pytest.raises(ValidationError, match=re.escape("inputs.charge")):
        SuppliedCharge.model_validate(given)


@pytest.mark.parametrize("example", sorted(EXAMPLE_CASE_HASHES))
def test_ver36_a_charge_supplied_by_path_keeps_its_case_hash(example: str) -> None:
    assert CaseArtefact(read_case(EXAMPLES / example)).hash == EXAMPLE_CASE_HASHES[example]


def test_fr25_a_document_naming_an_installed_form_is_refused_through_load_field(
    installed: str, tmp_path: Path
) -> None:
    with pytest.raises(FieldDocumentError, match=re.escape("inputs.charge.form")):
        load_field(_document(tmp_path, installed))


def test_fr25_a_document_naming_an_installed_form_is_refused_through_load_solid_fraction(
    installed: str, tmp_path: Path
) -> None:
    with pytest.raises(FieldDocumentError, match=re.escape("inputs.charge.form")):
        load_solid_fraction(_document(tmp_path, installed))


def test_fr25_a_document_naming_a_library_form_is_read(installed: str, tmp_path: Path) -> None:
    assert load_field(_document(tmp_path, "gaussian_ring")).document.form is not None
