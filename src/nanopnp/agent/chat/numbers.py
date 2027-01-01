"""Each number in the assistant's text, linked to the run or setting that holds it, or marked."""

from __future__ import annotations

import math
import re
import unicodedata
from collections.abc import Callable, Collection, Iterator, Mapping, Sequence
from dataclasses import dataclass
from typing import Literal

from pydantic import BaseModel, ConfigDict

from nanopnp.core.quantities import unit_of

__all__ = [
    "RESULTS",
    "SOURCES",
    "Had",
    "Now",
    "Part",
    "Source",
    "checked",
    "named_by",
    "results_value",
]

RESULTS = "results"
"""What names the project's results file as the holder of a number."""


@dataclass(frozen=True)
class Had:
    """An answer that the conversation has had: the action that gave it, and its data as sent."""

    action: str
    data: object


Now = Callable[[str, str, str], object]
"""Gives what the project's files hold at this moment, or None where the item or value is gone.

It takes the item, the path in it and the field of the answer, ``value``, ``model`` or ``study``.
For the results file the item is :data:`RESULTS` and the path is one of :func:`results_value`.
"""


class Source(BaseModel):
    """What holds a linked number.

    Parameters
    ----------
    kind
        ``run``, ``sweep``, ``item`` for a study or a model, or ``results`` for the results file.
    names
        Its name in the project, and the names of both runs for a number of their comparison.
    path
        The path in the item or the results file; None for a run's or a sweep's number.
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    kind: Literal["run", "sweep", "item", "results"]
    names: tuple[str, ...]
    path: str | None = None


class Part(BaseModel):
    """A piece of the assistant's text.

    Parameters
    ----------
    kind
        ``text`` with no number in it but in a name, ``linked`` for a number that the workbench
        writes from ``value``, and ``marked`` for one that the project does not hold.
    text
        The text as the model wrote it, a linked number's reference included.
    unit
        The linked number's unit, named as the case schema names it; None where it has none.
    changed
        Whether the project holds another value, or none, in the place of a setting's number.
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    kind: Literal["text", "linked", "marked"]
    text: str
    value: int | float | None = None
    unit: str | None = None
    of: Source | None = None
    changed: bool = False


@dataclass(frozen=True)
class _Place:
    # Who holds a number; `field` is the way to it from the setting's path, None for a run's.
    of: Source
    unit: str | None
    field: tuple[str, ...] | None = None


def _number(value: object) -> int | float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        return None
    return value


def _below(document: object, keys: Sequence[str]) -> object:
    # The value at a place in an answer, None where there is none.
    for key in keys:
        if isinstance(document, Mapping):
            document = document.get(key)
        elif isinstance(document, (list, tuple)) and _index(key, len(document)):
            document = document[int(key)]
        else:
            return None
    return document


def _index(key: str, length: int) -> bool:
    return re.fullmatch(r"0|[1-9][0-9]{0,8}", key) is not None and int(key) < length


_ENTRY_NAMES = ("path", "name", "quantity", "id", "point_id", "stage")
"""The keys by which an entry of a list names itself."""


def _by_name(entries: Sequence[object]) -> dict[str, set[int]]:
    # The places of a list's entries by each name that tells them all apart. Where none does, each
    # name with every place that it stands at, so that neither a shared one nor a place is taken.
    found: dict[str, set[int]] = {}
    shared: dict[str, set[int]] = {}
    lines = [line for each in entries if isinstance(line := _below(each, ("line",)), (list, tuple))]
    for key in _ENTRY_NAMES:
        names = [name for each in entries if isinstance(name := _below(each, (key,)), str)]
        if len(names) != len(entries):
            continue
        ways = [names]
        if len(lines) == len(entries):
            # A sweep has a mesh error of one quantity for each line of its points.
            of_lines = zip(names, lines, strict=True)
            ways.append([f"{name}@{'-'.join(map(str, line))}" for name, line in of_lines])
        for written in ways:
            apart = len(set(written)) == len(entries)
            for place, name in enumerate(written):
                (found if apart else shared).setdefault(name, set()).add(place)
    return found or shared


