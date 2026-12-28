"""The NUM-27 derived quantities and the NUM-26 route-agreement check."""

import math
from dataclasses import replace
from types import SimpleNamespace

import ngsolve as ngs
import pytest

from nanopnp.core.errors import ComputedValueError, InvalidValueError
from nanopnp.geometry.pore import CylinderPore
from nanopnp.mesh.primitives import mesh_cylinder_pore_3d
from nanopnp.numerics.measures import AXISYMMETRIC, PLANAR_3D
from nanopnp.physics.coupled_model import CoupledModel
from nanopnp.physics.interface import ModelSolution
from nanopnp.physics.registry import create
from nanopnp.post import reversal
from nanopnp.post.indicator import axial_indicator, lumen_band
from nanopnp.post.qoi import (
    ROUTE_AGREEMENT_TOLERANCE,
    TRANSPORT_NUMBER_FLOOR,
    QuantitiesOfInterest,
    RouteAgreement,
    RouteDisagreementError,
    _check_species_routes,
    cis_referenced_bias,
    conductance,
    indicator_eof,
    reaction_flux_currents,
    rectification,
    rectification_ratio,
    resolved_transport_number,
    total_current,
    transport_number,
)
from nanopnp.post.reversal import SLOPE_STEP_V, BiasSolver, slope_conductance

CURRENTS = {"Na": 3.0e-9, "Cl": 1.0e-9}


def test_num27_total_current_is_the_sum_over_species() -> None:
    assert total_current(CURRENTS) == pytest.approx(4.0e-9, rel=1e-15)


def test_num27_transport_number_is_the_cation_share() -> None:
    assert transport_number(CURRENTS, ["Na"]) == pytest.approx(0.75, rel=1e-15)
    assert transport_number(CURRENTS, ["Cl"]) == pytest.approx(0.25, rel=1e-15)
    assert transport_number(CURRENTS, ["Na", "Cl"]) == pytest.approx(1.0, rel=1e-15)


def test_num27_transport_number_names_a_species_it_has_no_current_for() -> None:
    with pytest.raises(InvalidValueError, match="no current for K"):
        transport_number(CURRENTS, ["K"])


def test_num27_transport_number_is_undefined_at_zero_current() -> None:
    with pytest.raises(ComputedValueError, match="undefined at zero total current"):
        transport_number({"Na": 1.0e-9, "Cl": -1.0e-9}, ["Na"])


def test_num27_transport_number_near_the_reversal_potential_is_null_not_huge() -> None:
    # Unequal reservoirs at E_rev: species currents of 2.4e-10 A cancel to a 5e-26 A total on
    # the reversal search's pore, and t+ would read about 5e15, a ratio over round-off.
    species = 2.416e-10
    assert resolved_transport_number({"Na": species, "Cl": -species + 5.0e-26}, ["Na"]) is None
    assert resolved_transport_number({"Na": species, "Cl": -species}, ["Na"]) is None
    assert TRANSPORT_NUMBER_FLOOR == ROUTE_AGREEMENT_TOLERANCE
    # Just above the floor the ratio is reported, as at zero bias, where the total is the
    # species currents' order and t+ lies outside [0, 1].
    total = 2.0 * TRANSPORT_NUMBER_FLOOR * species * 1.01
    near = {"Na": species, "Cl": -species + total}
    assert resolved_transport_number(near, ["Na"]) == pytest.approx(species / total, rel=1e-12)
    # Just below it the floor is of the summed species currents, not of the largest one.
    below = 2.0 * TRANSPORT_NUMBER_FLOOR * species * 0.99
    assert resolved_transport_number({"Na": species, "Cl": -species + below}, ["Na"]) is None
    zero_bias = {"Na": 3.0e-10, "Cl": -1.0e-10}
    assert resolved_transport_number(zero_bias, ["Na"]) == pytest.approx(1.5, rel=1e-15)
    assert resolved_transport_number(CURRENTS, ["Na"]) == transport_number(CURRENTS, ["Na"])


