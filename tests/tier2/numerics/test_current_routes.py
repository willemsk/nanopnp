"""VER-11 and VER-130 (FR-17, FR-23, NUM-23 to NUM-26, QR-04, RSK-03): the current's routes."""

from __future__ import annotations

import logging
from collections.abc import Sequence
from dataclasses import dataclass, replace
from pathlib import Path
from typing import TYPE_CHECKING

import ngsolve as ngs
import numpy as np
import pytest
import yaml

from nanopnp import Case, Session
from nanopnp.api.results import RunData
from nanopnp.core.errors import InvalidValueError
from nanopnp.geometry.analyte import PoreWithAnalyte, SphereBody
from nanopnp.geometry.pore import CylinderPore
from nanopnp.io.artefact import StageInputs
from nanopnp.io.case import CASE_SCHEMA
from nanopnp.io.store import Store
from nanopnp.mesh.ingest import deployed_mesh
from nanopnp.mesh.primitives import mesh_cylinder_pore, mesh_pore_with_analyte
from nanopnp.numerics.measures import AXISYMMETRIC
from nanopnp.physics import nernst_planck, registry
from nanopnp.physics.interface import ModelSolution
from nanopnp.physics.kernel import KernelTerm
from nanopnp.physics.terms import Term
from nanopnp.pipeline.run import offered
from nanopnp.post import qoi
from nanopnp.post.export import restored
from nanopnp.post.indicator import (
    IndicatorError,
    axial_indicator,
    fluid_elements,
    lumen_band,
    lumen_indicator,
)
from nanopnp.post.sections import lumen_currents, section_currents
from nanopnp.solve.continuation import default_ladder, run_ladder
from nanopnp.validation.charged_tube import write_parallelogram_profile

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.mesh.adapter import MeshData
    from nanopnp.pipeline.run import RunResult
    from nanopnp.post.sections import SectionCurrents

logger = logging.getLogger(__name__)

# VER-17
PORE = CylinderPore(pore_radius_nm=2.0, membrane_thickness_nm=13.0, reservoir_radius_nm=25.0)
CONCENTRATION_M = 0.5
# FR-17
BIAS_V = 0.05

SURFACE_CHARGE_C_M2 = -0.05

MEMBRANE_PERMITTIVITY = {"membrane": 2.0}


# NUM-18
@pytest.fixture(scope="module")
def solutions() -> dict[float, ModelSolution]:
    mesh = mesh_cylinder_pore(PORE, maxh_nm=5.0, wall_h_nm=0.4)
    converged: dict[float, ModelSolution] = {}
    for bias in (BIAS_V, -BIAS_V):
        ladder = default_ladder(
            mesh,
            concentration_M=CONCENTRATION_M,
            bias_V=bias,
            surface_charge_C_m2=SURFACE_CHARGE_C_M2,
            solid_permittivities=MEMBRANE_PERMITTIVITY,
            start_concentration_M=None,
            charge_steps=2,
        )
        # Stages 6 to 8 add the flow and the corrections, which this benchmark
        # does not need: the claim is about extraction, not about physics.
        classical = [rung for rung in ladder if rung.stage <= 5]
        result = run_ladder(classical)
        logger.info(
            "bias %+0.0f mV: %d rungs, %d iterations, %.1f s",
            bias * 1e3,
            len(result.rungs),
            result.iterations,
            result.seconds,
        )
        converged[bias] = result.solution
    return converged


def _indicator(
    solution: ModelSolution, *, fraction: float = 0.8, shift_nm: float = 0.0
) -> ngs.GridFunction:
    lower, upper = lumen_band(PORE, fraction=fraction)
    return axial_indicator(
        solution.space.mesh,
        lower_nm=lower + shift_nm,
        upper_nm=upper + shift_nm,
        order=AXISYMMETRIC.element_order,
    )


