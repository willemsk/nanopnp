"""The change of model that *Undo* writes back, and the words and chips a model is shown by."""

from __future__ import annotations

import copy
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal, cast

import yaml

from nanopnp.core.documents import load_yaml
from nanopnp.gui.web.fields import FIELDS
from nanopnp.gui.web.screens import CORRECTED
from nanopnp.io import switches
from nanopnp.io.case_paths import UnknownCasePathError, read_default
from nanopnp.io.switches import PRIMITIVE_MODES, SWITCHES, Conflict, Switch, conflicts, switch
from nanopnp.io.unknowns import (
    CONCENTRATION_ORDER,
    DENSITY_CONTINUITY,
    LOG_VARIABLES,
    POTENTIAL_ORDER,
    PRIMITIVE_ORDER,
)

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.gui.web.look import Look
    from nanopnp.gui.web.physics.model import PhysicsModel
    from nanopnp.io.resolved import ResolvedCase


MODEL = "physics.model"
ORDERS = (POTENTIAL_ORDER, CONCENTRATION_ORDER)
"""The two element orders that must be equal: setting one sets the other."""
CONCENTRATION = "electrolyte.concentration_M"
SPECIES = "electrolyte.species"
PARAMETERS = "electrolyte.parameters"
PERMITTIVITIES = "physics.solid_permittivities"
VARIABLE_DENSITY = "physics.variable_density"
DENSITY_CORRECTION = "electrolyte.corrections.density.model"
NAMES = "physics.names"
CORRECTIONS = "electrolyte.corrections"
STERIC = (
    "electrolyte.corrections.steric.model",
    "electrolyte.corrections.steric.a_ion_nm",
    "electrolyte.corrections.steric.a_water_nm",
)
UNSET_CONCENTRATION = "Enter the concentration. It has no default. "
FIELD_WORDS = {
    "potential": "Electric potential",
    "velocity": "Flow velocity",
    "pressure": "Pressure",
}
"""What each field a model solves is, in words; an ion's concentration and current say their ion."""

FIXED_MODEL = "The terms of this model cannot be switched one by one."
"""Why no chip of a model of one field switches its term."""

# The change of model last made and the values it changed, by project and model, which Undo
# writes back; kept across the pages that show the change.
_CHOSEN: dict[tuple[Path, str], tuple[str, dict[str, Any]]] = {}


def held_chosen(root: Path) -> dict[str, object]:
    """Return a copy of each physics model's last change of model, which Undo writes back."""
    return {
        name: copy.deepcopy(held) for (where, name), held in list(_CHOSEN.items()) if where == root
    }


def hold_chosen(root: Path, states: Mapping[str, object | None]) -> None:
    """Set each named model's last change of model to a copy of one given; None forgets it."""
    for name, state in states.items():
        if state is None:
            _CHOSEN.pop((root, name), None)
        else:
            _CHOSEN[(root, name)] = copy.deepcopy(cast("tuple[str, dict[str, Any]]", state))


def move_chosen(root: Path, name: str, new: str | None) -> None:
    """Hold a physics model's last change of model under its new name, or with None forget it."""
    found = _CHOSEN.pop((root, name), None)
    if found is not None and new is not None:
        _CHOSEN[(root, new)] = found


def forget_chosen(root: Path) -> None:
    """Forget every last change of model held for a project."""
    # A copy: a read in another thread may hold a new model's change meanwhile.
    for key in [key for key in list(_CHOSEN) if key[0] == root]:
        _CHOSEN.pop(key, None)


@dataclass(frozen=True)
class Card:
    """What a refusal of the shown case says: its tone, its title and the field it names."""

    tone: Literal["error", "warning"]
    title: str
    path: str | None


@dataclass(frozen=True)
class Chosen:
    """A change of model just made: its title, and each value it changed, in words."""

    title: str
    lines: tuple[str, ...]


@dataclass(frozen=True)
class Chip:
    """What *Equations* shows of one term, and what pressing it does.

    Parameters
    ----------
    state
        ``"on"`` and ``"off"`` for a term that a press switches or leads from; ``"fixed"`` for
        one that nothing switches in this model.
    why
        Why the term is not in force, or why it cannot be switched; None while it is on.
    write
        The case path a press sets and the value it takes, or None.
    leads
        The case path of the field that a press leads to, or None.
    sets
        The case path of the switch that the chip is, whose reset and marks it draws; or None.
    drops
        Whether the write takes the term off a list that names it though the model cannot solve it.
    """

    name: str
    state: Literal["on", "off", "fixed"]
    why: str | None
    verified: bool
    write: tuple[str, bool | list[str] | None] | None = None
    leads: str | None = None
    sets: str | None = None
    drops: bool = False


ELEMENTS = {"h1": "Lagrange, scalar", "vector_h1": "Lagrange, vector"}
"""The words for each finite-element family a field takes."""


