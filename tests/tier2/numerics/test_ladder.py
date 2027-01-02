"""NUM-18 (with NUM-02, NUM-12, NUM-13, NUM-16, FR-25, PHY-22): the ladder and warm starts."""

import logging
from dataclasses import replace

import ngsolve as ngs
import pytest

from nanopnp.geometry.pore import CylinderPore
from nanopnp.io.vocabulary import (
    POTENTIAL,
    PRESSURE,
    VELOCITY,
)
from nanopnp.mesh.primitives import mesh_cylinder_pore
from nanopnp.numerics.gates import GateViolationError
from nanopnp.numerics.measures import AXISYMMETRIC
from nanopnp.numerics.newton import DEFAULT_SETTINGS, NewtonSettings
from nanopnp.physics.distance import wall_distance
from nanopnp.physics.interface import ModelSolution
from nanopnp.post.indicator import axial_indicator
from nanopnp.post.qoi import indicator_eof, reaction_flux_currents, total_current
from nanopnp.solve.continuation import (
    CLOSEST_SALT_RATIO,
    LadderResult,
    Rung,
    default_ladder,
    run_ladder,
    transfer,
)

logger = logging.getLogger(__name__)

PORE = CylinderPore(pore_radius_nm=2.0, membrane_thickness_nm=6.0, reservoir_radius_nm=12.0)
CONCENTRATION_M = 0.5
BIAS_V = 0.03
SURFACE_CHARGE_C_M2 = -0.02
MEMBRANE_PERMITTIVITY = {"membrane": 2.0}


# NUM-13
@pytest.fixture(scope="module")
def stabilised() -> LadderResult:
    mesh = mesh_cylinder_pore(PORE, maxh_nm=3.0, wall_h_nm=0.5)
    rungs = default_ladder(
        mesh,
        concentration_M=CONCENTRATION_M,
        bias_V=BIAS_V,
        surface_charge_C_m2=SURFACE_CHARGE_C_M2,
        solid_permittivities=MEMBRANE_PERMITTIVITY,
        wall_distance_nm=wall_distance(mesh, "wall", order=AXISYMMETRIC.element_order),
        start_concentration_M=None,
        charge_steps=1,
        stabilisation="willems2020",
    )
    result = run_ladder(rungs)
    logger.info(
        "willems2020 ladder: %d rungs, %d iterations, %.1f s, max cell Peclet %.3f, mesh %s",
        len(result.rungs),
        result.iterations,
        result.seconds,
        result.max_cell_peclet or float("nan"),
        result.mesh,
    )
    return result


# NUM-18, PHY-22
def test_num13_every_coupled_rung_of_a_willems2020_ladder_reports_that_mode(
    stabilised: LadderResult,
) -> None:
    by_stage: dict[int, list[str]] = {}
    for record in stabilised.rungs:
        by_stage.setdefault(record.stage, []).append(record.stabilisation)

    assert by_stage[1] == ["none"]
    assert by_stage[2] == ["none"]
    for stage in sorted(by_stage):
        if stage >= 3:
            assert set(by_stage[stage]) == {"willems2020"}, (
                f"stage {stage} was assembled in {sorted(set(by_stage[stage]))}, not 'willems2020'"
            )

    # And the top of the ladder agrees with its own rung record, with the tuning
    # constants beside it: 'willems2020' at C_cw = 1 and at C_cw = 0.35 are different
    # operators and the mode name alone does not separate them (FR-25).
    assert stabilised.stabilisation == "willems2020"
    assert stabilised.rungs[-1].stabilisation == "willems2020"
    parameters = dict(stabilised.stabilisation_parameters)
    logger.info("willems2020 parameters: %s", parameters)
    assert parameters["crosswind_coefficient"] == 1.0
    assert parameters["streamline_cutoff"] == 1.0
    assert stabilised.summary()["stabilisation"] == "willems2020"