# NUM-24, NUM-25, NUM-26
@pytest.mark.parametrize("sign", [1.0, -1.0])
def test_ver11_the_two_current_routes_agree_at_the_lowest_envelope_bias(
    solutions: dict[float, ModelSolution], sign: float
) -> None:
    solution = solutions[sign * BIAS_V]
    indicator = _indicator(solution)
    by_indicator = qoi.indicator_currents(solution, AXISYMMETRIC, indicator)
    by_reaction = qoi.reaction_flux_currents(solution, "cis", measures=AXISYMMETRIC)

    agreement = qoi.RouteAgreement(
        indicator_A=qoi.total_current(by_indicator),
        reaction_A=qoi.total_current(by_reaction),
    )
    logger.info(
        "bias %+0.0f mV: psi %.6e A, reaction %.6e A, relative difference %.2e",
        sign * BIAS_V * 1e3,
        agreement.indicator_A,
        agreement.reaction_A,
        agreement.relative_difference,
    )
    agreement.check()

    # Species by species as well as in total: two per-species errors that cancel
    # in the sum would pass the check above and still corrupt the transport
    # number, which NUM-27 derives from the same integrals.
    for species, current in by_indicator.items():
        pair = qoi.RouteAgreement(indicator_A=current, reaction_A=by_reaction[species])
        assert pair.relative_difference < qoi.ROUTE_AGREEMENT_TOLERANCE, (
            f"{species}: {pair.summary()}"
        )


def test_ver11_a_symmetric_pore_shows_no_rectification_the_extraction_invented(
    solutions: dict[float, ModelSolution],
) -> None:
    forward = qoi.extract(
        solutions[BIAS_V], AXISYMMETRIC, _indicator(solutions[BIAS_V]), bias_V=BIAS_V
    )
    reverse = qoi.extract(
        solutions[-BIAS_V], AXISYMMETRIC, _indicator(solutions[-BIAS_V]), bias_V=-BIAS_V
    )
    ratio = qoi.rectification(forward, reverse)
    spurious = abs(ratio - 1.0)
    assert forward.agreement is not None
    assert reverse.agreement is not None
    worst = max(forward.agreement.relative_difference, reverse.agreement.relative_difference)
    logger.info(
        "symmetric pore at +/-%.0f mV: RR = %.6f, spurious signal %.2e, worst route "
        "difference %.2e, declared tolerance %.1e",
        BIAS_V * 1e3,
        ratio,
        spurious,
        worst,
        qoi.ROUTE_AGREEMENT_TOLERANCE,
    )
    assert worst < qoi.ROUTE_AGREEMENT_TOLERANCE
    assert spurious < qoi.ROUTE_AGREEMENT_TOLERANCE, (
        f"a pore symmetric in z cannot rectify, but the extraction reports "
        f"RR - 1 = {spurious:.3e}; that is the failure mode RSK-03 names"
    )


# NUM-24
def test_ver11_conductance_is_positive_at_both_signs_of_the_bias(
    solutions: dict[float, ModelSolution],
) -> None:
    for bias in (BIAS_V, -BIAS_V):
        solution = solutions[bias]
        quantities = qoi.extract(solution, AXISYMMETRIC, _indicator(solution), bias_V=bias)
        assert quantities.conductance_S > 0.0, quantities.summary()
        assert 0.0 < quantities.transport_number < 1.0


def test_ver11_a_negatively_charged_pore_is_cation_selective(
    solutions: dict[float, ModelSolution],
) -> None:
    solution = solutions[BIAS_V]
    quantities = qoi.extract(solution, AXISYMMETRIC, _indicator(solution), bias_V=BIAS_V)
    logger.info(
        "t+ = %.4f at %.2f M against %.3f C/m^2",
        quantities.transport_number,
        CONCENTRATION_M,
        SURFACE_CHARGE_C_M2,
    )
    assert quantities.transport_number > 0.5, (
        "a negatively charged wall excludes the anion, so the cation must carry "
        f"more than half the current; got {quantities.transport_number:.4f}"
    )


@pytest.mark.parametrize(
    ("fraction", "shift_nm"),
    [(0.8, 0.0), (0.5, 2.0), (0.5, -2.0), (0.3, 0.0), (0.98, 0.0)],
    ids=["centred", "shifted-up", "shifted-down", "narrow", "whole-lumen"],
)
def test_num24_the_indicator_current_does_not_depend_on_the_band(
    solutions: dict[float, ModelSolution], fraction: float, shift_nm: float
) -> None:
    solution = solutions[BIAS_V]
    reference = qoi.total_current(
        qoi.reaction_flux_currents(solution, "cis", measures=AXISYMMETRIC)
    )
    current = qoi.total_current(
        qoi.indicator_currents(
            solution, AXISYMMETRIC, _indicator(solution, fraction=fraction, shift_nm=shift_nm)
        )
    )
    difference = abs(current - reference) / abs(reference)
    logger.info(
        "band fraction %.2f shifted %+.1f nm: I = %.6e A, %.2e from the reaction flux",
        fraction,
        shift_nm,
        current,
        difference,
    )
    assert difference < qoi.ROUTE_AGREEMENT_TOLERANCE, (
        f"the current moved by {difference:.3e} when the psi band moved; the domain form "
        "is cross-section independent or it is not usable (NUM-23, NUM-24)"
    )


