"""The flow equations' terms."""

from __future__ import annotations

from typing import TYPE_CHECKING

from nanopnp.core.typing import Expression
from nanopnp.io.case import UnsupportedCaseSection
from nanopnp.io.vocabulary import POTENTIAL, PRESSURE, PRESSURE_MEAN, VELOCITY
from nanopnp.materials.fields import SolidBlend, blend_gradient
from nanopnp.physics.coefficients import NondimensionalCoefficients
from nanopnp.physics.nernst_planck import ConcentrationVariables, state_gradient
from nanopnp.physics.operators import Operators, divergence, hoop, strain

if TYPE_CHECKING:
    from nanopnp.physics.kernel import Context, Side

__all__ = [
    "DENSITY_CONTINUITY",
    "continuity",
    "density_continuity",
    "density_transport",
    "dielectric_force",
    "hoop_stress",
    "inertia_force",
    "ionic_force",
    "osmotic_gradient",
    "osmotic_part",
    "permittivity_gradient",
    "pore_charge_force",
    "pressure",
    "pressure_constraint",
    "viscous_stress",
]

DENSITY_CONTINUITY = "Density continuity"
"""The name of the term that adds :func:`density_continuity` to the continuity row."""


def viscous_stress(context: Context) -> Expression:
    """Return the in-plane viscous stress ``2 eta~ eps(u~)``."""
    trial = context.trial
    return 2.0 * trial.coefficients.viscosity() * strain(context.ops, trial.functions[VELOCITY])


def hoop_stress(context: Context) -> Expression | None:
    """Return the hoop stress ``2 eta~ u~_r / r``; None without a radial direction."""
    trial = context.trial
    part = hoop(context.ops, context.geometry, trial.functions[VELOCITY])
    return None if part is None else 2.0 * trial.coefficients.viscosity() * part


def pressure(context: Context) -> Expression:
    """Return the pressure's part of the stress against the test's divergence, ``-p~``."""
    return -context.trial.functions[PRESSURE]


def osmotic_part(side: Side) -> Expression:
    """Return the ions' osmotic part of the pressure, ``S sum_i (c~_i - 1)``."""
    values = list(side.variables.values.values())
    total = values[0] - 1.0
    for value in values[1:]:
        total = total + (value - 1.0)
    return side.coefficients.screening * total


def osmotic_gradient(side: Side) -> Expression:
    """Return the gradient of the ions' osmotic part, ``S sum_i grad(c~_i)``."""
    gradients = list(side.variables.gradients.values())
    total = gradients[0]
    for gradient in gradients[1:]:
        total = total + gradient
    return side.coefficients.screening * total


def continuity(context: Context) -> Expression:
    """Return the continuity residual ``rho~ div(u~)``, the density held at 1 where it is None."""
    trial = context.trial
    rate = divergence(context.ops, context.geometry, trial.functions[VELOCITY])
    return rate if trial.density is None else trial.density * rate


def density_transport(context: Context, side: Side) -> Expression | None:
    """Return ``u~ . grad(rho~)`` on ``side``; None for a constant density."""
    density = side.density
    # A density that no fit moves is a number: its gradient is zero.
    if density is None or isinstance(density, int | float):
        return None
    coefficients = side.coefficients
    gradient = state_gradient(
        context.ops,
        density,
        coefficients,
        side.variables,
        reads_wall=coefficients.density_reads_wall,
    )
    return context.ops.dot(side.functions[VELOCITY], gradient)


def density_continuity(context: Context) -> Expression | None:
    """Return the density continuity residual, :func:`density_transport` on the trial side."""
    return density_transport(context, context.trial)


def inertia_force(context: Context, side: Side) -> Expression:
    """Return the inertia as a force density, ``-Re rho~ (grad u~) u~``."""
    velocity = side.functions[VELOCITY]
    density = 1.0 if side.density is None else side.density
    convective = context.ops.apply(context.ops.grad(velocity), velocity)
    return -(side.coefficients.reynolds * density * convective)


def ionic_force(context: Context, side: Side) -> Expression:
    """Return the ionic body force density ``-S (sum_i z_i c~_i) grad(phi~)``."""
    coefficients = side.coefficients
    field = context.ops.grad(side.functions[POTENTIAL])
    return -(coefficients.screening * coefficients.ionic_charge_density()) * field


def pore_charge_force(context: Context, side: Side) -> Expression | None:
    """Return the force density on the fixed charge ``-rho~_pore grad(phi~)``; None without one."""
    charge = context.inputs.fixed_charge
    if charge is None:
        return None
    return -charge.density * context.ops.grad(side.functions[POTENTIAL])


def dielectric_force(context: Context, side: Side) -> Expression | None:
    """Return the dielectric force density ``-1/2 |grad phi~|^2 grad(eps~_r)``; None where zero."""
    gradient = permittivity_gradient(
        context.ops, side.coefficients, side.variables, solid=context.inputs.solid
    )
    if gradient is None:
        return None
    field = context.ops.grad(side.functions[POTENTIAL])
    return -0.5 * context.ops.dot(field, field) * gradient


def pressure_constraint(context: Context) -> Expression:
    """Return ``p~ q_lambda + lambda q``, the saddle-point form of a prescribed mean pressure."""
    trial, tests = context.trial.functions, context.tests
    return trial[PRESSURE] * tests[PRESSURE_MEAN] + trial[PRESSURE_MEAN] * tests[PRESSURE]


def permittivity_gradient(
    ops: Operators,
    coefficients: NondimensionalCoefficients,
    variables: ConcentrationVariables,
    *,
    solid: SolidBlend | None = None,
) -> Expression | None:
    """Return ``grad(eps~_r)`` in the electrolyte, by the chain rule in ``c~_i`` and ``d``.

    Parameters
    ----------
    solid
        The blend's solid side where a solid fraction is supplied; None for the sharp split,
        under which ``eps~_r`` is the fluid's own in the electrolyte.

    Returns
    -------
    Expression or None
        None where the gradient is zero: no fit moves ``eps_r,f`` and no blend is supplied.
    """
    fluid = coefficients.relative_permittivity()
    total: Expression | None
    if not coefficients.permittivity_varies:
        total = None
    elif variables.logarithmic:
        raise UnsupportedCaseSection(
            "The dielectric-gradient body force is not implemented for the log branch. "
            "There, d(eps~_r)/d(c~_i) comes back as the derivative in w_i.",
            rule=("NUM-02",),
        )
    else:
        total = state_gradient(ops, fluid, coefficients, variables)
    if solid is None:
        return total
    return blend_gradient(solid, fluid, total)
