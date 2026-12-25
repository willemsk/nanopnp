"""The checks of the storyboard's own diagrams, and of its count of each slide's words."""

from __future__ import annotations

import json
from math import prod
from typing import Any

from from_storyboard import levels
from rows import Row, checks
from sources import REPORT_OUT, SPIKES, Reader, stated
from storyboard import counted, storyboard
from visuals import VISUALS

PARAMETERS = ("NaCl concentration", "Pore radius", "Wall charge", "Membrane thickness")


@checks("D2-03")
def _groups(table: dict[str, Any], reader: Reader) -> list[Row]:
    brief = reader.text(SPIKES["2"], "brief.md")
    cells = json.loads((REPORT_OUT / "pages" / "data" / "S2-1.json").read_text("utf-8"))["cells"]
    drawn = {(salt, r) for salt in table["concentration_M"] for r in table["radius_nm"]}
    judged = {(each["concentration_M"], each["radius_nm"]) for each in cells}
    in_one = table["wall_charges"] * table["thicknesses"]
    limits = ", ".join(table["limits"])
    pores = stated(brief, r"of (\d+) designs")[1]
    total = str(len(drawn) * in_one)
    return [
        Row("D2-03", "The groups, and S2-1's cells", "30", str(len(drawn)), drawn == judged),
        Row("D2-03", "The pores of one group, as its label says", "15", str(in_one), in_one == 15),
        Row("D2-03", "The pores of all groups", pores, total, total == pores),
        Row("D2-03", "The limits", "0.90, 0.80, 0.50", limits, limits == "0.90, 0.80, 0.50"),
    ]


@checks("D2-08")
def _circuits(table: dict[str, Any], reader: Reader) -> list[Row]:
    held = json.loads((REPORT_OUT / "pages" / "data" / "S2-1.json").read_text("utf-8"))
    scored = [f"{held[key]:.3f}" for key in ("pooled", "median", "lowest")]

    def row(what: str, source: str, drawn: list[str]) -> Row:
        return Row("D2-08", what, source, ", ".join(drawn), ", ".join(drawn) == source)

    return [
        row("The ranking test as registered", "0.938, 0.864, 0.093", table["registered"]),
        row("The same, computed for S2-1", ", ".join(table["registered"]), scored),
        row("With one series for the total current", "0.975, 0.907, 0.629", table["exploratory"]),
        row("The limits", "0.90, 0.80, 0.50", table["limits"]),
    ]


@checks("D2b-05")
def _sets(table: dict[str, Any], reader: Reader) -> list[Row]:
    rows = []
    for held in table["sets"]:
        brief = reader.text(SPIKES[held["spike"]], "brief.md")
        size = prod(len(levels(brief, each)) for each in PARAMETERS)
        what = f"Spike {held['spike']}'s pores, as the product of its levels"
        rows.append(Row("D2b-05", what, str(held["pores"]), str(size), size == held["pores"]))
    seen, fresh = table["sets"]
    shared = set(seen["concentration_M"]) & set(fresh["concentration_M"])
    between = all(
        min(seen[key]) <= each <= max(seen[key])
        for key in ("concentration_M", "radius_nm")
        for each in fresh[key]
    )
    rows.append(
        Row(
            "D2b-05",
            "Concentrations that both sets have",
            "none",
            str(shared or "none"),
            not shared,
        )
    )
    said = "yes" if between else "no"
    rows.append(Row("D2b-05", "Every new level lies at or between seen ones", "yes", said, between))
    return rows


