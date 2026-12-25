"""Spike 5c's models, by subclass alone: further species, the clean consistent build, the buffer."""

from __future__ import annotations

import math
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING

from nanopnp.core.constants import thermal_voltage
from nanopnp.io.vocabulary import (
    POTENTIAL,
    PRESSURE,
    VELOCITY,
    concentration_field_name,
)
from nanopnp.materials import models
from nanopnp.materials.electrolyte import (
    CONCENTRATION_FLOOR_M,
    MOLAR_PER_SI,
    Electrolyte,
    IonSpecies,
)
from nanopnp.materials.forms import NUMPY_OPS
from nanopnp.mesh.primitives import DEFAULT_BOUNDARIES, CoupledBoundaries
from nanopnp.numerics.gates import FieldSampler, Gate, GateViolationError, PositivityGate
from nanopnp.physics import kernel
from nanopnp.physics.coefficients import NondimensionalCoefficients
from nanopnp.physics.coupled import COUPLED_TERMS, DIELECTRIC_FORCE, coupled_slots
from nanopnp.physics.coupled_model import CoupledModel
from nanopnp.physics.interface import Field
from nanopnp.physics.kernel import Context, KernelTerm, Side, Slot, compose
from nanopnp.physics.nernst_planck import ConcentrationVariables, state_gradient
from nanopnp.physics.spaces import set_boundary_values

if TYPE_CHECKING:
    from nanopnp.core.typing import (
        Expression,
        FESpace,
        GridFunction,
        IntegralTerm,
        Mesh,
        Option,
    )
    from nanopnp.materials.forms import MathOps, Numeric
    from nanopnp.numerics.measures import Measures

STERIC = "Steric flux"
"""The name of v1's steric term, which a tracer has no part of."""

LN10 = math.log(10.0)

CATION_FITS, ANION_FITS = "Na+", "Cl-"
"""The main salt's ions, whose fits and steric size an ion of a mixture takes."""


# --------------------------------------------------------------------------------------------
# Part I: further species in v1's own rows
# --------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class Tracer:
    """A dilute species: its relation is exact, and it has no size and no part in the driver."""

    name: str
    valence: int
    diffusivity_0: float


@dataclass(frozen=True)
class MixtureIon:
    """An ion under its own name that takes the fits and the size of one of the main salt's."""

    name: str
    like: str


@dataclass(frozen=True)
class ExtendedElectrolyte(Electrolyte):
    """v1's electrolyte with further species, tracers or ions of a mixture.

    Parameters
    ----------
    tracers
        The names, among ``species``, that enter neither the packing nor the driver.
    """

    tracers: frozenset[str] = frozenset()

    def _reject_switches_that_disagree_with_the_corrections(self) -> None:
        # A tracer takes no concentration fit, which v1's check of the switches would refuse.
        fitted = tuple(ion for ion in self.species if ion.name not in self.tracers)
        Electrolyte(
            **{
                name: getattr(self, name)
                for name in Electrolyte.__dataclass_fields__
                if name != "species"
            },
            species=fitted,
        )

    def average_concentration(
        self, concentrations: Sequence[Numeric], ops: MathOps = NUMPY_OPS
    ) -> Numeric:
        """Return the driver: half the sum of the ions' clamped concentrations, tracers left out.

        For the one salt it is v1's mean (the brief, *An ion of a mixture*).
        """
        lower, upper = CONCENTRATION_FLOOR_M, self.validity_M[1]
        clamped = [
            ops.clip(value * MOLAR_PER_SI, lower, upper)
            for ion, value in zip(self.species, concentrations, strict=True)
            if ion.name not in self.tracers
        ]
        return sum(clamped[1:], start=clamped[0]) / 2


