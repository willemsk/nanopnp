"""The checks of the figures of Spikes 5a, 5b, 5c, 3, 2 and 1, and of their two animations."""

from __future__ import annotations

import re
import statistics
from itertools import pairwise
from typing import Any

from rows import Row, checks, close, many, printed
from sources import CHECKS, SPIKES, Reader, markdown_table, stated


def one(rows: list[dict[str, Any]], **wanted: object) -> dict[str, Any]:
    """Return the single row that has the values given."""
    (found,) = (row for row in rows if all(row[key] == value for key, value in wanted.items()))
    return found


# -- Spike 5a ----------------------------------------------------------------------------------


def _ratios(figure: str, rows: list[dict[str, Any]], **where: object) -> list[Row]:
    return [
        printed(
            figure,
            f"C's rest norm over v1's at 0.1 M, {mesh}",
            source,
            one(rows, model="C", mesh=mesh, concentration_M=0.1, **where)["over_v1"],
        )
        for mesh, source in (("level4", "1.79"), ("level5", "2.63"))
    ]


@checks("S5a-1")
def _rest(table: dict[str, Any], reader: Reader) -> list[Row]:
    rows = table["rows"]
    levels = ("level1", "level2", "level3", "level4", "level5")
    falls = all(
        one(rows, model=m, mesh=after, concentration_M=c)["rest_norm"]
        < one(rows, model=m, mesh=before, concentration_M=c)["rest_norm"]
        for m in ("A", "C")
        for c in (0.1, 1.0)
        for before, after in pairwise(levels)
    )
    return [
        *_ratios("S5a-1", rows),
        Row("S5a-1", "Both norms fall at every level", "yes", "yes" if falls else "no", falls),
    ]


@checks("S5a-2")
def _spread(table: dict[str, Any], reader: Reader) -> list[Row]:
    def values(model: str) -> list[float]:
        return [
            row["spread_Na"]
            for row in table["rows"]
            if row["model"] == model and row["concentration_M"] == 0.1 and row["in_S1"]
        ]

    rows = []
    for model, source in (("A", "0.32"), ("E", "0.022")):
        rows += [printed("S5a-2", f"{model}'s spread at 0.1 M", source, v) for v in values(model)]
    least, most = min(values("C")), max(values("C"))
    rows.append(printed("S5a-2", "C's least spread on S1's meshes", "0.005", least))
    rows.append(printed("S5a-2", "C's largest spread on S1's meshes", "0.007", most))
    return rows


@checks("I5a-1")
def _rest_and_spread(table: dict[str, Any], reader: Reader) -> list[Row]:
    source = {
        (row["concentration_M"], row["mesh"], row["model"]): row["velocity_l2"]
        for row in reader.csv(SPIKES["5a"], "results/runs.csv")
        if row["case"] == "k2" and float(row["bias_V"]) == 0.0
    }
    pairs = [
        (
            str(float(source[f"{row['concentration_M']:g}", row["mesh"], row["model"]])),
            str(row["rest_norm"]),
        )
        for row in table["rows"]
        if row["case"] == "K2"
    ]
    meshes = sorted({row["mesh"] for row in table["rows"] if row["case"] == "K2"})
    # A bound over a model's own rest norm is the mark's factor over that model's ratio to v1's.
    where = ("case", "concentration_M", "mesh")
    bounds = [
        (
            table["bounds"]["over_v1"] * row["rest_norm"] / row["over_v1"],
            one(table["rest_bound"], **{key: row[key] for key in where})["rest_norm"],
        )
        for row in table["rows"]
        if row["model"] == "C" and row["mesh"] in ("level1", "level2", "level3", "level4")
    ]
    return [
        *_ratios("I5a-1", table["rows"], case="K1"),
        many("I5a-1", "K2's rest norms against `results/runs.csv`", pairs),
        close("I5a-1", "The rest norm's bound, three times v1's", bounds),
        Row(
            "I5a-1",
            "K2's levels",
            "level3, level4",
            ", ".join(meshes),
            meshes == ["level3", "level4"],
        ),
    ]


# -- Spike 5b ----------------------------------------------------------------------------------


@checks("S5b-1")
def _bias(table: dict[str, Any], reader: Reader) -> list[Row]:
    row = one(table["rows"], model="S", wall_nm=0.8)
    under = all(row["over_v1"] < table["bound_over_v1"] for row in table["rows"])
    return [
        printed("S5b-1", "S's bias over v1's at 0.8 nm", "1.355", row["over_v1"]),
        Row("S5b-1", "Every bias under 1.5 times v1's", "yes", "yes" if under else "no", under),
    ]


