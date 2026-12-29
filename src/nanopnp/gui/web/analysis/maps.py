"""A map's quantities, its palette and its title."""

from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Literal

from nanopnp.post.definitions import symbol
from nanopnp.post.fields import FIELD_ALIASES, quantity_name

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.post.fields import SolutionFields

MAP_CELLS = 250_000
"""The cells of a map the explorer draws: a quarter of the difference's grid, for a map that
answers a pick at once."""


def quantities_of(fields: SolutionFields) -> tuple[str, ...]:
    """Return the scalar quantities a run's fields carry, and a vector's two components."""
    found: list[str] = []
    for _, _, values in (fields.whole, fields.fluid):
        for key, array in values.items():
            if key in found:
                continue
            if array.ndim == 1:
                found.append(key)
    vectors = {key for _, _, values in (fields.whole, fields.fluid) for key in values}
    found.extend(
        alias for alias, (key, part) in FIELD_ALIASES.items() if part is not None and key in vectors
    )
    return tuple(found)


Positive = Literal["blue", "red"]


def _diverging(positive: Positive) -> str:
    # The workbench's diverging map runs blue to red; positive blue is it reversed.
    return "diverging_r" if positive == "blue" else "diverging"


def map_palette(signed: bool, palette: str | None, positive: Positive) -> str:
    """Return a field map's colour map: the one named, else by its scale and ``positive``."""
    if palette:
        return palette
    return _diverging(positive) if signed else "viridis"


def dark_palette(palette: str) -> str:
    """Return the colour map a dark canvas draws in place of one: the diverging map's dark pair."""
    return {"diverging": "diverging_dark", "diverging_r": "diverging_dark_r"}.get(palette, palette)


def field_title(quantity: str, names: Mapping[str, str] | None = None) -> str:
    """Return the name a map or a cut titles a quantity by: the run's ``physics.names`` name.

    ``names`` maps the library's name of a field, as ``phi``, to the model's; a component takes
    its vector's name with ``_r`` or ``_z``. Where ``names`` gives none, the catalogue's label.
    """
    key, component = FIELD_ALIASES.get(quantity, (quantity, None))
    named = (names or {}).get(symbol(key))
    if named is None:
        return quantity_name(quantity)
    return named if component is None else f"{named}_{'rz'[component]}"
