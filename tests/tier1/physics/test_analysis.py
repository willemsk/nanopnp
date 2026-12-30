"""FR-32: the comparison's difference of two runs' fields over their fluids' overlap."""

from __future__ import annotations

import json
import tracemalloc
from collections.abc import Callable, Iterator
from pathlib import Path
from types import SimpleNamespace
from typing import cast

import numpy as np
import pytest

from nanopnp.api.project import Project
from nanopnp.core.constants import FARADAY
from nanopnp.core.typing import Expression, Mesh, Numeric
from nanopnp.geometry.pore import CylinderPore
from nanopnp.gui.web.analysis import UNKNOWN_DEVIATIONS, AnalysisModel, cut_extremes
from nanopnp.io.manifest import MANIFEST_FILENAME
from nanopnp.mesh.primitives import ELECTROLYTE_DOMAINS, mesh_cylinder_pore
from nanopnp.physics import coupled_model
from nanopnp.physics.interface import ModelSolution
from nanopnp.physics.registry import create
from nanopnp.plot.data import (
    CUTLINE_POINTS,
    DIFFERENCE_CELLS,
    difference_grid,
    field_arrows,
    fluid_outline_nm,
    pore_window,
    revolved,
)
from nanopnp.post.export import (
    SolutionFields,
    field_scale,
    fields_of,
    read_solution_fields,
    write_solution_fields,
)
from nanopnp.post.fields import (
    RELATIVE_FLOOR_SHARE,
    FieldDifference,
    FieldInfo,
    field_at,
    field_difference,
    field_grid,
    field_values,
    joint_range,
    subdivided,
)

# The two runs differ in lumen radius, membrane thickness, box and mesh size.
FIRST = CylinderPore(pore_radius_nm=2.0, membrane_thickness_nm=6.0, reservoir_radius_nm=10.0)
SECOND = CylinderPore(pore_radius_nm=2.5, membrane_thickness_nm=8.0, reservoir_radius_nm=12.0)

# Round-off of a linear field read through a P2 Set and the cell's basis.
EXACT = 1e-10

# A dyadic step: a window of this width has its one cell's centre 2^-10 nm, about 10^-3 nm,
# from its edge, with no rounding in the grid's arithmetic.
STEP_NM = 2.0**-9

Linear = Callable[[Numeric, Numeric], Numeric]


def _linear(a: float, b: float, c: float) -> Linear:
    def evaluate(r: Numeric, z: Numeric) -> Numeric:
        return a * r + b * z + c

    return evaluate


FIRST_FIELDS: dict[str, Linear] = {
    "potential": _linear(0.4, -0.3, 0.1),
    "c_Na+": _linear(-0.02, 0.05, 1.0),
    "c_Cl-": _linear(0.03, 0.01, 1.2),
    "velocity_r": _linear(0.2, 0.1, -0.3),
    "velocity_z": _linear(-0.1, 0.6, 0.2),
    "pressure": _linear(0.8, -1.3, 0.25),
}

SECOND_FIELDS: dict[str, Linear] = {
    "potential": _linear(-0.2, 0.5, -0.4),
    "c_Na+": _linear(0.04, -0.02, 0.9),
    "c_Cl-": _linear(-0.01, 0.07, 1.1),
    "velocity_r": _linear(0.5, -0.2, 0.1),
    "velocity_z": _linear(0.3, 0.2, -0.5),
    "pressure": _linear(-0.6, 0.9, 1.5),
}

# Quantity, the model field it reads, and the attribute it is written under.
QUANTITIES: tuple[tuple[str, str], ...] = (
    ("potential", "potential"),
    ("c_Na+_mol_m3", "c_Na+"),
    ("c_Cl-_mol_m3", "c_Cl-"),
    ("u_r", "velocity_r"),
    ("u_z", "velocity_z"),
    ("p_Pa", "pressure"),
)