def _placed(document: object, keys: Sequence[str], *, counted: bool = False) -> list[str] | None:
    """Return the way to a value with each entry of a list by its place, None where it has none.

    A list whose entries have names takes a name alone, because a model that counts them wrongly
    would give another number as the one that it means. A name that several entries share is taken
    with the entry's line, as ``current_A@0-2-4``. A list of one entry takes its place too.

    Parameters
    ----------
    counted
        Whether a place is taken in any list, as an earlier conversation holds it.
    """
    found: list[str] = []
    for written in keys:
        key = written
        if isinstance(document, (list, tuple)) and (names := _by_name(document)):
            places = names.get(key, set())
            if len(places) == 1:
                key = str(next(iter(places)))
            elif places or not (counted or len(document) == 1):
                return None
        found.append(key)
        document = _below(document, (key,))
    return found


def _unit(*keys: str) -> str | None:
    # A list's entry has the unit of its key, and so has an ion's current of `currents_A`. A
    # comparison writes both as one name with dots in it.
    named = [name for key in keys for name in key.split(".") if not name.isdigit()][-2:]
    return next((unit for unit in map(_suffixed, reversed(named)) if unit is not None), None)


def _suffixed(name: str) -> str | None:
    # A time that the program took is written out, and has no suffix of the catalogue.
    if name == "seconds" or name.endswith("_seconds"):
        return "second"
    unit = unit_of(name)
    return None if unit is None else unit.pint


# What a mesh error gives in the unit of its quantity.
_ESTIMATED = frozenset({"value", "values", "extrapolated", "estimate", "floor", "bar"})


def _beside(data: object, keys: Sequence[str]) -> str | None:
    # The unit of a run's or a sweep's number. The entry of a mesh error or of a deviation names
    # beside it the quantity or the path that it is of.
    for end in range(len(keys) - 1, 0, -1):
        entry, field = _below(data, keys[:end]), keys[end]
        quantity, path = _below(entry, ("quantity",)), _below(entry, ("path",))
        if isinstance(quantity, str) and field in _ESTIMATED:
            return _unit(quantity)
        if isinstance(path, str) and field == "value":
            return _unit(path, *keys[end + 1 :])
    return _unit(*keys)


def _written(unit: object) -> str | None:
    return unit if isinstance(unit, str) and unit not in ("", "dimensionless") else None


def _of(kind: Literal["run", "sweep"], *names: object) -> Source | None:
    held = tuple(name for name in names if isinstance(name, str))
    return Source(kind=kind, names=held) if len(held) == len(names) else None


def _stored(of: Source | None, unit: str | None) -> _Place | None:
    return None if of is None else _Place(of, unit)


def _in_run(data: object, keys: Sequence[str]) -> _Place | None:
    if keys[0] not in ("record", "trust"):
        return None
    return _stored(_of("run", _below(data, ("run",))), _beside(data, keys))


def _in_comparison(data: object, keys: Sequence[str]) -> _Place | None:
    both = {side: _below(data, (side,)) for side in ("left", "right")}
    match keys:
        case ("quantities", _, "relative_difference"):
            return _stored(_of("run", *both.values()), None)
        case ("quantities" | "case" as table, row, ("left" | "right") as side, *rest):
            name = _below(data, (table, row, "name" if table == "quantities" else "path"))
            return _stored(_of("run", both[side]), _unit(str(name), *rest))
        case ("deviations", ("left" | "right") as side, row, "value", *rest):
            path = _below(data, ("deviations", side, row, "path"))
            return _stored(_of("run", both[side]), _unit(str(path), *rest))
    return None


