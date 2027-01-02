"""VER-36: the sweep plan, its substitution, validation and warm-start forest."""

from __future__ import annotations

import json
import subprocess
import sys
from dataclasses import replace
from itertools import product
from pathlib import Path

import pytest

from nanopnp.core.hashing import file_hash
from nanopnp.core.paths import correction_file
from nanopnp.io.store import Store
from nanopnp.physics.registry import declaration
from nanopnp.pipeline.case import loads_case
from nanopnp.sweep.document import loads_sweep
from nanopnp.sweep.plan import (
    SweepPlan,
    SweepPlanError,
    _identify,
    build_plan,
    plan_from_document,
    read_plan,
    write_plan,
)
from nanopnp.sweep.run import MemberResult
from tests import REPOSITORY

REFERENCE_SWEEP = Path("docs/sweeps/phase1-reference.sweep.yaml")

BASE = """
schema: nanopnp/case/v0.10
name: base
inputs:
  mesh: {{path: {mesh}, format: vol, groups: {{default: interface}}}}
electrolyte:
  species: [{{name: Na+, z: +1}}, {{name: Cl-, z: -1}}]
  concentration_M: 0.1
  parameters: willems2020_nacl
  corrections:
    diffusivity:  {{model: willems2020_nacl}}
    mobility:     {{model: willems2020_nacl}}
    viscosity:    {{model: willems2020_nacl}}
    permittivity: {{model: willems2020_nacl}}
    density:      {{model: willems2020_nacl}}
boundary_conditions: {{bias_V: 0.05, ground: cis}}
physics: {{model: epnp-ns, solid_permittivities: {{membrane: 3.2}}}}
numerics: {{continuation: default_ladder}}
outputs: {outputs}
"""


@pytest.fixture
def base(tmp_path: Path) -> Path:
    path = tmp_path / "base.yaml"
    path.write_text(BASE.format(mesh=tmp_path / "pore.vol", outputs="[current]"), encoding="utf-8")
    return path


def _sweep(base: Path, body: str) -> Path:
    path = base.parent / "sweep.yaml"
    path.write_text(
        f"schema: nanopnp/sweep/v0.5\nname: probe\nbase: {base.name}\naxes:\n{body}",
        encoding="utf-8",
    )
    return path


def _plan(base: Path, body: str) -> SweepPlan:
    return plan_from_document(_sweep(base, body), check_meshes=False)


TWO_BY_THREE = """
  - name: bias
    path: boundary_conditions.bias_V
    values: [-0.05, 0.05]
  - name: salt
    path: electrolyte.concentration_M
    values: [0.1, 0.3, 1.0]
"""


# -- the product, and the order it comes out in -------------------------------


def test_ver36_a_product_of_axes_enumerates_every_point_once(base: Path) -> None:
    plan = _plan(base, TWO_BY_THREE)
    assert len(plan.points) == 6
    found = {
        (
            point.assignments["boundary_conditions.bias_V"],
            point.assignments["electrolyte.concentration_M"],
        )
        for point in plan.points
    }
    assert found == set(product((-0.05, 0.05), (0.1, 0.3, 1.0)))
    assert [point.index for point in plan.points] == list(range(6))


def test_ver36_an_assignment_valued_axis_moves_several_paths_together(base: Path) -> None:
    plan = _plan(
        base,
        """
  - name: physics
    assignments:
      - {electrolyte.corrections.diffusivity.model: none,
         electrolyte.corrections.mobility.model: none,
         electrolyte.corrections.steric.model: none}
      - {electrolyte.corrections.diffusivity.model: willems2020_nacl,
         electrolyte.corrections.mobility.model: willems2020_nacl,
         electrolyte.corrections.steric.model: borukhov}
""",
    )
    assert len(plan.points) == 2
    assert plan.points[0].assignments == {
        "electrolyte.corrections.diffusivity.model": "none",
        "electrolyte.corrections.mobility.model": "none",
        "electrolyte.corrections.steric.model": "none",
    }
    assert plan.points[1].assignments["electrolyte.corrections.steric.model"] == "borukhov"


# -- identity, and what it is not ---------------------------------------------


def test_ver36_a_point_identity_is_stable_across_processes(base: Path) -> None:
    plan = _plan(base, TWO_BY_THREE)
    expected = [point.point_id for point in plan.points]
    script = (
        "from pathlib import Path;"
        "from nanopnp.sweep.plan import plan_from_document;"
        f"plan = plan_from_document(Path({str(base.parent / 'sweep.yaml')!r}), check_meshes=False);"
        "print(','.join(point.point_id for point in plan.points))"
    )
    found = subprocess.run(
        [sys.executable, "-c", script],
        capture_output=True,
        text=True,
        check=True,
        env={"PYTHONHASHSEED": "12345", "PATH": "/usr/bin:/bin"},
    )
    assert found.stdout.strip().split(",") == expected


