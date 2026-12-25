"""Spike 1's marks, each measured once, after the checks are committed.

    uv run python marks.py a1 <state>
    uv run python marks.py taylor <state> <direction> [deposit|mollified]
    uv run python marks.py e1
    uv run python marks.py m1 <s1|s5> <offset in nm>
    uv run python marks.py k1 <working|finer>

``score.py`` reads the records and gives each mark's number and the verdict.
"""

from __future__ import annotations

import itertools
import math
import statistics
import sys
import time
from collections.abc import Sequence

import directions
import kit
import ngsolve as ngs
import numpy as np
import shape
from adjoint import Adjoint, ResidualDerivatives
from kit import CHARGES, QUANTITIES, SHAPES, Ngs, Problem, State, falls, orders_of, say

from nanopnp.core.errors import NanopnpError
from nanopnp.io.vocabulary import VELOCITY
from nanopnp.numerics.gates import check_all
from nanopnp.post.qoi import extract
from nanopnp.solve.continuation import electrode_potential
from nanopnp.solve.state import check_wall_distance

STEPS = tuple(2e-3 * 2.0**-k for k in range(7))
PERTURBATION = 1e-3
SEED = 20261222
SOLVE_STEP_NM = 0.02


# --- what every mark reads ---


def gates_at(problem: Problem, bias_V: float) -> dict[str, object]:
    """Run G1's gates at the present state on the mesh as it is deformed now."""
    record: dict[str, object] = {}
    failures = []
    try:
        record["quality"] = problem.quality().summary()
    except NanopnpError as error:
        failures.append(f"quality: {error}")
    try:
        distance = check_wall_distance(problem.resolved, problem.mesh, problem.distance)
        record["NUM-34 min d (nm)"] = None if distance is None else distance.minimum_nm
    except NanopnpError as error:
        failures.append(f"NUM-34: {error}")
    try:
        check_all(problem.gates[0])
        record["positivity and packing"] = "passes"
    except NanopnpError as error:
        failures.append(f"positivity: {error}")
    try:
        found = extract(
            problem.solution(), problem.measures, problem.eof_indicator, bias_V=bias_V
        ).agreement
        record["NUM-26 relative difference"] = None if found is None else found.relative_difference
    except NanopnpError as error:
        failures.append(f"NUM-26: {error}")
    return {**record, "failures": failures, "passes": not failures}


def floors(problem: Problem, base: State) -> dict[str, float]:
    """Return each quantity's change when the base is solved again from a perturbed state."""
    problem.set_charge()
    problem.set_shape()
    start = ngs.GridFunction(problem.space)
    start.vec.data = base.vector
    random = np.random.default_rng(SEED)
    for part in start.components:
        noise = random.standard_normal(len(part.vec))
        noise *= PERTURBATION * float(ngs.Norm(part.vec)) / np.linalg.norm(noise)
        values = np.asarray(part.vec.FV().NumPy())
        values += noise
    held = ngs.Projector(problem.space.FreeDofs(), False)
    start.vec.data += held * (base.vector - start.vec)
    problem.solve_from(start.vec)
    again = problem.values()
    return {name: abs(again[name] - base.values[name]) for name in QUANTITIES}


# --- A1: the transposition ---


def a1(state: str) -> dict[str, object]:
    """Compare the adjoint with the tangent along q1 and s1, for the three quantities."""
    problem = kit.problem(state)
    shape.extend(problem)
    base = problem.base(state)
    adjoint = Adjoint(problem, base)
    derivatives = ResidualDerivatives(problem, base)
    free = ngs.Projector(problem.space.FreeDofs(), True)
    along_s1 = derivatives.shape(problem.fields["s1"])
    along_s1.data += derivatives.distance(adjoint.chain.tangent(problem.fields["s1"]))
    changes = {"q1": derivatives.charge("q1"), "s1": along_s1}
    record: dict[str, object] = {}
    for direction, change in changes.items():
        right = change.CreateVector()
        right.data = -1.0 * change
        free.Project(right)
        tangent = change.CreateVector()
        tangent.data = adjoint.inverse * right
        left = change.CreateVector()
        left.data = right - adjoint.matrix * tangent
        free.Project(left)
        tangent.data += adjoint.inverse * left
        for quantity in QUANTITIES:
            by_adjoint = float(ngs.InnerProduct(adjoint.multiplier(quantity).vec, change))
            by_tangent = float(ngs.InnerProduct(adjoint.state_sensitivity(quantity), tangent))
            explicit = _explicit(problem, quantity, direction, change)
            gradient = adjoint.gradient(quantity).values[direction]
            whole = explicit + by_tangent
            record[f"{quantity} along {direction}"] = {
                "adjoint": by_adjoint,
                "tangent": by_tangent,
                "relative_difference": abs(by_adjoint - by_tangent) / abs(by_tangent),
                "gradient_by_the_transposed_route": gradient,
                "derivative_by_the_tangent": whole,
                "relative_difference_of_the_whole": abs(gradient - whole) / abs(whole),
            }
    say(f"A1, {state}: " + ", ".join(f"{k} {_worst(v):.1e}" for k, v in record.items()))
    return {"pairs": record, "worst": max(_worst(value) for value in record.values())}


