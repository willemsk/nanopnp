"""The case checks of unequal reservoirs and of the outputs that need them."""

from __future__ import annotations

from nanopnp.io.case import CaseDocument, CaseValidationError


def check_reservoirs(document: CaseDocument) -> None:
    """Refuse a trans reservoir equal to cis's, or beside an electrolyte with no ``Cl-``."""
    electrolyte = document.electrolyte
    trans = electrolyte.trans_concentration_M
    if trans is None:
        return
    if trans == electrolyte.concentration_M:
        raise CaseValidationError(
            f"electrolyte.trans_concentration_M is {trans!r}, equal to "
            "electrolyte.concentration_M. Equal reservoirs leave it unset, so the case keys "
            "as the validated model's (PHY-22).",
            case_paths=("electrolyte.trans_concentration_M", "electrolyte.concentration_M"),
        )
    names = [species.name for species in electrolyte.species]
    if "Cl-" not in names:
        raise CaseValidationError(
            f"electrolyte.trans_concentration_M is set beside species {names!r}, with no Cl-. "
            "The bias is applied between Ag/AgCl electrodes, whose potentials read the "
            "chloride concentration of each reservoir (PHY-09).",
            case_paths=("electrolyte.trans_concentration_M", "electrolyte.species"),
        )
