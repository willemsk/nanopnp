"""Poisson-Boltzmann, linear and nonlinear (PHY-21, PHY-24, FR-19)."""

from __future__ import annotations

import logging
from collections.abc import Sequence

from nanopnp.core.errors import InvalidValueError
from nanopnp.core.scaling import REFERENCE_PERMITTIVITY, debye_length_nm
from nanopnp.core.typing import Expression, FESpace, GridFunction, IntegralTerm, Mesh
from nanopnp.io.vocabulary import POTENTIAL
from nanopnp.numerics.gates import FieldSampler, PotentialIncrementGate
from nanopnp.numerics.linear import DEFAULT_SOLVER, solve_step
from nanopnp.numerics.measures import Measures
from nanopnp.numerics.newton import (
    DEFAULT_SETTINGS,
    NewtonResult,
    NewtonSettings,
    damped_newton,
)
from nanopnp.physics.backend import NGSOLVE_OPERATORS, geometry_of
from nanopnp.physics.kernel import Context, Inputs, KernelTerm, Side, compose
from nanopnp.physics.poisson import PB, PB_LINEAR, potential_slots, surface_charge_region
from nanopnp.physics.spaces import set_boundary_values
from nanopnp.physics.stabilisation import create as create_stabilisation

__all__ = [
    "ELECTROLYTE_PERMITTIVITY",
    "debye_length_nm",
    "potential_context",
    "screened_residual",
    "solve_pb_recorded",
]

logger = logging.getLogger(__name__)

# eps_r,f0 after Gavish 2016, knowledge/01-physics-epnpns/03-the-corrections.md; held once in
# core.scaling.
ELECTROLYTE_PERMITTIVITY = REFERENCE_PERMITTIVITY


def potential_context(
    space: FESpace, measures: Measures, inputs: Inputs, *, fluid: Expression | None = None
) -> Context:
    """Return the kernel context of a model that solves the potential alone.

    Parameters
    ----------
    fluid
        The region the mobile charge is posed on; None takes every material.
    """
    trial, test = space.TnT()
    side = Side(functions={POTENTIAL: trial})
    return Context(
        ops=NGSOLVE_OPERATORS,
        geometry=geometry_of(space.mesh, measures),
        measures=measures,
        fluid=space.mesh.Materials(".*") if fluid is None else fluid,
        trial=side,
        lagged=side,
        tests={POTENTIAL: test},
        inputs=inputs,
        steric=None,
        stabilisation=create_stabilisation("none"),
    )


def screened_residual(
    space: FESpace,
    measures: Measures,
    terms: Sequence[KernelTerm],
    *,
    debye_length_nm: float,
    ions: Expression | None = None,
    surface_charge: Expression | None = None,
    surface_region: Expression | None = None,
) -> IntegralTerm:
    """Return a screened model's residual, composed from ``terms``, in the trial function.

    Parameters
    ----------
    ions
        The region the screening is posed on; None takes every material.
    surface_charge, surface_region
        A dimensionless surface charge and the boundary carrying it.
    """
    inputs = Inputs(
        permittivity=1.0,
        surface_charge=surface_charge,
        surface_region=surface_region,
        screening=1.0 / debye_length_nm**2,
    )
    context = potential_context(space, measures, inputs, fluid=ions)
    return compose(terms, potential_slots(None, 0), context)


def solve_pb_recorded(  # noqa: PLR0913
    mesh: Mesh,
    measures: Measures,
    *,
    debye_length_nm: float,
    dirichlet: str,
    boundary_values: Expression,
    ions: str | None = None,
    surface_charge: float = 0.0,
    surface_charge_boundary: str = "wall",
    nonlinear: bool = True,
    order: int = 2,
    solver: str = DEFAULT_SOLVER,
    settings: NewtonSettings = DEFAULT_SETTINGS,
    initial: GridFunction | None = None,
    terms: Sequence[KernelTerm] | None = None,
) -> tuple[GridFunction, NewtonResult | None]:
    """Solve Poisson-Boltzmann, returning the potential and its convergence record.

    Parameters
    ----------
    terms
        The terms assembled; None takes Poisson-Boltzmann's or its linearisation's by
        ``nonlinear``.
    """
    import ngsolve as ngs

    if measures.element_order != order:
        raise InvalidValueError(
            f"measures.element_order is {measures.element_order}, but the space is order {order}. "
            "The quadrature bonus is computed from the element order. A mismatch "
            "under-integrates the forms that the bonus protects.",
            rule=("NUM-07",),
        )

    if not nonlinear and terms is not None and tuple(terms) != PB_LINEAR:
        raise InvalidValueError(
            "Under nonlinear=False the solver takes one undamped step, which is the solution "
            "only of the linearised list PB_LINEAR. Solve another list by damped Newton, "
            "nonlinear=True."
        )

    space = ngs.H1(mesh, order=order, dirichlet=dirichlet)
    potential = ngs.GridFunction(space, name="phi_tilde")
    if initial is not None:
        potential.vec.data = initial.vec
    # ``Set(..., definedon=)`` zeroes everything outside the region, so the
    # essential data is written through the same projector split the coupled
    # model uses; on a cold start the interior is zero either way.
    set_boundary_values(potential, boundary_values, mesh.Boundaries(dirichlet))

    region = None if ions is None else mesh.Materials(ions)
    if region is not None and region.Mask().NumSet() == 0:
        raise InvalidValueError(
            f"ions={ions!r} matches no material of the mesh. The mesh carries "
            f"{', '.join(sorted(set(mesh.GetMaterials())))}. A screening term restricted to "
            "nothing solves Laplace's equation and converges."
        )
    charge = None if surface_charge == 0.0 else ngs.CF(surface_charge)
    residual = ngs.BilinearForm(space)
    residual += screened_residual(
        space,
        measures,
        (PB if nonlinear else PB_LINEAR) if terms is None else terms,
        debye_length_nm=debye_length_nm,
        ions=region,
        surface_charge=charge,
        surface_region=None
        if charge is None
        else surface_charge_region(mesh, surface_charge_boundary),
    )
    if not nonlinear:
        solve_step(residual, potential, solver=solver)
        return potential, None

    increment = ngs.GridFunction(space, name="delta_phi_tilde")
    sampler = FieldSampler.shared(mesh, coordinates=measures.coordinate_names)
    result = damped_newton(
        residual,
        potential,
        settings=settings,
        solver=solver,
        increment=increment,
        increment_gates=[PotentialIncrementGate(sampler, increment)],
    )
    logger.debug("nonlinear Poisson-Boltzmann converged: %s", result.summary())
    return potential, result
