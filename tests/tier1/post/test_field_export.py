"""VER-33: the IF-07 field export: exactness, the split and the units."""

from __future__ import annotations

import json
from collections.abc import Callable, Iterator
from dataclasses import replace
from pathlib import Path
from typing import TYPE_CHECKING, Any, cast

import pytest

from nanopnp import Case, Session
from nanopnp.core.constants import FARADAY
from nanopnp.core.scaling import Scales
from nanopnp.core.typing import Expression, Mesh, Numeric, Option
from nanopnp.geometry.pore import CylinderPore
from nanopnp.mesh.primitives import ELECTROLYTE_DOMAINS, mesh_cylinder_pore
from nanopnp.numerics.measures import AXISYMMETRIC
from nanopnp.physics import coupled_model
from nanopnp.physics.interface import ModelSolution
from nanopnp.physics.registry import create
from nanopnp.post.export import (
    OMEGA_STEM,
    OMEGA_W_STEM,
    FieldExport,
    export_fields,
    fields_of,
    p2_nodes,
    read_export_metadata,
    wall_currents,
)
from nanopnp.post.qoi import current_densities
from nanopnp.solve.continuation import transfer
from nanopnp.solve.stage import _field_norms
from nanopnp.validation.compare import PRESSURE_FIELD, probe_domains, sample_on_probe
from nanopnp.validation.probe import ProbeDocument, ProbeGrid
from tests import REPOSITORY

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import meshio
    import numpy as np

    from nanopnp.charge.stage import ResolvedFields
    from nanopnp.io.resolved import ResolvedCase

PORE = CylinderPore(pore_radius_nm=2.0, membrane_thickness_nm=6.0, reservoir_radius_nm=10.0)
MAXH_NM = 4.0
WALL_H_NM = 1.0

# Round-off tolerance: measured worst case 1.4e-12 over the whole domain.
EXACT_NM = 1e-10

# The part of the polynomials that `split` sets ln c~ to. The whole of them gives a pressure 2e4
# times the unknown that a transfer subtracts from it, whose round-off alone is then 2e-10 of the
# unknown on macOS and Windows.
LOG_IONS = 0.1

MEMBRANE_PERMITTIVITY = {"membrane": 3.2}


def _quadratic(
    a: float, b: float, c: float, d: float, e: float
) -> Callable[[Numeric, Numeric], Numeric]:

    def evaluate(x: Numeric, y: Numeric) -> Numeric:
        return a * x * x + b * x * y + c * y * y + d * x + e

    return evaluate


NONDIMENSIONAL: dict[str, Callable[[Numeric, Numeric], Numeric]] = {
    "potential": _quadratic(0.03, -0.05, 0.02, 0.4, -1.1),
    "c_Na+": _quadratic(-0.02, 0.04, 0.01, -0.3, 2.0),
    "c_Cl-": _quadratic(0.05, 0.01, -0.03, 0.7, 1.5),
    "velocity_r": _quadratic(0.01, 0.02, -0.01, 0.5, -0.2),
    "velocity_z": _quadratic(-0.03, 0.01, 0.02, -0.6, 0.9),
    "wall_distance": _quadratic(0.02, -0.01, 0.03, 0.2, 1.0),
}


IONS = ("c_Na+", "c_Cl-")


# NUM-01
def _pressure(x: Numeric, y: Numeric) -> Numeric:
    return 0.8 * x - 1.3 * y + 0.25


@pytest.fixture(scope="module")
def mesh() -> Mesh:
    return mesh_cylinder_pore(PORE, maxh_nm=MAXH_NM, wall_h_nm=WALL_H_NM)