@checks("D2b-07")
def _kept(table: dict[str, Any], reader: Reader) -> list[Row]:
    def row(what: str, source: str, drawn: str) -> Row:
        return Row("D2b-07", what, source, drawn, drawn == source)

    report = reader.text(SPIKES["2b"], "report.md")
    whole, above = table["rows"]
    said = stated(
        report, r"keeps (\d+) of the (\d+) best designs and one near-best design in place"
    )
    fewer = stated(report, r"1 nm it keeps (\d+) of (\d+), which is ([\d.]+)")
    stated(report, r'"9 of 12" needs no correction: no near-best design is counted there')
    stated(report, r"0.8 of the median both terms keep every one of the best designs, with no")
    # The same recalls, as I2b-1's table has them from the scorer's own marks.
    held = json.loads((REPORT_OUT / "pages" / "data" / "I2b-1.json").read_text("utf-8"))
    marks = held["marks"]["corrected"]

    def recall(within: str, model: str) -> dict[str, str]:
        (found,) = (each for each in marks[within][model] if each["mark"] == "M4")
        (each,) = (n for n in found["numbers"] if n["name"] == "recall, t+, admitted")
        return each

    limit = float(recall("whole", "W2")["limit"].removeprefix("\u2265 "))
    needed = [
        min(n for n in range(each["best"] + 1) if n / each["best"] >= limit)
        for each in table["rows"]
    ]
    lower = [each["lower"] for each in table["rows"]]
    drawn = [
        f"{each['kept']} of {each['best']}, {each['near']} near-best"
        for each in (*table["rows"], *lower)
    ]
    return [
        row(
            "W2 on all pores, kept and near-best", f"{said[1]} of {said[2]}, 1 near-best", drawn[0]
        ),
        row("W2 on 1 nm and above", f"{fewer[1]} of {fewer[2]}, 0 near-best", drawn[1]),
        row(
            "The same at 0.8 of the median",
            "20 of 20, 0 near-best; 12 of 12, 0 near-best",
            "; ".join(drawn[2:]),
        ),
        row(
            "W2's recall, and I2b-1's",
            ", ".join(recall(w, "W2")["text"] for w in marks),
            f"{whole['recall']}, {above['recall']}",
        ),
        row(
            "W1's recall, and I2b-1's",
            ", ".join(recall(w, "W1")["text"] for w in marks),
            ", ".join(table["W1"]),
        ),
        row(
            "The least count that meets the limit",
            ", ".join(map(str, needed)),
            f"{whole['needed']}, {above['needed']}",
        ),
    ]


@checks("D2b-10")
def _classes(table: dict[str, Any], reader: Reader) -> list[Row]:
    def row(what: str, source: str, drawn: str) -> Row:
        return Row("D2b-10", what, source, drawn, drawn == source)

    def told(each: dict[str, str]) -> str:
        return " on ".join(filter(None, (each["class"], each.get("mark"))))

    # The same classes, as S2b-2's table has them from the report's other table.
    held = json.loads((REPORT_OUT / "pages" / "data" / "S2b-2.json").read_text("utf-8"))["rows"]
    drawn = {each["model"]: ", ".join(map(told, each["classes"])) for each in table["rows"]}
    first = [told(each) for each in held[0]["classes"]]
    last = [told(each) for each in held[-1]["classes"]]
    measured = [f"fail on {each['mark']}" for each in table["measured"] for _ in range(2)]
    return [
        row("W1 on both ranges, and S2b-2's first row", ", ".join(first[:2]), drawn["W1"]),
        row("W2 on both ranges, and S2b-2's first row", ", ".join(first[2:]), drawn["W2"]),
        row("Spike 2's model on both ranges", "fail, fail", drawn["V3"]),
        row("As measured, and S2b-2's last row", ", ".join(last), ", ".join(measured)),
    ]


@checks("D3-03")
def _solved(table: dict[str, Any], reader: Reader) -> list[Row]:
    rows = reader.csv(SPIKES["3"], "results/reference.csv")
    places = sorted({float(row["z_nm"]) for row in rows})
    # A ratio of zero is the pore without a sphere.
    ratios = sorted({float(row["ratio"]) for row in rows} - {0.0})
    return [
        Row(
            "D3-03",
            "The positions, and those of the full solves",
            ", ".join(map(str, places)),
            ", ".join(map(str, table["positions_nm"])),
            places == table["positions_nm"],
        ),
        Row(
            "D3-03",
            "The ratios, and those of the full solves",
            ", ".join(map(str, ratios)),
            ", ".join(map(str, table["ratios"])),
            ratios == table["ratios"],
        ),
    ]


