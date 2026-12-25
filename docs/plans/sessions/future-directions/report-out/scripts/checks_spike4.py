"""The checks of Spike 4's three figures, and of the classes that slide 4-07 draws."""

from __future__ import annotations

from typing import Any

from from_spike4 import ANALYSIS, MODELS, SALTS
from rows import Row, checks, close, many, printed
from sources import REPORT, SPIKES, Reader, markdown_table, stated

NAMES = {"M": "Model M", "O": "Model O"}


def one(rows: list[dict[str, Any]], **wanted: object) -> dict[str, Any]:
    """Return the single row that has the values given."""
    (found,) = (row for row in rows if all(row[key] == value for key, value in wanted.items()))
    return found


@checks("S4-1")
def _calibration(table: dict[str, Any], reader: Reader) -> list[Row]:
    rows = table["rows"]
    # The report's table gives each mark in words, for a model and a concentration.
    _, printed_rows = markdown_table(reader.text(SPIKES["4"], "report.md"), "")
    judged = [cells for cells in printed_rows if len(cells) == 6 and cells[3] not in ("", "—")]
    said = [cells[i].strip("*") for i in (3, 5) for cells in judged]
    drawn = [
        one(rows, model=model, **{key: row[key] for key in ("property", "concentration_mol_kg")})
        for model in MODELS
        for salt in SALTS.values()
        for row in rows
        if row["model"] == "M" and row["concentration_mol_kg"] == salt
    ]
    marks = [(a, b["mark"]) for a, b in zip(said, drawn, strict=True)]
    # The rule of the brief: outside the band by two standard errors, inside it, or neither.
    ruled = []
    for row in rows:
        low, high = abs(row["off"]) - row["bar"], abs(row["off"]) + row["bar"]
        ruled.append((row["mark"], "fails" if low > 1 else "holds" if high < 1 else "undecided"))
    bands = []
    for model in MODELS:
        found = reader.json(SPIKES["4"], f"{ANALYSIS}/calibration-{model}.json")["marks"]
        for name, mark in found.items():
            what, _, key = name.partition(", ")
            row = one(rows, property=what, concentration_mol_kg=SALTS[key], model=model)
            value, _, share = row["band"].partition(" ")
            of = mark["target"] / 100 if share else 1.0
            bands.append((mark["band"], float(value) * of))
    share = one(rows, property="transport number", concentration_mol_kg=1.0, model="M")
    slow = one(rows, property="conductivity", concentration_mol_kg=1.0, model="O")
    return [
        printed("S4-1", "Model M's transport number at 1 mol/kg, in bands", "1.63", share["off"]),
        printed("S4-1", "Its bar, two standard errors in bands", "0.58", share["bar"]),
        printed("S4-1", "Model O's conductivity at 1 mol/kg, in bands", "-3.17", slow["off"]),
        many("S4-1", "Every mark, against the table of the spike's report", marks),
        many("S4-1", "Every mark, by the brief's rule from the point and its bar", ruled),
        close("S4-1", "Every band of the brief, against the band of the result files", bands),
    ]