def test_num12_the_willems2020_ladder_measures_the_cell_peclet_it_ran_at(
    stabilised: LadderResult,
) -> None:
    measured = stabilised.peclet
    assert measured is not None, "a ladder whose top rung solves transport must measure Pe_K"
    logger.info(
        "cell Peclet on the converged top rung: max %.4f in %r at (r, z) = (%.3f, %.3f); "
        "%d of %d samples above 1",
        measured.maximum,
        measured.species,
        measured.location[0],
        measured.location[1],
        measured.exceeding,
        measured.samples,
    )
    assert measured.samples > 0
    assert measured.maximum >= 0.0
    assert set(measured.per_species) == set(stabilised.solution.model.species)
    assert stabilised.max_cell_peclet == pytest.approx(measured.maximum)


# NUM-16
def test_num16_a_ladder_without_the_residual_floor_converges_unforced_to_the_same_state() -> None:
    # The floor accepts a state at its residual's round-off. Were it holding up a state the update
    # test does not reach, a ladder with the floor at zero would need a forced step or end
    # elsewhere than the shipped ladder.
    mesh = mesh_cylinder_pore(PORE, maxh_nm=3.0, wall_h_nm=0.5)
    rungs = default_ladder(
        mesh,
        concentration_M=CONCENTRATION_M,
        bias_V=BIAS_V,
        surface_charge_C_m2=SURFACE_CHARGE_C_M2,
        solid_permittivities=MEMBRANE_PERMITTIVITY,
        wall_distance_nm=wall_distance(mesh, "wall", order=AXISYMMETRIC.element_order),
        start_concentration_M=None,
        charge_steps=1,
    )
    shipped = run_ladder(rungs)
    unfloored = run_ladder(
        tuple(
            replace(
                rung,
                solve_kwargs={
                    **dict(rung.solve_kwargs),
                    "settings": NewtonSettings(absolute_tolerance=0.0),
                },
            )
            for rung in rungs
        )
    )
    logger.info(
        "residual floor %.0e: %d iterations; floor 0: %d iterations",
        DEFAULT_SETTINGS.absolute_tolerance,
        shipped.iterations,
        unfloored.iterations,
    )
    for floored, record in zip(shipped.rungs, unfloored.rungs, strict=True):
        if record.newton is None:
            continue
        assert floored.newton is not None
        logger.info(
            "  %-24s %2d it, residual %.3e; floor 0: %2d it, residual %.3e",
            record.name,
            floored.iterations,
            floored.newton["residual"],
            record.iterations,
            record.newton["residual"],
        )
        assert record.newton["converged"] is True, record.summary()
        assert record.newton["forced_steps"] == 0, record.summary()

    reference = shipped.solution
    names = [declared.name for declared in reference.model.fields]
    assert [declared.name for declared in unfloored.solution.model.fields] == names
    rtol = DEFAULT_SETTINGS.relative_tolerance
    floor = DEFAULT_SETTINGS.field_floor_ratio * max(float(reference.state.vec.Norm()), 1.0)
    for name, field, other in zip(
        names, reference.state.components, unfloored.solution.state.components, strict=True
    ):
        difference = field.vec.CreateVector()
        difference.data = other.vec - field.vec
        size = max(float(field.vec.Norm()), floor)
        moved = float(difference.Norm())
        logger.info("  %-8s moved %.3e of %.3e, %.3e relative", name, moved, size, moved / size)
        assert moved <= rtol * size, f"{name} moved {moved:.3e}, over {rtol} of {size:.3e}"


@pytest.fixture(scope="module")
def ladder() -> LadderResult:
    mesh = mesh_cylinder_pore(PORE, maxh_nm=3.0, wall_h_nm=0.5)
    rungs = default_ladder(
        mesh,
        concentration_M=CONCENTRATION_M,
        bias_V=BIAS_V,
        surface_charge_C_m2=SURFACE_CHARGE_C_M2,
        solid_permittivities=MEMBRANE_PERMITTIVITY,
        # A real PHY-02 distance field, from the pore wall alone: the saturated
        # constant would make every wall factor identically 1 and leave stages 7
        # and 8 exercising only the concentration half of the corrections.
        wall_distance_nm=wall_distance(mesh, "wall", order=AXISYMMETRIC.element_order),
        charge_steps=2,
        concentration_steps=2,
    )
    result = run_ladder(rungs)
    logger.info(
        "ladder: %d rungs, %d iterations, %.1f s, minimum damping %.3f, mesh %s",
        len(result.rungs),
        result.iterations,
        result.seconds,
        result.minimum_damping_used,
        result.mesh,
    )
    for record in result.rungs:
        logger.info(
            "  %-24s stage %d  %5.2f s  %2d it  damping >= %.3f  warm %s  cold %s",
            record.name,
            record.stage,
            record.seconds,
            record.iterations,
            record.minimum_damping_used,
            list(record.transferred_fields),
            list(record.cold_fields),
        )
    return result


