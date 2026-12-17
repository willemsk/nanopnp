"""VER-25 and VER-29: stage 7 as a stage — invocable, cancellable, keyed."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from nanopnp import Case, Session
from nanopnp.charge.stage import FieldStage
from nanopnp.core.errors import UnknownNameError
from nanopnp.core.stages import CancelFlag, Cancelled, create, describe
from nanopnp.io.artefact import CASE_SCHEMA, StageInputs
from nanopnp.io.case import UnsupportedCaseSection
from nanopnp.io.store import Store
from nanopnp.mesh.adapter import from_ngsolve, write_msh41
from nanopnp.pipeline.case import loads_case, resolve
from nanopnp.pipeline.run import stage_inputs

RING = "{centre_r_nm: 2.0, centre_z_nm: 4.0, width_nm: 0.3, charge_e: -12.0}"
"""The Tier-1 ring of ``test_charge_fields``: 0.3 nm wide, so that a mesh this
file can afford in seconds resolves it. The reference 0.085 nm is Tier 2."""

FIELD_DOCUMENT = f"""
schema: nanopnp/field/v0.5
name: ring
quantity: areal_charge_density
units: C/m^2
q_net_e: -12.0
provenance: {{source: analytic}}
form:
  name: gaussian_ring
  parameters: {RING}
  origin_nm: [0.0, 0.0]
  spacing_nm: [0.01, 0.01]
  shape: [500, 900]
"""


@pytest.fixture(scope="module")
def mesh_file(tmp_path_factory: pytest.TempPathFactory) -> Path:
    import netgen.occ as occ
    import ngsolve as ngs

    face = occ.Rectangle(6.0, 10.0).Face()
    face.name = "electrolyte"
    face.edges.Min(occ.X).name = "axis"
    face.edges.Max(occ.X).name = "wall"
    face.edges.Min(occ.Y).name = "trans"
    face.edges.Max(occ.Y).name = "cis"
    generated = ngs.Mesh(occ.OCCGeometry(face, dim=2).GenerateMesh(maxh=0.15))
    directory = tmp_path_factory.mktemp("mesh")
    return write_msh41(from_ngsolve(generated), directory / "box.msh")


@pytest.fixture(scope="module")
def field_document(tmp_path_factory: pytest.TempPathFactory) -> Path:
    path = tmp_path_factory.mktemp("field") / "ring.yaml"
    path.write_text(FIELD_DOCUMENT, encoding="utf-8")
    return path


def case_text(mesh_path: Path, field_path: Path | None, *, order: str = "P2") -> str:
    charge = "" if field_path is None else f"\n  charge: {{path: {field_path}, format: field1}}"
    return f"""
schema: {CASE_SCHEMA}
name: field-probe
inputs:
  mesh: {{path: {mesh_path}, format: gmsh}}{charge}
electrolyte:
  species: [{{name: Na+, z: +1}}, {{name: Cl-, z: -1}}]
  concentration_M: 1.0
  parameters: willems2020_nacl
