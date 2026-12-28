"""The case checks of unequal reservoirs and of the outputs that need them."""

from __future__ import annotations

from nanopnp.core.errors import listed
from nanopnp.io.case import CaseDocument, CaseValidationError
from nanopnp.io.case_paths import value_at
from nanopnp.io.switches import SWITCHES, in_force
from nanopnp.physics.coupled import UNDRIVING
from nanopnp.physics.registry import declaration

REVERSAL_OUTPUTS = ("reversal_potential", "reversal_crossing")
"""The outputs that read a reversal potential, which equal reservoirs do not have."""


def check_reservoirs(document: CaseDocument) -> None:
    """Refuse a trans reservoir equal to cis's or beside no ``Cl-``, or a reversal beside none."""
    electrolyte = document.electrolyte
    trans = electrolyte.trans_concentration_M
    if trans is None:
        asked = [word for word in REVERSAL_OUTPUTS if word in document.outputs]
        if asked:
            raise CaseValidationError(
                f"The list outputs: asks for {', '.join(asked)}, the bias at which the current "
                "vanishes. With equal reservoirs it is zero by symmetry, and no search finds it. "
                "Set electrolyte.trans_concentration_M.",
                case_paths=("outputs", "electrolyte.trans_concentration_M"),
                rule=("FR-48",),
            )
        return
    if trans == electrolyte.concentration_M:
        raise CaseValidationError(
            f"electrolyte.trans_concentration_M is {trans!r}, equal to "
            "electrolyte.concentration_M. Equal reservoirs leave it unset, so the case keys "
            "as the validated model's.",
            case_paths=("electrolyte.trans_concentration_M", "electrolyte.concentration_M"),
            rule=("PHY-22",),
        )
    names = [species.name for species in electrolyte.species]
    if "Cl-" not in names:
        raise CaseValidationError(
            f"electrolyte.trans_concentration_M is set beside the species {listed(names)}, "
            "with no Cl-. "
            "The bias is applied between Ag/AgCl electrodes, whose potentials read the "
            "chloride concentration of each reservoir.",
            case_paths=("electrolyte.trans_concentration_M", "electrolyte.species"),
            rule=("PHY-09",),
        )


def check_reversal(document: CaseDocument) -> None:
    """Refuse a reversal where, without migration, no term makes the current follow the bias."""
    physics = document.physics
    asked = [word for word in REVERSAL_OUTPUTS if word in document.outputs]
    if physics.migration or not asked:
        return
    values = {record.name: bool(value_at(document, record.path)) for record in SWITCHES}
    terms = declaration(physics.model, physics.terms).kernel_terms
    if all(term.name in UNDRIVING for term in terms if in_force(term.name, values)):
        raise CaseValidationError(
            f"The list outputs: asks for {', '.join(asked)}, the bias at which the current "
            "vanishes, beside physics.migration: false. Without migration the electric field "
            "does not pull on the ions, and no bias brings the current between unequal "
            f"reservoirs to zero. Remove {', '.join(asked)} from outputs, or set "
            "physics.migration: true.",
            case_paths=("outputs", "physics.migration"),
            rule=("NUM-27",),
        )
