"""A run's manifest and the differences of two runs, in the words Study's Runs lists them in."""

from __future__ import annotations

import re
from collections.abc import Iterator, Mapping
from dataclasses import replace
from itertools import zip_longest
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from nanopnp.api.results import (
    RunData,
    differences,
    manifest_differences,
    quantity_differences,
)
from nanopnp.core.hashing import decode_floats
from nanopnp.core.paths import without_root
from nanopnp.core.quantities import recorded_name, unit_of
from nanopnp.gui.web.analysis import row_name
from nanopnp.gui.web.fields import bare
from nanopnp.gui.web.library import words_apart
from nanopnp.gui.web.study import text_of
from nanopnp.io.manifest import DEVIATIONS_GROUP, MANIFEST_FILENAME, ManifestHashError, read

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.gui.web.look import Look

__all__ = [
    "CASE_TITLE",
    "GROUP_TITLES",
    "MANIFEST_TITLE",
    "NUMBERS_TITLE",
    "RECORD_TITLE",
    "Differing",
    "difference_rows",
    "manifest_rows",
]

GROUP_TITLES = {
    DEVIATIONS_GROUP: "Deviations from the validated default",
    "inputs": "Inputs",
    "solver": "Solver",
    "stabilisation": "Stabilisation",
    "materials": "Materials",
    "charge": "Charge",
    "geometry_and_mesh": "Geometry and mesh",
    "environment": "Versions and machine",
}
"""The title of each group of a manifest, in the order they are listed."""

RECORD_TITLE = "Record"
"""The title of what a manifest says of itself: its schema, its time and its hashes."""

CASE_TITLE, MANIFEST_TITLE, NUMBERS_TITLE = "Case", "Manifest", "Numbers"
"""The titles of what two runs differ in."""

_EVERY_FIGURE = 17

_HASH = re.compile(r"[0-9a-f]{64}")
_HASH_SHOWN = 12


def manifest_rows(directory: Path, root: Path) -> list[tuple[str, str, str]]:
    """Return each value of a run's manifest: its group's title, its path there, and its words.

    The switches away from the validated default come first. A file under ``root`` is named from
    it, and the text of the recorded case is left out.

    Raises
    ------
    ManifestHashError, OSError, ValueError
        The run holds no manifest, or it does not read.
    """
    document = decode_floats(read(directory / MANIFEST_FILENAME))
    if not isinstance(document, Mapping):
        raise ManifestHashError(f"{MANIFEST_FILENAME} is not a run's manifest. It holds no groups.")
    rows: list[tuple[str, str, str]] = []
    for group, title in GROUP_TITLES.items():
        held = document.get(group)
        leaves = _switches(held) if group == DEVIATIONS_GROUP else _leaves(held, "")
        rows += [(title, path, _words(value, root)) for path, value in leaves]
    case = document.get("case")
    itself = {
        "schema": document.get("schema"),
        "created_at": document.get("created_at"),
        "hash": document.get("hash"),
        "case.hash": case.get("hash") if isinstance(case, Mapping) else None,
    }
    return [*rows, *((RECORD_TITLE, path, _words(value, root)) for path, value in itself.items())]


# Each switch with its value and its default, and each deviation a stage of one's own made.
def _switches(held: object) -> Iterator[tuple[str, object]]:
    if not isinstance(held, Mapping):
        return
    for switch in _entries(held.get("switches")):
        said = text_of(switch.get("value"))
        default = text_of(switch.get("validated_default"))
        yield str(switch.get("path")), f"{said}, validated default {default}"
    for entry in _entries(held.get("contributed")):
        yield str(entry.get("source")), str(entry.get("description"))


def _entries(value: object) -> list[Mapping[str, object]]:
    listed = value if isinstance(value, list) else []
    return [entry for entry in listed if isinstance(entry, Mapping)]


