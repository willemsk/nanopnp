"""Figures: the registry's classification and the data layer's unit conversions (FR-30)."""

from __future__ import annotations

import dataclasses
import gc
import importlib

import numpy as np
import pytest

from nanopnp.core.errors import InvalidValueError
from nanopnp.core.stages import FIGURE_FREE, STAGES, figure_target, walk_order
from nanopnp.materials.electrolyte import CorrectionChoice, CorrectionSwitches, Electrolyte
from nanopnp.mesh.adapter import MeshData
from nanopnp.mesh.quality import element_quality
from nanopnp.plot import data
from nanopnp.post.fields import FieldInfo, SolutionFields


def test_figure_classification_both_ways() -> None:
    entries = dict(STAGES.items())
    for name in walk_order():
        declared = entries[name].figure is not None
        assert declared != (name in FIGURE_FREE), name
    targets = [entry.figure for entry in entries.values() if entry.figure is not None]
    targets.append(figure_target("nanopnp/sweep/v0.5"))
    assert all(target is not None for target in targets)
    for target in targets:
        module_name, _, attribute = str(target).partition(":")
        assert callable(getattr(importlib.import_module(module_name), attribute)), target


def test_structure_atoms_land_at_r_hypot_in_metres() -> None:
    # An atom at x = 3, y = 4 nm sits 5 nm from the axis; swapping r with x would give 3.
    r, z = data.atoms_r_z_m(np.array([[[3.0, 4.0, -2.0]]]))
    assert r[0] == pytest.approx(5.0e-9, rel=1e-12)
    assert z[0] == pytest.approx(-2.0e-9, rel=1e-12)


def test_mesh_size_and_sicn_are_si_per_element() -> None:
    # Two triangles of different size: a per-mesh scalar or a nm value would fail one of them.
    vertices = np.array([[0.0, 0.0], [2.0, 0.0], [0.0, 2.0], [4.0, 4.0]])
    triangles = np.array([[0, 1, 2], [1, 3, 2]])
    mesh = MeshData(
        vertices=vertices,
        triangles=triangles,
        triangle_material=np.zeros(2, dtype=np.int64),
        materials=("electrolyte",),
        edges=np.zeros((0, 2), dtype=np.int64),
        edge_group=np.zeros(0, dtype=np.int64),
        boundaries=(),
    )
    elements = data.mesh_elements(mesh)
    longest = [2.0 * np.sqrt(2.0), np.hypot(2.0, 4.0)]
    np.testing.assert_allclose(elements.size_m, np.array(longest) * 1e-9, rtol=1e-12)
    np.testing.assert_allclose(elements.sicn, element_quality(mesh).sicn, rtol=1e-12)
    np.testing.assert_allclose(elements.vertices_m, vertices * 1e-9, rtol=1e-12)


@pytest.mark.parametrize("driver", ["average", "ionic_strength"])
def test_correction_curve_follows_the_declared_driver(driver: str) -> None:
    electrolyte = Electrolyte.from_parameter_file("willems2020_nacl", driver=driver)
    curves = data.correction_curves(
        electrolyte.corrections,
        driver=electrolyte.driver,
        concentration_M=0.15,
        validity_M=electrolyte.validity_M,
    )
    assert curves
    for curve in curves:
        model = electrolyte.corrections[curve.name]
        far = np.full_like(curve.driver_M, data.FAR_FROM_WALL_NM)
        np.testing.assert_allclose(curve.factor_vs_driver, model.evaluate(curve.driver_M, far))
        at = np.full_like(curve.distance_m, 0.15)
        np.testing.assert_allclose(
            curve.factor_vs_distance, model.evaluate(at, curve.distance_m * 1e9), rtol=1e-12
        )
        assert curve.distance_m[0] == 0.0
        assert curve.validity_M == model.validity_M
        assert ("ionic strength" in curve.driver_label) == (driver == "ionic_strength")


def _ion_wall(d_nm: np.ndarray) -> np.ndarray:
    # The shipped set's ion wall function, 1 - exp(-6.2 (d + 0.01)) (PHY-10).
    return 1.0 - np.exp(-6.2 * (d_nm + 0.01))


def _viscosity_wall(d_nm: np.ndarray) -> np.ndarray:
    # The viscosity's own wall form, 1 + exp(-3.36 (d - 0.147)), with a minus sign.
    return 1.0 + np.exp(-3.36 * (d_nm - 0.147))


