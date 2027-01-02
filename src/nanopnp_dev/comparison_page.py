"""The documentation's validation page and its figure's data, written from the committed record."""

from __future__ import annotations

import json
import math
import re
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from typing import Literal

from nanopnp_dev.comparison.accepted import read_accepted
from nanopnp_dev.comparison.cases import CLYA_AS
from nanopnp_dev.comparison.judge import Table, Verdict, judge
from nanopnp_dev.comparison.marks import Marks, marks_file, read_marks
from nanopnp_dev.comparison.quantities import MARK_OF, significant
from nanopnp_dev.comparison.record import Record, read_record, record_file
from nanopnp_dev.comparison.sets import KNOWN, Model
from nanopnp_dev.comparison.tables import read_tables

__all__ = ["PAGE_SCHEMA", "Row", "page_data", "render_page", "rows"]

PAGE_SCHEMA = "nanopnp/comparison-page/v0.11"
"""The schema by which the documentation's viewer knows the figure's data."""

Group = Literal["paper", "excess", "ablation", "measured"]

_GROUP_OF: Mapping[Table, Group] = {
    "VAL-16": "paper",
    "VAL-17": "paper",
    "VAL-10": "excess",
    "ablation": "ablation",
    "measured": "measured",
    "reversal": "measured",
}

_GROUPS: Mapping[Group, tuple[str, str]] = {
    "paper": ("Flows and averages against the paper", ""),
    "excess": ("Classical model against the paper", ""),
    "ablation": ("Models without one correction against the paper", ", one correction off"),
    "measured": ("Full model against the measurements", ", measured"),
}
"""Each group's title, and what its quantities' names gain beside another group's."""

_MODELS: Mapping[Model, str] = {
    "full": "Full (ePNP-NS)",
    "classical": "Classical (PNP-NS)",
    "no-concentration": "No concentration corrections",
    "no-wall": "No wall corrections",
    "no-steric": "No ion size",
}

_WORDS: Mapping[str, str] = {
    "pass": "Within its limit",
    "accepted": "Accepted miss",
    "miss": "Miss",
    "shown": "Not judged",
}
"""The verdicts that come with a difference, in the order in which the page names them."""


@dataclass(frozen=True)
class _Quantity:
    name: str
    unit: str
    factor: float


_QUANTITIES: Mapping[str, _Quantity] = {
    "current_A": _Quantity("Ionic current", "pA", 1e12),
    "conductance_S": _Quantity("Conductance", "nS", 1e9),
    "transport_number": _Quantity("Na⁺ transport number", "", 1.0),
    "eof_m3_s": _Quantity("Water flow", "nm³/ns", 1e18),
    "rectification": _Quantity("Rectification ratio", "", 1.0),
    "cation_mean_M": _Quantity("Mean Na⁺ concentration", "M", 1.0),
    "anion_mean_M": _Quantity("Mean Cl⁻ concentration", "M", 1.0),
    "pore_charge_e": _Quantity("Ions' charge in the pore", "e", 1.0),
    "pore_wall_charge_e": _Quantity("Ions' charge near the wall", "e", 1.0),
    "pore_bulk_charge_e": _Quantity("Ions' charge off the wall", "e", 1.0),
    "potential_below_V": _Quantity("Potential below 1.6 nm", "mV", 1e3),
    "potential_between_V": _Quantity("Potential, 1.6 to 8 nm", "mV", 1e3),
    "potential_above_V": _Quantity("Potential above 8 nm", "mV", 1e3),
    "excess": _Quantity("Excess of the current", "%", 100.0),
    "junction_potential_V": _Quantity("Reversal potential", "mV", 1e3),
    "permeability_ratio": _Quantity("Permeability ratio", "", 1.0),
}

_COMMITS = "https://github.com/willemsk/nanopnp/commit"
_TREE = "https://github.com/willemsk/nanopnp/blob/main"


