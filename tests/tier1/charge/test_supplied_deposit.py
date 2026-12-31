"""VER-155 — a supplied charge map handed to the mesh cell by cell (QR-03, PHY-19)."""

from __future__ import annotations

import math
from dataclasses import replace
from pathlib import Path

import ngsolve as ngs
import numpy as np
import pytest
import yaml

from nanopnp import Case, Session
from nanopnp.charge.fields import (
    CONSERVATION_TOL,
    PLANE_SMOOTHING_NM,
    ChargeField,
    ChargeFieldError,
    check_conservation,
    conservation,
    default_planes,
    load_field,
    placed_conservation,
)
from nanopnp.charge.kernel import SourceAtoms, sum_kernel
from nanopnp.charge.stage import FieldStage, fixed_charge_density, place, read_fields
from nanopnp.core.constants import ELEMENTARY_CHARGE
from nanopnp.core.errors import ComputedValueError
from nanopnp.core.typing import Expression, Mesh
from nanopnp.density.grid import RadialGrid, write_grid
from nanopnp.io.artefact import CASE_SCHEMA, CaseArtefact
from nanopnp.io.case import CaseDocument, dumps_case
from nanopnp.io.store import Store
from nanopnp.mesh.adapter import MeshData, to_ngsolve, write_msh41
from nanopnp.numerics.measures import AXISYMMETRIC
from nanopnp.physics.coefficients import SATURATED_WALL_DISTANCE_NM
from nanopnp.pipeline.case import loads_case, resolve
from nanopnp.pipeline.run import stage_inputs
from nanopnp.post.deployed import deployed_coefficient
from nanopnp.solve.state import single_rung
from nanopnp.validation.runs import reopen
from tests.tier1.charge.test_charge_deposit import _atoms, _mesh

FINE_NM = 0.005
COARSE_NM = 0.02
Q_NET_E = -1.25
PLANES = 12
NO_FLOW = ("flow", "variable_density", "inertia")
ORDER = AXISYMMETRIC.element_order

FORM = {
    "name": "gaussian_ring",
    "quantity": "areal_charge_density",
    "parameters": {"centre_r_nm": 2.0, "centre_z_nm": 0.0, "width_nm": 0.1, "charge_e": -3.0},
    "origin_nm": [0.0, -2.0],
    "spacing_nm": [0.02, 0.02],
    "shape": [201, 201],
    "q_net_e": -3.0,
}