def _populated(mesh: Mesh, *, ions: float = 1.0, **options: Option) -> ModelSolution:
    # `ions` scales the polynomials set for the ions' unknowns.
    import ngsolve as ngs

    model = create("epnp-ns", solid_permittivities=MEMBRANE_PERMITTIVITY, **options)
    space = model.space(mesh)
    state = model.cold_state(mesh)
    fluid = mesh.Materials(ELECTROLYTE_DOMAINS)
    for field, component in zip(model.fields, state.components, strict=True):
        region = None if field.domain is None else fluid
        if field.element == "vector_h1":
            target: Expression = ngs.CF(
                (
                    NONDIMENSIONAL["velocity_r"](ngs.x, ngs.y),
                    NONDIMENSIONAL["velocity_z"](ngs.x, ngs.y),
                )
            )
        elif field.name == "pressure":
            target = _pressure(ngs.x, ngs.y)
        else:
            target = NONDIMENSIONAL[field.name](ngs.x, ngs.y)
            if field.name in IONS:
                target = ions * target
        if region is None:
            component.Set(target)
        else:
            component.Set(target, definedon=region)

    distance = ngs.GridFunction(ngs.H1(mesh, order=2))
    distance.Set(NONDIMENSIONAL["wall_distance"](ngs.x, ngs.y))
    return ModelSolution(model=model, space=space, state=state, wall_distance_nm=distance)


@pytest.fixture(scope="module")
def solution(mesh: Mesh) -> ModelSolution:
    return _populated(mesh)


@pytest.fixture(scope="module")
def log_solution(mesh: Mesh) -> ModelSolution:
    return _populated(mesh, log_variables=True)


@pytest.fixture(scope="module")
def exported(solution: ModelSolution, tmp_path_factory: pytest.TempPathFactory) -> FieldExport:
    import ngsolve as ngs

    mesh = solution.space.mesh
    directory = tmp_path_factory.mktemp("fields")
    return export_fields(
        solution,
        directory,
        scales=solution.model.scales,
        relative_permittivity=mesh.MaterialCF(MEMBRANE_PERMITTIVITY, default=ngs.CF(78.0)),
        fixed_charge_C_m3=ngs.CF(1.0e6) * ngs.x,
    )


def _read(export: FieldExport, stem: str) -> meshio.Mesh:
    import meshio

    return meshio.read(export.omega[0].with_name(f"{stem}.xdmf"))


def test_ver33_the_exported_node_count_is_the_p2_degree_of_freedom_count(mesh: Mesh) -> None:
    import ngsolve as ngs

    nodes = p2_nodes(mesh)
    assert nodes.points_nm.shape[0] == mesh.nv + mesh.nedge
    assert nodes.points_nm.shape[0] == ngs.H1(mesh, order=2).ndof
    assert nodes.cells.shape == (mesh.ne, 6)


def test_ver33_each_midside_node_is_the_midpoint_of_its_own_vertex_pair(mesh: Mesh) -> None:
    import numpy as np

    nodes = p2_nodes(mesh)
    points = nodes.points_nm
    for midside, (first, second) in enumerate(((0, 1), (1, 2), (2, 0)), start=3):
        expected = 0.5 * (points[nodes.cells[:, first]] + points[nodes.cells[:, second]])
        assert np.abs(points[nodes.cells[:, midside]] - expected).max() < EXACT_NM


def test_ver33_a_permuted_midside_node_fails_that_same_check(mesh: Mesh) -> None:
    import numpy as np

    nodes = p2_nodes(mesh)
    points = nodes.points_nm
    permuted = np.roll(nodes.cells[:, 3:], 1, axis=1)
    worst = 0.0
    for midside, (first, second) in enumerate(((0, 1), (1, 2), (2, 0))):
        expected = 0.5 * (points[nodes.cells[:, first]] + points[nodes.cells[:, second]])
        worst = max(worst, float(np.abs(points[permuted[:, midside]] - expected).max()))
    assert worst > 0.1, "a permutation of the midside nodes must be detectable"


def test_ver33_a_quadratic_survives_the_export_exactly_on_the_whole_domain(
    exported: FieldExport,
) -> None:
    import numpy as np

    grid = _read(exported, OMEGA_STEM)
    x, y = grid.points[:, 0], grid.points[:, 1]
    expected = NONDIMENSIONAL["potential"](x, y) * _scales(exported).potential_V
    assert np.abs(grid.point_data["phi_V"] - expected).max() < EXACT_NM


