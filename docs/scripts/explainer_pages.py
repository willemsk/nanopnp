"""What an explainer's page shows without its script: the label and the table, read from the index.

A page ``docs/explore/<name>.md`` holds the two between :data:`START` and :data:`END`.
``explainers.py pages`` writes them, ``explainers.py check`` refuses a page whose text differs from
its index, and ``_figures/explainers.py`` draws the same rows.
"""

from __future__ import annotations

import math
import re
from collections.abc import Mapping
from dataclasses import dataclass
from decimal import Decimal
from html import unescape
from itertools import pairwise
from pathlib import Path
from urllib.parse import parse_qsl

from nanopnp.core.errors import InvalidValueError, listed
from nanopnp.validation.explainer_index import Index, StateRecord
from nanopnp.validation.explainers import Study

START = "<!-- explainer:start (uv run docs/scripts/explainers.py pages) -->"
END = "<!-- explainer:end -->"
_BLOCK = re.compile(re.escape(START) + r"\n.*?" + re.escape(END), re.DOTALL)
# A key's name and unit, told apart as ``Explainer.axis`` in ``study.mjs`` tells them.
_KEY = re.compile(r"(.*?)(?:_([A-Z][A-Za-z]*))?")
MOST_PANELS = 6
"""The points of its axes at which a study with switches may stand: three rows of two panels."""


@dataclass(frozen=True)
class Table:
    """The states that a page gives as text: ``cells[row][column]`` under ``columns``.

    ``places`` holds the number that each row's name gives, where the rows are values of an axis.
    """

    corner: str
    columns: tuple[str, ...]
    rows: tuple[str, ...]
    cells: tuple[tuple[StateRecord, ...], ...]
    places: tuple[float, ...] = ()


def drawable(study: Study) -> Study:
    """Return a study that its page can show, so that none is computed that the page cannot.

    Raises
    ------
    InvalidValueError
        The table, the static figure or a link could not tell the study's points apart.
    """

    def refuse(what: str) -> InvalidValueError:
        return InvalidValueError(f"{study.source.name}: {what}")

    if not study.switches and not study.axes:
        raise refuse("A page needs switches or an axis. Add switches: or axes:.")
    numbers: list[float] = []
    for axis in study.axes:
        if axis.path is None or axis.values is None:
            raise refuse("A page cannot show an axis of assignments:. Give it path: and values:.")
        numbers = [
            float(each)
            for each in axis.values
            if isinstance(each, (int, float)) and not isinstance(each, bool)
        ]
        if len(numbers) < len(axis.values):
            raise refuse(f"A page shows an axis of numbers alone, and {axis.path} has others.")
    if not study.switches and (
        len(numbers) < 2 or any(low >= high for low, high in pairwise(numbers))
    ):
        raise refuse(f"The page draws the current over {axis.path}, so its values must increase.")
    if study.switches and math.prod(len(axis.points()) for axis in study.axes) > MOST_PANELS:
        raise refuse(
            f"A page shows a study with switches at {MOST_PANELS} points of its axes at most. "
            "Take values out of axes:, or leave out switches:."
        )
    return study


def number(value: float, digits: int) -> str:
    """Return a number with a true minus sign, and none on a rounded zero."""
    text = f"{value:.{digits}f}"
    return (text.replace("-", "") if float(text) == 0 else text).replace("-", "\N{MINUS SIGN}")


def picoamperes(state: StateRecord) -> float | None:
    """Return a state's current in pA, None without a result.

    Where nothing drives an ion it is zero, as in the figure, and what was computed is round-off.
    """
    if state.current_A is None:
        return None
    return state.current_A * 1e12 if state.driven else 0.0


def _named(path: str) -> tuple[str, str]:
    found = _KEY.fullmatch(path.rpartition(".")[2])
    assert found is not None  # every name matches
    return found[1].replace("_", " "), found[2] or ""


def _capital(text: str) -> str:
    return text[:1].upper() + text[1:]


def digits(value: float, power: int = 0) -> str:
    """Return ``value`` times ten to ``power`` by its own decimal digits.

    The point moves and no digit does, so nothing is rounded away and nothing is round-off:
    0.0125 V reads 12.5 mV.
    """
    held = Decimal(str(value)).scaleb(power)
    return format(held.normalize(), "f") if held else "0"


def valued(path: str, value: object) -> str:
    """Return the value of an axis with the unit that its path ends in, volts as millivolts."""
    unit = _named(path)[1]
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return str(value)
    shown, unit = (digits(value, 3), "mV") if unit == "V" else (digits(value), unit)
    # No line ends between a number and its unit.
    return shown.replace("-", "\N{MINUS SIGN}") + (f"\N{NO-BREAK SPACE}{unit}" if unit else "")


def _at(point: Mapping[str, object]) -> str:
    return ", ".join(valued(path, value) for path, value in point.items())


def named(index: Index, key: int) -> str:
    """Return a switch's name as the figure's text has it: ``Mobility (wall)``."""
    held = index.switches[key]
    names = {
        mark["id"]: mark["name"]
        for lines in index.equations
        for line in lines
        for mark in line["marks"]
    }
    return re.sub(
        r", ([^,]+)$", r" (\1)", names.get(held.marks[0], held.key) if held.marks else held.key
    )


