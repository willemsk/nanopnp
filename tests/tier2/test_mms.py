"""VER-18: the method of manufactured solutions on the full coupled system."""

from collections.abc import Callable
from dataclasses import replace

import numpy as np
import pytest
import sympy as sp

from nanopnp.core.errors import ComputedValueError, InvalidValueError
from nanopnp.io.vocabulary import (
    POTENTIAL,
    PRESSURE,
    VELOCITY,
)
from nanopnp.materials.electrolyte import CorrectionChoice, CorrectionSwitches, Electrolyte
from nanopnp.materials.forms import NUMPY_OPS
from nanopnp.mesh.primitives import CoupledBoundaries, CylinderGeometry
from nanopnp.numerics.measures import Measures
from nanopnp.physics.coefficients import SATURATED_WALL_DISTANCE_NM, NondimensionalCoefficients
from nanopnp.physics.coupled_model import CoupledModel
from nanopnp.validation.mms import (
    AXIAL,
    DENSITY,
    PERMITTIVITY,
    RADIAL,
    VISCOSITY,
    ManufacturedSolution,
    assert_in_the_fits_range,
    coefficient_names,
    constant_coefficients,
    convergence_rates,
    diffusivity_name,
    mobility_name,
    to_coefficient_function,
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


DIELECTRIC_CONCENTRATION_M = 2.0
DIELECTRIC_AMPLITUDE = 0.6


def _dielectric_model() -> CoupledModel:
    # The permittivity's fit alone, with the dielectric decrement and force in force.
    electrolyte = Electrolyte.from_parameter_file(
        switches=replace(
            CorrectionSwitches.classical(),
            permittivity=CorrectionChoice(model="willems2020_nacl"),
            steric="borukhov",
        )
    )
    return CoupledModel(
        electrolyte=electrolyte,
        concentration_M=DIELECTRIC_CONCENTRATION_M,
        name="mms-dielectric",
        fluid="electrolyte",
        pressure_constraint=True,
        dielectric_gradient_forces=True,
    )


CORRECTED_CONCENTRATION_M = 1.0


def _corrected_model() -> CoupledModel:
    # The five fits of the shipped file, with steric and the dielectric terms off.
    electrolyte = Electrolyte.from_parameter_file(
        switches=replace(CorrectionSwitches.for_model("willems2020_nacl"), steric="none")
    )
    return CoupledModel(
        electrolyte=electrolyte,
        concentration_M=CORRECTED_CONCENTRATION_M,
        name="mms-corrections",
        fluid="electrolyte",
        pressure_constraint=True,
    )


def _refine(manufactured: ManufacturedSolution) -> dict[str, list[float]]:
    model = manufactured.model
    assert isinstance(model, CoupledModel)
    exact = manufactured.coefficient_functions()
    sources = manufactured.source_functions(AXISYMMETRIC)
    wall = manufactured.wall_distance_nm
    wall_distance_nm = wall if isinstance(wall, float) else to_coefficient_function(wall)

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
            wall_distance_nm=wall_distance_nm,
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
    return ManufacturedSolution.polynomial(
        _varying_model(), varying=frozenset({DENSITY}), radius_nm=RADIUS_NM, length_nm=LENGTH_NM
    )


@pytest.fixture(scope="module")
def varying_refinement(
    varying: ManufacturedSolution,
) -> tuple[dict[str, list[float]], tuple[float, ...]]:
    return _refine(varying), MESH_SIZES_NM


@pytest.fixture(scope="module")
def dielectric() -> ManufacturedSolution:
    return ManufacturedSolution.polynomial(
        _dielectric_model(),
        varying=frozenset({PERMITTIVITY}),
        potential_amplitude=DIELECTRIC_AMPLITUDE,
        radius_nm=RADIUS_NM,
        length_nm=LENGTH_NM,
    )


@pytest.fixture(scope="module")
def dielectric_refinement(
    dielectric: ManufacturedSolution,
) -> tuple[dict[str, list[float]], tuple[float, ...]]:
    return _refine(dielectric), MESH_SIZES_NM


@pytest.fixture(scope="module")
def corrected() -> ManufacturedSolution:
    return _corrected(_corrected_model())


def _corrected(model: CoupledModel) -> ManufacturedSolution:
    return ManufacturedSolution.polynomial(
        model,
        varying=coefficient_names(model.species),
        wall_distance_nm=RADIUS_NM - RADIAL,
        radius_nm=RADIUS_NM,
        length_nm=LENGTH_NM,
    )


@pytest.fixture(scope="module")
def corrected_refinement(
    corrected: ManufacturedSolution,
) -> tuple[dict[str, list[float]], tuple[float, ...]]:
    return _refine(corrected), MESH_SIZES_NM


def _on_the_domain(expression: sp.Expr, *, from_radius_nm: float = 0.0) -> np.ndarray:
    radii, heights = np.meshgrid(
        np.linspace(from_radius_nm, RADIUS_NM, 41), np.linspace(0.0, LENGTH_NM, 81)
    )
    evaluate = sp.lambdify((RADIAL, AXIAL), expression, "numpy")
    return np.broadcast_to(np.asarray(evaluate(radii, heights), dtype=float), radii.shape)


def _largest(components: tuple[sp.Expr, sp.Expr], from_radius_nm: float) -> float:
    squared = sum(_on_the_domain(item, from_radius_nm=from_radius_nm) ** 2 for item in components)
    return float(np.sqrt(np.max(squared)))


def _planar_divergence(vector: tuple[sp.Expr, sp.Expr]) -> sp.Expr:
    return sp.diff(vector[0], RADIAL) + sp.diff(vector[1], AXIAL)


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
    model = varying.model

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
    errors = _refine(
        ManufacturedSolution.polynomial(
            model, varying=frozenset({DENSITY}), radius_nm=RADIUS_NM, length_nm=LENGTH_NM
        )
    )
    for name in (POTENTIAL, VELOCITY):
        rates = convergence_rates(errors[name], MESH_SIZES_NM)
        assert min(rates) > 2.8, f"{name}: observed rates {rates} fall short of P2"
        assert errors[name][-1] < 1e-4, f"{name}: finest-level error {errors[name][-1]:.3g}"
    rates = convergence_rates(errors[PRESSURE], MESH_SIZES_NM)
    assert min(rates) > 1.8, f"pressure: observed rates {rates} fall short of P1"


@pytest.mark.ci
def test_ver98_dielectric_decrement_and_force_converge_under_a_varying_permittivity(
    dielectric: ManufacturedSolution,
    dielectric_refinement: tuple[dict[str, list[float]], tuple[float, ...]],
    ledger: Callable[[str, str, str, float, float], None],
) -> None:

    # Each term's part of its row must be large enough that leaving it out, or flipping its
    # sign, leaves an error floor above the finest level's error. Off the axis, planar: the
    # 1/r parts of the divergences are left out of both sides alike.
    radius = 0.05
    assert dielectric.velocity is not None
    potential = dielectric.potential
    gradient = (sp.diff(potential, RADIAL), sp.diff(potential, AXIAL))
    squared_field = gradient[0] ** 2 + gradient[1] ** 2
    permittivity = dielectric.permittivity()
    force = tuple(-squared_field * sp.diff(permittivity, x) / 2 for x in (RADIAL, AXIAL))
    screening = dielectric.constants.screening
    charge = dielectric.ionic_charge_density()
    ionic = tuple(-screening * charge * component for component in gradient)
    assert _largest(force, radius) > 1.0e-3 * _largest(ionic, radius)
    for species in dielectric.model.species:
        concentration = dielectric.concentrations[species]
        excess = dielectric.excess_potential(species)
        decrement = _planar_divergence(
            tuple(
                dielectric.diffusivity(species) * concentration * sp.diff(excess, x)
                for x in (RADIAL, AXIAL)
            )
        )
        valence = dielectric.constants.valence[species]
        migration = _planar_divergence(
            tuple(
                valence * dielectric.mobility(species) * concentration * component
                for component in gradient
            )
        )
        largest = np.max(np.abs(_on_the_domain(decrement, from_radius_nm=radius)))
        assert largest > 1.0e-3 * np.max(np.abs(_on_the_domain(migration, from_radius_nm=radius)))

    errors, sizes = dielectric_refinement
    # The decrement's drift takes the potential's second derivatives, which P2 holds to first
    # order, so the concentrations converge at second order.
    floors = {POTENTIAL: 2.8, VELOCITY: 2.8} | {
        f"c_{species}": 1.8 for species in dielectric.model.species
    }
    for name, floor in floors.items():
        rates = convergence_rates(errors[name], sizes)
        ledger("VER-98", f"{name} order", "order", min(rates), floor)
        ledger("VER-98", f"{name} error", "error", errors[name][-1], 1e-4)
        assert min(rates) > floor, f"{name}: observed rates {rates} fall short of {floor}"
        assert errors[name][-1] < 1e-4, f"{name}: finest-level error {errors[name][-1]:.3g}"
    rates = convergence_rates(errors[PRESSURE], sizes)
    ledger("VER-98", "pressure order", "order", min(rates), 1.8)
    assert min(rates) > 1.8, f"pressure: observed rates {rates} fall short of P1"


def test_ver99_the_corrections_converge_under_their_fits_and_the_wall_distance(
    corrected: ManufacturedSolution,
    corrected_refinement: tuple[dict[str, list[float]], tuple[float, ...]],
    ledger: Callable[[str, str, str, float, float], None],
) -> None:
    # Each fit's concentration part must vary enough on the domain that leaving it out leaves
    # an error floor above the finest level's error; the wall part is held saturated.
    model = corrected.model
    numeric = NondimensionalCoefficients(
        electrolyte=model.electrolyte,
        scales=model.scales,
        concentrations={
            name: _on_the_domain(value) for name, value in corrected.concentrations.items()
        },
        wall_distance_nm=SATURATED_WALL_DISTANCE_NM,
        ops=NUMPY_OPS,
    )
    fits = {
        VISCOSITY: numeric.viscosity(),
        DENSITY: numeric.mass_density(),
        PERMITTIVITY: numeric.relative_permittivity(),
    }
    for species in model.species:
        fits[diffusivity_name(species)] = numeric.diffusivity(species)
        fits[mobility_name(species)] = numeric.mobility(species)
    for name, fit in fits.items():
        values = np.abs(np.asarray(fit, dtype=float))
        assert np.ptp(values) > 1.0e-3 * values.max(), name

    errors, sizes = corrected_refinement
    floors = {POTENTIAL: 2.8, VELOCITY: 2.8} | {f"c_{species}": 2.8 for species in model.species}
    for name, floor in floors.items():
        rates = convergence_rates(errors[name], sizes)
        ledger("VER-99", f"{name} order", "order", min(rates), floor)
        ledger("VER-99", f"{name} error", "error", errors[name][-1], 1e-4)
        assert min(rates) > floor, f"{name}: observed rates {rates} fall short of {floor}"
        assert errors[name][-1] < 1e-4, f"{name}: finest-level error {errors[name][-1]:.3g}"
    rates = convergence_rates(errors[PRESSURE], sizes)
    ledger("VER-99", "pressure order", "order", min(rates), 1.8)
    assert min(rates) > 1.8, f"pressure: observed rates {rates} fall short of P1"


def test_ver99_the_sources_refuse_a_driver_above_the_fits_range() -> None:
    # The sources take each fit's clip as the identity: above the range they would differ from
    # the model's, and the solve would converge to the wrong source.
    manufactured = _corrected(replace(_corrected_model(), concentration_M=6.0))
    with pytest.raises(ComputedValueError, match="outside the fits' range"):
        manufactured.sources(AXISYMMETRIC)


def test_ver99_the_range_check_refuses_a_branch_condition_negative_on_the_domain() -> None:
    # The sources take each fit's positive branch: a condition below zero on the domain would
    # put them on the wrong one.
    with pytest.raises(ComputedValueError, match="r - 1 > 0"):
        assert_in_the_fits_range(sp.Float(1.0), (RADIAL - 1,), (0.0, 5.3), RADIUS_NM, LENGTH_NM)
