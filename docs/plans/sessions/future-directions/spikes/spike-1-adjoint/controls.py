"""Spike 1's diagnostics and controls, after the marks.

    uv run python controls.py d1 <working|finer|coarse>
    uv run python controls.py d2
    uv run python controls.py rule <state>
    uv run python controls.py grid <state> <direction>
    uv run python controls.py held <state> <direction>

``grid`` and ``held`` take the runs of ``marks.py``'s Taylor test, so they solve; ``d2`` and
``rule`` read its records.
"""

from __future__ import annotations

import json
import sys
from collections.abc import Sequence
from typing import Any

import directions
import kit
import marks
import ngsolve as ngs
import numpy as np
import shape
from adjoint import Adjoint
from chain import DistanceChain
from kit import SHAPES, Problem, say

D1_STEP_NM = 2e-5
OTHER_STEPS_NM = (1e-4, 3e-3, 1e-2, 0.1)
SEED = 20261222


def _norm(problem: Problem, difference: kit.Ngs, materials: str) -> float:
    region = problem.mesh.Materials(materials)
    return float(ngs.Integrate(difference**2, problem.mesh, order=5, definedon=region)) ** 0.5


def _own_sensitivities(problem: Problem) -> dict[str, np.ndarray]:
    base = problem.base("0.1M+100mV")
    adjoint = Adjoint(problem, base)
    found = {}
    for quantity in ("I", "Q"):
        whole = adjoint.gradient(quantity).multiplier
        values = adjoint.distance_sensitivity(adjoint._tested(whole))
        found[quantity] = np.array(values.FV().NumPy())
    return found


def compared(problem: Problem, steps: Sequence[float]) -> dict[str, object]:
    """Compare the chain's tangent with differences of ``wall_distance()``, and its transpose.

    The identity is measured three ways. ``identity`` is the first measure written: one random
    vector a shape, relative to the product itself, which one draw can bring near zero. The other
    two do not hang on a draw: the derivatives of I and of Q in the distance, which are what a
    gradient passes through the chain, relative to the product; and twelve draws relative to the
    two vectors' norms.
    """
    shape.extend(problem)
    problem.set_shape()
    operators = DistanceChain(problem)
    random = np.random.default_rng(SEED)
    others = np.random.default_rng(SEED + 1)
    sensitivity = problem.distance.vec.CreateVector()
    own = _own_sensitivities(problem)
    record: dict[str, object] = {}
    for position, name in enumerate(SHAPES):
        tangent = operators.tangent(problem.fields[name])
        found: dict[str, object] = {}
        for step in steps:
            sides = []
            for sign in (1.0, -1.0):
                problem.amplitudes[:] = 0.0
                problem.amplitudes[position] = sign * step
                problem.deform()
                sides.append(problem.production_distance())
            problem.amplitudes[:] = 0.0
            problem.deform()
            central = ngs.GridFunction(problem.distance.space)
            central.vec.data = 1.0 / (2.0 * step) * (sides[0].vec - sides[1].vec)
            found[f"{step:g}"] = {
                where: _norm(problem, tangent - central, materials)
                / _norm(problem, central, materials)
                for where, materials in (
                    ("fluid", problem.model.fluid),
                    ("lumen", "electrolyte"),
                )
            }
        field = problem.fields[name].vec
        change = np.array(tangent.vec.FV().NumPy())

        def products(
            values: np.ndarray, change: np.ndarray = change, field: kit.Ngs = field
        ) -> tuple[float, float]:
            sensitivity.FV().NumPy()[:] = values
            back = float(ngs.InnerProduct(operators.transposed(sensitivity), field))
            return float(values @ change), back

        ahead, back = products(random.standard_normal(len(sensitivity)))
        first = abs(ahead - back) / abs(ahead)
        of_quantities = {}
        for quantity, values in own.items():
            one, two = products(values)
            of_quantities[quantity] = abs(one - two) / abs(one)
        of_norms = []
        for _ in range(12):
            values = others.standard_normal(len(sensitivity))
            one, two = products(values)
            of_norms.append(abs(one - two) / float(np.linalg.norm(values) * np.linalg.norm(change)))
        agrees = found[f"{D1_STEP_NM:g}"]["fluid"] <= 1e-6
        record[name] = {
            "relative_L2_difference_by_step_nm": found,
            "identity": first,
            "identity_product_over_the_norms": abs(ahead)
            / float(np.sqrt(len(change)) * np.linalg.norm(change)),
            "identity_of_the_quantities": of_quantities,
            "identity_over_twelve_draws_of_the_norms": max(of_norms),
            "passes_by_the_first_measure": agrees and first <= 1e-10,
            "passes": agrees and max(*of_quantities.values(), *of_norms) <= 1e-10,
        }
    return record


def d1(size: str) -> dict[str, object]:
    """Diagnose the production chain on one mesh."""
    steps = (D1_STEP_NM, *OTHER_STEPS_NM) if size == "working" else (D1_STEP_NM,)
    record = compared(kit.problem("0.1M+100mV", sizes=kit.MESHES[size]), steps)
    by_first = all(each["passes_by_the_first_measure"] for each in record.values())
    record["passes"] = all(each["passes"] for each in record.values())
    record["passes_by_the_first_measure"] = by_first
    say(f"D1, {size}: {json.dumps(record)}")
    return record


