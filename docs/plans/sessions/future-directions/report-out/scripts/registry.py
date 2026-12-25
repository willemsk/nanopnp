"""The register of the extractions: one function for each figure's table."""

from __future__ import annotations

import math
from collections.abc import Callable
from typing import Any

from sources import Reader

TABLES: dict[str, Callable[[Reader], dict[str, Any]]] = {}

Extraction = Callable[[Reader], dict[str, Any]]


def table(name: str) -> Callable[[Extraction], Extraction]:
    """Register the extraction of one figure's table."""

    def register(build: Extraction) -> Extraction:
        TABLES[name] = build
        return build

    return register


def rounded(value: float, figures: int = 7) -> float | None:
    """Return a value at a table's precision, or None where it is not a number."""
    return None if not math.isfinite(value) else float(f"{value:.{figures}g}") + 0.0


def exact(value: float) -> float:
    """Return a number at a table's precision; refuse one that is not finite."""
    found = rounded(value)
    if found is None:
        raise ValueError("A value of a table is not a number.")
    return found