def _populated(mesh: Mesh, values: dict[str, Linear]) -> ModelSolution:
    import ngsolve as ngs

    model = create("epnp-ns")
    space = model.space(mesh)
    state = model.cold_state(mesh)
    fluid = mesh.Materials(ELECTROLYTE_DOMAINS)
    for field, component in zip(model.fields, state.components, strict=True):
        if field.element == "number":
            continue
        target: Expression = (
            ngs.CF((values["velocity_r"](ngs.x, ngs.y), values["velocity_z"](ngs.x, ngs.y)))
            if field.element == "vector_h1"
            else values[field.name](ngs.x, ngs.y)
        )
        if field.domain is None:
            component.Set(target)
        else:
            component.Set(target, definedon=fluid)
    distance = ngs.GridFunction(ngs.H1(mesh, order=2))
    distance.Set(ngs.CF(1.0))
    return ModelSolution(model=model, space=space, state=state, wall_distance_nm=distance)


@pytest.fixture(scope="module", params=[False, True], ids=["whole", "split"])
def runs(
    request: pytest.FixtureRequest,
) -> Iterator[tuple[SolutionFields, SolutionFields, ModelSolution]]:
    # The pressure solved whole, and less the ions' osmotic part.
    with pytest.MonkeyPatch.context() as patched:
        patched.setattr(coupled_model, "SPLIT_PRESSURE", request.param)
        yield _two_runs()


def _two_runs() -> tuple[SolutionFields, SolutionFields, ModelSolution]:
    first = _populated(mesh_cylinder_pore(FIRST, maxh_nm=4.0, wall_h_nm=1.0), FIRST_FIELDS)
    second = _populated(mesh_cylinder_pore(SECOND, maxh_nm=3.0, wall_h_nm=0.7), SECOND_FIELDS)
    return fields_of(first), fields_of(second), first


def _scale(field: str, solution: ModelSolution) -> float:
    model_field = "velocity" if field.startswith("velocity") else field
    return field_scale(model_field, solution.model.scales)


def _expected(
    fields: dict[str, Linear], field: str, solution: ModelSolution, r: Numeric, z: Numeric
) -> np.ndarray:
    # What a run reads of the linear unknown set: a split pressure adds R T sum_i (c_i - c_0).
    found = np.asarray(_scale(field, solution) * fields[field](r, z))
    if field == "pressure" and solution.model.splits_pressure:
        excess = fields["c_Na+"](r, z) + fields["c_Cl-"](r, z) - 2.0
        scales = solution.model.scales
        found = found + FARADAY * scales.potential_V * scales.concentration_mol_m3 * excess
    return found


def _one_cell(r_nm: float, z_nm: float) -> tuple[float, float, float, float]:
    """Return a window whose one cell is centred on ``(r_nm, z_nm)``."""
    half = 0.5 * STEP_NM
    return (r_nm - half, r_nm + half, z_nm - half, z_nm + half)


def test_fr32_each_fields_difference_is_the_analytic_one_on_the_overlap(
    runs: tuple[SolutionFields, SolutionFields, ModelSolution],
) -> None:
    # A P2 field holds a linear one, and the split reads it exactly: a wrong weight, a swapped
    # run or a node read from the other mesh moves the difference by far more than round-off.
    first, second, solution = runs
    for quantity, field in QUANTITIES:
        found = field_difference(first, second, quantity, cells=20_000)
        r, z = np.meshgrid(found.r_nm, found.z_nm)
        analytic = _expected(FIRST_FIELDS, field, solution, r, z)
        expected = _expected(SECOND_FIELDS, field, solution, r, z) - analytic
        kept = np.isfinite(found.difference)
        assert kept.sum() > 10_000, quantity
        span = np.ptp(expected[kept])
        np.testing.assert_allclose(
            found.difference[kept], expected[kept], rtol=0.0, atol=EXACT * span, err_msg=quantity
        )
        np.testing.assert_allclose(
            found.first[kept],
            analytic[kept],
            rtol=0.0,
            atol=EXACT * np.ptp(found.first[kept]),
            err_msg=quantity,
        )


