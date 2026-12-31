"""How a case solves where its other settings decide: the ions' unknown, orders, continuity."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from nanopnp.io.switches import continuity_by_default, log_by_default

if TYPE_CHECKING:
    # The case hash reads this module, and the case's own package reads the case hash's.
    from nanopnp.io.case import CaseDocument

__all__ = [
    "CONCENTRATION_ORDER",
    "DEFAULT_ORDER",
    "DENSITY_CONTINUITY",
    "LOG_VARIABLES",
    "POTENTIAL_ORDER",
    "PRIMITIVE_ORDER",
    "UNKNOWN_KEYS",
    "Unknowns",
    "choose",
    "document_unknowns",
    "names_density_fit",
    "order_follows_rule",
]

LOG_VARIABLES = "numerics.log_variables"
POTENTIAL_ORDER = "numerics.elements.phi"
CONCENTRATION_ORDER = "numerics.elements.c"
DENSITY_CONTINUITY = "physics.density_continuity"
UNKNOWN_KEYS = (LOG_VARIABLES, POTENTIAL_ORDER, CONCENTRATION_ORDER, DENSITY_CONTINUITY)
"""The case paths whose unset value follows the case's other settings."""

DEFAULT_ORDER = "P2"
"""The element label an unset order of the potential or the ions reads as in most cases."""
PRIMITIVE_ORDER = "P3"
"""The label it reads as in a case that would solve for logarithms and refuses them."""


@dataclass(frozen=True)
class Unknowns:
    """The ions' unknown, the scalar fields' element labels and the flow's continuity.

    Parameters
    ----------
    log_variables
        Whether the case solves for the logarithm of each concentration.
    log_default
        What it does unless it says otherwise or refuses logarithms.
    density_continuity
        Whether the flow keeps its mass, by the density's transport in the continuity row.
    continuity_default
        What the flow keeps unless the case says otherwise.
    """

    log_variables: bool = False
    log_default: bool = False
    phi: str = DEFAULT_ORDER
    c: str = DEFAULT_ORDER
    density_continuity: bool = False
    continuity_default: bool = False

    def at(self, path: str) -> bool | str:
        """Return the value solved for at one of ``UNKNOWN_KEYS``."""
        if path == LOG_VARIABLES:
            return self.log_variables
        if path == DENSITY_CONTINUITY:
            return self.density_continuity
        return self.phi if path == POTENTIAL_ORDER else self.c


def names_density_fit(model: str, *, concentration: bool, wall: bool) -> bool:
    """Return whether a density correction names a model and applies a part of it.

    It is told from the text alone, so a model that holds neither fit counts as one.
    """
    return model != "none" and (concentration or wall)


def choose(  # noqa: PLR0913 - one argument for each value the rules read
    *,
    flow: bool,
    variable_density: bool,
    density_fit: bool,
    stabilisation: str,
    refuses_log: bool,
    log_variables: bool | None,
    phi: str | None,
    c: str | None,
    density_continuity: bool | None,
) -> Unknowns:
    """Return what a case solves for, from the four keys as it states them, None where unset.

    Parameters
    ----------
    density_fit
        Whether the model has the density continuity and a fit that moves the density applies.
    refuses_log
        Whether another setting of the case cannot be solved with logarithms.
    """
    default = log_by_default(flow=flow, stabilisation=stabilisation)
    unset = log_variables is None and phi is None and c is None
    mass = continuity_by_default(
        flow=flow, variable_density=variable_density, density_fit=density_fit
    )
    order = PRIMITIVE_ORDER if default and refuses_log and unset else DEFAULT_ORDER
    return Unknowns(
        log_variables=default and not refuses_log if log_variables is None else log_variables,
        log_default=default,
        phi=order if phi is None else phi,
        c=order if c is None else c,
        density_continuity=mass if density_continuity is None else density_continuity,
        continuity_default=mass,
    )


def document_unknowns(
    document: CaseDocument, *, refuses_log: bool = False, density_fit: bool | None = None
) -> Unknowns:
    """Return what a case solves for.

    Parameters
    ----------
    refuses_log
        Whether a setting besides the dielectric-gradient forces refuses logarithms. The
        document alone does not tell: it depends on the fit of the permittivity.
    density_fit
        Whether the model has the density continuity and a fit that moves the density applies;
        None tells it from the text of the case, by :func:`names_density_fit`.
    """
    numerics = document.numerics
    density = document.electrolyte.corrections.density
    if density_fit is None:
        density_fit = names_density_fit(
            density.model, concentration=density.concentration, wall=density.wall
        )
    return choose(
        flow=document.physics.flow,
        variable_density=document.physics.variable_density,
        density_fit=density_fit,
        stabilisation=numerics.stabilisation,
        refuses_log=refuses_log or document.physics.dielectric_gradient_forces,
        log_variables=numerics.log_variables,
        phi=numerics.elements.phi,
        c=numerics.elements.c,
        density_continuity=document.physics.density_continuity,
    )


def order_follows_rule(document: CaseDocument) -> bool:
    """Return whether an unset order of a case can read as another than the usual one.

    It is told from the document alone, so a force on an analyte counts whether or not a fit of
    the permittivity applies.
    """
    asked = "analyte_force" in document.outputs
    found = document_unknowns(document, refuses_log=asked)
    return DEFAULT_ORDER not in (found.phi, found.c)
