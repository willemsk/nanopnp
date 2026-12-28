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
from pathlib import Path
from urllib.parse import parse_qsl

from nanopnp.core.errors import listed
from nanopnp.validation.explainer_index import Index, StateRecord

START = "<!-- explainer:start (uv run docs/scripts/explainers.py pages) -->"
END = "<!-- explainer:end -->"
_BLOCK = re.compile(re.escape(START) + r"\n.*?" + re.escape(END), re.DOTALL)


@dataclass(frozen=True)
class Table:
    """The states that a page gives as text: ``cells[row][column]`` under ``columns``."""

    corner: str
    columns: tuple[str, ...]
    rows: tuple[str, ...]
    cells: tuple[tuple[StateRecord, ...], ...]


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


def valued(path: str, value: object) -> str:
    """Return the value of an axis with the unit that its path ends in."""
    unit = path.rpartition("_")[2]
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return str(value)
    if unit == "V":
        return f"{number(value * 1e3, 0)} mV"
    return f"{value:g}".replace("-", "\N{MINUS SIGN}") + (f" {unit}" if unit.isalpha() else "")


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
        (f"{name.capitalize()} model", each)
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
        " and ".join(index.titles.get(path, path) for path in along[0]).capitalize(),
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
    )


def _checked(index: Index) -> str:
    """Return at how many states the second mesh was compared, and where, unless at every point."""
    other = index.mesh_check.states
    solved = [
        state
        for state in index.states
        if state.current_A is not None
        and state.driven
        and state.id in other
        and other[state.id].current_A is not None
    ]
    count = "one state" if len(solved) == 1 else f"{len(solved)} states"
    points = list(dict.fromkeys(state.point for state in solved))
    if len(points) == len(index.points):
        return f"in the {count} checked"
    at = [
        " at ".join(valued(path, value) for path, value in index.points[point].at.items())
        for point in points
    ]
    return f"in the {count} checked, {listed(at)}"


def _bound(value: float, digits: int) -> str:
    """Return a bound rounded up, so that it is never under what it bounds."""
    scale = 10**digits
    return number(math.ceil(value * scale) / scale, digits)


def label(index: Index) -> str:
    """Return what the numbers are worth, in the words of ``label.mjs`` beside the figure."""
    moved = index.mesh_check.moved
    if moved is None:
        finer = "No other mesh has checked it yet."
    else:
        size = (
            "less than 0.1"
            if moved < 0.001
            else f"up to {_bound(moved * 100, 2 if moved < 0.01 else 1)}"
        )
        finer = f"On {index.pins.check.elements:,} triangles the current moves by {size}% "
        finer += f"{_checked(index)}."
    version = index.computed.version.partition("+")[0]
    when = f"Computed with nanopnp {version}"
    if index.confirmed is not None:
        when += f", checked against {index.confirmed.version.partition('+')[0]}"
    trial = " These are trial data, to be replaced before publication."
    return (
        f"**Illustration, not a prediction.** Solved on a mesh of {index.pins.mesh.elements:,} "
        f"triangles. {finer} {when}.{trial if index.computed.by == 'trial' else ''}"
    )


def block(index: Index) -> str:
    """Return the generated part of a page, its two marks included."""
    held = table(index)

    def cell(state: StateRecord) -> str:
        current = picoamperes(state)
        return "no result" if current is None else f"{number(current, 1)} pA"

    lines = [
        START,
        "",
        label(index),
        "",
        "| "
        + " | ".join(
            [held.corner, *(f"Current at {each}" if each else "Current" for each in held.columns)]
        )
        + " |",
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
    """Return the links of a page's prose to states that its study does not have.

    The figure passes over a name that it does not know, so such a link would show the full model
    in place of the state that the prose describes.
    """
    known = {
        f"{index.study}.off": {each.marks[0] if each.marks else each.key for each in index.switches}
    }
    for axis in index.axes:
        name = next(iter(axis[0])).rpartition(".")[2]
        values = [next(iter(each.values())) for each in axis]
        known[f"{index.study}.{name}"] = {
            f"{each:g}" if isinstance(each, float) else str(each) for each in values
        }
    return [
        f"?{query}"
        for query in re.findall(r"\]\(\?([^)\s]+)\)", text)
        if not all(
            set(value.split(",")) <= known.get(key, set())
            for key, value in parse_qsl(query, keep_blank_values=True)
        )
    ]


def page_of(folder: Path, study: str) -> Path:
    """Return the page that shows a study."""
    return folder / f"{study}.md"
