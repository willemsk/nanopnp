"""Confirm the independent check's points from the stored records, and time the undamped solve.

    uv run python after_check.py

It reads ``results/`` and writes ``results/after-the-check.json`` alone. The residual check runs
again on the present ``kit.py``, and the timing solves. Neither enters the log of core-hours.
"""

from __future__ import annotations

import json
import statistics
import time
from dataclasses import replace
from typing import Any

import kit
import numpy as np
import shape
from adjoint import Adjoint
from checks import residual
from kit import CHARGES, QUANTITIES, SHAPES, STATES, falls, orders_of
from marks import SOLVE_STEP_NM, STEPS
from score import OFFSETS

from nanopnp.solve.continuation import electrode_potential

COMMON_FLOOR = 4e-15


def read(name: str) -> dict[str, Any]:
    """Return one record of ``results/``."""
    found: dict[str, Any] = json.loads((kit.RESULTS / f"{name}.json").read_text())
    return found


def combinations() -> list[tuple[str, str, str, dict[str, Any], float]]:
    """Return C1's and S1's 117 combinations, each with its record and the quantity's base."""
    names = (*CHARGES, "charge_combination", *SHAPES, "shape_combination")
    found = []
    for state in STATES:
        for name in names:
            record = read(f"marks-taylor-{state}-{name}")
            for quantity in QUANTITIES:
                each = record["quantities"][quantity]
                found.append((state, name, quantity, each, record["base"][quantity]))
    return found


def after_the_edit() -> dict[str, object]:
    """Compare the gradients taken after ``kit.py`` was edited with the marks' own."""
    apart = {}
    for state, name, quantity, each, _ in combinations():
        if name in (*CHARGES, *SHAPES):
            later = read(f"reported-gradients-{state}-working")[quantity]["gradient"][name]
            apart[f"{state}, {name}, {quantity}"] = abs(later - each["gradient"]) / abs(later)
    worst = max(apart, key=lambda key: apart[key])
    return {"compared": len(apart), "worst": apart[worst], "where": worst}


def _whole(record: dict[str, Any]) -> dict[str, object]:
    # Each variant's residual against production's, as a whole and term by term.
    return {
        ring: {
            "largest_difference": max(each["difference"] for each in found["whole"].values()),
            "terms_bit_for_bit": all(
                term["miss_at_used"] == 0.0 for term in found["terms"].values()
            ),
            "passes": found["passes"],
        }
        for ring, found in record.items()
    }


def size_guard() -> dict[str, object]:
    """Return the combinations that the size guard decides, and the errors over the derivative."""
    own = {}
    guarded = {}
    for state, name, quantity, each, base in combinations():
        key = f"{state}, {name}, {quantity}"
        central = abs(each["central_difference"])
        own[key] = abs(each["gradient"] - each["central_difference"]) / central
        if 1e-4 * abs(base) > central:
            guarded[key] = {"error": each["error"], "relative_to_the_derivative": own[key]}
    worst = sorted(own, key=lambda key: own[key], reverse=True)[:3]
    return {"guarded": guarded, "worst_relative_to_the_derivative": {k: own[k] for k in worst}}


def floors() -> dict[str, object]:
    """Count the floors that are zero, and judge every order again over one common floor."""
    zero = 0
    changed = []
    for state, name, quantity, each, base in combinations():
        zero += each["floor"] == 0.0
        orders = orders_of(each["remainders"], 100.0 * COMMON_FLOOR * abs(base))
        if (falls(orders) or each["second_limb"]) != (each["first_limb"] or each["second_limb"]):
            changed.append(f"{state}, {name}, {quantity}")
    paths = sorted(kit.RESULTS.glob("marks-taylor-*.json"))
    every = [value for path in paths for value in read(path.stem)["floors"].values()]
    return {
        "zero_in_C1_and_S1": zero,
        "of": len(combinations()),
        "zero_in_every_taylor_record": sum(value == 0.0 for value in every),
        "of_every": len(every),
        "outcomes_changed": changed,
    }


def fits() -> dict[str, object]:
    """Fit M1's pores again: by a cubic, and by a quadratic without the outer pair."""
    found = {}
    for name in ("s1", "s5"):
        records = [read(f"marks-m1-{name if offset else 's1'}-{offset:g}") for offset in OFFSETS]
        x = np.array(OFFSETS)
        for quantity in ("I", "Q"):
            y = np.array([record["values"][quantity] for record in records])
            gradient = read(f"marks-taylor-0.1M+100mV-{name}")["quantities"][quantity]["gradient"]
            inner = np.abs(x) < 0.15
            slopes = {
                "quadratic": np.polynomial.polynomial.polyfit(x, y / y[4], 2)[1],
                "cubic": np.polynomial.polynomial.polyfit(x, y / y[4], 3)[1],
                "quadratic, the outer pair dropped": np.polynomial.polynomial.polyfit(
                    x[inner], y[inner] / y[4], 2
                )[1],
            }
            found[f"{quantity} along {name}"] = {
                fit: abs(gradient / y[4] - slope) / abs(slope) for fit, slope in slopes.items()
            }
    return found


def undamped() -> dict[str, object]:
    """Time one gradient, K1's solve and the same solve started undamped, five of each in turn."""
    problem = kit.problem("0.1M+100mV")
    shape.extend(problem)
    base = problem.base("0.1M+100mV")
    potential = electrode_potential(
        problem.mesh,
        ground=problem.resolved.ground,
        bias_V=base.bias_V,
        ratio=None,
        thermal_V=problem.model.scales.potential_V,
    )
    own = problem.resolved.newton
    seconds: dict[str, list[float]] = {"gradient": [], "damped": [], "undamped": []}
    iterations: dict[str, int] = {}
    for _ in range(5):
        start = time.perf_counter()
        Adjoint(problem, base).gradient("I")
        seconds["gradient"].append(time.perf_counter() - start)
        for kind, settings in (("damped", own), ("undamped", replace(own, initial_damping=1.0))):
            problem.state.vec.data = base.vector
            neighbour = problem.solution()
            start = time.perf_counter()
            problem.set_shape([SOLVE_STEP_NM, 0.0, 0.0, 0.0, 0.0])
            solved = problem.model.solve(
                problem.mesh,
                problem.measures,
                potential_values=potential,
                initial=neighbour,
                settings=settings,
                solver=problem.resolved.linear_solver,
                **problem.keywords(),
            )
            seconds[kind].append(time.perf_counter() - start)
            iterations[kind] = solved.newton.iterations
            problem.set_shape()
    medians = {kind: statistics.median(each) for kind, each in seconds.items()}
    return {
        "median_s": medians,
        "iterations": iterations,
        "ratio_damped": medians["gradient"] / medians["damped"],
        "ratio_undamped": medians["gradient"] / medians["undamped"],
    }


def main() -> None:
    """Take every number and write the record."""
    assert len(STEPS) == 7
    began = time.process_time()
    record: dict[str, object] = {
        "gradients_after_the_edit_of_kit": after_the_edit(),
        "size_guard": size_guard(),
        "floors": floors(),
        "M1_other_fits": fits(),
        "rule_control_Q_along_s1_at_1M": read("controls-rule-1M+100mV")["Q along s1"]["error"],
        "residual_check": _whole(residual()),
        "K1_undamped": undamped(),
    }
    record["core_s"] = time.process_time() - began
    kit.write("after-the-check", record)
    print(json.dumps(record, indent=1, default=float))


if __name__ == "__main__":
    main()