@pytest.mark.parametrize(
    ("values", "refused"),
    [("[0.1, 1, 1.0]", True), ("[1, 0.1, 1]", True), ("[0.1, 1, 2.0]", False)],
    ids=["integer-and-float", "integers", "distinct"],
)
def test_ver36_one_number_written_twice_on_an_axis_is_refused(
    base: Path, values: str, refused: bool
) -> None:
    """Hashed as written, 1 and 1.0 planned, solved and tabulated one point twice."""
    body = f"  - name: salt\n    path: electrolyte.concentration_M\n    values: {values}\n"
    if refused:
        with pytest.raises(SweepPlanError, match="declares the same value twice"):
            _plan(base, body)
    else:
        assert len({point.point_id for point in _plan(base, body).points}) == 3


def test_ver36_a_boolean_is_not_the_number_it_equals_in_python() -> None:
    """True == 1, so compared as Python does, a switch's value would be refused beside a number."""
    seen: set[str] = set()
    for value in (True, 1, False, 0, [1, 2], [1, True]):
        assert _identify({"a": value}, seen)
    with pytest.raises(SweepPlanError, match="declares the same value twice"):
        _identify({"a": [1.0, 2.0]}, seen)


def test_ver36_inserting_a_value_moves_the_index_and_not_the_identity(base: Path) -> None:
    before = {point.point_id: point.index for point in _plan(base, TWO_BY_THREE).points}
    after = _plan(
        base,
        """
  - name: bias
    path: boundary_conditions.bias_V
    values: [-0.05, 0.05]
  - name: salt
    path: electrolyte.concentration_M
    values: [0.1, 0.2, 0.3, 1.0]
""",
    )
    shared = {point.point_id: point.index for point in after.points if point.point_id in before}
    assert len(shared) == 6, "every point of the smaller grid is still in the larger one"
    assert any(before[identity] != index for identity, index in shared.items()), (
        "an inserted value must renumber something, or this test asserts nothing"
    )


# -- the forest ---------------------------------------------------------------


def test_ver36_every_point_has_one_parent_one_grid_step_nearer_the_origin(base: Path) -> None:
    plan = _plan(base, TWO_BY_THREE)
    origins = (0, 0)
    roots = [point for point in plan.points if point.parent is None]
    assert len(roots) == 1
    assert roots[0].coordinates == origins

    for point in plan.points:
        if point.parent is None:
            continue
        parent = plan.point(point.parent)
        moved = [
            axis
            for axis, (here, there) in enumerate(
                zip(point.coordinates, parent.coordinates, strict=True)
            )
            if here != there
        ]
        assert len(moved) == 1, f"point {point.index} moves {len(moved)} axes from its parent"
        axis = moved[0]
        assert abs(point.coordinates[axis] - parent.coordinates[axis]) == 1
        assert abs(parent.coordinates[axis] - origins[axis]) < abs(
            point.coordinates[axis] - origins[axis]
        ), "the parent must be nearer the origin, not further"


def test_ver36_the_wave_is_the_depth_and_a_wave_is_pairwise_independent(base: Path) -> None:
    plan = _plan(base, TWO_BY_THREE)
    for point in plan.points:
        assert point.wave == sum(abs(index) for index in point.coordinates)

    by_wave: dict[int, list[int]] = {}
    for point in plan.points:
        by_wave.setdefault(point.wave, []).append(point.index)

    def ancestry(index: int) -> set[int]:
        found: set[int] = set()
        parent = plan.point(index).parent
        while parent is not None:
            found.add(parent)
            parent = plan.point(parent).parent
        return found

    for indices in by_wave.values():
        for index in indices:
            assert not ancestry(index) & set(indices)


# CON-07
def test_ver36_the_waves_are_contiguous_index_ranges(base: Path) -> None:
    plan = _plan(base, TWO_BY_THREE)
    spans = plan.waves()
    assert spans[0][0] == 0
    assert spans[-1][1] == len(plan.points)
    for wave, (first, last) in enumerate(spans):
        assert last > first
        assert all(plan.point(index).wave == wave for index in range(first, last))
    assert all(spans[wave][1] == spans[wave + 1][0] for wave in range(len(spans) - 1))