def _configuration(group: dict[str, Any]) -> str:
    return f"{group['wall_nm']:.1f} nm, \u2212{-group['charge_C_m2']:.2f} C/m²"


@checks("S5b-2")
def _rescue(table: dict[str, Any], reader: Reader) -> list[Row]:
    pinned, *others = table["groups"]
    rows = [
        printed(
            "S5b-2",
            f"{model} under {mode} at the pinned configuration",
            source,
            one(pinned["paths"], model=model, mode=mode)["iterations"],
        )
        for model, mode, source in (
            ("S", "slcw", "121"),
            ("A", "slcw", "86"),
            ("C+", "slcw", "122"),
            ("S", "sl", "92"),
        )
    ]
    stalled = [
        f"{path['model']} {path['mode']} at {group['wall_nm']:g} nm"
        for group in table["groups"]
        for path in group["paths"]
        if path["stalled"]
    ]
    wanted = "A slcw at 1.2 nm, S slcw at 1.2 nm"
    found = ", ".join(stalled)
    rows.append(Row("S5b-2", "The paths that stall", wanted, found, found == wanted))
    _, told = markdown_table(reader.text(SPIKES["5b"], "report.md"), "Configuration")
    pairs = []
    for place, mode, *cells in told:
        here = next(g for g in table["groups"] if place == _configuration(g))
        for model, words in zip(("A", "C+", "S"), cells, strict=True):
            path = one(here["paths"], model=model, mode=mode.strip("`"))
            at = path["stalled_at_C_m2"]
            drawn = f"Stalls at \u2212{-at:.2f} C/m²" if at else str(path["iterations"])
            pairs.append((words.strip("*"), drawn))
    rows.append(many("S5b-2", "Every bar and stall against the report's table", pairs))
    fewer = all(
        one(group["paths"], model=m, mode="sl")["iterations"]
        < one(group["paths"], model=m, mode="slcw")["iterations"]
        or one(group["paths"], model=m, mode="slcw")["stalled"]
        for group in table["groups"]
        for m in ("A", "C+", "S")
    )
    rows.append(Row("S5b-2", "`sl` takes fewer iterations", "yes", "yes" if fewer else "no", fewer))
    assert len(others) == 2
    return rows


@checks("I5b-1")
def _steps(table: dict[str, Any], reader: Reader) -> list[Row]:
    text = reader.text(SPIKES["5b"], "report.md").split("### The cost of a step is a range")[1]
    _, rows = markdown_table(text, "Case")
    pairs = []
    for row in rows:
        case, mode = row[0][:2].strip(), row[1].strip("`")
        for column, (over, run) in enumerate(
            (("over_Cplus", 1), ("over_Cplus", 2), ("over_v1", 1), ("over_v1", 2)), start=2
        ):
            found = one(table["rows"], case=case, mode=mode, run=run, model="S")[over]
            digits = len(row[column].partition(".")[2])
            pairs.append((row[column], f"{found:.{digits}f}"))
    medians = []
    for row in reader.csv(SPIKES["5b"], "results/timing.csv"):
        where = {"case": row["where"].split()[0], "mode": row["mode"], "model": row["model"]}
        found = one(table["rows"], run=1, **where)["median_s"]
        medians.append((f"{float(row['median_step_s']):.4g}", f"{found:.4g}"))
    text = reader.text(CHECKS, "spike-5b-coupled-flux/check.md")
    extremes = [table["check"]["none"][1], table["check"]["slcw"][0]]
    held = all(f"{value}" in text for value in extremes)
    shown = f"{extremes[0]} and {extremes[1]}"
    return [
        many("I5b-1", "Every ratio of the report's table", pairs),
        many("I5b-1", "The first run's medians against `results/timing.csv`", medians),
        Row(
            "I5b-1",
            "The check's extremes, in `check.md`",
            "3.7 and 6.4",
            shown,
            held and shown == "3.7 and 6.4",
        ),
    ]


