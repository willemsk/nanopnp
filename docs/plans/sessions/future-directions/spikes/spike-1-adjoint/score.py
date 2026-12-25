"""Read the marks' records, give each mark's number, and name the verdict's class."""

from __future__ import annotations

import json
import math
from typing import Any

import kit
import numpy as np
from kit import CHARGES, QUANTITIES, SHAPES, STATES

OFFSETS = (-0.2, -0.1, -0.05, -0.02, 0.0, 0.02, 0.05, 0.1, 0.2)
Record = dict[str, Any]


def read(name: str) -> Record:
    """Return one record of ``results/``."""
    found: Record = json.loads((kit.RESULTS / f"{name}.json").read_text())
    return found


def a1() -> Record:
    """Score the transposition."""
    worst = {state: read(f"marks-a1-{state}")["worst"] for state in STATES}
    return {
        "by_state": worst,
        "number": max(worst.values()),
        "passes": max(worst.values()) <= 1e-10,
    }


def tested(
    states: tuple[str, ...], names: tuple[str, ...], quantities: tuple[str, ...], suffix: str = ""
) -> Record:
    """Score a Taylor mark: every direction passes the order, and the errors are at most 1e-6."""
    errors, orders = {}, {}
    for state in states:
        for name in names:
            record = read(f"marks-taylor-{state}-{name.replace(' ', '_')}{suffix}")
            for quantity in quantities:
                each = record["quantities"][quantity]
                key = f"{state}, {name}, {quantity}"
                errors[key] = each["error"]
                orders[key] = (
                    "first" if each["first_limb"] else "second" if each["second_limb"] else "none"
                )
    worst = max(errors, key=lambda key: errors[key])
    return {
        "combinations": len(errors),
        "number": errors[worst],
        "worst": worst,
        "limbs": {
            limb: sum(each == limb for each in orders.values())
            for limb in ("first", "second", "none")
        },
        "by_the_second_limb": [key for key, limb in orders.items() if limb == "second"],
        "fails_the_order": [key for key, limb in orders.items() if limb == "none"],
        "errors": errors,
        "passes": errors[worst] <= 1e-6 and "none" not in orders.values(),
    }


def g1() -> Record:
    """Score the gates on S1's deformed meshes, at the base and at every step of the test."""
    failed, extremes = (
        [],
        {"sicn": math.inf, "gamma": math.inf, "min_d_nm": math.inf, "routes": 0.0},
    )
    usable = {}
    for state in STATES:
        for name in (*SHAPES, "shape combination"):
            gates = read(f"marks-taylor-{state}-{name.replace(' ', '_')}")["gates"]
            for point, each in gates.items():
                if not each["passes"]:
                    failed.append(f"{state}, {name}, {point}: {each['failures']}")
                    continue
                extremes["sicn"] = min(extremes["sicn"], each["quality"]["min_sicn"])
                extremes["gamma"] = min(extremes["gamma"], each["quality"]["min_gamma"])
                extremes["min_d_nm"] = min(extremes["min_d_nm"], each["NUM-34 min d (nm)"])
                extremes["routes"] = max(extremes["routes"], each["NUM-26 relative difference"])
            steps = [point[1:] for point in gates if point != "base"]
            usable[f"{state}, {name}"] = sum(
                gates[f"+{step}"]["passes"] and gates[f"-{step}"]["passes"] for step in set(steps)
            )
    return {
        "failed": failed,
        "extremes": extremes,
        "fewest_usable_steps": min(usable.values()),
        "number": len(failed),
        "passes": not failed,
    }


def n1() -> Record:
    """Score the gradient of I along s1 with the distance chain left out."""
    found = {
        state: read(f"marks-taylor-{state}-s1")["quantities"]["I"]["error_without_the_chain"]
        for state in ("0.1M+100mV", "1M+100mV")
    }
    return {"by_state": found, "number": min(found.values()), "passes": min(found.values()) >= 1e-3}


def e1() -> Record:
    """Score the carried deposit's charge under each shape."""
    record = read("marks-e1")
    worst = max(
        max(record[name]["carried"]["total"], record[name]["carried"]["each_element_of_its_own"])
        for name in SHAPES
    )
    return {"number": worst, "passes": worst <= 1e-10}