def corrections_listed(resolved: ResolvedCase) -> list[tuple[str, str | None]]:
    """Return each correction's name with its model and its parts in words, None where it is off."""
    corrections = resolved.document.electrolyte.corrections
    found: list[tuple[str, str | None]] = []
    for prop in CORRECTED:
        choice = getattr(corrections, prop)
        parts = [part for part, on in (("bulk", choice.concentration), ("wall", choice.wall)) if on]
        said = f"{choice.model}, {' and '.join(parts) or 'no part'}"
        found.append((prop.capitalize(), None if choice.model == "none" else said))
    steric = corrections.steric.model
    found.append(("Steric flux", None if steric == "none" else steric))
    return found


def corrections_in_force(resolved: ResolvedCase) -> list[str]:
    """Return each correction a resolved case applies, in words: its model and its parts."""
    return [f"{name}: {said}" for name, said in corrections_listed(resolved) if said is not None]


def field_tex(name: str) -> str:
    """Return a solved field's symbol in LaTeX: an ion's concentration takes its charge raised."""
    if name.startswith("c_"):
        ion = name.removeprefix("c_")
        base = ion.rstrip("+-")
        charge = ion[len(base) :]
        return rf"c_{{\mathrm{{{base}}}^{{{charge}}}}}" if charge else rf"c_{{\mathrm{{{base}}}}}"
    return {"potential": r"\phi", "velocity": r"\mathbf{u}", "pressure": "p"}.get(name, name)


def _default(path: str, stated: Callable[[str], object]) -> Any:  # noqa: ANN401 - of any type
    try:
        has_default, default = read_default(path, stated)
    except UnknownCasePathError:
        return None
    return default if has_default else None


def _correction_leaf(name: str) -> str:
    return f"electrolyte.corrections.{name}.model"


def _names(terms: tuple[str, ...] | None) -> list[str] | None:
    return None if terms is None else list(terms)


def _label(path: str) -> str:
    return FIELDS[path].label if path in FIELDS else path


def _conflict_on(record: Switch, model: PhysicsModel) -> Conflict | None:
    # The first relation of the records that refuses the switch on beside the others as shown. A
    # switch left unset reads what it would with this one on.
    values = {each.name: bool(model.shown(each.path, {record.path: True})) for each in SWITCHES}
    return next(
        (found for found in conflicts(values) if record.name in (found.switch, found.other)),
        None,
    )


def _other(record: Switch, conflict: Conflict) -> Switch:
    return switch(conflict.other if conflict.switch == record.name else conflict.switch)


def _conflict_text(record: Switch, conflict: Conflict) -> str:
    other = _other(record, conflict)
    state = "off" if conflict.kind == "requires" else "on"
    return f"With {_label(other.path).lower()} {state}, {_label(record.path).lower()} cannot be on."


def _ways_out(record: Switch, conflict: Conflict) -> str:
    # The two changes that each end a conflict: the ions' unknown goes with their orders, as the
    # refusal under this line says, and stands last.
    other = _other(record, conflict)
    turned = "on" if conflict.kind == "requires" else "off"
    ways = {
        each.path: f"turn {_label(each.path).lower()} {state}"
        for each, state in ((record, "off"), (other, turned))
    }
    if ways.get(LOG_VARIABLES, "").endswith("off"):
        ways[LOG_VARIABLES] = (
            f"{ways.pop(LOG_VARIABLES)} and set both element orders to {PRIMITIVE_ORDER}"
        )
    said = ", or ".join(ways.values())
    return f"{said[0].upper()}{said[1:]}."


def followed(path: str) -> bool:
    """Return whether an unset key follows a rule that is in force."""
    return path == DENSITY_CONTINUITY or switches.LOG_WHERE_FLOW


def _reason(path: str, value: object, read: Callable[[str], object]) -> str:
    # Why the ions' unknown, an order or the continuity reads as it does where nothing sets it.
    if not read("physics.flow"):
        return "without flow"
    if path == DENSITY_CONTINUITY:
        if value is True:
            return "with flow and Variable density on"
        if not read(VARIABLE_DENSITY):
            return "as Variable density is off"
        # A correction that names a model still applies nothing with both of its parts off.
        named = read(DENSITY_CORRECTION) != "none"
        return "as both parts of Density are off" if named else "as Density is none"
    if value is True:
        return "with flow"
    mode = str(read("numerics.stabilisation"))
    if mode in PRIMITIVE_MODES:
        return f"with {mode}"
    if read("physics.dielectric_gradient_forces"):
        return "with dielectric forces"
    return "with analyte force"


def _listed(items: list[str]) -> str:
    return items[0] if len(items) == 1 else f"{', '.join(items[:-1])} and {items[-1]}"


def _read(location: Path) -> dict[str, Any]:
    try:
        raw = load_yaml(location.read_text(encoding="utf-8"))
    except (OSError, ValueError, yaml.YAMLError):
        return {}
    return raw if isinstance(raw, dict) else {}


def _said(path: str, value: object, look: Look) -> str:
    if value is None:
        return "unset"
    if isinstance(value, bool):
        return "on" if value else "off"
    if isinstance(value, list):
        return ", ".join(str(each) for each in value)
    if isinstance(value, int | float) and path in FIELDS:
        value = look.converted(value, FIELDS[path].unit)
    return str(value)