def test_ver33_a_quadratic_survives_the_export_exactly_on_the_fluid(
    exported: FieldExport,
) -> None:
    import numpy as np

    grid = _read(exported, OMEGA_W_STEM)
    x, y = grid.points[:, 0], grid.points[:, 1]
    scales = _scales(exported)
    for name, attribute in (("c_Na+", "c_Na+_mol_m3"), ("c_Cl-", "c_Cl-_mol_m3")):
        expected = NONDIMENSIONAL[name](x, y) * scales.concentration_mol_m3
        assert np.abs(grid.point_data[attribute] - expected).max() < EXACT_NM * abs(
            scales.concentration_mol_m3
        )


def test_ver33_the_log_branch_exports_the_concentration_and_not_its_logarithm(
    log_solution: ModelSolution, tmp_path: Path
) -> None:
    import numpy as np

    exported = export_fields(log_solution, tmp_path, scales=log_solution.model.scales)
    grid = _read(exported, OMEGA_W_STEM)
    x, y = grid.points[:, 0], grid.points[:, 1]
    concentration = log_solution.model.scales.concentration_mol_m3
    expected = np.exp(NONDIMENSIONAL["c_Na+"](x, y)) * concentration
    written = grid.point_data["c_Na+_mol_m3"]
    assert np.abs(written - expected).max() < 1e-9 * np.abs(expected).max()


def test_ver33_the_pressure_is_exact_at_the_midside_nodes_it_did_not_ask_for(
    exported: FieldExport,
) -> None:
    import numpy as np

    grid = _read(exported, OMEGA_W_STEM)
    scales = _scales(exported)
    x, y = grid.points[:, 0], grid.points[:, 1]
    expected = _pressure(x, y) * scales.pressure_Pa
    if coupled_model.SPLIT_PRESSURE:
        excess = NONDIMENSIONAL["c_Na+"](x, y) + NONDIMENSIONAL["c_Cl-"](x, y) - 2.0
        thermal = FARADAY * scales.potential_V * scales.concentration_mol_m3
        expected = expected + thermal * excess
    assert np.abs(grid.point_data["p_Pa"] - expected).max() < EXACT_NM * abs(scales.pressure_Pa)


@pytest.fixture(scope="module", params=["primitive", "logarithmic"])
def split(request: pytest.FixtureRequest, mesh: Mesh) -> Iterator[ModelSolution]:
    # A state whose unknown is the pressure less the ions' osmotic part, in both branches.
    with pytest.MonkeyPatch.context() as patched:
        patched.setattr(coupled_model, "SPLIT_PRESSURE", True)
        logarithmic = request.param == "logarithmic"
        yield _populated(mesh, ions=LOG_IONS if logarithmic else 1.0, log_variables=logarithmic)


def _ion(solution: ModelSolution, name: str, x: Numeric, y: Numeric) -> Numeric:
    # The unknown that `split` sets for an ion: c~, or ln c~.
    return NONDIMENSIONAL[name](x, y) * (LOG_IONS if solution.model.log_variables else 1.0)


def _physical(solution: ModelSolution) -> tuple[Expression, Expression]:
    # p~' + S sum_i (c~_i - 1) and its gradient, written out from the polynomials set.
    import ngsolve as ngs

    scales = solution.model.scales
    screening = FARADAY * scales.potential_V * scales.concentration_mol_m3 / scales.pressure_Pa
    value = _pressure(ngs.x, ngs.y)
    slopes = [ngs.CF(0.8), ngs.CF(-1.3)]
    for name in IONS:
        ions = _ion(solution, name, ngs.x, ngs.y)
        if solution.model.log_variables:
            ions = ngs.exp(ions)
        value = value + screening * (ions - 1.0)
        slopes = [
            slope + screening * ions.Diff(at)
            for slope, at in zip(slopes, (ngs.x, ngs.y), strict=True)
        ]
    return value, ngs.CF(tuple(slopes))


def _close(found: Expression, expected: Expression, mesh: Mesh, what: str) -> None:
    import ngsolve as ngs

    fluid = mesh.Materials(ELECTROLYTE_DOMAINS)

    def norm(of: Expression) -> float:
        squared = ngs.InnerProduct(of, of)
        return float(ngs.Integrate(squared, mesh, order=8, definedon=fluid)) ** 0.5

    assert norm(found - expected) < EXACT_NM * norm(expected), what


