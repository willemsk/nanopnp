"""What a case solves for, with the settings beside it that refuse the ions' logarithms."""

from __future__ import annotations

from functools import partial

from nanopnp.core.errors import MissingFileError
from nanopnp.io.case import CaseDocument, FieldValue
from nanopnp.io.case_paths import read_default, value_at
from nanopnp.io.switches import SWITCHES
from nanopnp.io.unknowns import (
    CONCENTRATION_ORDER,
    LOG_VARIABLES,
    POTENTIAL_ORDER,
    PRIMITIVE_ORDER,
    UNKNOWN_KEYS,
    Unknowns,
    document_unknowns,
)
from nanopnp.materials.models import applies_part
from nanopnp.physics.coupled import BODY_FORCE
from nanopnp.physics.registry import declaration

PRIMITIVE_IONS = (
    f"set {LOG_VARIABLES}: false, with {POTENTIAL_ORDER} and {CONCENTRATION_ORDER} at "
    f"{PRIMITIVE_ORDER}"
)
"""How a case that states logarithms, and cannot have them, says what to use instead."""


def fitted_permittivity(document: CaseDocument) -> list[str]:
    """Return the case path of each part of a permittivity fit that the case applies."""
    permittivity = document.electrolyte.corrections.permittivity
    unread = declaration(document.physics.model).unread
    found = []
    for part in ("concentration", "wall"):
        path = f"electrolyte.corrections.permittivity.{part}"
        if path in unread or not getattr(permittivity, part):
            continue
        try:
            applied = applies_part(permittivity.model, "permittivity", part)
        except MissingFileError:
            # A file is found against the case's folder, which resolution knows and a document
            # does not: until then it is taken to hold a fit.
            applied = True
        if applied:
            found.append(path)
    return found


def case_unknowns(document: CaseDocument) -> Unknowns:
    """Return what a case solves for: the ions' unknown and the order of each scalar field."""
    forced = "analyte_force" in document.outputs and bool(fitted_permittivity(document))
    return document_unknowns(document, refuses_log=forced)


def default_run(document: CaseDocument, path: str) -> tuple[bool, FieldValue]:
    """Return whether a key has a default, and what a case that leaves it unset runs with there.

    Unlike :func:`~nanopnp.io.case_paths.read_default`, it counts a force on an analyte beside a
    fit of the permittivity.
    """
    if path in UNKNOWN_KEYS and value_at(document, path) is None:
        return True, case_unknowns(document).at(path)
    return read_default(path, partial(value_at, document))


def solved_for(document: CaseDocument) -> tuple[Unknowns, bool]:
    """Return a case's unknowns and whether its terms leave the ions' part out of the pressure.

    Two cases that differ in either share no state, even where their fields and orders agree.
    """
    terms = document.physics.terms
    return case_unknowns(document), terms is None or BODY_FORCE in terms


def switch_values(document: CaseDocument) -> dict[str, bool]:
    """Return the value of each switch record as the case solves it, by its name."""
    values = {record.name: bool(value_at(document, record.path)) for record in SWITCHES}
    solved = next(record for record in SWITCHES if record.path == LOG_VARIABLES)
    return {**values, solved.name: case_unknowns(document).log_variables}