@pytest.mark.parametrize(
    ("lumen_nm", "half_nm", "radius_nm"),
    [(3.5, 7.0, 250.0), (3.5, 7.0, 20_000.0), (1.0, 5_000.0, 6_000.0), (3.5, 7.0, 5.0)],
)
def test_ver125_d_a_differences_cells_stay_small_in_the_pore_and_bounded_in_any_reservoir(
    lumen_nm: float, half_nm: float, radius_nm: float
) -> None:
    # Of one size, a reservoir of 250 nm gives the pore cells of 0.35 nm, or memory 10⁸ of them.
    nm = 1e-9
    corners = nm * np.array([[0.0, -radius_nm], [radius_nm, radius_nm]])
    fields = cast(
        SolutionFields,
        SimpleNamespace(fluid=(corners,), wall_extent_nm=(lumen_nm, half_nm)),
    )
    grid = difference_grid(fields, fields, 250_000)
    _, right, low, high = pore_window(fields)
    sizes = [np.diff(edges) for edges in (grid.r_edges_nm, grid.z_edges_nm)]
    assert len(sizes[0]) * len(sizes[1]) <= DIFFERENCE_CELLS
    assert all((each > 0.0).all() for each in sizes)
    assert grid.box_nm == pytest.approx((0.0, radius_nm, -radius_nm, radius_nm), rel=1e-12)
    fine = np.sqrt(right * (high - low) / 250_000)
    assert sizes[0][0] == pytest.approx(fine, rel=0.02)
    assert sizes[1][len(sizes[1]) // 2] == pytest.approx(fine, rel=0.02)
    if radius_nm == 250.0:
        assert fine < 0.035
        assert sizes[0][-1] == pytest.approx(1.0, abs=0.1)
        assert sizes[1][0] == pytest.approx(1.0, abs=0.1)


def test_ver125_d_a_difference_on_cells_of_two_sizes_is_the_analytic_one(
    runs: tuple[SolutionFields, SolutionFields, ModelSolution],
) -> None:
    # A centre taken from cells of one size, or a point put in another mesh cell by the dense
    # points of the close-up, moves a linear field by far more than round-off.
    first, second, solution = runs
    grid = difference_grid(first, second, 10_000)
    found = grid.sample(first, second, "potential")
    r = 0.5 * (grid.r_edges_nm[:-1] + grid.r_edges_nm[1:])
    z = 0.5 * (grid.z_edges_nm[:-1] + grid.z_edges_nm[1:])
    at_r, at_z = np.meshgrid(r, z)
    fields = SECOND_FIELDS["potential"], FIRST_FIELDS["potential"]
    expected = _scale("potential", solution) * (fields[0](at_r, at_z) - fields[1](at_r, at_z))
    kept = np.isfinite(found.difference)
    assert kept.sum() > 10_000
    np.testing.assert_allclose(
        found.difference[kept], expected[kept], rtol=0.0, atol=EXACT * np.ptp(expected[kept])
    )


def _graded_fields(radius_nm: float) -> SolutionFields:
    """Return a linear pressure on 6-node cells, 36,000 of them within 8 nm of the axis."""
    far = np.geomspace(8.0, radius_nm, 30)[1:]
    r = np.concatenate([np.linspace(0.0, 8.0, 91), far])
    half = np.concatenate([np.linspace(0.0, 14.0, 101), np.geomspace(14.0, radius_nm, 30)[1:]])
    z = np.concatenate([-half[:0:-1], half])
    at = np.arange(r.size * z.size).reshape(z.size, r.size)
    a, b, c, d = (each.ravel() for each in (at[:-1, :-1], at[:-1, 1:], at[1:, 1:], at[1:, :-1]))
    corners = np.concatenate([np.column_stack([a, b, c]), np.column_stack([a, c, d])])
    points = np.column_stack([np.tile(r, z.size), np.repeat(z, r.size)])
    edges = np.sort(np.concatenate([corners[:, [0, 1]], corners[:, [1, 2]], corners[:, [2, 0]]]))
    own, index = np.unique(edges, axis=0, return_inverse=True)
    middles = at.size + index.reshape(3, -1).T
    points = np.concatenate([points, points[own].mean(axis=1)])
    pressure = FIRST_FIELDS["pressure"](points[:, 0], points[:, 1])
    empty: dict[str, np.ndarray] = {}
    cells = np.column_stack([corners, middles])
    return SolutionFields(
        model="epnp-ns",
        whole=(1e-9 * points, cells, empty),
        fluid=(1e-9 * points, cells, {"p_Pa": np.asarray(pressure)}),
        wall_extent_nm=(3.5, 7.0),
        info={"p_Pa": FieldInfo(order=2, logarithmic=False)},
    )


def test_ver125_d_a_difference_in_a_reservoir_of_20_um_is_read_in_bounded_memory() -> None:
    # A quarter of a million points in the close-up fell in one bucket of a table over the whole
    # box, each tested against every triangle there at once: gigabytes, or a server stopped.
    fields = _graded_fields(20_000.0)
    grid = difference_grid(fields, fields, 250_000)
    tracemalloc.start()
    try:
        found = grid.sample(fields, fields, "p_Pa")
        peak = tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()
    assert peak < 1e9
    at_r, at_z = np.meshgrid(found.r_nm, found.z_nm)
    expected = np.asarray(FIRST_FIELDS["pressure"](at_r, at_z))
    # Each block of the grid stands in its own place.
    np.testing.assert_allclose(found.second, expected, rtol=0.0, atol=EXACT * np.ptp(expected))
    assert found.difference.shape == expected.shape and not found.difference.any()


def test_fr32_one_run_against_itself_differs_by_exactly_zero(
    runs: tuple[SolutionFields, SolutionFields, ModelSolution],
) -> None:
    # Any asymmetry in reading the two runs (a different split, a different set) shows here; the
    # second copy is sampled again from the state, so no array is shared with the first.
    first, _, solution = runs
    again = fields_of(solution)
    for quantity, _ in QUANTITIES:
        found = field_difference(first, again, quantity, cells=20_000)
        kept = np.isfinite(found.difference)
        assert kept.any()
        assert (found.difference[kept] == 0.0).all(), quantity


def test_fr32_a_cell_is_kept_only_inside_both_fluids(
    runs: tuple[SolutionFields, SolutionFields, ModelSolution],
) -> None:
    # About 10^-3 nm either side of each run's wall: a mask from one run alone, or from the whole
    # domain, keeps a cell in a membrane.
    first, second, _ = runs
    inside = 1.0 - 2.0**-10
    for centre, kept in (
        ((FIRST.pore_radius_nm - 2.0**-10, 0.0), True),
        ((FIRST.pore_radius_nm + 2.0**-10, 0.0), False),
        ((SECOND.pore_radius_nm - 2.0**-10, 0.0), False),
        ((5.0, SECOND.half_thickness_nm - 2.0**-10), False),
        ((5.0, SECOND.half_thickness_nm + 2.0**-10), True),
        ((inside, FIRST.half_thickness_nm + 1.0), True),
    ):
        for quantity in ("potential", "c_Na+_mol_m3"):
            found = field_difference(first, second, quantity, window_nm=_one_cell(*centre), cells=1)
            assert found.difference.shape == (1, 1)
            assert np.isfinite(found.difference[0, 0]) == kept, (centre, quantity)


def test_fr32_the_potential_is_masked_to_the_fluids_overlap(
    runs: tuple[SolutionFields, SolutionFields, ModelSolution],
) -> None:
    # The potential is solved on the membrane too; its difference there would compare a solid's
    # field with a fluid's.
    first, second, _ = runs
    in_first_membrane = (FIRST.pore_radius_nm + 0.25, 0.0)
    assert np.isfinite(field_at(first, "potential", *in_first_membrane))
    assert np.isfinite(field_at(second, "potential", *in_first_membrane))
    assert np.isnan(field_at(first, "c_Na+_mol_m3", *in_first_membrane))
    found = field_difference(
        first, second, "potential", window_nm=_one_cell(*in_first_membrane), cells=1
    )
    assert np.isnan(found.difference[0, 0])


def test_fr32_the_grid_is_the_rule_over_both_boxes_overlap(
    runs: tuple[SolutionFields, SolutionFields, ModelSolution],
) -> None:
    # A grid over either run's box alone would read the other past its domain, and one off the
    # rule would place the map's cells where its axes do not say.
    first, second, _ = runs
    half = FIRST.half_thickness_nm + FIRST.reservoir_radius_nm
    box = (0.0, FIRST.reservoir_radius_nm, -half, half)
    for pair in ((first, second), (second, first)):
        found = field_difference(*pair, "potential", window_nm=(-5.0, 30.0, -40.0, 40.0), cells=400)
        width, height = box[1] - box[0], box[3] - box[2]
        spacing = np.sqrt(width * height / 400)
        n_r, n_z = int(np.ceil(width / spacing)), int(np.ceil(height / spacing))
        np.testing.assert_allclose(
            found.r_nm, box[0] + (np.arange(n_r) + 0.5) * width / n_r, rtol=0, atol=1e-9
        )
        np.testing.assert_allclose(
            found.z_nm, box[2] + (np.arange(n_z) + 0.5) * height / n_z, rtol=0, atol=1e-9
        )
        assert found.difference.shape == (n_z, n_r)


def test_fr32_a_point_on_the_axis_is_read_and_one_off_the_mesh_is_nan(
    runs: tuple[SolutionFields, SolutionFields, ModelSolution],
) -> None:
    # The axial cut reads r = 0, which lies on the cells' boundary edges: a point lost there
    # empties the cut. A probe typed 10 um away, or not a number, sized the bucket table to the
    # gap, gigabytes, and a point past the box must read nothing rather than a nearby cell.
    first, _, solution = runs
    half = FIRST.half_thickness_nm + FIRST.reservoir_radius_nm
    axis_z = np.array([-half, -FIRST.half_thickness_nm, 0.0, 1.7, FIRST.half_thickness_nm, half])
    for quantity, field in (("potential", "potential"), ("c_Na+_mol_m3", "c_Na+")):
        found = field_at(first, quantity, np.zeros_like(axis_z), axis_z)
        expected = _scale(field, solution) * FIRST_FIELDS[field](0.0, axis_z)
        np.testing.assert_allclose(found, expected, rtol=0.0, atol=EXACT * np.abs(expected).max())
    found = field_at(
        first,
        "potential",
        np.array([1.0, 1.0e4, np.nan, FIRST.reservoir_radius_nm + 2.0**-10]),
        np.array([0.0, 1.0e4, 0.0, 0.0]),
    )
    assert np.isfinite(found[0]) and np.isnan(found[1:]).all()


def test_a_quadratic_differenced_against_zero_reads_as_itself_between_the_nodes(
    runs: tuple[SolutionFields, SolutionFields, ModelSolution],
) -> None:
    # r^2 + z^2 is the cells' own quadratic: a read linear on the split, or a basis paired with
    # the wrong node, misses it between the nodes. The mask is held to the cells' own corners.
    first, _, _ = runs
    points, cells, _ = first.fluid
    r_nm, z_nm = points[:, 0] * 1e9, points[:, 1] * 1e9
    info = {**{key: first.info[key] for key in first.whole[2]}, "c_Na+_mol_m3": FieldInfo(2)}
    quadratic = SolutionFields(
        model=first.model,
        whole=first.whole,
        fluid=(points, cells, {"c_Na+_mol_m3": r_nm**2 + z_nm**2}),
        info=info,
    )
    zero = SolutionFields(
        model=first.model,
        whole=first.whole,
        fluid=(points.copy(), cells.copy(), {"c_Na+_mol_m3": np.zeros(len(points))}),
        info=info,
    )
    found = field_difference(
        zero, quadratic, "c_Na+_mol_m3", window_nm=(0.0, 4.0, -5.0, 5.0), cells=300
    )
    grid_r, grid_z = np.meshgrid(found.r_nm, found.z_nm)
    at = np.column_stack([grid_r.ravel(), grid_z.ravel()])
    vertices = np.column_stack([r_nm, z_nm])
    # The split the figures shade on: a cell's three corner triangles and its middle one, on its
    # vertices and its edges' midpoints. A midside node paired with the wrong edge fails this.
    a, b, c = (vertices[cells[:, k]] for k in range(3))
    ab, bc, ca = 0.5 * (a + b), 0.5 * (b + c), 0.5 * (c + a)
    tiling = np.concatenate(
        [
            np.stack(corner, axis=1)
            for corner in ((a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca))
        ]
    )
    np.testing.assert_allclose(vertices[subdivided(cells)], tiling, rtol=0.0, atol=1e-12)
    corners = vertices[cells[:, :3]]
    v0, e1, e2 = corners[:, 0], corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0]
    inverse = np.linalg.inv(np.stack([e1, e2], axis=2))
    local = np.einsum("tij,ptj->pti", inverse, at[:, None, :] - v0[None])
    weights = np.concatenate([1.0 - local.sum(axis=2, keepdims=True), local], axis=2)
    inside = (weights >= -1e-12).all(axis=2).any(axis=1).reshape(grid_r.shape)
    np.testing.assert_array_equal(np.isfinite(found.difference), inside)
    assert inside.sum() > 100
    np.testing.assert_allclose(
        found.difference[inside], (grid_r**2 + grid_z**2)[inside], rtol=1e-12, atol=1e-12
    )