def test_num27_rectification_ratio_is_the_ratio_of_magnitudes() -> None:
    assert rectification_ratio(4.0e-9, -2.0e-9) == pytest.approx(2.0, rel=1e-15)
    assert rectification_ratio(-4.0e-9, 2.0e-9) == pytest.approx(2.0, rel=1e-15)


def test_num27_rectification_ratio_is_undefined_at_zero_reverse_current() -> None:
    with pytest.raises(ComputedValueError, match="zero reverse current"):
        rectification_ratio(1.0e-9, 0.0)


def test_num27_conductance_is_the_chord_conductance() -> None:
    assert conductance(4.0e-9, 0.2) == pytest.approx(2.0e-8, rel=1e-15)
    assert conductance(-4.0e-9, -0.2) == pytest.approx(2.0e-8, rel=1e-15)


def test_num27_a_trans_grounded_bias_is_read_as_its_cis_referenced_negative() -> None:
    assert cis_referenced_bias(0.1, "cis") == 0.1
    assert cis_referenced_bias(0.1, "trans") == -0.1
    with pytest.raises(InvalidValueError, match="'cis' or 'trans'"):
        cis_referenced_bias(0.1, "bath")


def test_num27_conductance_is_undefined_at_zero_bias() -> None:
    with pytest.raises(InvalidValueError, match="undefined at zero bias"):
        conductance(1.0e-9, 0.0)


def _point(bias_V: float, current_A: float) -> QuantitiesOfInterest:
    return QuantitiesOfInterest(
        bias_V=bias_V,
        currents_A={"Na": current_A},
        current_A=current_A,
        transport_number=1.0,
        conductance_S=current_A / bias_V,
        eof_m3_s=None,
        agreement=None,
    )


def test_num27_rectification_compares_two_operating_points() -> None:
    assert rectification(_point(0.05, 4.0e-9), _point(-0.05, -2.0e-9)) == pytest.approx(2.0)


def test_ver133_rectification_refuses_a_current_of_round_off_or_of_ions_that_cancel() -> None:
    # Two round-offs divide to a ratio that reads as a rectifying pore.
    driven = _point(0.05, 4.0e-9)
    noise = replace(_point(-0.05, -1.0e-27), transport_number=None, conductance_S=None)
    cancelled = {"Na": -1.0e-10, "Cl": 1.0e-10 * (1.0 - 1.0e-6)}
    small = replace(
        _point(-0.05, total_current(cancelled)), currents_A=cancelled, transport_number=0.5
    )
    for reverse in (noise, small):
        with pytest.raises(ComputedValueError, match="too small beside the currents"):
            rectification(driven, reverse)


def test_num27_rectification_refuses_two_biases_of_the_same_sign() -> None:
    with pytest.raises(InvalidValueError, match="opposite biases"):
        rectification(_point(0.05, 4.0e-9), _point(0.1, 8.0e-9))


def test_num27_rectification_refuses_a_swapped_pair() -> None:
    with pytest.raises(InvalidValueError, match="must be the positive bias"):
        rectification(_point(-0.05, -2.0e-9), _point(0.05, 4.0e-9))


def test_qr12_rectification_refuses_a_nan_bias_on_either_side() -> None:
    with pytest.raises(InvalidValueError, match="must be the positive bias"):
        rectification(_point(float("nan"), 4.0e-9), _point(-0.05, -2.0e-9))
    with pytest.raises(InvalidValueError, match="opposite biases"):
        rectification(_point(0.05, 4.0e-9), _point(float("nan"), -2.0e-9))


def test_num26_agreeing_routes_pass_the_declared_tolerance() -> None:
    agreement = RouteAgreement(indicator_A=1.0e-9, reaction_A=1.0e-9 * (1.0 + 1e-9))
    assert agreement.relative_difference == pytest.approx(1e-9, rel=1e-6)
    agreement.check()


def test_num26_disagreeing_routes_name_both_currents_and_the_difference() -> None:
    agreement = RouteAgreement(indicator_A=1.0e-9, reaction_A=1.01e-9)
    assert agreement.relative_difference == pytest.approx(1.0 / 101.0, rel=1e-9)
    with pytest.raises(RouteDisagreementError) as raised:
        agreement.check()
    message = str(raised.value)
    assert "1.000000e-09" in message
    assert "1.010000e-09" in message
    assert "rectification signal" in message
    assert raised.value.rule == ("NUM-24", "NUM-25", "NUM-23", "RSK-03")


