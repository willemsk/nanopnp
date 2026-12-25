"""What a check is, and the register of the checks by figure."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from sources import Reader


@dataclass(frozen=True)
class Row:
    """One check: what is compared, the source's value, the table's, and whether they agree."""

    figure: str
    what: str
    source: str
    drawn: str
    holds: bool


FOUND: dict[str, Callable[[dict[str, Any], Reader], list[Row]]] = {}
Checks = Callable[[dict[str, Any], Reader], list[Row]]


def checks(name: str) -> Callable[[Checks], Checks]:
    """Register the checks of one figure."""

    def register(build: Checks) -> Checks:
        FOUND[name] = build
        return build

    return register


def printed(figure: str, what: str, source: str, value: float) -> Row:
    """Compare a value with a source's number to the digits printed there."""
    digits = len(source.partition(".")[2])
    drawn = f"{value:.{digits}f}"
    return Row(figure, what, source, drawn, drawn == source)


def close(figure: str, what: str, pairs: list[tuple[float, float]]) -> Row:
    """Compare full values with a table's, which are rounded to seven figures."""
    unlike = [pair for pair in pairs if abs(pair[0] - pair[1]) > 1e-6 * abs(pair[0])]
    said = f"{len(pairs)} values, to 10⁻⁶ of each"
    drawn = said if not unlike else f"{len(unlike)} differ, first {unlike[0]}"
    return Row(figure, what, said, drawn, bool(pairs) and not unlike)


def many(figure: str, what: str, pairs: list[tuple[str, str]]) -> Row:
    """Compare a whole set of printed values, and name the first that differs."""
    unlike = [pair for pair in pairs if pair[0] != pair[1]]
    said = f"{len(pairs)} values"
    drawn = said if not unlike else f"{len(unlike)} differ, first {unlike[0]}"
    return Row(figure, what, said, drawn, bool(pairs) and not unlike)
