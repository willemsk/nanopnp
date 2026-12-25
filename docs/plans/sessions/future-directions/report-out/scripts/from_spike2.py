"""The tables of Spikes 2 and 2b: the cells, the marks, the classes and the scatters.

Every rank agreement and every mark is computed by the spike's own ``score.py``, read at its commit.
"""

from __future__ import annotations

import math
import re
from typing import Any

import numpy as np
from registry import exact, rounded, table
from sources import SPIKES, Reader, markdown_table, stated

# -- Spike 2b ----------------------------------------------------------------------------------

SCORER_2B = (
    "score.py",
    "designs.py",
    "terms.py",
    "spike2/rom.py",
    "results/reference.csv",
    "results/rom.csv",
)
MODELS_2B = ("W1", "W2", "V3", "index")
OBSERVABLES = ("G/V0", "t+", "Q")


def floor(reader: Reader, spike: str) -> float:
    """Return M1's floor of a scored cell, as a spike's brief registers it."""
    row = r"\| M1 \|[^|]*\|[^|]*; no scored cell below ([\d.]+) \|"
    return float(stated(reader.text(SPIKES[spike], "brief.md"), row)[1])


def cell_rows(scorer: Any, table_: Any, models: tuple[str, ...]) -> list[dict[str, Any]]:  # noqa: ANN401
    """Return every cell of a set, with each model's rho, by a spike's own scorer."""
    everything = np.ones_like(table_.feasible)
    return [
        {
            "observable": observable,
            "concentration_M": cell.concentration_M,
            "radius_nm": cell.radius_nm,
            "scored": bool(cell.scored),
            "range_over_error": rounded(cell.ratio, 4),
            **{model: rounded(cell.rho[model]) for model in models},
        }
        for observable in OBSERVABLES
        for cell in scorer.cells(table_, observable, everything)
    ]


@table("S2b-1")
def cells_2b(reader: Reader) -> dict[str, Any]:
    """Rho of the conductance in each cell, against the corrected reference."""
    with reader.module(SPIKES["2b"], "score", SCORER_2B) as scorer:
        found = cell_rows(scorer, scorer.load("corrected"), ("W1", "W2", "V3"))
    rows = [row for row in found if row.pop("observable") == "G/V0"]
    return {"floor": floor(reader, "2b"), "models": ["W1", "W2", "V3"], "cells": rows}


@table("S2b-2")
def classes_2b(reader: Reader) -> dict[str, Any]:
    """Return the classes by the two errors put in the rule, from the spike's report."""
    text = reader.text(SPIKES["2b"], "report.md")
    _, rows = markdown_table(text, "Errors in the rule, `G` and `t₊`")
    columns = [
        {"model": model, "range": within}
        for model in ("W1", "W2")
        for within in ("the whole set", "1 nm and above")
    ]
    found = []
    for cells in rows:
        errors, _, note = cells[0].partition(":")
        conductance, transport = (part.strip() for part in errors.split(","))
        classes = []
        for cell in cells[1:]:
            word, _, why = cell.partition(", ")
            mark, _, value = why.partition(" at ")
            # The entry asks for the mark and its value where a class is a fail alone.
            classes.append(
                {"class": word, "mark": mark, "value": value} if word == "fail" else {"class": word}
            )
        found.append(
            {
                "error_G": conductance,
                "error_t": transport,
                "status": "registered" if "registered" in note else "exploratory",
                "classes": classes,
            }
        )
    return {"columns": columns, "rows": found}


LIMITS = {
    "M1": {"pooled": 0.90, "median": 0.80, "lowest": 0.50},
    "M2": {"pooled": 0.90, "median": 0.80, "lowest": None},
    "M3": {"pooled": 0.85, "median": 0.70, "lowest": None},
}
"""The limits of the marks that read cells, as the briefs of Spikes 2 and 2b register them."""

RECALL, REGRET, ADVANTAGE = 0.90, 0.05, 0.03


def registered(reader: Reader, spike: str) -> float:
    """Refuse a brief that registers other limits than these, and return M1's floor."""
    brief = reader.text(SPIKES[spike], "brief.md")
    for mark, each in LIMITS.items():
        limits = rf"≥ {each['pooled']:.2f} pooled; median over scored cells ≥ {each['median']:.2f}"
        stated(brief, rf"\| {mark} \|[^|]*\| {limits}")
    stated(brief, rf"\| M4 \|[^|]*\| Mean recall [^|]*≥ {RECALL:.2f} and regret ≤ {REGRET:.2f} at")
    stated(brief, rf"\| M5 \|.*?exceeds the index's by at least {ADVANTAGE:.2f}, the 95 %")
    return floor(reader, spike)


