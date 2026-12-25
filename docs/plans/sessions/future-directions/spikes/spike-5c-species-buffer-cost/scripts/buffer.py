"""Part II: the buffer's two equations, the regulated wall, and four reacting species.

``checks`` runs the brief's three checks and this session's own. ``rest`` is Q1, ``path`` Q2,
``dilute`` Q3, ``regulated`` Q4, ``limit`` Q6 with the reported comparison at the published rate,
``split`` and ``time`` Q5, and ``length`` the reported scan of the membrane's thickness. ``score``
writes the marks and the expectations.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field, fields, replace
from pathlib import Path
from typing import Any

from lab import (
    ACETATE,
    MIXTURES,
    RESERVOIRS,
    RESULTS,
    SALT_M,
    TRIS,
    Bench,
    Mixture,
    Solved,
    Tally,
    Timed,
    Tracer,
    axis_profile,
    begin,
    buffer_model,
    combined_fluxes,
    field_differences,
    functions_of,
    k1_bench,
    log,
    lumen_mean,
    main_quantities,
    mixture_model,
    reacting_model,
    record_header,
    relative,
    row_reactions,
    solve,
    time_steps,
    timing_rows,
    trace_current_A,
    trace_fluxes,
    wall_mean,
    write_csv,
    write_json,
    write_repeats,
)
from nanopnp_spike5c import (
    ACIDITY,
    LN10,
    TOTAL,
    BufferModel,
    NonNegativeGate,
    ReactingModel,
    RegulatedWall,
    TraceModel,
    conserved_fluxes,
)

from nanopnp.core.errors import NanopnpError
from nanopnp.core.typing import Expression, Option
from nanopnp.io.vocabulary import POTENTIAL, concentration_field_name
from nanopnp.numerics.gates import FieldSampler, Gate
from nanopnp.physics.coupled_model import CoupledModel

SIGMA_0_C_M2, PK_S = -0.05, 4.5
"""Bf-R's wall (the brief)."""

BUFFERS = (TRIS, ACETATE)

FACTORS = (1.0, 1.0e1, 1.0e2, 1.0e3, 1.0e4, 1.0e5, 1.0e6)
"""``s``'s ladder: ten times a step, one decade past the brief's least, fixed before any solve."""

LEAST_FACTOR = 1.0e5

AXIS_HALF_NM = 6.0
"""Half the span of the axis the pH is compared on, 3 nm past K1's membrane on each side."""

WALL_INSET_NM = 1.0e-3
"""How far inside the fluid a profile along the wall is read."""

PH_STEPS = (7.0, 6.0, 5.0, 4.5, 4.0, 3.5)
TOTALS_M = (0.010, 0.001, 0.0001, 0.0)

LENGTHS_NM = (6.0, 13.0, 30.0)
LENGTH_BIASES_V = (0.025, 0.05, 0.10, 0.15)

REPEATS: Mapping[str, int] = {"working": 25, "level4": 61}


def regulated_wall(pK_s: float = PK_S) -> RegulatedWall:
    """Return Bf-R's wall."""
    return RegulatedWall(SIGMA_0_C_M2, pK_s)


def walk(
    bench: Bench, model: CoupledModel, biases: Sequence[float], **options: Option
) -> list[Solved]:
    """Solve one model's path, each step from the last."""
    done: list[Solved] = []
    for bias_V in biases:
        done.append(solve(bench, model, bias_V, start=done[-1] if done else None, **options))
        log.info(
            "%s %+.3f V: %d iterations, %.1f s",
            type(model).__name__,
            bias_V,
            done[-1].iterations,
            done[-1].seconds,
        )
    return done


def acidity(solved: Solved) -> Any:  # noqa: ANN401
    """Return a trace model's local pH at its converged state."""
    assert isinstance(solved.model, TraceModel)
    return solved.model.pH(functions_of(solved.solution))


def conserved(bench: Bench, solved: Solved) -> dict[str, dict[str, float]]:
    """Return each conserved flux as its rows' reactions at *cis* and *trans*, in mol/s."""
    model = solved.model
    rows = row_reactions(bench, solved)
    found = {name: rows[concentration_field_name(name)] for name in model.species}
    if isinstance(model, BufferModel):
        return found | {"total buffer": rows[TOTAL], "proton excess": rows[ACIDITY]}
    assert isinstance(model, ReactingModel)
    for name, weights in conserved_fluxes(model.given()[0]).items():
        found[name] = {
            side: math.fsum(
                weight * rows[concentration_field_name(each)][side]
                for each, weight in weights.items()
            )
            for side in ("cis", "trans")
        }
    return found


