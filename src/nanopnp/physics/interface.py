"""What a physics model is: its protocols, its declaration and its solution (section 5.4.3)."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import Any, Literal, Protocol, TypeAlias, cast

from nanopnp.core.errors import InvalidValueError, UnknownNameError, listed, worded
from nanopnp.core.scaling import Scales
from nanopnp.core.typing import (
    AssembledForm,
    Expression,
    FESpace,
    GridFunction,
    IntegralTerm,
    Mesh,
    Option,
)
from nanopnp.io.switches import SWITCHES
from nanopnp.io.vocabulary import POTENTIAL, PRESSURE, VELOCITY, concentration_field_name
from nanopnp.materials.electrolyte import Electrolyte
from nanopnp.materials.fields import SolidBlend
from nanopnp.mesh.primitives import CoupledBoundaries
from nanopnp.numerics.gates import PackingFractionGate
from nanopnp.numerics.measures import FixedCharge, Measures
from nanopnp.numerics.newton import NewtonResult
from nanopnp.physics.coefficients import SATURATED_WALL_DISTANCE_NM, NondimensionalCoefficients
from nanopnp.physics.kernel import Context, KernelTerm
from nanopnp.physics.nernst_planck import ConcentrationVariables, StericForm
from nanopnp.physics.stabilisation import StabilisationModel
from nanopnp.physics.terms import Term

__all__ = [
    "COEFFICIENTS",
    "DIRICHLET_BULK",
    "LADDER_STRATEGY",
    "LADDER_TARGETS",
    "Field",
    "ModelBuilder",
    "ModelDeclaration",
    "ModelSolution",
    "PhysicsModel",
    "TransportModel",
]

ElementKind: TypeAlias = Literal["h1", "vector_h1", "number"]

COEFFICIENTS: tuple[str, ...] = ("fixed_charge", "solid_fraction", "surface_charge")

DIRICHLET_BULK = 1.0
"""The dimensionless concentration the solve imposes on ``cis`` and ``trans``: 1, bulk."""

LADDER_STRATEGY = "default_ladder"

LADDER_TARGETS: tuple[str, ...] = ("epnp-ns", "pnp-ns")


def _check_fixed_charge(fixed_charge: object) -> None:
    if not isinstance(fixed_charge, FixedCharge):
        raise TypeError(
            f"fixed_charge must be a FixedCharge (a density with the rule it is assembled "
            f"with, rule_order=None for NGSolve's estimate), got {type(fixed_charge).__name__}"
        )


def _reject_unknown(kwargs: Mapping[str, Option], where: str) -> None:
    if kwargs:
        raise TypeError(f"{where} got unexpected keyword(s) {', '.join(sorted(kwargs))}")


@dataclass(frozen=True)
class Field:
    """One solved field of a model.

    Parameters
    ----------
    domain
        Material-name regular expression the field lives on; None for the whole domain.
    """

    name: str
    element: ElementKind
    order: int
    domain: str | None = None


@dataclass
class ModelSolution:
    """A converged state and the record of how it was reached.

    Parameters
    ----------
    newton
        The convergence record, or None for a linear model.
    solid_fraction
        The solid fraction assembled with, or None for the sharp split.
    solid_fraction_gradient
        The gradient of ``solid_fraction``, where it was supplied with one.
    fixed_charge
        The fixed charge assembled with, or None; the force split reads it in the electrolyte.
    """

    model: PhysicsModel
    space: FESpace
    state: GridFunction
    newton: NewtonResult | None = None
    residual: AssembledForm | None = None
    wall_distance_nm: Expression = SATURATED_WALL_DISTANCE_NM
    solid_fraction: Expression | None = None
    solid_fraction_gradient: Expression | None = None
    fixed_charge: FixedCharge | None = None

    def solved(self, name: str) -> Expression:
        """Return one unknown of the solve by name; refuse one the model does not solve for.

        It is :meth:`component` except for the pressure of a model that splits it, whose unknown
        lacks the ions' osmotic part. A kernel context, a stored state and a warm start take it.
        """
        names = [f.name for f in self.model.fields]
        if name not in names:
            raise UnknownNameError(
                f"{self.model.name!r} has no field {name!r}. It solves {', '.join(names)}."
            )
        if len(names) == 1:
            return self.state
        return self.state.components[names.index(name)]

    def component(self, name: str) -> Expression:
        """Return one field of the solution by name, the pressure as the physical one."""
        value = self.solved(name)
        part = self._osmotic_pressure(name)
        return value if part is None else value + part[0]

    def gradient(self, name: str) -> Expression:
        """Return the gradient of :meth:`component`, which may be no solved function."""
        import ngsolve as ngs

        value = ngs.grad(self.solved(name))
        part = self._osmotic_pressure(name)
        return value if part is None else value + part[1]

    def concentration_gradient(self, species: str) -> Expression:
        """Return the gradient of :meth:`concentration`, whichever branch ran."""
        value = self.concentration(species)
        gradient = self.gradient(concentration_field_name(species))
        return value * gradient if cast("TransportModel", self.model).log_variables else gradient

    def _osmotic_pressure(self, name: str) -> tuple[Expression, Expression] | None:
        # The ions' part of the physical pressure and its gradient, where the unknown lacks it.
        if name != PRESSURE or not getattr(self.model, "splits_pressure", False):
            return None
        model = cast("TransportModel", self.model)
        part, gradient = model.osmotic_pressure({f.name: self.solved(f.name) for f in model.fields})
        # A field reads 0 off the domain it is solved on, and the part of no ion does not.
        fluid = self.space.mesh.MaterialCF({model.fluid: 1.0}, default=0.0)
        return fluid * part, fluid * gradient

    @property
    def potential(self) -> Expression:
        """Return the dimensionless potential ``phi~``."""
        return self.component(POTENTIAL)

    @property
    def velocity(self) -> Expression:
        """Return the dimensionless velocity ``u~``."""
        return self.component(VELOCITY)

    @property
    def pressure(self) -> Expression:
        """Return the dimensionless pressure ``p~``."""
        return self.component(PRESSURE)

    def concentration(self, species: str) -> Expression:
        """Return the dimensionless concentration ``c~_i`` of one species, whichever branch ran."""
        import ngsolve as ngs

        field = self.component(concentration_field_name(species))
        log_variables = getattr(self.model, "log_variables", None)
        if not isinstance(log_variables, bool):
            raise InvalidValueError(
                f"{self.model.name!r} states no concentration branch, so it is no transport "
                "model. The quantities are defined for a model that declares transport.",
                rule=("NUM-27", "NUM-28"),
            )
        return ngs.exp(field) if log_variables else field


@dataclass(frozen=True)
class ModelDeclaration:
    """What a registered model admits, readable without building it (section 5.4.3 NOTE).

    ``title`` is the model's name in words, such as ``Poisson-Boltzmann``; a model without one is
    shown by the name it is registered under.
    """

    options: tuple[str, ...]
    switches: Mapping[str, tuple[bool, ...]]
    solids: bool
    coefficients: tuple[str, ...] = ()
    wall_distance: bool = False
    strategies: tuple[str, ...] = ("none",)
    transport: bool = False
    reports_newton: bool = False
    unread: frozenset[str] = frozenset()
    kernel_terms: tuple[KernelTerm, ...] = ()
    title: str = ""

    @property
    def terms(self) -> tuple[Term, ...]:
        """Return the display records of :attr:`kernel_terms` in order, those with none left out."""
        return tuple(term.display for term in self.kernel_terms if term.display is not None)

    def __post_init__(self) -> None:
        object.__setattr__(
            self, "switches", {name: tuple(values) for name, values in self.switches.items()}
        )
        names = [record.name for record in SWITCHES]
        if sorted(self.switches) != sorted(names) or not all(self.switches.values()):
            raise InvalidValueError(
                f"A model declaration states the honoured values of every switch of "
                f"{listed(names)}. This one states {worded(dict(self.switches))}."
            )
        for term in self.terms:
            if term.correction is not None and term.correction in self.unread:
                raise InvalidValueError(
                    f"The term {term.name!r} is left out by {term.correction}, which this "
                    "declaration does not read."
                )
            unhonoured = [name for name in term.switches if True not in self.switches.get(name, ())]
            if unhonoured:
                raise InvalidValueError(
                    f"The term {term.name!r} is solved under {', '.join(unhonoured)}, which this "
                    "declaration never honours true. State the term without the switch, or drop "
                    "it."
                )
        unknown = sorted(set(self.coefficients) - set(COEFFICIENTS))
        if unknown:
            raise InvalidValueError(
                f"The coefficients {', '.join(unknown)} are not supplied coefficients. A model "
                f"can accept {', '.join(COEFFICIENTS)}."
            )


class PhysicsModel(Protocol):
    """One physics model, as section 5.4.3 requires it (FR-20)."""

    @property
    def name(self) -> str:
        """Registered name of the model."""
        ...

    @property
    def fields(self) -> tuple[Field, ...]:
        """The solved fields, in the order of the product space."""
        ...

    @property
    def species(self) -> tuple[str, ...]:
        """Names of the solved ionic species; empty for a model with one field."""
        ...

    @property
    def boundary_conditions(self) -> Mapping[str, Mapping[str, str]]:
        """The boundary-condition vocabulary, per field (PHY-09)."""
        ...

    @property
    def terms(self) -> tuple[KernelTerm, ...]:
        """The model's terms, its declaration's list."""
        ...

    @property
    def scales(self) -> Scales:
        """The NUM-09 scale set the state is solved in, on the mesh's nanometre unit."""
        ...

    @property
    def provenance(self) -> Mapping[str, Any]:
        """Everything a result manifest must record about the model (FR-25)."""
        ...

    def essential_boundaries(self, boundaries: CoupledBoundaries) -> Mapping[str, str]:
        """Return the boundary pattern of every essential condition, keyed by field."""
        ...

    def relative_permittivity(self, solution: ModelSolution) -> Expression | None:
        """Return ``eps~_r`` as the solve used it, or ``None`` if it carries none."""
        ...

    def space(self, mesh: Mesh, boundaries: CoupledBoundaries) -> FESpace:
        """Return the finite-element space the model is posed on."""
        ...

    def cold_state(
        self,
        mesh: Mesh,
        boundaries: CoupledBoundaries,
        *,
        initial_concentrations: Mapping[str, float] | None = None,
    ) -> GridFunction:
        """Return an admissible fresh state on this model's space."""
        ...

    def residual_form(self, space: FESpace, measures: Measures, **kwargs: Option) -> IntegralTerm:
        """Return the weak residual, written in the trial functions."""
        ...

    def solve(self, mesh: Mesh, measures: Measures, **kwargs: Option) -> ModelSolution:
        """Solve the model with its default strategy."""
        ...


