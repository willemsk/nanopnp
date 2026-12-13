"""Poisson's terms and slots: its contributions, the two screenings and the potential's slots."""

from __future__ import annotations

from nanopnp.core.errors import InvalidValueError
from nanopnp.core.typing import Expression, Mesh
from nanopnp.io.vocabulary import POTENTIAL
from nanopnp.physics.kernel import Context, Contribution, KernelTerm, Slot
from nanopnp.physics.terms import (
    LINEARISED_POISSON_BOLTZMANN,
    POISSON_ALONE,
    POISSON_BOLTZMANN,
    Term,
)

__all__ = [
    "PB",
    "PB_LINEAR",
    "POISSON",
    "boltzmann_charge",
    "dot_test_gradient",
    "fixed_charge",
    "linearised_charge",
    "mobile_charge",
    "permittivity_flux",
    "potential_slots",
    "surface_charge",
    "surface_charge_region",
    "times_test",
]


def times_test(total: Expression, context: Context) -> Expression:
    """Close a slot by the test function of its field."""
    return total * context.tests[context.require_field()]


def dot_test_gradient(total: Expression, context: Context) -> Expression:
    """Close a slot by the scalar product with the gradient of its field's test function."""
    return context.ops.dot(total, context.ops.grad(context.tests[context.require_field()]))


def permittivity_flux(context: Context) -> Expression:
    """Return ``eps~_r grad(phi~)``, the stiffness's flux; refuse a context lacking it."""
    permittivity = context.inputs.permittivity
    if permittivity is None:
        raise InvalidValueError(
            "Poisson's stiffness needs the permittivity among the inputs. A context built "
            "without the potential's test function holds none."
        )
    return permittivity * context.ops.grad(context.trial.functions[POTENTIAL])


def mobile_charge(context: Context) -> Expression:
    """Return the mobile ions' charge in the residual's sign, from the concentrations."""
    coefficients = context.trial.coefficients
    return -(coefficients.screening * coefficients.ionic_charge_density())


def fixed_charge(context: Context) -> Expression | None:
    """Return the fixed space charge in the residual's sign, or None where none is given."""
    charge = context.inputs.fixed_charge
    return None if charge is None else -charge.density


def surface_charge(context: Context) -> Expression | None:
    """Return the wall's surface charge in the residual's sign, or None where none is given."""
    charge = context.inputs.surface_charge
    # Poisson's boundary term stands on the right-hand side, so the residual takes it negated,
    # as it takes the fixed charge: flipped, a solve converges on the mirror field.
    return None if charge is None else -1.0 * charge


def _screening(context: Context) -> float:
    screening = context.inputs.screening
    if screening is None:
        raise InvalidValueError(
            "A Boltzmann screening needs lambda_D^-2 among the inputs, as inputs.screening."
        )
    return screening


def boltzmann_charge(context: Context) -> Expression:
    """Return ``lambda_D^-2 sinh(phi~)``, a symmetric unit salt's Boltzmann charge, negated."""
    return _screening(context) * context.ops.sinh(context.trial.functions[POTENTIAL])


def linearised_charge(context: Context) -> Expression:
    """Return ``lambda_D^-2 phi~``, the Boltzmann charge linearised, negated."""
    return _screening(context) * context.trial.functions[POTENTIAL]


def potential_slots(fixed_charge_rule: int | None, extra_order: int) -> tuple[Slot, ...]:
    """Return Poisson's four slots, each ``extra_order`` above the estimated rule.

    Parameters
    ----------
    fixed_charge_rule
        The fixed charge's own rule, which takes no bonus, or None for the estimated one.
    """
    return (
        Slot("poisson.stiffness", POTENTIAL, "omega", dot_test_gradient, extra_order=extra_order),
        Slot("poisson.mobile_charge", POTENTIAL, "fluid", times_test, extra_order=extra_order),
        Slot(
            "poisson.fixed_charge",
            POTENTIAL,
            "omega",
            times_test,
            rule_order=fixed_charge_rule,
            extra_order=0 if fixed_charge_rule is not None else extra_order,
        ),
        Slot(
            "poisson.surface_charge",
            POTENTIAL,
            "surface",
            times_test,
            kind="surface",
            extra_order=extra_order,
        ),
    )


def _single(record: Term, charge: Contribution, case: str) -> tuple[KernelTerm, ...]:
    contributions = (
        Contribution("poisson.stiffness", permittivity_flux),
        charge,
        Contribution("poisson.surface_charge", surface_charge),
    )
    return (KernelTerm(record.name, record.clause, record, contributions, verified_by=case),)


POISSON: tuple[KernelTerm, ...] = _single(
    POISSON_ALONE, Contribution("poisson.fixed_charge", fixed_charge), "VER-56"
)
"""``poisson``'s terms: the stiffness, the fixed charge and the surface charge."""

PB: tuple[KernelTerm, ...] = _single(
    POISSON_BOLTZMANN, Contribution("poisson.mobile_charge", boltzmann_charge), "VER-12"
)
"""``pb``'s terms: the stiffness, the Boltzmann charge and the surface charge."""

PB_LINEAR: tuple[KernelTerm, ...] = _single(
    LINEARISED_POISSON_BOLTZMANN, Contribution("poisson.mobile_charge", linearised_charge), "VER-13"
)
"""``pb-linear``'s terms: the stiffness, the linearised charge and the surface charge."""


def surface_charge_region(mesh: Mesh, boundary: str) -> Expression:
    """Return the boundary a prescribed surface charge is applied to.

    Parameters
    ----------
    boundary
        The boundary name or pattern the charge is applied to. A name matching nothing is
        refused: the term would vanish and the solve would converge on the uncharged answer.
    """
    region = mesh.Boundaries(boundary)
    if region.Mask().NumSet() == 0:
        carried = ", ".join(sorted(set(mesh.GetBoundaries())))
        raise InvalidValueError(
            f"surface_charge_boundary={boundary!r} matches no boundary of the mesh. The mesh "
            f"carries {carried}. A charge applied to nothing leaves the wall uncharged, and the "
            "solve converges.",
            rule=("NUM-06", "QR-12"),
        )
    return region
