"""Compute every registered check from the committed tables and set it beside its source.

Run from the repository's root, with the spikes' branches fetched::

    uv run --frozen python <report-out>/scripts/check.py

It sets each table beside the spike's own numbers, and the four animations beside the states that
the spikes solved. It solves nothing. A check that fails ends the run with exit code 1; it corrects
nothing.
"""

from __future__ import annotations

import json
import sys
from typing import Any

import checks_spike4
import checks_spikes
import checks_storyboard
from rows import FOUND, Row, checks, many, printed
from sources import (
    CHECKS,
    REPORT,
    REPORT_OUT,
    SPIKES,
    Reader,
    markdown_table,
)

DATA = REPORT_OUT / "data"
ALSO = (checks_spike4, checks_spikes, checks_storyboard)
"""The modules that register the checks of the figures drawn from the spikes' tables."""


@checks("I0-1")
def _waves(table: dict[str, Any], reader: Reader) -> list[Row]:
    here = reader.text(REPORT, "report.md")
    header, rows = markdown_table(here, "Item of the replan")
    cards = [row["cells"] for band in table["bands"] for row in band["rows"]]
    pairs = list(zip(header, table["columns"], strict=True))
    for row, card in zip(rows, cards, strict=True):
        pairs += list(zip(row, card, strict=True))
    order = [band["band"] for band in table["bands"]]
    wanted = ["Wave 1", "Wave 2", "Wave 2b", "Wave 3", "*v1's own phases*"]
    return [
        many("I0-1", "Every cell of every card, as text", pairs),
        Row(
            "I0-1",
            "The bands and their order",
            ", ".join(wanted),
            ", ".join(order),
            order == wanted,
        ),
    ]


def _scores(reader: Reader) -> str:
    return reader.text(SPIKES["2b"], "results/scores.md")


@checks("S2b-1")
def _cells(table: dict[str, Any], reader: Reader) -> list[Row]:
    scored = [cell for cell in table["cells"] if cell["scored"]]
    rows = [
        printed("S2b-1", f"{model}'s lowest scored cell", source, min(c[model] for c in scored))
        for model, source in (("W1", "0.718"), ("W2", "0.854"), ("V3", "-0.146"))
    ]
    (apart,) = (c for c in table["cells"] if not c["scored"] and c["radius_nm"] == 5.0)
    rows.append(printed("S2b-1", "W1 in the unscored cell at 0.6 M and 5 nm", "0.454", apart["W1"]))
    pairs = []
    for model in table["models"]:
        block = _scores(reader).split(f"G/V0: rho of {model}\n")[1]
        pairs += _grid(block, table["cells"], model)
    rows.append(many("S2b-1", "Every cell against `results/scores.md`, to its two decimals", pairs))
    return rows


def _grid(block: str, cells: list[dict[str, Any]], model: str) -> list[tuple[str, str]]:
    # A cell in brackets is one that the scorer left unscored.
    _, rows = markdown_table(block, "c₀ (M)")
    pairs = []
    for row in rows:
        here = [cell for cell in cells if f"{cell['concentration_M']:g}" == row[0]]
        for text, cell in zip(row[1:], here, strict=True):
            drawn = f"{cell[model]:.2f}"
            pairs.append((text, drawn if cell["scored"] else f"({drawn})"))
    return pairs


@checks("S2b-2")
def _classes(table: dict[str, Any], reader: Reader) -> list[Row]:
    def said(found: dict[str, str]) -> str:
        return "pass" if found["class"] == "pass" else f"fail, {found['mark']} at {found['value']}"

    drawn = [said(found) for row in table["rows"] for found in row["classes"]]
    _, rows = markdown_table(
        reader.text(REPORT, "report.md"), "Errors in the rule, G and transport number"
    )
    wanted = [cell for row in rows for cell in row[1:]]
    status = [row["status"] for row in table["rows"]]
    w1 = {
        found["value"] for row in table["rows"] for found in row["classes"][:2] if "value" in found
    }
    w2 = {row["classes"][2]["value"] for row in table["rows"] if row["error_t"] == "0.0002"}
    check = reader.text(CHECKS, "spike-2b-mouth-terms/check.md")
    return [
        Row("S2b-2", "M1 for W1 in its fails", "0.454", ", ".join(sorted(w1)), w1 == {"0.454"}),
        Row(
            "S2b-2",
            "M4 for W2 on the whole set at the measured transport error",
            "0.85",
            ", ".join(sorted(w2)),
            w2 == {"0.85"},
        ),
        many(
            "S2b-2", "Every class against the report's table", list(zip(wanted, drawn, strict=True))
        ),
        Row(
            "S2b-2",
            "The first row alone is registered",
            "registered, then three exploratory",
            f"{status[0]}, then {status[1:].count('exploratory')} exploratory",
            status == ["registered"] + ["exploratory"] * 3,
        ),
        Row(
            "S2b-2",
            "`check.md` repeats 0.454 and 0.85",
            "both",
            "both" if "0.454" in check and "0.85" in check else "not both",
            "0.454" in check and "0.85" in check,
        ),
    ]