def test_ver36_a_symmetric_axis_roots_at_its_declared_origin_and_walks_both_ways(
    base: Path,
) -> None:
    plan = _plan(
        base,
        """
  - name: bias
    path: boundary_conditions.bias_V
    origin: 2
    values: [-0.2, -0.1, 0.0, 0.1, 0.2]
""",
    )
    root = next(point for point in plan.points if point.parent is None)
    assert root.assignments["boundary_conditions.bias_V"] == 0.0
    assert max(point.wave for point in plan.points) == 2
    assert len(plan.waves()) == 3
    assert len(plan.waves()[1]) and plan.waves()[1] == (1, 3), "one step each way"


# -- what the plan refuses ----------------------------------------------------


def test_ver36_a_symmetric_bias_axis_supplies_the_pairs(tmp_path: Path) -> None:
    base = tmp_path / "base.yaml"
    base.write_text(
        BASE.format(mesh=tmp_path / "pore.vol", outputs="[current, rectification]"),
        encoding="utf-8",
    )
    plan = _plan(
        base,
        """
  - name: bias
    path: boundary_conditions.bias_V
    origin: 1
    values: [-0.05, 0.0, 0.05, 0.1]
""",
    )
    assert plan.rectification
    assert len(plan.pairs) == 1
    forward, reverse = plan.pairs[0]
    assert plan.point(forward).assignments["boundary_conditions.bias_V"] == 0.05
    assert plan.point(reverse).assignments["boundary_conditions.bias_V"] == -0.05


VARIABLE_BIAS = """
schema: nanopnp/case/v0.10
name: base
variables:
  v: {{value: 0.05, unit: V}}
  u: {{value: 1, unit: V}}
  c0: {{value: 0.1, unit: M}}
geometry:
  pore: {{shape: cylinder, radius_nm: 2}}
  membrane: {{thickness_nm: 6}}
  reservoir: {{radius_nm: 10}}
electrolyte:
  species: [{{name: Na+, z: +1}}, {{name: Cl-, z: -1}}]
  concentration_M: {concentration}
boundary_conditions: {{bias_V: v, ground: cis}}
physics: {{model: epnp-ns, solid_permittivities: {{membrane: 3.2}}}}
outputs: [current, rectification]
"""


def test_ver36_a_bias_set_through_a_variable_pairs_its_rectification(tmp_path: Path) -> None:
    # Pairing by the assignments would refuse this sweep, or pair two points that differ in more.
    base = tmp_path / "base.yaml"
    axis = "  - {name: v, path: variables.v, values: [-0.05, 0.0, 0.05]}\n"
    base.write_text(VARIABLE_BIAS.format(concentration="c0"), encoding="utf-8")
    plan = _plan(base, axis)
    [(forward, reverse)] = plan.pairs
    assert (
        plan.case(forward).boundary_conditions.bias_V,
        plan.case(reverse).boundary_conditions.bias_V,
    ) == (0.05, -0.05)

    # The variable also moves the salt, so no two points differ in the bias alone.
    base.write_text(VARIABLE_BIAS.format(concentration='"c0 * (1 + v / u)"'), encoding="utf-8")
    with pytest.raises(SweepPlanError, match="matched pair"):
        _plan(base, axis)


# QR-06
def test_ver36_the_member_case_carries_the_identity_and_drops_rectification(
    tmp_path: Path,
) -> None:
    base = tmp_path / "base.yaml"
    base.write_text(
        BASE.format(mesh=tmp_path / "pore.vol", outputs="[current, rectification]"),
        encoding="utf-8",
    )
    plan = _plan(
        base,
        """
  - name: bias
    path: boundary_conditions.bias_V
    origin: 0
    values: [0.05, -0.05]
""",
    )
    member = plan.case(0)
    assert member.name == f"base-{plan.point(0).point_id}"
    assert "rectification" not in member.outputs
    assert "current" in member.outputs
    assert member.boundary_conditions.bias_V == 0.05
    assert "rectification" in loads_case(base.read_text(encoding="utf-8")).outputs


# FR-48
def test_fr24_a_crossing_reads_lines_of_bias_beside_another_axis(tmp_path: Path) -> None:
    # A line that mixed salts would interpolate across two reversal potentials.
    base = tmp_path / "base.yaml"
    text = BASE.format(mesh=tmp_path / "pore.vol", outputs="[current, reversal_crossing]")
    base.write_text(
        text.replace(
            "  concentration_M: 0.1\n", "  concentration_M: 0.1\n  trans_concentration_M: 0.5\n"
        ),
        encoding="utf-8",
    )
    plan = _plan(
        base,
        """
  - name: bias
    path: boundary_conditions.bias_V
    values: [0.02, -0.03, -0.01]
  - name: salt
    path: electrolyte.concentration_M
    values: [0.1, 0.3]
""",
    )
    assert plan.crossing and not plan.rectification
    assert len(plan.lines) == 2
    for line in plan.lines:
        cases = [plan.case(index) for index in line]
        assert [case.boundary_conditions.bias_V for case in cases] == [-0.03, -0.01, 0.02]
        assert len({case.electrolyte.concentration_M for case in cases}) == 1
        for case in cases:
            assert "reversal_crossing" not in case.outputs
            assert "rectification" not in case.outputs
    assert read_plan(write_plan(plan, tmp_path / "written")).lines == plan.lines