def _in_sweep(data: object, keys: Sequence[str]) -> _Place | None:
    run: object = None
    match keys:
        # A point's place in the sweep is the sweep's, and what its solve gave is its run's.
        case ("points" | "dataset", *_) if keys[-1] in ("index", "wave"):
            pass
        case ("points", point, *_):
            run = _below(data, ("points", point, "run"))
        case ("dataset", "rows", row, *_):
            id_, points = _below(data, ("dataset", "rows", row, "id")), _below(data, ("points",))
            for point in points if isinstance(points, (list, tuple)) else ():
                if id_ is not None and _below(point, ("point_id",)) == id_:
                    run = _below(point, ("run",))
        case ("dataset", *_):
            pass
        case _:
            return None
    of = _of("run", run) if run is not None else _of("sweep", _below(data, ("sweep",)))
    return _stored(of, _beside(data, keys))


def _in_item(data: object, keys: Sequence[str]) -> _Place | None:
    # Neither a bound nor a default is a value of the item.
    path: object
    entry: tuple[str, ...]
    match keys:
        case ("values" | "changes" as table, row, "value" | "model" | "study", *_):
            entry = (table, row)
            path = _below(data, (*entry, "path"))
        case ("variables", name, "value"):
            entry, path = ("variables", name), f"variables.{name}"
        case _:
            return None
    item = _below(data, ("item",))
    if not isinstance(item, str) or not isinstance(path, str):
        return None
    field, rest = tuple(keys[2:]), keys[3:]
    written = _below(data, (*entry, "unit"))
    unit = _written(written) if isinstance(written, str) else _unit(path, *rest)
    return _Place(Source(kind="item", names=(item,), path=path), unit, field)


def _in_results(data: object, keys: Sequence[str]) -> _Place | None:
    if keys[0] != "results":
        return None
    held, names = _below(data, ("results",)), []
    for key in keys[1:]:
        held = _below(held, (key,))
        id_ = _below(held, ("id",))
        names.append(id_ if key.isdigit() and isinstance(id_, str) else key)
    of = Source(kind="results", names=(RESULTS,), path="/".join(names))
    return _Place(of, _unit(*keys), ("value",))


SOURCES: Mapping[str, Callable[[object, Sequence[str]], _Place | None]] = {
    "read_run": _in_run,
    "compare_runs": _in_comparison,
    "read_sweep": _in_sweep,
    "read_item": _in_item,
    "read_results": _in_results,
}
"""What tells who holds the number at a place of an action's answer, by the action's name.

An action that is not here gives no number of a run or a setting: a forecast's time, a budget and
a bound of the schema are none.
"""


def results_value(results: object, path: str) -> object:
    """Return the value at a results file's path, or None where there is none.

    Parameters
    ----------
    results
        The results file as ``read_results`` gives it.
    path
        The names on the way, with ``/`` between them. An entry of a list goes by its ``id``
        where it has one, so that it is found after another entry was removed.
    """
    for name in path.split("/"):
        entries = results if isinstance(results, list) else []
        named = [each for each in entries if _below(each, ("id",)) == name]
        results = named[0] if named else _below(results, (name,))
    return results


# ------------------------------------------------------------------------------ what is found

_H = r"[^\S\n]"

_MINUS = "\\-\u2212"

_RAISED = rf"(?:\^\{{?[+{_MINUS}]?\d+\}}?|\*\*[+{_MINUS}]?\d+|[⁺⁻]?[⁰¹²³⁴-⁹]+)"

_FRACTION = "[¼-¾⅐-⅞↉]"

_DIGITS = rf"(?:\d+(?:[.,'\u2019\u066b\u066c\u00a0\u2009\u202f]\d+)*{_FRACTION}?|\.\d+|{_FRACTION})"

_CROSS = "\u00d7"

_TIMES = rf"{_H}*(?:[{_CROSS}x*·⋅]|\\times|\\cdot){_H}*"

