"""The compared quantities: how each is read from a solve, and the rule that its mark follows."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Literal, cast

from nanopnp.core.errors import ComputedValueError

__all__ = [
    "AVERAGES",
    "CHARGES",
    "FLOWS",
    "LOWEST",
    "MARK_OF",
    "POTENTIALS",
    "RECTIFICATION",
    "REVERSAL",
    "RULES",
    "Rule",
    "lowest_potentials",
    "significant",
    "values_of",
]

FLOWS = ("current_A", "conductance_S", "transport_number", "eof_m3_s")
"""What is compared at a bias off zero."""

RECTIFICATION = "rectification"
MEANS = ("cation_mean_M", "anion_mean_M")
CHARGES = ("pore_charge_e", "pore_wall_charge_e", "pore_bulk_charge_e")

AVERAGES = (*MEANS, *CHARGES)
"""What is compared at every bias of the published averages."""

POTENTIALS = ("potential_below_V", "potential_between_V", "potential_above_V")
"""The lowest averaged potential in each part of the pore's height, compared at 0 mV."""

LOWEST = "lowest_potentials_V"
"""The key that a solve's quantities hold the three under."""

REVERSAL = ("reversal_potential_V", "electrode_offset_V")

# The heights that part the pore, and the versions' and the continuity row's parts of a mark
# (section 7.4's NOTE on how a tolerance is made).
_PARTS_NM = (1.6, 8.0)
_VERSIONS = 0.007
_CONTINUITY = 4.5e-4


@dataclass(frozen=True)
class Rule:
    """How a quantity's mark is made and read.

    Parameters
    ----------
    kind
        Whether a difference is relative to the value, absolute, or relative with a floor.
    ceiling
        The fixed mark, which no measured one passes.
    bar_times
        How often the mesh-error bar counts.
    versions, continuity
        What the reference model's own versions and its own continuity row add.
    scale, floor_ceiling
        Of a quantity with a floor: the scale that the current's mark is taken of, and the fixed
        floor, in the quantity's unit.
    """

    kind: Literal["relative", "absolute", "floored"]
    ceiling: float
    bar_times: int = 1
    versions: float = 0.0
    continuity: float = 0.0
    scale: float = 0.0
    floor_ceiling: float = 0.0


_CHARGE = Rule("floored", 0.10, versions=_VERSIONS, scale=50.0, floor_ceiling=1.0)

RULES: Mapping[str, Rule] = {
    "current_A": Rule("relative", 0.02),
    RECTIFICATION: Rule("relative", 0.02, bar_times=2),
    "transport_number": Rule("absolute", 0.01),
    "eof_m3_s": Rule("relative", 0.05, continuity=_CONTINUITY),
    **dict.fromkeys(MEANS, Rule("relative", 0.10, versions=_VERSIONS)),
    "potential_V": Rule("floored", 0.10, versions=_VERSIONS, scale=25.7e-3, floor_ceiling=0.5e-3),
    **dict.fromkeys(CHARGES, _CHARGE),
}
"""Each mark's rule."""

MARK_OF: Mapping[str, str] = {
    **{name: name for name in (*FLOWS, RECTIFICATION, *AVERAGES)},
    "conductance_S": "current_A",
    **dict.fromkeys(POTENTIALS, "potential_V"),
}
"""The mark that each compared quantity is held to."""


def significant(value: float, digits: int) -> float:
    """Return a value rounded to so many significant digits, as the committed files hold it."""
    return float(f"{value:.{digits}g}")


def lowest_potentials(z_nm: Sequence[float], potential_V: Sequence[float]) -> list[float]:
    """Return the lowest potential of a profile below 1.6 nm, from there to 8 nm, and above."""
    low, high = _PARTS_NM
    parts: tuple[list[float], list[float], list[float]] = ([], [], [])
    for height, value in zip(z_nm, potential_V, strict=True):
        parts[0 if height < low else 1 if height <= high else 2].append(float(value))
    if not all(parts):
        raise ComputedValueError(
            f"The averaged potential has no height in one of its parts: below {low:g} nm, from "
            f"there to {high:g} nm, and above."
        )
    return [min(part) for part in parts]


def values_of(quantities: Mapping[str, object], bias_V: float) -> dict[str, float]:
    """Return the compared quantities of a solve by name, those that its bias gives.

    Without a bias the conductance, the transport number and the water flow are no results.
    """
    found: dict[str, object] = {
        name: quantities.get(name)
        for name in (*(FLOWS if bias_V != 0.0 else FLOWS[:1]), *CHARGES, *REVERSAL)
    }
    ions = cast(Mapping[str, float], quantities.get("pore_concentrations_M") or {})
    found |= {"cation_mean_M": ions.get("Na+"), "anion_mean_M": ions.get("Cl-")}
    lowest = cast(Sequence[float], quantities.get(LOWEST) or ())
    found |= dict(zip(POTENTIALS, lowest, strict=False))
    return {name: float(cast(float, value)) for name, value in found.items() if value is not None}