def test_num18_every_stage_of_the_ladder_completes(ladder: LadderResult) -> None:
    stages = [record.stage for record in ladder.rungs]
    assert stages == sorted(stages)
    assert set(stages) == {1, 2, 3, 4, 5, 6, 7, 8, 9}
    top = ladder.solution.model
    assert top.name == "epnp-ns"
    assert top.flow is True
    assert top.steric is True
    assert top.concentration_M == pytest.approx(CONCENTRATION_M)


def test_num18_every_nonlinear_rung_carries_a_convergence_record(
    ladder: LadderResult,
) -> None:
    for record in ladder.rungs:
        if record.stage == 1:
            # Linear Poisson-Boltzmann is a single linear solve and has none.
            assert record.newton is None
            continue
        assert record.newton is not None, record.name
        assert record.newton["converged"] is True, record.summary()


def test_num18_the_two_space_changes_carry_the_fields_they_should(
    ladder: LadderResult,
) -> None:
    by_stage = {record.stage: record for record in ladder.rungs}

    third = by_stage[3]
    assert third.transferred_fields == (POTENTIAL,)
    assert set(third.cold_fields) == {"c_Na+", "c_Cl-"}

    sixth = by_stage[6]
    assert POTENTIAL in sixth.transferred_fields
    assert set(sixth.cold_fields) == {VELOCITY, PRESSURE}

    for record in ladder.rungs:
        if record.stage > 6:
            assert record.cold_fields == (), record.summary()


# NUM-16
def test_num18_re_solving_a_converged_rung_costs_one_iteration_and_moves_nothing(
    ladder: LadderResult,
) -> None:
    solution = ladder.solution
    model = solution.model
    mesh = solution.space.mesh
    thermal_V = model.scales.potential_V

    carried = transfer(solution, model, mesh)
    difference = carried.state.vec.CreateVector()
    difference.data = carried.state.vec - solution.state.vec
    assert difference.Norm() == pytest.approx(0.0, abs=1e-12 * solution.state.vec.Norm()), (
        "a transfer onto the same field set must be a copy, not an interpolation"
    )

    scale = model.scales
    again = model.solve(
        mesh,
        AXISYMMETRIC,
        initial=carried,
        potential_values=mesh.BoundaryCF({"cis": 0.0, "trans": BIAS_V / thermal_V}),
        surface_charge=ngs.CF(SURFACE_CHARGE_C_M2 / scale.surface_charge_C_m2),
        # Read off the solution rather than rebuilt. A distance field is a
        # discrete grid function, so a second call to ``wall_distance`` would
        # give a numerically different one and this would no longer be the same
        # operator — which is precisely why ``ModelSolution`` carries it.
        wall_distance_nm=solution.wall_distance_nm,
    )
    assert again.newton is not None
    logger.info("re-solving the converged top of the ladder: %s", again.newton.summary())
    assert again.newton.converged is True
    assert again.newton.iterations in (0, 1), (
        "re-solving a converged state must cost at most one iteration the "
        "update-based criterion needs to see that there is nothing to do; more than "
        "that means the transfer is lossy, and the ladder is paying for it at every "
        f"rung ({again.newton.summary()})"
    )
    assert again.newton.forced_steps == 0

    drift = again.state.vec.CreateVector()
    drift.data = again.state.vec - solution.state.vec
    relative = drift.Norm() / solution.state.vec.Norm()
    logger.info("the re-solved state moved by %.3e relative", relative)
    assert relative < 1e-6