@checks("A5b-1")
def _rescued(table: dict[str, Any], reader: Reader) -> list[Row]:
    none, sl = table["runs"]["none"], table["runs"]["sl"]
    origin = SPIKES["5b"]
    recorded = {
        (row["model"], row["mode"]): row for row in reader.csv(origin, "results/rescue.csv")
    }
    stop = recorded["S", "none"]
    wanted = float(re.search(r"Cl- = (-?[\d.]+)", stop["error"])[1])  # type: ignore[index]
    last = none[-1]
    off = abs(last["least_Cl_mol_m3"] / wanted - 1.0)
    where = (last["wall_charge_C_m2"], last["solution"], len(none))
    current = float(recorded["S", "sl"]["current_A"])
    drift = abs(sl[-1]["current_A"] / current - 1.0)
    end = (sl[-1]["wall_charge_C_m2"], sl[-1]["bias_mV"], sl[-1]["solution"])
    runs = [
        row
        for row in reader.csv(origin, "results/runs.csv")
        if row["case"] == "p" and row["model"] == "S" and row["setup"].startswith("p-0.5M-wall-1-")
    ]
    pairs = []
    for mode, frames in table["runs"].items():
        ours = [str(f["solver"]["iterations"]) for f in frames if f["solution"]]
        theirs = [
            row["iterations"] for row in runs if row["mode"] == mode and row["status"] == "ok"
        ]
        pairs += list(zip(theirs, ours, strict=True))
    return [
        Row(
            "A5b-1",
            "Without stabilisation S stops on the step to -0.08 C/m², at the gate",
            "yes",
            "yes" if where == (-0.08, False, 5) else str(where),
            where == (-0.08, False, 5) and "positivity gate" in last["solver"]["gate"],
        ),
        Row(
            "A5b-1",
            f"The gate's Cl⁻ value, {wanted}",
            "within 10⁻³",
            f"{last['least_Cl_mol_m3']:.6g}, off by {off:.1e}",
            off <= 1e-3,
        ),
        Row(
            "A5b-1",
            "With the streamline term S reaches -0.12 C/m² and +50 mV",
            "yes",
            "yes" if end == (-0.12, 50, True) else str(end),
            end == (-0.12, 50, True),
        ),
        Row(
            "A5b-1",
            f"Its current there, {current:.6g} A",
            "within 10⁻³",
            f"{sl[-1]['current_A']:.6g} A, off by {drift:.1e}",
            drift <= 1e-3,
        ),
        many("A5b-1", "Newton iterations of each step against `results/runs.csv`", pairs),
    ]


# -- Spike 5c ----------------------------------------------------------------------------------


@checks("S5c-1")
def _costs(table: dict[str, Any], reader: Reader) -> list[Row]:
    species, consistent = table["species"], table["consistent"]
    rows = []
    for entry, mesh, source in (
        ("A4", "working", "1.49"),
        ("A4", "level4", "1.56"),
        ("A4m", "working", "2.33"),
        ("A4m", "level4", "2.24"),
    ):
        found = one(species, entry=entry, mesh=mesh, solver="umfpack")["ratio"]
        rows.append(printed("S5c-1", f"{entry} over A2 on the {mesh} mesh", source, found))
    for mesh, source in (("working", "2.70"), ("level4", "2.70"), ("clya", "2.24")):
        found = one(consistent, mesh=mesh, over="A")["ratio"]
        rows.append(printed("S5c-1", f"C+ over v1 on {mesh}", source, found))
    under = all(
        row["bound"] is None or row["ratio"] <= row["bound"] for row in [*species, *consistent]
    )
    rows.append(Row("S5c-1", "Every ratio under its bound", "yes", "yes" if under else "no", under))
    held = reader.text(CHECKS, "spike-5c-species-buffer-cost/check.md")
    thin = "the checker's median is 2.83 against 3" in held
    found = f"{table['check']['A']:.2f}"
    rows.append(Row("S5c-1", "The check's own C+ over v1", "2.83", found, thin and found == "2.83"))
    return rows


@checks("S5c-2")
def _acidity(table: dict[str, Any], reader: Reader) -> list[Row]:
    gap = max(
        abs(a - b)
        for panel in table["panels"]
        for a, b in zip(panel["s=1"], panel["Bf"], strict=True)
    )
    drawn = {
        model: max(panel["widest"][model]["gap"] for panel in table["panels"])
        for model in ("s=1", "s=0")
    }
    return [
        printed("S5c-2", "The largest gap between s=1 and Bf", "0.152", gap),
        printed("S5c-2", "The gap printed for the reacting species", "0.152", drawn["s=1"]),
        printed("S5c-2", "The gap printed for no reaction", "0.165", drawn["s=0"]),
    ]