@dataclass(frozen=True)
class Row:
    """One compared number of the page.

    Parameters
    ----------
    error
        Ours less the reference, over the reference; None where the reference is zero.
    share
        The size of the difference over the largest that passes; None where no limit is set.
    by_amount
        Whether the limit is a fixed amount, because the reference is small.
    """

    found: Verdict
    ours: float
    reference: float
    error: float | None
    share: float | None
    by_amount: bool

    @property
    def group(self) -> Group:
        """The part of the page that the number belongs to."""
        return _GROUP_OF[self.found.table]

    @property
    def quantity(self) -> _Quantity:
        """The quantity's name and its unit on the page."""
        return _QUANTITIES[self.found.quantity]


def rows(verdicts: Iterable[Verdict], marks: Marks) -> list[Row]:
    """Return each number that has a difference from its reference, in the page's order."""
    groups, names = list(_GROUPS), list(_QUANTITIES)
    made = []
    for one in verdicts:
        if one.ours is None or one.reference is None or one.difference is None:
            continue
        name = MARK_OF.get(one.quantity)
        mark = None if name is None or _GROUP_OF[one.table] != "paper" else marks.marks[name]
        made.append(
            Row(
                found=one,
                ours=one.ours,
                reference=one.reference,
                error=(one.ours - one.reference) / one.reference if one.reference else None,
                share=None if one.allowed is None else one.share,
                by_amount=mark is not None
                and mark.floor is not None
                and mark.floor.floor > mark.mark * abs(one.reference),
            )
        )
    return sorted(made, key=lambda row: (groups.index(row.group), names.index(row.found.quantity)))


def _judged_again(record: Record, marks: Marks) -> list[Verdict]:
    return judge("full", record.points(), marks, read_tables())


# --- the figure's data -----------------------------------------------------------------------


def _rounded(value: float | None, digits: int) -> float | None:
    return None if value is None else significant(value, digits)


def _figure(record: Record, found: Sequence[Row]) -> dict[str, object]:
    strips: dict[tuple[Group, str], int] = {}
    models, words = list(_MODELS), list(_WORDS)
    held = []
    for row in found:
        one, unit = row.found, row.quantity
        held.append(
            [
                strips.setdefault((row.group, one.quantity), len(strips)),
                models.index(one.model),
                one.concentration_M,
                round(1e3 * one.bias_V, 6),
                _rounded(row.ours * unit.factor, 6),
                _rounded(row.reference * unit.factor, 6),
                _rounded(None if row.error is None else 100 * row.error, 4),
                _rounded(row.share, 4),
                words.index(one.verdict),
                int(row.by_amount),
            ]
        )
    return {
        "schema": PAGE_SCHEMA,
        "commit": record.commit,
        "groups": [{"key": key, "title": title} for key, (title, _) in _GROUPS.items()],
        "quantities": [
            {
                "name": _QUANTITIES[name].name + _GROUPS[group][1],
                "unit": _QUANTITIES[name].unit,
                "group": group,
            }
            for group, name in strips
        ],
        "models": list(_MODELS.values()),
        "verdicts": [{"key": key, "name": name} for key, name in _WORDS.items()],
        "columns": [
            "quantity",
            "model",
            "salt_M",
            "bias_mV",
            "ours",
            "reference",
            "error_percent",
            "share_of_limit",
            "verdict",
            "limit_is_an_amount",
        ],
        "rows": held,
    }


def page_data(record: Record | None = None, marks: Marks | None = None) -> str:
    """Return the data of the page's figure as JSON, a compared number to a line."""
    record = read_record(record_file(CLYA_AS)) if record is None else record
    marks = read_marks(marks_file(CLYA_AS)) if marks is None else marks
    made = _figure(record, rows(_judged_again(record, marks), marks))
    lines = ",\n".join(json.dumps(row) for row in made.pop("rows"))  # type: ignore[attr-defined]
    head = json.dumps(made, ensure_ascii=False)
    return f'{head[:-1]}, "rows": [\n{lines}\n]}}\n'


# --- the page --------------------------------------------------------------------------------