def extend(electrolyte: Electrolyte, further: Sequence[Tracer | MixtureIon]) -> ExtendedElectrolyte:
    """Return ``electrolyte`` with ``further`` species after its own, in order."""
    species = list(electrolyte.species)
    corrections = dict(electrolyte.corrections)
    tracers = []
    for each in further:
        if isinstance(each, MixtureIon):
            like = electrolyte.ion(each.like)
            species.append(replace(like, name=each.name))
            for kind in ("diffusivity", "mobility"):
                corrections[f"{kind}:{each.name}"] = electrolyte.corrections[f"{kind}:{each.like}"]
            continue
        tracers.append(each.name)
        species.append(
            IonSpecies(
                name=each.name,
                valence=each.valence,
                diffusivity_0=each.diffusivity_0,
                steric_diameter=0.0,
                temperature_K=electrolyte.temperature_K,
            )
        )
        for kind in ("diffusivity", "mobility"):
            corrections[f"{kind}:{each.name}"] = ion_wall_function(electrolyte, kind)
    return ExtendedElectrolyte(
        **{
            name: getattr(electrolyte, name)
            for name in Electrolyte.__dataclass_fields__
            if name not in ("species", "corrections")
        },
        species=tuple(species),
        corrections=corrections,
        tracers=frozenset(tracers),
    )


def ion_wall_function(
    electrolyte: Electrolyte, kind: models.PropertyKind = "diffusivity"
) -> models.CorrectionModel:
    """Return the parameter file's ion wall function alone, which every ion there shares."""
    return models.create(
        electrolyte.parameter_file, kind, electrolyte.species[0].name, concentration=False
    )


def _sized_steric_drift(context: Context, side: Side, species: str) -> Expression | None:
    electrolyte = side.coefficients.electrolyte
    tracers = getattr(electrolyte, "tracers", frozenset())
    if context.steric is None or species in tracers:
        return None
    given = side.variables
    sized = [name for name in given.values if name not in tracers]
    variables = ConcentrationVariables(
        values={name: given.values[name] for name in sized},
        gradients={name: given.gradients[name] for name in sized},
        variables={name: given.variables[name] for name in sized},
        logarithmic=given.logarithmic,
    )
    coefficients = side.coefficients
    return coefficients.diffusivity(species) * context.steric(variables, coefficients, species)


def _with(terms: Sequence[KernelTerm], name: str, **changes: Option) -> tuple[KernelTerm, ...]:
    return tuple(replace(term, **changes) if term.name == name else term for term in terms)


SIZED_TERMS = _with(COUPLED_TERMS, STERIC, drift=_sized_steric_drift)
"""``epnp-ns``'s terms, the steric flux summed over the species that have a size, and on them."""


def further_species(v1: CoupledModel, further: Sequence[Tracer | MixtureIon]) -> CoupledModel:
    """Return ``v1`` solving ``further`` species too, each in v1's own Nernst-Planck row."""
    return replace(v1, electrolyte=extend(v1.electrolyte, further), terms=SIZED_TERMS)


# --------------------------------------------------------------------------------------------
# Part III: the consistent model, built clean
# --------------------------------------------------------------------------------------------


class OnMobility(NondimensionalCoefficients):
    """v1's coefficients with each ``D_i`` set to ``m_i = mu_i R T``, the relation exact."""

    def diffusivity(self, species: str) -> Expression:
        """Return ``D~_i = mu~_i``: in the solve's units both are ``mu_i V_T / D_0``."""
        return self.mobility(species)


def _composition_force(context: Context, side: Side) -> Expression:
    # sum_i mu_i^diel grad(c_i): the fluid's permittivity by the chain rule over the ions alone,
    # so that neither the blend's gradients nor a wall distance's enters, times 1 - chi.
    ops, coefficients = context.ops, side.coefficients
    gradient = state_gradient(
        ops,
        coefficients.relative_permittivity(),
        coefficients,
        side.variables,
        reads_wall=False,
    )
    field = ops.grad(side.functions[POTENTIAL])
    force = -0.5 * ops.dot(field, field) * gradient
    solid = context.inputs.solid
    return force if solid is None else (1.0 - solid.chi) * force


CLEAN_TERMS = _with(COUPLED_TERMS, DIELECTRIC_FORCE, force=_composition_force)


@dataclass(frozen=True)
class CleanConsistentModel(CoupledModel):
    """C+: each flux assembled once with ``m_i``, and the force once from the composition."""

    terms: tuple[KernelTerm, ...] = CLEAN_TERMS

    def coefficients(
        self, variables: ConcentrationVariables, wall_distance_nm: Expression
    ) -> NondimensionalCoefficients:
        """Return the coefficients with the relation exact on the mobility."""
        return OnMobility(
            electrolyte=self.electrolyte,
            scales=self.scales,
            concentrations=variables.values,
            wall_distance_nm=wall_distance_nm,
        )