def test_fr32_one_runs_map_and_the_joint_range(
    runs: tuple[SolutionFields, SolutionFields, ModelSolution],
) -> None:
    # One run's map spans its own field's box; the pair's range spans both runs' nodal values.
    first, second, solution = runs
    r, z, values = field_grid(first, "c_Na+_mol_m3", cells=5_000)
    grid_r, grid_z = np.meshgrid(r, z)
    kept = np.isfinite(values)
    expected = _scale("c_Na+", solution) * FIRST_FIELDS["c_Na+"](grid_r, grid_z)
    np.testing.assert_allclose(
        values[kept], expected[kept], rtol=0.0, atol=EXACT * np.ptp(expected[kept])
    )
    low, high = joint_range(first, second, "potential")
    nodal = np.concatenate([first.whole[2]["phi_V"], second.whole[2]["phi_V"]])
    assert (low, high) == (nodal.min(), nodal.max())


def test_fr27_a_fields_file_reads_back_array_equal_with_its_solve(
    runs: tuple[SolutionFields, SolutionFields, ModelSolution], tmp_path: Path
) -> None:
    # The server samples maps from this file alone: a dropped set, a renamed attribute or a lost
    # bulk value would draw another run's field, or none, without NGSolve to notice.
    first, _, _ = runs
    path = write_solution_fields(first, tmp_path / "fields.npz", solve="a" * 64)
    read, solve = read_solution_fields(path)
    assert solve == "a" * 64
    with np.load(path, allow_pickle=False) as handle:
        assert json.loads(str(handle["header"]))["schema"] == "nanopnp/solved-fields/v0.10"
    assert read.model == first.model
    assert read.wall_extent_nm == first.wall_extent_nm
    assert read.bulk_mol_m3 == first.bulk_mol_m3
    assert read.info == first.info
    for held, written in ((read.whole, first.whole), (read.fluid, first.fluid)):
        np.testing.assert_array_equal(held[0], written[0])
        np.testing.assert_array_equal(held[1], written[1])
        assert held[2].keys() == written[2].keys()
        for key, values in written[2].items():
            np.testing.assert_array_equal(held[2][key], values)
    assert not list(tmp_path.glob("*.partial.npz"))


