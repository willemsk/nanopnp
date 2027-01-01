"""How the workbench shows a number: its significant figures, and unit prefixes or powers."""

from __future__ import annotations

import math
import re
from collections.abc import Mapping
from typing import Literal

from nanopnp.core.quantities import UNITS, in_si

__all__ = [
    "MINUS",
    "Style",
    "Units",
    "known",
    "science",
    "shown",
    "si_unit",
    "size_text",
    "typeset",
    "with_unit",
]

Style = Literal["prefixes", "powers"]
Units = Literal["natural", "si"]

# A prefixable unit of the case schema: its symbol unprefixed, and the factor from the field's unit.
_BASE: dict[str, tuple[str, float]] = {
    "nanometer": ("m", 1e-9),
    "nanosecond": ("s", 1e-9),
    "volt": ("V", 1.0),
    "molar": ("M", 1.0),
    "ampere": ("A", 1.0),
    "siemens": ("S", 1.0),
}
# A unit shown as it is, never prefixed: a time that the program took, and each of the catalogue.
_SYMBOL: dict[str, str] = {
    **{unit.pint: unit.symbol for unit in UNITS.values() if unit.pint not in _BASE},
    "second": "s",
    "coulomb / meter ** 2": "C m⁻²",
    "dimensionless": "",
}
# The units that change under SI: each name the case schema or the workbench gives one, as the
# library's catalogue writes it, and the SI unit as the workbench writes it.
_CATALOGUE: dict[str, str] = {
    "molar": "M",
    "M": "M",
    "elementary_charge": "e",
    "e": "e",
    "e nm⁻³": "e/nm³",
}
_WRITTEN: dict[str, str] = {"mol/m³": "mol m⁻³", "C": "C", "C/m³": "C m⁻³"}
_GAP = "\u202f"
"""The narrow no-break space between a number and its unit."""
_CLOSE = frozenset({"°", "\u2032", "\u2033"})
"""The units written against the number, with no space: the degree, minute and second of arc."""
_PREFIXES = {
    -21: "z",
    -18: "a",
    -15: "f",
    -12: "p",
    -9: "n",
    -6: "µ",
    -3: "m",
    0: "",
    3: "k",
    6: "M",
    9: "G",
    12: "T",
}
_LEAST = -15
"""The least prefix of a unit that is not the coulomb: one elementary charge reads 160 zC."""
_PLAIN = (1e-3, 1e6)
"""A number without a unit is written out between these magnitudes, else with a power of ten."""
MINUS = "\u2212"
"""The minus sign a number is written with, as typeset text writes it."""
_SUPERSCRIPT = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")
_TIMES = "\u2009\u00d7\u2009"
"""The multiplication sign between a mantissa and its power of ten, with thin spaces."""


def _raised(mantissa: str, exponent: int) -> str:
    # A mantissa of one is the power alone.
    power = f"10{str(exponent).translate(_SUPERSCRIPT)}"
    text = power if float(mantissa) == 1.0 else f"{mantissa}{_TIMES}{power}"
    return text.replace("-", MINUS)


def science(value: float, figures: int = 3) -> str:
    """Return a number as a mantissa times a power of ten raised, its minus signs U+2212.

    The mantissa keeps its trailing zeros, as 1.20 times ten to the minus three; a mantissa of
    one is the power alone. A number that is not finite reads ``nan`` or ``inf``.
    """
    if value == 0:
        return "0"
    if not math.isfinite(value):
        return str(value).replace("-", MINUS)
    mantissa, exponent = f"{value:.{figures - 1}e}".split("e")
    return _raised(mantissa, int(exponent))


# A number a library message writes with an exponent, as 2.5e-07, and a sign before a number: not
# the hyphen inside a word, a range, a date or a path.
_EXPONENT = re.compile(r"(?<![\w.])(\d+(?:\.\d+)?)[eE]([-+]\d+)(?![\w.-]*\w)")
_SIGN = re.compile(r"(?<![\w.)\]/\\-])-(?=\d)")


def typeset(text: str) -> str:
    """Return a message with each number's minus sign and power of ten typeset."""
    return _SIGN.sub(MINUS, _EXPONENT.sub(lambda found: _raised(found[1], int(found[2])), text))


def with_unit(text: str, unit: str) -> str:
    """Return a number's text with its unit, "" for none, as ``shown`` joins the two."""
    return f"{text}{'' if not unit or unit in _CLOSE else _GAP}{unit}"


def _stripped(text: str) -> str:
    return text.rstrip("0").rstrip(".") if "." in text else text