def _table(head: Sequence[str], body: Iterable[Sequence[str]], *, words: int = 1) -> list[str]:
    align = ["---"] * words + ["---:"] * (len(head) - words)
    lines = [head, align, *body]
    return [*(f"| {' | '.join(line)} |" for line in lines), ""]


def _number(value: float, digits: int) -> str:
    text = f"{value:.{digits}g}"
    plain = f"{float(text):f}".rstrip("0").rstrip(".") if "e" in text else text
    return plain.replace("-", "\u2212")


def _percent(value: float) -> str:
    """Return a share in per cent, rounded up in its second digit, so that it bounds the value."""
    if value <= 0.0:
        return "0%"
    step = 10.0 ** (math.floor(math.log10(100 * value)) - 1)
    return f"{_number(math.ceil(100 * value / step - 1e-9) * step, 2)}%"


def _below(values: Iterable[float], share: float) -> float:
    """Return the least of the values that no less than this share of them do not pass."""
    ordered = sorted(values)
    return ordered[max(math.ceil(share * len(ordered)) - 1, 0)]


def _errors(found: Iterable[Row]) -> list[float]:
    return [abs(row.error) for row in found if row.error is not None]


def _count(found: Iterable[Row], *verdicts: str) -> int:
    return sum(row.found.verdict in verdicts for row in found)


def _millivolts(bias_V: float) -> str:
    return _number(1e3 * bias_V, 6)


def _with_unit(text: str, unit: str) -> str:
    return f"{text}{'' if unit in ('', '%') else ' '}{unit}"


def _limit(name: str, marks: Marks) -> str:
    mark, quantity = marks.marks[MARK_OF[name]], _QUANTITIES[name]
    if mark.kind == "absolute":
        return _with_unit(_number(mark.mark * quantity.factor, 2), quantity.unit)
    share = f"{_number(100 * mark.mark, 3)}%"
    if mark.floor is None:
        return share
    return f"{share} or {_with_unit(_number(mark.floor.floor * quantity.factor, 2), quantity.unit)}"


def _groups_of(found: Iterable[Row]) -> dict[tuple[Group, str], list[Row]]:
    by_quantity: dict[tuple[Group, str], list[Row]] = {}
    for row in found:
        by_quantity.setdefault((row.group, row.found.quantity), []).append(row)
    return by_quantity


def _spread(own: Sequence[Row]) -> tuple[str, str, str]:
    errors, shares = _errors(own), [row.share for row in own if row.share is not None]
    return (
        _percent(_below(errors, 0.5)) if errors else "",
        _percent(_below(errors, 0.95)) if errors else "",
        _number(max(shares), 3) if shares else "",
    )


def _by_quantity(judged: Sequence[Row], marks: Marks) -> list[str]:
    body = [
        (
            _QUANTITIES[name].name,
            _limit(name, marks),
            f"{len(own):,}",
            f"{_count(own, 'pass'):,}",
            f"{_count(own, 'accepted'):,}",
            f"{_count(own, 'miss'):,}",
            *_spread(own),
        )
        for (_, name), own in _groups_of(judged).items()
    ]
    head = (
        "Quantity",
        "Limit",
        "Judged",
        "Within",
        "Accepted misses",
        "Other misses",
        "Median error",
        "95% of errors within",
        "Largest, of its limit",
    )
    return _table(head, body)


def _by_group(found: Sequence[Row]) -> list[str]:
    body = [
        (
            _GROUPS[group][0],
            _QUANTITIES[name].name,
            f"{len(own):,}",
            f"{_count(own, 'pass'):,}",
            f"{_count(own, 'miss', 'accepted'):,}",
            f"{_count(own, 'shown'):,}",
            *_spread(own),
        )
        for (group, name), own in _groups_of(found).items()
        if group != "paper"
    ]
    head = (
        "Comparison",
        "Quantity",
        "Compared",
        "Within",
        "Misses",
        "Not judged",
        "Median error",
        "95% of errors within",
        "Largest, of its limit",
    )
    return _table(head, body, words=2)