# --------------------------------------------------------------------------------------------
# Part II: the buffer
# --------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class Buffer:
    """One monoprotic buffer and water, as ``data/buffers.yaml`` gives them.

    Parameters
    ----------
    acid, base
        HB and B; ``acid.valence`` is ``base.valence + 1``.
    K_a_M, K_w_M2
        The equilibrium constants on a standard state of 1 M.
    dissociation_per_s
        The buffer's published dissociation rate constant. Its recombination follows from ``K_a``.
    recombination_per_M_s
        Water's published recombination rate constant. Its dissociation follows from ``K_w``.
    """

    name: str
    acid: Tracer
    base: Tracer
    hydrogen: Tracer
    hydroxide: Tracer
    K_a_M: float
    K_w_M2: float
    dissociation_per_s: float
    recombination_per_M_s: float

    @property
    def species(self) -> tuple[Tracer, ...]:
        """Return H+, OH-, HB and B, in the order every mapping here takes."""
        return (self.hydrogen, self.hydroxide, self.acid, self.base)

    def equilibrium_M(self, total_M: float, pH: float) -> dict[str, float]:
        """Return each trace species' concentration at a total buffer and a pH, in M."""
        hydrogen = 10.0**-pH
        acid = hydrogen / (hydrogen + self.K_a_M)
        return {
            self.hydrogen.name: hydrogen,
            self.hydroxide.name: self.K_w_M2 / hydrogen,
            self.acid.name: total_M * acid,
            self.base.name: total_M * (1.0 - acid),
        }

    def charge_M(self, total_M: float, pH: float) -> float:
        """Return ``sum_s z_s c_s`` of the trace species at equilibrium, in M."""
        found = self.equilibrium_M(total_M, pH)
        return math.fsum(each.valence * found[each.name] for each in self.species)


@dataclass(frozen=True)
class Reservoirs:
    """Both reservoirs' composition: the main salt, the buffer's total and the pH."""

    salt_M: float
    total_M: float
    pH: float

    def main_M(self, buffer: Buffer) -> dict[str, float]:
        """Return Na+ and Cl-, the one of them raised that keeps the reservoir neutral, in M."""
        charge = buffer.charge_M(self.total_M, self.pH)
        return {
            CATION_FITS: self.salt_M + max(-charge, 0.0),
            ANION_FITS: self.salt_M + max(charge, 0.0),
        }


@dataclass(frozen=True)
class TraceVariables(ConcentrationVariables):
    """The main ions' variables beside each trace species' concentration and its gradient."""

    trace: Mapping[str, Expression] = field(default_factory=dict)
    trace_gradients: Mapping[str, Expression] = field(default_factory=dict)


class TraceCoefficients(NondimensionalCoefficients):
    """v1's coefficients with the trace species in the mobile charge, and in nothing else."""

    trace_charge: Expression = 0.0

    def ionic_charge_density(self) -> Expression:
        """Return ``sum_i z_i c~_i`` over the main ions and the trace species."""
        return super().ionic_charge_density() + self.trace_charge


@dataclass
class NonNegativeGate:
    """The brief's gate on the total buffer: not below ``-floor``, so that zero is allowed."""

    sampler: FieldSampler
    value: Expression
    floor: float
    name: str = "total buffer"

    def check(self) -> None:
        """Raise where the total buffer is below its floor."""
        value, location = self.sampler.minimum(self.value)
        if not value >= -self.floor:
            raise GateViolationError(
                self.name, "T over the salt", value, location, self.sampler.coordinates
            )


@dataclass(frozen=True)
class RegulatedWall:
    """A wall whose charge ``sigma_0 / (1 + 10^(pK_s - pH))`` reads the solved pH."""

    sigma_0_C_m2: float
    pK_s: float

    def density_C_m2(self, pH: Expression) -> Expression:
        """Return the wall's charge density at a pH."""
        import ngsolve as ngs

        return self.sigma_0_C_m2 / (1.0 + ngs.exp(LN10 * (self.pK_s - pH)))