_FIGURE = (
    rf"{_DIGITS}(?:[eE][+{_MINUS}]?\d+)?{_RAISED}?(?:[/\u2044]\d+)?(?:{_TIMES}{_DIGITS}{_RAISED}?)*"
    rf"(?:(?:st|nd|rd|th)(?!\w)|{_H}?[{_CROSS}x](?!\w)|-?{_H}?(?i:fold)(?!\w))?"
)

_SYMBOL = (
    r"(?:(?!(?:as|am)(?!\w))[zafpnµμumcdhkMGT]?"
    r"(?:mol|eV|Pa|Hz|Da|bar|m|s|A|V|S|N|K|C|M|L|l|J|W|F|T|e|g|Ω)"
    r"|kcal|cal|atm|min|rad|deg|ppm|ppb|k_?\{?B\}?_?T|kT|h|D|Å|%|‰|°[CFK]?)"
    rf"(?:{_RAISED}|[234](?!\w|\.\d))?"
)

_SPELLED = (
    r"(?i:(?:femto|pico|nano|micro|milli|centi|kilo|mega|giga)?"
    r"(?:volts?|amp(?:[eè]re)?s?|siemens|newtons?|met(?:re|er)s?|molar|kelvins?|pascals?|seconds?"
    r"|lit(?:re|er)s?|moles?|coulombs?|hertz|joules?|seconden?|molair)"
    r"|(?:å|a)ngstr(?:ö|o)ms?|minutes?|hours?|days?|per[ -]?cent(?:age points?)?|degrees?"
    r"|elementary charges?"
    r"|procent(?:punt(?:en)?)?|promille|minuut|minuten|uur|uren|dag(?:en)?|graad|graden"
    r"|elementaire lading(?:en)?)"
)

_UNIT = (
    rf"(?:{_SYMBOL}|{_SPELLED})(?!\w|\.\w)"
    rf"(?:(?:{_H}?/{_H}?|[·⋅*]|{_H}+per{_H}+)(?:{_SYMBOL}|{_SPELLED})(?!\w)"
    rf"|{_H}{_SYMBOL}(?<=[\d⁰¹²³⁴-⁹}}])(?!\w))*"
)

# "ten" is no number in the Dutch of "ten opzichte van" and its like.
_TEN = (
    rf"ten(?!{_H}+(?:opzichte|minste|hoogste|slotte|laatste|eerste|tweede|derde|vierde|vijfde"
    r"|gevolge|gunste|koste|behoeve|aanzien|onrechte|dele|deel|tijde|einde|goede|grondslag|volle"
    r"|bate|nadele|voordele|name|zeerste|sterkste|beste|noorden|oosten|zuiden|westen|overstaan"
    r"|uitvoer|spijt)(?!\w))"
)

# Dutch writes a number as one word, such as "vijfentwintig". Without its accents "een" is mostly
# the article, and stays.
_DUTCH_PART = (
    r"(?:nul|twee|drie|vier|vijf|zes|zeven|acht|negen|tien|elf|twaalf|dertien|veertien|twintig"
    r"|dertig|veertig|tachtig|honderd|duizend)"
)

# A fraction is one word too, such as "driekwart" and "tweederde"; "vijftiende" is an ordinal.
_DUTCH_ORDINAL = (
    r"(?:(?:der|vier|vijf|zes|zeven|negen|tien)de|(?:acht|honderd|duizend|miljoen|miljard)ste)"
)

_DUTCH = (
    r"(?:(?:[eé]én|é[eé]n)(?:maal)?"
    rf"|(?:[eé][eé]n|twee|drie|vier|(?:vijf|zes|zeven|acht|negen)(?!tiende))(?:kwart|{_DUTCH_ORDINAL})"
    rf"|(?:[eé][eé]nen)?{_DUTCH_PART}(?:(?:[eë]n)?(?:{_DUTCH_PART}|tig))*"
    r"(?:(?<=honderd|duizend)(?:en)?[eé][eé]n)?"
    r"(?:maal|voudige?|voud|tal(?:len)?|[eë]n(?:een)?hal(?:f|ve))?|anderhal(?:f|ve))"
)

