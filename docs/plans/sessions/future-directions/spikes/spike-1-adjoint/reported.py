"""Spike 1's reported measures, outside the verdict.

uv run python reported.py gradients <state> <working|finer>
uv run python reported.py indicator <state>
uv run python reported.py clamps <state>
uv run python reported.py wall <state>
uv run python reported.py gates <finer|coarse>
uv run python reported.py reach <working|coarse> <s1|s3|s4> <+|->
uv run python reported.py fresh <working|coarse> <radius> [<radius> ...]
uv run python reported.py extension
uv run python reported.py memory <gradient|solve> <working|finer>
"""

from __future__ import annotations

import math
import resource
import sys
import time
from collections.abc import Sequence

import checks
import directions
import kit
import marks
import ngsolve as ngs
import numpy as np
import shape
from adjoint import Adjoint
from chain import SET_RULE, DistanceChain
from kit import QUANTITIES, SHAPES, Ngs, Problem, say

from nanopnp.core.errors import NanopnpError
from nanopnp.io.vocabulary import POTENTIAL, VELOCITY, concentration_field_name
from nanopnp.materials.electrolyte import CONCENTRATION_FLOOR_M
from nanopnp.mesh.quality import QUALITY_FLOOR, element_quality
from nanopnp.post.indicator import axial_indicator
from nanopnp.post.stage import membrane_band

LARGEST_STEP = marks.STEPS[0]
RIM_NM = 0.5
SECOND_DECAY_NM = 1.0
REACH_NM = tuple(round(0.05 * k, 2) for k in range(1, 21))


def gradients(state: str, size: str) -> dict[str, object]:
    """Return every gradient and the share of each that passes through the distance chain."""
    problem = kit.problem(state, kit.MESHES[size])
    shape.extend(problem)
    base = problem.base(state)
    adjoint = Adjoint(problem, base)
    record: dict[str, object] = {"values": base.values}
    for quantity in QUANTITIES:
        found = adjoint.gradient(quantity)
        record[quantity] = {
            "gradient": found.values,
            "through_the_distance": found.through_distance,
            "share_through_the_distance": {
                name: found.through_distance[name] / found.values[name] for name in SHAPES
            },
        }
    say(f"gradients, {state}, {size}: {record['I']}")
    return record


def indicator(state: str) -> dict[str, object]:
    """Return what Q's gradient gains when its indicator is set again on the deformed mesh.

    The held indicator's degrees of freedom do not move. Set again on the base's own band, or on
    a band that follows the membrane, they do, and Q moves with them at a fixed state.
    """
    problem = kit.problem(state)
    shape.extend(problem)
    base = problem.base(state)
    problem.state.vec.data = base.vector
    gradient = Adjoint(problem, base).gradient("Q")
    held = problem.eof_indicator
    band = membrane_band(problem.data)
    velocity = problem.split(problem.state.components)[VELOCITY]

    def flow(limits: tuple[float, float] | None) -> float:
        if limits is not None:
            problem.eof_indicator = axial_indicator(
                problem.mesh, lower_nm=limits[0], upper_nm=limits[1], order=kit.ORDER
            )
        value = float(ngs.Integrate(problem.eof_integrand(velocity), problem.mesh))
        problem.eof_indicator = held
        return value

    record: dict[str, object] = {}
    for name in SHAPES:
        found = {}
        for rule in ("the base's own band", "a band that follows the membrane"):
            sides = []
            for sign in (1.0, -1.0):
                step = sign * 1e-4
                problem.amplitudes[:] = 0.0
                problem.amplitudes[SHAPES.index(name)] = step
                problem.deform()
                grown = 0.8 * step if rule.startswith("a band") and name == "s5" else 0.0
                sides.append(flow((band[0] - grown, band[1] + grown)) - flow(None))
            found[rule] = (sides[0] - sides[1]) / 2e-4 / gradient.values[name]
        record[name] = {"gradient_held": gradient.values[name], "relative_difference": found}
    problem.set_shape()
    say(f"indicator, {state}: {record}")
    return record


# --- the clamps ---


