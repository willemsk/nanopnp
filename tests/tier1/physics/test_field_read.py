"""VER-91: a solved field read between its nodes is the field the solver held, at every order."""

from __future__ import annotations

import dataclasses
import json
from collections.abc import Callable, Iterator
from pathlib import Path

import numpy as np
import pytest

from nanopnp.core.constants import FARADAY
from nanopnp.core.errors import InvalidValueError
from nanopnp.core.hashing import decode_floats
from nanopnp.core.typing import Expression, Mesh, Numeric
from nanopnp.geometry.pore import CylinderPore
from nanopnp.mesh.primitives import ELECTROLYTE_DOMAINS, mesh_cylinder_pore
from nanopnp.physics import coupled_model
from nanopnp.physics.interface import ModelSolution, PhysicsModel
from nanopnp.physics.registry import create
from nanopnp.post.export import (
    EXPORT_SCHEMA,
    export_fields,
    field_scale,
    fields_of,
    sampled_fields,
)
from nanopnp.post.fields import (
    FIELDS_FILE_SCHEMA,
    FieldInfo,
    SolutionFields,
    field_at,
    field_difference,
    read_solution_fields,
    write_solution_fields,
)

PORE = CylinderPore(pore_radius_nm=2.0, membrane_thickness_nm=6.0, reservoir_radius_nm=10.0)

# The gate of §8.1, relative to the field's largest magnitude.
EXACT = 1e-12

# A read by the wrong branch, or by the six nodes of a cubic, misses by more than this.
MISSED = 1e-6

# Each quantity read, the model field it samples, and its component of the velocity.
QUANTITIES: tuple[tuple[str, str, int | None], ...] = (
    ("phi_V", "potential", None),
    ("c_Na+_mol_m3", "c_Na+", None),
    ("c_Cl-_mol_m3", "c_Cl-", None),
    ("u_r", "velocity", 0),
    ("u_z", "velocity", 1),
    ("p_Pa", "pressure", None),
)

Polynomial = Callable[[Numeric, Numeric], Numeric]


def _polynomial(degree: int, seed: int) -> Polynomial:
    # Coefficients of order one on coordinates scaled by 10 nm, so every term is of order one
    # over the mesh and none drowns another.
    exponents = [(a, b) for a in range(degree + 1) for b in range(degree + 1 - a)]
    coefficients = np.random.default_rng(seed).uniform(-1.0, 1.0, len(exponents))

    def evaluate(r: Numeric, z: Numeric) -> Numeric:
        total: Numeric = 0.0
        for (a, b), coefficient in zip(exponents, coefficients, strict=True):
            total = total + float(coefficient) * (r / 10.0) ** a * (z / 10.0) ** b
        return total

    return evaluate


def _polynomials(model: PhysicsModel) -> dict[str, Polynomial]:
    # Each field of its own order: a quadratic at order 2, a cubic at 3, the pressure linear.
    orders = {field.name: field.order for field in model.fields}
    held: dict[str, Polynomial] = {}
    for seed, (_, field, component) in enumerate(QUANTITIES):
        name = field if component is None else f"{field}_{component}"
        held[name] = _polynomial(orders[field], seed)
    return held


def _populated(
    model: PhysicsModel, mesh: Mesh, polynomials: dict[str, Polynomial]
) -> ModelSolution:
    import ngsolve as ngs

    space = model.space(mesh)
    state = model.cold_state(mesh)
    fluid = mesh.Materials(ELECTROLYTE_DOMAINS)
    for field, component in zip(model.fields, state.components, strict=True):
        if field.element == "number":
            continue
        target: Expression = (
            ngs.CF(
                (
                    polynomials["velocity_0"](ngs.x, ngs.y),
                    polynomials["velocity_1"](ngs.x, ngs.y),
                )
            )
            if field.element == "vector_h1"
            else polynomials[field.name](ngs.x, ngs.y)
        )
        if field.domain is None:
            component.Set(target)
        else:
            component.Set(target, definedon=fluid)
    distance = ngs.GridFunction(ngs.H1(mesh, order=2))
    distance.Set(ngs.CF(1.0))
    return ModelSolution(model=model, space=space, state=state, wall_distance_nm=distance)