def _figures(value: float, figures: int, *, exact: bool = False) -> str:
    # The places are counted on the rounded value: 9.9996 is 10.00 to four figures, not 10.000.
    for _ in range(2):
        if value == 0:
            return "0"
        places = figures - 1 - math.floor(math.log10(abs(value)))
        value = round(value, places)
    text = f"{value:.{max(places, 0)}f}"
    return _stripped(text) if exact else text


def _power(value: float, figures: int, *, exact: bool = False) -> str:
    if value == 0 or not exact:
        return science(value, figures)
    mantissa, exponent = f"{value:.{figures - 1}e}".split("e")
    return _raised(_stripped(mantissa), int(exponent))


def si_unit(unit: str) -> tuple[str, float] | None:
    """Return the SI unit of a unit that is not SI, as the workbench writes it, and the factor.

    ``unit`` is named as the case schema or the workbench names it; None for one that is SI.
    """
    found = in_si(_CATALOGUE.get(unit, unit))
    return None if found is None else (_WRITTEN[found[0]], found[1])


def known(unit: str) -> bool:
    """Return whether ``shown`` has a symbol for a unit, named as the units library names it."""
    return unit in _BASE or unit in _SYMBOL


def shown(
    value: object,
    unit: str | None,
    *,
    figures: int,
    style: Style,
    units: Units = "natural",
    exact: bool = False,
) -> str:
    """Return ``value`` as the workbench shows it, its unit after it where it has one.

    ``unit`` is a field's unit as the case schema names it (``io.variables.field_unit``), or None
    for a value that is not a number; one that is not :func:`known` is written as given. A number's
    minus is U+2212 and its power of ten is raised; a whole number is shown with its minus so, and
    a value that is not a number as it is; None reads "not set". A mapping lists each key with its
    value, a list its values, and an empty one reads "none". Under ``si`` a concentration is
    written in mol m⁻³ and a charge in C.

    A computed or a recorded number keeps its trailing zeros, so that 48.00 pA stands beside
    47.99 pA. An ``exact`` one is written without them: a value that the user typed, a limit, and
    a round step of a scale, none of which has a precision to show.
    """
    if value is None:
        return "not set"

    def each(entry: object) -> str:
        return shown(entry, unit, figures=figures, style=style, units=units, exact=exact)

    if isinstance(value, Mapping):
        named = (f"{key} {each(entry)}" for key, entry in value.items())
        return ", ".join(named) or "none"
    if isinstance(value, list | tuple):
        return ", ".join(each(entry) for entry in value) or "none"
    if isinstance(value, bool) or not isinstance(value, int | float) or unit is None:
        return str(value)
    converted = si_unit(unit) if units == "si" else None
    if converted is not None and converted[0] != "C":
        unit, value = converted[0], float(value) * converted[1]
    coulombs = converted if converted is not None and converted[0] == "C" else None
    if coulombs is not None or unit in _BASE:
        symbol, factor = coulombs or _BASE[unit]
        base = float(value) * factor
        least = _LEAST if coulombs is None else min(_PREFIXES)
        # No prefix fits a number below the unit's least one.
        if style == "powers" or 0 < abs(base) < 10.0**least:
            return f"{_power(base, figures, exact=exact)}{_GAP}{symbol}"
        if base == 0:
            # Zero takes the field's own prefix, as the limit beside it does.
            own = "" if coulombs is not None else _PREFIXES[round(math.log10(factor))]
            return f"0{_GAP}{own}{symbol}"
        power = min(max(3 * math.floor(math.log10(abs(base)) / 3), least), max(_PREFIXES))
        text = _figures(base / 10**power, figures, exact=exact)
        # Rounding can carry the figures to 1000 (999.96 nm at four), which is the next prefix's 1.
        if power < max(_PREFIXES) and abs(float(text)) >= 1000:
            power += 3
            text = _figures(base / 10**power, figures, exact=exact)
        return f"{text.replace('-', MINUS)}{_GAP}{_PREFIXES[power]}{symbol}"
    symbol = _SYMBOL.get(unit, unit)
    if isinstance(value, int):
        text = str(value)
    elif style == "powers" or not (value == 0 or _PLAIN[0] <= abs(value) < _PLAIN[1]):
        text = _power(float(value), figures, exact=exact)
    else:
        text = _figures(float(value), figures, exact=exact)
    text = text.replace("-", MINUS)
    return with_unit(text, symbol)


def size_text(size_bytes: int) -> str:
    """Return a size in bytes as the reader reads one: ``0 B``, ``12.3 MB``, ``1.05 GB``."""
    value = float(size_bytes)
    for unit in ("B", "kB", "MB", "GB"):
        if value < 1000 or unit == "GB":
            return f"{value:.0f} {unit}" if unit == "B" else f"{_figures(value, 3)} {unit}"
        value /= 1000
    raise AssertionError("unreachable")