def _shared(grid: RadialGrid) -> RadialGrid:
    # Each fine node's charge split between the four coarse nodes round it, which keeps the
    # whole charge and its first moments: what a map file holds.
    step = round(COARSE_NM / FINE_NM)
    mass = np.outer(grid.trapezium_weights("z"), grid.trapezium_weights("r")) * grid.values
    # Padded so that both axes end, and the heights start, on a coarse node.
    first = round(grid.z_nm[0] / FINE_NM)
    below = first % step
    above = -(below + mass.shape[0] - 1) % step
    beyond = -(mass.shape[1] - 1) % step
    mass = np.pad(mass, ((below, above), (0, beyond)))

    def split(count: int) -> np.ndarray:
        fine = np.arange(count) / step
        coarse = np.arange((count - 1) // step + 1)
        return np.maximum(0.0, 1.0 - np.abs(fine[:, None] - coarse[None, :]))

    shared = split(mass.shape[0]).T @ mass @ split(mass.shape[1])
    held = RadialGrid(
        origin_nm=(0.0, (first - below) * FINE_NM),
        spacing_nm=(COARSE_NM, COARSE_NM),
        values=np.zeros_like(shared),
    )
    weights = np.outer(held.trapezium_weights("z"), held.trapezium_weights("r"))
    return replace(held, values=shared / weights)


def _write(directory: Path, grid: RadialGrid, name: str = "map", **header: object) -> Path:
    data = write_grid(grid, directory / f"{name}.npz", format="npz")
    document = {
        "schema": "nanopnp/field/v0.5",
        "name": name,
        "quantity": "areal_charge_density",
        "units": "C/m^2",
        "q_net_e": Q_NET_E,
        "provenance": {"source": "a test's five atoms"},
        "data": {"path": data.name, "format": "npz"},
        **header,
    }
    path = directory / f"{name}.yaml"
    path.write_text(yaml.safe_dump(document), encoding="utf-8")
    return path


@pytest.fixture(scope="module")
def atoms() -> SourceAtoms:
    # As test_charge_deposit's `several`: one on the axis, each narrower than a cell of the mesh.
    return _atoms(
        [0.0, 0.6, 1.5, 2.2, 3.9],
        [0.1, -0.4, 0.3, 1.1, -1.2],
        [0.05, 0.1, 0.0112, 0.085, 0.11],
        [1.0, -2.0, 0.5, -1.0, 0.25],
    )


@pytest.fixture(scope="module")
def grid(atoms: SourceAtoms) -> RadialGrid:
    fine = sum_kernel(atoms, FINE_NM).grid
    shared = _shared(fine)
    assert shared.planar_integral() == pytest.approx(fine.planar_integral(), rel=1e-12)
    return shared


@pytest.fixture(scope="module")
def data() -> MeshData:
    return _mesh(protein=False).renamed(materials={"water": "electrolyte"})


@pytest.fixture(scope="module")
def mesh(data: MeshData) -> Mesh:
    return to_ngsolve(data)


@pytest.fixture(scope="module")
def files(tmp_path_factory: pytest.TempPathFactory, data: MeshData, grid: RadialGrid) -> Path:
    directory = tmp_path_factory.mktemp("supplied")
    write_msh41(data, directory / "box.msh")
    _write(directory, grid)
    return directory


@pytest.fixture(scope="module")
def supplied(files: Path) -> ChargeField:
    return replace(load_field(files / "map.yaml"), deposit=True)


def _case(files: Path, charge: dict[str, object]) -> CaseDocument:
    return loads_case(
        yaml.safe_dump(
            {
                "schema": CASE_SCHEMA,
                "name": "supplied-deposit",
                "inputs": {"mesh": {"path": str(files / "box.msh"), "format": "gmsh"}}
                | {"charge": charge},
                "electrolyte": {
                    "species": [{"name": "Na+", "z": 1}, {"name": "Cl-", "z": -1}],
                    "concentration_M": 1.0,
                    "parameters": "willems2020_nacl",
                },
                "boundary_conditions": {"bias_V": 0.05, "ground": "cis"},
                "physics": {"model": "poisson"} | dict.fromkeys(NO_FLOW, False),
                "numerics": {"continuation": "none"},
                "outputs": ["fields"],
            }
        )
    )


def _file(files: Path, name: str = "map", **more: object) -> dict[str, object]:
    return {"path": str(files / f"{name}.yaml"), "format": "field1", **more}


def _on_mesh_C(density: Expression, mesh: Mesh, weight: Expression = 1.0) -> float:
    integral = ngs.Integrate(density * weight * ngs.x, mesh, order=12)
    return float(2.0 * math.pi * 1e-27 * integral)


def _samples(density: Expression, mesh: Mesh) -> np.ndarray:
    points = np.random.default_rng(5).uniform((0.01, -2.4), (4.9, 2.4), size=(4000, 2))
    return np.asarray(density(mesh(points[:, 0], points[:, 1]))).reshape(-1)


def _same(found: np.ndarray, expected: np.ndarray) -> None:
    largest = np.max(np.abs(expected))
    assert largest > 0.0
    assert np.max(np.abs(found - expected)) <= 1e-12 * largest


def test_ver155_sampled_the_map_is_refused_and_the_refusal_names_the_setting(
    supplied: ChargeField, mesh: Mesh
) -> None:
    sampled = replace(supplied, deposit=False)
    with pytest.raises(ChargeFieldError, match="under-resolves") as refused:
        check_conservation(conservation(sampled, mesh, AXISYMMETRIC))
    assert "Set inputs.charge.deposit: true" in str(refused.value)


def test_ver155_deposited_the_mesh_holds_the_maps_whole_charge(
    supplied: ChargeField, mesh: Mesh
) -> None:
    held = _on_mesh_C(place(supplied, mesh, ORDER).volume_density_C_m3(), mesh)
    assert held == pytest.approx(supplied.planar_integral_C(), rel=1e-12)
    assert held == pytest.approx(Q_NET_E * ELEMENTARY_CHARGE, rel=1e-6)


def test_ver155_the_charge_below_each_height_is_the_atoms(
    supplied: ChargeField, mesh: Mesh, atoms: SourceAtoms
) -> None:
    # Against the atoms in closed form, which neither the map nor the mesh had a part in: a map
    # turned end for end, or placed a cell off, conserves its whole charge.
    planes = default_planes(supplied)
    assert len(planes) == PLANES
    density = place(supplied, mesh, ORDER).volume_density_C_m3()
    exact = atoms.cumulative_e(planes, smoothing_nm=PLANE_SMOOTHING_NM)
    for plane, below_e in zip(planes, exact, strict=True):
        weight = 0.5 * (1.0 - ngs.erf((ngs.y - plane) / PLANE_SMOOTHING_NM))
        found_e = _on_mesh_C(density, mesh, weight) / ELEMENTARY_CHARGE
        assert abs(found_e - below_e) < CONSERVATION_TOL * abs(Q_NET_E), plane
    report = check_conservation(placed_conservation(supplied, density, mesh, AXISYMMETRIC))
    assert report.worst_plane[1] < CONSERVATION_TOL
    assert report.summary()["interpolation"] == "deposited"


def test_ver155_an_areal_and_a_volume_map_of_one_charge_give_one_field(
    supplied: ChargeField, mesh: Mesh, tmp_path: Path
) -> None:
    # Nothing on the axis, where a volume density stands for no charge.
    areal = supplied.grid.values.copy()
    areal[:, 0] = 0.0
    volume = np.zeros_like(areal)
    volume[:, 1:] = areal[:, 1:] / (2.0 * np.pi * supplied.grid.r_nm[1:] * 1e-9)
    one = load_field(_write(tmp_path, replace(supplied.grid, values=areal), "areal"))
    other = load_field(
        _write(
            tmp_path,
            replace(supplied.grid, values=volume),
            "volume",
            quantity="volume_charge_density",
            units="C/m^3",
        )
    )
    fields = [
        _samples(place(field, mesh, ORDER).volume_density_C_m3(), mesh) for field in (one, other)
    ]
    _same(fields[1], fields[0])


def test_ver155_a_form_written_in_the_case_is_deposited_as_a_file_is(
    files: Path, mesh: Mesh, tmp_path: Path
) -> None:
    form = read_fields(resolve(_case(files, {"form": FORM, "deposit": True}))).charge
    assert isinstance(form, ChargeField) and form.deposit
    path = _write(tmp_path, form.grid, "ring", q_net_e=-3.0)
    file = read_fields(resolve(_case(files, _file(tmp_path, "ring", deposit=True)))).charge
    assert path.is_file() and isinstance(file, ChargeField) and file.deposit
    _same(
        _samples(place(form, mesh, ORDER).volume_density_C_m3(), mesh),
        _samples(place(file, mesh, ORDER).volume_density_C_m3(), mesh),
    )


def test_ver155_the_solve_the_restored_state_the_export_and_the_map_read_one_field(
    files: Path, supplied: ChargeField, tmp_path: Path
) -> None:
    # A reader left behind samples the map, whose charge on this mesh is another one.
    document = _case(files, _file(files, deposit=True))
    store = Store(tmp_path / "store")
    result = Session(store, workspace=tmp_path / "work").run(Case.loads(dumps_case(document)))
    recorded = result.artefacts["charge"].summary["charge"]["conservation"]  # type: ignore[index]
    assert recorded["interpolation"] == "deposited"

    run = reopen(result.directory, store=store)
    solution, resolved = run.solution, run.resolved
    mesh = solution.space.mesh
    expected = _samples(place(supplied, mesh, ORDER).volume_density_C_m3(), mesh)
    scale = solution.model.scales.charge_density_C_m3
    assert solution.fixed_charge is not None
    _same(_samples(solution.fixed_charge.density, mesh) * scale, expected)

    read = read_fields(resolved)
    exported = fixed_charge_density(resolved, read, None, mesh)
    assert exported is not None
    _same(_samples(exported, mesh), expected)
    drawn = deployed_coefficient(resolved, result.artefacts.get("mesh"), None, "charge")
    _same(_samples(drawn.coefficient, drawn.mesh), expected)
    # Before it is on the mesh, the map is no charge that a solve may take.
    with pytest.raises(ComputedValueError, match="not on the mesh yet"):
        single_rung(resolved, mesh, AXISYMMETRIC, SATURATED_WALL_DISTANCE_NM, read)


def test_ver155_a_declared_charge_that_the_map_does_not_hold_is_refused(
    grid: RadialGrid, mesh: Mesh, tmp_path: Path
) -> None:
    field = replace(load_field(_write(tmp_path, grid, q_net_e=-1.3)), deposit=True)
    density = place(field, mesh, ORDER).volume_density_C_m3()
    with pytest.raises(ChargeFieldError, match="producer leg"):
        check_conservation(placed_conservation(field, density, mesh, AXISYMMETRIC))


def test_ver155_charge_outside_the_mesh_is_refused(supplied: ChargeField) -> None:
    narrow = to_ngsolve(_mesh(protein=False, r_max=3.0))
    with pytest.raises(ChargeFieldError, match="falls on no element"):
        place(supplied, narrow, ORDER)


def test_ver155_charge_near_the_axis_is_kept_whatever_the_headers_cut_off(
    files: Path, grid: RadialGrid, mesh: Mesh, tmp_path: Path
) -> None:
    keys, sampled = set(), set()
    for name, cutoff in (("narrow", 0.05), ("wide", 0.3)):
        path = _write(tmp_path, grid, name, axis_cutoff_nm=cutoff)
        field = load_field(path)
        # Sampled, the guard deletes a part of the charge on the axis.
        assert abs(field.guard_deficit_C()) > 0.1 * ELEMENTARY_CHARGE
        field = replace(field, deposit=True)
        density = place(field, mesh, ORDER).volume_density_C_m3()
        assert _on_mesh_C(density, mesh) == pytest.approx(field.planar_integral_C(), rel=1e-12)
        report = placed_conservation(field, density, mesh, AXISYMMETRIC)
        assert report.summary()["axis_guard_deficit_e"] == 0.0
        for found, more in ((keys, {"deposit": True}), (sampled, {})):
            case = _case(files, _file(tmp_path, name, **more))
            inputs = stage_inputs(case, "charge", store=Store(tmp_path / "store"))
            found.add(FieldStage().key(inputs).hash)
    assert len(keys) == 1
    assert len(sampled) == 2


def test_ver155_unset_the_setting_moves_no_key_and_set_it_moves_stage_sevens(
    files: Path, tmp_path: Path
) -> None:
    def hashes(**more: object) -> tuple[str, str]:
        case = _case(files, _file(files, **more))
        inputs = stage_inputs(case, "charge", store=Store(tmp_path / "store"))
        return CaseArtefact(case).hash, FieldStage().key(inputs).hash

    unset = hashes()
    assert hashes(deposit=False) == unset
    moved = hashes(deposit=True)
    assert moved[0] != unset[0] and moved[1] != unset[1]
    entry = read_fields(resolve(_case(files, _file(files)))).parameters()["charge"]
    assert isinstance(entry, dict) and "deposit" not in entry
    assert {"quadrature_order", "axis_cutoff_nm"} <= set(entry)