@dataclasses.dataclass(frozen=True)
class Run:
    fields: SolutionFields
    solution: ModelSolution
    polynomials: dict[str, Polynomial]
    logarithmic: bool
    split: bool

    def expected(self, quantity: str, r_nm: np.ndarray, z_nm: np.ndarray) -> np.ndarray:
        field, component = next((f, c) for q, f, c in QUANTITIES if q == quantity)
        name = field if component is None else f"{field}_{component}"
        value = np.asarray(self.polynomials[name](r_nm, z_nm), dtype=np.float64)
        if self.logarithmic and field.startswith("c_"):
            value = np.exp(value)
        scales = self.solution.model.scales
        value = value * field_scale(field, scales)
        if self.split and field == "pressure":
            # The unknown was set, so the physical pressure is it and R T sum_i (c_i - c_0).
            for species in ("c_Na+_mol_m3", "c_Cl-_mol_m3"):
                excess = self.expected(species, r_nm, z_nm) - scales.concentration_mol_m3
                value = value + FARADAY * scales.potential_V * excess
        return value


def _run(**options: object) -> Run:
    model = create("epnp-ns", **options)
    polynomials = _polynomials(model)
    solution = _populated(model, mesh_cylinder_pore(PORE, maxh_nm=4.0, wall_h_nm=1.0), polynomials)
    return Run(
        fields_of(solution),
        solution,
        polynomials,
        bool(options.get("log_variables")),
        model.splits_pressure,
    )


@pytest.fixture(scope="module", params=[False, True], ids=["whole", "split"])
def split(request: pytest.FixtureRequest) -> Iterator[bool]:
    # Whether the solver's unknown is the pressure less the ions' osmotic part.
    with pytest.MonkeyPatch.context() as patched:
        patched.setattr(coupled_model, "SPLIT_PRESSURE", request.param)
        yield request.param


@pytest.fixture(scope="module")
def logarithmic(split: bool) -> Run:
    return _run(log_variables=True)


@pytest.fixture(scope="module", params=["primitive", "logarithmic"])
def run(request: pytest.FixtureRequest, logarithmic: Run) -> Run:
    run = _run() if request.param == "primitive" else logarithmic
    assert run.split == coupled_model.SPLIT_PRESSURE
    return run


def _key(quantity: str) -> str:
    return "u_m_s" if quantity in ("u_r", "u_z") else quantity


def _held(
    fields: SolutionFields, quantity: str
) -> tuple[np.ndarray, np.ndarray, dict[str, np.ndarray]]:
    return next(held for held in (fields.whole, fields.fluid) if _key(quantity) in held[2])


def _inside_cells(fields: SolutionFields, quantity: str, count: int, seed: int) -> np.ndarray:
    # Random points of random cells of the set that holds the quantity, in nm.
    points, cells, _ = _held(fields, quantity)
    rng = np.random.default_rng(seed)
    chosen = cells[rng.integers(0, cells.shape[0], count), :3]
    weights = rng.dirichlet(np.ones(3), count)
    return np.einsum("nk,nkd->nd", weights, points[chosen] * 1e9)


def _assert_reads(run: Run, *, count: int = 10_000) -> None:
    for seed, (quantity, _, _) in enumerate(QUANTITIES):
        at = _inside_cells(run.fields, quantity, count, seed)
        found = field_at(run.fields, quantity, at[:, 0], at[:, 1])
        expected = run.expected(quantity, at[:, 0], at[:, 1])
        np.testing.assert_allclose(
            found, expected, rtol=0.0, atol=EXACT * np.abs(expected).max(), err_msg=quantity
        )


def test_ver91_a_polynomial_of_the_fields_order_reads_back_between_its_nodes(run: Run) -> None:
    # (a), (b): a linear read on the split, or a basis paired with the wrong column, misses a
    # quadratic between the nodes by about 10^-3 of its size.
    _assert_reads(run)