def clamps(state: str) -> dict[str, object]:
    """Count the integration points at which each clamp is active, and those that change side."""
    problem = kit.problem(state)
    shape.extend(problem)
    base = problem.base(state)
    adjoint = Adjoint(problem, base)
    fluid = problem.fluid_region()
    rule = ngs.IntegrationRule(ngs.TRIG, kit.RULES["flux:Na+"])
    hoop = ngs.IntegrationRule(ngs.TRIG, kit.RULES["momentum.hoop"])
    points = problem.mesh.MapToAllElements(rule, fluid)
    hoop_points = problem.mesh.MapToAllElements(hoop, fluid)
    upper_M = problem.model.electrolyte.validity_M[1]
    in_fluid = np.array(
        [bool(fluid.Mask()[element.index]) for element in problem.mesh.Elements(ngs.VOL)]
    )

    def active() -> dict[str, np.ndarray]:
        found = {}
        fields = problem.split(problem.state.components)
        for species in problem.model.species:
            concentration_M = (
                np.asarray(fields[concentration_field_name(species)](points)).ravel()
                * problem.resolved.concentration_M
            )
            found[f"{species} below {CONCENTRATION_FLOOR_M:g} M"] = (
                concentration_M < CONCENTRATION_FLOOR_M
            )
            found[f"{species} above {upper_M:g} M"] = concentration_M > upper_M
        for label, where in (("order 3", points), ("the hoop's order 7", hoop_points)):
            found[f"the distance below 0, {label}"] = (
                np.asarray(problem.distance(where)).ravel() < 0.0
            )
        chain = DistanceChain(problem)
        sampled = chain.sampled[in_fluid]
        found["the distance's cap at d_max"] = (sampled < chain.floor).ravel()
        found["w above 1"] = (sampled > 1.0).ravel()
        return found

    at_base = active()
    record: dict[str, object] = {
        "points": {
            name: {"points": int(each.size), "active": int(each.sum()), "share": float(each.mean())}
            for name, each in at_base.items()
        }
    }
    gradient = {name: adjoint.gradient(name) for name in ("I", "Q")}
    changes: dict[str, object] = {}
    for kind in ("shape", "charge"):
        for name, direction in directions.read(kind).items():
            moved: dict[str, object] = {}
            for sign, side in ((1.0, "+"), (-1.0, "-")):
                problem.set_point(direction, sign * LARGEST_STEP)
                problem.solve_from(base.vector)
                moved[side] = {
                    clamp: int(np.count_nonzero(each != at_base[clamp]))
                    for clamp, each in active().items()
                }
            problem.set_charge()
            problem.set_shape()
            changes[name] = moved
            if kind == "shape":
                moved["kink"] = _kink(problem, adjoint, gradient, direction)
    record["points_that_change_side_within_the_largest_step"] = changes
    say(f"clamps, {state}: {record}")
    return record


def _kink(
    problem: Problem, adjoint: Adjoint, gradient: dict[str, Ngs], direction: dict[str, float]
) -> dict[str, object]:
    # The jump of each quantity's slope from the points of the distance's cap that change side
    # between the base and the largest step, by the chain's own local derivatives.
    here = adjoint.chain
    displacement = ngs.GridFunction(problem.vertex_space)
    for name, weight in direction.items():
        displacement.vec.data += weight * problem.fields[name].vec
    problem.set_point(direction, LARGEST_STEP)
    there = DistanceChain(problem).sampled
    problem.set_shape()
    w = here.sampled
    crossing = (w < here.floor) != (there < here.floor)
    rate = (there - w) / LARGEST_STEP
    record: dict[str, object] = {"crossing_points": int(crossing.sum())}
    for quantity, found in gradient.items():
        sensitivity = np.array(
            adjoint.distance_sensitivity(adjoint._tested(found.multiplier)).FV().NumPy()
        )
        sensitivity[here.on_wall] = 0.0
        local = (sensitivity / here.shared)[here.dofs] @ here.project
        jump = float(np.sum((local * -here.length_nm / here.floor * rate)[crossing]))
        slope = found.along(direction)
        record[quantity] = {
            "jump_of_the_slope": jump,
            "relative_to_the_gradient": abs(jump / slope),
        }
    return record


# --- the sensitivity along the wall ---