# NUM-34
CORRECTED_PORE = CylinderPore(
    pore_radius_nm=2.0, membrane_thickness_nm=6.0, reservoir_radius_nm=10.0
)

CORRECTED_CASE = """
schema: nanopnp/case/v0.10
name: corrected-routes
inputs:
  mesh: {{path: {path}, format: vol, groups: {{default: interface}}}}
electrolyte:
  species: [{{name: Na+, z: +1}}, {{name: Cl-, z: -1}}]
  concentration_M: 0.1
  temperature_K: 298.15
  parameters: willems2020_nacl
  corrections:
    diffusivity:  {{model: willems2020_nacl, wall: true, concentration: true}}
    mobility:     {{model: willems2020_nacl, wall: true, concentration: true}}
    viscosity:    {{model: willems2020_nacl, wall: true, concentration: true}}
    permittivity: {{model: willems2020_nacl}}
    density:      {{model: willems2020_nacl}}
boundary_conditions: {{bias_V: 0.02, ground: cis}}
physics: {{model: epnp-ns, solid_permittivities: {{membrane: 3.2}}}}
numerics: {{continuation: default_ladder, stabilisation: none}}
outputs: [current]
"""

# Measured at maxh 4.0 nm on the 124-element mesh of
# knowledge/06-numerics-fem/07-quantities-of-interest-and-the-flux-trap.md.
INADMISSIBLE_WALL_H_NM = 1.0

# NUM-26, PHY-02
PLAUSIBLE_WALL_H_NM = 0.5

# NUM-34
ADMISSIBLE_WALL_H_NM = 0.35

# Measured at wall_h 0.35 nm (2.6514e-11 A) and 0.25 nm (2.6538e-11 A).
RESOLVED_CURRENT_A = 2.65e-11


# NUM-34
def _run_corrected(tmp_path: Path, wall_h_nm: float) -> RunResult:
    from nanopnp.io.store import Store
    from nanopnp.pipeline.case import loads_case
    from nanopnp.pipeline.run import run_document

    work = tmp_path / f"wall-{wall_h_nm}"
    work.mkdir(parents=True, exist_ok=True)
    path = work / "pore.vol"
    mesh_cylinder_pore(CORRECTED_PORE, maxh_nm=4.0, wall_h_nm=wall_h_nm).ngmesh.Save(str(path))
    text = CORRECTED_CASE.format(path=path)
    return run_document(
        loads_case(text),
        case_text=text,
        store=Store(work / "store"),
        workspace=work / "scratch",
        write=False,
    )


# NUM-34, QR-12
def test_ver40_the_coarse_mesh_is_refused_rather_than_returning_a_current(tmp_path) -> None:
    from nanopnp.numerics.gates import GateViolationError

    with pytest.raises(GateViolationError) as raised:
        _run_corrected(tmp_path, INADMISSIBLE_WALL_H_NM)
    message = str(raised.value)
    logger.info("wall_h %.2f nm refused: %s", INADMISSIBLE_WALL_H_NM, message)
    assert "wall-distance admissibility" in message
    assert "min d" in message


