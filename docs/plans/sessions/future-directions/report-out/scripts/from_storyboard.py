"""The tables of the storyboard's own diagrams: the ones that print a number or draw to scale."""

from __future__ import annotations

import math
import re
from typing import Any

import numpy as np
from from_spike2 import (
    LIMITS,
    RECALL,
    SCORER_2B,
    admitted,
    exploratory_marks,
    kept_designs,
    registered,
)
from registry import exact, table
from sources import SPIKES, Reader, markdown_table, stated

SECOND = r"the radii of (\d+) nm and above"


def cell(text: str, parameter: str) -> str:
    """Return what a brief's table of its parameters gives for one of them."""
    _, rows = markdown_table(text, "Parameter")
    (found,) = (row[1] for row in rows if row[0].startswith(parameter))
    return found


def levels(text: str, parameter: str) -> list[float]:
    """Return the levels of one parameter from a brief's table, without what its brackets add."""
    listed = cell(text, parameter).partition(" (")[0]
    return [float(each.replace("\u2212", "-")) for each in re.findall(r"[\u2212+]?[\d.]+", listed)]


@table("D2-03")
def groups(reader: Reader) -> dict[str, Any]:
    """Return the levels that Spike 2's 30 groups lie at, and how many pores one holds."""
    text = reader.text(SPIKES["2"], "brief.md")
    held = {
        "concentration_M": levels(text, "NaCl concentration"),
        "radius_nm": levels(text, "Pore radius"),
        "wall_charges": len(levels(text, "Wall charge")),
        "thicknesses": len(levels(text, "Membrane thickness")),
    }
    registered(reader, "2")  # refuses the brief if its limits are not those of LIMITS
    stated(text, r"is at least five times that observable's reference error")
    return {**held, "limits": [f"{limit:.2f}" for limit in LIMITS["M1"].values()]}


@table("D2-08")
def two_circuits(reader: Reader) -> dict[str, Any]:
    """Return the ranking test's three numbers for V3 and for its one-series variant."""
    _, rows = markdown_table(reader.text(SPIKES["2"], "report.md"), "Model")
    (model,) = (row for row in rows if row[0] == "V3")
    tried = exploratory_marks(reader.text(SPIKES["2"], "results/after-check.txt"))["whole"]
    (after,) = (each["text"] for each in tried if each["mark"] == "M1")
    registered(reader, "2")  # refuses the brief if its limits are not those of LIMITS
    return {
        "limits": [f"{limit:.2f}" for limit in LIMITS["M1"].values()],
        "registered": model[1].strip("*").split(" / "),
        "exploratory": after.split(" / "),
    }


@table("D2b-05")
def two_sets(reader: Reader) -> dict[str, Any]:
    """Return the levels of concentration and radius of both design sets, and the block's size."""
    sets = []
    for spike, count in (("2", r"of (\d+) designs"), ("2b", r"factorial has (\d+) designs")):
        text = reader.text(SPIKES[spike], "brief.md")
        sets.append(
            {
                "spike": spike,
                "pores": int(stated(text, count)[1]),
                "concentration_M": levels(text, "NaCl concentration"),
                "radius_nm": levels(text, "Pore radius"),
            }
        )
    text = reader.text(SPIKES["2b"], "brief.md")
    block = stated(text, r"\*\*The block outside\*\* has (\d+) further designs")
    beyond = stated(
        text, r"The thickness of (\d+) nm and the charge of \u2212([\d.]+) C/m² lie beyond"
    )
    second = stated(text, SECOND)
    return {
        "sets": sets,
        "second_range_nm": int(second[1]),
        "block": {
            "pores": int(block[1]),
            "thickness_nm": int(beyond[1]),
            "wall_charge_C_m2": -float(beyond[2]),
        },
    }


@table("D2b-10")
def three_models(reader: Reader) -> dict[str, Any]:
    """Return each model's class on both ranges, and the marks that fail at the measured errors."""
    text = reader.text(SPIKES["2b"], "report.md")
    header, ranges = markdown_table(text, "Range")
    found = []
    for i, name in enumerate(header[1:], start=1):
        classes = []
        for row in ranges:
            word = re.match(r"\**(pass|fail)\b", row[i])
            if word is None:
                raise ValueError(f"The report gives {name} no class: {row[i]!r}.")
            mark = re.search(r"on (M\d)'s", row[i])
            classes.append({"class": word[1], **({"mark": mark[1]} if mark else {})})
        found.append({"model": name.split(",")[0], "classes": classes})
    _, errors = markdown_table(text, "Errors in the rule, `G` and `t\u208a`")
    (last,) = (row for row in errors if row[0].endswith("both as measured"))
    marks = [stated(cell, r"^fail, (M\d) at ")[1] for cell in last[1:]]
    if marks[0] != marks[1] or marks[2] != marks[3]:
        raise ValueError("A model fails another mark on each range at the measured errors.")
    return {
        "second_range_nm": int(stated(reader.text(SPIKES["2b"], "brief.md"), SECOND)[1]),
        "rows": found,
        "measured": [{"model": "W1", "mark": marks[0]}, {"model": "W2", "mark": marks[2]}],
    }