@dataclass(frozen=True)
class TraceModel(CoupledModel):
    """v1 with further scalar fields that carry a buffer's trace species, as tracers.

    The main ions keep v1's rows and driver. The trace species enter Poisson's charge and the
    body force through the mobile charge, and their own rows are this module's slots.
    """

    buffer: Buffer | None = None
    reservoirs: Reservoirs | None = None
    regulated: RegulatedWall | None = None

    # -- what a subclass states -----------------------------------------------------------------

    @property
    def extra_fields(self) -> tuple[str, ...]:
        """Return the further fields, between the ions' and the velocity."""
        raise NotImplementedError

    def reservoir_values(self) -> dict[str, float]:
        """Return each further field's essential value on both reservoirs."""
        raise NotImplementedError

    def trace_state(
        self, functions: Mapping[str, Expression]
    ) -> tuple[dict[str, Expression], dict[str, Expression]]:
        """Return each trace species' ``c~_s``, over the model's concentration, and its gradient."""
        raise NotImplementedError

    def pH(self, functions: Mapping[str, Expression]) -> Expression:
        """Return the local pH."""
        raise NotImplementedError

    def extra_slots(self) -> tuple[Slot, ...]:
        """Return the further rows' slots."""
        raise NotImplementedError

    def extra_terms(self) -> tuple[KernelTerm, ...]:
        """Return the terms that add to the further rows' slots."""
        raise NotImplementedError

    def extra_gates(self, sampler: FieldSampler, functions: Mapping[str, Expression]) -> list[Gate]:
        """Return the further fields' state gates."""
        raise NotImplementedError

    # -- v1's interface -------------------------------------------------------------------------

    def given(self) -> tuple[Buffer, Reservoirs]:
        """Return the buffer and the reservoirs, which every instance needs."""
        if self.buffer is None or self.reservoirs is None:
            raise ValueError("Build a trace model with its buffer and its reservoirs.")
        return self.buffer, self.reservoirs

    @property
    def fields(self) -> tuple[Field, ...]:
        """The solved fields: v1's, with the further ones before the velocity."""
        declared = list(super().fields)
        at = 1 + len(self.species)
        further = [Field(name, "h1", self.order, self.fluid) for name in self.extra_fields]
        return tuple(declared[:at] + further + declared[at:])

    def space(self, mesh: Mesh, boundaries: CoupledBoundaries = DEFAULT_BOUNDARIES) -> FESpace:
        """Return the product space, each further field held on both reservoirs."""
        import ngsolve as ngs

        components = list(super().space(mesh, boundaries).components)
        at = 1 + len(self.species)
        held = boundaries.concentration_boundary(self.species[0])
        further = [
            ngs.H1(mesh, order=self.order, dirichlet=held, definedon=mesh.Materials(self.fluid))
            for _ in self.extra_fields
        ]
        product = components[0]
        for component in [*components[1:at], *further, *components[at:]]:
            product = product * component
        return product

    def concentration_variables(self, functions: Mapping[str, Expression]) -> TraceVariables:
        """Return the main ions' variables with the trace species' beside them."""
        base = super().concentration_variables(functions)
        values, gradients = self.trace_state(functions)
        return TraceVariables(
            values=base.values,
            gradients=base.gradients,
            variables=base.variables,
            logarithmic=base.logarithmic,
            trace=values,
            trace_gradients=gradients,
        )

    def coefficients(
        self, variables: ConcentrationVariables, wall_distance_nm: Expression
    ) -> TraceCoefficients:
        """Return v1's coefficients, the trace species added to the mobile charge."""
        buffer, _ = self.given()
        assert isinstance(variables, TraceVariables)
        found = TraceCoefficients(
            electrolyte=self.electrolyte,
            scales=self.scales,
            concentrations=variables.values,
            wall_distance_nm=wall_distance_nm,
        )
        charge: Expression = 0.0
        for each in buffer.species:
            if each.valence != 0:
                charge = charge + float(each.valence) * variables.trace[each.name]
        object.__setattr__(found, "trace_charge", charge)
        return found

    def context(self, mesh: Mesh, measures: Measures, **kwargs: Option) -> Context:
        """Return v1's context, with a regulated wall's charge read from the trial side."""
        found = super().context(mesh, measures, **kwargs)
        if self.regulated is None:
            return found
        density = self.regulated.density_C_m2(self.pH(found.trial.functions))
        charge = density / self.scales.surface_charge_C_m2
        return replace(found, inputs=replace(found.inputs, surface_charge=charge))

    def residual_form(
        self,
        space: FESpace,
        measures: Measures,
        *,
        state: GridFunction | None = None,
        **kwargs: Option,
    ) -> IntegralTerm:
        """Return v1's residual with the further rows after it, all on one set of functions."""
        del state
        context = self.context(
            space.mesh,
            measures,
            trial=self._split(list(space.TrialFunction())),
            tests=self._split(list(space.TestFunction())),
            **kwargs,
        )
        slots = coupled_slots(self.species, [each.name for each in self.fields], None, ())
        return compose(
            (*context.terms, *self.extra_terms()), (*slots, *self.extra_slots()), context
        )

    def gates(
        self,
        mesh: Mesh,
        state: GridFunction,
        measures: Measures,
        *,
        increment: GridFunction | None = None,
    ) -> tuple[Sequence[Gate], Sequence[Gate]]:
        """Return v1's gates with the further fields' after them."""
        state_gates, increment_gates = super().gates(mesh, state, measures, increment=increment)
        sampler = FieldSampler.shared(
            mesh, coordinates=measures.coordinate_names, materials=self.fluid
        )
        functions = self._split(list(state.components))
        return [*state_gates, *self.extra_gates(sampler, functions)], increment_gates

    def cold_state(
        self,
        mesh: Mesh,
        boundaries: CoupledBoundaries = DEFAULT_BOUNDARIES,
        *,
        initial_concentrations: Mapping[str, float] | None = None,
    ) -> GridFunction:
        """Return a fresh state: every field at its reservoir's value, no potential, no flow."""
        import ngsolve as ngs

        state = super().cold_state(mesh, boundaries, initial_concentrations=self.main_values())
        given = {**self.reservoir_values(), **(initial_concentrations or {})}
        fields = self._split(list(state.components))
        for name in self.extra_fields:
            fields[name].Set(ngs.CF(given[name]))
        return state

    def main_values(self) -> dict[str, float]:
        """Return the main ions' reservoir values over the model's concentration."""
        buffer, reservoirs = self.given()
        return {
            name: value / self.concentration_M for name, value in reservoirs.main_M(buffer).items()
        }

    def _apply_essential(
        self,
        state: GridFunction,
        mesh: Mesh,
        boundaries: CoupledBoundaries,
        potential_values: Expression,
        concentration_values: Mapping[str, Expression] | None,
        velocity_values: Expression | None,
    ) -> None:
        if concentration_values is not None:
            raise ValueError("A trace model takes its reservoirs from its own composition.")
        super()._apply_essential(
            state, mesh, boundaries, potential_values, self.main_values(), velocity_values
        )
        fields = self._split(list(state.components))
        held = mesh.Boundaries(boundaries.concentration_boundary(self.species[0]))
        for name, value in self.reservoir_values().items():
            set_boundary_values(fields[name], value, held)

    # -- shared by the rows ---------------------------------------------------------------------

    def wall_factor(self, side: Side) -> Expression:
        """Return the ion wall function at the side's distance, one expression for every species."""
        factor = ion_wall_function(self.electrolyte)
        coefficients = side.coefficients
        return factor.evaluate(1.0, coefficients.wall_distance_nm, coefficients.ops)

    def trace_flux(self, context: Context, weights: Mapping[str, float]) -> Expression:
        """Return ``-sum_s w_s J~_s`` on the trial side, over the species ``weights`` names.

        ``-J~_s = D~_s (grad c~_s + z_s c~_s grad phi~) - Pe c~_s u~``, as v1 writes an ion's.
        """
        buffer, _ = self.given()
        side = context.trial
        variables = side.variables
        assert isinstance(variables, TraceVariables)
        wall = self.wall_factor(side)
        field_gradient = context.ops.grad(side.functions[POTENTIAL])
        diffusive: Expression | None = None
        carried: Expression | None = None
        for each in buffer.species:
            weight = weights.get(each.name, 0.0)
            if weight == 0.0:
                continue
            value = variables.trace[each.name]
            bracket = variables.trace_gradients[each.name]
            if each.valence != 0:
                bracket = bracket + float(each.valence) * value * field_gradient
            part = weight * each.diffusivity_0 / self.scales.diffusivity_m2_s * bracket
            diffusive = part if diffusive is None else diffusive + part
            carried = weight * value if carried is None else carried + weight * value
        assert diffusive is not None and carried is not None
        flux = wall * diffusive
        velocity = side.functions.get(VELOCITY)
        return flux if velocity is None else flux - side.coefficients.peclet * carried * velocity