# QR-04
def test_num26_the_tolerance_is_declared_and_below_the_rectification_signal() -> None:
    assert ROUTE_AGREEMENT_TOLERANCE == 1e-3
    assert ROUTE_AGREEMENT_TOLERANCE < 1e-2


@pytest.mark.parametrize(
    ("indicator", "reaction"), [(1.0e-9, math.nan), (math.nan, 1.0e-9), (1.0e-9, math.inf)]
)
def test_num26_a_route_that_is_not_finite_fails_the_check(
    indicator: float, reaction: float
) -> None:
    agreement = RouteAgreement(indicator_A=indicator, reaction_A=reaction)
    assert agreement.relative_difference == math.inf
    with pytest.raises(RouteDisagreementError):
        agreement.check()


def test_num26_a_species_route_that_is_nan_fails_the_per_species_check() -> None:
    with pytest.raises(RouteDisagreementError, match="'Cl'"):
        _check_species_routes(
            {"Na": 3.0e-9, "Cl": 1.0e-9}, {"Na": 3.0e-9, "Cl": math.nan}, tolerance=1e-3
        )


def test_num26_two_vanishing_currents_do_not_divide_by_zero() -> None:
    agreement = RouteAgreement(indicator_A=0.0, reaction_A=0.0)
    assert agreement.relative_difference == 0.0
    agreement.check()


def test_num26_round_off_currents_at_zero_bias_fail_the_relative_check() -> None:
    agreement = RouteAgreement(indicator_A=2.288e-27, reaction_A=4.606e-25)
    assert agreement.relative_difference == pytest.approx(0.995, abs=1e-3)
    with pytest.raises(RouteDisagreementError):
        agreement.check()


# NUM-26, FR-48
def test_num26_unequal_reservoirs_check_the_routes_against_the_species_current() -> None:
    # Near E_rev the total vanishes while each species carries a current: relative to the total,
    # right routes fail; relative to the species current, a wrong one must still fail.
    species = 2.416e-10
    scale = max(5e-26, species)
    near = {"Na+": species, "Cl-": -species + 5e-26}
    close = {"Na+": species * (1.0 + 1e-6), "Cl-": -species * (1.0 - 1e-6)}
    apart = {"Na+": species * (1.0 + 1e-2), "Cl-": -species}
    for reaction, passes in ((close, True), (apart, False)):
        total = RouteAgreement(
            indicator_A=total_current(near), reaction_A=total_current(reaction), scale_A=scale
        )
        assert (total.relative_difference <= ROUTE_AGREEMENT_TOLERANCE) is passes
        assert total.summary()["scale_A"] == scale
        if passes:
            total.check()
            _check_species_routes(
                near, reaction, tolerance=ROUTE_AGREEMENT_TOLERANCE, scale_A=scale
            )
            unscaled = RouteAgreement(total_current(near), total_current(reaction))
            assert unscaled.relative_difference > ROUTE_AGREEMENT_TOLERANCE
        else:
            with pytest.raises(RouteDisagreementError):
                total.check()
            with pytest.raises(RouteDisagreementError, match="'Na\\+'"):
                _check_species_routes(
                    near, reaction, tolerance=ROUTE_AGREEMENT_TOLERANCE, scale_A=scale
                )
    assert "scale_A" not in RouteAgreement(1.0e-9, 1.0e-9).summary()


