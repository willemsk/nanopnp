"""How a case solves its ions and its potential: the ions' unknown and the element orders."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from nanopnp.io.switches import log_by_default

if TYPE_CHECKING:
    # The case hash reads this module, and the case's own package reads the case hash's.
    from nanopnp.io.case import CaseDocument

__all__ = [
    "CONCENTRATION_ORDER",
    "DEFAULT_ORDER",
    "LOG_VARIABLES",
    "POTENTIAL_ORDER",
    "PRIMITIVE_ORDER",
    "UNKNOWN_KEYS",
    "Unknowns",
    "choose",
    "document_unknowns",
    "order_follows_rule",
]

LOG_VARIABLES = "numerics.log_variables"
POTENTIAL_ORDER = "numerics.elements.phi"
CONCENTRATION_ORDER = "numerics.elements.c"
UNKNOWN_KEYS = (LOG_VARIABLES, POTENTIAL_ORDER, CONCENTRATION_ORDER)
"""The case paths whose unset value follows the case's other settings."""

DEFAULT_ORDER = "P2"
"""The element label an unset order of the potential or the ions reads as in most cases."""
PRIMITIVE_ORDER = "P3"
"""The label it reads as in a case that would solve for logarithms and refuses them."""


@dataclass(frozen=True)
class Unknowns:
    """The ions' unknown and the element label of the potential and of the concentrations.

    Parameters
    ----------
    log_variables
        Whether the case solves for the logarithm of each concentration.
    log_default
        What it does unless it says otherwise or refuses logarithms.
    """

    log_variables: bool = False
    log_default: bool = False
    phi: str = DEFAULT_ORDER
    c: str = DEFAULT_ORDER

    def at(self, path: str) -> bool | str:
        """Return the value solved for at one of ``UNKNOWN_KEYS``."""
        if path == LOG_VARIABLES:
            return self.log_variables
        return self.phi if path == POTENTIAL_ORDER else self.c


def choose(
    *,
    flow: bool,
    stabilisation: str,
    refuses_log: bool,
    log_variables: bool | None,
    phi: str | None,
    c: str | None,
) -> Unknowns:
    """Return what a case solves for, from the three keys as it states them, None where unset.

    Parameters
    ----------
    refuses_log
        Whether another setting of the case cannot be solved with logarithms.
    """
    default = log_by_default(flow=flow, stabilisation=stabilisation)
    unset = log_variables is None and phi is None and c is None
    order = PRIMITIVE_ORDER if default and refuses_log and unset else DEFAULT_ORDER
    return Unknowns(
        log_variables=default and not refuses_log if log_variables is None else log_variables,
        log_default=default,
        phi=order if phi is None else phi,
        c=order if c is None else c,
    )


def document_unknowns(document: CaseDocument, *, refuses_log: bool = False) -> Unknowns:
    """Return what a case solves for.

    Parameters
    ----------
    refuses_log
        Whether a setting besides the dielectric-gradient forces refuses logarithms. The
        document alone does not tell: it depends on the fit of the permittivity.
    """
    numerics = document.numerics
    return choose(
        flow=document.physics.flow,
        stabilisation=numerics.stabilisation,
        refuses_log=refuses_log or document.physics.dielectric_gradient_forces,
        log_variables=numerics.log_variables,
        phi=numerics.elements.phi,
        c=numerics.elements.c,
    )


def order_follows_rule(document: CaseDocument) -> bool:
    """Return whether an unset order of a case can read as another than the usual one.

    It is told from the document alone, so a force on an analyte counts whether or not a fit of
    the permittivity applies.
    """
    asked = "analyte_force" in document.outputs
    found = document_unknowns(document, refuses_log=asked)
    return DEFAULT_ORDER not in (found.phi, found.c)