def _closed_flux(field_name: str, scale: float) -> Callable[[Expression, Context], Expression]:
    def close(total: Expression, context: Context) -> Expression:
        test = context.tests[field_name]
        return -scale * context.ops.dot(total, context.ops.grad(test))

    return close


def _closed_source(field_name: str, scale: float) -> Callable[[Expression, Context], Expression]:
    def close(total: Expression, context: Context) -> Expression:
        return scale * total * context.tests[field_name]

    return close


TOTAL, ACIDITY = "c_buffer_total", "pH"
"""The buffer model's two further fields: the total over ``total_scale_M``, and the pH."""

TOTAL_ROW, PROTON_ROW = "buffer.total", "buffer.proton"


@dataclass(frozen=True)
class BufferModel(TraceModel):
    """Bf: the total buffer and the pH, with the acid-base equilibria algebraic at every point.

    Parameters
    ----------
    total_scale_M
        The scale of the total buffer's unknown and of its row, constant along a path of totals.
    """

    total_scale_M: float = 0.01

    @property
    def extra_fields(self) -> tuple[str, ...]:
        """Return the total buffer and the pH."""
        return (TOTAL, ACIDITY)

    def reservoir_values(self) -> dict[str, float]:
        """Return the reservoirs' total, over its scale, and their pH."""
        _, reservoirs = self.given()
        return {TOTAL: reservoirs.total_M / self.total_scale_M, ACIDITY: reservoirs.pH}

    def pH(self, functions: Mapping[str, Expression]) -> Expression:
        """Return the solved pH."""
        return functions[ACIDITY]

    def trace_state(
        self, functions: Mapping[str, Expression]
    ) -> tuple[dict[str, Expression], dict[str, Expression]]:
        """Return the four species at equilibrium with the total and the pH, by the chain rule."""
        import ngsolve as ngs

        buffer, _ = self.given()
        total, acidity = functions[TOTAL], functions[ACIDITY]
        grad_total, grad_acidity = ngs.grad(total), ngs.grad(acidity)
        scale = self.concentration_M
        share = self.total_scale_M / scale
        # The acid's fraction as a logistic in the pH, so no difference of near values is taken.
        pK_a = -math.log10(buffer.K_a_M)
        ratio = ngs.exp(LN10 * (acidity - pK_a))
        acid = 1.0 / (1.0 + ratio)
        base = ratio * acid
        hydrogen = ngs.exp(-LN10 * acidity) / scale
        hydroxide = buffer.K_w_M2 * ngs.exp(LN10 * acidity) / scale
        turned = LN10 * acid * base * share * total * grad_acidity
        values = {
            buffer.hydrogen.name: hydrogen,
            buffer.hydroxide.name: hydroxide,
            buffer.acid.name: share * total * acid,
            buffer.base.name: share * total * base,
        }
        gradients = {
            buffer.hydrogen.name: -LN10 * hydrogen * grad_acidity,
            buffer.hydroxide.name: LN10 * hydroxide * grad_acidity,
            buffer.acid.name: share * acid * grad_total - turned,
            buffer.base.name: share * base * grad_total + turned,
        }
        return values, gradients

    @property
    def total_row_scale(self) -> float:
        """Return the constant that puts the total's row over ``total_scale_M``."""
        return self.concentration_M / self.total_scale_M

    @property
    def proton_row_scale(self) -> float:
        """Return the constant that makes the pH's diffusive coefficient 1 at the reservoirs.

        It is one over ``ln 10 (D~_H c~_H + D~_OH c~_OH + D~_HB T~ f_HB f_B)``.
        """
        buffer, reservoirs = self.given()
        held = buffer.equilibrium_M(reservoirs.total_M, reservoirs.pH)
        acid = 10.0**-reservoirs.pH / (10.0**-reservoirs.pH + buffer.K_a_M)
        turned = reservoirs.total_M * acid * (1.0 - acid)
        carried = (
            buffer.hydrogen.diffusivity_0 * held[buffer.hydrogen.name]
            + buffer.hydroxide.diffusivity_0 * held[buffer.hydroxide.name]
            + buffer.acid.diffusivity_0 * turned
        )
        return self.scales.diffusivity_m2_s * self.concentration_M / (LN10 * carried)

    def row_weights(self) -> dict[str, dict[str, float]]:
        """Return each conserved flux as its weights on the species' fluxes."""
        return conserved_fluxes(self.given()[0])

    def extra_slots(self) -> tuple[Slot, ...]:
        """Return the total buffer's row and the labile proton excess's."""
        return (
            Slot(TOTAL_ROW, TOTAL, "fluid", _closed_flux(TOTAL, self.total_row_scale)),
            Slot(PROTON_ROW, ACIDITY, "fluid", _closed_flux(ACIDITY, self.proton_row_scale)),
        )

    def extra_terms(self) -> tuple[KernelTerm, ...]:
        """Return the two rows' fluxes."""
        weights = self.row_weights()
        return tuple(
            KernelTerm(
                name,
                "PHY-04",
                contributions=(
                    kernel.Contribution(name, lambda c, w=weights[key]: self.trace_flux(c, w)),
                ),
            )
            for name, key in ((TOTAL_ROW, "total buffer"), (PROTON_ROW, "proton excess"))
        )

    def extra_gates(self, sampler: FieldSampler, functions: Mapping[str, Expression]) -> list[Gate]:
        """Return the gate on the total buffer; a pH keeps every trace concentration positive."""
        over_salt = self.total_scale_M / self.given()[1].salt_M * functions[TOTAL]
        return [NonNegativeGate(sampler, over_salt, 1.0e-12)]