QUICKSTART = Path("examples/01-quickstart/quickstart.case.yaml")

LADDER_AND_BIAS = """
  - name: scale
    path: numerics.mesh.size_scale
    values: [0.4444444444444444, 1.0, 0.6666666666666666]
  - name: bias
    path: boundary_conditions.bias_V
    values: [-0.05, 0.05]
"""


def _generated_base(tmp_path: Path, outputs: str) -> Path:
    path = tmp_path / "base.yaml"
    text = QUICKSTART.read_text(encoding="utf-8")
    path.write_text(
        text.replace("outputs: [current, transport_numbers, eof_rate]", f"outputs: {outputs}"),
        encoding="utf-8",
    )
    return path


def test_fr46_a_mesh_error_reads_one_ladder_per_bias_coarse_to_fine(tmp_path: Path) -> None:
    # A ladder that mixed biases would read an order from two operating points.
    plan = _plan(_generated_base(tmp_path, "[current, mesh_error]"), LADDER_AND_BIAS)
    assert plan.mesh_error and not plan.crossing
    assert len(plan.ladders) == 2
    for ladder in plan.ladders:
        cases = [plan.case(index) for index in ladder]
        assert [case.numerics.mesh.size_scale for case in cases] == pytest.approx(
            [1.0, 2.0 / 3.0, 4.0 / 9.0]
        )
        assert len({case.boundary_conditions.bias_V for case in cases}) == 1
        for case in cases:
            assert "mesh_error" not in case.outputs
    reread = read_plan(write_plan(plan, tmp_path / "written"))
    assert (reread.mesh_error, reread.ladders) == (True, plan.ladders)


ELEMENTS = {1.0: 1000, 2.0 / 3.0: 2300, 4.0 / 9.0: 5000}


def _rung(plan: SweepPlan, index: int, *, elements: int | None = None) -> MemberResult:
    point = plan.point(index)
    scale = float(plan.case(index).numerics.mesh.size_scale)
    count = ELEMENTS[min(ELEMENTS, key=lambda value: abs(value - scale))]
    h = count**-0.5
    return MemberResult(
        index=index,
        point_id=point.point_id,
        assignments=dict(point.assignments),
        wave=point.wave,
        status="ok",
        quantities={
            "current_A": 1.0e-9 + 1.0e-6 * h**3,
            "currents_A": {"Na+": 6.0e-10 + 4.0e-7 * h**3, "Cl-": 4.0e-10 + 6.0e-7 * h**3},
            "transport_numbers": {"Na+": 0.6, "Cl-": 0.4},
            "pore_concentrations_M": {"Na+": 0.2 + 30.0 * h**3},
            "analyte_force": {"total_N": 1.0e-12},
            "converged": True,
            "bias_V": 0.05,
            "route_agreement": 1.0e-6 * h,
            "eof_m3_s": None,
        },
        elements=count if elements is None else elements,
    )


def test_fr46_collect_estimates_each_number_and_each_species_current(tmp_path: Path) -> None:
    from nanopnp.sweep.collect import collect

    plan = _plan(_generated_base(tmp_path, "[current, mesh_error]"), LADDER_AND_BIAS)
    members = [_rung(plan, point.index) for point in plan.points]
    summary = collect(plan, tmp_path / "run", members=members).summary
    assert summary["mesh_error_notes"] == []
    entries = summary["mesh_error"]
    assert sorted((tuple(entry["line"]), entry["quantity"]) for entry in entries) == sorted(
        (ladder, name)
        for ladder in plan.ladders
        for name in (
            "current_A",
            "currents_A.Cl-",
            "currents_A.Na+",
            "pore_concentrations_M.Na+",
        )
    )
    entry = entries[0]
    assert set(entry) == {
        "line",
        "quantity",
        "value",
        "elements",
        "values",
        "orders",
        "order",
        "extrapolated",
        "estimate",
        "safety_factor",
        "floor",
        "bar",
        "verdict",
    }
    assert entry["elements"] == [1000, 2300, 5000]
    assert entry["order"] == pytest.approx(3.0, abs=1e-6)
    assert entry["safety_factor"] == 3.0