def test_num04_a_reader_of_the_solution_gets_the_physical_pressure(split: ModelSolution) -> None:
    # A reader that takes the unknown reports a pressure without the ions' part of it.
    value, gradient = _physical(split)
    mesh = split.space.mesh
    assert split.model.splits_pressure
    _close(split.component("pressure"), value, mesh, "the pressure")
    _close(split.gradient("pressure"), gradient, mesh, "its gradient")
    _close(split.solved("pressure"), _pressure(*_axes()), mesh, "the unknown")


def _axes() -> tuple[Expression, Expression]:
    import ngsolve as ngs

    return ngs.x, ngs.y


def test_num04_the_pressure_is_zero_off_the_fluid(split: ModelSolution) -> None:
    # The part of no ions is -2 S and not zero, so an integral over the mesh would count it.
    solid = split.space.mesh(PORE.pore_radius_nm + 1.0, 0.0)
    assert split.component("pressure")(solid) == 0.0


def test_num04_a_context_reads_the_physical_pressure_of_the_unknown(split: ModelSolution) -> None:
    # The part added where the context is built, and once: a caller that passes the physical
    # pressure counts it twice.
    functions = {field.name: split.solved(field.name) for field in split.model.fields}
    context = split.model.context(split.space.mesh, AXISYMMETRIC, trial=functions)
    found = context.trial.functions["pressure"]
    _close(found, _physical(split)[0], split.space.mesh, "the trial side's pressure")


def test_num04_the_nodes_hold_the_physical_pressure_and_its_mark(split: ModelSolution) -> None:
    import numpy as np

    fields = fields_of(split)
    points, _, values = fields.fluid
    scales = split.model.scales
    x, y = 1e9 * points[:, 0], 1e9 * points[:, 1]
    expected = _physical_Pa(split, x, y)
    assert np.abs(values["p_Pa"] - expected).max() < EXACT_NM * np.abs(expected).max()
    info = fields.info["p_Pa"]
    assert info.order == 1 and not info.logarithmic
    assert info.osmotic_Pa_m3_mol == pytest.approx(FARADAY * scales.potential_V, rel=1e-14)
    marked = [name for name, each in fields.info.items() if each.osmotic_Pa_m3_mol]
    assert marked == ["p_Pa"]


def _physical_Pa(solution: ModelSolution, x: np.ndarray, y: np.ndarray) -> np.ndarray:
    import numpy as np

    scales = solution.model.scales
    ions = [_ion(solution, name, x, y) for name in IONS]
    if solution.model.log_variables:
        ions = [np.exp(each) for each in ions]
    thermal = FARADAY * scales.potential_V * scales.concentration_mol_m3
    found: np.ndarray = _pressure(x, y) * scales.pressure_Pa + thermal * (ions[0] + ions[1] - 2.0)
    return found


def test_num04_a_probe_reads_the_physical_pressure_inside_the_cells(split: ModelSolution) -> None:
    import numpy as np

    points = np.random.default_rng(3).uniform((0.1, -2.5), (1.9, 2.5), (400, 2))
    everywhere = np.ones(len(points), dtype=bool)
    masks = dict.fromkeys(probe_domains(split), everywhere)
    grid = ProbeGrid(cast(ProbeDocument, None), points, everywhere, masks, masks, {})
    found = sample_on_probe(split, grid, scales=split.model.scales)[PRESSURE_FIELD]
    expected = _physical_Pa(split, points[:, 0], points[:, 1])
    assert np.abs(found - expected).max() < EXACT_NM * np.abs(expected).max()


def test_num04_the_stored_norms_are_the_physical_pressures(split: ModelSolution) -> None:
    # A norm of the unknown, or one that counts the solids, compares another quantity.
    import ngsolve as ngs

    mesh = split.space.mesh
    value, gradient = _physical(split)
    fluid = mesh.Materials(ELECTROLYTE_DOMAINS)
    found = _field_norms(split, AXISYMMETRIC)["pressure"]
    # The squared quadratic and r are of order 5; a sum of exponentials needs the same rule.
    order = AXISYMMETRIC.integration_order()
    assert order >= 5

    def integral(of: Expression) -> float:
        return AXISYMMETRIC.integrate(of, mesh, definedon=fluid)

    expected = {
        "l2": integral(value * value) ** 0.5,
        "gradient": integral(ngs.InnerProduct(gradient, gradient)) ** 0.5,
        "integral": integral(value),
    }
    assert found == pytest.approx(expected, rel=EXACT_NM)