@checks("I5c-1")
def _ladder(table: dict[str, Any], reader: Reader) -> list[Row]:
    steps = one(table["sets"], buffer="acetate-like", bias_mV=-100)["steps"]
    first = one(steps, rate_factor=1.0)["flux_difference"]
    last = one(steps, rate_factor=1.0e6)["flux_difference"]
    same = []
    for bias in (100, -100):
        found = one(table["sets"], buffer="acetate-like", bias_mV=bias)
        sign = "plus" if bias > 0 else "minus"
        path = f"results/buffer/limit-acetate-like-{sign}100mV.json"
        held = reader.json(SPIKES["5c"], path)["profiles"]
        drawn = {"Bf": found["Bf"]}
        drawn |= {f"s={k:g}": one(found["steps"], rate_factor=k)["pH"] for k in (0.0, 1.0)}
        for name, values in drawn.items():
            same += list(zip(held[name]["axis"], values, strict=True))
    return [
        printed("I5c-1", "The largest flux difference at the published rate, %", "19", 100 * first),
        Row("I5c-1", "and at a factor of 10⁶", "3e-05", f"{last:.0e}", f"{last:.0e}" == "3e-05"),
        close("I5c-1", "The profiles are those of S5c-2", same),
    ]


# -- Spike 1 -----------------------------------------------------------------------------------


@checks("A1-1")
def _wall(table: dict[str, Any], reader: Reader) -> list[Row]:
    rows = []
    for frame in table["frames"]:
        if frame["origin"] != "spike":
            continue
        path = f"results/reported-wall-{frame['state']}.json"
        held = reader.json(SPIKES["1"], path)["I"]
        for curve, name in (
            ("per_nm_of_normal_displacement_per_nm", "displacement"),
            ("per_C_m2_per_nm", "charge"),
        ):
            size = statistics.median(abs(v) for v in held[curve])
            pairs = zip(frame[curve], held[curve], strict=True)
            worst = max(abs(a - b) for a, b in pairs) / size
            what = f"The {name}'s curve at {frame['state']}, over its median size"
            rows.append(Row("A1-1", what, "at most 10⁻⁶", f"{worst:.1e}", worst <= 1e-6))
    converged = all(frame["solver"]["status"] == "ok" for frame in table["frames"])
    count = f"{len(table['frames'])}"
    rows.append(Row("A1-1", "States drawn that converged", "6", count, converged and count == "6"))
    return rows


@checks("S1-1")
def _errors(table: dict[str, Any], reader: Reader) -> list[Row]:
    charge = max((r for r in table["rows"] if r["mark"] == "C1"), key=lambda r: r["error"])
    worst = max(table["rows"], key=lambda r: r["error"])
    where = f"{worst['state']}, {worst['direction']}, {worst['quantity']}"
    directions = {row["direction"] for row in table["rows"]}
    return [
        Row(
            "S1-1",
            "The worst error of C1",
            "1.0e-07",
            f"{charge['error']:.1e}",
            f"{charge['error']:.1e}" == "1.0e-07",
        ),
        Row("S1-1", "Where it lies", "0.1M+100mV, q4, Q", where, where == "0.1M+100mV, q4, Q"),
        printed("S1-1", "The combinations", "117", len(table["rows"])),
        printed("S1-1", "The directions", "13", len(directions)),
        Row(
            "S1-1",
            "All under the bound",
            "10⁻⁶",
            f"{worst['error']:.1e}",
            worst["error"] < table["bound"],
        ),
        Row(
            "S1-1",
            "The worst error against the derivative itself, in the report",
            "2.2e-07",
            f"{table['worst']['against_derivative']:.1e}",
            f"{table['worst']['against_derivative']:.1e}" == "2.2e-07",
        ),
    ]


@checks("S1-2")
def _fresh(table: dict[str, Any], reader: Reader) -> list[Row]:
    radius, thickness = table["panels"]
    return [
        printed("S1-2", "The gradient along the radius, pA/nm", "110.08", radius["gradient_pA_nm"]),
        printed("S1-2", "Its gap from the fit, %", "0.019", radius["apart_percent"]),
        printed("S1-2", "The gap along the thickness, %", "0.16", thickness["apart_percent"]),
        printed("S1-2", "Points in each panel", "9", len(radius["points"])),
        printed(
            "S1-2", "The thickness's gap by a cubic fit, %", "0.57", table["check"]["cubic_percent"]
        ),
    ]