def settings(index: Index) -> list[tuple[str, int]]:
    """Return the full model, each switch turned off alone, and the other presets, each named."""
    rows = [("Full model", 0)]
    for key in range(len(index.switches)):
        found = index.coupled(1 << key)
        taken = [each for each in range(len(index.switches)) if each != key and found >> each & 1]
        rows.append((" and ".join(named(index, each) for each in [key, *taken]) + " off", found))
    known = {each for _, each in rows}
    rows += [
        (f"{_capital(name)} model", each)
        for name, each in index.presets.items()
        if each not in known
    ]
    return rows


def table(index: Index) -> Table:
    """Return a study's states for a page: its settings, or the values of its last axis."""
    if index.switches:
        rows = settings(index)
        return Table(
            "Model",
            tuple(_at(point.at) for point in index.points),
            tuple(name for name, _ in rows),
            tuple(
                tuple(index.states[numbers[each]] for numbers in index.combinations)
                for _, each in rows
            ),
        )
    *across, along = index.axes
    count = math.prod(len(axis) for axis in across)
    return Table(
        _capital(" and ".join(index.titles.get(path, _named(path)[0]) for path in along[0])),
        tuple(
            _at(
                {
                    path: index.points[at * len(along)].at[path]
                    for axis in across
                    for path in axis[0]
                }
            )
            for at in range(count)
        ),
        tuple(_at(each) for each in along),
        tuple(
            tuple(index.full(column * len(along) + row) for column in range(count))
            for row in range(len(along))
        ),
        tuple(
            float(digits(float(str(value)), 3 if _named(path)[1] == "V" else 0))
            for each in along
            for path, value in each.items()
        ),
    )


# At how many of the page's states the second mesh was compared, and where, unless at every point.
def _checked(index: Index) -> str:
    other = index.mesh_check.states
    solved = [
        state
        for state in index.states
        if state.current_A is not None
        and state.driven
        and state.id in other
        and other[state.id].current_A is not None
    ]
    count = f"in {len(solved)} of the {len(index.states)} states"
    points = list(dict.fromkeys(state.point for state in solved))
    if len(points) == len(index.points):
        return count
    at = [
        " at ".join(valued(path, value) for path, value in index.points[point].at.items())
        for point in points
    ]
    return f"{count}, {listed(at)}"


def _bound(value: float, digits: int) -> str:
    # Rounded up, so that it is never under what it bounds.
    scale = 10**digits
    return number(math.ceil(value * scale) / scale, digits)


def label(index: Index) -> str:
    """Return what the numbers are worth, in the words of ``label.mjs`` beside the figure."""
    moved = index.mesh_check.moved
    if moved is None:
        finer = "The current has not yet been compared with that on a second mesh."
    else:
        size = (
            "less than 0.1"
            if moved < 0.001
            else f"up to {_bound(moved * 100, 2 if moved < 0.01 else 1)}"
        )
        finer = (
            "The current was compared with that on a mesh of "
            f"{index.pins.check.elements:,} triangles {_checked(index)}, and differs there "
            f"by {size}%."
        )
    version = index.computed.version.partition("+")[0]
    when = f"The results were computed with nanopnp {version}"
    if index.confirmed is not None:
        when += f" and confirmed with {index.confirmed.version.partition('+')[0]}"
    trial = " These are trial data, to be replaced before publication."
    return (
        "**Illustration, not a prediction.** The equations were solved on a mesh of "
        f"{index.pins.mesh.elements:,} triangles. {finer} {when}."
        f"{trial if index.computed.by == 'trial' else ''}"
    )


def block(index: Index) -> str:
    """Return the generated part of a page, its two marks included."""
    held = table(index)

    def cell(state: StateRecord) -> str:
        current = picoamperes(state)
        return "no result" if current is None else number(current, 1)

    lines = [
        START,
        "",
        label(index),
        "",
        # Said once, so that a narrow page has room for every column.
        "The table gives the current in pA.",
        "",
        "| " + " | ".join([held.corner, *(each or "Current" for each in held.columns)]) + " |",
        "|" + "---|" * (len(held.columns) + 1),
        *(
            f"| {name} | " + " | ".join(cell(state) for state in cells) + " |"
            for name, cells in zip(held.rows, held.cells, strict=True)
        ),
        "",
        END,
    ]
    return "\n".join(lines)


def written(text: str, index: Index) -> str | None:
    """Return a page with its generated part as the index has it; None where it has no such part."""
    found, count = _BLOCK.subn(lambda _: block(index), text)
    return found if count == 1 else None


def lost_links(text: str, index: Index) -> list[str]:
    """Return the links of a page's prose, and the figure's own state, that its study does not have.

    The figure passes over a name that it does not know, so it would show another state in place of
    the one that the prose describes.
    """
    known = {"off": {each.marks[0] if each.marks else each.key for each in index.switches}}
    for axis in index.axes:
        name = next(iter(axis[0])).rpartition(".")[2]
        values = [next(iter(each.values())) for each in axis]
        known[name] = {digits(each) if isinstance(each, float) else str(each) for each in values}

    def lost(query: str, prefix: str) -> bool:
        return not all(
            key.startswith(prefix)
            and set(value.split(",")) <= known.get(key.removeprefix(prefix), set())
            for key, value in parse_qsl(query, keep_blank_values=True)
        )

    return [
        *(
            f'data-state="{query}"'
            for query in map(unescape, re.findall(r'\bdata-state="([^"]*)"', text))
            if lost(query, "")
        ),
        *(
            f"?{query}"
            for query in re.findall(r"\]\(\?([^)\s]+)\)", text)
            if lost(query, f"{index.study}.")
        ),
    ]


def page_of(folder: Path, study: str) -> Path:
    """Return the page that shows a study."""
    return folder / f"{study}.md"