def mark_rows(
    scorer: Any,  # noqa: ANN401
    table_: Any,  # noqa: ANN401
    model: str,
    within: Any,  # noqa: ANN401
    judged: bool,
) -> list[dict[str, Any]]:
    """Return a model's marks M1 to M5 on one range, each number with its limit and its outcome.

    Every number is the scorer's. ``fails`` is null where the brief sets no limit, or where the
    model is the index, which the marks do not judge.
    """
    edge = scorer.TOLERANCE if hasattr(scorer, "TOLERANCE") else 1e-9
    entry = scorer.marks(table_, model, within, math.nan)  # M6 is a timing, and is not drawn

    def number(text: str, limit: float | None, *, most: bool = False) -> dict[str, Any]:
        found: dict[str, Any] = {"text": text}
        if limit is not None:
            found["limit"] = f"{'≤' if most else '≥'} {limit:.2f}"
        return found

    rows = []
    for mark, observable in (("M1", "G/V0"), ("M2", "t+"), ("M3", "Q")):
        numbers = []
        scored = [c for c in scorer.cells(table_, observable, within) if c.scored]
        rho = np.array([cell.rho[model] for cell in scored])
        exact = (
            scorer.pooled(table_, model, observable, within),
            float(np.median(rho)),
            float(np.min(rho)),
        )
        printed = entry.numbers[mark].split(" / ")
        for name, text, value in zip(LIMITS[mark], printed, exact, strict=True):
            limit = LIMITS[mark][name]
            fails = None if limit is None or not judged else bool(value < limit - edge)
            numbers.append({"name": name, **number(text, limit), "fails": fails})
        rows.append({"mark": mark, "observable": observable, "numbers": numbers})
    outcomes = {}
    for _, observable, admitted in scorer.OBJECTIVES:
        found = scorer.filtered(table_, model, observable, admitted, within)
        outcomes[observable, admitted] = (
            float(np.mean([each.recall for each in found])),
            max(each.regret for each in found),
        )
    numbers = []
    printed = [part.split(", ") for part in entry.numbers["M4"].split("; ")]
    for (key, exact), texts in zip(outcomes.items(), printed, strict=True):
        observable, admitted = key
        name = f"{observable}{', admitted' if admitted else ''}"
        counts = judged and observable != "Q"
        numbers.append(
            {
                "name": f"recall, {name}",
                **number(texts[0], RECALL),
                "fails": bool(exact[0] < RECALL - edge) if counts else None,
            }
        )
        numbers.append(
            {
                "name": f"regret, {name}",
                **number(texts[1], REGRET, most=True),
                "fails": bool(exact[1] > REGRET + edge) if counts else None,
            }
        )
    rows.append({"mark": "M4", "observable": "", "numbers": numbers})
    if "M5" in entry.numbers:
        difference, low, _ = scorer.advantage(table_, model, "G/V0", within)
        shown, _, interval = entry.numbers["M5"].partition(" ")
        rows.append(
            {
                "mark": "M5",
                "observable": "G/V0",
                "numbers": [
                    {
                        "name": "over the index",
                        "text": shown,
                        "limit": f"≥ +{ADVANTAGE:.2f}",
                        "fails": bool(difference < ADVANTAGE - edge),
                    },
                    {
                        "name": "95 % interval",
                        "text": interval,
                        "limit": "above 0",
                        "fails": bool(low <= 0.0),
                    },
                ],
            }
        )
    return rows


def admitted(scorer: Any, table_: Any, model: str, within: Any) -> dict[str, str]:  # noqa: ANN401
    """Return the fourth objective with the model's admission at 0.8 of its own median.

    Spike 2b's brief fixed this measure outside the verdict, so it has no limit and no outcome.
    """
    _, observable, admits = scorer.OBJECTIVES[-1]
    share = scorer.ADMITTED_SHARE
    found = scorer.filtered(table_, model, observable, admits, within, share)
    recall = float(np.mean([each.recall for each in found]))
    regret = max(each.regret for each in found)
    return {"share": f"{share:g}", "recall": f"{recall:.2f}", "regret": f"{regret:.3f}"}


