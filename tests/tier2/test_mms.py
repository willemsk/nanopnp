"""VER-18: the method of manufactured solutions on the full coupled system."""

from collections.abc import Callable
from dataclasses import replace

import numpy as np
import pytest
import sympy as sp

from nanopnp.core.errors import InvalidValueError
from nanopnp.io.vocabulary import (
    POTENTIAL,
    PRESSURE,
    VELOCITY,
)
from nanopnp.materials.electrolyte import CorrectionChoice, CorrectionSwitches, Electrolyte
from nanopnp.mesh.primitives import CoupledBoundaries, CylinderGeometry
from nanopnp.numerics.measures import Measures
from nanopnp.physics.coupled_model import CoupledModel
from nanopnp.validation.mms import (
    AXIAL,
    DENSITY,
    RADIAL,
    ManufacturedSolution,
    constant_coefficients,
    convergence_rates,
    weighted_l2_error,
)

AXISYMMETRIC = Measures(symmetry="axisymmetric", element_order=2)
RADIUS_NM, LENGTH_NM = 2.0, 4.0
MESH_SIZES_NM = (0.4, 0.2, 0.1)

# NUM-06
BOUNDARIES = CoupledBoundaries(
    potential="wall|end",
    concentration="wall|end",
    velocity="wall|end",
    velocity_axis="axis",
)


def _model() -> CoupledModel:
    electrolyte = Electrolyte.from_parameter_file(
        switches=replace(CorrectionSwitches.classical(), steric="borukhov")
    )
    return CoupledModel(
        electrolyte=electrolyte,
        concentration_M=0.1,
        name="mms",
        fluid="electrolyte",
        pressure_constraint=True,
    )


VARYING_CONCENTRATION_M = 2.0


def _varying_model() -> CoupledModel:
    # The density's correction alone, at a concentration where its gradient is large, with
    # PHY-07's density continuity assembled.
    electrolyte = Electrolyte.from_parameter_file(
        switches=replace(
            CorrectionSwitches.classical(), density=CorrectionChoice(model="willems2020_nacl")
        )
    )
    return CoupledModel(
        electrolyte=electrolyte,
        concentration_M=VARYING_CONCENTRATION_M,
        name="mms-density",
        fluid="electrolyte",
        pressure_constraint=True,
        density_continuity=True,
    )


def _refine(manufactured: ManufacturedSolution) -> dict[str, list[float]]:
    model = manufactured.model
    assert isinstance(model, CoupledModel)
    exact = manufactured.coefficient_functions()
    sources = manufactured.source_functions(AXISYMMETRIC)

    errors: dict[str, list[float]] = {name: [] for name in exact}
    for maxh_nm in MESH_SIZES_NM:
        mesh = CylinderGeometry(radius_nm=RADIUS_NM, length_nm=LENGTH_NM).generate(maxh_nm=maxh_nm)
        solution = model.solve(
            mesh,
            AXISYMMETRIC,
            boundaries=BOUNDARIES,
            potential_values=exact[POTENTIAL],
            concentration_values={species: exact[f"c_{species}"] for species in model.species},
            velocity_values=exact[VELOCITY],
            sources=sources,
        )
        for name, reference in exact.items():
            errors[name].append(
                weighted_l2_error(
                    solution.component(name), reference, mesh, AXISYMMETRIC, what=name
                )
            )
    return errors


@pytest.fixture(scope="module")
def refinement() -> tuple[dict[str, list[float]], tuple[float, ...]]:
    return _refine(ManufacturedSolution.polynomial(_model())), MESH_SIZES_NM


@pytest.fixture(scope="module")
def varying() -> ManufacturedSolution:
    return ManufacturedSolution.polynomial(_varying_model(), varying=frozenset({DENSITY}))


@pytest.fixture(scope="module")
def varying_refinement(
    varying: ManufacturedSolution,
) -> tuple[dict[str, list[float]], tuple[float, ...]]:
    return _refine(varying), MESH_SIZES_NM


def _on_the_domain(expression: sp.Expr) -> np.ndarray:
    radii, heights = np.meshgrid(np.linspace(0.0, RADIUS_NM, 41), np.linspace(0.0, LENGTH_NM, 81))
    evaluate = sp.lambdify((RADIAL, AXIAL), expression, "numpy")
    return np.broadcast_to(np.asarray(evaluate(radii, heights), dtype=float), radii.shape)