@pytest.mark.parametrize("concentration_M", [0.15, 2.0])
def test_ver118_wall_factor_is_the_wall_form_alone_at_any_driver(concentration_M: float) -> None:
    # A wall factor carrying f^c would move with the driver and miss the closed form.
    electrolyte = Electrolyte.from_parameter_file("willems2020_nacl")
    curves = {curve.name: curve for curve in data.case_curves(electrolyte, concentration_M)}
    d_nm = curves["viscosity"].distance_m * 1e9
    for name in ("diffusivity:Na+", "diffusivity:Cl-", "mobility:Na+", "mobility:Cl-"):
        np.testing.assert_allclose(curves[name].wall_factor, _ion_wall(d_nm), rtol=1e-12)
    np.testing.assert_allclose(curves["viscosity"].wall_factor, _viscosity_wall(d_nm), rtol=1e-12)
    for name in ("density", "permittivity"):
        assert np.all(curves[name].wall_factor == 1.0), name


def test_ver118_wall_factor_is_bit_for_bit_the_same_at_two_drivers() -> None:
    electrolyte = Electrolyte.from_parameter_file("willems2020_nacl")
    low = {curve.name: curve.wall_factor for curve in data.case_curves(electrolyte, 0.15)}
    high = {curve.name: curve.wall_factor for curve in data.case_curves(electrolyte, 2.0)}
    for name, factor in low.items():
        assert np.array_equal(factor, high[name]), name


def test_ver118_wall_factor_is_one_where_the_wall_part_is_off() -> None:
    switches = CorrectionSwitches.for_model("willems2020_nacl")
    off = CorrectionChoice(model="willems2020_nacl", wall=False)
    electrolyte = Electrolyte.from_parameter_file(
        "willems2020_nacl", switches=dataclasses.replace(switches, diffusivity=off, viscosity=off)
    )
    curves = {curve.name: curve for curve in data.case_curves(electrolyte, 0.15)}
    for name in ("viscosity", "diffusivity:Na+", "diffusivity:Cl-"):
        assert np.all(curves[name].wall_factor == 1.0), name
    np.testing.assert_allclose(
        curves["mobility:Na+"].wall_factor,
        _ion_wall(curves["mobility:Na+"].distance_m * 1e9),
        rtol=1e-12,
    )


def test_ver118_wall_factor_leaves_the_curves_against_the_driver_as_they_were() -> None:
    electrolyte = Electrolyte.from_parameter_file("willems2020_nacl")
    for curve in data.case_curves(electrolyte, 0.15):
        model = electrolyte.corrections[curve.name]
        far = np.full_like(curve.driver_M, data.FAR_FROM_WALL_NM)
        assert np.array_equal(curve.factor_vs_driver, model.evaluate(curve.driver_M, far))


def test_sweep_curves_keep_failed_points() -> None:
    # Rows arrive unordered with one failed point; it must stay, flagged, at its axis value.
    rows = [
        {"index": 0, "assignments": {"bias_V": 0.2}, "status": "ok", "quantities": {"I": 4.0}},
        {"index": 1, "assignments": {"bias_V": -0.2}, "status": "ok", "quantities": {"I": -4.0}},
        {"index": 2, "assignments": {"bias_V": 0.0}, "status": "failed", "quantities": None},
    ]
    curves = data.sweep_curves(rows)
    assert curves is not None
    assert curves.axis == "bias_V"
    assert curves.x.tolist() == [-0.2, 0.0, 0.2]
    assert curves.ok.tolist() == [True, False, True]
    assert curves.quantities["I"][[0, 2]].tolist() == [-4.0, 4.0]
    assert np.isnan(curves.quantities["I"][1])


def test_sweep_figure_draws_current_in_nanoamperes_and_scales() -> None:
    # A sweep whose current is in A must reach the I-V panel in nA, and scale must grow the canvas.
    pytest.importorskip("matplotlib")
    from nanopnp.io.artefact import SWEEP_SCHEMA, Artefact
    from nanopnp.plot import figure

    rows = [
        {
            "index": i,
            "assignments": {"boundary_conditions.bias_V": v},
            "status": "ok",
            "quantities": {"current_A": 2e-9 * v, "eof_m3_s": 1e-21 * v},
        }
        for i, v in enumerate([-0.1, 0.1])
    ]
    artefact = Artefact(schema=SWEEP_SCHEMA, parameters={}, summary={"rows": rows})
    drawn = figure(artefact)
    iv, flow = drawn.axes[:2]
    assert iv.get_ylabel() == "I (nA)"
    assert iv.lines[0].get_ydata().tolist() == pytest.approx([-0.2, 0.2])
    assert flow.get_ylabel() == "Q_EOF (µm³/s)"
    assert flow.lines[0].get_ydata().tolist() == pytest.approx([-1e-4, 1e-4])
    assert figure(artefact, scale=2.0).get_size_inches().tolist() == pytest.approx(
        (2 * drawn.get_size_inches()).tolist()
    )