def test_num18_the_transfer_preserves_the_potential_across_a_space_change(
    ladder: LadderResult,
) -> None:
    mesh = ladder.solution.space.mesh
    rungs = default_ladder(
        mesh,
        concentration_M=CONCENTRATION_M,
        bias_V=BIAS_V,
        surface_charge_C_m2=SURFACE_CHARGE_C_M2,
        solid_permittivities=MEMBRANE_PERMITTIVITY,
        start_concentration_M=None,
        charge_steps=1,
    )
    electrostatic = next(rung for rung in rungs if rung.stage == 2)
    coupled = next(rung for rung in rungs if rung.stage == 3)

    solved = electrostatic.model.solve(
        mesh, AXISYMMETRIC, boundaries=electrostatic.boundaries, **electrostatic.solve_kwargs
    )
    carried = transfer(solved, coupled.model, mesh, coupled.boundaries)

    departure = ngs.Integrate((carried.potential - solved.potential) ** 2, mesh)
    magnitude = ngs.Integrate(solved.potential**2 + 1.0, mesh)
    assert departure / magnitude == pytest.approx(0.0, abs=1e-20)

    # And the fields the previous model did not solve for start where the model
    # says is admissible, not at zero: c~_i = 0 fails the NUM-17 positivity gate
    # before Newton takes a step.
    for species in coupled.model.species:
        concentration = carried.concentration(species)
        assert ngs.Integrate(
            (concentration - 1.0) ** 2, mesh, definedon=mesh.Materials(coupled.model.fluid)
        ) == pytest.approx(0.0, abs=1e-20)


def test_fr25_the_ladder_record_can_reconstruct_the_run(ladder: LadderResult) -> None:
    summary = ladder.summary()
    assert summary["stages"] == [1, 2, 3, 4, 5, 6, 7, 8, 9]
    assert summary["mesh"]["elements"] > 0
    assert summary["iterations"] == ladder.iterations
    assert 0.0 < summary["minimum_damping_used"] <= 1.0
    # The stabilisation mode is load-bearing for the Phase-1 COMSOL comparison
    # (§6.4/§7.4): unstabilised this phase, and recorded so the comparison can
    # attribute a discrepancy to the discretisation rather than to a bug (FR-25).
    assert summary["stabilisation"] == "none"

    hard = [record.name for record in ladder.rungs if record.minimum_damping_used < 0.1]
    logger.info("rungs that needed damping below 0.1: %s", hard or "none")
    for record in summary["rungs"]:
        assert record["model"]
        assert record["seconds"] >= 0.0


# NUM-18, FR-48, PHY-09
def test_num18_a_ladder_to_unequal_reservoirs_ends_where_a_cold_solve_of_its_top_does() -> None:
    # A rung that dropped trans's salt or the electrodes' term would end elsewhere than the
    # top rung's own operator, solved cold; and the reservoirs must move the current.
    mesh = mesh_cylinder_pore(PORE, maxh_nm=3.0, wall_h_nm=0.5)
    distance = wall_distance(mesh, "wall", order=AXISYMMETRIC.element_order)

    def climbed(ratio: float | None) -> tuple[tuple[Rung, ...], LadderResult]:
        rungs = default_ladder(
            mesh,
            concentration_M=CONCENTRATION_M,
            bias_V=BIAS_V,
            surface_charge_C_m2=SURFACE_CHARGE_C_M2,
            solid_permittivities=MEMBRANE_PERMITTIVITY,
            wall_distance_nm=distance,
            target="pnp-ns",
            charge_steps=2,
            concentration_steps=2,
            reservoir_ratio=ratio,
        )
        return rungs, run_ladder(rungs)

    def current(solution: ModelSolution) -> float:
        return total_current(reaction_flux_currents(solution, measures=AXISYMMETRIC))

    ratio = 0.1 / CONCENTRATION_M
    rungs, result = climbed(ratio)
    names = [rung.name for rung in rungs]
    ramp = [name for name in names if name.startswith("5-ramp-trans-")]
    assert ramp == ["5-ramp-trans-0.50", "5-ramp-trans-1.00"]
    assert names.index(ramp[0]) > max(
        index for index, name in enumerate(names) if name.startswith("5-ramp-bias-")
    )
    top = rungs[-1]
    assert top.stage == 9
    trans = top.solve_kwargs["concentration_values"]
    assert set(trans) == {"Na+", "Cl-"}
    cold = top.model.solve(mesh, top.measures, boundaries=top.boundaries, **top.solve_kwargs)
    climbed_A, cold_A = current(result.solution), current(cold)
    logger.info(
        "unequal reservoirs: %d rungs, %.2f s, I %.10e A, cold %.10e A",
        len(result.rungs),
        result.seconds,
        climbed_A,
        cold_A,
    )
    assert climbed_A == pytest.approx(cold_A, rel=1e-8)
    _, equal = climbed(None)
    equal_A = current(equal.solution)
    logger.info("equal reservoirs: I %.10e A", equal_A)
    assert abs(climbed_A - equal_A) > 0.1 * abs(equal_A)


