"""Nernst-Planck flux assembly: the PHY-05 sign discipline and the NUM-02 branches."""

import math
from pathlib import Path

import ngsolve as ngs
import pytest

from nanopnp.io.vocabulary import POTENTIAL, concentration_field_name
from nanopnp.materials.electrolyte import CorrectionChoice, CorrectionSwitches, Electrolyte
from nanopnp.materials.fields import SolidBlend, blend
from nanopnp.mesh.primitives import SlabGeometry
from nanopnp.numerics.gates import PackingFractionGate
from nanopnp.numerics.measures import Measures
from nanopnp.physics import kernel, steric
from nanopnp.physics import stabilisation as stab
from nanopnp.physics.backend import NGSOLVE_OPERATORS, geometry_of
from nanopnp.physics.coefficients import (
    SATURATED_WALL_DISTANCE_NM,
    NondimensionalCoefficients,
    mesh_unit_scales,
)
from nanopnp.physics.coupled import COUPLED_TERMS, coupled_slots
from nanopnp.physics.flow import permittivity_gradient
from nanopnp.physics.nernst_planck import (
    ConcentrationVariables,
    StericForm,
    excess_potential_gradient,
    packing_fraction,
    steric_flux,
)
from nanopnp.physics.steric import steric_form

CONCENTRATION_M = 1.0
SAMPLE = (0.5, 0.25)


@pytest.fixture(scope="module")
def mesh() -> ngs.Mesh:
    return SlabGeometry(width_nm=1.0, height_nm=1.0).generate(maxh_nm=0.25)


def _build(
    mesh: ngs.Mesh, expressions: dict[str, ngs.CoefficientFunction]
) -> tuple[ConcentrationVariables, NondimensionalCoefficients]:
    space = ngs.H1(mesh, order=2)
    fields = {}
    for name, expression in expressions.items():
        field = ngs.GridFunction(space, name=name)
        field.Set(expression)
        fields[name] = field
    variables = ConcentrationVariables.primitive(fields, NGSOLVE_OPERATORS)
    electrolyte = Electrolyte.from_parameter_file()
    coefficients = NondimensionalCoefficients(
        electrolyte=electrolyte,
        scales=mesh_unit_scales(electrolyte, CONCENTRATION_M),
        concentrations=variables.values,
        wall_distance_nm=SATURATED_WALL_DISTANCE_NM,
    )
    return variables, coefficients


FLUX_TERMS = ("Nernst\N{EN DASH}Planck", "Migration", "Steric flux")


def _species_flux(
    species: str,
    *,
    coefficients: NondimensionalCoefficients,
    variables: ConcentrationVariables,
    potential: ngs.GridFunction,
    steric: StericForm | None,
) -> ngs.CoefficientFunction:
    # J~_i, the negated sum of the contributions to the species' flux slot.
    mesh = potential.space.mesh
    side = kernel.Side(
        functions={POTENTIAL: potential}, given_variables=variables, given_coefficients=coefficients
    )
    measures = Measures(symmetry="planar")
    context = kernel.Context(
        ops=NGSOLVE_OPERATORS,
        geometry=geometry_of(mesh, measures),
        measures=measures,
        fluid=mesh.Materials(".*"),
        trial=side,
        lagged=side,
        tests={},
        inputs=kernel.Inputs(),
        steric=steric,
        stabilisation=stab.create("none"),
    )
    (slot,) = (
        slot
        for slot in coupled_slots((species,), {concentration_field_name(species)}, None, ())
        if slot.family == kernel.FLUX and slot.species == species
    )
    terms = tuple(term for term in COUPLED_TERMS if term.name in FLUX_TERMS)
    bracket = kernel.contributions(terms, slot, context)
    assert bracket is not None
    return -bracket


def _linear_state(
    mesh: ngs.Mesh,
) -> tuple[ConcentrationVariables, NondimensionalCoefficients]:
    return _build(
        mesh,
        {"Na+": 1.0 + 0.5 * ngs.x, "Cl-": 1.0 + 0.2 * ngs.y},
    )


def test_phy05_steric_volume_ratio_is_not_a_normalisation(mesh: ngs.Mesh) -> None:
    _, coefficients = _linear_state(mesh)
    for species in ("Na+", "Cl-"):
        ratio = coefficients.steric_volume_ratio(species)
        assert ratio == pytest.approx((0.5 / 0.311) ** 3, rel=1e-12)
        assert ratio == pytest.approx(4.16, abs=0.01), "PHY-05 states 4.16 for NaCl"