def _worst(pair: object) -> float:
    assert isinstance(pair, dict)
    return max(pair["relative_difference"], pair["relative_difference_of_the_whole"])


def _explicit(problem: Problem, quantity: str, direction: str, change: Ngs) -> float:
    # The quantity's own partial derivative along the direction, the state held.
    if quantity in problem.flux_weights:
        return float(ngs.InnerProduct(problem.flux_weights[quantity], change))
    if direction != "s1":
        return 0.0
    velocity = problem.split(problem.state.components)[VELOCITY]
    form = ngs.LinearForm(problem.vertex_space)
    form += problem.eof_integrand(velocity).DiffShape(problem.vertex_space.TestFunction())
    form.Assemble()
    return float(ngs.InnerProduct(form.vec, problem.fields["s1"].vec))


# --- C1, S1, G1, N1, E2: the Taylor test ---


def taylor(state: str, name: str, variant: str = "symbolic") -> dict[str, object]:
    """Run the Taylor test of the three quantities' adjoint gradients along one direction."""
    options: dict[str, object] = {
        "symbolic": {},
        "deposit": {"ring": "deposit"},
        "mollified": {"smoothing_nm": 0.1},
    }[variant]
    problem = kit.problem(state, **options)
    shape.extend(problem)
    base = problem.base(state)
    adjoint = Adjoint(problem, base)
    gradients = {quantity: adjoint.gradient(quantity) for quantity in QUANTITIES}
    kind = "shape" if name in SHAPES or name == "shape combination" else "charge"
    direction = directions.read(kind)[name]
    record = taylor_test(problem, base, direction, gated=kind == "shape")
    record["quantities"] = {
        quantity: judge(record, quantity, base, gradients[quantity].along(direction))
        | {
            "gradient_without_the_chain": gradients[quantity].along(direction, chain=False),
            "through_the_chain": gradients[quantity].along(direction)
            - gradients[quantity].along(direction, chain=False),
        }
        for quantity in QUANTITIES
    }
    for quantity in QUANTITIES:
        each = record["quantities"][quantity]
        each["error_without_the_chain"] = (
            abs(each["gradient_without_the_chain"] - each["central_difference"]) / each["size"]
        )
    summary = ", ".join(
        f"{quantity} {each['error']:.1e} {'order' if each['first_limb'] else ''}"
        f"{' small' if each['second_limb'] else ''}"
        for quantity, each in record["quantities"].items()
    )
    say(f"{variant}, {state}, {name}: {summary}")
    return {"state": state, "direction": direction, "variant": variant, **record}


def taylor_test(
    problem: Problem, base: State, direction: dict[str, float], *, gated: bool
) -> dict[str, object]:
    """Solve afresh at each step along a direction and back; return the quantities' values."""
    floor = floors(problem, base)
    gates = {"base": gates_at(problem, base.bias_V)} if gated else {}
    values: dict[str, list[dict[str, float]]] = {"+": [], "-": []}
    updates = []
    for step in STEPS:
        for sign, side in ((1.0, "+"), (-1.0, "-")):
            problem.set_point(direction, sign * step)
            updates.append(problem.solve_from(base.vector)[-1])
            values[side].append(problem.values())
            if gated:
                gates[f"{side}{step:.6g}"] = gates_at(problem, base.bias_V)
    problem.set_charge()
    problem.set_shape()
    return {
        "steps": STEPS,
        "base": base.values,
        "floors": floor,
        "values": values,
        "largest_last_update": max(updates),
        "gates": gates,
    }


def judge(record: dict[str, object], quantity: str, base: State, slope: float) -> dict[str, object]:
    """Return one quantity's remainders, orders, central difference, error and limbs."""
    here = base.values[quantity]
    forward = [value[quantity] for value in record["values"]["+"]]
    back = [value[quantity] for value in record["values"]["-"]]
    remainders = [
        abs(value - here - step * slope) for value, step in zip(forward, STEPS, strict=True)
    ]
    centrals = [
        (ahead - behind) / (2.0 * step)
        for ahead, behind, step in zip(forward, back, STEPS, strict=True)
    ]
    changes = [abs(b - a) for a, b in itertools.pairwise(centrals)]
    chosen = 1 + int(np.argmin(changes))
    central = centrals[chosen]
    size = max(abs(central), 1e-4 * abs(here))
    floor = record["floors"][quantity]
    orders = orders_of(remainders, 100.0 * floor)
    return {
        "gradient": slope,
        "central_difference": central,
        "central_difference_step": STEPS[chosen],
        "central_differences": centrals,
        "size": size,
        "error": abs(slope - central) / size,
        "remainders": remainders,
        "orders": orders,
        "all_orders": orders_of(remainders),
        "first_limb": falls(orders),
        "second_limb": all(
            value <= step * 1e-6 * size for value, step in zip(remainders, STEPS, strict=True)
        ),
        "floor": floor,
    }


# --- E1: the deposit is carried ---