def test_ver133_the_slope_of_a_current_that_nothing_drives_is_null_and_solves_nothing() -> None:
    def solve(bias_V: float, start: object) -> ModelSolution:
        raise AssertionError(f"solved at {bias_V} V from {start}")

    model = create(
        "pnp-ns",
        concentration_M=0.1,
        migration=False,
        solid_permittivities={"membrane": 3.2},
    )
    assert isinstance(model, CoupledModel)
    assert model.undriven
    assert not create("pnp-ns", concentration_M=0.1).undriven  # type: ignore[attr-defined]
    extraction = SimpleNamespace(
        solution=ModelSolution(model=model, space=None, state=None, newton=None),
        solve_at=BiasSolver(solve, tolerance_V=1e-9, thermal_V=0.0257, reservoir_ratio=None),
        indicator=object(),
        bias_V=0.05,
    )
    found = slope_conductance(extraction)  # type: ignore[arg-type]
    assert found == {"slope_conductance_S": None, "slope_step_V": SLOPE_STEP_V}

    between = BiasSolver(solve, tolerance_V=1e-9, thermal_V=0.0257, reservoir_ratio=2.0)
    extraction.solve_at = between
    with pytest.raises(AssertionError, match="solved at"):
        slope_conductance(extraction)  # type: ignore[arg-type]


@pytest.mark.parametrize("migration", [False, True])
def test_ver133_the_slope_of_two_unresolved_totals_is_null_without_migration(
    monkeypatch: pytest.MonkeyPatch, migration: bool
) -> None:
    # A force on the water alone carries both ions: the slope would be one of two remainders.
    model = create(
        "epnp-ns", concentration_M=0.1, migration=migration, dielectric_gradient_forces=True
    )
    assert isinstance(model, CoupledModel) and not model.undriven
    carried = {"Na": 1.0e-10, "Cl": -1.0e-10}
    monkeypatch.setattr(reversal, "extract", lambda *_, **__: None)
    monkeypatch.setattr(
        reversal,
        "indicator_currents",
        lambda last, *_: {**carried, "Na": carried["Na"] + last * 1.0e-12},
    )
    extraction = SimpleNamespace(
        solution=ModelSolution(model=model, space=None, state=None, newton=None),
        measures=None,
        solve_at=BiasSolver(
            lambda bias_V, start: bias_V,  # type: ignore[arg-type, return-value]
            tolerance_V=1e-9,
            thermal_V=0.0257,
            reservoir_ratio=None,
        ),
        indicator=object(),
        bias_V=0.05,
    )
    found = slope_conductance(extraction)["slope_conductance_S"]  # type: ignore[arg-type]
    assert found == (pytest.approx(1.0e-12) if migration else None)


def test_fr25_the_summary_states_the_two_pi_convention() -> None:
    point = _point(0.05, 4.0e-9)
    summary = point.summary()
    assert summary["two_pi_included"] is True
    assert summary["current_A"] == pytest.approx(4.0e-9)
    assert math.isfinite(summary["conductance_S"])
    assert "route_agreement" not in summary

    checked = _point(0.05, 4.0e-9)
    checked = QuantitiesOfInterest(
        **{**checked.__dict__, "agreement": RouteAgreement(4.0e-9, 4.0e-9)}
    )
    assert checked.summary()["route_agreement"]["relative_difference"] == 0.0


def test_num27_a_3d_flow_rate_and_current_carry_no_two_pi() -> None:
    pore = CylinderPore(pore_radius_nm=2.0, membrane_thickness_nm=6.0, reservoir_radius_nm=10.0)
    mesh = mesh_cylinder_pore_3d(pore, maxh_nm=2.5, wall_h_nm=1.0)
    model = create("pnp-ns", concentration_M=1.0)
    state = model.cold_state(mesh)
    names = [field.name for field in model.fields]
    state.components[names.index("velocity")].Set(ngs.CF((0.0, 0.0, 1.0)))
    solution = ModelSolution(model=model, space=state.space, state=state)
    lower, upper = lumen_band(pore)
    indicator = axial_indicator(mesh, lower_nm=lower, upper_nm=upper)

    flow = indicator_eof(solution, PLANAR_3D, indicator)
    through_the_lumen = model.scales.volumetric_flow_m3_s * math.pi * pore.pore_radius_nm**2
    assert flow == pytest.approx(through_the_lumen, rel=5e-3)

    with pytest.raises(InvalidValueError, match=r"This mesh is 3D"):
        reaction_flux_currents(solution, measures=AXISYMMETRIC)