def describe(bench: Bench, solved: Solved) -> dict[str, Any]:
    """Return a trace model's record: the solve, the currents, the fluxes and the lumen's pH."""
    model = solved.model
    assert isinstance(model, TraceModel)
    record = solved.record()
    fluxes = trace_fluxes(bench, solved)
    if solved.bias_V != 0.0:
        main = main_quantities(bench, solved)
        trace_A = trace_current_A(model, fluxes)
        record |= {
            "main": main,
            "trace_current_A": trace_A,
            "whole_current_A": main["current_A"] + trace_A,
        }
        record["trace_flux_mol_s"] = fluxes
        record["conserved_by_indicator_mol_s"] = combined_fluxes(model, fluxes)
        excess = record["conserved_by_indicator_mol_s"]["proton excess"]
        record["free_proton_share"] = fluxes[model.given()[0].hydrogen.name] / excess
    record["conserved_mol_s"] = conserved(bench, solved)
    record["lumen_mean_pH"] = lumen_mean(bench, acidity(solved))
    return record


# -- the checks --------------------------------------------------------------------------------


def checks(work: Path) -> None:
    """Run the brief's three checks and two of this session's own."""
    import ngsolve as ngs
    import numpy as np

    bench = k1_bench("working", work)
    lines = ["Part II's checks: K1, the working mesh"]
    found: dict[str, Any] = {}
    passed = True

    def note(title: str, gaps: Mapping[str, float], bound: float) -> None:
        nonlocal passed
        good = max(gaps.values()) <= bound
        passed &= good
        found[title] = {"gaps": dict(gaps), "bound": bound, "passed": good}
        shown = ", ".join(f"{name} {value:.1e}" for name, value in gaps.items())
        lines.append(f"  {'pass' if good else 'FAIL'}  {title}: {shown} (bound {bound:g})")

    names = ("current_A", "transport_number", "eof_m3_s")
    v1, reservoir = mixture_model(bench, MIXTURES["A2"])
    plain = main_quantities(bench, walk(bench, v1, (0.0, 0.05), reservoir=reservoir)[-1])
    empty = walk(bench, buffer_model(bench, ACETATE, total_M=0.0, pH=7.0), (0.0, 0.05))[-1]
    got = main_quantities(bench, empty)
    note(
        "1. Bf without buffer at pH 7 is v1, the main ions at +50 mV",
        {name: relative(got[name], plain[name]) for name in names},
        5.0e-6,
    )

    sampler = FieldSampler.shared(bench.mesh, materials=v1.fluid)
    for name in BUFFERS:
        model = buffer_model(bench, name)
        started = {TOTAL: 1.2, ACIDITY: RESERVOIRS[name].pH + 0.5}
        rest = solve(bench, model, 0.0, charged=False, initial=started)
        functions = functions_of(rest.solution)
        note(
            f"2. Bf at rest beside an uncharged wall is uniform, {name}",
            {
                "pH": float(
                    np.abs(sampler.evaluate(functions[ACIDITY]) - RESERVOIRS[name].pH).max()
                ),
                "T": float(np.abs(sampler.evaluate(functions[TOTAL]) - 1.0).max()),
            },
            1.0e-8,
        )

    def pair(solved: Solved) -> dict[str, float]:
        return {
            "current": main_quantities(bench, solved)["current_A"]
            + trace_current_A(solved.model, trace_fluxes(bench, solved)),  # type: ignore[arg-type]
            "lumen's mean pH": lumen_mean(bench, acidity(solved)),
        }

    fixed = pair(walk(bench, buffer_model(bench, ACETATE), (0.0, 0.05))[-1])
    always = pair(
        walk(bench, buffer_model(bench, ACETATE, regulated=regulated_wall(-10.0)), (0.0, 0.05))[-1]
    )
    note(
        "3a. Bf-R with pK_s -10 is Bf at sigma_0, +50 mV",
        {name: relative(always[name], fixed[name]) for name in fixed},
        1.0e-8,
    )
    moving = walk(bench, buffer_model(bench, ACETATE, regulated=regulated_wall()), (0.0, 0.05))[-1]
    charge = regulated_wall().density_C_m2(acidity(moving))
    still = buffer_model(bench, ACETATE)
    frozen = walk(
        bench, still, (0.0, 0.05), surface_charge=charge / still.scales.surface_charge_C_m2
    )[-1]
    one, other = pair(frozen), pair(moving)
    note(
        "3b. Bf with Bf-R's converged charge frozen on the wall is Bf-R, +50 mV",
        {name: relative(one[name], other[name]) for name in other},
        1.0e-8,
    )

    lines.append("This session's own, on a composition no mark uses")
    changed = {"total_M": 0.020, "pH": 5.0}
    # v1's rows do not scale a species, and from a cold start its positivity gate aborts on an
    # anion as dilute as OH-. This check asks for the rows alone, so the two constants are set to
    # hold all four species at 50 mM.
    even_M = 0.050
    uncoupled = reacting_model(bench, ACETATE, 0.0, total_M=2.0 * even_M, pH=-math.log10(even_M))
    level = replace(uncoupled.given()[0], K_a_M=even_M, K_w_M2=even_M**2)
    uncoupled = replace(uncoupled, buffer=level)
    rows = walk(bench, uncoupled, (0.0, 0.025))[-1]
    held = uncoupled.held_M()
    main = uncoupled.given()[1].main_M(uncoupled.given()[0])
    # The same four species through v1's own rows, as Part I solves a tracer.
    buffer = uncoupled.given()[0]
    beside = Mixture(
        tuple(Tracer(e.name, e.valence, e.diffusivity_0) for e in buffer.species), {**main, **held}
    )
    library, values = mixture_model(bench, beside)
    again = walk(bench, library, (0.0, 0.025), reservoir=values)[-1]
    own = main_quantities(bench, rows)
    through = main_quantities(bench, again)
    own_A = trace_fluxes(bench, rows)
    gaps = {
        "main ions' current": relative(
            own["current_A"], through["current_Na+_A"] + through["current_Cl-_A"]
        ),
        "flow": relative(own["eof_m3_s"], through["eof_m3_s"]),
    }
    for each in buffer.species:
        if each.valence:
            theirs = through[f"current_{each.name}_A"] / (each.valence * 96485.33212)
            gaps[f"flux of {each.name}"] = relative(own_A[each.name], theirs)
    note("4. F4 at s = 0 is Part I's four tracers in v1's rows, +25 mV", gaps, 1.0e-6)

    # Bf's gradients by the chain rule against central differences of its values.
    solved = walk(bench, buffer_model(bench, ACETATE, **changed), (0.0, 0.025))[-1]
    model = solved.model
    assert isinstance(model, BufferModel)
    trace, gradients = model.trace_state(functions_of(solved.solution))
    generator = np.random.default_rng(7)
    h, worst = 1.0e-5, dict.fromkeys(trace, 0.0)
    elements = list(bench.mesh.Materials(model.fluid).Elements())
    scale = {name: 0.0 for name in trace}
    for at in generator.permutation(len(elements))[:200]:
        corners = np.array([bench.mesh[v].point for v in elements[at].vertices])
        r, z = corners.mean(axis=0)
        for name in trace:
            exact = np.array(gradients[name](bench.mesh(r, z)))
            value = trace[name]
            numeric = np.array(
                [
                    value(bench.mesh(r + h, z)) - value(bench.mesh(r - h, z)),
                    value(bench.mesh(r, z + h)) - value(bench.mesh(r, z - h)),
                ]
            ) / (2.0 * h)
            worst[name] = max(worst[name], float(np.linalg.norm(exact - numeric)))
            scale[name] = max(scale[name], float(np.linalg.norm(exact)))
    note(
        "5. Bf's gradients are its values', by central differences over 200 elements",
        {name: worst[name] / scale[name] for name in trace},
        1.0e-6,
    )
    assert isinstance(ngs.Norm(solved.solution.state.vec), float)
    lines.append(f"All checks {'pass' if passed else 'DO NOT pass'}.")
    write_json(
        RESULTS / "checks-buffer.json",
        {**record_header("scripts/buffer.py checks"), **bench.summary(), "found": found},
    )
    (RESULTS / "checks-buffer.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    for line in lines:
        log.info(line)


# -- the marks' solves -------------------------------------------------------------------------


def rest(work: Path, grid: str, name: str) -> None:
    """Q1: Bf at zero bias against the equilibrium it has to hold, point by point."""
    import numpy as np

    bench = k1_bench(grid, work)
    model = buffer_model(bench, name)
    solved = walk(bench, model, (0.0,))[-1]
    functions = functions_of(solved.solution)
    buffer, reservoirs = model.given()
    # The samples are each fluid element's vertices, edge midpoints and centroid, moved 1e-4 of
    # the way to the centroid so that a wall's sample is the fluid's.
    sampler = FieldSampler.shared(bench.mesh, materials=model.fluid)
    potential = sampler.evaluate(functions[POTENTIAL])
    pH_error = sampler.evaluate(functions[ACIDITY]) - reservoirs.pH - potential / LN10
    fractions = buffer.equilibrium_M(1.0, reservoirs.pH)
    expected = fractions[buffer.acid.name] * np.exp(-buffer.acid.valence * potential) + fractions[
        buffer.base.name
    ] * np.exp(-buffer.base.valence * potential)
    total_error = sampler.evaluate(functions[TOTAL]) / expected - 1.0
    at_pH, at_total = int(np.abs(pH_error).argmax()), int(np.abs(total_error).argmax())
    write_json(
        RESULTS / "buffer" / f"rest-{grid}-{name}.json",
        {
            **record_header("scripts/buffer.py rest"),
            **bench.summary(),
            "buffer": name,
            **describe(bench, solved),
            "samples": len(potential),
            "worst_pH_error": float(np.abs(pH_error).max()),
            "worst_pH_at_nm": sampler.point(at_pH),
            "worst_total_error": float(np.abs(total_error).max()),
            "worst_total_at_nm": sampler.point(at_total),
            "reservoir_pH": reservoirs.pH,
        },
    )


def path(work: Path, name: str) -> None:
    """Q2: one model over 0, +-50, +-100, +-150 mV, each side outwards from rest."""
    bench = k1_bench("working", work)
    options: dict[str, Any] = {}
    if name == "A2":
        model, options["reservoir"] = mixture_model(bench, MIXTURES["A2"])
    else:
        model = buffer_model(bench, name)
    points: list[dict[str, Any]] = []
    aborts: list[str] = []
    (start,) = walk(bench, model, (0.0,), **options)
    keep = [start]
    for sign in (1.0, -1.0):
        last = start
        for bias_V in (0.05, 0.10, 0.15):
            try:
                last = solve(bench, model, sign * bias_V, start=last, **options)
            except NanopnpError as error:
                aborts.append(f"{sign * bias_V:+.2f} V: {error}")
                break
            log.info("%s %+.2f V: %d iterations", name, last.bias_V, last.iterations)
            keep.append(last)
    for each in keep:
        if name == "A2":
            points.append(each.record() | {"main": main_quantities(bench, each)})
        else:
            points.append(describe(bench, each))
    write_json(
        RESULTS / "buffer" / f"path-{name}.json",
        {
            **record_header("scripts/buffer.py path"),
            **bench.summary(),
            "model": name,
            "points": points,
            "aborts": aborts,
        },
    )


def dilute(work: Path) -> None:
    """Q3: the acetate-like buffer's total taken to zero at +50 mV."""
    bench = k1_bench("working", work)
    points = []
    last = walk(bench, buffer_model(bench, ACETATE), (0.0,))[-1]
    points.append(describe(bench, last) | {"total_M": TOTALS_M[0], "counts": False})
    for total_M in TOTALS_M:
        try:
            last = solve(bench, buffer_model(bench, ACETATE, total_M=total_M), 0.05, start=last)
        except NanopnpError as error:
            log.info("T %g M: %s", total_M, error)
            stopped = {"converged": False, "abort": str(error), "bias_V": 0.05}
            points.append(stopped | {"total_M": total_M, "counts": True})
            break
        log.info("T %g M: %d iterations", total_M, last.iterations)
        points.append(describe(bench, last) | {"total_M": total_M, "counts": True})
    write_json(
        RESULTS / "buffer" / "dilute.json",
        {**record_header("scripts/buffer.py dilute"), **bench.summary(), "points": points},
    )


@dataclass(frozen=True)
class WatchedTotal(BufferModel):
    """Bf with the gate on the total replaced by a record of its minimum, for a diagnosis alone."""

    seen: list[float] = field(default_factory=list, compare=False)

    def extra_gates(self, sampler: FieldSampler, functions: Mapping[str, Expression]) -> list[Gate]:
        """Return a gate that notes the total's minimum over the salt and never raises."""
        over_salt = self.total_scale_M / self.given()[1].salt_M * functions[TOTAL]
        seen = self.seen

        class Note(NonNegativeGate):
            def check(self) -> None:
                seen.append(float(self.sampler.minimum(self.value)[0]))

        return [Note(sampler, over_salt, 0.0)]


def diagnose(work: Path) -> None:
    """Locate Q3's abort at a total of zero. No mark reads this record."""
    import numpy as np

    bench = k1_bench("working", work)
    sampler = FieldSampler.shared(bench.mesh, materials=bench.v1.fluid)
    names = ("current_A", "transport_number", "eof_m3_s")
    record: dict[str, Any] = {**record_header("scripts/buffer.py diagnose"), **bench.summary()}

    def rungs(totals_M: Sequence[float]) -> tuple[list[dict[str, Any]], Solved]:
        last = walk(bench, buffer_model(bench, ACETATE), (0.0,))[-1]
        steps: list[dict[str, Any]] = []
        for total_M in totals_M:
            try:
                last = solve(bench, buffer_model(bench, ACETATE, total_M=total_M), 0.05, start=last)
            except NanopnpError as error:
                steps.append({"total_M": total_M, "abort": str(error)})
                break
            steps.append({"total_M": total_M, "iterations": last.iterations})
        return steps, last

    # The state without buffer, reached cold: the total starts at zero and stays there.
    cold = walk(bench, buffer_model(bench, ACETATE, total_M=0.0), (0.0, 0.05))
    record["cold at zero"] = [each.record() for each in cold]
    against = main_quantities(bench, cold[-1])
    # The step that aborted, its gate replaced by a record.
    _, last = rungs(TOTALS_M[:-1])
    plain = buffer_model(bench, ACETATE, total_M=0.0)
    watched = WatchedTotal(**{each.name: getattr(plain, each.name) for each in fields(plain)})
    free = solve(bench, watched, 0.05, start=last)
    assert free.solution.newton is not None
    got = main_quantities(bench, free)
    record["the step without its gate"] = {
        **free.record(),
        "total_minimum_over_salt": list(watched.seen),
        "damping": [each.damping for each in free.solution.newton.history],
        "updates": [each.update for each in free.solution.newton.history],
        "against_cold": {name: relative(got[name], against[name]) for name in names},
        "largest_pH_gap_from_cold": float(
            np.abs(
                sampler.evaluate(functions_of(free.solution)[ACIDITY])
                - sampler.evaluate(functions_of(cold[-1].solution)[ACIDITY])
            ).max()
        ),
    }
    # The same gate, with one or two more totals on the way to zero.
    record["more totals"] = [
        rungs((*TOTALS_M[:-1], *extra, 0.0))[0]
        for extra in ((1.0e-5,), (1.0e-6,), (1.0e-5, 1.0e-6))
    ]
    write_json(RESULTS / "buffer" / "dilute-diagnosis.json", record)
    log.info("%s", json.dumps(record["the step without its gate"], indent=1))
    log.info("%s", json.dumps(record["more totals"], indent=1))


def regulated(work: Path) -> None:
    """Q4: Bf-R at +50 mV with the reservoirs' pH stepped down, then +-100 mV at each pH."""
    bench = k1_bench("working", work)
    wall = regulated_wall()

    def told(solved: Solved, pH: float, counts: bool) -> dict[str, Any]:
        share = wall_mean(bench, wall.density_C_m2(acidity(solved))) / SIGMA_0_C_M2
        return describe(bench, solved) | {
            "reservoir_pH": pH,
            "wall_over_sigma_0": share,
            "counts": counts,
        }

    points = []
    # The first pH is reached from its own state of rest, and both of its solves are recorded.
    last = walk(bench, buffer_model(bench, ACETATE, pH=PH_STEPS[0], regulated=wall), (0.0,))[-1]
    points.append(told(last, PH_STEPS[0], True))
    for pH in PH_STEPS:
        model = buffer_model(bench, ACETATE, pH=pH, regulated=wall)
        last = solve(bench, model, 0.05, start=last)
        log.info("pH %g: %d iterations", pH, last.iterations)
        points.append(told(last, pH, True))
        for biases in ((0.10,), (0.0, -0.05, -0.10)):
            beside = last
            for bias_V in biases:
                beside = solve(bench, model, bias_V, start=beside)
            points.append(told(beside, pH, False))
    write_json(
        RESULTS / "buffer" / "regulated.json",
        {**record_header("scripts/buffer.py regulated"), **bench.summary(), "points": points},
    )


def _profiles(bench: Bench, solved: Solved) -> dict[str, list[float]]:
    value = acidity(solved)
    half = 0.5 * bench.length_nm
    found = {
        "axis": axis_profile(bench, value, half_nm=half + 3.0),
        "wall": axis_profile(
            bench, value, half_nm=half - 0.01, count=241, r_nm=2.0 - WALL_INSET_NM
        ),
    }
    if isinstance(solved.model, ReactingModel):
        ratio = solved.model.pH_from_ratio(functions_of(solved.solution))
        found["axis_from_ratio"] = axis_profile(bench, ratio, half_nm=half + 3.0)
    return found


def _gap(one: Sequence[float], other: Sequence[float]) -> float:
    return max(abs(a - b) for a, b in zip(one, other, strict=True))


def limit(work: Path, name: str, bias_V: float) -> None:
    """Q6 and the reported comparison: F4 at ``s`` = 0, 1 and upwards beside Bf at one bias."""
    bench = k1_bench("working", work)
    middle = math.copysign(0.05, bias_V)
    reduced = walk(bench, buffer_model(bench, name), (0.0, middle, bias_V))[-1]
    reference = conserved(bench, reduced)
    profiles = {"Bf": _profiles(bench, reduced)}
    points = [describe(bench, reduced) | {"model": "Bf"}]
    failed = None

    def compare(solved: Solved, factor: float, path_iterations: list[int]) -> None:
        fluxes = conserved(bench, solved)
        profile = _profiles(bench, solved)
        profiles[f"s={factor:g}"] = profile
        points.append(
            describe(bench, solved)
            | {
                "model": "F4",
                "rate_factor": factor,
                "path_iterations": path_iterations,
                "flux_over_Bf_less_1": {
                    flux: fluxes[flux]["cis"] / reference[flux]["cis"] - 1.0 for flux in reference
                },
                "axis_pH_gap": _gap(profile["axis"], profiles["Bf"]["axis"]),
                "axis_pH_gap_from_ratio": _gap(profile["axis_from_ratio"], profiles["Bf"]["axis"]),
                "wall_pH_gap": _gap(profile["wall"], profiles["Bf"]["wall"]),
            }
        )

    for factor in (0.0, FACTORS[0]):
        steps = walk(bench, reacting_model(bench, name, factor), (0.0, middle, bias_V))
        compare(steps[-1], factor, [each.iterations for each in steps])
    last = steps[-1]
    for factor in FACTORS[1:]:
        try:
            last = solve(bench, reacting_model(bench, name, factor), bias_V, start=last)
        except NanopnpError as error:
            failed = {"rate_factor": factor, "error": str(error)}
            break
        log.info("s %g: %d iterations", factor, last.iterations)
        compare(last, factor, [last.iterations])
    label = f"{name}-{'plus' if bias_V > 0 else 'minus'}{abs(bias_V) * 1000:.0f}mV"
    write_json(
        RESULTS / "buffer" / f"limit-{label}.json",
        {
            **record_header("scripts/buffer.py limit"),
            **bench.summary(),
            "buffer": name,
            "bias_V": bias_V,
            "points": points,
            "stopped": failed,
            "axis_half_nm": 0.5 * bench.length_nm + 3.0,
            "profiles": profiles,
        },
    )


def split(work: Path, grid: str) -> None:
    """Q5's iterative part: Bf and A4 over 0 and +50 mV under ``SplitGmres``."""
    bench = k1_bench(grid, work)
    four, reservoir = mixture_model(bench, MIXTURES["A4"])
    record: dict[str, Any] = {
        **record_header("scripts/buffer.py split"),
        **bench.summary(),
    }
    model = buffer_model(bench, TRIS)
    direct = walk(bench, model, (0.0, 0.05))
    iterative = walk(bench, model, (0.0, 0.05), iterative=True)
    against = walk(bench, four, (0.0, 0.05), iterative=True, reservoir=reservoir)
    record["Bf direct"] = [each.record() for each in direct]
    record["Bf split"] = [each.record() for each in iterative]
    record["A4 split"] = [each.record() for each in against]
    record["differences"] = [
        field_differences(one, other) for one, other in zip(iterative, direct, strict=True)
    ]
    write_json(RESULTS / "buffer" / f"split-{grid}.json", record)


def timing(work: Path, grid: str) -> None:
    """Q5's times: a Newton step of Bf beside A4 and a second A4, F4's direct step reported."""
    bench = k1_bench(grid, work)
    four, reservoir = mixture_model(bench, MIXTURES["A4"])
    states = {
        "A4": walk(bench, four, (0.0, 0.05), reservoir=reservoir)[-1],
        "Bf": walk(bench, buffer_model(bench, TRIS), (0.0, 0.05))[-1],
        "A4-copy": walk(bench, four, (0.0, 0.05), reservoir=reservoir)[-1],
        "F4": walk(bench, reacting_model(bench, TRIS, 1.0), (0.0, 0.05))[-1],
    }
    rows = []
    for iterative in (False, True):
        # F4 is reported under the direct solver alone: the brief asks nothing of its split.
        entries = [
            Timed(name, each, iterative)
            for name, each in states.items()
            if not (iterative and name == "F4")
        ]
        solver = "split" if iterative else "umfpack"
        time_steps(bench, entries, repeats=REPEATS[grid], next_V=0.10)
        write_repeats(RESULTS / f"buffer-repeats-{grid}-{solver}.csv", entries)
        for row in timing_rows(entries, {name: "A4" for name in states if name != "A4"}):
            rows.append({"mesh": grid, "elements": int(bench.mesh.ne), "solver": solver, **row})
    write_csv(RESULTS / f"buffer-times-{grid}.csv", rows)
    write_json(
        RESULTS / f"buffer-times-{grid}.json",
        {**record_header("scripts/buffer.py time"), **bench.summary(), "state_V": 0.05},
    )


def length(work: Path, length_nm: float) -> None:
    """Report F4 at the published rate beside Bf over biases, at one membrane thickness."""
    bench = k1_bench("working", work, length_nm=length_nm)
    biases = (0.0, *LENGTH_BIASES_V)
    reduced = walk(bench, buffer_model(bench, ACETATE), biases)
    reacting = walk(bench, reacting_model(bench, ACETATE, 1.0), biases)
    rows = []
    for one, other in zip(reacting, reduced, strict=True):
        if one.bias_V == 0.0:
            continue
        f4, bf = _profiles(bench, one), _profiles(bench, other)
        fluxes, against = conserved(bench, one), conserved(bench, other)
        rows.append(
            {
                "length_nm": length_nm,
                "elements": int(bench.mesh.ne),
                "bias_V": one.bias_V,
                "axis_pH_gap": _gap(f4["axis"], bf["axis"]),
                "axis_pH_gap_from_ratio": _gap(f4["axis_from_ratio"], bf["axis"]),
                "wall_pH_gap": _gap(f4["wall"], bf["wall"]),
                **{
                    f"{name}_less_1": fluxes[name]["cis"] / against[name]["cis"] - 1.0
                    for name in ("total buffer", "proton excess")
                },
                "iterations_F4": one.iterations,
                "iterations_Bf": other.iterations,
            }
        )
    write_csv(RESULTS / "buffer" / f"length-{length_nm:g}nm.csv", rows)
    write_json(
        RESULTS / "buffer" / f"length-{length_nm:g}nm.json",
        {**record_header("scripts/buffer.py length"), **bench.summary(), "rows": rows},
    )


# -- the score ---------------------------------------------------------------------------------


def _read(name: str) -> Any:  # noqa: ANN401
    return json.loads((RESULTS / "buffer" / f"{name}.json").read_text(encoding="utf-8"))


def score() -> None:  # noqa: C901
    """Write Q1 to Q6 and the three expectations from the records."""
    rows: list[dict[str, Any]] = []
    expected: list[dict[str, Any]] = []

    def mark(name: str, where: str, value: float, bound: float, *, least: bool = False) -> None:
        holds = value >= bound if least else value <= bound
        kind = "at least" if least else "at most"
        rows.append(
            {
                "mark": name,
                "where": where,
                "value": value,
                "kind": kind,
                "bound": bound,
                "holds": holds,
            }
        )

    def expect(what: str, value: float, low: float, high: float) -> None:
        expected.append(
            {
                "expectation": what,
                "value": value,
                "from": low,
                "to": high,
                "held": low <= value <= high,
            }
        )

    for grid in ("working", "level3"):
        for name in BUFFERS:
            found = _read(f"rest-{grid}-{name}")
            mark("Q1", f"{grid}, {name}: worst pH error", found["worst_pH_error"], 2.0e-3)
            mark("Q1", f"{grid}, {name}: worst T error", found["worst_total_error"], 5.0e-3)
            expect(
                f"{grid}, {name}, 0 mV: the reservoir's pH less the lumen's mean",
                found["reservoir_pH"] - found["lumen_mean_pH"],
                0.4,
                0.9,
            )
    plain = _read("path-A2")
    against = sum(point["iterations"] for point in plain["points"])
    for name in BUFFERS:
        found = _read(f"path-{name}")
        unsolved = 7 - sum(point["converged"] for point in found["points"])
        mark("Q2", f"{name}: points not converged, of 7", unsolved, 0)
        total = sum(point["iterations"] for point in found["points"])
        mark("Q2", f"{name}: Newton iterations over A2's {against}", total / against, 1.5)
        more = len(found["aborts"]) - len(plain["aborts"])
        mark("Q2", f"{name}: aborts beyond A2's", more, 0)
        for point in found["points"]:
            if point["bias_V"] == 0.0:
                continue
            for flux, sides in point["conserved_mol_s"].items():
                larger = max(abs(sides["cis"]), abs(sides["trans"]))
                gap = abs(sides["cis"] + sides["trans"]) / larger
                mark("Q2", f"{name}, {point['bias_V']:+.2f} V: balance of {flux}", gap, 1.0e-8)
    for point in _read("dilute")["points"]:
        if point["counts"]:
            where = f"T {point['total_M'] * 1000:g} mM"
            mark("Q3", f"{where}: not converged", int(not point["converged"]), 0)
            if point["converged"]:
                mark("Q3", f"{where}: Newton iterations", point["iterations"], 12)
    for point in _read("regulated")["points"]:
        where = f"pH {point['reservoir_pH']:g}, {point['bias_V'] * 1000:+.0f} mV"
        if point["counts"]:
            mark("Q4", f"{where}: not converged", int(not point["converged"]), 0)
            mark("Q4", f"{where}: Newton iterations", point["iterations"], 12)
        if point["reservoir_pH"] == 4.5 and point["bias_V"] == 0.05:
            expect(
                "Bf-R, pH 4.5, +50 mV: the wall over sigma_0", point["wall_over_sigma_0"], 0.25, 0.4
            )
    for label in ("plus100mV", "minus100mV"):
        found = _read(f"limit-{ACETATE}-{label}")
        by_factor = {p["rate_factor"]: p for p in found["points"] if p["model"] == "F4"}
        highest = max(by_factor)
        mark("Q6", f"{label}: the highest s reached", highest, LEAST_FACTOR, least=True)
        for flux in ("total buffer", "proton excess", "Na+", "Cl-"):
            gap = abs(by_factor[highest]["flux_over_Bf_less_1"][flux])
            mark("Q6", f"{label}, s {highest:g}: {flux} against Bf's", gap, 2.0e-3)
        gap = by_factor[highest]["axis_pH_gap"]
        mark("Q6", f"{label}, s {highest:g}: pH along the axis against Bf's", gap, 2.0e-3)
        apart = max(
            abs(by_factor[0.0]["flux_over_Bf_less_1"][flux])
            for flux in ("total buffer", "proton excess")
        )
        mark("Q6", f"{label}, s 0: the flux furthest from Bf's", apart, 0.05, least=True)
        for flux in ("total buffer", "proton excess"):
            gap = abs(by_factor[1.0]["flux_over_Bf_less_1"][flux])
            expect(f"{label}, s 1: {flux} against Bf's", gap, 0.10, math.inf)
        expect(
            f"{label}, s 1: pH along the axis against Bf's",
            by_factor[1.0]["axis_pH_gap"],
            0.1,
            math.inf,
        )
    for grid in ("working", "level4"):
        with (RESULTS / f"buffer-times-{grid}.csv").open(encoding="utf-8") as stream:
            times = {(row["solver"], row["entry"]): row for row in csv.DictReader(stream)}
        null = abs(float(times["umfpack", "A4-copy"]["over_A4_median"]) - 1.0)
        mark("null", f"{grid}: a second A4 over A4, less 1", null, 0.05)
        mark(
            "Q5",
            f"{grid}: step over A4's, direct",
            float(times["umfpack", "Bf"]["over_A4_median"]),
            1.3,
        )
        found = _read(f"split-{grid}")
        unsolved = sum(not point["converged"] for point in found["Bf split"])
        mark("Q5", f"{grid}: split solves not converged", unsolved, 0)

        def mean(points: Sequence[Mapping[str, Any]]) -> float:
            counts = [count for point in points for count in point["gmres"]]
            return sum(counts) / len(counts)

        mark(
            "Q5",
            f"{grid}: mean GMRES iterations over A4's",
            mean(found["Bf split"]) / mean(found["A4 split"]),
            1.2,
        )
        for at, gaps in enumerate(found["differences"]):
            for field_name, value in gaps.items():
                mark(
                    "Q5",
                    f"{grid}, {(0, 50)[at]} mV: {field_name}, split against direct",
                    value,
                    1.0e-8,
                )
    write_csv(RESULTS / "marks-buffer.csv", rows)
    write_csv(RESULTS / "expectations.csv", expected)
    for name in ("Q1", "Q2", "Q3", "Q4", "Q6", "null", "Q5"):
        held = [row["holds"] for row in rows if row["mark"] == name]
        log.info("%s: %d of %d comparisons hold", name, sum(held), len(held))
    for row in expected:
        log.info("%s", row)


def main() -> None:
    """Run one job."""
    parser = argparse.ArgumentParser(description=__doc__)
    jobs = ["checks", "rest", "path", "dilute", "regulated", "limit", "split", "time", "length"]
    parser.add_argument("job", choices=[*jobs, "diagnose", "score"])
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--mesh", choices=["working", "level3", "level4"], default="working")
    parser.add_argument("--model", choices=["A2", *BUFFERS], default=ACETATE)
    parser.add_argument("--bias", type=float, default=0.10)
    parser.add_argument("--length", type=float, default=6.0)
    given = parser.parse_args()
    begin(f"buffer {given.job}")
    if given.job == "score":
        score()
        return
    label = f"{given.mesh}-{given.model}-{given.bias:+g}V-{given.length:g}nm"
    with Tally(f"buffer-{given.job}-{label}"):
        if given.job == "checks":
            checks(given.work)
        elif given.job == "rest":
            rest(given.work, given.mesh, given.model)
        elif given.job == "path":
            path(given.work, given.model)
        elif given.job == "dilute":
            dilute(given.work)
        elif given.job == "diagnose":
            diagnose(given.work)
        elif given.job == "regulated":
            regulated(given.work)
        elif given.job == "limit":
            limit(given.work, given.model, given.bias)
        elif given.job == "split":
            split(given.work, given.mesh)
        elif given.job == "time":
            timing(given.work, given.mesh)
        else:
            length(given.work, given.length)


assert SALT_M == 0.15

if __name__ == "__main__":
    main()