def wall(state: str) -> dict[str, object]:
    """Return I's and Q's derivative in the wall's charge and normal displacement, along z."""
    problem = kit.problem(state)
    extension = shape.extend(problem)
    base = problem.base(state)
    adjoint = Adjoint(problem, base)
    count = problem.data.vertices.shape[0]
    on_wall = np.flatnonzero(np.fromiter(extension.on_wall, dtype=bool))
    z = problem.data.vertices[on_wall, 1]
    order = np.argsort(z)
    on_wall, z = on_wall[order], z[order]
    # Each node's share of the wall: the integral of its hat function along z.
    spans = np.diff(z)
    weight = 0.5 * (np.append(spans, 0.0) + np.insert(spans, 0, 0.0))
    rim = np.abs(z) > problem.half_nm - RIM_NM
    record: dict[str, object] = {"z_nm": z, "node_share_nm": weight}
    for quantity in ("I", "Q"):
        found = adjoint.gradient(quantity)
        nodal = extension.transposed(found.vertices[:count])[on_wall]
        potential = problem.split(found.multiplier.components)[POTENTIAL]
        values = np.asarray(potential.vec.FV().NumPy())[on_wall]
        charge = -values * problem.radius_nm / problem.model.scales.surface_charge_C_m2
        record[quantity] = {
            "per_C_m2_per_nm": charge,
            "per_nm_of_normal_displacement_per_nm": nodal / weight,
            "sum_of_the_nodal_shape_derivative": float(nodal.sum()),
            "gradient_along_s1": found.values["s1"],
            "integral_of_the_charge_sensitivity": float(charge @ weight),
            "gradient_along_q1_per_C_m2": found.values["q1"] / kit.CHARGE_SCALE["q1"],
            "signed_shape_share_within_0.5_nm_of_a_rim": float(nodal[rim].sum() / nodal.sum()),
            "absolute_shape_share_within_0.5_nm_of_a_rim": float(
                np.abs(nodal[rim]).sum() / np.abs(nodal).sum()
            ),
            "shape_share_of_the_two_rim_nodes": float(nodal[[0, -1]].sum() / nodal.sum()),
            "charge_share_within_0.5_nm_of_a_rim": float(
                (charge * weight)[rim].sum() / (charge * weight).sum()
            ),
        }
        say(
            f"wall, {state}, {quantity}: "
            + ", ".join(
                f"{key} {value:.4g}"
                for key, value in record[quantity].items()
                if isinstance(value, float)
            )
        )
    record["wall_share_within_0.5_nm_of_a_rim"] = float(weight[rim].sum() / weight.sum())
    return record


# --- the gates on the other meshes, and the reach ---


def gates(size: str) -> dict[str, object]:
    """Run the checks' gates on T, T-grid and T-dep at 0.1 M and +100 mV on another mesh."""
    record: dict[str, object] = {}
    for ring in ("symbolic", "grid", "deposit"):
        problem = kit.problem("0.1M+100mV", kit.MESHES[size], ring=ring)
        base = problem.base("0.1M+100mV")
        found = marks.gates_at(problem, base.bias_V)
        try:
            conserved: object = checks._conservation(problem)
        except NanopnpError as error:
            conserved = f"fails: {error}"
        record[ring] = {
            "elements": problem.data.element_count,
            "unknowns": problem.space.ndof,
            "values": base.values,
            "gates": found,
            "QR-03": conserved,
        }
        say(f"gates, {size}, {ring}: {found} {conserved}")
    return record


def reach(size: str, name: str, sign: str) -> dict[str, object]:
    """Deform the mesh in steps of 0.05 nm up to 1 nm and record where each gate first fails."""
    problem = kit.problem("0.1M+100mV", kit.MESHES[size])
    shape.extend(problem)
    base = problem.base("0.1M+100mV")
    side = 1.0 if sign == "+" else -1.0
    rows = []
    first: dict[str, float] = {}
    state = base.vector.CreateVector()
    state.data = base.vector
    solving = True
    for amplitude in REACH_NM:
        amplitudes = [0.0] * len(SHAPES)
        amplitudes[SHAPES.index(name)] = side * amplitude
        problem.set_shape(amplitudes)
        quality = element_quality(problem.moved_data())
        row: dict[str, object] = {
            "amplitude_nm": side * amplitude,
            "min_sicn": quality.min_sicn,
            "min_gamma": quality.min_gamma,
            "inverted": len(quality.inverted),
        }
        if quality.min_sicn <= QUALITY_FLOOR:
            first.setdefault("minimum SICN", amplitude)
        if quality.min_gamma <= QUALITY_FLOOR:
            first.setdefault("minimum gamma", amplitude)
        solving = solving and not quality.inverted
        if solving:
            try:
                problem.solve_from(state)
            except (NanopnpError, RuntimeError) as error:
                first.setdefault("the solve", amplitude)
                row["solve_failed"] = str(error)
                solving = False
            else:
                state.data = problem.state.vec
                found = marks.gates_at(problem, base.bias_V)
                row |= {"values": problem.values(), "gates": found}
                for failure in found["failures"]:
                    first.setdefault(failure.split(":")[0], amplitude)
        rows.append(row)
    first.pop("quality", None)
    say(f"reach, {size}, {name}{sign}: {first}")
    return {"base": base.values, "first_failure_nm": first, "rows": rows}