boundary_conditions: {{bias_V: 0.1, ground: cis}}
physics: {{model: pnp-ns}}
numerics: {{continuation: none, elements: {{phi: {order}, c: {order}}}}}
"""


def _inputs(mesh_path: Path, field_path: Path, store: Path, *, order: str = "P2") -> StageInputs:
    case = loads_case(case_text(mesh_path, field_path, order=order))
    return stage_inputs(case, "charge", store=Store(store))


def test_ver25_the_field_stage_is_stage_seven_and_describes_itself() -> None:
    stage = create("charge")
    assert isinstance(stage, FieldStage)
    assert stage.describe() == describe("charge")
    assert stage.describe().number == 7


def test_ver25_a_case_supplying_no_field_is_refused_naming_the_stage(mesh_file: Path) -> None:
    with pytest.raises(
        UnsupportedCaseSection, match=re.escape("neither inputs.charge nor inputs.eps_r")
    ):
        FieldStage().run(StageInputs(resolved=resolve(loads_case(case_text(mesh_file, None)))))


# FR-27
def test_ver25_the_field_stage_reports_progress_ending_at_one(
    mesh_file: Path, field_document: Path, tmp_path: Path
) -> None:
    seen: list[float] = []
    stage = FieldStage(workspace=tmp_path / "work")
    artefact = stage.run(
        _inputs(mesh_file, field_document, tmp_path / "store"),
        progress=lambda fraction, message: seen.append(fraction),
    )
    assert seen == sorted(seen)
    assert seen[0] == 0.0
    assert seen[-1] == 1.0
    assert artefact.schema == stage.describe().artefact_schema
    assert artefact.hash
    # The archival copy is written in the canonical SI unit, so that reading it
    # back needs no header (section 5.3.2).
    assert sorted(path.name for path in (tmp_path / "work").iterdir()) == ["charge.npz"]


def test_ver25_a_cancelled_field_stage_writes_nothing(
    mesh_file: Path, field_document: Path, tmp_path: Path
) -> None:
    flag = CancelFlag()
    flag.cancel()
    with pytest.raises(Cancelled):
        FieldStage(workspace=tmp_path / "work").run(
            _inputs(mesh_file, field_document, tmp_path / "store"), cancel=flag
        )
    assert not (tmp_path / "work").exists()


def test_ver29_the_artefact_carries_the_conservation_it_was_gated_on(
    mesh_file: Path, field_document: Path, tmp_path: Path
) -> None:
    stage = FieldStage(workspace=tmp_path / "work")
    artefact = stage.run(_inputs(mesh_file, field_document, tmp_path / "store"))
    recorded = artefact.summary["charge"]["conservation"]
    assert recorded["q_net_e"] == pytest.approx(-12.0)
    # Absolute: the legs are signed, and a field that lost half its charge would
    # satisfy a bare ``< tolerance`` by being negative enough.
    assert abs(recorded["producer"]["relative_error"]) < recorded["producer"]["tolerance"]
    assert abs(recorded["consumer"]["relative_error"]) < recorded["consumer"]["tolerance"]
    assert recorded["interpolation"] == "bilinear"


def test_ver25_the_artefact_key_is_the_field_contents_and_not_its_path(
    mesh_file: Path, field_document: Path, tmp_path: Path
) -> None:
    stage = FieldStage(workspace=tmp_path / "work")
    inputs = _inputs(mesh_file, field_document, tmp_path / "store")
    assert stage.key(inputs).hash == stage.run(inputs).hash

    moved = tmp_path / "renamed.yaml"
    moved.write_text(field_document.read_text(encoding="utf-8"), encoding="utf-8")
    assert stage.key(_inputs(mesh_file, moved, tmp_path / "store")).hash == stage.key(inputs).hash


def test_ver29_the_artefact_key_moves_with_the_order_its_gates_integrate_at(
    mesh_file: Path, field_document: Path, tmp_path: Path
) -> None:
    stage = FieldStage(workspace=tmp_path / "work", overwrite_workspace=True)
    second = stage.run(_inputs(mesh_file, field_document, tmp_path / "store"))
    third = stage.key(_inputs(mesh_file, field_document, tmp_path / "store", order="P3"))
    assert third.hash != second.hash
    assert (
        third.hash
        == stage.run(_inputs(mesh_file, field_document, tmp_path / "store", order="P3")).hash
    )


def test_val03_case_identity_carries_the_supplied_field_contents(
    mesh_file: Path, field_document: Path, tmp_path: Path
) -> None:
    from nanopnp.core.hashing import content_hash
    from nanopnp.pipeline.case import resolve
    from nanopnp.validation.comsol import (
        CASE_IDENTITY_SCHEMA,
        DISCRETISATION_KEYS,
        MODEL_OPTION_DISCRETISATION_KEYS,
        case_identity,
    )

    def identity(field: Path | None) -> str:
        return case_identity(resolve(loads_case(case_text(mesh_file, field))))

    halved = tmp_path / "halved.yaml"
    halved.write_text(
        FIELD_DOCUMENT.replace("charge_e: -12.0", "charge_e: -6.0").replace(
            "q_net_e: -12.0", "q_net_e: -6.0"
        ),
        encoding="utf-8",
    )
    moved = tmp_path / "moved.yaml"
    moved.write_text(field_document.read_text(encoding="utf-8"), encoding="utf-8")
    assert identity(halved) != identity(field_document)
    assert identity(moved) == identity(field_document)

    provenance = resolve(loads_case(case_text(mesh_file, None))).solve_provenance
    record = {key: value for key, value in provenance.items() if key not in DISCRETISATION_KEYS}
    record["model_options"] = {
        key: value
        for key, value in sorted(provenance["model_options"].items())
        if key not in MODEL_OPTION_DISCRETISATION_KEYS
    }
    assert identity(None) == content_hash(CASE_IDENTITY_SCHEMA, record)


PRODUCER_ATOMS_A: tuple[tuple[str, float, float, float, float, float], ...] = (
    # name, x, y, z (Å), charge (e), radius (Å): six atoms inside the membrane of
    # the pore below (r in 2.0-10 nm, |z| < 3 nm), summing to -1 e.
    ("N", 30.0, 5.0, -10.0, -0.5, 1.85),
    ("CA", -35.0, 20.0, 5.0, -0.5, 2.275),
    ("C", 0.0, 45.0, 12.0, 0.25, 2.0),
    ("O", 40.0, -30.0, -15.0, -0.25, 1.7),
    ("CB", 25.0, 25.0, 0.0, 0.5, 2.175),
    ("CG", -50.0, -10.0, 18.0, -0.5, 2.175),
)
"""The supplied PQR's atoms: off-axis, of CHARMM-like radii, all in a solid."""