_CARDINAL = (
    r"(?:zero|two|three|four(?:teen)?|five|six(?:teen|ty)?|seven(?:teen|ty)?|eight(?:een|y)?"
    rf"|nine(?:teen|ty)?|{_TEN}|eleven|twelve|thirteen|fifteen|twenty|thirty|forty|fifty"
    rf"|{_DUTCH})"
)

_SCALE = (
    r"(?:hundreds?|thousands?|[mbtr]+illions?|dozens?"
    r"|honderden|duizenden|[mb]il(?:joen|jard)(?:en)?|dozijn(?:en)?)"
)

_PORTION = (
    r"(?:hal(?:f|ves)|quarters?|thirds|(?:four|fif|six|seven|eigh|nin|ten)ths"
    r"|(?:hundred|thousand|million)ths|halve|helft|kwart)"
)

_ORDINAL = (
    r"(?:third|(?:four|fif|six|seven|eigh|nin|ten|hundred|thousand|million)th"
    rf"|{_DUTCH_ORDINAL})"
)

_MANIFOLD = (
    r"(?:twice|thrice|(?:doubl|tripl|quadrupl|halv)(?:e[ds]?|ing)"
    rf"|dubbele?|(?:verdubbel|ver{_DUTCH_PART}voudig|(?:ge)?halveer)(?:t|de?n?)"
    rf"|(?:verdubbel|ver{_DUTCH_PART}voudig|halver)(?:en|ing))"
)

_GAP = rf"(?:{_H}+|-)"

_WORDS = (
    rf"(?i:(?<!non-)(?:(?:{_CARDINAL}|{_SCALE})(?:-?fold)?|{_PORTION}|{_MANIFOLD}"
    rf"|(?:an?|one|een){_GAP}{_ORDINAL}"
    rf"|one(?={_GAP}(?:{_SCALE}|{_PORTION}|point(?!\w)|and{_GAP}an?{_GAP}{_PORTION})))(?!\w)"
    rf"(?:(?:{_GAP}(?:point{_GAP}|and{_GAP}an?{_GAP}(?={_PORTION}))?"
    rf"|(?<=dred|sand|lion){_GAP}and{_GAP})"
    rf"(?:{_CARDINAL}|{_SCALE}|{_PORTION}|{_ORDINAL}|one)(?!\w))*"
    rf"|one(?=(?:{_H}+|-)(?-i:{_UNIT})))"
)

_NEGATIVE = r"(?i:minus|negative|min|negatie(?:f|ve))"

_SIGN = rf"(?:(?<![\w)\]])[+{_MINUS}]|[±~≈]{_H}?|(?:{_NEGATIVE}|(?i:plus)){_H}+)?"

_AMOUNT = rf"{_SIGN}(?:(?<!\w){_FIGURE}|(?<!\w){_WORDS})(?:(?:{_H}+|-)?{_UNIT})?"

_TO = rf"(?:{_H}*(?:[\u2013\u2014±…{_MINUS}]|\.\.\.?){_H}*|{_H}+to{_H}+)"

_WRITTEN = re.compile(rf"{_AMOUNT}(?:{_TO}{_AMOUNT}){{0,3}}")

_REFERENCE = re.compile(r"(?P<tick>`?)\[\[(?P<of>[^\[\]\n]{1,500})\]\](?P=tick)")

_TICKED = re.compile(r"(?<!`)`(?P<word>[^`\n]{1,500})`(?!`)")

# Names that no number stands in, though a digit does.
_FIXED = re.compile(rf"(?<![\w.,/^{_CROSS}·+{_MINUS}])(?:2D|3D|H2O)(?!\w)")

# A sign and a unit beside a linked number would change what the stored value says.
_SIGNED = re.compile(rf"(?<![\w)\]])[{_MINUS}](?=\**\Z)|(?<!\w){_NEGATIVE}(?={_H}+\**\Z)")
_MEASURED = re.compile(rf"(?P<between>\**(?:{_H}+|-)?){_UNIT}")

