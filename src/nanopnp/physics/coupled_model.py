"""The coupled model of Poisson, Nernst-Planck and flow: the ``epnp-ns`` family."""

from __future__ import annotations

import logging
import math
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

from nanopnp.core.errors import InvalidValueError
from nanopnp.core.scaling import NM_PER_M, Scales
from nanopnp.core.typing import Expression, FESpace, GridFunction, IntegralTerm, Mesh, Option
from nanopnp.io.switches import SWITCHES, Switch, away, conflicts, in_force, switch
from nanopnp.io.vocabulary import (
    POTENTIAL,
    PRESSURE,
    PRESSURE_MEAN,
    VELOCITY,
    VELOCITY_AXIS,
    concentration_field_name,
)
from nanopnp.materials.electrolyte import NO_STERIC_MODEL, VALIDATED_STERIC_MODEL, Electrolyte
from nanopnp.materials.fields import SolidBlend
from nanopnp.materials.models import applies_any
from nanopnp.mesh.primitives import DEFAULT_BOUNDARIES, ELECTROLYTE_DOMAINS, CoupledBoundaries
from nanopnp.numerics.gates import (
    PACKING_LIMIT,
    FieldSampler,
    Gate,
    PackingFractionGate,
    PositivityGate,
    PotentialIncrementGate,
)
from nanopnp.numerics.linear import DEFAULT_SOLVER, SpaceSolverBuilder
from nanopnp.numerics.measures import FixedCharge, Measures
from nanopnp.numerics.newton import DEFAULT_SETTINGS, NewtonSettings, NewtonStep, damped_newton
from nanopnp.physics.backend import NGSOLVE_OPERATORS, geometry_of
from nanopnp.physics.coefficients import (
    SATURATED_WALL_DISTANCE_NM,
    NondimensionalCoefficients,
    mesh_unit_scales,
    screening,
    species_concentrations_SI,
)
from nanopnp.physics.coupled import (
    BODY_FORCE,
    COUPLED_TERMS,
    DENSITY_CONTINUITY,
    PRESSURE_CONSTRAINT,
    SOURCES,
    STABILISATION,
    UNDRIVING,
    VARIABLE_DENSITY,
    coupled_slots,
    slot_families,
)
from nanopnp.physics.dielectric import relative_permittivity_field, solid_blend
from nanopnp.physics.flow import osmotic_gradient, osmotic_part
from nanopnp.physics.interface import (
    DIRICHLET_BULK,
    Field,
    ModelSolution,
    _check_fixed_charge,
    _reject_unknown,
)
from nanopnp.physics.kernel import Context, Inputs, KernelTerm, Side, compose
from nanopnp.physics.nernst_planck import ConcentrationVariables, StericForm
from nanopnp.physics.poisson import surface_charge_region
from nanopnp.physics.spaces import set_boundary_values
from nanopnp.physics.stabilisation import (
    STABILISATIONS,
    StabilisationModel,
    inf_sup_problem,
    transport_state,
)
from nanopnp.physics.stabilisation import cell_peclet as species_cell_peclet
from nanopnp.physics.stabilisation import create as create_stabilisation
from nanopnp.physics.steric import steric_form

__all__ = [
    "CoupledModel",
]

logger = logging.getLogger(__name__)

_STERIC_LEAF = "electrolyte.corrections.steric.model"

SPLIT_PRESSURE = True
"""Whether a model solves for the pressure less the ions' osmotic part, where it can."""

WHOLE_UNKNOWN = "whole"
SPLIT_UNKNOWN = "less the ions' osmotic part"
"""What a model's record says that its solved pressure is."""