@table("D2b-07")
def kept_and_lost(reader: Reader) -> dict[str, Any]:
    """Return how many of the best designs W2 keeps at each threshold, and W1's recall."""
    registered(reader, "2b")
    with reader.module(SPIKES["2b"], "score", SCORER_2B) as scorer:
        solved = scorer.load("corrected")
        ranges = {"whole": np.ones_like(solved.feasible), "above": solved.radius_nm >= 1.0}
        lower = float(scorer.ADMITTED_SHARE)
        _, observable, admits = scorer.OBJECTIVES[-1]
        rows = []
        for name, within in ranges.items():
            kept = kept_designs(scorer, solved, "W2", within, 1.0)
            tolerant = kept_designs(scorer, solved, "W2", within, lower)
            found = scorer.filtered(solved, "W2", observable, admits, within)
            rows.append(
                {
                    "range": name,
                    **kept,
                    "recall": f"{np.mean([each.recall for each in found]):.2f}",
                    # The least count whose share of the best meets the limit on the mean recall.
                    "needed": math.ceil(RECALL * kept["best"] - 1e-9),
                    "lower": {
                        **tolerant,
                        "recall": admitted(scorer, solved, "W2", within)["recall"],
                    },
                }
            )
        other = []
        for within in ranges.values():
            found = scorer.filtered(solved, "W1", observable, admits, within)
            other.append(f"{np.mean([each.recall for each in found]):.2f}")
    return {
        "second_range_nm": int(stated(reader.text(SPIKES["2b"], "brief.md"), SECOND)[1]),
        "lower_share": lower,
        "rows": rows,
        "W1": other,
    }


@table("D3-03")
def reference_set(reader: Reader) -> dict[str, Any]:
    """Return the pore, the ratios, the positions and the conditions of Spike 3's full solves."""
    text = reader.text(SPIKES["3"], "brief.md")
    pore = stated(text, r"cylinder of radius ([\d.]+) nm in a (\d+) nm membrane")
    steps = levels(text, "Axial position of the centre")
    cases = cell(text, "The five conditions")
    first = stated(cases, r"\+(\d+) mV with 0, \u2212(\d) and \u2212(\d) e")
    other = stated(cases, r"\+(\d+) mV and \+(\d+) mV with \u2212(\d) e")
    return {
        "radius_nm": float(pore[1]),
        "membrane_nm": int(pore[2]),
        "ratios": levels(text, "Sphere radius over pore radius"),
        "positions_nm": sorted({sign * step for step in steps for sign in (1.0, -1.0)}),
        "conditions": [
            f"+{first[1]} mV: 0, \u2212{first[2]} and \u2212{first[3]} e",
            f"+{other[1]} and +{other[2]} mV: \u2212{other[3]} e",
        ],
    }


@table("D5a-05")
def shifts(reader: Reader) -> dict[str, Any]:
    """Return how far the prototype moves v1's results, as Spike 5a's report states it, in %."""
    text = reader.text(SPIKES["5a"], "report.md")
    reader.csv(SPIKES["5a"], "results/shift.csv")  # the values behind both statements
    current = stated(text, r"C keeps v1's current within ([\d.]+) %")
    flow = stated(text, r"C lowers it by (\d+) to (\d+) % at 0.1 M and by (\d+) % at 1 M")
    share = stated(
        text, r"the transport number .{0,40}move by less than 1 % and by about (\d+\.\d+)"
    )
    _, salt = markdown_table(text[text.index("### The salt flux between unequal") :], "Model")
    (lost,) = (row[-1] for row in salt if row[0] == "C")
    return {
        "current_within": float(current[1]),
        "flow_low_salt": [-int(flow[1]), -int(flow[2])],
        "flow_high_salt": -int(flow[3]),
        "share_by": float(share[1]),
        "salt_uncharged": int(lost.removesuffix(" %").replace("\u2212", "-")),
    }


@table("D5b-04")
def salt_fluxes(reader: Reader) -> dict[str, Any]:
    """Return each law's salt flux at the reversal voltage, as a share of v1's, in %."""
    text = reader.text(SPIKES["5b"], "report.md")
    _, rows = markdown_table(text[text.index("### The salt flux between unequal") :], "Model")
    lost = {row[0].strip("*"): row[2] for row in rows}
    found = {
        row["model"]: float(row["salt_flux_shift_%"])
        for row in reader.csv(SPIKES["5b"], "results/k3.csv")
    }
    for name, model in (("C\u207a", "C+"), ("S", "S")):
        shown = f"{found[model]:+.2f} %".replace("-", "\u2212")
        if shown != lost[name]:
            raise ValueError(f"The report gives {name} {lost[name]}, and k3.csv {shown}.")
    return {
        "bars": [
            {"model": name, "share": exact(100.0 + found[model]), "shift": exact(found[model])}
            for name, model in (("v1", "A"), ("diagonal law", "C+"), ("coupled law", "S"))
        ]
    }