def _p2_square() -> tuple[np.ndarray, np.ndarray]:
    # The unit square in nm as two P2 triangles: four corners, then the five edge midpoints.
    corners = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
    midsides = [(0.5, 0.0), (1.0, 0.5), (0.5, 0.5), (0.5, 1.0), (0.0, 0.5)]
    points_m = np.array(corners + midsides) * 1e-9
    cells = np.array([[0, 1, 2, 4, 5, 6], [0, 2, 3, 6, 7, 8]])
    return points_m, cells


def _fields(
    fluid: dict[str, np.ndarray],
    whole: dict[str, np.ndarray] | None = None,
    bulk_mol_m3: dict[str, float] | None = None,
) -> SolutionFields:
    points_m, cells = _p2_square()
    return SolutionFields(
        model="test",
        whole=(points_m, cells, whole or {}),
        fluid=(points_m, cells, fluid),
        bulk_mol_m3=bulk_mol_m3 or {},
        info={key: FieldInfo(2) for key in {*fluid, *(whole or {})}},
    )


def test_split_cache_does_not_keep_the_field_arrays_alive(monkeypatch: pytest.MonkeyPatch) -> None:
    # A cache that held the arrays would keep every figure's mesh in memory for the process.
    import weakref

    from nanopnp.post import fields

    # Splits an earlier test in this worker built over arrays a bounded cache still holds (the
    # Analysis suite's fields) stay listed, so this test reads a cache of its own.
    monkeypatch.setattr(fields, "_SPLITS", [])
    points_m, cells = _p2_square()
    first = fields.field_split(points_m, cells)
    assert fields.field_split(points_m, cells) is first
    gone = weakref.ref(points_m)
    del points_m
    gc.collect()
    assert gone() is None
    kept_points, kept_cells = _p2_square()
    fields.field_split(kept_points, kept_cells)
    assert [entry[0]() is kept_points for entry in fields._SPLITS] == [True]


def test_radial_cutline_is_masked_outside_the_fluid() -> None:
    # A linear field is exact on the subdivided cells; past r = 1 nm the line leaves the fluid.
    points_m, _ = _p2_square()
    r_nm, z_nm = points_m[:, 0] * 1e9, points_m[:, 1] * 1e9
    fields = _fields({"c_Na_mol_m3": 3.0 + 2.0 * r_nm - z_nm})
    r, values = data.radial_cutline(
        fields, "c_Na_mol_m3", z_nm=0.25, r_nm=np.linspace(0.0, 2.0, 41)
    )
    inside = r <= 1.0
    np.testing.assert_allclose(values[inside], 3.0 + 2.0 * r[inside] - 0.25, rtol=1e-12)
    assert np.isnan(values[~inside]).all()
    # r² is quadratic: only a split through the midsides returns it at the midside nodes.
    quadratic = _fields({"c_Na_mol_m3": r_nm**2})
    _, at_midsides = data.radial_cutline(quadratic, "c_Na_mol_m3", z_nm=0.0, r_nm=np.array([0.5]))
    np.testing.assert_allclose(at_midsides, [0.25], rtol=1e-12)
    # A swapped midside column keeps every node a vertex but overlaps the four sub-triangles.
    _, cells = _p2_square()

    def areas(triangles: np.ndarray) -> np.ndarray:
        a, b, c = (points_m[triangles[:, k]] for k in range(3))
        return np.asarray(
            0.5 * np.abs((b - a)[:, 0] * (c - a)[:, 1] - (c - a)[:, 0] * (b - a)[:, 1])
        )

    np.testing.assert_allclose(
        areas(data.subdivided(cells)).reshape(4, -1).sum(axis=0), areas(cells[:, :3]), rtol=1e-12
    )