def test_fr46_a_failed_member_or_too_small_a_step_gets_a_note_and_no_estimate(
    tmp_path: Path,
) -> None:
    from nanopnp.sweep.collect import collect

    plan = _plan(_generated_base(tmp_path, "[current, mesh_error]"), LADDER_AND_BIAS)
    first, second = plan.ladders
    members = [_rung(plan, point.index) for point in plan.points if point.index != first[1]]
    members = [
        _rung(plan, member.index, elements=1100) if member.index == second[1] else member
        for member in members
    ]
    summary = collect(plan, tmp_path / "run", members=members).summary
    assert summary["mesh_error"] == []
    notes = summary["mesh_error_notes"]
    assert len(notes) == 2
    assert f"point {first[1]} was never dispatched" in notes[0]
    assert "under 1.21 times" in notes[1]


# VAL-04
def test_ver36_an_axis_over_the_mesh_warns_and_does_not_refuse(base: Path) -> None:
    plan = _plan(
        base,
        """
  - name: mesh
    assignments:
      - {inputs.mesh.path: coarse.vol}
      - {inputs.mesh.path: fine.vol}
""",
    )
    assert len(plan.points) == 2
    assert len(plan.warnings) == 1
    assert "inputs.mesh.path" in plan.warnings[0]
    assert "solved from scratch: 2 points of this sweep" in plan.warnings[0]


PROTEIN = """
schema: nanopnp/case/v0.10
name: protein
structure:
  source: {{path: fragment.pdb}}
  symmetry: {{point_group: C12}}
geometry:
  density: {{atoms: {atoms}}}
electrolyte:
  species: [{{name: Na+, z: +1}}, {{name: Cl-, z: -1}}]
  concentration_M: 0.15
  parameters: willems2020_nacl
charge: {{ph: 7.5}}
boundary_conditions: {{bias_V: 0.05, ground: cis}}
physics: {{model: epnp-ns, solid_permittivities: {{protein: 20.0, membrane: 3.2}}}}
"""

_EDIT = "residue: ASP 21"


@pytest.mark.parametrize(
    ("atoms", "path", "values", "meshes"),
    [
        ("protonated", "charge.ph", "[5.0, 6.0, 7.0]", 3),
        ("as_loaded", "charge.ph", "[5.0, 6.0, 7.0]", 1),
        ("protonated", "charge.edits", f"[[], [{{{_EDIT}, state: neutral}}]]", 2),
        ("protonated", "charge.edits", f"[[], [{{{_EDIT}, radius_scale: 1.1}}]]", 2),
        ("protonated", "charge.edits", f"[[], [{{{_EDIT}, charge_change_e: 1}}]]", 1),
    ],
    ids=["ph", "ph-as-loaded", "state", "radius", "charge"],
)
def test_fr24_points_whose_protonated_atoms_differ_share_no_warm_start(
    tmp_path: Path, atoms: str, path: str, values: str, meshes: int
) -> None:
    """Each pH has its own mesh, so its points waited in line for a start that was refused."""
    base = tmp_path / "base.yaml"
    base.write_text(PROTEIN.format(atoms=atoms), encoding="utf-8")
    plan = _plan(base, f"  - {{name: probe, path: {path}, values: {values}}}\n")
    assert sum(point.parent is None for point in plan.points) == meshes
    assert sum(point.wave == 0 for point in plan.points) == meshes
    assert len(plan.warnings) == (meshes > 1)


PERMITTIVITY = "electrolyte.corrections.permittivity"

TERMS = [term.name for term in declaration("epnp-ns").terms]


@pytest.mark.parametrize(
    ("path", "values", "roots"),
    [
        ("numerics.log_variables", [True, False], 2),
        ("physics.dielectric_gradient_forces", [False, True], 2),
        ("physics.terms", [TERMS, [each for each in TERMS if each != "Body force"]], 2),
        ("physics.terms", [TERMS, [each for each in TERMS if each != "Advection"]], 1),
        ("electrolyte.corrections.steric.model", ["borukhov", "none"], 1),
    ],
    ids=["ions", "forces", "body-force", "advection", "steric"],
)
def test_ver37_points_that_solve_for_other_unknowns_share_no_warm_start(
    base: Path, path: str, values: list[object], roots: int
) -> None:
    """Their fields and orders agree, so the plan paired them and the later point was refused."""
    # The ladder holds the forces at their default.
    text = base.read_text(encoding="utf-8")
    base.write_text(text.replace("default_ladder", "none"), encoding="utf-8")
    plan = _plan(base, f"  - {{name: probe, path: {path}, values: {json.dumps(values)}}}\n")
    assert sum(point.parent is None for point in plan.points) == roots


