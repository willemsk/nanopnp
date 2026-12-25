"""The tables of Spikes 5a, 5b and 5c."""

from __future__ import annotations

import re
import statistics
from collections import defaultdict
from itertools import pairwise
from typing import Any

from registry import exact, table
from sources import CHECKS, SPIKES, Reader, stated

# -- Spike 5a ----------------------------------------------------------------------------------

WALL_NM = {"level1": 0.2, "level2": 0.1, "level3": 0.05, "level4": 0.025, "level5": 0.0125}
"""The wall's element size of each level: the brief's four, and the entry's for the fifth."""

WORKING_NM = 0.05
"""The working mesh's: ``NUM-30``'s ``min(0.05 nm, lambda_D / 5)`` is 0.05 nm at both salts."""

IN_S1 = ("working", "level3", "level4")
MODELS_5A = ("A", "B", "C", "C_S", "E")


def rest_rows(reader: Reader) -> list[dict[str, Any]]:
    """Return every solve at rest of K1 and K2, the fifth level after the four of the brief."""
    origin = SPIKES["5a"]
    rows = []
    for path, exploratory in (("results/runs.csv", False), ("results/after-check.csv", True)):
        for row in reader.csv(origin, path):
            if float(row["bias_V"]) != 0.0 or row["case"] not in ("k1", "k2"):
                continue
            if row["model"] not in MODELS_5A:
                continue
            mesh = row["mesh"]
            rows.append(
                {
                    "case": row["case"].upper(),
                    "concentration_M": float(row["concentration_M"]),
                    "mesh": mesh,
                    "wall_nm": WALL_NM.get(mesh, WORKING_NM),
                    "model": row["model"],
                    "status": "exploratory" if exploratory else "registered",
                    "rest_norm": float(row["velocity_l2"]),
                    "spread_Na": float(row["spread Na+"]),
                    "spread_Cl": float(row["spread Cl-"]),
                }
            )
    norms = {_place(row): row["rest_norm"] for row in rows if row["model"] == "A"}
    for row in rows:
        row["over_v1"] = exact(row["rest_norm"] / norms[_place(row)])
    return rows


def _place(row: dict[str, Any]) -> tuple[str, float, str]:
    return row["case"], row["concentration_M"], row["mesh"]


@table("S5a-1")
def rest_against_mesh(reader: Reader) -> dict[str, Any]:
    """Return the rest norms of v1 and C on K1's levels, and their ratio."""
    kept = ("concentration_M", "mesh", "wall_nm", "model", "status", "rest_norm", "over_v1")
    brief = reader.text(SPIKES["5a"], "brief.md")
    stated(brief, r"\| S3 \|.*?at most three times A's at every level")
    # The brief gives the four levels' wall sizes, and the fifth halves the last.
    for before, after in pairwise(list(WALL_NM.values())[:4]):
        stated(brief, rf"\(\S+, {before:g}\)`.*?, {after:g}\)`")
    return {
        "bound": 3.0,
        "rows": [
            {key: row[key] for key in kept}
            for row in rest_rows(reader)
            if row["case"] == "K1" and row["model"] in ("A", "C") and row["mesh"] in WALL_NM
        ],
    }


@table("S5a-2")
def spread_of_potential(reader: Reader) -> dict[str, Any]:
    """Return the spread of the Na+ potential on K1, for v1, the control and C."""
    kept = ("concentration_M", "mesh", "wall_nm", "model", "spread_Na")
    ceiling = stated(reader.text(SPIKES["5a"], "brief.md"), r"\| S1 \|.*?At most ([\d.]+);")
    return {
        "ceiling": float(ceiling[1]),
        "rows": [
            {**{key: row[key] for key in kept}, "in_S1": row["mesh"] in IN_S1}
            for row in rest_rows(reader)
            if row["case"] == "K1" and row["model"] in ("A", "E", "C") and row["mesh"] != "level5"
        ],
    }