def _salt_climb(
    concentration_M: float, *, steps: int, surface_charge_C_m2: float
) -> tuple[list[str], LadderResult | GateViolationError]:
    mesh = mesh_cylinder_pore(PORE, maxh_nm=3.0, wall_h_nm=0.5)
    ran: list[str] = []
    try:
        result = run_ladder(
            default_ladder(
                mesh,
                concentration_M=concentration_M,
                bias_V=0.05,
                surface_charge_C_m2=surface_charge_C_m2,
                solid_permittivities=MEMBRANE_PERMITTIVITY,
                wall_distance_nm=wall_distance(mesh, "wall", order=AXISYMMETRIC.element_order),
                concentration_steps=steps,
            ),
            on_rung=lambda _, rung: ran.append(rung.name),
        )
    except GateViolationError as refused:
        return [name for name in ran if name.startswith("9-")], refused
    assert [record.name for record in result.rungs] == ran
    return [name for name in ran if name.startswith("9-")], result


# NUM-18, PHY-06
def test_ver160_a_salt_step_past_the_packing_limit_is_split_and_moves_no_number() -> None:
    # The state at a salt does not depend on the salts below it, so the split climb ends where a
    # climb of eight steps, none of them split, does.
    split, one = _salt_climb(3.0, steps=1, surface_charge_C_m2=SURFACE_CHARGE_C_M2)
    whole, eight = _salt_climb(3.0, steps=8, surface_charge_C_m2=SURFACE_CHARGE_C_M2)
    assert split == ["9-salt-0.3873M", "9-salt-3M"]
    assert len(whole) == 8
    assert isinstance(one, LadderResult) and isinstance(eight, LadderResult)
    split_A, whole_A = (
        total_current(reaction_flux_currents(each.solution, measures=AXISYMMETRIC))
        for each in (one, eight)
    )
    logger.info("3 M split once: I %.15e A; in eight steps: %.15e A", split_A, whole_A)
    assert split_A == pytest.approx(whole_A, rel=1e-8)


# NUM-18, PHY-06, QR-12
def test_ver160_a_salt_whose_own_bulk_passes_the_limit_is_refused_and_not_split_for_ever() -> None:
    ran, refused = _salt_climb(14.0, steps=4, surface_charge_C_m2=0.0)
    assert isinstance(refused, GateViolationError)
    assert refused.gate == "packing fraction"
    salts = [float(name.removeprefix("9-salt-").removesuffix("M")) for name in ran]
    logger.info("14 M: refused at %.4g M after %s", salts[-1], salts[:-1])
    assert salts == sorted(salts)
    assert 1.0 < salts[-1] / salts[-2] < CLOSEST_SALT_RATIO
    assert len(salts) == 8