@dataclass(frozen=True)
class CoupledModel:
    """Poisson with Nernst-Planck, and optionally flow: the ``epnp-ns`` family.

    Parameters
    ----------
    flow
        Whether the Navier-Stokes block is solved; False gives ``pnp``.
    migration
        Whether each ion drifts in the electric field; off is a deviation from the validated model.
    density_continuity
        Whether the continuity row keeps the water's mass, ``div(rho u) = 0``, rather than its
        volume. It does not follow the density as a case's unset key does, so a caller who wants
        the validated model's row states it.
    dielectric_gradient_forces
        Assembled together and never alone; a deviation from the validated model, default off.
    log_variables
        Whether each ion's unknown is ``ln c~_i``. It does not follow the flow as a case's unset
        key does, so a caller who wants the validated model's unknown states it.
    velocity_order
        Element order of ``u``; None means ``order``.
    pressure_order
        Element order of ``p``; equal order is selectable only with a stabilisation that permits it.
    terms
        The model's terms; the switches decide which are assembled.
    """

    electrolyte: Electrolyte
    concentration_M: float = 1.0
    name: str = "epnp-ns"
    flow: bool = True
    migration: bool = True
    variable_density: bool = True
    inertia: bool = True
    density_continuity: bool = False
    dielectric_gradient_forces: bool = False
    log_variables: bool = False
    order: int = 2
    velocity_order: int | None = None
    pressure_order: int = 1
    fluid: str = ELECTROLYTE_DOMAINS
    solid_permittivities: Mapping[str, float] = field(default_factory=dict)
    pressure_constraint: bool = False
    stabilisation: str = "none"
    terms: tuple[KernelTerm, ...] = COUPLED_TERMS

    def __post_init__(self) -> None:
        if self.stabilisation not in STABILISATIONS.names():
            known = ", ".join(STABILISATIONS.names())
            raise InvalidValueError(
                f"The stabilisation {self.stabilisation!r} is not a registered mode. The available "
                f"modes are {known}. A recorded mode that the solver does not apply makes the "
                "manifest describe a run that never happened.",
                case_paths=("numerics.stabilisation",),
                rule=("FR-25",),
            )
        if self.flow:
            problem = inf_sup_problem(
                velocity_order=self.resolved_velocity_order,
                pressure_order=self.pressure_order,
                stabilisation=self.stabilisation,
            )
            if problem is not None:
                raise InvalidValueError(problem)
        if self.pressure_constraint and not self.flow:
            raise InvalidValueError("pressure_constraint has no meaning without a flow block.")
        refused = conflicts(self.switch_values())
        if refused:
            raise InvalidValueError(
                " ".join(f"{conflict}." for conflict in refused),
                case_paths=tuple(
                    dict.fromkeys(
                        switch(name).path
                        for conflict in refused
                        for name in (conflict.switch, conflict.other)
                    )
                ),
            )
        listed = {term.name for term in self.terms}
        for record in self._away():
            missing = [name for name in record.terms if name not in listed]
            if getattr(self, record.name) and missing:
                raise InvalidValueError(
                    f"{record.path} is true, but {self.name!r} lists no term "
                    f"{', '.join(map(repr, missing))}. The manifest then records a deviation "
                    "that the run never assembled.",
                    case_paths=(record.path,),
                )

    def switch_values(self) -> dict[str, bool]:
        """Return the value of each switch record, by its name."""
        return {record.name: bool(getattr(self, record.name)) for record in SWITCHES}

    @property
    def density_fit(self) -> bool:
        """Whether the model lists the density continuity and a fit moves its density."""
        density = self.electrolyte.switches.density
        return any(term.name == DENSITY_CONTINUITY for term in self.terms) and applies_any(
            density.model, "density", concentration=density.concentration, wall=density.wall
        )

    def _away(self) -> tuple[Switch, ...]:
        return away(
            self.switch_values(), stabilisation=self.stabilisation, density_fit=self.density_fit
        )

    @property
    def resolved_velocity_order(self) -> int:
        """Return the element order of ``u``: :attr:`velocity_order`, else :attr:`order`."""
        return self.order if self.velocity_order is None else self.velocity_order

    @property
    def stabilisation_model(self) -> StabilisationModel:
        """Return the resolved stabilisation mode, read from the registry on each access."""
        return create_stabilisation(self.stabilisation)

    @property
    def steric(self) -> bool:
        """Whether ``beta_i`` is assembled: its switch on and a listed term reading it."""
        return self.electrolyte.switches.steric != NO_STERIC_MODEL and any(
            term.display is not None and term.display.correction == _STERIC_LEAF
            for term in self.terms
        )

    @property
    def steric_form(self) -> StericForm | None:
        """The registered form of ``beta_i``, or None when it is off."""
        return steric_form(self.electrolyte.switches.steric) if self.steric else None

    @property
    def species(self) -> tuple[str, ...]:
        """Names of the solved ionic species."""
        return tuple(ion.name for ion in self.electrolyte.species)

    @property
    def fields(self) -> tuple[Field, ...]:
        """The solved fields, in the order of the product space."""
        declared = [Field(POTENTIAL, "h1", self.order, None)]
        declared += [
            Field(concentration_field_name(name), "h1", self.order, self.fluid)
            for name in self.species
        ]
        if self.flow:
            declared.append(Field(VELOCITY, "vector_h1", self.resolved_velocity_order, self.fluid))
            declared.append(Field(PRESSURE, "h1", self.pressure_order, self.fluid))
            if self.pressure_constraint:
                declared.append(Field(PRESSURE_MEAN, "number", 0, self.fluid))
        return tuple(declared)

    @property
    def boundary_conditions(self) -> Mapping[str, Mapping[str, str]]:
        """The boundary-condition vocabulary, per field (PHY-09)."""
        vocabulary: dict[str, Mapping[str, str]] = {
            POTENTIAL: {
                "cis": "phi = 0",
                "trans": "phi = V_bias",
                "membrane": "n.D = 0, zero charge",
                "wall": "continuity of n.D; n.(D_f - D_s) = sigma_s where a wall charge is set",
                "axis": "natural",
            }
        }
        for name in self.species:
            vocabulary[concentration_field_name(name)] = {
                "cis": "c_i = c_i,cis",
                "trans": "c_i = c_i,trans",
                "wall": "n.J_i = 0, natural",
                "membrane": "n.J_i = 0, natural",
                "axis": "natural",
            }
        if self.flow:
            vocabulary[VELOCITY] = {
                "cis": "sigma.n = 0, natural",
                "trans": "sigma.n = 0, natural",
                "wall": "u = 0",
                "membrane": "u = 0",
                "axis": "u_r = 0 essential, u_z natural",
            }
        return vocabulary

    def essential_boundaries(
        self, boundaries: CoupledBoundaries = DEFAULT_BOUNDARIES
    ) -> dict[str, str]:
        """Return the pattern of every essential condition :meth:`space` imposes."""
        essential = {POTENTIAL: boundaries.potential}
        for name in self.species:
            essential[concentration_field_name(name)] = boundaries.concentration_boundary(name)
        if self.flow:
            essential[VELOCITY] = boundaries.velocity
            essential[VELOCITY_AXIS] = boundaries.velocity_axis
        return essential

    @property
    def scales(self) -> Scales:
        """The scale set of this case, on the mesh's nanometre unit."""
        return mesh_unit_scales(self.electrolyte, self.concentration_M)

    @property
    def provenance(self) -> Mapping[str, Any]:
        """Everything a result manifest must record about the model (FR-25)."""
        return {
            "model": self.name,
            "fields": {
                f.name: {"element": f.element, "order": f.order, "domain": f.domain}
                for f in self.fields
            },
            "switches": {
                "flow": self.flow,
                "migration": self.migration,
                "variable_density_flow": self.variable_density,
                "inertia": self.inertia,
                "density_continuity": self.density_continuity,
                "steric": self.steric,
                "dielectric_gradient_forces": self.dielectric_gradient_forces,
                "log_variables": self.log_variables,
                "pressure_constraint": self.pressure_constraint,
            },
            "deviations_from_validated_default": sorted(self._deviations()),
            "elements": {
                "potential": self.order,
                "concentration": self.order,
                "velocity": self.resolved_velocity_order,
                "pressure": self.pressure_order,
            },
            "pressure_unknown": SPLIT_UNKNOWN if self.splits_pressure else WHOLE_UNKNOWN,
            "stabilisation": self.stabilisation,
            # The mode name alone does not identify the operator: ``willems2020``
            # with ``C_cw = 1`` and ``willems2020`` with ``C_cw = 0.35`` are
            # different discretisations (FR-25, section 5.3.3).
            "stabilisation_parameters": dict(self.stabilisation_model.parameters),
            "stabilisation_provenance": dict(self.stabilisation_model.provenance),
            "scales": self.scales.summary(),
            "materials": dict(self.electrolyte.provenance),
        }

    def _deviations(self) -> set[str]:
        deviations = {record.path for record in self._away()}
        if not self.steric or self.electrolyte.switches.steric != VALIDATED_STERIC_MODEL:
            deviations.add("electrolyte.corrections.steric.model")
        return deviations

    def space(self, mesh: Mesh, boundaries: CoupledBoundaries = DEFAULT_BOUNDARIES) -> FESpace:
        """Return the product space of the declared fields, with ``u_r = 0`` on the axis."""
        import ngsolve as ngs

        fluid = mesh.Materials(self.fluid)
        spaces = [ngs.H1(mesh, order=self.order, dirichlet=boundaries.potential)]
        spaces += [
            ngs.H1(
                mesh,
                order=self.order,
                dirichlet=boundaries.concentration_boundary(name),
                definedon=fluid,
            )
            for name in self.species
        ]
        if self.flow:
            spaces.append(
                ngs.VectorH1(
                    mesh,
                    order=self.resolved_velocity_order,
                    dirichlet=boundaries.velocity,
                    dirichletx=boundaries.velocity_axis,
                    definedon=fluid,
                )
            )
            spaces.append(ngs.H1(mesh, order=self.pressure_order, definedon=fluid))
            if self.pressure_constraint:
                spaces.append(ngs.NumberSpace(mesh, definedon=fluid))
        product = spaces[0]
        for component in spaces[1:]:
            product = product * component
        return product

    def _split(self, functions: Sequence[Expression]) -> dict[str, Expression]:
        return {f.name: g for f, g in zip(self.fields, functions, strict=True)}

    def coefficients(
        self, variables: ConcentrationVariables, wall_distance_nm: Expression
    ) -> NondimensionalCoefficients:
        """Return the nondimensional material coefficients for a state."""
        return NondimensionalCoefficients(
            electrolyte=self.electrolyte,
            scales=self.scales,
            concentrations=variables.values,
            wall_distance_nm=wall_distance_nm,
        )

    def concentration_variables(
        self, functions: Mapping[str, Expression]
    ) -> ConcentrationVariables:
        """Return the concentration variables for the current branch."""
        fields = {name: functions[concentration_field_name(name)] for name in self.species}
        if self.log_variables:
            return ConcentrationVariables.logarithmic_branch(fields, NGSOLVE_OPERATORS)
        return ConcentrationVariables.primitive(fields, NGSOLVE_OPERATORS)

    def cell_peclet(
        self,
        state: GridFunction,
        measures: Measures,
        wall_distance_nm: Expression,
        *,
        solid_fraction: Expression | None = None,
        solid_fraction_gradient: Expression | None = None,
    ) -> dict[str, Expression]:
        """Return ``Pe_K`` per species at ``state``, the cell-Peclet diagnostic.

        The wind is the sum of the drifts of the terms in force, as the solve assembled it.

        Parameters
        ----------
        state
            A grid function on this model's product space, normally the converged one.
        solid_fraction
            The solid fraction the solve assembled with, which the decrement's drift blends.
        """
        context = self.context(
            state.space.mesh,
            measures,
            trial=self._split(list(state.components)),
            wall_distance_nm=wall_distance_nm,
            solid_fraction=solid_fraction,
            solid_fraction_gradient=solid_fraction_gradient,
        )
        return {
            name: context.ops.compile(
                species_cell_peclet(transport_state(context, context.trial, name))
            )
            for name in self.species
        }

    def permittivity(
        self,
        mesh: Mesh,
        coefficients: NondimensionalCoefficients,
        *,
        solid_fraction: Expression | None = None,
    ) -> Expression:
        """Return ``eps~_r`` over all of Omega, corrected in the fluid.

        Parameters
        ----------
        solid_fraction
            The supplied solid fraction, if any; it replaces the sharp split by a blend.
        """
        return relative_permittivity_field(
            mesh,
            model_name=self.name,
            fluid=self.fluid,
            fluid_permittivity=coefficients.relative_permittivity(),
            permittivity_0=self.electrolyte.permittivity_0,
            scale_permittivity=coefficients.scales.relative_permittivity,
            solid_permittivities=self.solid_permittivities,
            solid_fraction=solid_fraction,
        )

    def solid_blend(
        self, mesh: Mesh, solid_fraction: Expression | None, gradient: Expression | None
    ) -> SolidBlend | None:
        """Return what PHY-23's terms need of the blend; None for the sharp split."""
        return solid_blend(
            mesh,
            solid_fraction,
            gradient,
            solid_permittivities=self.solid_permittivities,
            permittivity_0=self.electrolyte.permittivity_0,
        )

    def relative_permittivity(self, solution: ModelSolution) -> Expression:
        """Return ``eps~_r`` as the solve used it, at the converged state."""
        values = {field.name: solution.solved(field.name) for field in self.fields}
        coefficients = self.coefficients(
            self.concentration_variables(values), solution.wall_distance_nm
        )
        return self.permittivity(
            solution.space.mesh, coefficients, solid_fraction=solution.solid_fraction
        )

    def residual_form(  # noqa: PLR0913
        self,
        space: FESpace,
        measures: Measures,
        *,
        wall_distance_nm: Expression = SATURATED_WALL_DISTANCE_NM,
        fixed_charge: FixedCharge | None = None,
        solid_fraction: Expression | None = None,
        solid_fraction_gradient: Expression | None = None,
        surface_charge: Expression | None = None,
        surface_charge_boundary: str = "wall",
        sources: Mapping[str, Expression] | None = None,
        state: GridFunction | None = None,
        **kwargs: Option,
    ) -> IntegralTerm:
        """Return the coupled weak residual, written in the trial functions.

        Parameters
        ----------
        measures
            Symmetry and quadrature policy; its element order must match the model's.
        fixed_charge
            The dimensionless protein space charge, if any.
        solid_fraction_gradient
            The gradient of ``solid_fraction``; the dielectric-gradient terms need it.
        """
        _reject_unknown(kwargs, f"{self.name!r}.residual_form")
        if measures.element_order != self.order:
            raise InvalidValueError(
                f"measures.element_order is {measures.element_order}, but the model is order "
                f"{self.order}. The quadrature bonus is computed from the element order. "
                "A mismatch under-integrates the 1/r forms that the bonus protects.",
                rule=("NUM-07",),
            )
        trials = self._split(list(space.TrialFunction()))
        sources = dict(sources or {})
        unknown = set(sources) - set(trials)
        if unknown:
            raise InvalidValueError(
                f"The sources name fields {', '.join(sorted(unknown))} that {self.name!r} does "
                f"not solve for. It solves {', '.join(trials)}."
            )
        stabilisation = self.stabilisation_model
        if stabilisation.terms and state is None:
            raise InvalidValueError(
                f"The {stabilisation.name!r} stabilisation assembles "
                f"{', '.join(stabilisation.terms)} and needs the solve state to evaluate its "
                "parameters at the iterate. Built from the trial functions instead, they put "
                "max(0, .) and 1/||grad c~|| into the Jacobian. The damping policy is not tuned "
                "for that. Pass state=.",
                rule=("NUM-16",),
            )
        if fixed_charge is not None:
            _check_fixed_charge(fixed_charge)
        context = self.context(
            space.mesh,
            measures,
            trial=trials,
            tests=self._split(list(space.TestFunction())),
            lagged=self._split(list(state.components)) if state is not None else None,
            wall_distance_nm=wall_distance_nm,
            fixed_charge=fixed_charge,
            solid_fraction=solid_fraction,
            solid_fraction_gradient=solid_fraction_gradient,
            surface_charge=surface_charge,
            surface_charge_boundary=surface_charge_boundary,
            sources=sources,
        )
        slots = coupled_slots(
            self.species,
            [field.name for field in self.fields],
            None if fixed_charge is None else fixed_charge.rule_order,
            sources,
        )
        return compose(context.terms, slots, context)

    def terms_in_force(self) -> tuple[KernelTerm, ...]:
        """Return the kernel terms the model assembles, in order.

        The switch records decide, and a term that adds to a slot the model lacks is out whole.
        """
        return tuple(term for term in self.terms if self._in_force(term))

    @property
    def splits_pressure(self) -> bool:
        """Whether the solved pressure leaves out the ions' osmotic part.

        The part balances the ions' force, so it is left in where that force is not assembled, and
        under a stabilisation that permits equal orders, whose flow terms read the whole pressure.
        """
        return (
            SPLIT_PRESSURE
            and self.flow
            and not self.stabilisation_model.permits_equal_order
            and any(term.name == BODY_FORCE for term in self.terms_in_force())
        )

    @property
    def osmotic_screening(self) -> float:
        """The factor by which a step of each solved ``c~_i`` moves the part the pressure lacks.

        0 where the solved pressure is whole, and on the logarithmic branch, where a step of
        ``ln c~_i`` moves that part by a factor of the state.
        """
        return screening(self.scales) if self.splits_pressure and not self.log_variables else 0.0

    def osmotic_pressure(
        self, functions: Mapping[str, Expression]
    ) -> tuple[Expression, Expression]:
        """Return the ions' osmotic part of ``p~`` and its gradient, from the solved fields."""
        variables = self.concentration_variables(functions)
        side = Side(
            functions=functions,
            given_variables=variables,
            given_coefficients=self.coefficients(variables, SATURATED_WALL_DISTANCE_NM),
        )
        return osmotic_part(side), osmotic_gradient(side)

    @property
    def undriven(self) -> bool:
        """Whether no term in force drives a current between equal reservoirs, at any bias."""
        return all(term.name in UNDRIVING for term in self.terms_in_force())

    def unfit_terms(self) -> tuple[KernelTerm, ...]:
        """Return the terms the switches admit that add to a slot the model lacks, in order."""
        return tuple(
            term
            for term in self.terms
            if term.display is not None
            and in_force(term.display.name, self.switch_values())
            and not self._fits(term)
        )

    def _fits(self, term: KernelTerm) -> bool:
        fields = [each.name for each in self.fields]
        return slot_families(self.species, fields).issuperset(term.slots)

    def _in_force(self, term: KernelTerm) -> bool:
        if term.name == PRESSURE_CONSTRAINT:
            return self.pressure_constraint
        if term.name == STABILISATION:
            return bool(self.stabilisation_model.terms)
        if term.name == SOURCES:
            return True
        display = term.display
        if display is None:
            raise InvalidValueError(f"The term {term.name!r} has no display record and no rule.")
        if not in_force(display.name, self.switch_values()):
            return False
        if not self._fits(term):
            # The kernel drops a contribution to an absent slot, so the term would be half applied.
            return False
        if display.correction is None:
            return True
        if display.correction != _STERIC_LEAF:
            raise InvalidValueError(
                f"No switch of {self.name!r} reads the leaf {display.correction!r}."
            )
        return self.steric

    def _side(self, functions: Mapping[str, Expression], wall_distance_nm: Expression) -> Side:
        variables = self.concentration_variables(functions)
        coefficients = self.coefficients(variables, wall_distance_nm)
        variable_density = any(term.name == VARIABLE_DENSITY for term in self.terms_in_force())
        if self.splits_pressure and PRESSURE in functions:
            # Every term reads the physical pressure; the unknown lacks the ions' part of it.
            part, _ = self.osmotic_pressure(functions)
            functions = {**functions, PRESSURE: functions[PRESSURE] + part}
        return Side(
            functions=functions,
            given_variables=variables,
            given_coefficients=coefficients,
            density=coefficients.mass_density() if variable_density else None,
        )

    def context(  # noqa: PLR0913
        self,
        mesh: Mesh,
        measures: Measures,
        *,
        trial: Mapping[str, Expression],
        tests: Mapping[str, Expression] | None = None,
        lagged: Mapping[str, Expression] | None = None,
        wall_distance_nm: Expression = SATURATED_WALL_DISTANCE_NM,
        fixed_charge: FixedCharge | None = None,
        solid_fraction: Expression | None = None,
        solid_fraction_gradient: Expression | None = None,
        surface_charge: Expression | None = None,
        surface_charge_boundary: str = "wall",
        sources: Mapping[str, Expression] | None = None,
    ) -> Context:
        """Return the kernel context of one assembly, bound to the terms in force.

        Parameters
        ----------
        trial
            Each solved field's function by name: the trial functions, or a state's components.
        tests
            Each field's test function by name; the permittivity is built only with the potential's.
        lagged
            The side the stabilisation parameters are read from; None takes the trial side.
        """
        trial_side = self._side(trial, wall_distance_nm)
        lagged_side = trial_side if lagged is None else self._side(lagged, wall_distance_nm)
        solid = (
            self.solid_blend(mesh, solid_fraction, solid_fraction_gradient)
            if self.dielectric_gradient_forces
            else None
        )
        # Only Poisson's slots read it, and building it reports each solid it lacks once a call.
        permittivity = (
            self.permittivity(mesh, trial_side.coefficients, solid_fraction=solid_fraction)
            if tests is not None and POTENTIAL in tests
            else None
        )
        inputs = Inputs(
            permittivity=permittivity,
            solid=solid,
            fixed_charge=fixed_charge,
            surface_charge=surface_charge,
            surface_region=None
            if surface_charge is None
            else surface_charge_region(mesh, surface_charge_boundary),
            sources=dict(sources or {}),
        )
        return Context(
            ops=NGSOLVE_OPERATORS,
            geometry=geometry_of(mesh, measures),
            measures=measures,
            fluid=mesh.Materials(self.fluid),
            trial=trial_side,
            lagged=lagged_side,
            tests=dict(tests or {}),
            inputs=inputs,
            steric=self.steric_form,
            stabilisation=self.stabilisation_model,
            terms=self.terms_in_force(),
        )

    def packing(self, mesh: Mesh, state: GridFunction, measures: Measures) -> PackingFractionGate:
        """Return the gate on how densely a state packs its ions.

        Its limit is infinite where ``beta_i``, which alone is singular at ``Phi = 1``, is off.
        """
        variables = self.concentration_variables(self._split(list(state.components)))
        return self._packing_gate(
            FieldSampler.shared(mesh, coordinates=measures.coordinate_names, materials=self.fluid),
            species_concentrations_SI(self.scales, variables.values),
        )

    def _packing_gate(
        self, sampler: FieldSampler, concentrations_SI: Mapping[str, Expression]
    ) -> PackingFractionGate:
        return PackingFractionGate(
            sampler,
            concentrations_SI,
            diameters_nm={
                ion.name: ion.steric_diameter * NM_PER_M for ion in self.electrolyte.species
            },
            limit=math.inf if self.steric_form is None else PACKING_LIMIT,
        )

    def gates(
        self,
        mesh: Mesh,
        state: GridFunction,
        measures: Measures,
        *,
        increment: GridFunction | None = None,
    ) -> tuple[Sequence[Gate], Sequence[Gate]]:
        """Return the state and increment gates for a solve.

        Parameters
        ----------
        increment
            The Newton direction; the increment gates are returned only if it is given.
        """
        fields = self._split(list(state.components))
        fluid_sampler = FieldSampler.shared(
            mesh, coordinates=measures.coordinate_names, materials=self.fluid
        )
        variables = self.concentration_variables(fields)
        concentrations_SI = species_concentrations_SI(self.scales, variables.values)
        state_gates: list[Gate] = [
            PositivityGate(fluid_sampler, concentrations_SI),
            self._packing_gate(fluid_sampler, concentrations_SI),
        ]
        if increment is None:
            return state_gates, []
        potential_sampler = FieldSampler.shared(mesh, coordinates=measures.coordinate_names)
        potential_increment = self._split(list(increment.components))[POTENTIAL]
        return state_gates, [PotentialIncrementGate(potential_sampler, potential_increment)]

    def solve(  # noqa: PLR0913
        self,
        mesh: Mesh,
        measures: Measures,
        *,
        boundaries: CoupledBoundaries = DEFAULT_BOUNDARIES,
        potential_values: Expression = 0.0,
        concentration_values: Mapping[str, Expression] | None = None,
        initial_concentrations: Mapping[str, float] | None = None,
        velocity_values: Expression | None = None,
        wall_distance_nm: Expression = SATURATED_WALL_DISTANCE_NM,
        fixed_charge: FixedCharge | None = None,
        solid_fraction: Expression | None = None,
        solid_fraction_gradient: Expression | None = None,
        surface_charge: Expression | None = None,
        surface_charge_boundary: str = "wall",
        sources: Mapping[str, Expression] | None = None,
        initial: ModelSolution | None = None,
        settings: NewtonSettings = DEFAULT_SETTINGS,
        solver: str | SpaceSolverBuilder = DEFAULT_SOLVER,
        callback: Callable[[NewtonStep], None] | None = None,
        **kwargs: Option,
    ) -> ModelSolution:
        """Solve the coupled system by damped Newton, gated at every iterate.

        Parameters
        ----------
        potential_values
            Essential data for phi~, in units of V_T.
        concentration_values
            Essential data for each c~_i, dimensionless; bulk, that is 1, by default.
        velocity_values
            Essential data for u~; zero (no-slip) by default.
        """
        import ngsolve as ngs

        _reject_unknown(kwargs, f"{self.name!r}.solve")
        if initial is not None:
            space = initial.space
            state = ngs.GridFunction(space, name=f"{self.name}_state")
            state.vec.data = initial.state.vec
        else:
            state = self.cold_state(mesh, boundaries, initial_concentrations=initial_concentrations)
            space = state.space
        self._apply_essential(
            state, mesh, boundaries, potential_values, concentration_values, velocity_values
        )

        residual = ngs.BilinearForm(space)
        residual += self.residual_form(
            space,
            measures,
            wall_distance_nm=wall_distance_nm,
            fixed_charge=fixed_charge,
            solid_fraction=solid_fraction,
            solid_fraction_gradient=solid_fraction_gradient,
            surface_charge=surface_charge,
            surface_charge_boundary=surface_charge_boundary,
            sources=sources,
            state=state,
        )
        increment = ngs.GridFunction(space, name=f"{self.name}_increment")
        state_gates, increment_gates = self.gates(mesh, state, measures, increment=increment)
        result = damped_newton(
            residual,
            state,
            settings=settings,
            solver=solver,
            state_gates=state_gates,
            increment=increment,
            increment_gates=increment_gates,
            callback=callback,
        )
        logger.debug("%s converged: %s", self.name, result.summary())
        return ModelSolution(
            model=self,
            space=space,
            state=state,
            newton=result,
            residual=residual,
            wall_distance_nm=wall_distance_nm,
            solid_fraction=solid_fraction,
            solid_fraction_gradient=solid_fraction_gradient,
            fixed_charge=fixed_charge,
        )

    def cold_state(
        self,
        mesh: Mesh,
        boundaries: CoupledBoundaries = DEFAULT_BOUNDARIES,
        *,
        initial_concentrations: Mapping[str, float] | None = None,
    ) -> GridFunction:
        """Return a fresh state on this model's space: bulk ions, zero potential and flow."""
        import ngsolve as ngs

        state = ngs.GridFunction(self.space(mesh, boundaries), name=f"{self.name}_state")
        values = initial_concentrations or {}
        fields = self._split(list(state.components))
        for name in self.species:
            bulk = float(values.get(name, 1.0))
            target = math.log(bulk) if self.log_variables else bulk
            fields[concentration_field_name(name)].Set(ngs.CF(target))
        return state

    def _apply_essential(
        self,
        state: GridFunction,
        mesh: Mesh,
        boundaries: CoupledBoundaries,
        potential_values: Expression,
        concentration_values: Mapping[str, Expression] | None,
        velocity_values: Expression | None,
    ) -> None:
        import ngsolve as ngs

        fields = self._split(list(state.components))
        set_boundary_values(
            fields[POTENTIAL], potential_values, mesh.Boundaries(boundaries.potential)
        )
        values = concentration_values or {}
        for name in self.species:
            bulk = values.get(name, DIRICHLET_BULK)
            target = ngs.log(ngs.CF(bulk)) if self.log_variables else ngs.CF(bulk)
            set_boundary_values(
                fields[concentration_field_name(name)],
                target,
                mesh.Boundaries(boundaries.concentration_boundary(name)),
            )
        if self.flow and velocity_values is not None:
            set_boundary_values(
                fields[VELOCITY], velocity_values, mesh.Boundaries(boundaries.velocity)
            )