def test_ver18_second_order_fields_converge_at_third_order(
    refinement: tuple[dict[str, list[float]], tuple[float, ...]],
    ledger: Callable[[str, str, str, float, float], None],
) -> None:
    errors, sizes = refinement
    model = _model()
    quadratic = [POTENTIAL, VELOCITY] + [f"c_{species}" for species in model.species]
    for name in quadratic:
        rates = convergence_rates(errors[name], sizes)
        ledger("VER-18", f"{name} order", "order", min(rates), 2.8)
        ledger("VER-18", f"{name} error", "error", errors[name][-1], 1e-4)
        assert min(rates) > 2.8, f"{name}: observed rates {rates} fall short of P2"
        assert errors[name][-1] < 1e-4, f"{name}: finest-level error {errors[name][-1]:.3g}"


def test_ver18_taylor_hood_pressure_converges_at_its_own_order(
    refinement: tuple[dict[str, list[float]], tuple[float, ...]],
    ledger: Callable[[str, str, str, float, float], None],
) -> None:
    errors, sizes = refinement
    rates = convergence_rates(errors[PRESSURE], sizes)
    ledger("VER-18", "pressure order", "order", min(rates), 1.8)
    assert min(rates) > 1.8, f"pressure: observed rates {rates} fall short of P1"


def test_ver18_manufactured_coefficients_are_constant_by_construction() -> None:
    constants = constant_coefficients(_model())
    assert constants.viscosity == pytest.approx(1.0, rel=1e-12)
    assert constants.permittivity == pytest.approx(1.0, rel=1e-12)

    extended = CoupledModel(
        electrolyte=Electrolyte.from_parameter_file(),
        concentration_M=0.1,
        name="mms-extended",
        fluid="electrolyte",
    )
    with pytest.raises(InvalidValueError, match="varies with concentration"):
        constant_coefficients(extended)


def test_ver18_the_density_continuity_converges_under_a_varying_density(
    varying: ManufacturedSolution,
    varying_refinement: tuple[dict[str, list[float]], tuple[float, ...]],
    ledger: Callable[[str, str, str, float, float], None],
) -> None:
    # The source is built with the fit's clip taken as the identity: the driver must stay in
    # the fit's range on the whole domain for the two to be the same density.
    model = varying.model
    lower, upper = model.electrolyte.validity_M
    driver = _on_the_domain(sp.sympify(varying.coefficients.driver_M))
    assert lower < driver.min() and driver.max() < upper, (driver.min(), driver.max())

    # The term's part of the continuity row must be large enough that leaving it out, or
    # flipping its sign, leaves an error floor above the finest level's error.
    assert varying.velocity is not None
    radial, axial = varying.velocity
    density = varying.density()
    term = _on_the_domain(radial * sp.diff(density, RADIAL) + axial * sp.diff(density, AXIAL))
    rate = sp.diff(radial, RADIAL) + sp.cancel(radial / RADIAL) + sp.diff(axial, AXIAL)
    row = _on_the_domain(density * rate)
    assert np.max(np.abs(term)) > 1.0e-3 * np.max(np.abs(row))

    errors, sizes = varying_refinement
    quadratic = [POTENTIAL, VELOCITY] + [f"c_{species}" for species in model.species]
    for name in quadratic:
        rates = convergence_rates(errors[name], sizes)
        ledger("VER-18", f"varying {name} order", "order", min(rates), 2.8)
        ledger("VER-18", f"varying {name} error", "error", errors[name][-1], 1e-4)
        assert min(rates) > 2.8, f"{name}: observed rates {rates} fall short of P2"
        assert errors[name][-1] < 1e-4, f"{name}: finest-level error {errors[name][-1]:.3g}"
    rates = convergence_rates(errors[PRESSURE], sizes)
    ledger("VER-18", "varying pressure order", "order", min(rates), 1.8)
    assert min(rates) > 1.8, f"pressure: observed rates {rates} fall short of P1"


def test_ver18_the_density_continuity_differentiates_in_the_log_branchs_unknowns() -> None:
    # Under the log branch the chain rule's derivative is in w_i: multiplied by grad(c~_i), the
    # term is c~_i times too large and the velocity stalls at an error floor.
    model = replace(_varying_model(), log_variables=True)
    errors = _refine(ManufacturedSolution.polynomial(model, varying=frozenset({DENSITY})))
    for name in (POTENTIAL, VELOCITY):
        rates = convergence_rates(errors[name], MESH_SIZES_NM)
        assert min(rates) > 2.8, f"{name}: observed rates {rates} fall short of P2"
        assert errors[name][-1] < 1e-4, f"{name}: finest-level error {errors[name][-1]:.3g}"
    rates = convergence_rates(errors[PRESSURE], MESH_SIZES_NM)
    assert min(rates) > 1.8, f"pressure: observed rates {rates} fall short of P1"
