"""The documentation's validation page: its numbers are the record's and the tables' own."""

from __future__ import annotations

import json
from collections import Counter

import pytest

from nanopnp_dev.comparison.accepted import read_accepted
from nanopnp_dev.comparison.cases import CLYA_AS
from nanopnp_dev.comparison.judge import judge
from nanopnp_dev.comparison.marks import marks_file, read_marks
from nanopnp_dev.comparison.record import read_record, record_file
from nanopnp_dev.comparison.tables import read_tables
from nanopnp_dev.comparison_page import page_data, render_page, rows

_PAPER = ("VAL-16", "VAL-17")


def test_ver158_the_page_sets_each_result_beside_its_own_published_value() -> None:
    record, marks, tables = (
        read_record(record_file(CLYA_AS)),
        read_marks(marks_file(CLYA_AS)),
        read_tables(),
    )
    found = rows(judge("full", record.points(), marks, tables), marks)
    solved = {
        (key.model, *key.at): point.values
        for key, point in record.points().items()
        if key.trans_M is None
    }
    checked = 0
    for row in found:
        one = row.found
        if one.table in _PAPER and one.quantity != "rectification":
            flows = tables.flows["full"].get(one.at, {})
            own = {**flows, **tables.averages.get(one.at, {})}[one.quantity]
            # The reference and our value are each read where neither the judge nor the page did it.
            assert row.reference == own
            assert row.ours == solved[(one.model, *one.at)][one.quantity]
            assert row.error == pytest.approx(row.ours / own - 1.0, rel=1e-9, abs=1e-15)
            checked += 1
    # Every verdict of the record on the paper's tables but the rectifications', and none twice.
    held = [
        (quantity, word)
        for solve in record.solves
        for table, verdicts in solve.verdicts.items()
        if table in _PAPER
        for quantity, (word, _) in verdicts.items()
    ]
    assert checked == sum(quantity != "rectification" for quantity, _ in held) > 1500
    words = Counter(row.found.verdict for row in found if row.group == "paper")
    assert words == Counter(word for _, word in held)
    data = json.loads(page_data(record, marks))
    assert len(data["rows"]) == len(found)


def test_ver158_the_page_follows_the_record_and_hides_no_miss() -> None:
    record, marks = read_record(record_file(CLYA_AS)), read_marks(marks_file(CLYA_AS))
    page = render_page(record, marks)
    misses = sum(len(ruling.misses) for ruling in read_accepted().rulings)
    # A miss has a line of its own, its seven cells in the folded table under its cause.
    lines = [line for line in page.splitlines() if line.startswith("    | ")]
    assert len(lines) == misses + 2 * len(read_accepted().rulings)
    assert page.count("no run has tested") == 2
    assert page.count("Likely cause: the fixed charge") == page.count(" Cause: not known.") == 1
    assert "RUL-" not in page and "REV-" not in page and "are not accepted" not in page

    at = next(
        index
        for index, solve in enumerate(record.solves)
        if solve.verdicts.get("VAL-16", {}).get("current_A", ("", None))[0] == "pass"
    )
    solve = record.solves[at]
    moved = solve.model_copy(
        update={"values": {**solve.values, "current_A": 1.5 * solve.values["current_A"]}}
    )
    later = record.model_copy(
        update={"solves": (*record.solves[:at], moved, *record.solves[at + 1 :])}
    )
    changed = render_page(later, marks)
    assert "are not accepted, and are marked as misses" in changed
    words = [row[8] for row in json.loads(page_data(later, marks))["rows"]]
    before = [row[8] for row in json.loads(page_data(record, marks))["rows"]]
    assert words.count(2) > before.count(2)


def test_ver158_the_page_names_the_solve_that_gave_no_result_and_no_other() -> None:
    # A rectification or an excess falls with either of its two solves, and the other one solved.
    record, marks = read_record(record_file(CLYA_AS)), read_marks(marks_file(CLYA_AS))
    assert "gave no result" not in render_page(record, marks)
    lost = [("full", 0.5, -0.15, None), ("full", 1.0, 0.0, 0.15)]
    solves = tuple(
        solve.model_copy(update={"outcome": "refused", "reason": "a gate", "values": {}})
        if (solve.model, solve.concentration_M, solve.bias_V, solve.trans_M) in lost
        else solve
        for solve in record.solves
    )
    page = render_page(record.model_copy(update={"solves": solves}), marks)
    (line,) = (line for line in page.splitlines() if "gave no result" in line)
    named = line.removeprefix("These solves gave no result to compare: ").rstrip(".").split("; ")
    assert sorted(named) == [
        "Full (ePNP-NS) at 0.5 M and \u2212150 mV",
        "Full (ePNP-NS) at 1 M cis and 0.15 M trans and 0 mV",
    ]