@checks("S4-2")
def _costs(table: dict[str, Any], reader: Reader) -> list[Row]:
    rows = table["rows"]

    def of(item: str, salt: float, model: str) -> dict[str, Any]:
        return one(rows, item=item, concentration_mol_kg=salt, model=model)

    _, said = markdown_table(reader.text(REPORT, "report.md"), "Models M / O")
    pairs = []
    for item, cells in zip(("state point", "friction"), said, strict=True):
        for salt, cell in zip(SALTS.values(), cells[1:], strict=True):
            for model, text in zip(MODELS, cell.split(" / "), strict=True):
                digits = len(text.partition(".")[2])
                pairs.append((text, f"{of(item, salt, model)['hours']:.{digits}f}"))
    cheap, rentable = table["limits"]
    classes = []
    for row in rows:
        word = "cheap" if row["hours"] <= cheap else "rentable"
        classes.append((row["class"], word if row["hours"] <= rentable else "cluster"))
    return [
        printed("S4-2", "A state point at 1 mol/kg", "10.5", of("state point", 1.0, "M")["hours"]),
        printed("S4-2", "A state point at 0.1 mol/kg", "72", of("state point", 0.1, "O")["hours"]),
        printed("S4-2", "The friction at 1 mol/kg", "42", of("friction", 1.0, "M")["hours"]),
        printed("S4-2", "The friction at 0.1 mol/kg", "192", of("friction", 0.1, "O")["hours"]),
        printed(
            "S4-2", "The lower end of that 72's line", "55", of("state point", 0.1, "O")["low"]
        ),
        many("S4-2", "Every value, against the report's table", pairs),
        many("S4-2", "Every class, by the limits that are drawn", classes),
    ]


@checks("S4-3")
def _wall(table: dict[str, Any], reader: Reader) -> list[Row]:
    held = table["registered"]
    curve = {round(each["nm"], 3): each["distortion"] for each in table["curve"]}

    def at(distance: float) -> float:
        # The sum up to a distance is the profile's last row that does not lie beyond it.
        return curve[max(each for each in curve if each <= distance + 1e-9)]

    rows = [
        printed("S4-3", "The distortion at 0.575 nm, from the profiles", "0.326", at(held["nm"])),
        printed("S4-3", "The distortion at 0.575 nm, registered", "0.326", held["distortion"]),
    ]
    wanted = {0.45: "0.45", 0.5: "0.40", 0.7: "0.24", 0.8: "0.19", 1.0: "0.12", 1.5: "0.05"}
    rows += [
        printed("S4-3", f"The curve at {nm:g} nm", said, at(nm)) for nm, said in wanted.items()
    ]
    told = [(mark["distortion"], f"{at(mark['nm']):.2f}") for mark in table["marks"]]
    rows.append(many("S4-3", "The curve at each class mark, against the spike's report", told))
    shares = ("0.846", "0.638", "0.587")
    for wall, share in zip(table["walls"], shares, strict=True):
        rows.append(
            printed("S4-3", f"The compensated share at {wall['wall']}", share, wall["share"])
        )
    means = [(each["share"], sum(each["replicas"]) / 5) for each in table["walls"]]
    rows.append(close("S4-3", "Each share, against the mean of its five replicas", means))
    (mark,) = (each for each in table["marks"] if each["registered"])
    good = mark["class"] == held["class"] and mark["nm"] == held["nm"]
    rows.append(
        Row("S4-3", "The class at the registered distance", held["class"], mark["class"], good)
    )
    return rows


@checks("D4-07")
def _verdict(table: dict[str, Any], reader: Reader) -> list[Row]:
    text = reader.text(REPORT, "report.md")
    words = {salt: f"{word} at {salt} mol/kg" for salt, word in table["cost"].items()}
    rows = []
    for what in ("A state point", "The friction share"):
        found = stated(text, rf"{what}: \*(\w+)\* at 1 mol/kg, \*(\w+)\* at 0\.1 mol/kg")
        source = f"{found[1]} at 1 mol/kg, {found[2]} at 0.1 mol/kg"
        drawn = ", ".join(words.values())
        rows.append(Row("D4-07", f"{what}, as registered", source, drawn, drawn == source))
    found = stated(
        text, r"Model M, [^*]*: \*([^*]+)\*\. Model O, OPC with unscaled ions: \*([^*]+)\*"
    )
    source, drawn = ", ".join(found.groups()), ", ".join(table["calibration"].values())
    rows.append(Row("D4-07", "Both force fields, as registered", source, drawn, drawn == source))
    source = stated(text, r"the wall: \*\*\"\*(\w+)\*\"\*\*")[1]
    rows.append(
        Row("D4-07", "The wall, as registered", source, table["wall"], source == table["wall"])
    )
    return rows