def test_ver91_the_logarithmic_branch_is_read_through_ln_c(logarithmic: Run) -> None:
    # (b): the same nodal values read as the primitive branch's interpolate c, not ln c.
    run = logarithmic
    primitive = dataclasses.replace(
        run.fields,
        info={key: FieldInfo(info.order) for key, info in run.fields.info.items()},
    )
    for seed, quantity in enumerate(("c_Na+_mol_m3", "c_Cl-_mol_m3")):
        at = _inside_cells(run.fields, quantity, 10_000, seed)
        expected = run.expected(quantity, at[:, 0], at[:, 1])
        missed = np.abs(field_at(primitive, quantity, at[:, 0], at[:, 1]) - expected).max()
        assert missed > MISSED * np.abs(expected).max(), quantity


def test_ver91_a_split_pressure_read_without_its_mark_misses_between_the_nodes(
    split: bool, logarithmic: Run
) -> None:
    # (g): the ions' part follows exp(ln c) between the nodes, which no basis of the pressure's
    # nodal values gives. A run whose pressure is whole carries no mark.
    info = logarithmic.fields.info["p_Pa"]
    assert (info.osmotic_Pa_m3_mol != 0.0) is split
    if not split:
        return
    unmarked = dataclasses.replace(
        logarithmic.fields,
        info={**logarithmic.fields.info, "p_Pa": FieldInfo(info.order)},
    )
    at = _inside_cells(logarithmic.fields, "p_Pa", 10_000, 5)
    expected = logarithmic.expected("p_Pa", at[:, 0], at[:, 1])
    missed = np.abs(field_at(unmarked, "p_Pa", at[:, 0], at[:, 1]) - expected).max()
    assert missed > MISSED * np.abs(expected).max()


def test_ver91_the_read_at_every_node_is_the_nodal_value(run: Run) -> None:
    # (c): the axis's nodes lie on the cells' boundary edges, where a point lost reads NaN.
    _assert_nodes(run)


def _assert_nodes(run: Run) -> None:
    for quantity, field, component in QUANTITIES:
        points, _, values = _held(run.fields, quantity)
        nodal = np.asarray(values[_key(quantity)], dtype=np.float64)
        nodal = nodal if component is None else nodal[:, component]
        r_nm, z_nm = points[:, 0] * 1e9, points[:, 1] * 1e9
        assert (np.abs(r_nm) < 1e-9).sum() > 5, quantity
        found = field_at(run.fields, quantity, r_nm, z_nm)
        np.testing.assert_allclose(
            found, nodal, rtol=0.0, atol=EXACT * np.abs(nodal).max(), err_msg=field
        )


def test_ver91_points_located_once_read_as_the_direct_read(run: Run) -> None:
    # (d): a located table shared wrongly between the two sets reads the fluid's cells for the
    # potential, or the reverse.
    _assert_located(run)


def _assert_located(run: Run) -> None:
    rng = np.random.default_rng(7)
    r_nm = rng.uniform(-1.0, PORE.reservoir_radius_nm + 1.0, (40, 50))
    z_nm = rng.uniform(-20.0, 20.0, (40, 50))
    located = run.fields.locate(r_nm, z_nm)
    for quantity, _, _ in QUANTITIES:
        found = located.read(quantity)
        assert found.shape == r_nm.shape
        np.testing.assert_array_equal(found, field_at(run.fields, quantity, r_nm, z_nm))
    membrane = run.fields.locate(np.array([PORE.pore_radius_nm + 1.0]), np.array([0.0]))
    assert not membrane.inside("fluid")[0] and membrane.inside("whole")[0]
    assert np.isfinite(membrane.read("phi_V")[0])
    assert np.isnan(membrane.read("c_Na+_mol_m3")[0])


def test_ver91_a_fields_file_reads_back_bit_equal_and_refuses_another_schema(
    run: Run, tmp_path: Path
) -> None:
    # (e): a file that drops a field's order or branch reads a cubic by six nodes, or ln c as c,
    # in a server that has no solver to notice.
    _assert_file(run, tmp_path)