def e1() -> dict[str, object]:
    """Compare each element's charge before and after each shape at 0.1 nm, under three rules."""
    problem = kit.problem("0.1M+100mV", ring="deposit")
    shape.extend(problem)
    density = problem.deposited.volume_density_C_m3()
    rules = {
        "carried": density * problem.carry_factor(),
        "1/det F alone": density * problem.carry_factor(radius=False),
        "held": density,
    }

    def charges(rule: str) -> np.ndarray:
        measured = ngs.Integrate(
            rules[rule] * ngs.x, problem.mesh, order=kit.DEPOSIT_RULE, element_wise=True
        )
        return 2.0 * math.pi * 1e-27 * np.asarray(measured)

    problem.set_shape()
    before = {rule: charges(rule) for rule in rules}
    held = np.abs(before["carried"]) > 1e-12 * np.abs(before["carried"]).sum()
    record: dict[str, object] = {
        "total_C": before["carried"].sum(),
        "elements_with_charge": int(np.count_nonzero(before["carried"])),
        "elements_above_1e-12_of_the_whole": int(np.count_nonzero(held)),
    }
    for position, name in enumerate(SHAPES):
        amplitudes = [0.0] * len(SHAPES)
        amplitudes[position] = 0.1
        problem.set_shape(amplitudes)
        found = {}
        for rule in rules:
            change = charges(rule) - before[rule]
            whole = abs(before[rule].sum())
            found[rule] = {
                "total": abs(change.sum()) / whole,
                "each_element_of_its_own": float(np.max(np.abs(change / before[rule])[held])),
                "each_element_of_the_total": float(np.max(np.abs(change)) / whole),
            }
        record[name] = found
        say(f"E1, {name}: {found}")
    problem.set_shape()
    return record


# --- M1: the fresh meshes ---


def m1(name: str, offset: str) -> dict[str, object]:
    """Solve one pore meshed afresh from its own case, from zero bias to +100 mV at 0.1 M."""
    amount = float(offset)
    size = {
        "radius_nm": kit.RADIUS_NM + (amount if name == "s1" else 0.0),
        "thickness_nm": kit.THICKNESS_NM + (2.0 * amount if name == "s5" else 0.0),
    }
    pore = kit.build(**size)
    problem = Problem(pore)
    base = problem.reach("0.1M+100mV", 0.1)
    record = {
        "parameter": name,
        "offset_nm": amount,
        **size,
        "elements": pore.data.element_count,
        "content_hash": pore.data.content_hash,
        "labels": kit.labels(pore.mesh, **size),
        "values": base.values,
        "newton": base.record,
        "gates": gates_at(problem, base.bias_V),
    }
    say(f"M1, {name} {amount:+.2f}: {base.values} {record['gates']['passes']}")
    return record


# --- K1: the cost ---


def k1(size: str) -> dict[str, object]:
    """Time one gradient of I and one solve from the base to s1 = 0.02 nm, five of each in turn."""
    problem = kit.problem("0.1M+100mV", sizes=kit.MESHES[size])
    shape.extend(problem)
    base = problem.base("0.1M+100mV")
    potential = electrode_potential(
        problem.mesh,
        ground=problem.resolved.ground,
        bias_V=base.bias_V,
        ratio=None,
        thermal_V=problem.model.scales.potential_V,
    )
    gradients, solves, parts, iterations = [], [], [], []
    for _ in range(5):
        start = time.perf_counter()
        found = Adjoint(problem, base).gradient("I")
        gradients.append(time.perf_counter() - start)
        parts.append(found.seconds)

        problem.state.vec.data = base.vector
        neighbour = problem.solution()
        start = time.perf_counter()
        problem.set_shape([SOLVE_STEP_NM, 0.0, 0.0, 0.0, 0.0])
        solved = problem.model.solve(
            problem.mesh,
            problem.measures,
            potential_values=potential,
            initial=neighbour,
            settings=problem.resolved.newton,
            solver=problem.resolved.linear_solver,
            **problem.keywords(),
        )
        solves.append(time.perf_counter() - start)
        iterations.append(solved.newton.iterations)
        problem.set_shape()
    record = {
        "mesh": size,
        "elements": problem.data.element_count,
        "unknowns": problem.space.ndof,
        "gradient_s": gradients,
        "solve_s": solves,
        "solve_iterations": iterations,
        "median_gradient_s": statistics.median(gradients),
        "median_solve_s": statistics.median(solves),
        "ratio": statistics.median(gradients) / statistics.median(solves),
        "parts_s": {
            part: statistics.median(each.get(part, 0.0) for each in parts) for part in parts[0]
        },
        "gradient": found.values,
    }
    say(f"K1, {size}: {record}")
    return record


def main(words: Sequence[str]) -> None:
    """Measure one mark's record and write it."""
    name, *rest = words
    label = "-".join([name, *rest]).replace(" ", "_")
    with kit.core_hours(f"mark {label}"):
        record = {"a1": a1, "taylor": taylor, "e1": e1, "m1": m1, "k1": k1}[name](*rest)
    kit.write(f"marks-{label}", record)


if __name__ == "__main__":
    assert set(CHARGES).isdisjoint(SHAPES)
    main(sys.argv[1:])