def test_potential_panel_is_millivolts_centred_at_zero() -> None:
    # A one-signed potential: TwoSlopeNorm would raise, and a panel in V would read 0.02.
    # A set colour range is in mV too: one taken in V would saturate the whole panel.
    pytest.importorskip("matplotlib")
    from nanopnp.plot.panels import plot_field

    fields = _fields({}, {"phi_V": np.full(9, 0.02)})
    ax = plot_field(fields, "potential")
    image = ax.collections[0]
    np.testing.assert_allclose(np.asarray(image.get_array()), 20.0, rtol=1e-12)
    assert getattr(image.norm, "vcenter", None) == 0.0
    ranged = plot_field(fields, "potential", halfrange=100.0).collections[0]
    assert ranged.norm(20.0) == pytest.approx(0.6, rel=1e-12)


def test_concentration_panel_is_log_relative_to_each_species_bulk() -> None:
    # c = 2 c_bulk reads log10 2 against that species' own bulk, in mol/m3 as the solve imposed it:
    # one bulk for every species, or one in M, would read another number.
    pytest.importorskip("matplotlib")
    from nanopnp.plot.panels import plot_field

    fields = _fields(
        {"c_Na_mol_m3": np.full(9, 200.0), "c_Cl_mol_m3": np.full(9, 50.0)},
        bulk_mol_m3={"c_Na_mol_m3": 100.0, "c_Cl_mol_m3": 25.0},
    )
    for key in ("c_Na_mol_m3", "c_Cl_mol_m3"):
        image = plot_field(fields, key, relative=True).collections[0]
        np.testing.assert_allclose(np.asarray(image.get_array()), np.log10(2.0), rtol=1e-12)
        assert getattr(image.norm, "vcenter", None) == 0.0
    with pytest.raises(InvalidValueError, match="record no bulk"):
        plot_field(_fields({"c_K_mol_m3": np.full(9, 1.0)}), "c_K_mol_m3", relative=True)


def test_fr48_concentration_panel_draws_trans_against_its_own_bulk() -> None:
    # Unequal reservoirs: a trans node at its own bulk, three times cis's, must read 0, not a
    # false log10 3 enrichment against cis's bulk, on the map and on the axial cutline alike.
    pytest.importorskip("matplotlib")
    from nanopnp.plot.panels import plot_axial_cutline, plot_field

    points_m, cells = _p2_square()
    points_m = points_m - np.array([0.0, 0.5e-9])
    below = points_m[:, 1] < 0.0
    assert below.any() and (~below).any()
    concentration = np.where(below, 300.0, 100.0)
    fields = SolutionFields(
        model="test",
        whole=(points_m, cells, {}),
        fluid=(points_m, cells, {"c_Na_mol_m3": concentration}),
        bulk_mol_m3={"c_Na_mol_m3": 100.0},
        trans_bulk_mol_m3={"c_Na_mol_m3": 300.0},
        info={"c_Na_mol_m3": FieldInfo(2)},
    )
    image = plot_field(fields, "c_Na_mol_m3", relative=True).collections[0]
    np.testing.assert_allclose(np.asarray(image.get_array()), 0.0, atol=1e-12)
    line = plot_axial_cutline(fields, "c_Na_mol_m3", r_nm=0.25, relative=True).lines[0]
    z, ratio = np.asarray(line.get_xdata()), np.asarray(line.get_ydata())
    # The P2 field is quadratic between nodes, so only the nodes' heights are exact.
    trans_end, cis_end = ratio[np.argmin(z)], ratio[np.argmax(z)]
    np.testing.assert_allclose([trans_end, cis_end], 0.0, atol=1e-12)