def test_fr25_a_contributed_deviation_is_listed_and_none_is_said_only_at_count_zero(
    tmp_path: Path,
) -> None:
    model = AnalysisModel(Project.create(tmp_path / "project"))
    run = tmp_path / "run"
    run.mkdir()
    contributed = {"source": "mesh", "description": "an imported mesh, not generated"}
    for group, expected in (
        (
            {"count": 1, "switches": [], "contributed": [contributed]},
            ["mesh: an imported mesh, not generated"],
        ),
        ({"count": 0, "switches": [], "contributed": []}, []),
        ({"switches": [], "contributed": []}, [UNKNOWN_DEVIATIONS]),
        (
            {"count": 2, "switches": [], "contributed": [contributed]},
            [
                "mesh: an imported mesh, not generated",
                "1 more counted in the manifest and not described",
            ],
        ),
    ):
        (run / MANIFEST_FILENAME).write_text(json.dumps({"deviations": group}), encoding="utf-8")
        assert model.deviations(run) == expected


def test_ver112_c_each_arrow_is_the_located_read_and_the_linear_vectors_closed_form(
    runs: tuple[SolutionFields, SolutionFields, ModelSolution],
) -> None:
    # A swapped component, a scale lost or a grid shifted by half a cell moves an arrow by far
    # more than round-off; a point in the membrane would draw the flow where none is solved.
    first, _, solution = runs
    window = (0.0, 6.0, -8.0, 8.0)
    arrows = field_arrows(first, "u_m_s", window, across=24)
    located = first.locate(arrows.r_nm, arrows.z_nm)
    np.testing.assert_array_equal(arrows.v_r, located.read("u_m_s", 0))
    np.testing.assert_array_equal(arrows.v_z, located.read("u_m_s", 1))
    scale = _scale("velocity_r", solution)
    for found, field in ((arrows.v_r, "velocity_r"), (arrows.v_z, "velocity_z")):
        expected = scale * FIRST_FIELDS[field](arrows.r_nm, arrows.z_nm)
        np.testing.assert_allclose(found, expected, rtol=1e-12, atol=1e-12 * np.abs(expected).max())
    side = 6.0 / 24
    steps = np.diff(np.unique(arrows.r_nm))
    np.testing.assert_allclose(steps, side, rtol=0.0, atol=1e-12)
    np.testing.assert_allclose(np.diff(np.unique(arrows.z_nm)), side, rtol=0.0, atol=1e-12)
    # The membrane spans r > the pore's radius at |z| < its half thickness: no arrow there.
    in_membrane = (arrows.r_nm > FIRST.pore_radius_nm) & (
        np.abs(arrows.z_nm) < FIRST.half_thickness_nm
    )
    assert not in_membrane.any()
    every = 24 * int(np.floor(16.0 / side + 1e-9))
    assert 0 < len(arrows.r_nm) < every


