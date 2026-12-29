"""How the user has numbers, units and charges shown, which every view-model's texts follow."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import TYPE_CHECKING, Literal

from nanopnp.core.quantities import shown as display_unit
from nanopnp.gui.web.numbers import Style, Units, shown, si_unit, typeset

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.core.quantities import Unit

__all__ = ["Look"]


@dataclass(frozen=True)
class Look:
    """How the user has numbers and charges shown: the settings a scene's texts and colours follow.

    Parameters
    ----------
    figures
        The significant figures a number is shown with.
    style
        ``prefixes`` writes a unit's prefix, ``powers`` a power of ten.
    positive
        The colour a positive charge takes, ``blue`` or ``red``; a negative one takes the other.
    units
        ``natural`` shows a concentration in M and a charge in e, ``si`` in mol m⁻³ and C.
    """

    figures: int = 3
    style: Style = "prefixes"
    positive: Literal["blue", "red"] = "blue"
    units: Units = "natural"

    def unit(self, symbol: str) -> tuple[str, float]:
        """Return the one unit a column, an axis, a bar or a box shows, and its values' factor.

        ``symbol`` is the natural unit, ``M``. A charge has the prefix a, since one unit serves
        every value there; :meth:`text` gives a single number the prefix of its own size.
        """
        found = si_unit(symbol) if self.units == "si" else None
        if found is None:
            return symbol, 1.0
        unit, factor = found
        return ("aC", factor * 1e18) if unit == "C" else (unit, factor)

    def display(self, unit: Unit | None) -> tuple[str, float]:
        """Return the unit a recorded value is shown in, "" for none, and the factor into it."""
        if unit is None:
            return "", 1.0
        symbol, factor = display_unit(unit)
        shown_in, more = self.unit("" if symbol == "1" else symbol)
        return shown_in, factor * more

    def converted(self, value: float, symbol: str) -> float:
        """Return a value of the natural unit ``symbol`` in the unit shown, to 15 figures.

        The fifteen figures drop the last binary digit of the product: 0.07 M is 70 mol m⁻³.
        """
        factor = self.unit(symbol)[1]
        return value if factor == 1.0 else float(f"{value * factor:.15g}")

    def bounds(self, low: float, high: float, symbol: str) -> str:
        """Return two bounds in the unit shown, which is written once: ``0 to 5 M``."""
        ends = (typeset(f"{self.converted(end, symbol):g}") for end in (low, high))
        return f"{' to '.join(ends)} {self.unit(symbol)[0]}".rstrip()

    def text(self, value: float | None, unit: str, *, exact: bool = False) -> str:
        """Return a number as the workbench shows it, ``unit`` a symbol after it; "" for none.

        A value that is not finite is shown as "" too: a scene that holds one is refused. A number
        keeps its trailing zeros unless it is ``exact``, as one that the user typed is, or whole,
        as a count is.
        """
        if value is None or not math.isfinite(value):
            return ""
        return self.words(float(value), unit, exact=exact or isinstance(value, int))

    def words(self, value: object, unit: str | None, *, exact: bool = False) -> str:
        """Return any value as the workbench shows it: a number as :meth:`text`, None as unset."""
        return shown(
            value, unit, figures=self.figures, style=self.style, units=self.units, exact=exact
        )