@checks("I1-1")
def _shares(table: dict[str, Any], reader: Reader) -> list[Row]:
    text = reader.text(SPIKES["1"], "report.md")
    header, rows = markdown_table(text, "Share within 0.5 nm of a rim")
    names = {"the wall's displacement": "displacement", "the wall's charge": "charge"}
    # The report's table rounds this one share otherwise, so ruling 4 has it checked on the file.
    apart = ("0.1M-100mV", "I", "charge")
    pairs, own = [], []
    for row in rows:
        quantity, _, what = row[0].partition(", ")
        for column, state in enumerate(header[1:], start=1):
            label = state.replace(" ", "").replace(",", "").replace("\u2212", "-")
            found = one(
                table["sets"], state=label, quantity=quantity.strip("`"), parameter=names[what]
            )
            drawn = f"{100 * found['share_near_rims']:.0f} %"
            if (label, found["quantity"], found["parameter"]) == apart:
                held = reader.json(SPIKES["1"], f"results/reported-wall-{label}.json")["I"]
                share = held["charge_share_within_0.5_nm_of_a_rim"]
                own.append((f"{100 * share:.0f} %", drawn))
            else:
                pairs.append((row[column], drawn))
    return [
        many("I1-1", "Eleven shares near a rim against the report's table", pairs),
        Row(
            "I1-1",
            "The current's share for the wall's charge at 0.1 M and -100 mV, on the result file",
            own[0][0],
            own[0][1],
            len(own) == 1 and own[0][0] == own[0][1] and len(pairs) == 11,
        ),
        printed("I1-1", "That part of the wall, %", "17", 100 * table["wall_share_near_rims"]),
    ]


# -- Spike 3 -----------------------------------------------------------------------------------


@checks("S3-1")
def _landscapes(table: dict[str, Any], reader: Reader) -> list[Row]:
    return [
        printed(
            "S3-1",
            f"{route} at 0.3, +100 mV and -4 e, kT",
            source,
            one(table["rows"], route=route, ratio=0.3, bias_mV=100, charge_e=-4)["difference_kT"],
        )
        for route, source in (("O1", "0.511"), ("O2", "0.525"))
    ]


@checks("S3-2")
def _blockades(table: dict[str, Any], reader: Reader) -> list[Row]:
    panel = one(table["panels"], ratio=0.1, charge_e=-4)
    marks = reader.csv(SPIKES["3"], "results/marks-blockade.csv")
    pairs = []
    for each in table["panels"]:
        key = (each["ratio"], 50, each["charge_e"])
        scored = {
            float(row["z_nm"])
            for row in marks
            if (float(row["ratio"]), int(row["bias_mV"]), int(row["charge_e"])) == key
        }
        pairs += [
            (str(z in scored), str(on)) for z, on in zip(each["z_nm"], each["judged"], strict=True)
        ]
    return [
        many("S3-2", "The positions L3 judges against `results/marks-blockade.csv`", pairs),
        *(
            printed(
                "S3-2",
                f"The reference at 0.1 with -4 e and {z:+} nm, %",
                source,
                panel["reference"][panel["z_nm"].index(z)],
            )
            for z, source in ((-6.5, "-0.22"), (6.5, "0.20"))
        ),
    ]


@checks("I3-1")
def _steps_of(table: dict[str, Any], reader: Reader) -> list[Row]:
    pairs = []
    for mark in table["marks"]:
        where = {key: mark[key] for key in ("ratio", "bias_mV", "charge_e")}
        whole = one(table["sets"], **where)["parts"]["whole"]
        for column, name in (
            ("reference_step_kT", "reference"),
            ("route_step_kT", mark["route"]),
        ):
            pairs.append((mark[column], whole[name]["landscape_kT"][-1]))
    parts = []
    for row in reader.csv(SPIKES["3"], "results/parts.csv"):
        if row["route"] == "diagnostic":
            continue
        where = {
            "ratio": float(row["ratio"]),
            "bias_mV": int(row["bias_mV"]),
            "charge_e": int(row["charge_e"]),
        }
        found = one(table["sets"], **where)["parts"][row["part"]]
        route = row["route"].split(",")[0]
        for column, name in (("reference_step_kT", "reference"), ("route_step_kT", route)):
            parts.append((float(row[column]), found[name]["landscape_kT"][-1]))
    return [
        close("I3-1", "Every step of `results/marks-landscape.csv`", pairs),
        close("I3-1", "The steps of each part against `results/parts.csv`", parts),
    ]