@table("I5a-1")
def rest_and_spread(reader: Reader) -> dict[str, Any]:
    """Return both measures for every model, salt and case at rest, with the bound of each."""
    rows = rest_rows(reader)
    bounds = {"over_v1": 3.0, "spread": 0.01}
    # The mark sets the rest norm's bound at three times v1's on each level that it reads.
    limit = [
        {
            **{key: row[key] for key in ("case", "concentration_M", "mesh", "wall_nm")},
            "rest_norm": exact(bounds["over_v1"] * row["rest_norm"]),
        }
        for row in rows
        if row["model"] == "A" and row["mesh"] in list(WALL_NM)[:4]
    ]
    return {"bounds": bounds, "rest_bound": limit, "rows": rows}


# -- Spike 5b ----------------------------------------------------------------------------------


@table("S5b-1")
def bias_against_mesh(reader: Reader) -> dict[str, Any]:
    """Return the bias of the streamline term on P's current, and the bound that T1 sets on it."""
    rows = [
        {
            "model": row["model"],
            "wall_nm": float(row["wall_h_nm"]),
            "bias_percent": float(row["bias_of_current_%"]),
            "uncertainty_percent": float(row["uncertainty_%"]),
        }
        for row in reader.csv(SPIKES["5b"], "results/modes.csv")
        if row["mode"] == "sl"
    ]
    brief = reader.text(SPIKES["5b"], "brief.md")
    share = float(stated(brief, r"\| T1 \|[^|]*\|.*?at each level at most ([\d.]+) times A's")[1])
    v1 = {row["wall_nm"]: row["bias_percent"] for row in rows if row["model"] == "A"}
    for row in rows:
        row["over_v1"] = exact(row["bias_percent"] / v1[row["wall_nm"]])
    bound = [{"wall_nm": wall, "bias_percent": exact(share * bias)} for wall, bias in v1.items()]
    return {"bound_over_v1": share, "bound": bound, "rows": rows}


@table("S5b-2")
def rescues(reader: Reader) -> dict[str, Any]:
    """Return the Newton iterations of each path to the three configurations.

    ``reached`` is the last state that converged, and ``stalled_at`` the charge that did not.
    """
    origin = SPIKES["5b"]
    pinned = [
        {
            "model": row["model"],
            "mode": row["mode"],
            "iterations": int(row["iterations"]),
            "stalled": row["status"] != "ok",
            "reached_C_m2": float(row["last_wall_charge_C_m2"]),
            "reached_mV": float(row["last_bias_mV"]),
            "stalled_at_C_m2": None,
        }
        for row in reader.csv(origin, "results/rescue.csv")
        if row["mode"] in ("sl", "slcw")
    ]
    paths: dict[tuple[float, float], dict[tuple[str, str], list[dict[str, str]]]] = {}
    for row in reader.csv(origin, "results/after-check-rescue.csv"):
        place = (float(row["wall_h_nm"]), float(row["last_wall_charge_C_m2"]))
        paths.setdefault(place, {}).setdefault((row["model"], row["mode"]), []).append(row)
    groups = [{"wall_nm": 1.0, "charge_C_m2": -0.12, "status": "registered", "paths": pinned}]
    for (wall, charge), found in paths.items():
        rows = []
        for (model, mode), steps in found.items():
            solved = [step for step in steps if step["status"] == "ok"]
            rows.append(
                {
                    "model": model,
                    "mode": mode,
                    "iterations": sum(int(step["iterations"]) for step in solved),
                    "stalled": len(solved) != len(steps),
                    "reached_C_m2": float(solved[-1]["wall_charge_C_m2"]),
                    "reached_mV": exact(1e3 * float(solved[-1]["bias_V"])),
                    # The charge of the step that did not converge, one after the last solved.
                    "stalled_at_C_m2": None
                    if len(solved) == len(steps)
                    else float(steps[len(solved)]["wall_charge_C_m2"]),
                }
            )
        groups.append(
            {"wall_nm": wall, "charge_C_m2": charge, "status": "exploratory", "paths": rows}
        )
    return {"groups": groups}


