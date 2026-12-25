"""Spike 1's checks, which pass and are committed before any mark is measured.

uv run python checks.py residual|quantities|chain|seam
uv run python checks.py jacobian|partials|gates <state>
"""

from __future__ import annotations

import math
import subprocess
import sys
import types
from collections.abc import Mapping, Sequence
from dataclasses import replace

import kit
import ngsolve as ngs
import numpy as np
import shape
from adjoint import ResidualDerivatives
from chain import DistanceChain
from kit import SHAPES, STATES, Ngs, Problem, orders_of, say

from nanopnp.charge.fields import (
    check_conservation,
    check_deposit_conservation,
    conservation,
    deposit_conservation,
)
from nanopnp.charge.kernel import SourceAtoms
from nanopnp.core.constants import ELEMENTARY_CHARGE
from nanopnp.geometry import pore as pore_module
from nanopnp.mesh.quality import MeshQualityError, check_quality
from nanopnp.numerics.gates import check_all
from nanopnp.physics import kernel
from nanopnp.physics.coupled import coupled_slots
from nanopnp.post.qoi import extract, indicator_eof, reaction_flux_currents, total_current
from nanopnp.solve.state import check_wall_distance

UNPATCHED = "7fc6a30"
"""The commit of the approved brief, whose ``name_edges`` is the program's own."""

SEED = 20261222
STEPS = [2e-3 * 2.0**-k for k in range(7)]
FAULTY = {
    "radius_nm": (1.95, 2.02, 2.1),
    "thickness_nm": (5.8, 5.96, 6.04, 6.2),
}


def norm(vector: Ngs) -> float:
    """Return a vector's Euclidean norm."""
    return float(ngs.Norm(vector))


def full_residual(problem: Problem) -> Ngs:
    """Return the whole residual vector at the present state, the constrained rows included."""
    found = problem.state.vec.CreateVector()
    problem.residual.Apply(problem.state.vec, found)
    return found


def remainders(problem: Problem, base: Ngs, change: Ngs, move: Ngs) -> list[float]:
    """Return the residual vector's Taylor remainder at each step along one parameter."""
    found = []
    for step in STEPS:
        move(step)
        there = full_residual(problem)
        there.data -= base
        there.data -= step * change
        found.append(norm(there))
    move(0.0)
    return found


def judged(values: Sequence[float], floor: float) -> dict[str, object]:
    """Return the remainders, their orders above round-off, and whether each order is 1.9."""
    orders = orders_of(values, floor)
    counted = [order for order in orders if order is not None]
    return {
        "remainders": list(values),
        "orders": orders,
        "round_off_floor": floor,
        "least_order": min(counted, default=math.nan),
        "passes": len(counted) >= 3 and min(counted) >= 1.9,
    }


# --- the residual ----------------------------------------------------------------------------


def residual() -> dict[str, object]:
    """Find each term's rule by matching production's assembly, then compare the whole."""
    record: dict[str, object] = {}
    for ring in ("symbolic", "grid", "deposit"):
        problem = kit.problem("0.1M+100mV", ring=ring)
        problem.base("0.1M+100mV")
        noise = np.random.default_rng(SEED).standard_normal(problem.space.ndof)
        rough = np.asarray(problem.state.vec.FV().NumPy())
        rough *= 1.0 + 1e-2 * noise
        words = problem.keywords()
        trial = problem.split(problem.space.TrialFunction())
        tests = problem.split(problem.space.TestFunction())
        context = problem.model.context(
            problem.mesh, problem.measures, trial=trial, tests=tests, **words
        )
        slots = coupled_slots(
            problem.model.species, problem.names, words["fixed_charge"].rule_order, {}
        )
        production = dict(kernel.integrals(context.terms, slots, context))
        whole = full_residual(problem)

        def applied(integral: Ngs, problem: Problem = problem) -> Ngs:
            form = ngs.BilinearForm(problem.space)
            form += integral
            found = problem.state.vec.CreateVector()
            form.Apply(problem.state.vec, found)
            return found

        ours = {
            order: {
                piece.name: piece.integral
                for piece in problem.pieces(trial, tests, rules=dict.fromkeys(production, order))
            }
            for order in range(1, 13)
        }
        terms = {}
        for name, integral in production.items():
            theirs = applied(integral)
            misses = {}
            for order, integrals in ours.items():
                mine = applied(integrals[name])
                mine.data -= theirs
                miss = norm(mine) / norm(theirs)
                misses[order] = miss if math.isfinite(miss) else None
            matched = [order for order, miss in misses.items() if miss is not None and miss < 1e-12]
            terms[name] = {
                "orders_that_match_to_1e-12": matched,
                "orders_that_match_bit_for_bit": [
                    order for order, miss in misses.items() if miss == 0.0
                ],
                "used": problem.rules[name],
                "miss_at_used": misses[problem.rules[name]],
                "miss_one_above": misses[problem.rules[name] + 1],
                "passes": misses[problem.rules[name]] == 0.0,
            }
        everything = ngs.BilinearForm(problem.space)
        everything += kit.summed(problem.pieces(trial, tests))
        found = {}
        for where in ("base", "perturbed", "deformed"):
            if where == "base":
                problem.base("0.1M+100mV")
            elif where == "deformed":
                shape.extend(problem)
                problem.set_shape([0.05, 0.0, 0.0, 0.0, 0.0])
            else:
                rough = np.asarray(problem.state.vec.FV().NumPy())
                rough *= 1.0 + 1e-2 * noise
            whole = full_residual(problem)
            ruled = whole.CreateVector()
            everything.Apply(problem.state.vec, ruled)
            ruled.data -= whole
            found[where] = {"norm": norm(whole), "difference": norm(ruled) / norm(whole)}
        problem.set_shape()
        passes = all(term["passes"] for term in terms.values()) and all(
            each["difference"] <= 1e-12 for each in found.values()
        )
        record[ring] = {"terms": terms, "whole": found, "passes": passes}
        say(f"residual, {ring}: {found} {'passes' if passes else 'FAILS'}")
    return record