def test_ver112_k_a_cuts_lowest_and_highest_are_the_linear_fields_at_the_lines_ends_in_the_fluid(
    runs: tuple[SolutionFields, SolutionFields, ModelSolution],
) -> None:
    # A lowest and a highest swapped, a cut read along the wrong axis, or a sample in the membrane
    # counted gives a value the closed form at the line's end does not.
    first, _, solution = runs
    z_nm = field_values(first, "potential")[0][:, 1] / 1e-9
    low, high = cut_extremes(first, "potential", "r", 0.0)
    assert low is not None and high is not None
    # The potential falls along z: its lowest at the box's top, its highest at its bottom.
    assert low[0] == pytest.approx(z_nm.max(), abs=1e-12)
    assert high[0] == pytest.approx(z_nm.min(), abs=1e-12)
    scale = _scale("potential", solution)
    for place, value in (low, high):
        expected = scale * FIRST_FIELDS["potential"](0.0, place)
        assert value == pytest.approx(expected, rel=1e-12, abs=1e-12 * abs(scale))
    low, high = cut_extremes(first, "c_Na+_mol_m3", "z", 0.0)
    assert low is not None and high is not None
    # Across the pore's middle the fluid ends at its radius: the lowest stands at the last sample
    # inside it, the highest on the axis.
    step = FIRST.reservoir_radius_nm / (CUTLINE_POINTS - 1)
    assert FIRST.pore_radius_nm - step < low[0] <= FIRST.pore_radius_nm + 1e-12
    assert high[0] == 0.0
    scale = _scale("c_Na+", solution)
    for place, value in (low, high):
        expected = scale * FIRST_FIELDS["c_Na+"](place, 0.0)
        assert value == pytest.approx(expected, rel=1e-12)
    assert cut_extremes(first, "c_Na+_mol_m3", "z", 10 * z_nm.max()) == (None, None)