# Each value under its path; a list of blocks, as the solver's rungs, by the index of each.
def _leaves(value: object, at: str) -> Iterator[tuple[str, object]]:
    if isinstance(value, Mapping) and value:
        for key, each in value.items():
            yield from _leaves(each, f"{at}.{key}" if at else str(key))
    elif _entries(value) and isinstance(value, list):
        for index, each in enumerate(value):
            yield from _leaves(each, f"{at}.{index}")
    elif at:
        yield at, value


def _words(value: object, root: Path) -> str:
    said = "none" if isinstance(value, Mapping) else bare(text_of(value))
    return without_root(said, root)


class Differing(NamedTuple):
    """What two runs differ in: a row per value, and whether one alone records some number.

    ``tips`` gives each row's tooltip, a number's key; None for a row named by its path.
    """

    rows: list[tuple[str, str, str, str]]
    tips: list[str | None]
    alone: bool


def difference_rows(look: Look, first: RunData, second: RunData, root: Path) -> Differing:
    """Return each value two runs differ in: its title, its name, and each run's in words.

    A number is named as Analysis names it, and a case's and a manifest's value by its path. A
    number is written with the figures that tell the two apart, a hash by its first characters,
    as a run's identifier is, and a number that only one of the runs records is not compared.

    Raises
    ------
    NanopnpError, OSError, ValueError
        A run's case or its manifest is not there or does not read.
    """
    rows: list[tuple[str, str, str, str]] = []
    for path, one, two in differences(first, second):
        a, b = (without_root(words, root) for words in words_apart(look, path, one, two))
        rows.append((CASE_TITLE, path, a, b))
    for path, one, two in manifest_differences(first, second):
        a, b = _apart(look, path, one, two, root)
        rows.append((MANIFEST_TITLE, path, a, b))
    tips: list[str | None] = [None] * len(rows)
    numbers = quantity_differences(first, second)
    for number in numbers:
        if number.first != number.second:
            # An ion's number is in the unit of its record's key, `currents_A.<ion>`.
            of = number.key.partition(".")[0]
            a, b = _apart(look, of, number.first, number.second, root)
            rows.append((NUMBERS_TITLE, row_name(recorded_name(number.key)), a, b))
            tips.append(number.key)
    # The numbers a run records are those it differs in none of from itself.
    recorded = [{each.key for each in quantity_differences(run, run)} for run in (first, second)]
    return Differing(rows, tips, alone=recorded[0] != recorded[1])


# A value of two runs in words that tell them apart: a number takes the figures it needs to.
def _apart(look: Look, path: str, first: object, second: object, root: Path) -> tuple[str, str]:
    if _entries(first) or _entries(second):
        if path == f"{DEVIATIONS_GROUP}.switches":
            return _switched(first), _switched(second)
        return _counted(first, second), _counted(second, first)
    for figures in range(look.figures, _EVERY_FIGURE + 1):
        finer = replace(look, figures=figures)
        one, two = (_said(finer, path, value, root) for value in (first, second))
        if one != two:
            break
    return one, two


def _said(look: Look, path: str, value: object, root: Path) -> str:
    if value is None:
        return "not recorded"
    if isinstance(value, list) and value:
        return ", ".join(_said(look, path, each, root) for each in value)
    if isinstance(value, int | float) and not isinstance(value, bool):
        unit = unit_of(path)
        if unit is not None or isinstance(value, float):
            return look.text(float(value), "" if unit is None else unit.pint) or str(value)
    if isinstance(value, str) and look.figures < _EVERY_FIGURE:
        # A file by its name and a hash by its start, each whole only where the two read alike.
        if "/" in value and " " not in value:
            return Path(value).name
        if _HASH.fullmatch(value):
            return value[:_HASH_SHOWN]
    return _words(value, root)


def _switched(value: object) -> str:
    named = (f"{each.get('path')} {text_of(each.get('value'))}" for each in _entries(value))
    return ", ".join(named) or "none"


# A list of blocks, as the solver's rungs, by its length and how many of them the other's are not.
def _counted(mine: object, other: object) -> str:
    one, two = _entries(mine), _entries(other)
    apart = sum(a != b for a, b in zip_longest(one, two))
    return f"{len(one)} {'entry' if len(one) == 1 else 'entries'}, {apart} not alike"
