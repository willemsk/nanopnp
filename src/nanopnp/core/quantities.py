"""The catalogue of units by key suffix, their display units and the solved fields' quantities."""

from __future__ import annotations

import re
from collections.abc import Iterable
from dataclasses import dataclass
from typing import Literal

from nanopnp.core.constants import ELEMENTARY_CHARGE

__all__ = [
    "BY_ION",
    "DISPLAY",
    "FIELDS",
    "LISTED_WHOLE",
    "RECORDED",
    "SI",
    "UNITS",
    "Display",
    "Domain",
    "Quantity",
    "Unit",
    "in_order",
    "in_si",
    "ion_label",
    "plain",
    "quantity",
    "recorded_name",
    "shown",
    "unit_of",
]

Domain = Literal["whole", "fluid", "run"]
"""Where a quantity lives: the whole domain, the fluid, or wherever the run's own model puts it."""


@dataclass(frozen=True)
class Display:
    """A quantity's display unit; ``value_display = value_SI * per_SI``."""

    unit: str
    per_SI: float


DISPLAY: dict[str, Display] = {
    "length": Display("nm", 1e9),
    "concentration": Display("M", 1e-3),
    "potential": Display("mV", 1e3),
    "velocity": Display("µm/s", 1e6),
    "pressure": Display("Pa", 1.0),
    "charge_density": Display("C/m³", 1.0),
    "density": Display("1", 1.0),
    "current": Display("nA", 1e9),
    "conductance": Display("nS", 1e9),
    "flow": Display("µm³/s", 1e18),
    "flow_per_volt": Display("µm³/(V s)", 1e18),
    "force": Display("pN", 1e12),
}
"""Every display unit of a figure or a table, by kind of quantity."""

SI: dict[str, tuple[str, float]] = {
    # 1 M is 1 mol/L, and 1 m³ holds 1000 L: the inverse of the display factor above. A user's
    # variable may declare a concentration with a prefix, or per litre.
    **{
        f"{prefix}{molar}": ("mol/m³", 10.0 ** (3 + power))
        for prefix, power in (("", 0), ("m", -3), ("µ", -6), ("n", -9), ("p", -12))
        for molar in ("M", "mol/l")
    },
    # The elementary charge, exact in the 2019 SI (core/constants.py).
    "e": ("C", ELEMENTARY_CHARGE),
    # 1 m³ holds 10²⁷ nm³.
    "e/nm³": ("C/m³", ELEMENTARY_CHARGE * 1e27),
}
"""The SI unit and the factor into it, by the symbol of each shown unit that is not SI."""


@dataclass(frozen=True)
class Unit:
    """The unit a key's suffix names.

    Parameters
    ----------
    symbol
        The unit as a reader sees it, ``mol/m³``.
    pint
        The unit as pint parses it, ``mole / meter ** 3``.
    kind
        The key of :data:`DISPLAY` that shows a value of this unit; ``None`` shows it as written.
    """

    suffix: str
    symbol: str
    pint: str
    kind: str | None


UNITS: dict[str, Unit] = {
    unit.suffix: unit
    for unit in (
        Unit("_mol_m3", "mol/m³", "mole / meter ** 3", "concentration"),
        Unit("_C_m3", "C/m³", "coulomb / meter ** 3", "charge_density"),
        Unit("_C_m2", "C/m²", "coulomb / meter ** 2", None),
        Unit("_A_m2", "A/m²", "ampere / meter ** 2", None),
        Unit("_m3_s", "m³/s", "meter ** 3 / second", "flow"),
        Unit("_m3_Vs", "m³/(V s)", "meter ** 3 / volt / second", "flow_per_volt"),
        Unit("_m_s", "m/s", "meter / second", "velocity"),
        Unit("_Pa", "Pa", "pascal", "pressure"),
        Unit("_nm3", "nm³", "nanometer ** 3", None),
        Unit("_nm", "nm", "nanometer", "length"),
        Unit("_ns", "ns", "nanosecond", None),
        Unit("_V", "V", "volt", "potential"),
        Unit("_A", "A", "ampere", "current"),
        Unit("_S", "S", "siemens", "conductance"),
        Unit("_N", "N", "newton", "force"),
        Unit("_M", "M", "molar", "concentration"),
        Unit("_K", "K", "kelvin", None),
        Unit("_e", "e", "elementary_charge", None),
    )
}
"""Every unit a key may name by its suffix, by suffix."""

BY_ION = frozenset({"currents_A", "pore_concentrations_M"})
"""The recorded keys whose value is a number for each ion, by the ion's name."""

RECORDED: dict[str, str] = {
    "pore_charge_e": "ion charge in pore",
    "pore_wall_charge_e": "ion charge near wall",
    "pore_bulk_charge_e": "ion charge away from wall",
    "pore_wall_layer_nm3": "wall layer volume",
    "pore_concentrations_M": "mean {ion} concentration in pore",
    "pore_potential_peak_V": "largest peak or well in pore potential",
    "pore_potential_peak_z_nm": "z of largest peak or well",
}
"""The name of each recorded key whose own words read poorly; ``{ion}`` is the ion's of an entry."""

_ION_CHARGE = ("pore_charge_e", "pore_wall_charge_e", "pore_bulk_charge_e")