# NUM-18, NUM-02
def test_num18_a_ladder_in_logarithms_climbs_to_its_single_rungs_state() -> None:
    # A rung left primitive hands the next a concentration that may stand below zero, whose
    # logarithm does not exist; and a ladder that ignored the unknown would record a run that
    # never happened. The primitive ladder's current is the third route.
    mesh = mesh_cylinder_pore(PORE, maxh_nm=3.0, wall_h_nm=0.25)
    distance = wall_distance(mesh, "wall", order=AXISYMMETRIC.element_order)

    def climbed(*, log_variables: bool) -> tuple[tuple[Rung, ...], LadderResult]:
        rungs = default_ladder(
            mesh,
            concentration_M=CONCENTRATION_M,
            bias_V=0.2,
            surface_charge_C_m2=SURFACE_CHARGE_C_M2,
            solid_permittivities=MEMBRANE_PERMITTIVITY,
            wall_distance_nm=distance,
            start_concentration_M=None,
            charge_steps=1,
            log_variables=log_variables,
        )
        return rungs, run_ladder(rungs)

    def current(solution: ModelSolution) -> float:
        return total_current(reaction_flux_currents(solution, measures=AXISYMMETRIC))

    rungs, logarithmic = climbed(log_variables=True)
    for rung, record in zip(rungs, logarithmic.rungs, strict=True):
        switches = rung.model.provenance.get("switches", {})
        assert switches.get("log_variables", False) is (rung.stage >= 3), record.name
    top = rungs[-1]
    cold = top.model.solve(mesh, top.measures, boundaries=top.boundaries, **top.solve_kwargs)
    for name in (field.name for field in top.model.fields):
        ends, alone = logarithmic.solution.solved(name).vec, cold.solved(name).vec
        difference = ends.CreateVector()
        difference.data = ends - alone
        assert float(difference.Norm()) <= 1e-8 * float(alone.Norm()), name

    _, primitive = climbed(log_variables=False)
    currents = current(logarithmic.solution), current(primitive.solution)
    logger.info(
        "in logarithms %d iterations, I %.10e A; primitive %d iterations, I %.10e A",
        logarithmic.iterations,
        currents[0],
        primitive.iterations,
        currents[1],
    )
    # Two discretisations of one problem: they agree to the mesh's error and not to round-off.
    difference_of_routes = abs(currents[0] / currents[1] - 1.0)
    assert 1e-9 < difference_of_routes < 1e-3


# NUM-18, PHY-07
def test_num18_a_ladder_ends_at_its_single_rungs_state_with_the_mass_kept_and_without() -> None:
    # A ladder that ignored the density continuity would end at the other balance and record the
    # one the case asked for: the two flows differ by more than either route's own error.
    mesh = mesh_cylinder_pore(PORE, maxh_nm=3.0, wall_h_nm=0.25)
    distance = wall_distance(mesh, "wall", order=AXISYMMETRIC.element_order)
    half = PORE.membrane_thickness_nm / 2.0
    indicator = axial_indicator(mesh, lower_nm=-half, upper_nm=half)
    flows: dict[bool, float] = {}
    for kept in (True, False):
        rungs = default_ladder(
            mesh,
            concentration_M=CONCENTRATION_M,
            bias_V=0.05,
            surface_charge_C_m2=SURFACE_CHARGE_C_M2,
            solid_permittivities=MEMBRANE_PERMITTIVITY,
            wall_distance_nm=distance,
            start_concentration_M=None,
            charge_steps=1,
            log_variables=True,
            density_continuity=kept,
        )
        climbed = run_ladder(rungs)
        for rung in rungs:
            held = rung.model.provenance.get("switches", {}).get("density_continuity", False)
            assert held is (kept and rung.stage >= 7), rung.name
        top = rungs[-1]
        cold = top.model.solve(mesh, top.measures, boundaries=top.boundaries, **top.solve_kwargs)
        for name in (field.name for field in top.model.fields):
            ends, alone = climbed.solution.solved(name).vec, cold.solved(name).vec
            difference = ends.CreateVector()
            difference.data = ends - alone
            assert float(difference.Norm()) <= 1e-8 * float(alone.Norm()), (kept, name)
        flows[kept] = indicator_eof(climbed.solution, AXISYMMETRIC, indicator)
    moved = abs(flows[True] / flows[False] - 1.0)
    logger.info("the water flow moves by %.3e where its mass is kept", moved)
    assert 1e-6 < moved < 1e-3