# NUM-34
def test_ver40_the_plausible_mesh_passes_num26_and_is_still_refused(tmp_path) -> None:
    from dataclasses import replace as replace_dataclass

    from nanopnp.charge.stage import ResolvedFields
    from nanopnp.mesh.ingest import ingest
    from nanopnp.numerics.gates import GateViolationError
    from nanopnp.numerics.measures import AXISYMMETRIC as MEASURES
    from nanopnp.pipeline.case import loads_case, resolve
    from nanopnp.post.indicator import axial_indicator
    from nanopnp.solve.continuation import run_ladder as climb
    from nanopnp.solve.state import check_wall_distance, ladder, wall_distance_field

    work = tmp_path / "plausible"
    work.mkdir()
    path = work / "pore.vol"
    mesh_cylinder_pore(CORRECTED_PORE, maxh_nm=4.0, wall_h_nm=PLAUSIBLE_WALL_H_NM).ngmesh.Save(
        str(path)
    )
    resolved = resolve(loads_case(CORRECTED_CASE.format(path=path)))
    ingested = ingest(resolved.mesh, resolved)
    order = int(resolved.model_options.get("order", MEASURES.element_order))
    measures = replace_dataclass(MEASURES, element_order=order)
    distance = wall_distance_field(resolved, ingested.mesh, order=order)

    # The gate refuses it. Raised here rather than through the run driver so that
    # the solve below can still be performed: what this test needs is both facts
    # about *one* mesh, and the production path stops at the first.
    with pytest.raises(GateViolationError):
        check_wall_distance(resolved, ingested.mesh, distance)

    empty = ResolvedFields(charge=None, conservation=None, eps_r=None, material_means=())
    solution = climb(ladder(resolved, ingested.mesh, measures, distance, empty)).solution
    psi = axial_indicator(solution.space.mesh, lower_nm=-2.4, upper_nm=2.4, order=order)
    agreement = qoi.RouteAgreement(
        indicator_A=qoi.total_current(qoi.indicator_currents(solution, measures, psi)),
        reaction_A=qoi.total_current(qoi.reaction_flux_currents(solution, measures=measures)),
    )
    error = abs(agreement.reaction_A - RESOLVED_CURRENT_A) / RESOLVED_CURRENT_A
    logger.info(
        "wall_h %.2f nm: current %.6e A (%.1f %% from the resolved value), route agreement %.2e",
        PLAUSIBLE_WALL_H_NM,
        agreement.reaction_A,
        error * 100.0,
        agreement.relative_difference,
    )

    assert agreement.relative_difference < qoi.ROUTE_AGREEMENT_TOLERANCE, (
        "if NUM-26 caught this mesh, the gate would not be the only thing that does "
        "and this test would be asserting nothing"
    )
    assert error > 0.10, (
        "the whole point of this row is that the passing number is badly wrong; "
        f"measured {error:.1%} against the resolved value"
    )


# NUM-26
def test_ver40_the_admissible_mesh_passes_the_gate_and_both_routes(tmp_path) -> None:
    result = _run_corrected(tmp_path, ADMISSIBLE_WALL_H_NM)
    quantities = result.quantities
    routes = dict(quantities["route_agreement"])
    current = float(quantities["current_A"])
    error = abs(current - RESOLVED_CURRENT_A) / RESOLVED_CURRENT_A
    logger.info(
        "wall_h %.2f nm: current %.6e A (%.2f %% from the resolved value), route agreement %.2e",
        ADMISSIBLE_WALL_H_NM,
        current,
        error * 100.0,
        routes["relative_difference"],
    )
    assert routes["relative_difference"] < qoi.ROUTE_AGREEMENT_TOLERANCE
    assert error < 0.02

    # NUM-34 requires the measured minimum in the provenance manifest, whether or
    # not the gate fired: a field that passed narrowly is a fact about the mesh.
    measured = dict(result.manifest.geometry_and_mesh["wall_distance"])
    assert measured["minimum_nm"] > 0.0
    assert measured["negative_fraction"] == 0.0
    logger.info("NUM-34 recorded min d = %.3e nm", measured["minimum_nm"])


# NUM-26, NUM-30, VER-42
STABILISED_CONTRIBUTION = -1.906e-11


# NUM-26
@pytest.fixture(scope="module")
def stabilised() -> ModelSolution:
    mesh = mesh_cylinder_pore(PORE, maxh_nm=5.0, wall_h_nm=0.4)
    ladder = default_ladder(
        mesh,
        concentration_M=CONCENTRATION_M,
        bias_V=BIAS_V,
        surface_charge_C_m2=SURFACE_CHARGE_C_M2,
        solid_permittivities=MEMBRANE_PERMITTIVITY,
        start_concentration_M=None,
        charge_steps=2,
        stabilisation="willems2020",
    )
    result = run_ladder([rung for rung in ladder if rung.stage <= 5])
    logger.info(
        "reference at %+0.0f mV: %d rungs, %d iterations, %.1f s, max cell Peclet %.4f",
        BIAS_V * 1e3,
        len(result.rungs),
        result.iterations,
        result.seconds,
        result.max_cell_peclet or float("nan"),
    )
    return result.solution