def test_phy05_steric_flux_retains_the_sum_over_all_species(mesh: ngs.Mesh) -> None:
    variables, coefficients = _linear_state(mesh)
    packing = coefficients.packing_coefficients
    nu = packing["Na+"]
    assert packing["Cl-"] == pytest.approx(nu, rel=1e-12), "both ions share a_i = 0.5 nm"

    beta = steric_flux(
        variables,
        packing_coefficients=packing,
        volume_ratio=coefficients.steric_volume_ratio("Na+"),
    )
    point = mesh(*SAMPLE)
    computed = beta(point)

    c_na, c_cl = 1.0 + 0.5 * SAMPLE[0], 1.0 + 0.2 * SAMPLE[1]
    occupied = nu * (c_na + c_cl)
    ratio = coefficients.steric_volume_ratio("Na+")
    expected = (
        ratio * nu * 0.5 / (1.0 - occupied),
        ratio * nu * 0.2 / (1.0 - occupied),
    )
    assert computed[0] == pytest.approx(expected[0], rel=1e-10)
    assert computed[1] == pytest.approx(expected[1], rel=1e-10)
    assert computed[1] != 0.0, "the axial component comes only from the other species"


def test_phy05_steric_flux_drives_ions_out_of_crowded_regions(mesh: ngs.Mesh) -> None:
    variables, coefficients = _build(mesh, {"Na+": 1.0 + 0.5 * ngs.x, "Cl-": 1.0 + 0.4 * ngs.x})
    potential = ngs.GridFunction(ngs.H1(mesh, order=2))
    potential.Set(ngs.CF(0.0))

    with_steric = _species_flux(
        "Na+",
        coefficients=coefficients,
        variables=variables,
        potential=potential,
        steric=steric_form("borukhov"),
    )
    without = _species_flux(
        "Na+",
        coefficients=coefficients,
        variables=variables,
        potential=potential,
        steric=None,
    )
    point = mesh(*SAMPLE)
    radial_with, radial_without = with_steric(point)[0], without(point)[0]

    assert radial_without < 0.0, "diffusion alone already runs down the gradient"
    assert radial_with < radial_without, (
        "the steric term must reinforce the outward drive; a larger (less negative) "
        "radial flux is the flipped sign of PHY-05"
    )


def test_phy06_packing_fraction_agrees_with_the_num17_gate(mesh: ngs.Mesh) -> None:
    variables, coefficients = _linear_state(mesh)
    from_flux = packing_fraction(variables.values, coefficients.packing_coefficients)

    scale = coefficients.scales.concentration_mol_m3
    gate = PackingFractionGate(
        sampler=None,  # type: ignore[arg-type]
        concentrations={name: value * scale for name, value in variables.values.items()},
    )
    point = mesh(*SAMPLE)
    assert from_flux(point) == pytest.approx(gate.packing_fraction(point), rel=1e-12)


def test_phy04_flux_vanishes_on_a_uniform_state(mesh: ngs.Mesh) -> None:
    variables, coefficients = _build(mesh, {"Na+": ngs.CF(1.0), "Cl-": ngs.CF(1.0)})
    potential = ngs.GridFunction(ngs.H1(mesh, order=2))
    potential.Set(ngs.CF(0.7))
    flux = _species_flux(
        "Na+",
        coefficients=coefficients,
        variables=variables,
        potential=potential,
        steric=steric_form("borukhov"),
    )
    point = mesh(*SAMPLE)
    assert flux(point)[0] == pytest.approx(0.0, abs=1e-12)
    assert flux(point)[1] == pytest.approx(0.0, abs=1e-12)


def test_num02_log_branch_uses_the_chain_rule() -> None:
    mesh = SlabGeometry(width_nm=1.0, height_nm=1.0).generate(maxh_nm=0.25)
    space = ngs.H1(mesh, order=2)
    field = ngs.GridFunction(space, name="w")
    field.Set(0.3 * ngs.x - 0.7 * ngs.y)
    variables = ConcentrationVariables.logarithmic_branch({"Na+": field}, NGSOLVE_OPERATORS)

    step = 1e-5
    radial, axial = SAMPLE
    value = variables.values["Na+"]
    difference = (
        (value(mesh(radial + step, axial)) - value(mesh(radial - step, axial))) / (2 * step),
        (value(mesh(radial, axial + step)) - value(mesh(radial, axial - step))) / (2 * step),
    )
    computed = variables.gradients["Na+"](mesh(*SAMPLE))
    assert computed[0] == pytest.approx(difference[0], rel=1e-6)
    assert computed[1] == pytest.approx(difference[1], rel=1e-6)