def _assert_file(run: Run, directory: Path) -> None:
    path = write_solution_fields(run.fields, directory / "fields.npz", solve="a" * 64)
    read, solve = read_solution_fields(path)
    assert solve == "a" * 64
    assert read.info == run.fields.info
    assert (read.model, read.wall_extent_nm) == (run.fields.model, run.fields.wall_extent_nm)
    assert read.bulk_mol_m3 == run.fields.bulk_mol_m3
    for held, written in ((read.whole, run.fields.whole), (read.fluid, run.fields.fluid)):
        np.testing.assert_array_equal(held[0], written[0])
        np.testing.assert_array_equal(held[1], written[1])
        assert held[2].keys() == written[2].keys()
        for key, values in written[2].items():
            np.testing.assert_array_equal(held[2][key], values)
    at = _inside_cells(run.fields, "phi_V", 2_000, 11)
    for quantity, _, _ in QUANTITIES:
        np.testing.assert_array_equal(
            field_at(read, quantity, at[:, 0], at[:, 1]),
            field_at(run.fields, quantity, at[:, 0], at[:, 1]),
        )
    with np.load(path, allow_pickle=False) as handle:
        arrays = {key: handle[key] for key in handle.files}
    header = json.loads(str(arrays.pop("header")))
    np.savez(directory / "headless.npz", **arrays)
    header["schema"] = "nanopnp/fields/v0.6"
    np.savez(directory / "older.npz", header=np.array(json.dumps(header)), **arrays)
    for refused in ("headless.npz", "older.npz"):
        with pytest.raises(InvalidValueError, match=FIELDS_FILE_SCHEMA) as raised:
            read_solution_fields(directory / refused)
        assert str(directory / refused) in str(raised.value), refused


@pytest.fixture(scope="module", params=["primitive", "logarithmic"])
def cubic(request: pytest.FixtureRequest, split: bool) -> Run:
    return _run(order=3, log_variables=request.param == "logarithmic")


def test_ver91_a_cubic_reads_back_from_ten_node_cells(cubic: Run, tmp_path: Path) -> None:
    # (f): a third-order run kept at the P2 nodes reads a quadratic stand-in between them.
    assert cubic.fields.whole[1].shape[1] == 10 and cubic.fields.fluid[1].shape[1] == 10
    _assert_reads(cubic)
    _assert_nodes(cubic)
    _assert_located(cubic)
    _assert_file(cubic, tmp_path)
    for quantity, _, _ in QUANTITIES:
        found = field_difference(cubic.fields, cubic.fields, quantity, cells=2_000)
        kept = np.isfinite(found.difference)
        assert kept.sum() > 500 and (found.difference[kept] == 0.0).all(), quantity


