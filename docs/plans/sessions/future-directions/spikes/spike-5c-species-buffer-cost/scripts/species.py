"""Part I: a third and a fourth solved species, under the direct solver and under ``SplitGmres``.

``checks`` runs this session's own checks, since the brief lists none for Part I. ``path`` solves
0, +50 and +100 mV for one model, mesh and solver. ``time`` times one Newton step of every model.
``score`` reads the records and writes the marks.
"""

from __future__ import annotations

import argparse
import csv
import json
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from lab import (
    CATION,
    FURTHER_M,
    MIXTURES,
    NEUTRAL,
    RESULTS,
    SECOND_ANION,
    SECOND_CATION,
    Bench,
    Mixture,
    Solved,
    Tally,
    Timed,
    begin,
    field_differences,
    functions_of,
    k1_bench,
    log,
    main_quantities,
    mixture_model,
    record_header,
    relative,
    solve,
    time_steps,
    timing_rows,
    write_csv,
    write_json,
    write_repeats,
)

from nanopnp.io.vocabulary import POTENTIAL
from nanopnp.numerics.gates import FieldSampler

PATH_V = (0.0, 0.05, 0.10)
"""The path of the brief's Part I."""

GRIDS = ("working", "level4")
SOLVERS = ("umfpack", "split")

TIMED_AT_V, NEXT_V = 0.05, 0.10
"""The converged state a step is timed at, and the step whose first solve it is."""

REPEATS: Mapping[str, int] = {"working": 25, "level4": 13}

CHECK_TOLERANCE = 1.0e-8

TIME_BOUNDS = {"A3": 1.4, "A4": 1.8, "A3m": 1.8, "A4m": 2.6}
GMRES_BOUND = 1.15
FIELD_BOUND = 1.0e-8


def walk(
    bench: Bench, mixture: Mixture, biases: tuple[float, ...], *, iterative: bool = False
) -> list[Solved]:
    """Solve a path for one model, each step from the last."""
    model, reservoir = mixture_model(bench, mixture)
    done: list[Solved] = []
    for bias_V in biases:
        start = done[-1] if done else None
        done.append(
            solve(bench, model, bias_V, start=start, reservoir=reservoir, iterative=iterative)
        )
        log.info(
            "%s %+.3f V: %d iterations, %.1f s",
            "+".join(model.species),
            bias_V,
            done[-1].iterations,
            done[-1].seconds,
        )
    return done