# NUM-11, NUM-14, NUM-24, NUM-25, NUM-27, QR-04, VER-11
def test_num26_the_routes_agree_in_willems2020_only_because_psi_carries_the_term(
    stabilised: ModelSolution,
) -> None:
    indicator = _indicator(stabilised)
    by_indicator = qoi.indicator_currents(stabilised, AXISYMMETRIC, indicator)
    by_reaction = qoi.reaction_flux_currents(stabilised, "cis", measures=AXISYMMETRIC)
    contribution = qoi.stabilisation_currents(stabilised, AXISYMMETRIC, indicator)

    agreement = qoi.RouteAgreement(
        indicator_A=qoi.total_current(by_indicator),
        reaction_A=qoi.total_current(by_reaction),
    )
    total_contribution = qoi.total_current(contribution)
    bare = agreement.indicator_A - total_contribution
    without_the_term = abs(bare - agreement.reaction_A) / abs(agreement.reaction_A)
    logger.info(
        "reference: psi %.6e A, reaction %.6e A, agreement %.2e; bare psi integral %.6e A, "
        "%.2e from the reaction flux; S_i(psi) %.6e A (%.2f %% of I)",
        agreement.indicator_A,
        agreement.reaction_A,
        agreement.relative_difference,
        bare,
        without_the_term,
        total_contribution,
        100.0 * total_contribution / agreement.reaction_A,
    )
    agreement.check()

    # The gap the term closes, against the term measured on its own. Relative to
    # the contribution, not to the current: this is an assertion about whether the
    # reported number *is* the gap, and 1e-3 of the current would admit a reported
    # value wrong by a fifth of itself.
    gap = agreement.reaction_A - bare
    assert abs(gap - total_contribution) < 1.0e-3 * abs(total_contribution), (
        f"the two routes differ by {gap:.6e} A and the reported stabilisation "
        f"contribution is {total_contribution:.6e} A; NUM-26's amended identity says "
        "those are the same integral"
    )

    # And the gap matters: if it were inside the tolerance, the clause would be
    # bookkeeping rather than the reason the routes agree at all.
    assert without_the_term > 10.0 * qoi.ROUTE_AGREEMENT_TOLERANCE, (
        f"without S_i(psi) the routes are only {without_the_term:.2e} apart, inside "
        "ten times NUM-26's tolerance, so this solve cannot demonstrate the identity; "
        "the mesh is too fine or the mode is not active"
    )

    for species, current in by_indicator.items():
        pair = qoi.RouteAgreement(indicator_A=current, reaction_A=by_reaction[species])
        assert pair.relative_difference < qoi.ROUTE_AGREEMENT_TOLERANCE, (
            f"{species}: {pair.summary()}"
        )
        species_gap = by_reaction[species] - (current - contribution[species])
        assert abs(species_gap - contribution[species]) < 1.0e-3 * abs(contribution[species]), (
            f"{species}: gap {species_gap:.6e} A against a reported contribution of "
            f"{contribution[species]:.6e} A"
        )


# NUM-26, PHY-22
def test_num11_the_stabilisation_current_is_the_bias_and_is_exactly_zero_in_none(
    solutions: dict[float, ModelSolution], stabilised: ModelSolution
) -> None:
    unstabilised = solutions[BIAS_V]
    bare_none = qoi.stabilisation_currents(unstabilised, AXISYMMETRIC, _indicator(unstabilised))
    for species, value in bare_none.items():
        assert value == 0.0, (
            f"{species}: the 'none' mode assembles no stabilisation term, so its "
            f"contribution is exactly zero, not {value!r}"
        )

    indicator = _indicator(stabilised)
    contribution = qoi.total_current(
        qoi.stabilisation_currents(stabilised, AXISYMMETRIC, indicator)
    )
    plain = qoi.total_current(
        qoi.reaction_flux_currents(unstabilised, "cis", measures=AXISYMMETRIC)
    )
    biased = qoi.total_current(qoi.reaction_flux_currents(stabilised, "cis", measures=AXISYMMETRIC))
    measured_bias = biased - plain
    logger.info(
        "current in none %.6e A, in willems2020 %.6e A: bias %.6e A (%.2f %%); reported "
        "S_i(psi) %.6e A, residual %.2e of I",
        plain,
        biased,
        measured_bias,
        100.0 * measured_bias / plain,
        contribution,
        abs(measured_bias - contribution) / abs(plain),
    )

    assert abs(contribution) > 10.0 * qoi.ROUTE_AGREEMENT_TOLERANCE * abs(plain), (
        "a contribution inside ten times the route tolerance cannot be distinguished "
        f"from the routes' own disagreement; got {contribution:.6e} A against "
        f"{plain:.6e} A"
    )
    assert abs(measured_bias - contribution) < 5.0e-3 * abs(plain), (
        f"the single-run contribution {contribution:.6e} A does not reproduce the "
        f"two-run bias {measured_bias:.6e} A to the accuracy of the bare indicator "
        "integral; either the term is not the whole difference or one solve moved"
    )


# VER-130: round-off, taken against the largest term because diffusion and migration nearly cancel.
TERM_SUM_TOLERANCE = 1e-10
# The share of the largest below which a term would be present in name alone.
TERM_FLOOR = 1e-6