def kept_designs(
    scorer: Any,  # noqa: ANN401
    table_: Any,  # noqa: ANN401
    model: str,
    within: Any,  # noqa: ANN401
    share: float,
) -> dict[str, int]:
    """Count the best designs of the fourth objective that a model's filter keeps.

    The steps are those of the scorer's ``filtered``, which returns the recall alone: here the best
    designs and the near-best ones that it counts together are counted apart.
    """
    _, observable, _ = scorer.OBJECTIVES[-1]
    found = {"best": 0, "kept": 0, "near": 0}
    for c in np.unique(table_.concentration_M[within]):
        at = within & (table_.concentration_M == c)
        chosen = np.flatnonzero(scorer.compared(table_, observable, at))
        truth, guess = (
            table_.reference[observable][chosen],
            table_.models[model][observable][chosen],
        )
        conducts, predicted = table_.reference["G"][chosen], table_.models[model]["G"][chosen]
        by_reference = conducts >= np.median(conducts)
        candidates = np.flatnonzero(predicted >= share * np.median(predicted))
        allowed = np.sort(truth[by_reference])[::-1]
        best = scorer._tenths(allowed.size, 1)
        last = allowed[best - 1]
        first = np.argsort(-guess[candidates], kind="stable")
        keep = scorer._tenths(candidates.size, 3)
        ordered = candidates[first]
        if guess[ordered[keep - 1]] == guess[ordered[keep]]:
            raise ValueError("Two designs tie at the cut, and the scorer would average over them.")
        kept = ordered[:keep]
        kept = kept[by_reference[kept]]
        near = truth[kept] >= last - scorer.reference_error(observable, allowed)
        top = truth[kept] >= last
        # The recall is capped at 1, so a near-best design counts only where a best one is lost.
        found["best"] += best
        found["kept"] += int(top.sum())
        found["near"] += min(int((near & ~top).sum()), best - int(top.sum()))
    return found


def design_rows(
    scorer: Any,  # noqa: ANN401
    phases: tuple[str, ...],
    models: tuple[str, ...],
) -> list[dict[str, Any]]:
    """Return every design with the reference's observables and each model's."""
    rows = []
    for phase in phases:
        both = {name: scorer.load(name, phase) for name in scorer.REFERENCES}
        first = both["corrected"]
        for i in range(first.radius_nm.size):
            rows.append(
                {
                    "set": phase,
                    "concentration_M": float(first.concentration_M[i]),
                    "radius_nm": float(first.radius_nm[i]),
                    "thickness_nm": float(first.thickness_nm[i]),
                    "wall_charge_C_m2": float(first.charge_C_m2[i]),
                    "corrected": [rounded(both["corrected"].reference[o][i]) for o in OBSERVABLES],
                    "uncorrected": [
                        rounded(both["uncorrected"].reference[o][i]) for o in OBSERVABLES[:2]
                    ],
                    **{m: [rounded(first.models[m][o][i]) for o in OBSERVABLES] for m in models},
                }
            )
    return rows


@table("I2b-1")
def every_term(reader: Reader) -> dict[str, Any]:
    """Every design, cell and mark of Spike 2b, for each model, observable, range and reference."""
    with reader.module(SPIKES["2b"], "score", SCORER_2B) as scorer:
        marks, tolerant, cells, block = {}, {}, {}, {}
        for against in ("corrected", "uncorrected"):
            solved = scorer.load(against)
            cells[against] = cell_rows(scorer, solved, MODELS_2B)
            ranges = {"whole": np.ones_like(solved.feasible), "above": solved.radius_nm >= 1.0}
            marks[against] = {
                name: {
                    model: mark_rows(scorer, solved, model, within, judged=model != "index")
                    for model in MODELS_2B
                }
                for name, within in ranges.items()
            }
            tolerant[against] = {
                name: {model: admitted(scorer, solved, model, within) for model in MODELS_2B}
                for name, within in ranges.items()
            }
            outside = scorer.load(against, "block")
            rows = []
            for c in np.unique(outside.concentration_M):
                chosen = outside.feasible & (outside.concentration_M == c)
                for model in MODELS_2B:
                    for observable in OBSERVABLES[:2]:
                        rho = scorer.spearman(
                            outside.models[model][observable][chosen],
                            outside.reference[observable][chosen],
                        )
                        rows.append(
                            {
                                "concentration_M": float(c),
                                "model": model,
                                "observable": observable,
                                "rho": rounded(rho),
                                "text": f"{rho:.3f}",
                            }
                        )
            block[against] = rows
        designs = design_rows(scorer, ("factorial", "block"), MODELS_2B)
    seen = [each["wall_charge_C_m2"] for each in designs if each["set"] == "factorial"]
    return {
        "strongest_C_m2": min(seen),
        "floor": registered(reader, "2b"),
        "observables": list(OBSERVABLES),
        "marks": marks,
        "tolerant": tolerant,
        "cells": cells,
        "block": block,
        "designs": designs,
    }