def checks(work: Path) -> None:
    """Hold each kind of further species against v1's own answer, on compositions no mark uses."""
    import numpy as np

    bench = k1_bench("working", work)
    biases = (0.0, 0.05)
    names = ("current_A", "transport_number", "eof_m3_s")
    v1 = main_quantities(bench, walk(bench, MIXTURES["A2"], biases)[-1])
    halves = {"Na+": 0.075, "Cl-": 0.15, "M+": 0.075}
    cases = {
        "Na+ split into two ions of a mixture is v1": Mixture((SECOND_CATION,), halves),
        "both ions split in two is v1": Mixture(
            (SECOND_CATION, SECOND_ANION),
            {"Na+": 0.075, "Cl-": 0.075, "M+": 0.075, "X-": 0.075},
        ),
        "v1 beside a neutral tracer at 50 mM is v1": Mixture(
            (NEUTRAL,), {"Na+": 0.15, "Cl-": 0.15, "N0": 0.05}
        ),
    }
    lines = ["Part I, this session's own checks: K1, 0.15 M, the working mesh"]
    passed = True
    found: dict[str, Any] = {"v1": v1}
    for title, mixture in cases.items():
        at_bias = main_quantities(bench, walk(bench, mixture, biases)[-1])
        differences = {name: relative(at_bias[name], v1[name]) for name in names}
        good = max(differences.values()) <= CHECK_TOLERANCE
        passed &= good
        found[title] = {"quantities": at_bias, "relative": differences, "passed": good}
        shown = ", ".join(f"{name} {value:.1e}" for name, value in differences.items())
        lines.append(f"  {'pass' if good else 'FAIL'}  +50 mV, {title}: {shown}")

    # At rest a charged tracer is its reservoir's value times a Boltzmann factor, to the mesh.
    (rest,) = walk(bench, Mixture((CATION,), {"Na+": 0.15, "Cl-": 0.15 + 0.03, "T+": 0.03}), (0.0,))
    functions = functions_of(rest.solution)
    sampler = FieldSampler.shared(bench.mesh, materials=rest.model.fluid)
    ratio = np.log(sampler.evaluate(functions["c_T+"]) / 0.2) + sampler.evaluate(
        functions[POTENTIAL]
    )
    worst = float(np.abs(ratio).max())
    good = worst <= 5.0e-3
    passed &= good
    found["boltzmann"] = {"worst_log": worst, "passed": good}
    lines.append(
        f"  {'pass' if good else 'FAIL'}  0 mV, a cation tracer at 30 mM is at Boltzmann's "
        f"distribution: ln(c/c_res) + phi~ at most {worst:.1e} over the fluid (bound 5e-3)"
    )
    lines.append(f"All checks {'pass' if passed else 'DO NOT pass'}.")
    write_json(
        RESULTS / "checks-species.json",
        {**record_header("scripts/species.py checks"), **bench.summary(), "found": found},
    )
    (RESULTS / "checks-species.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    for line in lines:
        log.info(line)


def path(work: Path, grid: str, name: str) -> None:
    """Solve one model's path under both solvers and record it with the fields' differences."""
    bench = k1_bench(grid, work)
    record: dict[str, Any] = {
        **record_header("scripts/species.py path"),
        **bench.summary(),
        "model": name,
        "reservoir_M": dict(MIXTURES[name].reservoir_M),
    }
    direct = walk(bench, MIXTURES[name], PATH_V)
    record["direct"] = [each.record() | main_or_none(bench, each) for each in direct]
    split = walk(bench, MIXTURES[name], PATH_V, iterative=True)
    record["split"] = [each.record() | main_or_none(bench, each) for each in split]
    record["differences"] = [
        field_differences(one, other) for one, other in zip(split, direct, strict=True)
    ]
    write_json(RESULTS / "species" / f"{grid}-{name}.json", record)


def main_or_none(bench: Bench, solved: Solved) -> dict[str, Any]:
    """Return a solve's quantities, or nothing at rest, where the current is rounding."""
    return {} if solved.bias_V == 0.0 else main_quantities(bench, solved)


def timing(work: Path, grid: str, solvers: Sequence[str], repeats: int) -> None:
    """Time one Newton step of every model beside a second copy of v1.

    A set whose null ratio failed is void and is taken again for its solver alone. The void set is
    kept beside the new one, and the other solver's rows stand.
    """
    times = RESULTS / f"species-times-{grid}.csv"
    rows: list[dict[str, Any]] = []
    if times.exists():
        with times.open(encoding="utf-8") as stream:
            before = list(csv.DictReader(stream))
        void = [row for row in before if row["solver"] in solvers]
        rows = [dict(row) for row in before if row["solver"] not in solvers]
        if void:
            write_csv(RESULTS / f"species-times-{grid}-void.csv", void)
    bench = k1_bench(grid, work)
    order = ("A2", "A3", "A4", "A2-copy", "A3m", "A4m")
    states = {}
    for name in order:
        mixture = MIXTURES[name.removesuffix("-copy")]
        states[name] = walk(bench, mixture, tuple(v for v in PATH_V if v <= TIMED_AT_V))[-1]
    for solver in solvers:
        entries = [Timed(name, states[name], solver == "split") for name in order]
        time_steps(bench, entries, repeats=repeats, next_V=NEXT_V)
        write_repeats(RESULTS / f"species-repeats-{grid}-{solver}.csv", entries)
        references = {name: "A2" for name in order if name != "A2"}
        for row in timing_rows(entries, references):
            rows.append({"mesh": grid, "elements": int(bench.mesh.ne), "solver": solver, **row})
    write_csv(times, rows)
    write_json(
        RESULTS / f"species-times-{grid}.json",
        {**record_header("scripts/species.py time"), **bench.summary(), "state_V": TIMED_AT_V},
    )


def score() -> None:
    """Write X1, X2 and X3 from the records."""
    rows: list[dict[str, Any]] = []

    def mark(name: str, where: str, value: float, bound: float) -> None:
        rows.append(
            {"mark": name, "where": where, "value": value, "bound": bound, "holds": value <= bound}
        )

    for grid in GRIDS:
        records = {
            name: json.loads((RESULTS / "species" / f"{grid}-{name}.json").read_text("utf-8"))
            for name in MIXTURES
        }
        with (RESULTS / f"species-times-{grid}.csv").open(encoding="utf-8") as stream:
            times = {(row["solver"], row["entry"]): row for row in csv.DictReader(stream)}
        for solver in ("umfpack", "split"):
            null = abs(float(times[solver, "A2-copy"]["over_A2_median"]) - 1.0)
            mark("null", f"{grid}, {solver}: a second A2 over A2, less 1", null, 0.05)

        def mean_gmres(record: Mapping[str, Any]) -> float:
            counts = [count for point in record["split"] for count in point["gmres"]]
            return sum(counts) / len(counts)

        for name, record in records.items():
            unconverged = sum(not point["converged"] for point in record["direct"])
            mark("X1", f"{grid}, {name}: direct solves not converged", unconverged, 0)
            unconverged = sum(not point["converged"] for point in record["split"])
            mark("X2", f"{grid}, {name}: split solves not converged", unconverged, 0)
            for at, (one, other) in enumerate(zip(record["split"], record["direct"], strict=True)):
                gap = abs(one["iterations"] - other["iterations"])
                mark("X2", f"{grid}, {name}, {PATH_V[at]:+.2f} V: Newton iterations' gap", gap, 1)
                for field_name, value in record["differences"][at].items():
                    where = f"{grid}, {name}, {PATH_V[at]:+.2f} V: {field_name}"
                    mark("X3", where, value, FIELD_BOUND)
            if name == "A2":
                continue
            over = float(times["umfpack", name]["over_A2_median"])
            mark("X1", f"{grid}, {name}: step over A2's", over, TIME_BOUNDS[name])
            ratio = mean_gmres(record) / mean_gmres(records["A2"])
            mark("X2", f"{grid}, {name}: mean GMRES iterations over A2's", ratio, GMRES_BOUND)
    write_csv(RESULTS / "marks-species.csv", rows)
    for name in ("null", "X1", "X2", "X3"):
        held = [row["holds"] for row in rows if row["mark"] == name]
        log.info("%s: %d of %d comparisons hold", name, sum(held), len(held))


def main() -> None:
    """Run one job."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("job", choices=["checks", "path", "time", "score"])
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--mesh", choices=GRIDS, default="working")
    parser.add_argument("--model", choices=sorted(MIXTURES), default="A2")
    parser.add_argument("--solvers", nargs="+", choices=SOLVERS, default=list(SOLVERS))
    parser.add_argument("--repeats", type=int)
    given = parser.parse_args()
    begin(f"species {given.job}")
    if given.job == "score":
        score()
        return
    with Tally(f"species-{given.job}-{given.mesh}-{given.model}"):
        if given.job == "checks":
            checks(given.work)
        elif given.job == "path":
            path(given.work, given.mesh, given.model)
        else:
            timing(given.work, given.mesh, given.solvers, given.repeats or REPEATS[given.mesh])


assert FURTHER_M == 0.015

if __name__ == "__main__":
    main()