class TransportModel(PhysicsModel, Protocol):
    """A model that solves ionic transport: the members used outside ``physics/``."""

    @property
    def electrolyte(self) -> Electrolyte:
        """Reference properties and the correction model per property."""
        ...

    @property
    def fluid(self) -> str:
        """Material pattern the transport and the flow are solved on."""
        ...

    @property
    def order(self) -> int:
        """Element order of ``phi`` and ``c_i``."""
        ...

    @property
    def flow(self) -> bool:
        """Whether the flow block is solved."""
        ...

    @property
    def migration(self) -> bool:
        """Whether each ion drifts in the electric field."""
        ...

    @property
    def variable_density(self) -> bool:
        """Whether continuity and inertia carry ``rho~`` (PHY-07)."""
        ...

    @property
    def inertia(self) -> bool:
        """Whether the convective momentum term is assembled."""
        ...

    @property
    def dielectric_gradient_forces(self) -> bool:
        """Whether the PHY-23 deviation is assembled."""
        ...

    @property
    def steric(self) -> bool:
        """Whether ``beta_i`` is active."""
        ...

    @property
    def steric_form(self) -> StericForm | None:
        """The registered form of ``beta_i``, or None when it is off."""
        ...

    @property
    def log_variables(self) -> bool:
        """Whether the NUM-02 log branch is solved."""
        ...

    @property
    def pressure_constraint(self) -> bool:
        """Whether a multiplier fixes the mean pressure."""
        ...

    @property
    def stabilisation_model(self) -> StabilisationModel:
        """The resolved stabilisation mode (NUM-11, NUM-13)."""
        ...

    def coefficients(
        self, variables: ConcentrationVariables, wall_distance_nm: Expression
    ) -> NondimensionalCoefficients:
        """Return the nondimensional material coefficients for a state."""
        ...

    def concentration_variables(
        self, functions: Mapping[str, Expression]
    ) -> ConcentrationVariables:
        """Return the NUM-02 concentration variables."""
        ...

    @property
    def undriven(self) -> bool:
        """Whether no term in force drives a current between equal reservoirs, at any bias."""
        ...

    @property
    def splits_pressure(self) -> bool:
        """Whether the solved pressure leaves out the ions' osmotic part."""
        ...

    def osmotic_pressure(
        self, functions: Mapping[str, Expression]
    ) -> tuple[Expression, Expression]:
        """Return the ions' osmotic part of ``p~`` and its gradient, from the solved fields."""
        ...

    def terms_in_force(self) -> tuple[KernelTerm, ...]:
        """Return the kernel terms the model assembles, in order."""
        ...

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
        """Return the kernel context of one assembly, bound to the terms in force."""
        ...

    def cell_peclet(
        self,
        state: GridFunction,
        measures: Measures,
        wall_distance_nm: Expression,
        *,
        solid_fraction: Expression | None = None,
        solid_fraction_gradient: Expression | None = None,
    ) -> dict[str, Expression]:
        """Return ``Pe_K`` per species (NUM-12)."""
        ...

    def packing(self, mesh: Mesh, state: GridFunction, measures: Measures) -> PackingFractionGate:
        """Return the gate on how densely a state packs its ions, its limit the model's own."""
        ...

    def permittivity(
        self,
        mesh: Mesh,
        coefficients: NondimensionalCoefficients,
        *,
        solid_fraction: Expression | None = None,
    ) -> Expression:
        """Return ``eps~_r`` over all of Omega at a state."""
        ...

    def solid_blend(
        self, mesh: Mesh, solid_fraction: Expression | None, gradient: Expression | None
    ) -> SolidBlend | None:
        """Return what PHY-23's terms need of the blend; None for the sharp split."""
        ...


ModelBuilder: TypeAlias = Callable[..., PhysicsModel]