def test_num02_branches_agree_where_both_are_exact() -> None:
    mesh = SlabGeometry(width_nm=1.0, height_nm=1.0).generate(maxh_nm=0.25)
    space = ngs.H1(mesh, order=2)
    potential = ngs.GridFunction(space)
    potential.Set(0.3 * ngs.x - 0.1 * ngs.y)

    primitive, coefficients = _build(mesh, {"Na+": ngs.CF(1.3), "Cl-": ngs.CF(1.3)})
    logs = {}
    for name in ("Na+", "Cl-"):
        field = ngs.GridFunction(space, name=f"w_{name}")
        field.Set(ngs.CF(math.log(1.3)))
        logs[name] = field
    logarithmic = ConcentrationVariables.logarithmic_branch(logs, NGSOLVE_OPERATORS)
    log_coefficients = NondimensionalCoefficients(
        electrolyte=coefficients.electrolyte,
        scales=coefficients.scales,
        concentrations=logarithmic.values,
        wall_distance_nm=SATURATED_WALL_DISTANCE_NM,
    )

    point = mesh(*SAMPLE)
    for species in ("Na+", "Cl-"):
        expected = _species_flux(
            species,
            coefficients=coefficients,
            variables=primitive,
            potential=potential,
            steric=steric_form("borukhov"),
        )(point)
        computed = _species_flux(
            species,
            coefficients=log_coefficients,
            variables=logarithmic,
            potential=potential,
            steric=steric_form("borukhov"),
        )(point)
        assert computed[0] == pytest.approx(expected[0], rel=1e-10)
        assert computed[1] == pytest.approx(expected[1], rel=1e-10)


def test_num02_log_branch_is_positive_by_construction(mesh: ngs.Mesh) -> None:
    space = ngs.H1(mesh, order=2)
    field = ngs.GridFunction(space)
    field.Set(-8.0 + 4.0 * ngs.x)
    variables = ConcentrationVariables.logarithmic_branch({"Na+": field}, NGSOLVE_OPERATORS)
    value = variables.values["Na+"](mesh(*SAMPLE))
    assert value > 0.0
    assert value == pytest.approx(math.exp(-8.0 + 4.0 * SAMPLE[0]), rel=1e-6)


@pytest.mark.parametrize("model", ["none", "willems2020_nacl"])
def test_phy23_the_permittivity_sensitivity_is_zero_when_the_correction_is_off(
    mesh: ngs.Mesh, model: str
) -> None:
    variables, _ = _linear_state(mesh)
    choice = CorrectionChoice(model=model, concentration=False)
    electrolyte = Electrolyte.from_parameter_file(switches=CorrectionSwitches(permittivity=choice))
    coefficients = NondimensionalCoefficients(
        electrolyte=electrolyte,
        scales=mesh_unit_scales(electrolyte, CONCENTRATION_M),
        concentrations=variables.values,
        wall_distance_nm=SATURATED_WALL_DISTANCE_NM,
    )
    point = mesh(*SAMPLE)
    for ion in electrolyte.species:
        assert coefficients.permittivity_sensitivity(ion.name)(point) == 0.0
    potential = ngs.GridFunction(ngs.H1(mesh, order=2))
    potential.Set(ngs.x * ngs.x + ngs.y)
    gradient = excess_potential_gradient(
        "Na+",
        ops=NGSOLVE_OPERATORS,
        coefficients=coefficients,
        variables=variables,
        potential=potential,
    )
    assert tuple(gradient(point)) == (0.0, 0.0)