def _pqr_text() -> str:
    lines = []
    for serial, (name, x, y, z, charge, radius) in enumerate(PRODUCER_ATOMS_A, start=1):
        lines.append(
            f"ATOM  {serial:5d} {name:<4} GLU A  18    {x:8.3f}{y:8.3f}{z:8.3f}"
            f" {charge:7.4f} {radius:6.4f}"
        )
    return "\n".join(lines) + "\n"


PRODUCER_CASE = (
    f"schema: {CASE_SCHEMA}\n"
    """name: producer-probe
inputs:
  mesh: {{path: {mesh}, format: vol, groups: {{default: interface}}}}
  pqr: {{path: {pqr}, format: pqr}}
electrolyte:
  species: [{{name: Na+, z: +1}}, {{name: Cl-, z: -1}}]
  concentration_M: 0.1
  parameters: willems2020_nacl
  corrections:
    diffusivity:  {{model: none}}
    mobility:     {{model: none}}
    viscosity:    {{model: none}}
    permittivity: {{model: none}}
    density:      {{model: none}}
    steric:       {{model: none}}
boundary_conditions: {{bias_V: 0.02, ground: cis}}
physics:
  model: pnp
  flow: false
  variable_density: false
  inertia: false
  solid_permittivities: {{membrane: 3.2}}
numerics: {{continuation: none, elements: {{phi: {order}, c: {order}}}}}
outputs: [current, fields]
"""
)


@pytest.fixture(scope="module")
def producer_files(tmp_path_factory: pytest.TempPathFactory) -> tuple[Path, Path]:
    from nanopnp.geometry.pore import CylinderPore
    from nanopnp.mesh.primitives import mesh_cylinder_pore

    work = tmp_path_factory.mktemp("producer")
    mesh = work / "pore.vol"
    mesh_cylinder_pore(
        CylinderPore(
            pore_radius_nm=2.0,
            membrane_thickness_nm=6.0,
            reservoir_radius_nm=10.0,
        ),
        maxh_nm=0.5,
        wall_h_nm=0.5,
    ).ngmesh.Save(str(mesh))
    pqr = work / "atoms.pqr"
    pqr.write_text(_pqr_text(), encoding="utf-8")
    return mesh, pqr