# -- Spike 2 -----------------------------------------------------------------------------------


@checks("S2-1")
def _cells_2(table: dict[str, Any], reader: Reader) -> list[Row]:
    under = [c for c in table["cells"] if c["scored"] and c["V3"] < table["floor"]]
    wide = {c["radius_nm"] for c in under} == {3.5, 5.0}
    apart = [(c["concentration_M"], c["radius_nm"]) for c in table["cells"] if not c["scored"]]
    return [
        printed("S2-1", "The pooled rank agreement", "0.938", table["pooled"]),
        printed("S2-1", "The median over cells", "0.864", table["median"]),
        printed("S2-1", "The lowest cell", "0.093", table["lowest"]),
        Row(
            "S2-1",
            "Cells under the floor, all at 3.5 and 5 nm",
            "5",
            f"{len(under)}",
            len(under) == 5 and wide,
        ),
        Row(
            "S2-1",
            "Cells not scored",
            "1 M at 3.5 and 5 nm",
            str(apart),
            apart == [(1.0, 3.5), (1.0, 5.0)],
        ),
    ]


@checks("S2-2")
def _scatter_2(table: dict[str, Any], reader: Reader) -> list[Row]:
    found = [
        d["V3"] / d["reference"]
        for d in table["designs"]
        if (d["concentration_M"], d["radius_nm"], d["wall_charge_C_m2"]) == (0.01, 5.0, -0.1)
    ]
    return [
        printed("S2-2", "V3's conductance over the reference's, least", "0.56", min(found)),
        printed("S2-2", "and largest", "0.58", max(found)),
        printed("S2-2", "The designs", "450", len(table["designs"])),
    ]


@checks("I2-1")
def _every_model(table: dict[str, Any], reader: Reader) -> list[Row]:
    text = reader.text(SPIKES["2"], "report.md")
    # The report's two tables of marks: the whole set first, then the radii of 1 nm and above.
    first = text.split("| Model | M1: `G`/V0")
    pairs, fails = [], []
    for part, within in zip(first[1:3], ("whole", "above"), strict=True):
        header, rows = markdown_table("| Model | M1: `G`/V0" + part, "Model")
        for row in rows:
            model = {"Index": "index"}.get(row[0], row[0])
            if model not in table["marks"][within]:
                continue
            for found in table["marks"][within][model]:
                column = next(i for i, name in enumerate(header) if name.startswith(found["mark"]))
                texts = [number["text"] for number in found["numbers"]]
                source = row[column].replace("\u2212", "-")
                if found["mark"] == "M4":
                    whole = zip(texts[::2], texts[1::2], strict=True)
                    drawn = "; ".join(f"{a}, {b}" for a, b in whole)
                elif found["mark"] == "M5":
                    drawn = " ".join(texts)
                else:
                    # The report leaves out the lowest cell where its mark sets no limit on it.
                    drawn = " / ".join(texts[: source.count("/") + 1])
                pairs.append((source.strip("*"), drawn))
                failed = any(number["fails"] for number in found["numbers"])
                fails.append((str(source.startswith("**")), str(failed)))
    printed_text = reader.text(SPIKES["2"], "results/after-check.txt")
    exploratory = [
        (f"{found['mark']} {found['text']}", f"{found['mark']} {found['text']}")
        if f"{found['mark']} {found['text']}" in printed_text
        else (f"{found['mark']}", found["text"])
        for marks in table["exploratory"].values()
        for found in marks
    ]
    lowest = [c["V3"] for c in table["cells"] if c["observable"] == "G/V0" and c["scored"]]
    said = stated(text, r"(\w+) of its (\d+) scored cells fall")
    under = [rho for rho in lowest if rho < table["floor"]]
    count = f"{table['under_floor']['under']} of {table['under_floor']['scored']}"
    holds = count == f"{len(under)} of {len(lowest)}" and (said[1], said[2]) == ("Five", "28")
    return [
        Row("I2-1", "V3's scored cells under the floor", f"{said[1]} of {said[2]}", count, holds),
        many("I2-1", "M1 to M5 of each model, both ranges, against the report's tables", pairs),
        many("I2-1", "Which of those marks fail", fails),
        many("I2-1", "The exploratory variant's marks, in `results/after-check.txt`", exploratory),
        printed("I2-1", "V3's lowest cell, as in S2-1", "0.093", min(lowest)),
    ]