@pytest.mark.parametrize("wall", [False, True], ids=["no wall fit", "permittivity wall fit"])
def test_phy23_the_dielectric_terms_differentiate_the_blend_not_the_fluid_alone(
    mesh: ngs.Mesh, permittivity_wall_fit: Path, wall: bool
) -> None:
    variables, coefficients = _linear_state(mesh)
    if wall:
        # Both terms differentiate eps~_r in d too: a wall fit's d(eps~_r)/dd grad(d) left out
        # moves neither the force nor the decrement off a plausible value.
        distance = ngs.GridFunction(ngs.H1(mesh, order=2))
        distance.Set(0.1 + 0.4 * ngs.x + 0.3 * ngs.y * ngs.y)
        electrolyte = Electrolyte.from_parameter_file(str(permittivity_wall_fit))
        coefficients = NondimensionalCoefficients(
            electrolyte=electrolyte,
            scales=coefficients.scales,
            concentrations=variables.values,
            wall_distance_nm=distance,
        )
    chi = 0.2 + 0.3 * ngs.x + 0.1 * ngs.y
    solid = SolidBlend(
        chi=chi,
        gradient=ngs.CF((0.3, 0.1)),
        solid_permittivity=ngs.CF(0.256),
        solid_gradient=ngs.CF((0.0, 0.0)),
    )
    potential = ngs.GridFunction(ngs.H1(mesh, order=2))
    potential.Set(ngs.x * ngs.x + ngs.y)
    fluid = coefficients.relative_permittivity()
    blended = blend(chi, solid.solid_permittivity, fluid)
    # mu~_ex,i = -|grad phi~|^2 (d eps~_r / d c~_i) / (2 S); the blend's d eps~_r / d c~_i.
    field = ngs.grad(potential)
    excess = (
        -(field * field)
        * (1.0 - chi)
        * coefficients.permittivity_sensitivity("Na+")
        / (2.0 * coefficients.screening)
    )
    force = permittivity_gradient(NGSOLVE_OPERATORS, coefficients, variables, solid=solid)
    decrement = excess_potential_gradient(
        "Na+",
        ops=NGSOLVE_OPERATORS,
        coefficients=coefficients,
        variables=variables,
        potential=potential,
        solid=solid,
    )
    step = 1e-5
    for r, z in ((0.5, 0.25), (0.3, 0.7), (0.8, 0.45)):

        def slope(cf: ngs.CoefficientFunction, r: float = r, z: float = z) -> tuple[float, float]:
            return (
                (cf(mesh(r + step, z)) - cf(mesh(r - step, z))) / (2.0 * step),
                (cf(mesh(r, z + step)) - cf(mesh(r, z - step))) / (2.0 * step),
            )

        assert force(mesh(r, z)) == pytest.approx(slope(blended), rel=1e-6)
        assert decrement(mesh(r, z)) == pytest.approx(slope(excess), rel=1e-5)


def test_phy05_a_registered_steric_form_is_added_once_to_the_bracket(
    mesh: ngs.Mesh, monkeypatch: pytest.MonkeyPatch
) -> None:
    variables, coefficients = _build(mesh, {"Na+": 1.0 + 0.5 * ngs.x, "Cl-": 1.0 + 0.4 * ngs.x})
    potential = ngs.GridFunction(ngs.H1(mesh, order=2))
    potential.Set(ngs.CF(0.0))
    point = mesh(*SAMPLE)
    borukhov = steric_form("borukhov")
    direct = steric_flux(
        variables,
        packing_coefficients=coefficients.packing_coefficients,
        volume_ratio=coefficients.steric_volume_ratio("Na+"),
    )
    assert borukhov(variables, coefficients, "Na+")(point) == pytest.approx(direct(point), rel=0)

    def doubled(
        variables: ConcentrationVariables, coefficients: NondimensionalCoefficients, species: str
    ) -> ngs.CoefficientFunction:
        return 2.0 * borukhov(variables, coefficients, species)

    with steric.STERIC_MODELS.scoped():
        steric.STERIC_MODELS.register("doubled", doubled)

        def flux(form: steric.StericForm | None) -> tuple[float, ...]:
            expression = _species_flux(
                "Na+",
                coefficients=coefficients,
                variables=variables,
                potential=potential,
                steric=form,
            )
            return tuple(expression(point))

        plain, single, double = flux(None), flux(borukhov), flux(steric_form("doubled"))
        for added_twice, added_once in zip(
            (d - s for d, s in zip(double, single, strict=True)),
            (s - p for s, p in zip(single, plain, strict=True)),
            strict=True,
        ):
            assert added_twice == pytest.approx(added_once, rel=1e-12)