@table("I5b-1")
def step_times(reader: Reader) -> dict[str, Any]:
    """Return every timed step, the medians without each solve's first, and their ratios."""
    solves: dict[tuple[str, ...], list[tuple[int, float]]] = defaultdict(list)
    for row in reader.csv(SPIKES["5b"], "results/after-check-step-times.csv"):
        key = (row["run"], row["case"], row["mode"], row["model"])
        solves[key].append((int(row["step"]), float(row["seconds"])))
    medians = {
        key: statistics.median(seconds for step, seconds in steps if step > 1)
        for key, steps in solves.items()
    }
    rows = [
        {
            "run": int(run),
            "case": case.upper(),
            "mode": mode,
            "model": model,
            "median_s": exact(medians[run, case, mode, model]),
            "over_Cplus": exact(medians[run, case, mode, model] / medians[run, case, mode, "C+"]),
            "over_v1": exact(medians[run, case, mode, model] / medians[run, case, mode, "A"]),
            "seconds": [exact(seconds) for step, seconds in steps if step > 1],
        }
        for (run, case, mode, model), steps in solves.items()
    ]
    check = reader.text(CHECKS, "spike-5b-coupled-flux/check.md")
    found = re.search(
        r"S over v1 came out at ([\d.]+) to ([\d.]+) under `none` and ([\d.]+)", check
    )
    assert found is not None
    return {
        "check": {"none": [float(found[1]), float(found[2])], "slcw": [float(found[3])]},
        "rows": rows,
    }


# -- Spike 5c ----------------------------------------------------------------------------------

SPECIES = ("A3", "A4", "A3m", "A4m")
X1 = {"A3": 1.4, "A4": 1.8, "A3m": 1.8, "A4m": 2.6}
"""X1's bounds, which hold for the direct solver."""


@table("S5c-1")
def costs(reader: Reader) -> dict[str, Any]:
    """Return each step's time over its reference's, with the quartiles and the bound."""
    origin = SPIKES["5c"]
    species = []
    for mesh in ("working", "level4"):
        rows = reader.csv(origin, f"results/species-times-{mesh}.csv")
        for solver in ("umfpack", "split"):
            here = {row["entry"]: row for row in rows if row["solver"] == solver}
            for entry in SPECIES:
                species.append(
                    {
                        "mesh": mesh,
                        "solver": solver,
                        "entry": entry,
                        "bound": X1[entry] if solver == "umfpack" else None,
                        **_ratio(here[entry], here["A2"], "over_A2_median"),
                    }
                )
    consistent = []
    for mesh, over, path in (
        ("working", "A", "working"),
        ("level4", "A", "level4"),
        ("clya", "A", "clya"),
        ("working", "B", "working"),
        ("level4", "B", "level4"),
        # Y1's entries on ClyA were taken again, in a file that supersedes them.
        ("clya", "B", "clya-Y1"),
    ):
        rows = reader.csv(origin, f"results/consistent-times-{path}.csv")
        here = {row["entry"]: row for row in rows}
        consistent.append(
            {
                "mesh": mesh,
                "over": over,
                "bound": 3.0 if over == "A" else 1.25,
                **_ratio(here["C+"], here[over], f"over_{over}_median"),
            }
        )
    marks = {
        "species": reader.csv(origin, "results/marks-species.csv"),
        "consistent": reader.csv(origin, "results/marks-consistent.csv"),
    }
    _agree(species, consistent, marks)
    # The check timed C+ again on K1's working mesh, and no table holds its medians.
    text = " ".join(reader.text(CHECKS, "spike-5c-species-buffer-cost/check.md").split())
    said = re.search(r"C⁺ over A ([\d.]+) \(bound 3\) and C⁺ over B ([\d.]+) \(bound 1.25\)", text)
    if said is None:
        raise ValueError("The check does not state its own medians.")
    check = {"mesh": "working", "A": float(said[1]), "B": float(said[2])}
    return {"species": species, "consistent": consistent, "check": check}


def _ratio(row: dict[str, str], reference: dict[str, str], column: str) -> dict[str, float]:
    base = float(reference["step_median_s"])
    return {
        "ratio": float(row[column]),
        "first_quartile": exact(float(row["step_q1_s"]) / base),
        "third_quartile": exact(float(row["step_q3_s"]) / base),
    }