def test_sweep_panels_share_the_cis_referenced_bias_and_keep_failed_points() -> None:
    # Under ground: trans the recorded bias is the assigned one's negative; a failed point
    # records none, and must still be marked at its cis-referenced bias, on every panel alike.
    pytest.importorskip("matplotlib")
    from nanopnp.io.artefact import SWEEP_SCHEMA, Artefact
    from nanopnp.plot import figure

    def row(index: int, bias_V: float, ok: bool) -> dict[str, object]:
        quantities = {"current_A": -1e-9 * bias_V * 10, "eof_m3_s": 1e-21, "bias_V": -bias_V}
        return {
            "index": index,
            "assignments": {"boundary_conditions.bias_V": bias_V},
            "status": "ok" if ok else "failed",
            "quantities": quantities if ok else None,
        }

    rows = [row(0, -0.1, True), row(1, 0.05, False), row(2, 0.1, True)]
    drawn = figure(Artefact(schema=SWEEP_SCHEMA, parameters={}, summary={"rows": rows}))
    iv, flow = drawn.axes[:2]
    assert iv.lines[0].get_xdata().tolist() == pytest.approx([100.0, -50.0, -100.0])
    assert flow.lines[0].get_xdata().tolist() == pytest.approx([100.0, -50.0, -100.0])
    failed = [line for line in iv.lines if line.get_marker() == "x"]
    assert failed[0].get_xdata().tolist() == pytest.approx([-50.0])
    # With no point at a non-zero bias to say which side is ground, its sign is unknown.
    none_ok = data.cis_referenced_bias_V(
        data.SweepCurves(
            axis="boundary_conditions.bias_V",
            x=np.array([0.0, 0.05]),
            ok=np.array([True, False]),
            quantities={"bias_V": np.array([0.0, np.nan])},
        )
    )
    assert none_ok[0] == 0.0 and np.isnan(none_ok[1])


def test_qoi_rows_show_each_quantity_in_its_display_unit() -> None:
    # A species' current takes its mapping's unit; a nested key takes its own, not the parent's.
    from nanopnp.plot.data import qoi_rows

    rows = qoi_rows(
        {
            "current_A": 2e-9,
            "currents_A": {"Na+": 1.5e-9},
            "route_agreement": {"reaction_A": 2e-9, "relative_difference": 1e-5},
            "eof_m3_s": 3e-19,
            "forces": {"total_N": 2.5e-12},
        }
    )
    assert [(row["quantity"], row["value"], row["unit"]) for row in rows] == [
        ("current", "2", "nA"),
        ("currents (Na+)", "1.5", "nA"),
        ("route agreement (reaction)", "2", "nA"),
        ("route agreement (relative difference)", "1e-05", ""),
        ("eof", "0.3", "µm³/s"),
        ("forces (total)", "2.5", "pN"),
    ]
    # A recorded number keeps its four figures where asked, and a count and a zero have none.
    kept = qoi_rows({"bias_V": 0.05, "steps": 12, "drift": 1e-5, "force_N": 0.0}, zeros=True)
    assert [row["value"] for row in kept] == ["50.00", "12", "1.000e-05", "0"]
    # A profile is counted, and a band's two ends are written out.
    long = qoi_rows({"profile": {"z_nm": [0.5] * 201}, "band_nm": [-1.0, 1.0]})
    assert [row["value"] for row in long] == ["201 values", "-1 to 1"]


def test_fr61_qoi_rows_name_the_pores_numbers_and_say_why_one_has_no_value() -> None:
    # "Pore charge" reads as the protein's own charge, and a row dropped hides that it was asked.
    from nanopnp.plot.data import qoi_rows

    # A record's keys are read back sorted, which parts the ions' charge from its total.
    record = {
        "bias_V": 0.0,
        "pore_bulk_charge_e": -0.1,
        "pore_charge_e": -0.5,
        "pore_concentrations_M": {"Cl-": 0.5, "Na+": 0.6},
        "pore_potential_peak_V": -0.02,
        "pore_potential_peak_z_nm": 1.5,
        "pore_potential_peaks": [{"z_nm": 1.5, "potential_V": -0.02}],
        "pore_potential_profile": {"potential_V": [0.0] * 201, "z_nm": [0.5] * 201},
        "pore_wall_charge_e": -0.4,
        "pore_wall_layer_nm3": 67.85,
        "water_conductance_m3_Vs": -1.157e-18,
    }
    rows = [(row["quantity"], row["value"], row["unit"]) for row in qoi_rows(record)]
    assert rows == [
        ("bias", "0", "mV"),
        ("ion charge in pore", "-0.5", "e"),
        ("ion charge near wall", "-0.4", "e"),
        ("ion charge away from wall", "-0.1", "e"),
        ("mean Cl⁻ concentration in pore", "0.5", "M"),
        ("mean Na⁺ concentration in pore", "0.6", "M"),
        ("largest peak or well in pore potential", "-20", "mV"),
        ("z of largest peak or well", "1.5", "nm"),
        ("pore potential profile", "201 points", ""),
        ("wall layer volume", "67.85", "nm³"),
        ("water conductance", "-1.157", "µm³/(V s)"),
    ]
    empty = dict.fromkeys(
        ("pore_potential_peak_V", "pore_potential_peak_z_nm", "water_conductance_m3_Vs")
    )
    at_zero = qoi_rows(record | empty, keys=empty)
    assert [row["value"] for row in at_zero] == ["no peak", "no peak", "none at zero bias"]
    (unequal,) = qoi_rows(record | empty | {"bias_V": 0.05}, keys=["water_conductance_m3_Vs"])
    assert unequal["value"] == "none between unequal reservoirs"
    # A part of a record that leaves out the bias gives no reason, and not a guessed one.
    assert qoi_rows({"water_conductance_m3_Vs": None}) == []