def test_ver112_d_the_revolved_faces_are_the_map_at_0_and_270_degrees_and_the_shell_its_outline(
    runs: tuple[SolutionFields, SolutionFields, ModelSolution],
) -> None:
    # A sine and a cosine swapped, an angle in degrees read as radians, or a face's triangles not
    # offset to its own nodes draws a revolution that looks whole and is not the map.
    first, _, _ = runs
    points_m, cells, values = first.fluid[0], first.fluid[1], first.fluid[2]["c_Na+_mol_m3"]
    points = points_m[:, :2] * 1e9
    triangles = subdivided(cells)
    outline = fluid_outline_nm(first)
    turned = revolved(points, triangles, values, outline, sweep_deg=270.0, steps=12)
    count = len(points)
    r, z = points[:, 0], points[:, 1]
    np.testing.assert_allclose(
        turned.faces.points[:count], np.column_stack([r, np.zeros(count), z]), atol=1e-12
    )
    np.testing.assert_allclose(
        turned.faces.points[count:], np.column_stack([np.zeros(count), -r, z]), atol=1e-12
    )
    np.testing.assert_array_equal(
        turned.faces.triangles, np.concatenate([triangles, triangles + count])
    )
    assert turned.faces.values is not None
    np.testing.assert_array_equal(turned.faces.values, np.concatenate([values, values]))

    ends = outline.reshape(-1, 2, 2)
    rings = turned.shell.points.reshape(len(ends), 13, 2, 3)
    theta = np.deg2rad(270.0) * np.arange(13) / 12
    for end in (0, 1):
        radius, height = ends[:, end, 0][:, None], ends[:, end, 1][:, None]
        np.testing.assert_allclose(rings[:, :, end, 0], radius * np.cos(theta), atol=1e-12)
        np.testing.assert_allclose(rings[:, :, end, 1], radius * np.sin(theta), atol=1e-12)
        np.testing.assert_allclose(rings[:, :, end, 2], np.broadcast_to(height, (len(ends), 13)))
    assert turned.shell.values is None
    assert turned.shell.triangles.shape == (2 * 12 * len(ends), 3)
    # Each band's two triangles cover its quad: the four corners of the band, no other node.
    corners = turned.shell.triangles.reshape(2, len(ends), 12, 3)
    for segment, band in ((0, 0), (len(ends) - 1, 11)):
        held = set(corners[0, segment, band]) | set(corners[1, segment, band])
        base = (segment * 13 + band) * 2
        assert held == {base, base + 1, base + 2, base + 3}