def _agree(
    species: list[dict[str, Any]],
    consistent: list[dict[str, Any]],
    marks: dict[str, list[dict[str, str]]],
) -> None:
    # The scorer's own files hold each ratio with its bound; the two readings have to be one.
    held = {row["where"]: row for rows in marks.values() for row in rows}
    for row in species:
        if row["solver"] == "umfpack":
            mark = held[f"{row['mesh']}, {row['entry']}: step over A2's"]
            if (float(mark["value"]), float(mark["bound"])) != (row["ratio"], row["bound"]):
                raise ValueError(f"The marks and the times differ on {row}.")
    for row in consistent:
        mark = held[f"{row['mesh']}: C+ over {row['over']}"]
        if (float(mark["value"]), float(mark["bound"])) != (row["ratio"], row["bound"]):
            raise ValueError(f"The marks and the times differ on {row}.")


AXIS_NM = [round(-6.0 + 12.0 * i / 480, 6) for i in range(481)]
"""``axis_profile``'s points: 481, evenly over z from -6 to +6 nm (``axis_half_nm``)."""

MODELS_5C = {"Bf": "Bf", "s=1": "s=1", "s=0": "s=0"}


def limit(reader: Reader, buffer: str, bias_mV: int) -> dict[str, Any]:
    """Return one file of the ladder of rates, with its axis confirmed."""
    sign = "plus" if bias_mV > 0 else "minus"
    found = reader.json(SPIKES["5c"], f"results/buffer/limit-{buffer}-{sign}{abs(bias_mV)}mV.json")
    counts = {len(profile["axis"]) for profile in found["profiles"].values()}
    if counts != {len(AXIS_NM)} or found["axis_half_nm"] != 6.0:
        raise ValueError("The profiles do not run over the axis that is drawn.")
    return dict(found)


@table("S5c-2")
def acidity(reader: Reader) -> dict[str, Any]:
    """Return the pH along the axis for the three models at both biases."""
    source = reader.text(SPIKES["5c"], "scripts/lab.py")
    if "np.linspace(-half_nm, half_nm, count)" not in source:
        raise ValueError("The axis is not sampled as the figure draws it.")
    panels = []
    for bias in (100, -100):
        profiles = limit(reader, "acetate-like", bias)["profiles"]
        drawn = {m: [exact(v) for v in profiles[m]["axis"]] for m in MODELS_5C}
        widest = {}
        for model in ("s=1", "s=0"):
            gaps = [abs(a - b) for a, b in zip(drawn[model], drawn["Bf"], strict=True)]
            at = gaps.index(max(gaps))
            widest[model] = {"index": at, "z_nm": AXIS_NM[at], "gap": exact(gaps[at])}
        panels.append({"bias_mV": bias, **drawn, "widest": widest})
    brief = reader.text(SPIKES["5c"], "brief.md")
    row = stated(brief, r"\| Acetate-like \|[^|]*\|[^|]*\| (\d+) mM \| ([\d.]+) \|")
    pore = float(stated(brief, r"against a membrane of (\d+) nm")[1])
    case = {"total_mM": float(row[1]), "pH": float(row[2]), "pore_nm": pore}
    membrane = [-0.5 * pore, 0.5 * pore]
    return {"case": case, "membrane_nm": membrane, "z_nm": AXIS_NM, "panels": panels}


@table("I5c-1")
def ladder(reader: Reader) -> dict[str, Any]:
    """Return the profiles and the differences from the reduction at every rate."""
    sets = []
    for buffer in ("acetate-like", "tris-like"):
        for bias in (100, -100):
            found = limit(reader, buffer, bias)
            steps = []
            for point in found["points"]:
                if point["model"] != "F4":
                    continue
                factor = point["rate_factor"]
                flux, apart = max(
                    point["flux_over_Bf_less_1"].items(), key=lambda pair: abs(pair[1])
                )
                steps.append(
                    {
                        "rate_factor": factor,
                        "flux": flux,
                        "flux_difference": exact(abs(apart)),
                        "pH_difference": exact(point["axis_pH_gap"]),
                        "pH": [exact(v) for v in found["profiles"][f"s={factor:g}"]["axis"]],
                    }
                )
            reduction = [exact(v) for v in found["profiles"]["Bf"]["axis"]]
            sets.append({"buffer": buffer, "bias_mV": bias, "Bf": reduction, "steps": steps})
    return {
        "bounds": {"flux_difference": 0.002, "pH_difference": 0.002},
        "membrane_nm": [-3.0, 3.0],
        "z_nm": AXIS_NM,
        "sets": sets,
    }