def test_lumen_window_follows_the_lumen_not_the_proteins_outer_face() -> None:
    # A protein's wall holds its outer face in the reservoir beside the lumen; framing the larger
    # radius would turn the close-up of the pore into a view of the whole protein.
    from nanopnp.post.export import lumen_extent_nm

    z = np.linspace(-2.0, 12.0, 57)
    lumen = np.column_stack([2.5 + 0.1 * z, z])
    outer = np.column_stack([5.5 + 0.0 * z, z])
    radius, half_length = lumen_extent_nm(np.vstack([lumen, outer])) or (0.0, 0.0)
    assert radius == pytest.approx(2.5 + 0.1 * 12.0)
    assert half_length == pytest.approx(12.0)
    assert lumen_extent_nm(np.empty((0, 2))) is None


def test_two_runs_arrows_on_one_figure_are_drawn_to_one_scale() -> None:
    from matplotlib.quiver import Quiver

    from nanopnp.plot.data import MapScale
    from nanopnp.plot.groups import MapSide, map_figure

    r, z = np.linspace(0.5, 4.5, 5), np.linspace(-4.0, 4.0, 5)
    places = np.array([(a, b) for b in z for a in r])

    def side(sign: int, speed: float) -> MapSide:
        arrows = np.column_stack([places, np.zeros(len(places)), np.full(len(places), speed)])
        edges = (np.linspace(0.0, 5.0, 6), np.linspace(-5.0, 5.0, 6))
        return MapSide(np.ones((5, 5)), edges_nm=edges, arrows=arrows, sign=sign)

    for panels in (((side(-1, 0.01), side(1, 1.0)),), ((side(1, 0.01),), (side(1, 1.0),))):
        figure = map_figure(
            panels,
            width_mm=85,
            label="x",
            cmap="viridis",
            scale=MapScale(0.0, 1.0, False, False),
            window_nm=(0, 5, -5, 5),
        )
        drawn = [each for ax in figure.axes for each in ax.collections if isinstance(each, Quiver)]
        assert len(drawn) == 2
        lengths = [float(each.V[0]) / float(each.scale) for each in drawn]
        assert lengths[1] == pytest.approx(100.0 * lengths[0], rel=1e-12)
        assert len({each.scale_units for each in drawn}) == 1


def test_ver114_k_a_grids_contours_stand_at_their_places_on_cells_of_two_sizes() -> None:
    # Placed by a cell's index, a line is drawn off its value wherever the cells are not of one
    # size, as a difference's are beyond the pore; read across a gap, it crosses the membrane.
    from nanopnp.plot.data import grid_contours

    r = np.concatenate([np.arange(0.05, 2.0, 0.1), np.arange(2.5, 20.0, 1.0)])
    z = np.concatenate([np.arange(-20.5, -3.0, 1.0), np.arange(-2.95, 3.0, 0.1)])
    grid_r, grid_z = np.meshgrid(r, z)
    values = 2.0 * grid_r + grid_z
    gap = (grid_r > 1.0) & (np.abs(grid_z) < 1.0)
    values[gap] = np.nan
    levels = [-7.3, 0.4, 3.1]
    segments = grid_contours(r, z, values, levels)
    assert segments.shape[1:] == (2, 2)
    held = 2.0 * segments[..., 0] + segments[..., 1]
    for level in levels:
        on = np.isclose(held, level, rtol=0.0, atol=1e-9).all(axis=1)
        assert on.any(), level
    assert np.isclose(held[..., None], levels, rtol=0.0, atol=1e-9).any(axis=-1).all()
    middles = segments.mean(axis=1)
    assert not ((middles[:, 0] > 1.1) & (np.abs(middles[:, 1]) < 0.9)).any()
    assert grid_contours(r, z, np.full_like(values, np.nan), levels).shape == (0, 2, 2)
