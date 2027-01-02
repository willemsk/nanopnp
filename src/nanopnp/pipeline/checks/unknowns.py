"""What a case solves for, with the settings beside it that refuse the ions' logarithms."""

from __future__ import annotations

from dataclasses import replace
from functools import partial
from pathlib import Path

from nanopnp.core.errors import MissingFileError
from nanopnp.core.paths import names_a_path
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
from nanopnp.materials.models import applies_any, applies_part
from nanopnp.physics.coupled import BODY_FORCE
from nanopnp.physics.registry import MODELS, declaration

PRIMITIVE_IONS = (
    f"set {LOG_VARIABLES}: false, with {POTENTIAL_ORDER} and {CONCENTRATION_ORDER} at "
    f"{PRIMITIVE_ORDER}"
)
"""How a case that states logarithms, and cannot have them, says what to use instead."""


def _beside_the_case(model: str) -> bool:
    # Taken to hold a fit until resolution finds it against the case's folder: a file of that
    # name in the working directory is another one.
    return names_a_path(model) and not Path(model).is_absolute()


def fitted_permittivity(document: CaseDocument) -> list[str]:
    """Return the case path of each part of a permittivity fit that the case applies."""
    permittivity = document.electrolyte.corrections.permittivity
    unread = declaration(document.physics.model).unread
    found = []
    for part in ("concentration", "wall"):
        path = f"electrolyte.corrections.permittivity.{part}"
        if path in unread or not getattr(permittivity, part):
            continue
        if _beside_the_case(permittivity.model):
            applied = True
        else:
            try:
                applied = applies_part(permittivity.model, "permittivity", part)
            except MissingFileError:
                applied = True
        if applied:
            found.append(path)
    return found


def fitted_density(document: CaseDocument) -> bool:
    """Return whether the model admits the density continuity and a fit moves the density."""
    if document.physics.model not in MODELS.names():
        return False  # refused by name elsewhere
    declared = declaration(document.physics.model)
    if True not in declared.switches["density_continuity"]:
        return False
    density = document.electrolyte.corrections.density
    asked = {
        part: getattr(density, part)
        and f"electrolyte.corrections.density.{part}" not in declared.unread
        for part in ("concentration", "wall")
    }
    if _beside_the_case(density.model):
        return any(asked.values())
    try:
        return applies_any(density.model, "density", **asked)
    except MissingFileError:
        return any(asked.values())


def case_unknowns(document: CaseDocument) -> Unknowns:
    """Return what a case solves for: the ions' unknown, the orders and the flow's continuity."""
    forced = "analyte_force" in document.outputs and bool(fitted_permittivity(document))
    return document_unknowns(document, refuses_log=forced, density_fit=fitted_density(document))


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

    Two cases that differ in either share no state, even where their fields and orders agree. What
    the flow keeps is left out: it changes the equation and no unknown, so a state crosses it.
    """
    terms = document.physics.terms
    unknowns = replace(case_unknowns(document), density_continuity=False, continuity_default=False)
    return unknowns, terms is None or BODY_FORCE in terms


def switch_values(document: CaseDocument) -> dict[str, bool]:
    """Return the value of each switch record as the case solves it, by its name."""
    solved = case_unknowns(document)
    return {
        record.name: bool(
            solved.at(record.path) if record.by_rule else value_at(document, record.path)
        )
        for record in SWITCHES
    }