@checks("D5a-05")
def _shifted(table: dict[str, Any], reader: Reader) -> list[Row]:
    # The report's rounded statements, against every row of the prototype under a voltage.
    held = [row for row in reader.csv(SPIKES["5a"], "results/shift.csv") if row["model"] == "C"]

    def span(key: str, salt: str | None = None) -> tuple[float, float]:
        found = [float(row[key]) for row in held if salt in (None, row["concentration_M"])]
        return min(found), max(found)

    def row(what: str, found: tuple[float, float], drawn: str, good: bool) -> Row:
        return Row("D5a-05", what, " to ".join(f"{each:.4g}" for each in found), drawn, good)

    current = span("current_shift_%")
    share = span("transport_number_shift")
    low, strong = span("flow_shift_%", "0.1"), span("flow_shift_%", "1")
    within, by = table["current_within"], table["share_by"]
    (most, least), high = table["flow_low_salt"][::-1], table["flow_high_salt"]
    return [
        row(
            "The current's shift, %",
            current,
            f"within {within}",
            within - 0.1 < max(map(abs, current)) <= within,
        ),
        row(
            "The cation's share, shift",
            share,
            f"about {by}",
            all(round(abs(each), 2) == by for each in share),
        ),
        row(
            "The flow's shift at 0.1 M, %",
            low,
            f"{most} to {least}",
            [round(each) for each in low] == [most, least],
        ),
        row(
            "The flow's shift at 1 M, %",
            strong,
            f"{high}",
            all(round(each) == high for each in strong),
        ),
    ]


@checks("D5b-04")
def _passed(table: dict[str, Any], reader: Reader) -> list[Row]:
    text = reader.text(SPIKES["5b"], "report.md")
    stated(text, r"S and C\u207a \| 1 \u00d7 10\u207b\u2074 and \u221221.9 %")
    shift = {each["model"]: each["shift"] for each in table["bars"]}
    near, lost = shift["coupled law"], shift["diagonal law"]
    return [
        Row(
            "D5b-04",
            "The coupled law's shift, %",
            "within 0.01",
            f"{near:.5f}",
            abs(near) <= 0.01,
        ),
        Row(
            "D5b-04",
            "The diagonal law's shift, %",
            "21.9 lower",
            f"{lost:.2f}",
            f"{lost:.1f}" == "-21.9",
        ),
    ]


def limit_rows() -> list[Row]:
    """Compare the limits that two diagrams name with those that the figure of the results draws."""
    table = json.loads((REPORT_OUT / "pages" / "data" / "S5c-1.json").read_text("utf-8"))
    limits = {row["entry"]: row["bound"] for row in table["species"] if row["bound"] is not None}
    over = {row["over"]: row["bound"] for row in table["consistent"]}
    board = storyboard()
    said = [
        ("5c-02", f"limit with one: {limits['A3']}, with two: {limits['A4']}"),
        ("5c-02", f"limit with one: {limits['A3m']}, with two: {limits['A4m']}"),
        ("5c-09", f"limit: {over['A']:g} times v1's step"),
        ("5c-09", f"limit: {over['B']:g} times this step"),
    ]
    rows = []
    for name, label in said:
        module = VISUALS[name]
        assert module is not None
        drawing = REPORT_OUT / "pages" / "modules" / f"{module.module}.js"
        good = label in drawing.read_text("utf-8") and label in board[name].visual
        rows.append(Row(module.module, "A limit, as S5c-1 draws it", label, label, good))
    return rows


def word_rows() -> list[Row]:
    """Return the words of each built slide and of its notes, counted, beside the entry's count."""
    board = storyboard()
    rows = []
    for name in (each for each in board if each in VISUALS):
        entry = board[name]
        found = (sum(map(counted, entry.words)), counted(entry.notes))
        source, drawn = (" and ".join(map(str, pair)) for pair in (entry.counts, found))
        rows.append(
            Row(name, "The words on the slide and in its notes", source, drawn, source == drawn)
        )
    return rows