def _producer_case(files: tuple[Path, Path], directory: Path, *, order: str = "P2") -> Path:
    mesh, pqr = files
    path = directory / f"producer-{order}.case.yaml"
    path.write_text(PRODUCER_CASE.format(mesh=mesh, pqr=pqr, order=order), encoding="utf-8")
    return path


@pytest.fixture(scope="module")
def produced(producer_files: tuple[Path, Path], tmp_path_factory: pytest.TempPathFactory):
    from nanopnp.io.store import Store

    work = tmp_path_factory.mktemp("produced")
    store = Store(work / "store")
    case = _producer_case(producer_files, work)
    return case, store, Session(store, write=False).run(Case.load(case), upto="charge")


def test_ver01_the_producer_stage_deposits_keys_and_records_its_report(produced) -> None:
    from nanopnp.core.constants import ELEMENTARY_CHARGE
    from nanopnp.io.artefact import CHARGE_GRID_SCHEMA

    case, store, result = produced
    assert [record.name for record in result.stages][-3:] == ["protonation", "mesh", "charge"]
    stage7 = result.artefacts["charge"]
    assert set(stage7.inputs) == {"mesh", "protonation", "charge_grid"}
    assert stage7.inputs["protonation"] == result.artefacts["protonation"].hash
    fields = stage7.parameters["fields"]
    gates = stage7.parameters["gates"]
    assert fields["charge"] == {  # type: ignore[index]
        "source": "deposited",
        "order": 2,
        "kernel": "azimuthal-mean-3d-gaussian/v1",
    }
    assert gates["planes"] == 12  # type: ignore[index]
    assert gates["plane_smoothing_nm"] == 0.5  # type: ignore[index]
    assert set(stage7.payload) == {"charge", "charge_document", "deposit"}
    lattice = store.get(CHARGE_GRID_SCHEMA, stage7.inputs["charge_grid"])
    assert lattice is not None
    assert lattice.inputs == {"protonation": stage7.inputs["protonation"]}

    record = stage7.summary["charge"]
    conservation = record["conservation"]  # type: ignore[index]
    assert record["q_net_e"] == pytest.approx(-1.0, abs=1e-12)  # type: ignore[index]
    assert abs(conservation["producer"]["relative_error"]) < 1e-12  # type: ignore[index]
    assert abs(conservation["consumer"]["relative_error"]) < 1e-12  # type: ignore[index]
    plane = conservation["per_plane"]  # type: ignore[index]
    assert plane["grid_worst_relative_error"] < 1e-12
    assert plane["mesh_worst_relative_error"] < 1e-3
    assert record["solid_share"]["solid_share"] == 1.0  # type: ignore[index]
    assert record["material_charge_e"]["membrane"] == pytest.approx(-1.0)  # type: ignore[index]
    group = result.manifest.charge
    assert group["charge"]["conservation"] == conservation  # type: ignore[index]
    assert group["protonation"]["source"] == "inputs.pqr"  # type: ignore[index]
    stage = FieldStage()
    upstream = {name: result.artefacts[name] for name in ("mesh", "protonation")}
    from nanopnp.pipeline.case import load_case

    key = stage.key(StageInputs(resolved=resolve(load_case(case)), upstream=upstream))
    assert key.hash == stage7.hash
    assert record["lattice"]["q_net_e"] * ELEMENTARY_CHARGE == pytest.approx(  # type: ignore[index]
        -ELEMENTARY_CHARGE
    )


def test_ver01_a_new_element_order_redeposits_without_resumming(
    produced, producer_files: tuple[Path, Path], tmp_path: Path
) -> None:

    _, store, first = produced
    case = _producer_case(producer_files, tmp_path, order="P3")
    again = Session(store, write=False).run(Case.load(case), upto="charge")
    stage7 = again.artefacts["charge"]
    assert stage7.inputs["charge_grid"] == first.artefacts["charge"].inputs["charge_grid"]
    assert stage7.hash != first.artefacts["charge"].hash
    assert stage7.summary["charge"]["lattice"]["cached"] is True  # type: ignore[index]
    assert stage7.summary["charge"]["order"] == 3  # type: ignore[index]


