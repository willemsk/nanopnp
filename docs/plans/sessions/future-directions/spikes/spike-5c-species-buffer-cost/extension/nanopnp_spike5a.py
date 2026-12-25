"""Spike 5a's models: v1's closures in one free-energy structure, as variants of ``epnp-ns``."""

from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING

from nanopnp.io.case import UnsupportedCaseSection
from nanopnp.io.vocabulary import POTENTIAL
from nanopnp.materials.fields import blend_gradient
from nanopnp.physics.kernel import FLUX, Contribution, KernelTerm
from nanopnp.physics.nernst_planck import excess_potential_gradient, state_gradient
from nanopnp.physics.terms import Term

if TYPE_CHECKING:
    from nanopnp import Registrar
    from nanopnp.core.typing import Expression
    from nanopnp.physics.coefficients import NondimensionalCoefficients
    from nanopnp.physics.kernel import Context, Side

BASE = "epnp-ns"

PROTOTYPE = "spike5a-c"
"""C: the relation exact on the mobility, the decrement, and the composition's force alone."""

SOLID_FORCE = "spike5a-cs"
"""C_S: C without the force that cancels the blend's solid parts."""

RELATION_ALONE = "spike5a-e"
"""E: v1 with the relation exact on the mobility, run with the dielectric switch off."""

ON_DIFFUSIVITY = "spike5a-cd"
"""C_D: C with the relation exact on the diffusivity instead."""

LOG_BRANCH = "spike5a-cl"
"""The log branch's C, its dielectric terms its own, run with the dielectric switch off."""

SWITCHED_OFF = "spike5a-c-off"
"""C with both its terms multiplied by zero, for the checks."""

WITHOUT_RELATION = "spike5a-c-no-relation"
"""C with the relation's term alone multiplied by zero, for the checks."""

DECREMENT = "Dielectric decrement"
"""The kernel's term of the decrement, in force only under the dielectric switch."""

_NERNST_PLANCK = "Nernst\N{EN DASH}Planck"


def _excess_mobility(coefficients: NondimensionalCoefficients, species: str) -> Expression:
    # In the solve's units mu~_i is mu_i V_T / D_0, which is mu_i R T of a molar mobility.
    return coefficients.mobility(species) - coefficients.diffusivity(species)


def _relation_on_mobility(strength: float) -> KernelTerm:
    def diffusive(context: Context) -> Expression:
        species = context.require_species()
        trial = context.trial
        excess = _excess_mobility(trial.coefficients, species)
        return strength * excess * trial.variables.gradients[species]

    def drift(context: Context, side: Side, species: str) -> Expression | None:
        gradient = None
        if context.steric is not None:
            gradient = context.steric(side.variables, side.coefficients, species)
        # The decrement's part belongs only beside the kernel's own decrement.
        if any(term.name == DECREMENT for term in context.terms):
            decrement = excess_potential_gradient(
                species,
                ops=context.ops,
                coefficients=side.coefficients,
                variables=side.variables,
                potential=side.functions[POTENTIAL],
                solid=context.inputs.solid,
            )
            gradient = decrement if gradient is None else gradient + decrement
        if gradient is None:
            return None
        return strength * _excess_mobility(side.coefficients, species) * gradient

    name = "Einstein relation on the mobility"
    return KernelTerm(
        name,
        "PHY-14",
        Term(
            name,
            "PHY-14",
            r"+ (\mu_i R T - D_i) \left( \nabla c_i + c_i \beta_i "
            r"+ \frac{c_i}{R T} \nabla \mu_i^{\mathrm{diel}} \right)",
            joins=_NERNST_PLANCK,
        ),
        (Contribution(FLUX, diffusive),),
        drift=drift,
        drift_text="(mu_i - D_i) (beta_i + grad(mu~_ex,i))",
    )


def _relation_on_diffusivity() -> KernelTerm:
    def drift(context: Context, side: Side, species: str) -> Expression:
        coefficients = side.coefficients
        valence = float(coefficients.electrolyte.ion(species).valence)
        field = context.ops.grad(side.functions[POTENTIAL])
        return -valence * _excess_mobility(coefficients, species) * field

    name = "Einstein relation on the diffusivity"
    return KernelTerm(
        name,
        "PHY-14",
        Term(
            name,
            "PHY-14",
            r"+ z_i F \left( \frac{D_i}{R T} - \mu_i \right) c_i \nabla \phi",
            joins=_NERNST_PLANCK,
        ),
        drift=drift,
        drift_text="z_i (D_i - mu_i) grad(phi~)",
    )