# A span of code, which stays, or a link: to an address without a space, and a title after it.
_LINK = re.compile(
    r"(?P<code>(?<!`)(?P<ticks>`+)(?!`)[^\n]*?(?<!`)(?P=ticks)(?!`))"
    r"|!?\[(?P<words>(?:[^\[\]\n]|\[\[[^\[\]\n]*\]\])*)\]"
    r"\([ \t]*(?:<[^<>\n]*>|(?:[^\s()]|\([^\s()]*\))*)"
    r"(?:[ \t]+(?:\"[^\"\n]*\"|'[^'\n]*'))?[ \t]*\)"
)

_MARKER = re.compile(r"(?P<indent>[ \t>]*)(?P<number>[0-9]{1,9})[.)](?=[ \t]+\S)")

_FENCE = re.compile(r"[ \t>]*(?:```|~~~)")


def checked(
    text: str, had: Mapping[str, Had], names: Collection[str], now: Now
) -> tuple[Part, ...]:
    """Return the assistant's text in parts, with each number linked to its source or marked.

    A reference ``[[a3/record/quantities/current_A]]`` to a number of a run or of a setting, in an
    answer that the conversation has had, gives a linked part. It names an entry of a list, as in
    ``[[a4/values/electrolyte.concentration_M/value]]``, and a place in a list of several named
    entries is no reference. Every other number is marked, one that equals a stored number too.
    Numbered lists become dashes, and a link or an image its words.

    Parameters
    ----------
    had
        The answers that the conversation has had, by the names it gave them, as ``a3``.
    names
        The names it has met: items, runs, quantities, case paths and actions. One within
        backticks stays as it is, but for one that opens with a digit, since it reads as a number.
    now
        What the project holds at this moment, asked for each linked number of a setting.
    """
    text, parts, place = _plain(text), list[Part](), 0
    for found, part in _held(text, had, names, now):
        parts += _marked(text[place : found.start()], parts, part)
        parts.append(part)
        place = found.end()
    parts += _marked(text[place:], parts, None)
    return tuple(_joined(parts))


def _plain(text: str) -> str:
    lines, fenced, listed = [], False, True
    for each in text.split("\n"):
        fence = _FENCE.match(each) is not None
        fenced ^= fence
        line = each if fenced or fence else _unlinked(each)
        marker = None if fenced else _MARKER.match(line)
        # As Markdown has it: within a paragraph, a list begins with 1 alone.
        if marker is not None and (listed or marker["number"] == "1"):
            lines.append(f"{marker['indent']}-{line[marker.end() :]}")
            listed = True
            continue
        if not line.strip(" \t>"):
            listed = True
        elif marker is not None or not line[:1].isspace():
            listed = False
        lines.append(line)
    return "\n".join(lines)


def _unlinked(line: str) -> str:
    # Again for a link around an image.
    while (shorter := _LINK.sub(lambda found: found["code"] or found["words"], line)) != line:
        line = shorter
    return line


def _held(
    text: str, had: Mapping[str, Had], names: Collection[str], now: Now
) -> Iterator[tuple[re.Match[str], Part]]:
    # The references, linked or marked, and the names that stay as they are, in their order.
    spans = [
        *((found, _linked(found, had, now)) for found in _REFERENCE.finditer(text)),
        *(
            (found, Part(kind="text", text=found[0]))
            for found in _TICKED.finditer(text)
            if found["word"] in names and _opens_with_a_letter(found["word"])
        ),
        *((found, Part(kind="text", text=found[0])) for found in _FIXED.finditer(text)),
    ]
    end = 0
    for found, part in sorted(spans, key=lambda span: (span[0].start(), -span[0].end())):
        if found.start() >= end:
            yield found, part
            end = found.end()


def _opens_with_a_letter(name: str) -> bool:
    return next((each.isalpha() for each in name if each.isalnum()), False)