# --- the Jacobian ----------------------------------------------------------------------------


def jacobian(state: str) -> dict[str, object]:
    """Compare the matrix Newton assembles with the residual's differences."""
    problem = kit.problem(state)
    base = problem.base(state)
    problem.residual.AssembleLinearization(problem.state.vec)
    here = full_residual(problem)
    free = ngs.Projector(problem.space.FreeDofs(), True)
    random = np.random.default_rng(SEED)
    record: dict[str, object] = {}
    for trial in range(3):
        direction = ngs.GridFunction(problem.space)
        for part, whole in zip(direction.components, problem.state.components, strict=True):
            values = random.standard_normal(len(part.vec))
            part.vec.FV().NumPy()[:] = values * norm(whole.vec) / np.linalg.norm(values)
        free.Project(direction.vec)
        change = here.CreateVector()
        change.data = problem.residual.mat * direction.vec
        found = []
        blocks = {name: [] for name in problem.names}
        for k in range(7):
            step = 1e-2 * 2.0**-k
            problem.state.vec.data = base.vector + step * direction.vec
            there = ngs.GridFunction(problem.space)
            there.vec.data = full_residual(problem) - here
            there.vec.data -= step * change
            found.append(norm(there.vec))
            for name, part in zip(problem.names, there.components, strict=True):
                blocks[name].append(norm(part.vec))
        problem.state.vec.data = base.vector
        floor = 1e-13 * norm(here)
        record[f"direction {trial + 1}"] = {
            **judged(found, floor),
            "blocks": {name: orders_of(each, floor) for name, each in blocks.items()},
        }
    least = [each["least_order"] for each in record.values()]
    record["passes"] = all(each["passes"] for each in record.values())
    say(f"jacobian, {state}: the least order in each direction {least}")
    return record


# --- the quantities and the gates --------------------------------------------------------------


def quantities() -> dict[str, object]:
    """Return the ring's charge as the symbolic expression, and the quality gate's refusal."""
    problem = kit.problem("0.1M+100mV")
    density = problem.symbolic_ring_C_m3()
    charge_e = (
        2.0
        * math.pi
        * 1e-27
        * problem.measures.integrate(density, problem.mesh, rule_order=8)
        / ELEMENTARY_CHARGE
    )
    relative = abs(charge_e + 4.0) / 4.0
    shape.extend(problem)
    turned = replace(problem.data, vertices=shape.invert_one(problem))
    try:
        check_quality(turned, where="a mesh with one element turned over")
        refusal = None
    except MeshQualityError as error:
        refusal = str(error)
    # The undeformed coordinates pass whatever the deformation: the gate has to move them.
    problem.amplitudes[0] = -1.9
    problem.deform()
    try:
        problem.quality()
        moved = None
    except MeshQualityError as error:
        moved = str(error)
    blind = kit.check_quality(problem.data).min_sicn
    record = {
        "ring_charge_e": charge_e,
        "relative_error": relative,
        "inverted_element_refused": refusal,
        "deformation_past_the_floor_refused": moved,
        "undeformed_coordinates_at_the_same_deformation_min_sicn": blind,
        "passes": relative <= 1e-3
        and refusal is not None
        and "inverted" in refusal
        and moved is not None,
    }
    say(f"quantities: {record}")
    return record


