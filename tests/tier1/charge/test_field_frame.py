"""FR-27, IF-05: a supplied field is in the model frame, and says so."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import pytest
import yaml

from nanopnp.io.case import SuppliedArtefact, SuppliedCharge

FORMS = {
    "charge": {
        "quantity": "areal_charge_density",
        "units": "C/m^2",
        "form": {
            "name": "gaussian_ring",
            "parameters": {
                "centre_r_nm": 2.6,
                "centre_z_nm": 0.0,
                "width_nm": 0.4,
                "charge_e": -6.0,
            },
            "origin_nm": [0.0, -4.0],
            "spacing_nm": [0.05, 0.05],
            "shape": [101, 161],
        },
    },
    "eps_r": {
        "quantity": "solid_fraction",
        "units": "1",
        "form": {
            "name": "uniform",
            "parameters": {"value": 0.5},
            "origin_nm": [0.0, -4.0],
            "spacing_nm": [0.05, 0.05],
            "shape": [101, 161],
        },
    },
}


def _document(tmp_path: Path, key: str, declared: float | None) -> Path:
    header: dict[str, object] = {
        "schema": "nanopnp/field/v0.5",
        "name": f"frame-probe-{key}",
        "provenance": {"source": "analytic"},
        **FORMS[key],
    }
    if declared is not None:
        header["model_frame_centre_z_nm"] = declared
    path = tmp_path / f"{key}.field.yaml"
    path.write_text(yaml.safe_dump(header, sort_keys=False), encoding="utf-8")
    return path


def _resolved(key: str, path: Path, *, centre_z_nm: float, generates_mesh: bool) -> object:
    kind = SuppliedCharge if key == "charge" else SuppliedArtefact
    supplied = kind(path=path, format="field1")
    return SimpleNamespace(
        charge=supplied if key == "charge" else None,
        eps_r=supplied if key == "eps_r" else None,
        generates_mesh=generates_mesh,
        membrane=SimpleNamespace(centre_z_nm=centre_z_nm),
    )


def test_fr27_a_field_document_declares_its_model_frame(tmp_path: Path) -> None:
    from nanopnp.charge.fields import load_document

    assert load_document(_document(tmp_path, "charge", 2.5)).model_frame_centre_z_nm == 2.5
    assert load_document(_document(tmp_path, "eps_r", None)).model_frame_centre_z_nm is None


@pytest.mark.parametrize("key", ["charge", "eps_r"])
def test_fr27_a_field_declaring_another_frame_than_a_generated_mesh_is_refused(
    tmp_path: Path, key: str
) -> None:
    from nanopnp.charge.fields import FieldDocumentError
    from nanopnp.charge.stage import read_fields

    path = _document(tmp_path, key, 0.0)
    with pytest.raises(FieldDocumentError) as raised:
        read_fields(_resolved(key, path, centre_z_nm=2.0, generates_mesh=True))  # type: ignore[arg-type]
    assert str(raised.value) == (
        f"inputs.{key} declares model_frame_centre_z_nm 0 nm, and geometry.membrane.centre_z_nm "
        "is 2 nm. The field was written in another model frame than the mesh stage 5 "
        "generates. Every feature then sits +2 nm along z from where it was written. Export "
        "the field from this case, or correct the declaration."
    )
    assert raised.value.rule == ("§5.3.1",)


@pytest.mark.parametrize("key", ["charge", "eps_r"])
def test_fr27_a_matching_undeclared_or_supplied_mesh_frame_is_read(
    tmp_path: Path, key: str
) -> None:
    from nanopnp.charge.stage import read_fields

    for declared, generates_mesh in ((2.0, True), (None, True), (0.0, False)):
        path = _document(tmp_path, key, declared)
        fields = read_fields(
            _resolved(key, path, centre_z_nm=2.0, generates_mesh=generates_mesh)  # type: ignore[arg-type]
        )
        read = fields.charge if key == "charge" else fields.eps_r
        assert read is not None
        assert read.document.model_frame_centre_z_nm == declared


def test_fr27_stage_7_declares_the_frame_its_lattice_was_exported_in(tmp_path: Path) -> None:
    import numpy as np

    from nanopnp.charge.fields import load_document
    from nanopnp.charge.stage import write_field_document
    from nanopnp.density.grid import RadialGrid

    grid = RadialGrid.from_axes(
        np.linspace(0.0, 1.0, 11), np.linspace(-1.0, 1.0, 21), np.zeros((21, 11))
    )
    atoms = SimpleNamespace(count=1, frames=1, shift_z_nm=1.5, q_net_e=lambda: 0.0)
    lattice = SimpleNamespace(grid=grid, atoms=atoms, spacing_nm=0.1)
    data = tmp_path / "charge.npz"
    data.write_bytes(b"probe")
    path = write_field_document(lattice, data, tmp_path / "charge.field.yaml")  # type: ignore[arg-type]
    assert load_document(path).model_frame_centre_z_nm == 1.5


@pytest.mark.parametrize("key", ["charge", "eps_r"])
def test_fr27_a_field_beside_a_stored_generated_mesh_is_checked_against_its_region(
    tmp_path: Path, key: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    from nanopnp.charge.fields import FieldDocumentError
    from nanopnp.charge.stage import resolved as fields_read
    from nanopnp.geometry.region import RegionRecord

    region = RegionRecord.model_construct(membrane=SimpleNamespace(centre_z_nm=2.0))
    monkeypatch.setattr(fields_read, "read_region", lambda _path: region)
    store = SimpleNamespace(
        root=tmp_path, get=lambda _schema, _hash: SimpleNamespace(payload={"region": "r"})
    )
    mesh = SimpleNamespace(inputs={"region": "b" * 64})

    def resolved(path: Path) -> object:
        probe = _resolved(key, path, centre_z_nm=0.0, generates_mesh=False)
        probe.mesh = SimpleNamespace(artefact="a" * 64)  # type: ignore[attr-defined]
        return probe

    wrong = resolved(_document(tmp_path, key, 0.0))
    with pytest.raises(FieldDocumentError, match=r"\+2 nm along z"):
        fields_read.check_stored_frame(wrong, fields_read.read_fields(wrong), mesh, store)  # type: ignore[arg-type]
    right = resolved(_document(tmp_path, key, 2.0))
    fields_read.check_stored_frame(right, fields_read.read_fields(right), mesh, store)  # type: ignore[arg-type]