# -- Spike 2 -----------------------------------------------------------------------------------

SCORER_2 = ("score.py", "rom.py", "results/reference.csv", "results/rom.csv")
MODELS_2 = ("V3", "V2", "V1", "index")


@table("S2-1")
def cells_2(reader: Reader) -> dict[str, Any]:
    """Return V3's rho of the conductance in each cell."""
    with reader.module(SPIKES["2"], "score", SCORER_2) as scorer:
        solved = scorer.load()
        found = cell_rows(scorer, solved, ("V3",))
        everything = np.ones_like(solved.feasible)
        pooled = scorer.pooled(solved, "V3", "G/V0", everything)
    rows = [row for row in found if row.pop("observable") == "G/V0"]
    scored = [row["V3"] for row in rows if row["scored"]]
    return {
        "floor": floor(reader, "2"),
        "pooled": exact(pooled),
        "median": exact(float(np.median(scored))),
        "lowest": min(scored),
        "cells": rows,
    }


@table("S2-2")
def conductance_2(reader: Reader) -> dict[str, Any]:
    """Return every design's conductance over its bulk value, V3's and the reference's."""
    with reader.module(SPIKES["2"], "score", SCORER_2) as scorer:
        solved = scorer.load()
    return {
        "strongest_C_m2": float(min(solved.charge_C_m2)),
        "designs": [
            {
                "concentration_M": float(solved.concentration_M[i]),
                "radius_nm": float(solved.radius_nm[i]),
                "thickness_nm": float(solved.thickness_nm[i]),
                "wall_charge_C_m2": float(solved.charge_C_m2[i]),
                "reference": rounded(solved.reference["G/V0"][i]),
                "V3": rounded(solved.models["V3"]["G/V0"][i]),
            }
            for i in range(solved.radius_nm.size)
        ],
    }


@table("I2-1")
def every_model(reader: Reader) -> dict[str, Any]:
    """Return every design, cell and mark of Spike 2, and the exploratory variant's marks."""
    with reader.module(SPIKES["2"], "score", SCORER_2) as scorer:
        solved = scorer.load()
        ranges = {"whole": np.ones_like(solved.feasible), "above": solved.radius_nm >= 1.0}
        marks = {
            name: {
                model: mark_rows(scorer, solved, model, within, judged=model != "index")
                for model in MODELS_2
            }
            for name, within in ranges.items()
        }
        cells = cell_rows(scorer, solved, MODELS_2)
        designs = [
            {
                "concentration_M": float(solved.concentration_M[i]),
                "radius_nm": float(solved.radius_nm[i]),
                "thickness_nm": float(solved.thickness_nm[i]),
                "wall_charge_C_m2": float(solved.charge_C_m2[i]),
                "reference": [rounded(solved.reference[o][i]) for o in OBSERVABLES],
                **{m: [rounded(solved.models[m][o][i]) for o in OBSERVABLES] for m in MODELS_2},
            }
            for i in range(solved.radius_nm.size)
        ]
    text = reader.text(SPIKES["2"], "results/after-check.txt")
    least = registered(reader, "2")
    judged = [each["V3"] for each in cells if each["observable"] == "G/V0" and each["scored"]]
    return {
        # Where M1's floor is read: V3's conductance over the whole set.
        "under_floor": {"scored": len(judged), "under": sum(rho < least for rho in judged)},
        "floor": least,
        "observables": list(OBSERVABLES),
        "marks": marks,
        "exploratory": exploratory_marks(text),
        "cells": cells,
        "designs": designs,
    }


def exploratory_marks(text: str) -> dict[str, list[dict[str, Any]]]:
    """Return the total-current variant's marks as ``after-check.txt`` prints them."""
    block = text.split("V3 with one series for the total current (outside the brief)\n")[1]
    found = {}
    for name, title in (("whole", "the whole set"), ("above", "1 nm and above")):
        line = re.search(rf"^  {title}: (.*)$", block, flags=re.MULTILINE)
        assert line is not None
        parts = dict(re.findall(r"(M\d) (.*?)(?=; M\d |; misses)", line[1]))
        found[name] = [{"mark": mark, "text": shown} for mark, shown in parts.items()]
    return found