# A cause's identifiers of the project's own records, which a reader of the page has no use for.
_RECORDS = re.compile(r"\s*\((?:REV|RUL)-[^)]*\)")


def _cause(words: str) -> str:
    words = re.sub(r"-(?=\d)", "\u2212", _RECORDS.sub("", words))
    label = "Cause" if words.startswith("Not known") else "Likely cause"
    return f"{label}: {words[0].lower()}{words[1:]}"


def _accepted(found: Sequence[Row], causes: Mapping[str, str]) -> list[str]:
    lines: list[str] = []
    taken = [row for row in found if row.found.verdict == "accepted"]
    for ruling in causes:
        own = [row for row in taken if row.found.item == ruling]
        if not own:
            continue
        salts = sorted({row.found.concentration_M for row in own})
        at = " and ".join(f"{salt:g}" for salt in salts)
        where = f"at {at} M" if len(salts) < 3 else f"from {salts[0]:g} to {salts[-1]:g} M"
        lines += [
            f"**{len(own)} misses {where}.** {_cause(causes[ruling])}",
            "",
            f'??? note "The {len(own)} misses {where}, largest first"',
            "",
        ]
        table = _table(
            ("Quantity", "Salt, M", "Voltage, mV", "`nanopnp`", "Paper", "Error", "Of its limit"),
            (
                (
                    row.quantity.name,
                    f"{row.found.concentration_M:g}",
                    _millivolts(row.found.bias_V),
                    _with_unit(_number(row.ours * row.quantity.factor, 4), row.quantity.unit),
                    _with_unit(_number(row.reference * row.quantity.factor, 4), row.quantity.unit),
                    "" if row.error is None else f"{_number(100 * row.error, 2)}%",
                    _number(row.share or 0.0, 3),
                )
                for row in sorted(own, key=lambda row: -(row.share or 0.0))
            ),
        )
        lines += [f"    {line}" if line else "" for line in table]
    return lines


def _cards(judged: Sequence[Row]) -> list[str]:
    largest = max(row.share or 0.0 for row in judged)
    cards = [
        (f"{len(judged):,}", "flows and averages judged against the paper"),
        (f"{_count(judged, 'pass'):,}", "within their limit"),
        (f"{_count(judged, 'accepted'):,}", "misses accepted on record"),
        (_number(largest, 2), "times its limit, the largest difference"),
    ]
    lines = ['<div class="grid cards" markdown>', ""]
    for figure, words in cards:
        lines += [f"-   **{figure}**", "", f"    {words}", ""]
    return [*lines, "</div>", ""]


def _misses(judged: Sequence[Row]) -> str:
    accepted, other = _count(judged, "accepted"), _count(judged, "miss")
    if not accepted + other:
        return "None lies outside."
    if not other:
        return (
            f"The other {accepted:,} miss it. The author of `nanopnp` accepted each of them on "
            "record, at its size, and [they are listed below](#accepted-misses)."
        )
    return (
        f"The other {accepted + other:,} miss it. The author of `nanopnp` accepted {accepted:,} of "
        f"them on record, at their sizes, and [they are listed below](#accepted-misses). {other:,} "
        "are not accepted, and are marked as misses in the figure."
    )


def _unsolved(record: Record) -> list[str]:
    places = []
    for solve in record.solves:
        if solve.outcome == "solved":
            continue
        trans = "" if solve.trans_M is None else f" cis and {solve.trans_M:g} M trans"
        places.append(
            f"{_MODELS[solve.model]} at {solve.concentration_M:g} M{trans} and "
            f"{_millivolts(solve.bias_V)} mV"
        )
    return [f"These solves gave no result to compare: {'; '.join(places)}.", ""] if places else []