def gates(state: str) -> dict[str, object]:
    """Compare the script's quantities with production's, and run the gates a solve skips."""
    record: dict[str, object] = {}
    for ring in ("symbolic", "grid", "deposit"):
        problem = kit.problem(state, ring=ring)
        base = problem.base(state)
        solution = problem.solution()
        currents = reaction_flux_currents(solution, "cis", measures=problem.measures)
        theirs = {
            "I": total_current(currents),
            "I_Na": currents["Na+"],
            "Q": indicator_eof(solution, problem.measures, problem.eof_indicator),
        }
        misses = {
            name: abs(base.values[name] - value) / abs(value) for name, value in theirs.items()
        }
        distance = check_wall_distance(problem.resolved, problem.mesh, problem.distance)
        assert distance is not None
        routes = extract(
            solution, problem.measures, problem.eof_indicator, bias_V=base.bias_V
        ).agreement
        assert routes is not None
        check_all(problem.gates[0])
        record[ring] = {
            "values": base.values,
            "production": theirs,
            "relative_difference": misses,
            "NUM-34": distance.summary(),
            "NUM-26": routes.summary(),
            "positivity_and_packing": "passes",
            "quality": problem.quality().summary(),
            "QR-03": _conservation(problem),
            "newton": base.record,
            "passes": max(misses.values()) <= 1e-12,
        }
        say(f"gates, {state}, {ring}: {misses} routes {routes.relative_difference:.2e}")
    record["passes"] = all(each["passes"] for each in record.values())
    return record


def _conservation(problem: Problem) -> object:
    if problem.ring == "symbolic":
        return "the symbolic ring's charge is in checks-quantities.json"
    if problem.ring == "grid":
        report = conservation(kit.ring_field(), problem.mesh, problem.measures)
        return check_conservation(report).summary()
    one = np.array([1.0])
    atom = SourceAtoms(
        r_nm=3.0 * one,
        z_nm=1.5 * one,
        width_nm=0.4 * one,
        weight_e=-4.0 * one,
        frame=np.array([0]),
        atom=np.array([0]),
        frames=1,
        shift_z_nm=0.0,
    )
    report = deposit_conservation(
        atom,
        kit.ring_field().grid,
        problem.deposited.volume_density_C_m3(),
        problem.mesh,
        problem.measures,
    )
    return check_deposit_conservation(report).summary()


# --- the chain ---------------------------------------------------------------------------------


def chain() -> dict[str, object]:
    """Compare the chain of explicit operators with ``wall_distance()``, undeformed and under s1."""
    problem = kit.problem("0.1M+100mV")
    shape.extend(problem)
    record: dict[str, object] = {}
    for amplitude in (0.0, 0.05):
        problem.set_shape([amplitude, 0.0, 0.0, 0.0, 0.0])
        theirs = np.asarray(problem.distance.vec.FV().NumPy())
        found = {}
        for rule in (4, 5):
            mine = DistanceChain(problem, set_rule=rule).distance
            found[f"rule {rule}"] = float(np.abs(mine.vec.FV().NumPy() - theirs).max())
        record[f"s1 = {amplitude} nm"] = {
            "largest_difference_nm": found["rule 4"],
            "with_the_projection_at_order_5_nm": found["rule 5"],
            "passes": found["rule 4"] <= 1e-11,
        }
    record["passes"] = all(each["passes"] for each in record.values())
    say(f"chain: {record}")
    return record


# --- the partial derivatives --------------------------------------------------------------------


