"""The models that solve the potential alone: ``pb``, ``pb-linear`` and ``poisson``."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any, Literal

from nanopnp.core.errors import InvalidValueError
from nanopnp.core.scaling import Scales
from nanopnp.core.typing import Expression, FESpace, GridFunction, IntegralTerm, Mesh, Option
from nanopnp.io.vocabulary import POTENTIAL
from nanopnp.materials.electrolyte import Electrolyte
from nanopnp.mesh.primitives import DEFAULT_BOUNDARIES, ELECTROLYTE_DOMAINS, CoupledBoundaries
from nanopnp.numerics.linear import DEFAULT_SOLVER, solve_step
from nanopnp.numerics.measures import FixedCharge, Measures
from nanopnp.numerics.newton import DEFAULT_SETTINGS, NewtonSettings
from nanopnp.physics.coefficients import mesh_unit_scales
from nanopnp.physics.dielectric import relative_permittivity_field
from nanopnp.physics.interface import Field, ModelSolution, _check_fixed_charge, _reject_unknown
from nanopnp.physics.kernel import Inputs, KernelTerm, compose
from nanopnp.physics.pb import potential_context, screened_residual, solve_pb_recorded
from nanopnp.physics.poisson import PB, PB_LINEAR, POISSON, potential_slots, surface_charge_region
from nanopnp.physics.spaces import set_boundary_values
from nanopnp.physics.stabilisation import create as create_stabilisation

__all__ = [
    "RADIAL_WEIGHT_ORDER",
    "ElectrostaticModel",
    "PoissonModel",
]


class _SingleFieldModel:
    name: str
    electrolyte: Electrolyte
    concentration_M: float
    order: int

    @property
    def species(self) -> tuple[str, ...]:
        return ()

    @property
    def fields(self) -> tuple[Field, ...]:
        return (Field(POTENTIAL, "h1", self.order, None),)

    @property
    def scales(self) -> Scales:
        return mesh_unit_scales(self.electrolyte, self.concentration_M)

    def essential_boundaries(
        self, boundaries: CoupledBoundaries = DEFAULT_BOUNDARIES
    ) -> dict[str, str]:
        return {POTENTIAL: boundaries.potential}

    def space(self, mesh: Mesh, boundaries: CoupledBoundaries = DEFAULT_BOUNDARIES) -> FESpace:
        import ngsolve as ngs

        return ngs.H1(mesh, order=self.order, dirichlet=boundaries.potential)

    def cold_state(
        self,
        mesh: Mesh,
        boundaries: CoupledBoundaries = DEFAULT_BOUNDARIES,
        *,
        initial_concentrations: Mapping[str, float] | None = None,
    ) -> GridFunction:
        _refuse_concentrations(self.name, initial_concentrations)
        import ngsolve as ngs

        return ngs.GridFunction(self.space(mesh, boundaries), name="phi_tilde")


@dataclass(frozen=True)
class ElectrostaticModel(_SingleFieldModel):
    """``pb`` and ``pb-linear``: one screened field, no transport.

    Parameters
    ----------
    screening
        ``linear`` for Debye-Hueckel, ``sinh`` for nonlinear Poisson-Boltzmann.
    screening_length_nm
        A Debye length stated by the caller, in nm, in place of the case's.
    """

    name: str
    screening: Literal["linear", "sinh"]
    electrolyte: Electrolyte
    concentration_M: float = 1.0
    order: int = 2
    screening_length_nm: float | None = None

    @property
    def boundary_conditions(self) -> Mapping[str, Mapping[str, str]]:
        """The boundary-condition vocabulary, per field (PHY-09)."""
        return {
            POTENTIAL: {
                "cis": "phi = 0",
                "trans": "phi = V_bias",
                "wall": "n.grad phi = 0, natural, unless a ladder rung imposes zeta or sigma_s",
                "membrane": "n.D = 0, zero charge",
                "axis": "natural",
            }
        }

    @property
    def debye_length_nm(self) -> float:
        """``lambda_D`` in nm: :attr:`screening_length_nm` if stated, else the case's."""
        if self.screening_length_nm is not None:
            return self.screening_length_nm
        return self.scales.debye_length_nm

    @property
    def provenance(self) -> Mapping[str, Any]:
        """Everything a result manifest must record about the model (FR-25)."""
        return {
            "model": self.name,
            "fields": {POTENTIAL: {"element": "h1", "order": self.order, "domain": None}},
            "screening": self.screening,
            "stabilisation": "none",
            "stabilisation_parameters": {},
            "stabilisation_provenance": dict(create_stabilisation("none").provenance),
            "deviations_from_validated_default": [],
        }

    @property
    def terms(self) -> tuple[KernelTerm, ...]:
        """The model's terms: Poisson-Boltzmann's, or its linearisation's."""
        return PB if self.screening == "sinh" else PB_LINEAR

    def relative_permittivity(self, solution: ModelSolution) -> Expression | None:
        """Return ``None``: the screened models carry no material permittivity."""
        return None

    def residual_form(
        self,
        space: FESpace,
        measures: Measures,
        *,
        debye_length_nm: float | None = None,
        surface_charge: Expression | None = None,
        surface_charge_boundary: str = "wall",
        state: GridFunction | None = None,
        **kwargs: Option,
    ) -> IntegralTerm:
        """Return the weak residual in the trial function; TypeError for an unknown keyword.

        Parameters
        ----------
        debye_length_nm
            Overrides the case's Debye length.
        surface_charge, surface_charge_boundary
            A uniform surface charge, dimensionless, and the boundary carrying it.
        """
        _reject_unknown(kwargs, f"{self.name!r}.residual_form")
        return screened_residual(
            space,
            measures,
            self.terms,
            debye_length_nm=self.debye_length_nm if debye_length_nm is None else debye_length_nm,
            surface_charge=surface_charge,
            surface_region=None
            if surface_charge is None
            else surface_charge_region(space.mesh, surface_charge_boundary),
        )

    def solve(  # noqa: PLR0913
        self,
        mesh: Mesh,
        measures: Measures,
        *,
        boundaries: CoupledBoundaries = DEFAULT_BOUNDARIES,
        potential_values: Expression = 0.0,
        debye_length_nm: float | None = None,
        surface_charge: float = 0.0,
        surface_charge_boundary: str = "wall",
        initial: ModelSolution | None = None,
        settings: NewtonSettings = DEFAULT_SETTINGS,
        solver: str = DEFAULT_SOLVER,
        **kwargs: Option,
    ) -> ModelSolution:
        """Solve the screened model by the Poisson-Boltzmann solver."""
        import ngsolve as ngs

        _reject_unknown(kwargs, f"{self.name!r}.solve")
        screening_nm = self.debye_length_nm if debye_length_nm is None else debye_length_nm
        state, record = solve_pb_recorded(
            mesh,
            measures,
            debye_length_nm=screening_nm,
            dirichlet=boundaries.potential,
            boundary_values=potential_values,
            surface_charge=surface_charge,
            surface_charge_boundary=surface_charge_boundary,
            nonlinear=self.screening == "sinh",
            order=self.order,
            solver=solver,
            settings=settings,
            initial=None if initial is None else initial.state,
            terms=self.terms,
        )
        # The residual is rebuilt rather than returned by ``solve_pb_recorded``, which
        # owns its own; it is written in the same trial function and on the same
        # space, so the two are the same operator.
        residual = ngs.BilinearForm(state.space)
        residual += self.residual_form(
            state.space,
            measures,
            debye_length_nm=screening_nm,
            surface_charge=None if surface_charge == 0.0 else ngs.CF(surface_charge),
            surface_charge_boundary=surface_charge_boundary,
        )
        return ModelSolution(
            model=self, space=state.space, state=state, newton=record, residual=residual
        )