def render_page(
    record: Record | None = None, marks: Marks | None = None, *, data: str = "validation.json"
) -> str:
    """Return the page as Markdown.

    Parameters
    ----------
    record, marks
        What is judged, and how close each quantity must come; the committed files by default.
    data
        The link from the page to the figure's data.
    """
    record = read_record(record_file(CLYA_AS)) if record is None else record
    marks = read_marks(marks_file(CLYA_AS)) if marks is None else marks
    verdicts = _judged_again(record, marks)
    found = rows(verdicts, marks)
    judged = [row for row in found if row.group == "paper" and row.found.verdict != "shown"]
    salts = [row.found.concentration_M for row in judged]
    volts = max(abs(row.found.bias_V) for row in judged)
    errors = _errors(judged)
    clause = "specification/07-verification/04-tier-3.md"
    versions = record.machine.get("versions")
    version = versions.get("nanopnp") if isinstance(versions, Mapping) else None
    lines: list[str] = [
        # The tables and the plots take the room of the page's own contents.
        "---",
        "hide:",
        "  - toc",
        "---",
        "",
        "# Validation against published results",
        "",
        "This page compares `nanopnp` with the published simulations of the ClyA-AS nanopore in",
        "NaCl ([Willems et al. (2020)](../../reference/bibliography.md#willems2020)), and with the",
        f"currents measured through it. It covers {len(set(salts))} salt concentrations from "
        f"{min(salts):g} to {max(salts):g} M",
        f"and voltages up to ±{_millivolts(volts)} mV. Every number, plot and table is written "
        "from the record",
        "of the latest full comparison each time the documentation is built.",
        "",
        "## Agreement with the paper",
        "",
        *_cards(judged),
        f"Half of the results differ from the paper's by at most {_percent(_below(errors, 0.5))}, "
        f"and 95% of them by at most {_percent(_below(errors, 0.95))}.",
        f"{_count(judged, 'pass'):,} of {len(judged):,} lie within their limit. {_misses(judged)}",
        "",
        *_unsolved(record),
        "Each quantity has one limit for every salt and voltage, set before any of these results",
        f"was compared. The flows at {len(KNOWN)} points were compared earlier, so they are shown "
        "and not judged.",
        "",
        *_by_quantity(judged, marks),
        "## All comparisons",
        "",
        '<figure class="np-explainer" markdown="1">',
        "",
        "With JavaScript enabled, two plots stand here: every comparison by quantity, and one",
        "quantity against the salt concentration, with a table of the values. The values are in",
        f"[the data file]({data}).",
        "",
        "</figure>",
        "",
        "## Accepted misses",
        "",
        "An accepted miss is still a miss: the result lies outside its limit. A new miss, or one",
        "larger than listed here, fails the comparison.",
        "",
        *_accepted(found, read_accepted().causes()),
        "## Classical model, single corrections and measurements",
        "",
        "The same solves are set beside more of the published results. The classical model is",
        "judged by how much more current it gives than the full model. The models without one",
        "correction are shown and not judged. A measured current is missed where the difference is",
        "larger than both two standard deviations of the measurement and 5% of the current.",
        "",
        *_by_group(found),
        "## Definitions and source",
        "",
        "- **Error:** the result of `nanopnp` less the reference, divided by the reference. Where",
        "  a reference is close to zero, as the ions' charge off the wall at 5 M, a small",
        "  difference is a large error in per cent.",
        "- **Of its limit:** the size of the difference divided by the largest one that passes,",
        "  so that 1 is the limit. The limit of the transport number is an amount. That of a",
        "  charge or a potential is a percentage or an amount, whichever allows more.",
        "- **Conductance:** the current divided by the voltage, so it has the current's error.",
        "- **Potential:** the averaged potential at 0 mV, at its lowest in each of three parts of",
        "  the pore's height.",
        f"- **Limits:** [section 7.4 of the specification]({clause}) says how each was set.",
        f"- **Source:** [the record]({_TREE}/docs/project/{record_file(CLYA_AS).name}) of "
        f"{len(record.solves):,} solves"
        + (f", computed with `nanopnp` {version}" if version else "")
        + f" on [commit {record.commit[:7]}]({_COMMITS}/{record.commit}).",
    ]
    return "\n".join(lines) + "\n"