def d2() -> dict[str, object]:
    """Diagnose the chain with the mollifying pass, and read S1's test with it in the residual."""
    problem = kit.problem("0.1M+100mV", smoothing_nm=0.1)
    record: dict[str, object] = {"chain": compared(problem, (D1_STEP_NM, *OTHER_STEPS_NM))}
    path = kit.RESULTS / "marks-taylor-0.1M+100mV-s1-mollified.json"
    each = json.loads(path.read_text())["quantities"]["I"]
    record["S1's test of I along s1"] = {
        **each,
        "passes": each["error"] <= 1e-6 and (each["first_limb"] or each["second_limb"]),
    }
    record["passes"] = bool(
        record["S1's test of I along s1"]["passes"]
        and all(part["passes"] for part in record["chain"].values())
    )
    record["passes_by_the_first_measure"] = bool(
        record["S1's test of I along s1"]["passes"]
        and all(part["passes_by_the_first_measure"] for part in record["chain"].values())
    )
    say(f"D2: {json.dumps(record)}")
    return record


def _central(name: str) -> dict[str, Any]:
    found: dict[str, Any] = json.loads((kit.RESULTS / f"{name}.json").read_text())
    return found


def rule(state: str) -> dict[str, object]:
    """Differentiate the shape at NGSolve's default rule and score it as S1 does."""
    problem = kit.problem(state)
    shape.extend(problem)
    base = problem.base(state)
    default = dict.fromkeys(kit.RULES)
    adjoint = Adjoint(problem, base, rules=default)
    record: dict[str, object] = {}
    for quantity in ("I", "Q"):
        gradient = adjoint.gradient(quantity)
        for name in SHAPES:
            right = _central(f"marks-taylor-{state}-{name}")["quantities"][quantity]
            wrong = gradient.values[name]
            record[f"{quantity} along {name}"] = {
                "gradient": wrong,
                "error": abs(wrong - right["central_difference"]) / right["size"],
            }
    record["fails_as_it_should"] = record["I along s1"]["error"] > 1e-5
    say(
        f"rule, {state}: "
        + ", ".join(
            f"{key} {each['error']:.1e}" for key, each in record.items() if isinstance(each, dict)
        )
    )
    return record


def _wrong(problem: Problem, state: str, name: str, adjoint: Adjoint) -> dict[str, object]:
    base = problem.base(state)
    direction = directions.read("shape")[name]
    runs = marks.taylor_test(problem, base, direction, gated=False)
    record: dict[str, object] = {"state": state, "direction": direction}
    for quantity in ("I", "Q"):
        record[quantity] = marks.judge(
            runs, quantity, base, adjoint.gradient(quantity).along(direction)
        )
    record["fails_as_it_should"] = record["I"]["error"] > 1e-3
    return record


def grid(state: str, name: str) -> dict[str, object]:
    """Differentiate T-grid through its ``VoxelCoefficient`` and score it against its own runs."""
    problem = kit.problem(state, ring="grid")
    shape.extend(problem)
    adjoint = Adjoint(problem, problem.base(state))
    record = _wrong(problem, state, name, adjoint)
    say(f"grid, {state}, {name}: I {record['I']['error']:.1e}, Q {record['Q']['error']:.1e}")
    return record


def held(state: str, name: str) -> dict[str, object]:
    """Take a held deposit's gradient and score it against runs that carry the deposit."""
    carrying = kit.problem(state, ring="deposit")
    shape.extend(carrying)
    base = carrying.base(state)
    holding = Problem(carrying.pore, ring="deposit", carried=False)
    shape.extend(holding)
    adjoint = Adjoint(holding, base, held_charge=True)
    gradients = {quantity: adjoint.gradient(quantity) for quantity in ("I", "Q")}
    direction = directions.read("shape")[name]
    runs = marks.taylor_test(carrying, base, direction, gated=False)
    record: dict[str, object] = {"state": state, "direction": direction}
    for quantity, gradient in gradients.items():
        record[quantity] = marks.judge(runs, quantity, base, gradient.along(direction))
    record["fails_as_it_should"] = record["I"]["error"] > 1e-3
    say(f"held, {state}, {name}: I {record['I']['error']:.1e}, Q {record['Q']['error']:.1e}")
    return record


def main(words: Sequence[str]) -> None:
    """Run one diagnostic or control and write its record."""
    name, *rest = words
    kind = "diagnostics" if name in ("d1", "d2") else "controls"
    label = "-".join([name, *rest]).replace(" ", "_")
    with kit.core_hours(f"{kind} {label}"):
        record = {"d1": d1, "d2": d2, "rule": rule, "grid": grid, "held": held}[name](*rest)
    kit.write(f"{kind}-{label}", record)


if __name__ == "__main__":
    main(sys.argv[1:])