def conserved_fluxes(buffer: Buffer) -> dict[str, dict[str, float]]:
    """Return the two conserved fluxes as weights on the species' fluxes (the brief, *Bf*)."""
    return {
        "total buffer": {buffer.acid.name: 1.0, buffer.base.name: 1.0},
        "proton excess": {
            buffer.hydrogen.name: 1.0,
            buffer.hydroxide.name: -1.0,
            buffer.acid.name: 1.0,
        },
    }


@dataclass(frozen=True)
class ReactingModel(TraceModel):
    """F4: H+, OH-, HB and B as four tracers with the two reactions as finite sources.

    Parameters
    ----------
    rate_factor
        The brief's ``s``, on both reactions: 0 uncouples them, 1 is the published rate.
    """

    rate_factor: float = 1.0

    @property
    def extra_fields(self) -> tuple[str, ...]:
        """Return one field per trace species, each over its reservoir's value."""
        return tuple(concentration_field_name(each.name) for each in self.given()[0].species)

    def held_M(self) -> dict[str, float]:
        """Return the reservoirs' trace concentrations, which scale the unknowns and the rows."""
        buffer, reservoirs = self.given()
        return buffer.equilibrium_M(reservoirs.total_M, reservoirs.pH)

    def reservoir_values(self) -> dict[str, float]:
        """Return 1 for each: a species is scaled by its reservoir's value."""
        return dict.fromkeys(self.extra_fields, 1.0)

    def trace_state(
        self, functions: Mapping[str, Expression]
    ) -> tuple[dict[str, Expression], dict[str, Expression]]:
        """Return each species' concentration from its own scaled unknown."""
        import ngsolve as ngs

        values, gradients = {}, {}
        for name, held in self.held_M().items():
            unknown = functions[concentration_field_name(name)]
            values[name] = held / self.concentration_M * unknown
            gradients[name] = held / self.concentration_M * ngs.grad(unknown)
        return values, gradients

    def pH(self, functions: Mapping[str, Expression]) -> Expression:
        """Return ``-log10 c_H``."""
        import ngsolve as ngs

        buffer, reservoirs = self.given()
        unknown = functions[concentration_field_name(buffer.hydrogen.name)]
        return reservoirs.pH - ngs.log(unknown) / LN10

    def pH_from_ratio(self, functions: Mapping[str, Expression]) -> Expression:
        """Return ``pK_a + log10(c_B / c_HB)``, which is the pH at equilibrium alone."""
        import ngsolve as ngs

        buffer, reservoirs = self.given()
        base = functions[concentration_field_name(buffer.base.name)]
        acid = functions[concentration_field_name(buffer.acid.name)]
        return reservoirs.pH + ngs.log(base / acid) / LN10

    def _sources(self) -> dict[str, dict[str, float]]:
        # Each reaction's stoichiometry; both are written so that the source is a production.
        buffer, _ = self.given()
        return {
            "buffer": {buffer.hydrogen.name: 1.0, buffer.base.name: 1.0, buffer.acid.name: -1.0},
            "water": {buffer.hydrogen.name: 1.0, buffer.hydroxide.name: 1.0},
        }

    def _rates(self, functions: Mapping[str, Expression]) -> dict[str, Expression]:
        # k_d (c_HB - c_B c_H / K_a) and k_r (K_w - c_H c_OH), each over D_0 c_0 / L_0^2. In the
        # scaled unknowns both brackets are a reservoir value times 1 less a product, exactly,
        # because the reservoirs' values satisfy K_a and K_w: no constant is rounded twice.
        buffer, _ = self.given()
        held = self.held_M()
        unknown = {
            each.name: functions[concentration_field_name(each.name)] for each in buffer.species
        }
        per_s = self.scales.length_m**2 / self.scales.diffusivity_m2_s
        dissociation = (
            buffer.dissociation_per_s * per_s * held[buffer.acid.name] / self.concentration_M
        )
        ionisation = buffer.recombination_per_M_s * per_s * buffer.K_w_M2 / self.concentration_M
        hydrogen = unknown[buffer.hydrogen.name]
        return {
            "buffer": self.rate_factor
            * dissociation
            * (unknown[buffer.acid.name] - unknown[buffer.base.name] * hydrogen),
            "water": self.rate_factor
            * ionisation
            * (1.0 - hydrogen * unknown[buffer.hydroxide.name]),
        }

    def extra_slots(self) -> tuple[Slot, ...]:
        """Return each species' flux and source, its row over its reservoir's value."""
        slots = []
        for name, held in self.held_M().items():
            row = concentration_field_name(name)
            scale = self.concentration_M / held
            slots.append(Slot(f"trace.flux:{name}", row, "fluid", _closed_flux(row, scale)))
            slots.append(Slot(f"trace.source:{name}", row, "fluid", _closed_source(row, scale)))
        return tuple(slots)

    def extra_terms(self) -> tuple[KernelTerm, ...]:
        """Return the species' fluxes, and the reactions where their factor is not zero."""

        def source(context: Context, name: str) -> Expression | None:
            if self.rate_factor == 0.0:
                return None
            rates = self._rates(context.trial.functions)
            total: Expression | None = None
            for reaction, orders in self._sources().items():
                order = orders.get(name, 0.0)
                if order != 0.0:
                    part = order * rates[reaction]
                    total = part if total is None else total + part
            return total

        terms = []
        for name in self.held_M():
            terms.append(
                KernelTerm(
                    f"Trace flux of {name}",
                    "PHY-04",
                    contributions=(
                        kernel.Contribution(
                            f"trace.flux:{name}", lambda c, n=name: self.trace_flux(c, {n: 1.0})
                        ),
                        kernel.Contribution(f"trace.source:{name}", lambda c, n=name: source(c, n)),
                    ),
                )
            )
        return tuple(terms)

    def extra_gates(self, sampler: FieldSampler, functions: Mapping[str, Expression]) -> list[Gate]:
        """Return v1's positivity gate on the four trace species."""
        return [PositivityGate(sampler, {name: functions[name] for name in self.extra_fields})]


def trace_model(
    kind: type[TraceModel],
    v1: CoupledModel,
    buffer: Buffer,
    reservoirs: Reservoirs,
    **options: Option,
) -> TraceModel:
    """Return a trace model on ``v1``'s electrolyte, scales and switches."""
    kept = {name: getattr(v1, name) for name in CoupledModel.__dataclass_fields__}
    return kind(**kept, buffer=buffer, reservoirs=reservoirs, **options)


__all__ = [
    "ACIDITY",
    "ANION_FITS",
    "CATION_FITS",
    "CLEAN_TERMS",
    "LN10",
    "PRESSURE",
    "TOTAL",
    "Buffer",
    "BufferModel",
    "CleanConsistentModel",
    "ExtendedElectrolyte",
    "MixtureIon",
    "ReactingModel",
    "RegulatedWall",
    "Reservoirs",
    "TraceModel",
    "TraceVariables",
    "Tracer",
    "conserved_fluxes",
    "extend",
    "further_species",
    "ion_wall_function",
    "thermal_voltage",
    "trace_model",
]