# What a row of an answer holds of the quantity or the path that it names beside it.
_HELD = _ESTIMATED | {"left", "right", "model", "study", "relative_difference"}


def named_by(reference: str, had: Mapping[str, Had]) -> str | None:
    """Return the quantity or the case path of a linked number, by its text; None where unknown.

    A row that names its quantity or its path beside the number gives that name, and any other
    number the last name on the way to it, an ion's current as ``currents_A.<ion>``.
    """
    found = _REFERENCE.fullmatch(reference)
    if found is None:
        return None
    name, *path = found["of"].strip().split("/")
    written = [key.replace("~1", "/").replace("~0", "~") for key in path]
    data = had[name].data if name in had else None
    keys = _placed(data, written, counted=True) or written
    for end in range(len(keys) - 1, 0, -1):
        if keys[end] in _HELD:
            row = _below(data, keys[:end])
            beside = (_below(row, (key,)) for key in ("name", "quantity", "path"))
            of = next((each for each in beside if isinstance(each, str)), None)
            if of is not None:
                return of
    names = [key for key in keys if not key.isdigit() and key not in _HELD]
    if not names:
        return None
    return (
        ".".join(names[-2:]) if len(names) > 1 and names[-2].endswith("currents_A") else names[-1]
    )


def _linked(found: re.Match[str], had: Mapping[str, Had], now: Now) -> Part:
    marked = Part(kind="marked", text=found[0])
    name, *path = found["of"].strip().split("/")
    answer, keys = had.get(name), [key.replace("~1", "/").replace("~0", "~") for key in path]
    if answer is None or not keys or "validated_default" in keys:
        return marked
    placed = _placed(answer.data, keys)
    if placed is None:
        return marked
    keys = placed
    value = _number(_below(answer.data, keys))
    source = SOURCES.get(answer.action)
    place = None if value is None or source is None else source(answer.data, keys)
    if value is None or place is None:
        return marked
    changed = False
    if place.field is not None:
        field, *rest = place.field
        held = now(place.of.names[0], place.of.path or "", field)
        changed = _number(_below(held, rest)) != value
    return Part(
        kind="linked", text=found[0], value=value, unit=place.unit, of=place.of, changed=changed
    )


def _marked(text: str, before: Sequence[Part], after: Part | None) -> Iterator[Part]:
    # The parts of a text that holds no reference, between the parts that stand beside it.
    start, end, last = 0, len(text), ""
    if before and before[-1].kind == "linked" and (unit := _MEASURED.match(text)) is not None:
        start = unit.end()
        yield Part(kind="text", text=unit["between"])
        yield Part(kind="marked", text=text[unit.end("between") : start])
    if after is not None and after.kind == "linked":
        sign = _SIGNED.search(text, start)
        if sign is not None:
            end, last = sign.start(), sign[0]
    place = start
    for found in _WRITTEN.finditer(text, start, end):
        yield from _digits(text[place : found.start()])
        yield Part(kind="marked", text=found[0])
        place = found.end()
    yield from _digits(text[place:end])
    if last:
        yield Part(kind="marked", text=last)
        yield Part(kind="text", text=text[end + len(last) :])


def _digits(text: str) -> Iterator[Part]:
    # What no pattern took, such as a digit in a word, a superscript or a Roman numeral.
    place = 0
    for at, each in enumerate(text):
        if unicodedata.category(each).startswith("N"):
            yield Part(kind="text", text=text[place:at])
            yield Part(kind="marked", text=each)
            place = at + 1
    yield Part(kind="text", text=text[place:])


def _joined(parts: Sequence[Part]) -> Iterator[Part]:
    # Texts side by side as one, and the marked digits that _digits gives one by one.
    held: Part | None = None
    for part in parts:
        if not part.text:
            continue
        if held is not None and held.kind == part.kind != "linked":
            held = Part(kind=held.kind, text=held.text + part.text)
            continue
        if held is not None:
            yield held
        held = part
    if held is not None:
        yield held