def _scaled_pair(
    runs: tuple[SolutionFields, SolutionFields, ModelSolution], factor: float
) -> FieldDifference:
    # A = z^2, a quadratic the cells hold exactly that is zero at z = 0, and B = factor * A on
    # the same nodes: B - A over |A| is factor - 1 wherever |A| clears the floor.
    first, _, _ = runs
    points, cells, _ = first.fluid
    z_nm = points[:, 1] * 1e9
    info = {**{key: first.info[key] for key in first.whole[2]}, "c_Na+_mol_m3": FieldInfo(2)}
    one, two = (
        SolutionFields(
            model=first.model,
            whole=first.whole,
            fluid=(points.copy(), cells.copy(), {"c_Na+_mol_m3": scale * z_nm**2}),
            info=info,
        )
        for scale in (1.0, factor)
    )
    return field_difference(one, two, "c_Na+_mol_m3", window_nm=(0.0, 4.0, -5.0, 5.0), cells=40_000)


def _held_to_the_floor(found: FieldDifference, fraction: np.ndarray, floor: float) -> None:
    size = np.abs(found.first)
    above, below = size > floor, size < floor
    # Both sides of the floor are read, so a floor applied everywhere or nowhere fails.
    assert above.sum() > 100 and below.sum() > 10
    np.testing.assert_allclose(fraction[above], 0.1, rtol=0.0, atol=1e-12)
    np.testing.assert_allclose(
        fraction[below], found.difference[below] / floor, rtol=0.0, atol=1e-12
    )
    np.testing.assert_array_equal(np.isnan(fraction), np.isnan(found.difference))


def test_ver114_e_a_relative_difference_is_the_share_above_the_default_floor_and_over_it_below(
    runs: tuple[SolutionFields, SolutionFields, ModelSolution],
) -> None:
    # A floor of another share, or of the second run's size, moves the cells near z = 0; a share
    # of the difference rather than of the first run is 0.1/1.1 everywhere.
    found = _scaled_pair(runs, 1.1)
    fraction, floor = found.relative()
    assert floor == RELATIVE_FLOOR_SHARE * np.nanmax(np.abs(found.first))
    _held_to_the_floor(found, fraction, floor)


def test_ver114_e_a_relative_difference_takes_the_floor_given(
    runs: tuple[SolutionFields, SolutionFields, ModelSolution],
) -> None:
    # The group's floor in the quantity's unit replaces the default share, not adds to it.
    found = _scaled_pair(runs, 1.1)
    fraction, floor = found.relative(0.5)
    assert floor == 0.5
    _held_to_the_floor(found, fraction, floor)


def test_ver114_e_a_first_run_zero_everywhere_has_no_relative_difference(
    runs: tuple[SolutionFields, SolutionFields, ModelSolution],
) -> None:
    # A zero first run makes the default floor zero: the map would divide by zero, or show the
    # bare difference as though it were a share.
    found = _scaled_pair(runs, 1.1)
    zero = FieldDifference(
        quantity=found.quantity,
        unit=found.unit,
        r_nm=found.r_nm,
        z_nm=found.z_nm,
        first=np.where(np.isnan(found.first), np.nan, 0.0),
        second=found.second,
        difference=found.second,
    )
    fraction, floor = zero.relative()
    assert floor == 0.0
    assert np.isnan(fraction).all()