def _tolerant(table: dict[str, Any], text: str, titles: dict[str, str]) -> list[tuple[str, str]]:
    # The scorer prints this measure in a line of its own under each range's table.
    tolerant = []
    for against, ranges in table["tolerant"].items():
        for within, title in titles.items():
            block = text.split(f"## {title}, against the {against} reference\n")[1]
            line = block.split("The last objective, mean recall and largest regret: ")[1]
            held = dict(
                part.strip().split(" ", 1) for part in line.splitlines()[0].rstrip(".").split(";")
            )
            for model, found in ranges[within].items():
                tolerant.append((held[model], f"{found['recall']}, {found['regret']}"))
    return tolerant


@checks("I2b-1")
def _every(table: dict[str, Any], reader: Reader) -> list[Row]:
    text = _scores(reader)
    titles = {"whole": "The whole set", "above": "Radii of 1 nm and above"}
    pairs: list[tuple[str, str]] = []
    outcomes: list[tuple[str, str]] = []
    for against, ranges in table["marks"].items():
        for within, title in titles.items():
            block = text.split(f"## {title}, against the {against} reference\n")[1]
            header, rows = markdown_table(block, "Model")
            for row in rows:
                if row[0] not in ranges[within]:
                    continue  # V0, which has no rank and is no option of the figure
                cells = dict(zip(header, row, strict=True))
                for found in ranges[within][row[0]]:
                    mark = found["mark"]
                    texts = [number["text"] for number in found["numbers"]]
                    if mark == "M4":
                        joined = "; ".join(
                            f"{a}, {b}" for a, b in zip(texts[::2], texts[1::2], strict=True)
                        )
                    else:
                        joined = (" " if mark == "M5" else " / ").join(texts)
                    source = cells[mark]
                    pairs.append((source.strip("*"), joined))
                    fails = any(number["fails"] for number in found["numbers"])
                    outcomes.append((str(source.startswith("**")), str(fails)))
    tolerant = _tolerant(table, text, titles)
    cells = []
    block = text.split("## The cells, against the corrected reference")[1]
    for observable in table["observables"]:
        here = [c for c in table["cells"]["corrected"] if c["observable"] == observable]
        for model in ("index", "V3", "W1", "W2"):
            cells += _grid(block.split(f"\n{observable}: rho of {model}\n")[1], here, model)
    outside = []
    for against, found in table["block"].items():
        part = text.split("## The block outside")[1].split(f"Against the {against} reference:")[1]
        header, rows = markdown_table(part, "Model")
        for row in rows:
            for column, observable in (("G/V0", "G/V0"), ("t₊", "t+")):
                drawn = [
                    each["text"]
                    for each in found
                    if each["model"] == row[0]
                    and f"{each['concentration_M']:g}" == row[1]
                    and each["observable"] == observable
                ]
                if drawn:
                    outside.append((row[header.index(column)], drawn[0]))
    charge = min(d["wall_charge_C_m2"] for d in table["designs"] if d["set"] == "factorial")
    return [
        printed("I2b-1", "The strongest charge", f"{charge:g}", table["strongest_C_m2"]),
        many("I2b-1", "M1 to M5, each model, range and reference", pairs),
        many("I2b-1", "Which of those marks fail", outcomes),
        many("I2b-1", "The fourth objective at 0.8 of the median, recall and regret", tolerant),
        many("I2b-1", "Rank agreement in each cell, each model and observable", cells),
        many("I2b-1", "Rank agreement on the block outside, each model and reference", outside),
    ]


# -- the tests of reproduction -----------------------------------------------------------------