@pytest.mark.parametrize(
    ("path", "values", "outputs", "roots"),
    [
        (f"{PERMITTIVITY}.model", ["none", "willems2020_nacl"], "[current, analyte_force]", 2),
        (f"{PERMITTIVITY}.model", ["none", "willems2020_nacl"], "[current]", 1),
        ("outputs", [["current"], ["current", "analyte_force"]], "[current]", 2),
    ],
    ids=["fit-beside-the-force", "fit-alone", "force"],
)
def test_ver37_a_fit_that_refuses_logarithms_beside_the_force_shares_no_warm_start(
    base: Path, path: str, values: list[object], outputs: str, roots: int
) -> None:
    """The fit changes the ions' unknown and their order only where the force is asked for."""
    text = base.read_text(encoding="utf-8")
    text = text.replace("default_ladder", "none").replace(
        "outputs: [current]", f"outputs: {outputs}"
    )
    base.write_text(text, encoding="utf-8")
    plan = _plan(base, f"  - {{name: probe, path: {path}, values: {json.dumps(values)}}}\n")
    assert sum(point.parent is None for point in plan.points) == roots


def test_ver37_what_an_axis_solves_for_is_told_at_the_other_axes_values(base: Path) -> None:
    """The base's mode keeps primitive ions, where the forces move no unknown; the other does."""
    text = base.read_text(encoding="utf-8")
    single = "continuation: none, stabilisation: willems2020"
    base.write_text(text.replace("continuation: default_ladder", single), encoding="utf-8")
    forces = "  - {name: forces, path: physics.dielectric_gradient_forces, values: [false, true]}\n"
    alone = _plan(base, forces)
    assert sum(point.parent is None for point in alone.points) == 1
    mode = "  - {name: mode, path: numerics.stabilisation, values: [willems2020, none]}\n"
    assert all(point.parent is None for point in _plan(base, mode + forces).points)