@pytest.fixture(scope="module")
def extended(tmp_path_factory: pytest.TempPathFactory) -> ModelSolution:
    work = tmp_path_factory.mktemp("extended")
    corrected = ("diffusivity", "mobility", "viscosity", "permittivity", "density")
    document = {
        "schema": CASE_SCHEMA,
        "name": "extended",
        "geometry": {
            "pore": {"shape": "cylinder", "radius_nm": 2.0},
            "membrane": {"thickness_nm": 6.0},
            "reservoir": {"radius_nm": 10.0},
        },
        "electrolyte": {
            "species": [{"name": "Na+", "z": 1}, {"name": "Cl-", "z": -1}],
            "concentration_M": 0.15,
            "parameters": "willems2020_nacl",
            "corrections": {
                **{each: {"model": "willems2020_nacl"} for each in corrected},
                "steric": {"model": "borukhov"},
            },
        },
        "boundary_conditions": {"bias_V": 0.1, "wall_charge_C_m2": SURFACE_CHARGE_C_M2},
        "physics": {"model": "epnp-ns", "solid_permittivities": {"membrane": 3.2}},
        "numerics": {"mesh": {"maxh_nm": 4.0, "wall_h_nm": ADMISSIBLE_WALL_H_NM}},
        "outputs": ["current", "eof_rate"],
    }
    path = work / "extended.yaml"
    path.write_text(yaml.safe_dump(document), encoding="utf-8")
    result = Session(Store(work / "store"), write=False).run(Case.load(path))
    assert result.resolved is not None
    inputs = StageInputs(
        resolved=result.resolved, upstream=offered("solve", result.artefacts, own=False)
    )
    solution, _ = restored(inputs, result.artefacts["solve"])
    return solution


def _the_terms_add_up(solution: ModelSolution, bands: list[tuple[float, float]]) -> dict[str, dict]:
    # Each band's terms, by species, once their sum is the whole flux's current at every band.
    model = solution.model
    measures = AXISYMMETRIC.at_order(model.order)
    indicators = [
        axial_indicator(solution.space.mesh, lower_nm=lower, upper_nm=upper, order=model.order)
        for lower, upper in bands
    ]
    loads = qoi.term_loads(solution, measures, indicators[0].space)
    found: dict[str, dict] = {}
    for band, indicator in zip(bands, indicators, strict=True):
        whole = qoi.indicator_currents(solution, measures, indicator)
        terms = loads.currents(indicator)
        assert set(terms) == set(whole) == set(model.species)
        for species, each in terms.items():
            largest = max(abs(value) for value in each.values())
            gap = abs(sum(each.values()) - whole[species]) / largest
            logger.info("%s at %s: %s, %.1e apart", species, band, each, gap)
            assert gap <= TERM_SUM_TOLERANCE, (
                f"{species} at {band}: the terms add up to {sum(each.values()):.6e} A, and the "
                f"whole flux carries {whole[species]:.6e} A"
            )
            found.setdefault(species, {})[band] = each
    return found


def test_ver130_the_classical_terms_currents_add_up_to_the_whole_flux(
    solutions: dict[float, ModelSolution], stabilised: ModelSolution
) -> None:
    bands = [(-0.65, 0.65), (3.0, 4.0), (-6.0, -5.5)]
    for solution, wanted in (
        (solutions[BIAS_V], {"Diffusion", "Migration"}),
        (stabilised, {"Diffusion", "Migration", "Stabilisation"}),
    ):
        for terms in _the_terms_add_up(solution, bands).values():
            assert all(set(each) == wanted for each in terms.values())


def test_ver130_each_term_of_the_extended_flux_carries_its_own_current(
    extended: ModelSolution,
) -> None:
    bands = [(-0.6, 0.6), (1.5, 2.5), (-2.9, -2.5)]
    fluxes = {"Diffusion", "Migration", "Steric flux", "Advection"}
    # The sum is one of forms and holds at any state, so the mode needs no solve of its own.
    biased = replace(extended, model=replace(extended.model, stabilisation="willems2020"))
    for solution, wanted in ((extended, fluxes), (biased, fluxes | {"Stabilisation"})):
        for species, terms in _the_terms_add_up(solution, bands).items():
            for band, each in terms.items():
                assert set(each) == wanted, (species, band)
                largest = max(abs(value) for value in each.values())
                for name in fluxes:
                    assert abs(each[name]) > TERM_FLOOR * largest, (species, band, name)