@checks("A5c-1")
def _acidity(table: dict[str, Any], reader: Reader) -> list[Row]:
    rows = []
    for name, bias in (("plus", 100), ("minus", -100)):
        path = f"results/buffer/limit-acetate-like-{name}100mV.json"
        committed = reader.json(SPIKES["5c"], path)["profiles"]
        (frame,) = (f for f in table["frames"] if f["bias_mV"] == bias)
        for model in ("Bf", "s=1", "s=0"):
            pairs = zip(frame["models"][model]["pH"], committed[model]["axis"], strict=True)
            worst = max(abs(a - b) for a, b in pairs)
            what = f"{model} at {bias:+d} mV, the largest difference in pH"
            rows.append(Row("A5c-1", what, "at most 0.002", f"{worst:.1e}", worst <= 0.002))
    largest = max(
        frame["models"]["s=1"]["largest_gap"]
        for frame in table["frames"]
        if abs(frame["bias_mV"]) == 100
    )
    rows.append(printed("A5c-1", "The largest gap from the reduction", "0.152", largest))
    return [*rows, *_recorded("A5c-1", table)]


@checks("A2-1")
def _cloud(table: dict[str, Any], reader: Reader) -> list[Row]:
    keys = {"concentration_M": 0.01, "radius_nm": 1.0, "thickness_nm": 6.0}

    def pore(rows: list[dict[str, str]]) -> dict[float, dict[str, str]]:
        return {
            float(row["wall_charge_C_m2"]): row
            for row in rows
            if all(float(row[key]) == value for key, value in keys.items())
            and row.get("phase", "factorial") == "factorial"
        }

    solved = pore(reader.csv(SPIKES["2"], "results/reference.csv"))
    model = pore(reader.csv(SPIKES["2"], "results/rom.csv"))
    rows = []
    for frame in table["frames"]:
        charge = frame["wall_charge_C_m2"]
        wanted = float(solved[charge]["conductance_S"])
        off = abs(frame["conductance_S"] / wanted - 1.0)
        rows.append(
            Row(
                "A2-1",
                f"Conductance at {charge:g} C/m², {wanted:.6e} S",
                "within 0.5 %",
                f"{frame['conductance_S']:.6e} S, off by {off:.1e}",
                off <= 0.005,
            )
        )
        if frame["scored"]:
            wanted = float(model[charge]["V3_G_S"])
            off = abs(frame["V3_G_S"] / wanted - 1.0)
            what = f"V3's conductance at {charge:g} C/m²"
            rows.append(Row("A2-1", what, "within 10⁻⁶", f"off by {off:.1e}", off <= 1e-6))
    worst = max(abs(v - 1.0) for frame in table["frames"] for v in frame["far_edge"])
    rows.append(
        Row(
            "A2-1",
            "Na⁺ over bulk at the far edge",
            "within 1 % of 1",
            f"off by {worst:.1e}",
            worst <= 0.01,
        )
    )
    return [*rows, *_recorded("A2-1", table)]


def _recorded(figure: str, table: dict[str, Any]) -> list[Row]:
    # Every state that is drawn has to have converged.
    states = []
    for frame in table["frames"]:
        solvers = [each["solver"] for each in frame.get("models", {}).values()] or [frame["solver"]]
        states += [
            s.get("converged", s.get("status") == "ok") and s["iterations"] > 0 for s in solvers
        ]
    good = sum(states)
    return [
        Row(figure, "States drawn that converged", f"{len(states)}", f"{good}", good == len(states))
    ]


# -- the run -----------------------------------------------------------------------------------


def lines(rows: list[Row]) -> str:
    """Return the checks as a Markdown table."""
    found = [
        "| Figure | What is compared | Source or bound | From the table | Holds |",
        "|---|---|---|---|---|",
    ]
    for row in rows:
        holds = "yes" if row.holds else "**no**"
        cells = (row.figure, row.what, row.source.replace("|", "\\|"), row.drawn, holds)
        found.append("| " + " | ".join(cells) + " |")
    return "\n".join(found)


def main() -> None:
    """Run every check whose figure has a table."""
    rows = []
    for name, build in FOUND.items():
        path = DATA / f"{name}.json"
        if path.exists():
            rows += build(json.loads(path.read_text(encoding="utf-8")), Reader())
    failed = [row for row in rows if not row.holds]
    sys.stdout.write(f"{lines(rows)}\n\n{len(rows)} checks, {len(failed)} failed\n")
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