def m1() -> Record:
    """Score the adjoint gradient against the slope of nine fresh meshes, by a quadratic fit."""
    found: Record = {}
    testable = True
    for name in ("s1", "s5"):
        records = [read(f"marks-m1-{name if offset else 's1'}-{offset:g}") for offset in OFFSETS]
        testable &= all(record["gates"]["passes"] for record in records)
        x = np.array(OFFSETS)
        design = np.stack([np.ones_like(x), x, x**2], axis=1)
        for quantity in ("I", "Q"):
            y = np.array([record["values"][quantity] for record in records])
            scale = abs(y[len(y) // 2])
            coefficients, _, _, _ = np.linalg.lstsq(design, y / scale, rcond=None)
            misfit = y / scale - design @ coefficients
            variance = float(misfit @ misfit) / (len(x) - 3)
            error = math.sqrt(variance * np.linalg.inv(design.T @ design)[1, 1])
            slope = float(coefficients[1])
            taylor = read(f"marks-taylor-0.1M+100mV-{name}")["quantities"][quantity]
            gradient = taylor["gradient"] / scale
            found[f"{quantity} along {name}"] = {
                "slope": slope * scale,
                "gradient": taylor["gradient"],
                "apart": abs(gradient - slope) / abs(slope),
                "standard_error": error / abs(slope),
            }
    testable &= all(each["standard_error"] <= 5e-3 for each in found.values())
    worst = max(each["apart"] for each in found.values())
    return {
        "fits": found,
        "number": worst,
        "testable": bool(testable),
        "passes": bool(testable) and worst <= 0.02,
    }


def k1() -> Record:
    """Score the cost of one gradient against one solve."""
    found = {size: read(f"marks-k1-{size}")["ratio"] for size in ("working", "finer")}
    return {"by_mesh": found, "number": max(found.values()), "passes": max(found.values()) <= 1.0}


def verdict(marks: Record, *, mollified: bool | None) -> Record:
    """Return the first class of the brief's list that applies, with its qualifiers."""
    holds = {name: bool(mark["passes"]) for name, mark in marks.items()}
    if holds["S1"] and not holds["N1"]:
        number, words = 1, "inconclusive"
    elif not (holds["A1"] and holds["C1"]):
        number, words = 2, "no adjoint"
    elif not (holds["S1"] and holds["G1"]):
        number, words = 3, "charge only"
    elif not holds["M1"]:
        number, words = 4, "shape, on a deformed mesh only"
    else:
        number, words = 5, "feasible"
    qualifiers = []
    if number in (3, 4, 5) and mollified is False:
        qualifiers.append("no mollified chain")
    if number in (4, 5) and not (holds["E1"] and holds["E2"]):
        qualifiers.append("deposit not carried")
    if number >= 2 and not holds["K1"]:
        qualifiers.append("over cost")
    return {
        "class": number,
        "words": words,
        "qualifiers": qualifiers,
        "D2_read": mollified is not None,
    }


def main() -> None:
    """Score every mark and write the table."""
    states = tuple(STATES)
    marks = {
        "A1": a1(),
        "C1": tested(states, (*CHARGES, "charge combination"), QUANTITIES),
        "S1": tested(states, (*SHAPES, "shape combination"), QUANTITIES),
        "G1": g1(),
        "N1": n1(),
        "E1": e1(),
        "E2": tested(
            ("0.1M+100mV",), ("s1", "s3", "s4", "shape combination"), ("I", "Q"), "-deposit"
        ),
        "M1": m1(),
        "K1": k1(),
    }
    diagnostic = kit.RESULTS / "diagnostics-d2.json"
    found = read("diagnostics-d2") if diagnostic.exists() else None
    record = {
        "marks": marks,
        "verdict": verdict(marks, mollified=None if found is None else found["passes"]),
        "verdict_by_D2's_first_measure": verdict(
            marks, mollified=None if found is None else found["passes_by_the_first_measure"]
        ),
    }
    kit.write("marks", record)
    for name, mark in marks.items():
        kit.say(f"{name}: {mark['number']:.3g} {'passes' if mark['passes'] else 'FAILS'}")
    kit.say(f"verdict: {record['verdict']}")


if __name__ == "__main__":
    main()