def test_ver130_a_registered_drift_comes_back_under_its_own_name(extended: ModelSolution) -> None:
    # Half of migration's drift, so its current is half of migration's.
    added = KernelTerm(
        "Extra drift",
        "PHY-04",
        Term(
            "Extra drift",
            "PHY-04",
            r"\tfrac{1}{2} z_i \mu_i c_i \nabla\varphi",
            joins="Nernst\N{EN DASH}Planck",
        ),
        drift=lambda context, side, species: (
            0.5 * nernst_planck.migration_drift(context, side, species)
        ),
        drift_text="z_i mu_i grad(phi~) / 2",
    )
    listed = [term.name for term in registry.declaration("epnp-ns").terms]
    with registry.TERMS.scoped():
        registry.TERMS.register(added.name, added)
        terms = registry.composed("epnp-ns", [*listed, added.name]).declaration.kernel_terms
    grown = replace(extended, model=replace(extended.model, terms=terms))
    for species, found in _the_terms_add_up(grown, [(-0.6, 0.6)]).items():
        for each in found.values():
            half = 0.5 * each["Migration"]
            assert each[added.name] == pytest.approx(half, rel=TERM_SUM_TOLERANCE), species


# The body of write_parallelogram_profile: 2 nm wide at z = -3 nm and 5 nm wide at z = 3 nm, in a
# membrane between -1.4 and 1.4 nm.
BODY_NM = (-3.0, 3.0)
FACES_NM = (-1.4, 1.4)


@dataclass(frozen=True)
class Reaching:
    solution: ModelSolution
    data: MeshData
    run: RunData

    @property
    def order(self) -> int:
        return int(self.solution.model.order)

    def lumen(self, z_nm: Sequence[float], *, by_term: bool = False) -> SectionCurrents:
        return lumen_currents(
            self.solution,
            AXISYMMETRIC.at_order(self.order),
            self.data,
            z_nm,
            order=self.order,
            by_term=by_term,
        )


@pytest.fixture(scope="module")
def reaching(tmp_path_factory: pytest.TempPathFactory) -> Reaching:
    work = tmp_path_factory.mktemp("reaching")
    document = {
        "schema": CASE_SCHEMA,
        "name": "reaching",
        "inputs": {"profile": {"path": str(write_parallelogram_profile(work / "profile.yaml"))}},
        "geometry": {"reservoir": {"radius_nm": 30.0}},
        "electrolyte": {
            "species": [{"name": "Na+", "z": 1}, {"name": "Cl-", "z": -1}],
            "concentration_M": 1.0,
        },
        "boundary_conditions": {"bias_V": 0.05},
        "physics": {
            "model": "pnp-ns",
            "solid_permittivities": {"protein": 20.0, "membrane": 3.2},
        },
        # At 10 the two routes' quadrature alone leaves 9e-7 of the largest species current.
        "numerics": {"mesh": {"size_scale": 5.0}},
        "outputs": ["current"],
    }
    path = work / "reaching.yaml"
    path.write_text(yaml.safe_dump(document), encoding="utf-8")
    result = Session(Store(work / "store")).run(Case.load(path))
    assert result.resolved is not None
    inputs = StageInputs(
        resolved=result.resolved, upstream=offered("solve", result.artefacts, own=False)
    )
    data = deployed_mesh(result.resolved, inputs.upstream.get("mesh"), solved=True).data
    solution, _ = restored(inputs, result.artefacts["solve"])
    return Reaching(solution, data, RunData.open(result.directory))


def test_ver130_every_section_of_the_lumen_gives_the_runs_current(reaching: Reaching) -> None:
    z_nm = [-2.9, -2.5, -2.0, -1.4, -1.0, 0.0, 1.0, 1.4, 2.0, 2.5, 2.9]
    found = reaching.lumen(z_nm, by_term=True)
    assert found.span_nm == pytest.approx(BODY_NM, abs=1e-9)
    departure = found.departure(reaching.run.record.quantities)
    logger.info("%.2e of the largest species current over %d sections", departure, len(z_nm))
    # numerics.nonlinear.rtol, at its default, as VER-114 (d).
    assert departure is not None and departure < 1e-6
    assert found.terms_A is not None
    # The whole flux's own integral at each height, which the terms' vectors take the place of.
    whole = reaching.lumen(z_nm)
    assert whole.terms_A is None
    for name, terms in found.terms_A.items():
        assert set(terms) == {"Diffusion", "Migration", "Advection"}
        scale = max(float(np.max(np.abs(values))) for values in terms.values())
        gap = np.max(np.abs(sum(terms.values()) - whole.currents_A[name]))
        assert gap <= TERM_SUM_TOLERANCE * scale, name