def test_ver96_a_cubic_is_exported_as_vtk_cubic_triangles_in_vtks_node_order(
    cubic: Run, tmp_path: Path
) -> None:
    # (d): an XDMF export keeps a cubic at six nodes a cell, and a node order other than VTK's
    # puts each third-point's value at another point of the cell.
    import meshio

    exported = export_fields(cubic.solution, tmp_path, scales=cubic.solution.model.scales)
    assert exported.omega_w is not None
    for (heavy, sidecar), (points_m, cells, values) in (
        (exported.omega, cubic.fields.whole),
        (exported.omega_w, cubic.fields.fluid),
    ):
        assert (heavy.suffix, sidecar.suffix) == (".vtu", ".json")
        grid = meshio.read(heavy)
        assert [block.type for block in grid.cells] == ["VTK_LAGRANGE_TRIANGLE"]
        written = grid.cells[0].data
        np.testing.assert_array_equal(written, cells)
        nodes = grid.points[:, :2]
        np.testing.assert_allclose(nodes * 1e-9, points_m, rtol=1e-15, atol=0.0)
        assert not grid.points[:, 2].any()

        corner = [nodes[written[:, k]] for k in range(3)]
        for column, (near, far) in enumerate(((0, 1), (1, 0), (1, 2), (2, 1), (2, 0), (0, 2)), 3):
            third = (2.0 * corner[near] + corner[far]) / 3.0
            np.testing.assert_allclose(nodes[written[:, column]], third, rtol=0.0, atol=1e-12)
        centroid = (corner[0] + corner[1] + corner[2]) / 3.0
        np.testing.assert_allclose(nodes[written[:, 9]], centroid, rtol=0.0, atol=1e-12)

        for key, held in values.items():
            found = grid.point_data[key]
            np.testing.assert_array_equal(found if held.ndim == 1 else found[:, :2], held)
        for quantity, _, _ in QUANTITIES:
            if _key(quantity) not in values:
                continue
            column = {"u_r": 0, "u_z": 1}.get(quantity)
            found = grid.point_data[_key(quantity)]
            found = found if column is None else found[:, column]
            expected = cubic.expected(quantity, nodes[:, 0], nodes[:, 1])
            np.testing.assert_allclose(
                found, expected, rtol=0.0, atol=EXACT * np.abs(expected).max(), err_msg=quantity
            )

        metadata = decode_floats(json.loads(sidecar.read_text(encoding="utf-8")))
        assert metadata["schema"] == EXPORT_SCHEMA
        assert metadata["scales"] == cubic.solution.model.scales.summary()
        assert metadata["fields"] == {
            key: dataclasses.asdict(info)
            for key, info in cubic.fields.info.items()
            if key in values
        }


def test_ver91_a_cubic_kept_at_the_p2_nodes_misses_between_them(cubic: Run) -> None:
    # (f)'s control: the read of (a) is exact for the ten nodes alone.
    sampled = sampled_fields(cubic.solution, cubic.solution.model.scales)
    stand_in = SolutionFields(
        model=cubic.fields.model,
        whole=(sampled.omega.points_nm * 1e-9, sampled.omega.cells, sampled.whole),
        fluid=(sampled.omega_w.points_nm * 1e-9, sampled.omega_w.cells, sampled.restricted),
        info={
            key: FieldInfo(min(info.order, 2), info.logarithmic)
            for key, info in sampled.info.items()
        },
    )
    for seed, quantity in enumerate(("phi_V", "c_Na+_mol_m3", "u_z")):
        at = _inside_cells(stand_in, quantity, 10_000, seed)
        expected = cubic.expected(quantity, at[:, 0], at[:, 1])
        missed = np.abs(field_at(stand_in, quantity, at[:, 0], at[:, 1]) - expected).max()
        assert missed > MISSED * np.abs(expected).max(), quantity


def test_ver91_the_velocity_alone_at_order_3_keeps_six_nodes_on_the_whole_domain() -> None:
    # (f): each set is laid out for its own fields; a layout shared between the sets gives the
    # potential ten nodes it was not solved on, or the velocity six.
    run = _run(velocity_order=3, pressure_order=2)
    assert run.fields.whole[1].shape[1] == 6 and run.fields.fluid[1].shape[1] == 10
    _assert_reads(run)


def test_ver91_fields_that_state_no_order_or_order_3_on_six_nodes_are_refused() -> None:
    points_m = np.array([[0.0, 0.0], [1.0, 0.0], [0.0, 1.0], [0.5, 0.0], [0.5, 0.5], [0.0, 0.5]])
    cells = np.array([[0, 1, 2, 3, 4, 5]])
    held = (points_m * 1e-9, cells, {"phi_V": np.zeros(6)})
    empty = (points_m * 1e-9, cells, {})
    with pytest.raises(InvalidValueError, match="phi_V"):
        SolutionFields(model="test", whole=held, fluid=empty)
    with pytest.raises(InvalidValueError, match="order 3"):
        SolutionFields(model="test", whole=held, fluid=empty, info={"phi_V": FieldInfo(3)})
    SolutionFields(model="test", whole=held, fluid=empty, info={"phi_V": FieldInfo(2)})