# IF-05
def test_ver29_the_export_reads_back_through_inputs_charge_to_the_same_digest(
    produced, tmp_path: Path
) -> None:
    from nanopnp.charge.fields import load_field
    from nanopnp.charge.stage import export_charge
    from nanopnp.density.grid import read_grid, writable_formats

    _, _, result = produced
    stage7 = result.artefacts["charge"]
    written = export_charge(stage7, tmp_path / "exported.yaml")
    assert [path.name for path in written] == ["exported.npz", "exported.yaml"]
    field = load_field(tmp_path / "exported.yaml")
    stored = read_grid(stage7.payload["charge"], format="npz")
    assert field.grid.digest() == stored.digest()
    assert field.document.q_net_e == pytest.approx(-1.0, abs=1e-12)
    assert field.document.axis_cutoff_nm == 0.01
    assert field.planar_integral_C() / 1.602176634e-19 == pytest.approx(-1.0, abs=1e-12)
    if "dx" in writable_formats():
        (dx,) = export_charge(stage7, tmp_path / "exported.dx")
        assert read_grid(dx).shape == stored.shape


def test_ver29_a_producer_case_handed_no_stage_7_artefact_is_refused_naming_it(
    produced,
) -> None:
    from nanopnp.pipeline.case import load_case
    from nanopnp.solve.stage import SolveStage

    case, store, _ = produced
    handed = Session(store, write=False).inputs(Case.load(case), "solve").upstream
    upstream = {name: artefact for name, artefact in handed.items() if name != "charge"}
    with pytest.raises(UnknownNameError, match="stage 7 \\('charge'\\)"):
        SolveStage().key(StageInputs(resolved=resolve(load_case(case)), upstream=upstream))


class _CancelOnCall:
    def __init__(self, at: int) -> None:
        self.at = at
        self.asked = 0

    def cancelled(self) -> bool:
        self.asked += 1
        return self.asked >= self.at


@pytest.mark.parametrize(
    ("at", "where"),
    [
        (1, "reading the fields"),
        # The frame check before the sum: a misplaced structure is refused before
        # it pays for every frame's kernel sum.
        (2, "the solid-share gate"),
        (3, "summing the kernel of frame 0"),
        (4, "locating the lattice"),
        (5, "the projection onto the mesh"),
        (6, "the conservation gates"),
        (7, "writing the deposit"),
    ],
)
def test_ver25_the_producer_stage_cancels_between_frames_and_before_each_gate(
    produced, tmp_path: Path, at: int, where: str
) -> None:
    from nanopnp.pipeline.case import load_case

    case, _, result = produced
    upstream = {name: result.artefacts[name] for name in ("mesh", "protonation")}
    work = tmp_path / "work"
    with pytest.raises(Cancelled, match=re.escape(where)):
        FieldStage(workspace=work).run(
            StageInputs(resolved=resolve(load_case(case)), upstream=upstream),
            cancel=_CancelOnCall(at),
        )
    assert not (work / "deposit.npz").exists()


def test_ver29_a_charged_walk_solves_and_exports_the_deposited_charge(
    producer_files: tuple[Path, Path], tmp_path: Path
) -> None:
    from nanopnp.io.store import Store

    case = _producer_case(producer_files, tmp_path)
    result = Session(Store(tmp_path / "store"), workspace=tmp_path / "work").run(Case.load(case))
    assert [record.name for record in result.stages][-5:] == [
        "charge",
        "materials",
        "solve",
        "qoi",
        "report",
    ]
    assert result.artefacts["solve"].inputs["charge"] == result.artefacts["charge"].hash
    fields = result.artefacts["solve"].summary["fields"]
    assert fields["charge"]["source"] == "deposited"  # type: ignore[index]
    attributes = result.artefacts["report"].summary["files"]["attributes"]  # type: ignore[index]
    assert any("rho_fixed_C_m3" in names for names in attributes.values())
    assert result.quantities["currents_A"]