def test_fr24_the_wall_sizes_read_the_parameter_file_beside_the_case(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Read where the user stood, another file's permittivity decided which points share a mesh."""
    base = tmp_path / "base.yaml"
    text = PROTEIN.format(atoms="protonated").replace("willems2020_nacl", "fits.yaml")
    base.write_text(text, encoding="utf-8")
    shipped = correction_file("willems2020_nacl").read_text(encoding="utf-8")
    (tmp_path / "fits.yaml").write_text(shipped, encoding="utf-8")
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    monkeypatch.chdir(elsewhere)
    plan = _plan(
        base, "  - {name: salt, path: electrolyte.concentration_M, values: [0.05, 0.5, 3.0]}\n"
    )
    assert sum(point.parent is None for point in plan.points) > 1


def test_fr24_an_axis_over_a_list_entry_the_case_lacks_is_refused_by_its_path(base: Path) -> None:
    with pytest.raises(SweepPlanError, match=r"electrolyte\.species\.2.*holds 2 entries"):
        _plan(
            base,
            "  - {name: ion, path: electrolyte.species.2, values: [{name: K+, z: 1}]}\n",
        )


# -- the plan file ------------------------------------------------------------


def test_ver36_a_plan_round_trips_through_its_file(base: Path, tmp_path: Path) -> None:
    plan = _plan(base, TWO_BY_THREE)
    path = write_plan(plan, tmp_path / "sweep")
    reloaded = read_plan(path)
    assert reloaded.hash == plan.hash
    assert [point.summary() for point in reloaded.points] == [
        point.summary() for point in plan.points
    ]
    assert reloaded.waves() == plan.waves()
    assert reloaded.pairs == plan.pairs


def test_ver36_a_plan_whose_recorded_identities_no_longer_match_is_refused(
    base: Path, tmp_path: Path
) -> None:
    path = write_plan(_plan(base, TWO_BY_THREE), tmp_path / "sweep")
    text = path.read_text(encoding="utf-8")
    document = json.loads(text)
    assert read_plan(path).hash == document["hash"]

    document["points"][1]["assignments"]["bias"] = {"__f__": (0.3).hex()}
    path.write_text(json.dumps(document), encoding="utf-8")
    with pytest.raises(SweepPlanError, match=r"point 1 .* The plan was edited"):
        read_plan(path)

    document = json.loads(text)
    document["hash"] = "0" * 64
    path.write_text(json.dumps(document), encoding="utf-8")
    with pytest.raises(SweepPlanError, match="The plan was edited"):
        read_plan(path)


# QR-12
def test_ver36_the_plan_binds_itself_to_the_files_it_hashed(base: Path, tmp_path: Path) -> None:
    mesh = tmp_path / "pore.vol"
    mesh.write_bytes(b"one")
    plan = _plan(base, TWO_BY_THREE)
    assert plan.files == {str(mesh): file_hash(mesh)}
    assert plan.case(0).name.startswith("base-"), "an unchanged file builds members as before"

    other = tmp_path / "other"
    other.mkdir()
    (other / "pore.vol").write_bytes(b"a different mesh")
    (other / "base.yaml").write_text(
        base.read_text(encoding="utf-8").replace(str(mesh), str(other / "pore.vol")),
        encoding="utf-8",
    )
    assert _plan(other / "base.yaml", TWO_BY_THREE).hash != plan.hash

    mesh.write_bytes(b"three, and longer")
    with pytest.raises(SweepPlanError, match=r"different .*pore\.vol") as caught:
        plan.case(0)
    assert file_hash(mesh) in str(caught.value)
    assert plan.files[str(mesh)] in str(caught.value)

    mesh.unlink()
    with pytest.raises(SweepPlanError, match=r"pore\.vol, which is not there now"):
        plan.case(0)


def test_ver36_the_recorded_file_digests_round_trip_and_an_older_plan_is_refused(
    base: Path, tmp_path: Path
) -> None:
    (tmp_path / "pore.vol").write_bytes(b"one")
    plan = _plan(base, TWO_BY_THREE)
    path = write_plan(plan, tmp_path / "sweep")
    reloaded = read_plan(path)
    assert reloaded.files == plan.files and reloaded.hash == plan.hash

    document = json.loads(path.read_text(encoding="utf-8"))
    del document["files"]
    path.write_text(json.dumps(document), encoding="utf-8")
    with pytest.raises(SweepPlanError, match=r"records no input file digests.*Re-plan"):
        read_plan(path)


# -- the checked-in reference sweep -------------------------------------------


@pytest.fixture(scope="module")
def reference_plan() -> SweepPlan:
    return build_plan(
        loads_sweep(REFERENCE_SWEEP.read_text(encoding="utf-8")),
        source=REFERENCE_SWEEP,
        check_meshes=False,
    )


@pytest.mark.skipif(not REFERENCE_SWEEP.is_file(), reason="run from the repository root")
def test_ver36_the_reference_sweep_parses_and_enumerates_the_section_8_3_grid(
    reference_plan: SweepPlan,
) -> None:
    document = loads_sweep(REFERENCE_SWEEP.read_text(encoding="utf-8"))
    assert document.shape() == (5, 35, 21)
    # The bias origin is 0 V and the salt origin the low end: the deepest point is 4 + 17 + 20 = 41.
    assert document.origins() == (0, 17, 0)

    plan = reference_plan
    assert len(plan.points) == 3675
    assert len(plan.waves()) == 42
    assert len(plan.points) / len(plan.waves()) == pytest.approx(87.5)
    assert max(last - first for first, last in plan.waves()) == 174
    assert max(point.wave for point in plan.points) == 41
    assert sum(1 for point in plan.points if point.parent is None) == 1
    assert not plan.warnings

    root = plan.point(0)
    assert root.wave == 0
    # +5 mV, not 0 V: at zero bias NUM-26's relative check divides by a vanishing scale
    # (knowledge/06-numerics-fem/09-ngsolve-traps-found-by-implementing.md).
    # 17 opposite pairs and one unpaired value keep 3,675 points.
    assert root.assignments["boundary_conditions.bias_V"] == 0.005
    assert root.assignments["electrolyte.concentration_M"] == 0.05
    assert 0.0 not in set(
        loads_sweep(REFERENCE_SWEEP.read_text(encoding="utf-8")).axes[1].values or []
    )

    # 5 physics cases x 17 positive biases x 21 concentrations.
    assert plan.rectification
    assert len(plan.pairs) == 5 * 17 * 21


@pytest.mark.skipif(not REFERENCE_SWEEP.is_file(), reason="run from the repository root")
def test_ver36_the_reference_sweep_resolves_a_sample_of_its_members(
    reference_plan: SweepPlan,
) -> None:
    plan = reference_plan
    classical = plan.case(0)
    assert classical.electrolyte.corrections.diffusivity.model == "none"
    assert classical.numerics.continuation == "default_ladder"

    corrected = next(
        plan.case(point.index)
        for point in plan.points
        if point.assignments.get("electrolyte.corrections.steric.model") == "borukhov"
    )
    assert corrected.electrolyte.corrections.diffusivity.wall is True
    assert corrected.physics.model == "epnp-ns"


def test_fr39_a_plan_moved_to_another_directory_resolves_its_members_there(
    tmp_path: Path,
) -> None:
    shipped = REPOSITORY / "data" / "corrections" / "willems2020_nacl.yaml"
    text = BASE.format(mesh=tmp_path / "pore.vol", outputs="[current]").replace(
        "parameters: willems2020_nacl", "parameters: params.yaml"
    )
    first, second = tmp_path / "a", tmp_path / "b"
    for directory in (first, second):
        directory.mkdir()
        (directory / "base.yaml").write_text(text, encoding="utf-8")
        (directory / "params.yaml").write_bytes(shipped.read_bytes())
    role = "electrolyte.parameters"
    plan = _plan(
        first / "base.yaml",
        "  - name: bias\n    path: boundary_conditions.bias_V\n    values: [0.05, 0.1]\n",
    )
    assert plan.held_member(0) is not None
    assert plan.resolved_members[0].correction_files[role] == (first / "params.yaml").resolve()

    moved = replace(plan, base_path=second / "base.yaml")
    assert moved.held_member(0) is None
    assert moved.resolved_members[0].correction_files[role] == (second / "params.yaml").resolve()
    held = moved.held_member(0)
    assert held is not None
    assert held.correction_files[role] == (second / "params.yaml").resolve()
    assert plan.resolved_members[0].correction_files[role] == (first / "params.yaml").resolve()
    assert read_plan(write_plan(plan, tmp_path / "written")).held_member(0) is None


def test_in_memory_sweep_matches_the_sweep_file_plan(base: Path, tmp_path: Path) -> None:
    from nanopnp.api.case import Case
    from nanopnp.api.session import Session
    from nanopnp.api.sweep import plan_sweep

    held = plan_sweep(
        Case.load(base),
        session=Session(tmp_path / "store", write=False),
        axis="bias_V",
        values=[-0.05, 0.05],
        origin=1,
        check_meshes=False,
    )
    filed = _plan(
        base,
        "  - name: bias\n    path: boundary_conditions.bias_V\n    origin: 1\n"
        "    values: [-0.05, 0.05]\n",
    )
    assert held.directory.parent == tmp_path / "store" / "sweeps"
    assert held.plan.base_hash == filed.base_hash
    assert [point.point_id for point in held.plan.points] == [
        point.point_id for point in filed.points
    ]
    assert [dict(point.assignments) for point in held.plan.points] == [
        dict(point.assignments) for point in filed.points
    ]
    held.plan.base_case()

    varied = tmp_path / "varied.yaml"
    varied.write_text(
        base.read_text(encoding="utf-8").replace("bias_V: 0.05", "bias_V: v")
        + "variables: {v: {value: 50, unit: mV}}\n",
        encoding="utf-8",
    )
    over = plan_sweep(
        Case.load(varied),
        session=Session(tmp_path / "store", write=False),
        axis="concentration_M",
        values=[0.1, 0.3],
        check_meshes=False,
    )
    assert over.plan.variables
    over.plan.base_case()


STRUCTURE_CASE = REPOSITORY / "examples" / "06-pdb-to-mesh" / "deposited.case.yaml"


def test_ver162_a_mesh_whose_outline_is_not_drawn_yet_is_left_to_its_member(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Planning would otherwise run a structure's stages, minutes of work, before the first point.
    def ran(*_: object, **__: object) -> None:
        raise AssertionError("planning ran a stage")

    monkeypatch.setattr("nanopnp.sweep.plan.plan.run_document", ran)
    sweep = tmp_path / "sizes.sweep.yaml"
    sweep.write_text(
        "schema: nanopnp/sweep/v0.5\nname: sizes\n"
        f"base: {STRUCTURE_CASE}\n"
        "axes:\n"
        "  - {name: size, path: numerics.mesh.size_scale, values: [4.0, 2.0]}\n"
        "  - {name: bias, path: boundary_conditions.bias_V, values: [0.05, 0.1]}\n",
        encoding="utf-8",
    )
    store = Store(tmp_path / "store")
    plan = plan_from_document(sweep, store=store)
    assert (plan.meshes_left, dict(plan.wall_distance)) == (2, {})
    assert not (store.root / "artefacts").exists()
    unchecked = plan_from_document(sweep, store=store, check_meshes=False)
    assert unchecked.meshes_left == 0
    assert "meshes_left" not in unchecked.document_record()
    assert plan.hash == unchecked.hash
    assert read_plan(write_plan(plan, tmp_path / "written")).meshes_left == 2