def partials(state: str) -> dict[str, object]:
    """Take the residual vector's remainder along each parameter, the state held fixed."""
    problem = kit.problem(state)
    shape.extend(problem)
    base = problem.base(state)
    derivatives = ResidualDerivatives(problem, base)
    here = full_residual(problem)
    size = norm(here)
    floor = 1e-13 * size
    record: dict[str, object] = {"residual_norm": size}

    for position, name in enumerate(SHAPES):

        def move(step: float, position: int = position) -> None:
            problem.amplitudes[:] = 0.0
            problem.amplitudes[position] = step
            problem.deform()

        change = derivatives.shape(problem.fields[name])
        found = remainders(problem, here, change, move)
        record[f"{name}, the distance held"] = judged(found, floor)

    operators = DistanceChain(problem)
    held = problem.distance.vec.CreateVector()
    held.data = problem.distance.vec
    changes = {
        f"the chain's tangent along {name}": operators.tangent(problem.fields[name])
        for name in SHAPES
    }
    drawn = ngs.GridFunction(problem.distance.space)
    values = np.random.default_rng(SEED).uniform(-1.0, 1.0, len(drawn.vec))
    values[operators.on_wall] = 0.0
    drawn.vec.FV().NumPy()[:] = values
    changes["a random field"] = drawn
    for name, field in changes.items():

        def shift(step: float, field: Ngs = field) -> None:
            problem.distance.vec.data = held + step * field.vec

        found = remainders(problem, here, derivatives.distance(field), shift)
        record[f"the distance alone, {name}"] = judged(found, floor)

    for name in kit.CHARGES:

        def turn(step: float, name: str = name) -> None:
            problem.set_charge({name: step})

        found = remainders(problem, here, derivatives.charge(name), turn)
        if name in ("q1", "q2", "q3"):
            relative = [value / size for value in found]
            record[name] = {"relative_remainders": relative, "passes": max(relative) <= 1e-12}
        else:
            record[name] = judged(found, floor)
    parts = {name: each for name, each in record.items() if isinstance(each, Mapping)}
    record["passes"] = all(each["passes"] for each in parts.values())
    for name, each in parts.items():
        say(
            f"partials, {state}, {name}: "
            f"{each.get('least_order', each.get('relative_remainders'))} {each['passes']}"
        )
    return record


# --- the seam's repair --------------------------------------------------------------------------


def seam() -> dict[str, object]:
    """Show T's mesh unchanged by the repair, and the fault it repairs on M1's pores."""
    source = subprocess.run(
        ("git", "show", f"{UNPATCHED}:src/nanopnp/geometry/pore.py"),
        cwd=kit.HERE,
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    original = types.ModuleType("nanopnp_unpatched_pore")
    sys.modules[original.__name__] = original
    exec(compile(source, "pore.py", "exec"), original.__dict__)
    repaired = pore_module.CylinderPore.name_edges
    unpatched = original.CylinderPore.name_edges

    def built(function: Ngs, **options: Ngs) -> kit.Pore:
        pore_module.CylinderPore.name_edges = function
        try:
            return kit.build(check_labels=False, **options)
        finally:
            pore_module.CylinderPore.name_edges = repaired

    record: dict[str, object] = {}
    for name, sizes in kit.MESHES.items():
        before, after = built(unpatched, sizes=sizes), built(repaired, sizes=sizes)
        same = before.data.content_hash == after.data.content_hash and np.array_equal(
            before.data.vertices, after.data.vertices
        )
        record[f"T, the {name} mesh"] = {
            "elements": after.data.element_count,
            "content_hash": after.data.content_hash,
            "bit_for_bit_the_same": same,
            "passes": same,
        }
    problems = [Problem(built(function)) for function in (unpatched, repaired)]
    values = [each.reach("0.1M+100mV", 0.1).values for each in problems]
    record["T's quantities at 0.1 M and +100 mV"] = {
        "unpatched": values[0],
        "patched": values[1],
        "passes": values[0] == values[1],
    }
    base = {"radius_nm": kit.RADIUS_NM, "thickness_nm": kit.THICKNESS_NM}
    for key, sizes_nm in FAULTY.items():
        for value in sizes_nm:
            size = {**base, key: value}
            before = kit.labels(built(unpatched, **size).mesh, **size)
            after = kit.labels(built(repaired, **size).mesh, **size)
            kit.assert_labels(built(repaired, **size).mesh, **size)
            record[f"{key} = {value}"] = {"unpatched": before, "patched": after, "passes": True}
    record["passes"] = all(each["passes"] for each in record.values())
    say(f"seam: {record}")
    return record


def main(words: Sequence[str]) -> None:
    """Run one check and write its record."""
    name, *rest = words
    check = {
        "residual": residual,
        "jacobian": jacobian,
        "quantities": quantities,
        "gates": gates,
        "chain": chain,
        "partials": partials,
        "seam": seam,
    }[name]
    label = "-".join([name, *rest])
    if rest and rest[0] not in STATES:
        raise SystemExit(f"the states are {', '.join(STATES)}")
    with kit.core_hours(f"check {label}"):
        record = check(*rest)
    kit.write(f"checks-{label}", record)


if __name__ == "__main__":
    main(sys.argv[1:])