def test_num04_the_stored_norms_of_an_ion_are_its_concentrations(split: ModelSolution) -> None:
    # The logarithmic branch solves for ln c~, whose norms compare with no primitive run's, and
    # exp(0) = 1 off the fluid, where the primitive unknown is 0.
    import ngsolve as ngs

    mesh = split.space.mesh
    fluid = mesh.Materials(ELECTROLYTE_DOMAINS)
    ions = _ion(split, "c_Na+", ngs.x, ngs.y)
    if split.model.log_variables:
        ions = ngs.exp(ions)
    slope = ngs.CF((ions.Diff(ngs.x), ions.Diff(ngs.y)))
    expected = {
        "l2": AXISYMMETRIC.integrate(ions * ions, mesh, definedon=fluid) ** 0.5,
        "gradient": AXISYMMETRIC.integrate(slope * slope, mesh, definedon=fluid) ** 0.5,
        "integral": AXISYMMETRIC.integrate(ions, mesh, definedon=fluid),
    }
    assert _field_norms(split, AXISYMMETRIC)["c_Na+"] == pytest.approx(expected, rel=EXACT_NM)


def test_num04_a_transfer_between_a_whole_and_a_split_pressure_carries_the_physical_one(
    split: ModelSolution,
) -> None:
    # The two share the field's name, order and unknowns, so a copy of the vector would start a
    # solve from a pressure that lacks the ions' part, or holds it twice.
    import ngsolve as ngs

    mesh = split.space.mesh
    fluid = mesh.Materials(ELECTROLYTE_DOMAINS)
    whole = replace(split.model, stabilisation="willems2020")
    assert not whole.splits_pressure

    def interpolated(value: Expression) -> Expression:
        found = ngs.GridFunction(ngs.H1(mesh, order=1, definedon=fluid))
        found.Set(value, definedon=fluid)
        return found

    there = transfer(split, whole, mesh)
    physical = interpolated(_physical(split)[0])
    _close(there.component("pressure"), physical, mesh, "the whole pressure")

    part = _physical(split)[0] - _pressure(*_axes())
    back = transfer(there, split.model, mesh)
    unknown = interpolated(physical - part)
    _close(back.solved("pressure"), unknown, mesh, "the unknown of the split")


def test_ver33_the_fluid_file_holds_no_node_that_only_a_solid_element_carries(
    solution: ModelSolution,
    exported: FieldExport,
) -> None:
    import numpy as np

    mesh = solution.space.mesh
    whole = {tuple(point) for point in np.round(p2_nodes(mesh).points_nm, 12)}
    fluid = {
        tuple(point)
        for point in np.round(p2_nodes(mesh, materials=ELECTROLYTE_DOMAINS).points_nm, 12)
    }
    solid_only = whole - fluid
    assert solid_only, "the mesh must have solid-only nodes for this test to mean anything"

    written = {tuple(point) for point in np.round(_read(exported, OMEGA_W_STEM).points[:, :2], 12)}
    assert written == fluid
    assert not written & solid_only


# PHY-01
def test_ver33_the_velocity_is_written_as_a_three_component_vector(
    exported: FieldExport,
) -> None:
    import numpy as np

    grid = _read(exported, OMEGA_W_STEM)
    velocity = grid.point_data["u_m_s"]
    assert velocity.shape == (grid.points.shape[0], 3)
    scale = _scales(exported).velocity_m_s
    x, y = grid.points[:, 0], grid.points[:, 1]
    for column, name in enumerate(("velocity_r", "velocity_z")):
        expected = NONDIMENSIONAL[name](x, y) * scale
        assert np.abs(velocity[:, column] - expected).max() < EXACT_NM * abs(scale)
    assert np.all(velocity[:, 2] == 0.0)


def _scales(export: FieldExport) -> Scales:
    recorded = json.loads(_metadata(export, OMEGA_STEM)["scales"])
    return Scales(
        length_nm=recorded["length_nm"],
        concentration_M=recorded["concentration_M"],
        temperature_K=recorded["temperature_K"],
        diffusivity_m2_s=recorded["diffusivity_m2_s"],
        viscosity_Pa_s=recorded["viscosity_Pa_s"],
        relative_permittivity=recorded["relative_permittivity"],
    )