def fresh(size: str, *radii: str) -> dict[str, object]:
    """Solve pores of other radii, each meshed afresh from its own case, for the reach."""
    record = {}
    for radius in radii:
        pore = kit.build(radius_nm=float(radius), sizes=kit.MESHES[size])
        problem = Problem(pore)
        base = problem.reach("0.1M+100mV", 0.1)
        record[radius] = {
            "elements": pore.data.element_count,
            "values": base.values,
            "gates": marks.gates_at(problem, base.bias_V),
        }
        say(f"fresh, {size}, {radius}: {base.values}")
    return record


# --- the extension and the cost ---


def extension() -> dict[str, object]:
    """Return I's gradient along s1 under two extensions, for a carried deposit and for T."""
    record: dict[str, object] = {}
    for ring in ("deposit", "symbolic"):
        for label, decay in (("first", None), ("second", SECOND_DECAY_NM)):
            problem = kit.problem("0.1M+100mV", ring=ring)
            shape.extend(problem, membrane_decay_nm=decay)
            base = problem.base("0.1M+100mV")
            found = Adjoint(problem, base).gradient("I")
            each: dict[str, object] = {
                "gradient_of_I_along_s1": found.values["s1"],
                "share_through_the_distance": found.through_distance["s1"] / found.values["s1"],
            }
            if label == "second":
                runs = marks.taylor_test(problem, base, {"s1": 1.0}, gated=True)
                each["test"] = marks.judge(runs, "I", base, found.values["s1"])
            record[f"{ring}, the {label} extension"] = each
        one = record[f"{ring}, the first extension"]["gradient_of_I_along_s1"]
        two = record[f"{ring}, the second extension"]["gradient_of_I_along_s1"]
        record[f"{ring}, relative difference"] = abs(two - one) / abs(one)
    say(f"extension: {record}")
    return record


def memory(what: str, size: str) -> dict[str, object]:
    """Return the process's peak memory before and after one gradient, or one solve."""
    problem = kit.problem("0.1M+100mV", kit.MESHES[size])
    shape.extend(problem)
    base = problem.base("0.1M+100mV")

    def peak_MB() -> float:
        return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0

    before = peak_MB()
    start = time.perf_counter()
    if what == "gradient":
        for _ in range(2):
            Adjoint(problem, base).gradient("I")
    else:
        problem.set_shape([marks.SOLVE_STEP_NM, 0.0, 0.0, 0.0, 0.0])
        problem.solve_from(base.vector)
    record = {
        "peak_before_MB": before,
        "peak_after_MB": peak_MB(),
        "seconds": time.perf_counter() - start,
        "rule_of_the_projection": SET_RULE,
        "finite": math.isfinite(before),
    }
    say(f"memory, {what}, {size}: {record}")
    return record


def main(words: Sequence[str]) -> None:
    """Take one reported measure and write its record."""
    name, *rest = words
    label = "-".join([name, *([*rest[:1], rest[1], rest[-1]] if name == "fresh" else rest)])
    chosen = {
        "gradients": gradients,
        "indicator": indicator,
        "clamps": clamps,
        "wall": wall,
        "gates": gates,
        "reach": reach,
        "fresh": fresh,
        "extension": extension,
        "memory": memory,
    }[name]
    with kit.core_hours(f"reported {label}"):
        record = chosen(*rest)
    kit.write(f"reported-{label}", record)


if __name__ == "__main__":
    main(sys.argv[1:])