def test_ver130_between_the_faces_the_lumens_section_is_the_membranes(reaching: Reaching) -> None:
    whole = section_currents(
        reaching.solution,
        AXISYMMETRIC.at_order(reaching.order),
        reaching.data,
        np.linspace(*FACES_NM, 11)[1:-1],
        order=reaching.order,
        by_term=True,
    )
    lumen = reaching.lumen(whole.z_nm, by_term=True)
    np.testing.assert_allclose(lumen.half_nm, whole.half_nm, rtol=1e-9)
    assert whole.terms_A is not None and lumen.terms_A is not None
    for name, terms in whole.terms_A.items():
        scale = max(float(np.max(np.abs(values))) for values in terms.values())
        for term, values in terms.items():
            gap = np.max(np.abs(lumen.terms_A[name][term] - values))
            assert gap <= 1e-6 * scale, (name, term)


def test_ver130_a_section_that_does_not_separate_the_reservoirs_gives_no_current(
    reaching: Reaching,
) -> None:
    # The indicator would step on an electrode there, and the current would read plausibly.
    for z_nm in (3.0, 3.5, -3.2):
        with pytest.raises(InvalidValueError, match="ends of the pore's wall, -3 nm < z < 3 nm"):
            reaching.lumen([z_nm])
    elements = fluid_elements(reaching.solution.space.mesh)
    for lower_nm, upper_nm in ((2.8, 3.4), (4.0, 5.0)):
        with pytest.raises(
            IndicatorError, match=r"does not separate the two reservoirs.*-3 nm < z < 3"
        ):
            lumen_indicator(elements, lower_nm=lower_nm, upper_nm=upper_nm, order=reaching.order)
    # What is offered to a user stays between the faces.
    for z_nm in (1.5, 2.0):
        with pytest.raises(InvalidValueError, match="between the membrane's faces"):
            reaching.run.section_currents([z_nm])


def test_ver130_beside_the_pores_body_the_indicator_is_the_reservoirs_own_value(
    reaching: Reaching,
) -> None:
    mesh = reaching.solution.space.mesh
    elements = fluid_elements(mesh)
    for lower_nm, upper_nm, outside_r_nm, value in ((1.8, 2.4, 9.0, 1.0), (-2.4, -1.8, 6.0, 0.0)):
        psi = lumen_indicator(elements, lower_nm=lower_nm, upper_nm=upper_nm, order=reaching.order)
        middle = 0.5 * (lower_nm + upper_nm)
        assert psi(mesh(0.5, middle)) == pytest.approx(0.5, abs=0.1)
        assert psi(mesh(outside_r_nm, middle)) == pytest.approx(value, abs=1e-12)


def test_ver130_beside_an_analyte_the_indicator_steps_across_the_ring_of_fluid() -> None:
    # No fluid is on the axis there, though the section lies between the ends of the wall.
    pore = CylinderPore(pore_radius_nm=3.0, membrane_thickness_nm=6.0, reservoir_radius_nm=9.0)
    mesh = mesh_pore_with_analyte(PoreWithAnalyte(pore, SphereBody(radius_nm=1.5)), maxh_nm=1.0)
    ring = {"lower_nm": -0.3, "upper_nm": 0.3}
    found = lumen_indicator(fluid_elements(mesh), **ring)
    whole = axial_indicator(mesh, **ring)
    assert np.max(np.abs(found.vec.FV().NumPy() - whole.vec.FV().NumPy())) < 1e-9


def test_ver130_a_terms_current_keeps_its_name_whatever_is_in_force(
    extended: ModelSolution,
) -> None:
    # A package's term that this state lacks has the name of the built-in part, and a page that
    # offers it names both by the model's whole list.
    clash = KernelTerm(
        "Diffusion",
        "PHY-04",
        Term("Diffusion", "PHY-04", "+ 0", joins="Nernst\N{EN DASH}Planck"),
        drift=nernst_planck.migration_drift,
    )
    measures = AXISYMMETRIC.at_order(extended.model.order)
    space = axial_indicator(
        extended.space.mesh, lower_nm=-0.6, upper_nm=0.6, order=extended.model.order
    ).space
    with registry.TERMS.scoped():
        registry.TERMS.register(clash.name, clash)
        for terms in qoi.term_loads(extended, measures, space).loads.values():
            assert set(terms) == {
                "Nernst\N{EN DASH}Planck",
                "Migration",
                "Steric flux",
                "Advection",
            }
