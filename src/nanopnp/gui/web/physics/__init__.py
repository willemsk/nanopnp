"""A physics model in the workbench: the study it is shown in, its case there, and its words.

What the workbench decides of a physics model without drawing it stands here, apart from the
Physics suite's side that serves it: the values it shows, why a field is held or hinted, a
refusal's lead, the status, a change of model and its *Undo*, and the drawings of its views.
"""

from __future__ import annotations

from nanopnp.gui.web.physics.chosen import _CHOSEN as _CHOSEN
from nanopnp.gui.web.physics.chosen import (
    CONCENTRATION,
    CORRECTIONS,
    ELEMENTS,
    MODEL,
    NAMES,
    ORDERS,
    PARAMETERS,
    PERMITTIVITIES,
    SPECIES,
    STERIC,
    Card,
    Chip,
    Chosen,
    corrections_in_force,
    corrections_listed,
    field_tex,
    forget_chosen,
    held_chosen,
    hold_chosen,
    move_chosen,
)
from nanopnp.gui.web.physics.chosen import _read as _read
from nanopnp.gui.web.physics.model import PhysicsModel

__all__ = [
    "CONCENTRATION",
    "CORRECTIONS",
    "ELEMENTS",
    "MODEL",
    "NAMES",
    "ORDERS",
    "PARAMETERS",
    "PERMITTIVITIES",
    "SPECIES",
    "STERIC",
    "Card",
    "Chip",
    "Chosen",
    "PhysicsModel",
    "corrections_in_force",
    "corrections_listed",
    "field_tex",
    "forget_chosen",
    "held_chosen",
    "hold_chosen",
    "move_chosen",
]