def _metadata(export: FieldExport, stem: str) -> dict[str, Any]:
    import h5py

    path = export.omega[0].with_name(f"{stem}.h5")
    with h5py.File(path, "r") as handle:
        return dict(handle.attrs.items())


def test_ver33_the_recorded_scale_set_is_the_one_the_state_was_solved_in(
    solution: ModelSolution, exported: FieldExport
) -> None:
    recorded = json.loads(_metadata(exported, OMEGA_STEM)["scales"])
    assert recorded == solution.model.scales.summary()
    assert _metadata(exported, OMEGA_STEM)["coordinate_units"] == "nm"


def test_ver33_the_two_pi_of_the_axisymmetric_measure_is_absent(
    exported: FieldExport,
) -> None:
    import math

    import numpy as np

    grid = _read(exported, OMEGA_STEM)
    x, y = grid.points[:, 0], grid.points[:, 1]
    nondimensional = NONDIMENSIONAL["potential"](x, y)
    far = np.abs(nondimensional) > 0.5
    ratio = grid.point_data["phi_V"][far] / nondimensional[far]
    assert np.abs(ratio - _scales(exported).potential_V).max() < 1e-15
    assert abs(float(np.median(ratio)) / _scales(exported).potential_V - 2.0 * math.pi) > 1.0
    assert int(_metadata(exported, OMEGA_STEM)["two_pi_applied"]) == 0


# PHY-02
def test_ver33_the_wall_distance_is_written_in_nm_and_not_rescaled(
    exported: FieldExport,
) -> None:
    import numpy as np

    grid = _read(exported, OMEGA_W_STEM)
    expected = NONDIMENSIONAL["wall_distance"](grid.points[:, 0], grid.points[:, 1])
    assert np.abs(grid.point_data["wall_distance_nm"] - expected).max() < EXACT_NM


def test_if07_a_discontinuous_quantity_is_written_cell_centred(
    exported: FieldExport,
) -> None:
    import numpy as np

    grid = _read(exported, OMEGA_STEM)
    permittivity = np.concatenate(grid.cell_data["eps_r"])
    assert set(np.unique(permittivity)) == {3.2, 78.0}
    identifiers = np.concatenate(grid.cell_data["material_id"])
    assert identifiers.shape == (grid.cells[0].data.shape[0],)
    assert set(np.unique(identifiers)) == set(range(4))