# NGSolve's order estimate does not see the r weight;
# knowledge/06-numerics-fem/02-axisymmetric-weak-forms.md#22-quadrature-verified-experimentally.
RADIAL_WEIGHT_ORDER = 1


@dataclass(frozen=True)
class PoissonModel(_SingleFieldModel):
    """``poisson``: electrostatics over all of Omega, with no mobile ions.

    Parameters
    ----------
    fluid
        Material pattern of the fluid, where the relative permittivity is 1.
    solid_permittivities
        Relative permittivity per solid material.
    """

    electrolyte: Electrolyte
    concentration_M: float = 1.0
    name: str = "poisson"
    order: int = 2
    fluid: str = ELECTROLYTE_DOMAINS
    solid_permittivities: Mapping[str, float] = field(default_factory=dict)

    @property
    def boundary_conditions(self) -> Mapping[str, Mapping[str, str]]:
        """The boundary-condition vocabulary, per field (PHY-09)."""
        return {
            POTENTIAL: {
                "cis": "phi = 0",
                "trans": "phi = V_bias",
                "membrane": "n.D = 0, zero charge",
                "wall": "continuity of n.D; n.(D_s - D_f) = sigma_s where a wall charge is set",
                "axis": "natural",
            }
        }

    @property
    def provenance(self) -> Mapping[str, Any]:
        """Everything a result manifest must record about the model (FR-25)."""
        return {
            "model": self.name,
            "fields": {POTENTIAL: {"element": "h1", "order": self.order, "domain": None}},
            "fluid": self.fluid,
            "fluid_permittivity": "eps_r,f^0, ion-free water (author ruling 13)",
            "solid_permittivities": dict(sorted(self.solid_permittivities.items())),
            "scales": self.scales.summary(),
            "stabilisation": "none",
            "stabilisation_parameters": {},
            "stabilisation_provenance": dict(create_stabilisation("none").provenance),
            "deviations_from_validated_default": [],
        }

    @property
    def terms(self) -> tuple[KernelTerm, ...]:
        """The model's terms: Poisson's alone."""
        return POISSON

    def permittivity(self, mesh: Mesh, *, solid_fraction: Expression | None = None) -> Expression:
        """Return ``eps~_r`` over all of Omega: 1 in the fluid, each solid its own ratio."""
        scale = self.scales.relative_permittivity
        return relative_permittivity_field(
            mesh,
            model_name=self.name,
            fluid=self.fluid,
            fluid_permittivity=self.electrolyte.permittivity_0 / scale,
            permittivity_0=self.electrolyte.permittivity_0,
            scale_permittivity=scale,
            solid_permittivities=self.solid_permittivities,
            solid_fraction=solid_fraction,
        )

    def relative_permittivity(self, solution: ModelSolution) -> Expression:
        """Return ``eps~_r`` with the solid fraction the solve used."""
        return self.permittivity(solution.space.mesh, solid_fraction=solution.solid_fraction)

    def _check_order(self, measures: Measures) -> None:
        if measures.element_order != self.order:
            raise InvalidValueError(
                f"measures.element_order is {measures.element_order}, but {self.name!r} is order "
                f"{self.order}. The quadrature bonus is computed from the element order.",
                rule=("NUM-07",),
            )

    def residual_form(
        self,
        space: FESpace,
        measures: Measures,
        *,
        fixed_charge: FixedCharge | None = None,
        solid_fraction: Expression | None = None,
        solid_fraction_gradient: Expression | None = None,
        surface_charge: Expression | None = None,
        surface_charge_boundary: str = "wall",
        state: GridFunction | None = None,
        **kwargs: Option,
    ) -> IntegralTerm:
        """Return the Poisson residual ``int eps~ grad(phi~).grad(v) r - int rho~_pore v r``.

        ``solid_fraction_gradient`` is accepted beside ``solid_fraction`` and not read.
        """
        _reject_unknown(kwargs, f"{self.name!r}.residual_form")
        self._check_order(measures)
        if fixed_charge is not None:
            _check_fixed_charge(fixed_charge)
        inputs = Inputs(
            permittivity=self.permittivity(space.mesh, solid_fraction=solid_fraction),
            fixed_charge=fixed_charge,
            surface_charge=surface_charge,
            surface_region=None
            if surface_charge is None
            else surface_charge_region(space.mesh, surface_charge_boundary),
        )
        context = potential_context(space, measures, inputs)
        # An explicit rule replaces the bonus, so the r-weight order is added only where
        # NGSolve's estimate is still the base.
        slots = potential_slots(
            None if fixed_charge is None else fixed_charge.rule_order, RADIAL_WEIGHT_ORDER
        )
        return compose(self.terms, slots, context)

    def solve(  # noqa: PLR0913
        self,
        mesh: Mesh,
        measures: Measures,
        *,
        boundaries: CoupledBoundaries = DEFAULT_BOUNDARIES,
        potential_values: Expression = 0.0,
        fixed_charge: FixedCharge | None = None,
        solid_fraction: Expression | None = None,
        solid_fraction_gradient: Expression | None = None,
        surface_charge: Expression | None = None,
        surface_charge_boundary: str = "wall",
        initial: ModelSolution | None = None,
        settings: NewtonSettings = DEFAULT_SETTINGS,
        solver: str = DEFAULT_SOLVER,
        **kwargs: Option,
    ) -> ModelSolution:
        """Solve the linear problem once with the direct solver, as one Newton step."""
        import ngsolve as ngs

        _reject_unknown(kwargs, f"{self.name!r}.solve")
        self._check_order(measures)
        space = self.space(mesh, boundaries)
        state = ngs.GridFunction(space, name="phi_tilde")
        if initial is not None:
            state.vec.data = initial.state.vec
        set_boundary_values(state, potential_values, mesh.Boundaries(boundaries.potential))
        residual = ngs.BilinearForm(space)
        residual += self.residual_form(
            space,
            measures,
            fixed_charge=fixed_charge,
            solid_fraction=solid_fraction,
            surface_charge=surface_charge,
            surface_charge_boundary=surface_charge_boundary,
        )
        solve_step(residual, state, solver=solver)
        return ModelSolution(
            model=self,
            space=space,
            state=state,
            residual=residual,
            solid_fraction=solid_fraction,
            solid_fraction_gradient=solid_fraction_gradient,
        )


def _refuse_concentrations(name: str, initial_concentrations: Mapping[str, float] | None) -> None:
    if initial_concentrations is not None:
        raise TypeError(
            f"{name!r} solves no concentrations, so initial_concentrations has no meaning for it"
        )