LISTED_WHOLE = 8
"""The longest list that a printed line or a table's cell writes out; a longer one is counted."""

_LONGEST_FIRST: tuple[Unit, ...] = tuple(
    sorted(UNITS.values(), key=lambda unit: len(unit.suffix), reverse=True)
)


def unit_of(key: str) -> Unit | None:
    """Return the unit a key names by its longest matching suffix; ``None`` where it names none."""
    return next((unit for unit in _LONGEST_FIRST if key.endswith(unit.suffix)), None)


def shown(unit: Unit) -> tuple[str, float]:
    """Return the unit a value of ``unit`` is shown in and the factor that converts it there."""
    if unit.kind is None or DISPLAY[unit.kind].unit == unit.symbol:
        return unit.symbol, 1.0
    display = DISPLAY[unit.kind]
    return display.unit, display.per_SI


def in_si(symbol: str) -> tuple[str, float] | None:
    """Return the SI unit of a unit that is not SI and the factor into it.

    None for a unit that is SI already, with a prefix or without one, and for one not known.
    """
    return SI.get(symbol)


def plain(symbol: str) -> str:
    """Return a unit's symbol in ASCII powers, ``mol/m^3`` for ``mol/m³``."""
    return symbol.replace("³", "^3").replace("²", "^2")


@dataclass(frozen=True)
class Quantity:
    """A quantity a run holds, as a reader names it.

    Parameters
    ----------
    key
        The key the run stores it under, ``u_m_s``.
    component
        The component of a vector key, or ``None`` for the whole value.
    alias
        The short name a field panel also takes, ``u_r``, or ``None``.
    """

    key: str
    component: int | None
    label: str
    alias: str | None
    domain: Domain
    unit: Unit | None


FIELDS: tuple[Quantity, ...] = (
    Quantity("phi_V", None, "potential φ", "potential", "whole", UNITS["_V"]),
    Quantity("u_m_s", 0, "radial velocity u_r", "u_r", "fluid", UNITS["_m_s"]),
    Quantity("u_m_s", 1, "axial velocity u_z", "u_z", "fluid", UNITS["_m_s"]),
    Quantity("p_Pa", None, "pressure p", None, "fluid", UNITS["_Pa"]),
)
"""The shipped models' solved fields but the concentrations, one row per scalar a reader names."""

_CONCENTRATION = ("c_", "_mol_m3")

_RAISED = str.maketrans("0123456789+-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻")
_CHARGE = re.compile(r"\d?[+-]+$")


def ion_label(name: str) -> str:
    """Return an ion's name with its trailing charge raised: ``Na⁺`` for ``Na+``, ``Ca²⁺``.

    The charge is one digit at most and its signs, so ``SO42-`` reads ``SO4²⁻``; a name with no
    trailing sign is returned as it is.
    """
    charge = _CHARGE.search(name)
    if charge is None or charge.start() == 0:
        return name
    return name[: charge.start()] + charge.group(0).translate(_RAISED)


def quantity(name: str) -> Quantity:
    """Return the quantity a key or an alias names.

    A solved field's key or alias gives its row of :data:`FIELDS`; ``c_<s>_mol_m3`` is the
    concentration of ``<s>`` on the fluid; any other key is labelled by itself, its unit read from
    its suffix, on the run's own domain.
    """
    for field in FIELDS:
        if name == field.alias or (name == field.key and field.component is None):
            return field
    prefix, suffix = _CONCENTRATION
    species = name.removeprefix(prefix).removesuffix(suffix)
    if name.startswith(prefix) and name.endswith(suffix) and species:
        label = f"{ion_label(species)} concentration"
        return Quantity(name, None, label, None, "fluid", UNITS[suffix])
    domain: Domain = next((field.domain for field in FIELDS if field.key == name), "run")
    return Quantity(name, None, name, None, domain, unit_of(name))


def recorded_name(key: str) -> str:
    """Return a recorded quantity as a reader names it, ``ion charge in pore``.

    The name is the catalogue's, else the key's words without its unit's suffix: ``current`` for
    ``current_A``. An entry of a mapping, ``route_agreement.reaction_A``, stands in brackets after
    the mapping's name, unless :data:`RECORDED` puts its ion inside the name.
    """
    mapping, _, entry = key.rpartition(".")
    if mapping:
        named = RECORDED.get(mapping, "")
        if "{ion}" in named:
            return named.format(ion=ion_label(entry))
        return f"{recorded_name(mapping)} ({recorded_name(entry)})"
    if key in RECORDED:
        return RECORDED[key].replace("{ion}", "ion")
    label = quantity(key).label
    if label != key:
        return label
    unit = unit_of(key)
    stem = key if unit is None else key.removesuffix(unit.suffix)
    return stem.replace("_", " ") or key


def in_order(keys: Iterable[str]) -> list[str]:
    """Return recorded keys in their own order, the ions' charge in the pore before its parts."""
    ordered = list(keys)
    held = [key for key in _ION_CHARGE if key in ordered]
    if held:
        first = min(ordered.index(key) for key in held)
        rest = [key for key in ordered if key not in held]
        ordered = [*rest[:first], *held, *rest[first:]]
    return ordered