def test_if07_the_report_exports_the_fixed_charge_it_read_for_the_restore(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import shutil

    import nanopnp.post.export as post_stage
    import nanopnp.solve.state as solve_state
    from nanopnp.charge.stage import read_fields
    from nanopnp.cli import main
    from nanopnp.io.store import Store

    example = REPOSITORY / "examples" / "02-charged-pore"
    field = Path(shutil.copy(example / "ring.field.yaml", tmp_path))
    mesh_path = tmp_path / "pore.msh"
    geometry_path = tmp_path / "pore.yaml"
    assert main(["geometry", "cylinder", "--out", str(geometry_path)]) == 0
    assert main(["mesh", str(geometry_path), "--out", str(mesh_path)]) == 0
    case = tmp_path / "charged.case.yaml"
    case.write_text(
        (example / "classical.case.yaml")
        .read_text(encoding="utf-8")
        .replace("path: pore.msh", f"path: {mesh_path}")
        .replace("groups: {default: interface}", "groups: {}")
        .replace("path: ring.field.yaml", f"path: {field}")
        .replace("outputs: [current, transport_numbers, eof_rate]", "outputs: [current, fields]"),
        encoding="utf-8",
    )

    reads = {"post": 0, "restore": 0}

    def counting(key: str) -> Callable[[ResolvedCase], ResolvedFields]:
        def counted(resolved: ResolvedCase) -> ResolvedFields:
            reads[key] += 1
            return read_fields(resolved)

        return counted

    monkeypatch.setattr(post_stage, "read_fields", counting("post"))
    monkeypatch.setattr(solve_state, "read_fields", counting("restore"))

    result = Session(Store(tmp_path / "store")).run(Case.load(case))
    assert reads == {"post": 1, "restore": 1}
    omega = next(path for path in result.files if path.name == f"{OMEGA_STEM}.xdmf")
    assert "rho_fixed_C_m3" in omega.read_text(encoding="utf-8")


# The closed form's slope of the imposed potential, nondimensional per length scale.
SLOPE = 0.3


@pytest.fixture(scope="module")
def drifting(mesh: Mesh) -> ModelSolution:
    import ngsolve as ngs

    # Classical PNP, a uniform concentration and phi = SLOPE * r: each flux is the migration
    # alone, radial and uniform, so its current through the lumen's wall is closed-form.
    model = create("pnp", classical=True)
    state = model.cold_state(mesh)
    fluid = mesh.Materials(ELECTROLYTE_DOMAINS)
    for field, component in zip(model.fields, state.components, strict=True):
        if field.domain is None:
            component.Set(SLOPE * ngs.x)
        else:
            component.Set(ngs.CF(1.0), definedon=fluid)
    distance = ngs.GridFunction(ngs.H1(mesh, order=2))
    distance.Set(ngs.CF(1.0))
    return ModelSolution(
        model=model, space=model.space(mesh), state=state, wall_distance_nm=distance
    )


def test_ver96_each_ions_current_into_the_wall_is_its_closed_form(
    drifting: ModelSolution, tmp_path: Path
) -> None:
    # (e): a normal of another boundary, a density read from the solid's side of the wall, or
    # a measure without its r or its 2 pi, misses the migration through the lumen's wall.
    import math

    model = drifting.model
    scales = model.scales
    area_m2 = 2.0 * math.pi * PORE.pore_radius_nm * PORE.membrane_thickness_nm * 1e-18
    expected = {
        species: area_m2
        * model.electrolyte.ion(species).valence ** 2
        * FARADAY
        * model.electrolyte.ion(species).diffusivity_0
        * scales.concentration_mol_m3
        * SLOPE
        / scales.length_m
        for species in model.species
    }
    found = wall_currents(drifting, current_densities(drifting))
    assert found.keys() == expected.keys()
    for species, value in expected.items():
        assert found[species] == pytest.approx(value, rel=1e-10), species

    assert fields_of(drifting).wall_current_A == found
    exported = export_fields(drifting, tmp_path, scales=scales)
    assert exported.omega_w is not None
    for heavy in (exported.omega[1], exported.omega_w[1]):
        assert read_export_metadata(heavy).wall_current_A == found


def test_ver33_an_export_without_a_fluid_field_leaves_no_earlier_fluid_pair(
    solution: ModelSolution, mesh: Mesh, tmp_path: Path
) -> None:
    """The earlier run's concentrations stood in the folder beside another run's potential."""
    import h5py

    model = create("poisson", solid_permittivities=MEMBRANE_PERMITTIVITY)
    distance = solution.wall_distance_nm
    potential = ModelSolution(
        model=model,
        space=model.space(mesh),
        state=model.cold_state(mesh),
        wall_distance_nm=distance,
    )
    earlier = export_fields(solution, tmp_path, scales=solution.model.scales).omega_w
    assert earlier is not None and all(path.is_file() for path in earlier)
    sidecar, grid = (tmp_path / f"{OMEGA_W_STEM}{suffix}" for suffix in (".json", ".vtu"))
    sidecar.write_text(json.dumps({"schema": "nanopnp/export/v0.7"}), "utf-8")
    grid.write_text("cubic cells", "utf-8")
    found = export_fields(potential, tmp_path, scales=model.scales)
    assert found.omega_w is None
    assert {path.name for path in tmp_path.iterdir()} == {path.name for path in found.omega}

    # Files of the same names that are no export stay as they are.
    for path in (*earlier, sidecar, grid):
        path.write_text("{}", "utf-8")
    with h5py.File(earlier[1], "w") as handle:
        handle.attrs["schema"] = "another/v1"
    before = {path: path.read_bytes() for path in (*earlier, sidecar, grid)}
    export_fields(potential, tmp_path, scales=model.scales)
    assert {path: path.read_bytes() for path in before} == before