def _cancelled_solid_force(strength: float) -> KernelTerm:
    def force(context: Context, side: Side) -> Expression | None:
        solid = context.inputs.solid
        if side.coefficients.permittivity_reads_wall:
            raise UnsupportedCaseSection(
                "The permittivity has a wall fit. Its gradient in the wall distance is no part "
                "of the composition's force, and this term does not cancel it."
            )
        if solid is None:
            return None
        ops = context.ops
        field = ops.grad(side.functions[POTENTIAL])
        # The blend's gradient less the fluid's: what grad(chi) and grad(eps_p) carry.
        carried = blend_gradient(solid, side.coefficients.relative_permittivity(), None)
        return strength * 0.5 * ops.dot(field, field) * carried

    name = "Solid part of the dielectric force cancelled"
    return KernelTerm(
        name,
        "PHY-23",
        Term(
            name,
            "PHY-23",
            r"+ \tfrac{1}{2} \varepsilon_0 |\nabla \phi|^2 \left[ (\varepsilon_p - "
            r"\varepsilon_{r,f}) \nabla \chi + \chi \nabla \varepsilon_p \right]",
            joins="Body force",
        ),
        force=force,
    )


def _sensitivity(context: Context, side: Side, species: str) -> Expression:
    # In the log branch c~_i = exp(w_i), so d eps / d c_i is (d eps / d w_i) / c_i.
    variables = side.variables
    permittivity = side.coefficients.relative_permittivity()
    derivative = context.ops.derivative(permittivity, variables.variables[species])
    return derivative / variables.values[species] if variables.logarithmic else derivative


def _either_branch_decrement() -> KernelTerm:
    def drift(context: Context, side: Side, species: str) -> Expression:
        ops, coefficients = context.ops, side.coefficients
        sensitivity = _sensitivity(context, side, species)
        gradient = state_gradient(ops, sensitivity, coefficients, side.variables)
        potential = side.functions[POTENTIAL]
        field = ops.grad(potential)
        bracket = (
            2.0 * ops.apply(ops.hessian(potential), field) * sensitivity
            + ops.dot(field, field) * gradient
        )
        return -coefficients.mobility(species) / (2.0 * coefficients.screening) * bracket

    name = "Decrement in either branch"
    return KernelTerm(
        name,
        "PHY-23",
        Term(
            name,
            "PHY-23",
            r"+ \mu_i c_i \nabla \mu_i^{\mathrm{diel}}",
            joins=_NERNST_PLANCK,
            defines=(
                r"\mu_i^{\mathrm{diel}} = -\tfrac{1}{2} \varepsilon_0 |\nabla \phi|^2 "
                r"\frac{1}{c_i} \frac{\partial \varepsilon_r}{\partial \ln c_i}",
            ),
        ),
        drift=drift,
        drift_text="mu_i grad(mu~_ex,i)",
    )


def _either_branch_force() -> KernelTerm:
    def force(context: Context, side: Side) -> Expression:
        ops, coefficients = context.ops, side.coefficients
        permittivity = coefficients.relative_permittivity()
        field = ops.grad(side.functions[POTENTIAL])
        # The rule over the unknowns alone, so no wall distance enters.
        gradient = state_gradient(ops, permittivity, coefficients, side.variables, reads_wall=False)
        return -0.5 * ops.dot(field, field) * gradient

    name = "Composition force in either branch"
    return KernelTerm(
        name,
        "PHY-23",
        Term(
            name,
            "PHY-23",
            r"+ \sum_i \mu_i^{\mathrm{diel}} \nabla c_i",
            joins="Body force",
        ),
        force=force,
    )


def _models() -> dict[str, Callable[[], tuple[KernelTerm, ...]]]:
    return {
        PROTOTYPE: lambda: (_relation_on_mobility(1.0), _cancelled_solid_force(1.0)),
        SOLID_FORCE: lambda: (_relation_on_mobility(1.0),),
        RELATION_ALONE: lambda: (_relation_on_mobility(1.0),),
        ON_DIFFUSIVITY: lambda: (_relation_on_diffusivity(), _cancelled_solid_force(1.0)),
        LOG_BRANCH: lambda: (
            _relation_on_mobility(1.0),
            _either_branch_decrement(),
            _either_branch_force(),
        ),
        SWITCHED_OFF: lambda: (_relation_on_mobility(0.0), _cancelled_solid_force(0.0)),
        WITHOUT_RELATION: lambda: (_relation_on_mobility(0.0), _cancelled_solid_force(1.0)),
    }


def register(registrar: Registrar) -> None:
    """Register every model of the spike as a variant of ``epnp-ns``."""
    registrar.written_for(0)
    for name, terms in _models().items():
        registrar.variant(name, of=BASE, add=terms())
