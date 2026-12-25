"""Part III: what the consistent model costs to assemble once it is built clean.

``checks`` holds C+ against Spike 5a's C, on K1 and across K2's blend. ``time`` times one Newton
step of A, B and C+ on K1's two meshes, ``clya`` on the reference pore from v1's ladder solution.
``steps``, ``share``, ``uncompiled`` and ``realcompile`` are the brief's reported measures, and
``whole`` times whole runs of the program. ``score`` writes the marks.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import time
from collections.abc import Callable, Iterator, Mapping, Sequence
from contextlib import contextmanager
from dataclasses import replace
from pathlib import Path
from typing import TYPE_CHECKING, Any

from lab import (
    RESERVOIR_NM,
    RESULTS,
    Bench,
    Solved,
    Tally,
    Timed,
    begin,
    k1_bench,
    k1_case,
    log,
    main_quantities,
    record_header,
    relative,
    solve,
    spread_of,
    time_steps,
    timing_rows,
    write_csv,
    write_json,
    write_repeats,
)
from nanopnp_spike5a import PROTOTYPE, _models
from nanopnp_spike5c import CLEAN_TERMS, CleanConsistentModel

from nanopnp import Case, Session, Store
from nanopnp.io.vocabulary import VELOCITY
from nanopnp.physics import coupled_model
from nanopnp.physics.backend import NGSolveOperators
from nanopnp.physics.coupled import COUPLED_TERMS, DIELECTRIC_FORCE, coupled_slots
from nanopnp.physics.coupled_model import CoupledModel
from nanopnp.physics.kernel import integrand
from nanopnp.physics.nernst_planck import packing_fraction
from nanopnp.solve.state import case_fields, read_fields, restore_rung

if TYPE_CHECKING:
    from nanopnp.core.typing import Expression, IntegralTerm

SALT_M = 0.1
"""Part III's salt on K1 and K2 (the brief)."""

GRIDS = ("working", "level4")
REPEATS: Mapping[str, int] = {"working": 25, "level4": 61, "clya": 25, "clya-Y1": 35}
TIMED_AT_V, NEXT_V = 0.05, 0.10

TOLERANCE = 1.0e-8
Y1_BOUND, Y2_BOUND = 1.25, 3.0

DECREMENT = "Dielectric decrement"

CORE_HALF_NM = 2.5
"""The lumen's core (Spike 5a's brief): ``|z|`` at most this."""

BAND_NM, GRID_NM = 0.15, 0.01
"""K2's transition width and grid (Spike 5a's brief)."""


def model_of(v1: CoupledModel, name: str) -> CoupledModel:
    """Return A, B, C or C+ on v1's electrolyte, scales and switches."""
    if name == "A":
        return v1
    paired = replace(v1, dielectric_gradient_forces=True)
    if name == "B":
        return paired
    if name == "C":
        # Spike 5a's terms, from its own file at aa1c4f6: what Registrar.variant appends.
        return replace(paired, terms=(*COUPLED_TERMS, *_models()[PROTOTYPE]()))
    kept = {each: getattr(paired, each) for each in CoupledModel.__dataclass_fields__}
    del kept["terms"]
    return CleanConsistentModel(**kept)


def walk(bench: Bench, name: str, biases: Sequence[float]) -> list[Solved]:
    """Solve one model's path from rest."""
    model = model_of(bench.v1, name)
    done: list[Solved] = []
    for bias_V in biases:
        done.append(solve(bench, model, bias_V, start=done[-1] if done else None))
        log.info("%s %+.3f V: %d iterations, %.1f s", name, bias_V, *_brief(done[-1]))
    return done


def _brief(solved: Solved) -> tuple[int, float]:
    return solved.iterations, solved.seconds


# -- the checks --------------------------------------------------------------------------------


def rest_norm(bench: Bench, solved: Solved) -> float:
    """Return the velocity's L2 norm over the fluid, as the run's record takes it."""
    import ngsolve as ngs

    velocity = solved.solution.component(VELOCITY)
    fluid = bench.mesh.Materials(solved.model.fluid)
    squared = bench.measures.integrate(
        ngs.InnerProduct(velocity, velocity), bench.mesh, definedon=fluid
    )
    return math.sqrt(squared)


def spreads(bench: Bench, solved: Solved) -> dict[str, float]:
    """Return each ion's spread of ``mu~_i`` over the core, by Spike 5a's one expression.

    It is ``ln c~_i + z_i phi~ + mu~_i^st + mu~_i^diel`` less the reservoir's value
    (``scripts/lab.py`` of Spike 5a, ``excess_potentials`` and ``rest_measures``).
    """
    import ngsolve as ngs

    solution, model = solved.solution, solved.model
    functions = {each.name: solution.component(each.name) for each in model.fields}
    variables = model.concentration_variables(functions)
    coefficients = model.coefficients(variables, solution.wall_distance_nm)
    permittivity = coefficients.relative_permittivity()
    field = ngs.grad(solution.potential)
    squared = ngs.InnerProduct(field, field)
    fluid_share = 1.0 if solution.solid_fraction is None else 1.0 - solution.solid_fraction
    packing = coefficients.packing_coefficients
    occupied = packing_fraction(variables.values, packing)
    bulk = math.fsum(packing.values())
    lumen = bench.mesh.Materials("electrolyte")
    weight = ngs.IfPos(CORE_HALF_NM - ngs.IfPos(ngs.y, ngs.y, -ngs.y), 1.0, 0.0)

    def over_core(value: Expression) -> float:
        return bench.measures.integrate(weight * value, bench.mesh, definedon=lumen)

    volume = over_core(ngs.CF(1.0))
    found = {}
    for name in model.species:
        concentration = variables.values[name]
        steric = -coefficients.steric_volume_ratio(name) * (
            ngs.log(1.0 - occupied) - math.log(1.0 - bulk)
        )
        dielectric = (
            -squared
            * fluid_share
            * permittivity.Diff(concentration)
            / (2.0 * coefficients.screening)
        )
        valence = float(model.electrolyte.ion(name).valence)
        potential = ngs.log(concentration) + valence * solution.potential + steric + dielectric
        found[name] = math.sqrt(over_core(potential * potential) / volume)
    return found


def write_solid_fraction(folder: Path) -> Path:
    """Write K2's solid fraction and return its header's path, as Spike 5a's ``lab.py`` does."""
    import numpy as np
    import yaml

    from nanopnp.density.grid import RadialGrid, write_grid

    folder.mkdir(parents=True, exist_ok=True)
    header, data = folder / "k2-solid-fraction.field.yaml", folder / "k2-solid-fraction.npz"
    margin, half_nm, radius_nm = 10, 3.0, 2.0
    r_nm = radius_nm + GRID_NM * np.arange(
        -margin, round((RESERVOIR_NM - radius_nm) / GRID_NM) + margin + 1
    )
    reach = round(half_nm / GRID_NM) + margin
    z_nm = GRID_NM * np.arange(-reach, reach + 1)
    radial, axial = np.meshgrid(r_nm - radius_nm, half_nm - np.abs(z_nm))
    inside = np.minimum(radial, axial)
    outside = np.hypot(np.minimum(radial, 0.0), np.minimum(axial, 0.0))
    signed = np.where(inside >= 0.0, inside, -outside)
    x = np.clip(signed / BAND_NM + 0.5, 0.0, 1.0)
    write_grid(RadialGrid.from_axes(r_nm, z_nm, x * x * (3.0 - 2.0 * x)), data)
    header.write_text(
        yaml.safe_dump(
            {
                "schema": "nanopnp/field/v0.5",
                "name": "spike5c-k2-solid-fraction",
                "quantity": "solid_fraction",
                "units": "1",
                "provenance": {"source": "spike 5c, scripts/consistent.py write_solid_fraction"},
                "data": {"path": data.name, "format": "npz"},
            },
            sort_keys=False,
        ),
        encoding="utf-8",
    )
    return header


def k2_bench(mesh: str, work: Path) -> Bench:
    """Return K2's bench: K1's with the solid fraction read and gated by the program."""
    header = write_solid_fraction(work / "fields")
    edits = {"inputs.eps_r": {"path": str(header), "format": "field1"}}
    bench = k1_bench(mesh, work, salt_M=SALT_M, **edits)
    case = k1_case(mesh, salt_M=SALT_M, **edits)
    inputs = Session(Store(work / "store")).inputs(case, "solve")
    fields = case_fields(
        inputs.resolved,
        read_fields(inputs.resolved),
        inputs.upstream["charge"],
        bench.mesh,
        measures=bench.measures,
    )
    assert fields.eps_r is not None
    bench.supplied = {
        "solid_fraction": fields.eps_r.chi(),
        "solid_fraction_gradient": fields.eps_r.chi_gradient(),
    }
    return bench


RECORDED: Mapping[str, Mapping[str, float]] = {
    "C, K1, +50 mV": {
        "current_A": 7.70138e-11,
        "transport_number": 0.858762,
        "eof_m3_s": 4.40795e-19,
        "velocity_l2": 0.35327,
    },
    "C, K2, 0 mV": {
        "velocity_l2": 0.00016697,
        "spread_Na+": 0.00156402,
        "spread_Cl-": 0.00159624,
    },
}
"""C's values as the program gave them, to six digits: Spike 5a's ``results/runs.csv``."""


def checks(work: Path) -> None:
    """Hold C+ against C on K1 at rest and +50 mV, and on K2 at rest."""
    lines = [
        "Part III's checks: C+ against Spike 5a's C, relative, tolerance 1e-8",
        "K1, 0.1 M, the working mesh",
    ]
    found: dict[str, Any] = {}
    passed = True

    def compare(title: str, one: Mapping[str, float], other: Mapping[str, float]) -> None:
        nonlocal passed
        gaps = {name: relative(one[name], other[name]) for name in one}
        good = max(gaps.values()) <= TOLERANCE
        passed &= good
        found[title] = {"C+": dict(one), "C": dict(other), "relative": gaps, "passed": good}
        shown = ", ".join(f"{name} {value:.1e}" for name, value in gaps.items())
        lines.append(f"  {'pass' if good else 'FAIL'}  {title}: {shown}")

    bench = k1_bench("working", work, salt_M=SALT_M)
    read: dict[str, dict[str, Any]] = {}
    for name in ("C+", "C"):
        rest, biased = walk(bench, name, (0.0, 0.05))
        quantities = main_quantities(bench, biased)
        at_rest = main_quantities(bench, rest)
        # At rest a transport number is a ratio of two residual currents, so the program gives
        # none; the ions' currents stand for it, and the flow with them.
        read[name] = {
            "rest": {
                "velocity_l2": rest_norm(bench, rest),
                **{key: at_rest[key] for key in ("current_A", "eof_m3_s", "current_Na+_A")},
            },
            "biased": {
                "velocity_l2": rest_norm(bench, biased),
                **{key: quantities[key] for key in ("current_A", "transport_number", "eof_m3_s")},
            },
        }
    compare("+50 mV", read["C+"]["biased"], read["C"]["biased"])
    compare("0 mV", read["C+"]["rest"], read["C"]["rest"])

    lines.append("K2, 0.1 M, the third level, 0 mV: the blend's force in play")
    blend = k2_bench("level3", work)
    across: dict[str, dict[str, float]] = {}
    for name in ("C+", "C"):
        (rest,) = walk(blend, name, (0.0,))
        across[name] = {
            "velocity_l2": rest_norm(blend, rest),
            **{f"spread_{ion}": value for ion, value in spreads(blend, rest).items()},
        }
    compare("0 mV, K2", across["C+"], across["C"])
    lines.append("This session's own: C through the library against C through the program")
    for title, mine in (("C, K1, +50 mV", read["C"]["biased"]), ("C, K2, 0 mV", across["C"])):
        gaps = {name: relative(mine[name], value) for name, value in RECORDED[title].items()}
        # Half a unit of the sixth digit is at most 5e-6 of a value.
        good = max(gaps.values()) <= 5.0e-6
        passed &= good
        found[f"{title}, recorded"] = {"relative": gaps, "passed": good}
        shown = ", ".join(f"{name} {value:.1e}" for name, value in gaps.items())
        lines.append(f"  {'pass' if good else 'FAIL'}  {title}: {shown} (bound 5e-06)")
    lines.append(f"All checks {'pass' if passed else 'DO NOT pass'}.")
    write_json(
        RESULTS / "checks-consistent.json",
        {
            **record_header("scripts/consistent.py checks"),
            "K1": bench.summary(),
            "K2": blend.summary(),
            "found": found,
        },
    )
    (RESULTS / "checks-consistent.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    for line in lines:
        log.info(line)


# -- the marks' times --------------------------------------------------------------------------

ORDER = ("A", "B", "C+", "A-copy", "B-copy", "C")
"""One round's order; C is reported beside the marks."""

REFERENCES = {"B": "A", "C+": "A B", "A-copy": "A", "B-copy": "B", "C": "A B"}


def timing(work: Path, grid: str) -> None:
    """Time one Newton step of each model on K1, each at its own converged state at +50 mV."""
    bench = k1_bench(grid, work, salt_M=SALT_M)
    states = {
        name: walk(bench, name.removesuffix("-copy"), (0.0, TIMED_AT_V))[-1] for name in ORDER
    }
    entries = [Timed(name, states[name]) for name in ORDER]
    time_steps(bench, entries, repeats=REPEATS[grid], next_V=NEXT_V)
    write_repeats(RESULTS / f"consistent-repeats-{grid}.csv", entries)
    rows = timing_rows(entries, REFERENCES)
    write_csv(
        RESULTS / f"consistent-times-{grid}.csv",
        [{"mesh": grid, "elements": int(bench.mesh.ne), **row} for row in rows],
    )
    write_json(
        RESULTS / f"consistent-times-{grid}.json",
        {
            **record_header("scripts/consistent.py time"),
            **bench.summary(),
            "state_V": TIMED_AT_V,
            "iterations": {name: each.iterations for name, each in states.items()},
        },
    )


def clya_bench(work: Path) -> tuple[Bench, Solved]:
    """Return ClyA's bench and v1's ladder solution, from the run ``nanopnp run`` left in ``work``.

    The program accepted this mesh: the run holds its mesh, wall-distance and solve gates.
    """
    session = Session(Store(work / "store"))
    result = session.open(work / "run-A")
    payload = Path(result.artefacts["solve"].payload["state"])
    solution, rung = restore_rung(
        payload,
        resolved=result.resolved,
        mesh_artefact=result.artefacts.get("mesh"),
        charge_artefact=result.artefacts.get("charge"),
    )
    given = dict(rung.solve_kwargs)
    mesh = solution.space.mesh
    from nanopnp.mesh.ingest import deployed_mesh
    from nanopnp.numerics.measures import AXISYMMETRIC
    from nanopnp.post.indicator import axial_indicator
    from nanopnp.post.stage import membrane_band
    from nanopnp.solve.state import check_wall_distance

    measured = check_wall_distance(result.resolved, mesh, solution.wall_distance_nm)
    assert measured is not None
    ingested = deployed_mesh(result.resolved, result.artefacts.get("mesh"))
    lower, upper = membrane_band(ingested.data)
    bench = Bench(
        name="clya",
        resolved=result.resolved,
        mesh=mesh,
        mesh_hash=ingested.content_hash,
        distance=solution.wall_distance_nm,
        wall_distance=measured.summary(),
        measures=AXISYMMETRIC.at_order(2),
        indicator=axial_indicator(mesh, lower_nm=lower, upper_nm=upper),
        length_nm=math.nan,
        supplied={
            name: value
            for name, value in given.items()
            if name in ("fixed_charge", "solid_fraction", "solid_fraction_gradient")
            and value is not None
        },
    )
    return bench, Solved(
        solution.model,
        solution,
        result.resolved.bias_V,
        0.0,  # type: ignore[arg-type]
    )


def clya(work: Path, *, against_B: bool = False) -> None:
    """Time one Newton step on ClyA's reference mesh, B and C+ converged from v1's solution.

    ``against_B`` times B, C+ and a second B alone. The first set's second B lay outside the null
    ratio, so Y1's comparison is taken again; its second A did not, so Y2's stands.

    One entry's factor is held at a time, or five would not fit in memory. Every linear solve is
    therefore a whole factorisation, the analysis included, for every model alike.
    """
    from nanopnp.numerics.linear import create_solver

    bench, ladder = clya_bench(work)
    bias_V = ladder.bias_V
    states: dict[str, Solved] = {}
    for name in ("B", "C+") if against_B else ("A", "B", "C+"):
        model = model_of(bench.v1, name)
        states[name] = solve(bench, model, bias_V, start=ladder)
        log.info("%s from A's ladder: %d iterations, %.1f s", name, *_brief(states[name]))
        write_json(
            RESULTS / f"clya-{name.replace('+', 'plus')}.json",
            {
                **record_header("scripts/consistent.py clya"),
                **bench.summary(),
                "model": name,
                **states[name].record(),
            },
        )
    order = ("B", "C+", "B-copy") if against_B else ("A", "B", "C+", "A-copy", "B-copy")
    label = "clya-Y1" if against_B else "clya"
    entries = []
    for name in order:
        source = states[name.removesuffix("-copy")]
        if name.endswith("-copy"):
            source = solve(bench, model_of(bench.v1, name[0]), bias_V, start=source)
        entries.append(Timed(name, source))
    del states
    kept = work / f"repeats-so-far-{label}.csv"
    _time_without_held_factors(bench, entries, create_solver, kept, REPEATS[label])
    write_repeats(RESULTS / f"consistent-repeats-{label}.csv", entries)
    references = {"C+": "B", "B-copy": "B"} if against_B else REFERENCES
    rows = timing_rows(entries, {name: references[name] for name in order if name in references})
    write_csv(
        RESULTS / f"consistent-times-{label}.csv",
        [{"mesh": label, "elements": int(bench.mesh.ne), **row} for row in rows],
    )


def _time_without_held_factors(
    bench: Bench, entries: Sequence[Timed], build: Callable[[str], Any], kept: Path, repeats: int
) -> None:
    # Every round is written to `kept` as it ends, so that a restart of the machine leaves them.
    import gc
    import resource

    import ngsolve as ngs

    gc.collect()
    gc.disable()
    try:
        for turn in range(repeats + 1):
            for entry in entries:
                solution = entry.solved.solution
                form, at = solution.residual, solution.state.vec
                assert form is not None
                freedofs = solution.space.FreeDofs()
                scratch, rhs = at.CreateVector(), at.CreateVector()
                direction = at.CreateVector()
                rhs.SetRandom(seed=1)
                ngs.Projector(freedofs, True).Project(rhs)
                solver = build("umfpack")
                began = time.perf_counter()
                form.Apply(at, scratch)
                applied = time.perf_counter()
                form.AssembleLinearization(at)
                assembled = time.perf_counter()
                solver.solve(form.mat, rhs, direction, freedofs)
                ended = time.perf_counter()
                del solver
                if turn == 0:
                    continue
                entry.residual_s.append(applied - began)
                entry.jacobian_s.append(assembled - applied)
                entry.linear_s.append(ended - assembled)
            write_repeats(kept, entries)
            peak_GiB = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20
            log.info("round %d of %d, peak memory %.1f GiB", turn, repeats, peak_GiB)
    finally:
        gc.enable()


# -- the reported measures ---------------------------------------------------------------------


@contextmanager
def compiling(how: Callable[[NGSolveOperators, Expression], Expression]) -> Iterator[None]:
    """Compile every integrand of this process another way, for the reported measures alone."""
    kept = NGSolveOperators.compile
    NGSolveOperators.compile = how  # type: ignore[method-assign]
    try:
        yield
    finally:
        NGSolveOperators.compile = kept  # type: ignore[method-assign]


def _context(bench: Bench, model: CoupledModel) -> Any:  # noqa: ANN401
    space = model.space(bench.mesh)
    return model.context(
        bench.mesh,
        bench.measures,
        trial=model._split(list(space.TrialFunction())),
        tests=model._split(list(space.TestFunction())),
        wall_distance_nm=bench.distance,
        surface_charge=bench.surface_charge(model),
        **bench.supplied,
    )


def steps(work: Path) -> None:
    """Count the steps of each compiled integrand of A, B, C and C+, on both splits."""
    rows = []
    for case, bench in (
        ("K1", k1_bench("working", work, salt_M=SALT_M)),
        ("K2", k2_bench("level3", work)),
    ):
        for name in ("A", "B", "C", "C+"):
            model = model_of(bench.v1, name)
            context = _context(bench, model)
            slots = coupled_slots(model.species, [each.name for each in model.fields], None, ())
            row: dict[str, Any] = {"case": case, "model": name}
            total = printed = 0
            for slot in slots:
                closed = integrand(context.terms, slot, context)
                if closed is None:
                    continue
                text = str(context.ops.compile(closed))
                count = text.count("Step ")
                # A step is printed as one line, and as a second where it takes an input.
                printed += len(text.strip().splitlines()) - 1
                row[slot.name] = count
                total += count
            row["total"] = total
            row["printed_lines"] = printed
            rows.append(row)
    write_csv(RESULTS / "compiled-steps.csv", rows)
    for row in rows:
        log.info("%s %s: %d steps", row["case"], row["model"], row["total"])


def _assembly_times(
    bench: Bench, forms: Mapping[str, tuple[Any, Any]], repeats: int
) -> list[dict[str, Any]]:
    # The residual and the Jacobian alone, in turn, each form at the state beside it.
    taken: dict[str, dict[str, list[float]]] = {
        name: {"residual": [], "jacobian": []} for name in forms
    }
    for turn in range(repeats + 1):
        for name, (form, at) in forms.items():
            scratch = at.CreateVector()
            began = time.perf_counter()
            form.Apply(at, scratch)
            applied = time.perf_counter()
            form.AssembleLinearization(at)
            ended = time.perf_counter()
            if turn:
                taken[name]["residual"].append(applied - began)
                taken[name]["jacobian"].append(ended - applied)
    rows = []
    for name, parts in taken.items():
        row: dict[str, Any] = {"mesh": bench.name, "form": name, "repeats": repeats}
        for part, values in parts.items():
            row |= {f"{part}_{key}_s": round(v, 6) for key, v in spread_of(values).items()}
        both = [a + b for a, b in zip(parts["residual"], parts["jacobian"], strict=True)]
        row |= {f"assembly_{key}_s": round(v, 6) for key, v in spread_of(both).items()}
        rows.append(row)
    return rows


def _form(bench: Bench, model: CoupledModel) -> IntegralTerm:
    import ngsolve as ngs

    space = model.space(bench.mesh)
    form = ngs.BilinearForm(space)
    form += model.residual_form(
        space,
        bench.measures,
        wall_distance_nm=bench.distance,
        surface_charge=bench.surface_charge(model),
        **bench.supplied,
    )
    return form


def share(work: Path) -> None:
    """Time C+'s assembly without the decrement's drift, without its force, and without both."""
    bench = k1_bench("working", work, salt_M=SALT_M)
    clean = model_of(bench.v1, "C+")
    state = walk(bench, "C+", (0.0, TIMED_AT_V))[-1].solution.state.vec

    def idle(terms: Sequence[str]) -> CoupledModel:
        # The switch needs both terms listed, so each is kept by name and adds nothing.
        return replace(
            clean,
            terms=tuple(
                replace(term, drift=None, force=None) if term.name in terms else term
                for term in clean.terms
            ),
        )

    models = {
        "C+": clean,
        "C+ without the decrement's drift": idle((DECREMENT,)),
        "C+ without its force": idle((DIELECTRIC_FORCE,)),
        "C+ without either": idle((DECREMENT, DIELECTRIC_FORCE)),
        "A": bench.v1,
        "B": model_of(bench.v1, "B"),
    }
    forms = {name: (_form(bench, model), state) for name, model in models.items()}
    write_csv(RESULTS / "share-of-the-decrement.csv", _assembly_times(bench, forms, 15))


def compiled(work: Path, how: str) -> None:
    """Time the assembly with the integrands uncompiled, or compiled by a C++ compiler."""
    bench = k1_bench("working", work, salt_M=SALT_M)
    states = {name: walk(bench, name, (0.0,))[-1] for name in ("A", "B", "C+")}

    def left(self: NGSolveOperators, expression: Expression) -> Expression:
        del self
        return expression

    def truly(self: NGSolveOperators, expression: Expression) -> Expression:
        del self
        return expression.Compile(realcompile=True, wait=True)

    rows = []
    shipped = {
        name: (_form(bench, each.model), each.solution.state.vec) for name, each in states.items()
    }
    rows += [{"integrands": "as shipped", **row} for row in _assembly_times(bench, shipped, 11)]
    began = time.perf_counter()
    with compiling(left if how == "uncompiled" else truly):
        other = {
            name: (_form(bench, each.model), each.solution.state.vec)
            for name, each in states.items()
        }
    built = time.perf_counter() - began
    repeats = 3 if how == "uncompiled" else 11
    rows += [
        {"integrands": how, "build_all_s": round(built, 2), **row}
        for row in _assembly_times(bench, other, repeats)
    ]
    write_csv(RESULTS / f"assembly-{how}.csv", rows)


def whole(work: Path, name: str, diagnostic: str) -> None:
    """Time a whole run of the program on K1 at +50 mV from the run at rest."""
    from nanopnp.physics.registry import coupled_variant, declaration, register_variant
    from nanopnp.physics.stabilisation import cell_peclet
    from nanopnp.pipeline.run import run_document

    # C is registered as Spike 5a's package registers it. C+ drops a term, which that door
    # cannot, so its builder is handed to the registry in this process.
    builder, declared = coupled_variant("spike5a-c", "epnp-ns", _models()[PROTOTYPE]())
    register_variant("spike5a-c", "epnp-ns", builder, declared)

    def clean(**options: Any) -> CleanConsistentModel:  # noqa: ANN401
        return CleanConsistentModel(name="spike5c-cplus", **options)

    register_variant(
        "spike5c-cplus",
        "epnp-ns",
        clean,
        replace(declaration("epnp-ns"), kernel_terms=CLEAN_TERMS, strategies=("none",), title=""),
    )
    if diagnostic == "compiled":

        def once(state: Any) -> Expression:  # noqa: ANN401
            return cell_peclet(state).Compile(realcompile=False)

        coupled_model.species_cell_peclet = once
    names = {"A": "epnp-ns", "B": "epnp-ns", "C": "spike5a-c", "C+": "spike5c-cplus"}
    case: Case = k1_case(
        "working",
        salt_M=SALT_M,
        **{"physics.model": names[name], "physics.dielectric_gradient_forces": name != "A"},
    )
    session = Session(Store(work / "store"))
    rest = session.run(case)
    biased = case.with_({"boundary_conditions.bias_V": 0.05})
    began = time.perf_counter()
    result = run_document(
        biased,
        case_text=biased.source.text,
        base=biased.source.base,
        store=session.store,
        arguments={"solve": {"warm_start": rest.artefacts["solve"]}},
    )
    taken = time.perf_counter() - began
    summary = result.artefacts["solve"].summary
    write_json(
        RESULTS / "whole-runs" / f"{name.replace('+', 'plus')}-{diagnostic}.json",
        {
            **record_header("scripts/consistent.py whole"),
            "model": name,
            "peclet_diagnostic": diagnostic,
            "run_s": taken,
            "newton_s": summary["seconds"],
            "iterations": summary["iterations"],
            "warm_start": summary["warm_start"]["status"],
            "peclet": summary["peclet"],
            "current_A": result.quantities["current_A"],
            "manifest": result.manifest.hash,
        },
    )


def score() -> None:
    """Write Y1 and Y2 from the times."""
    rows: list[dict[str, Any]] = []
    for grid in (*GRIDS, "clya"):
        with (RESULTS / f"consistent-times-{grid}.csv").open(encoding="utf-8") as stream:
            found = {row["entry"]: row for row in csv.DictReader(stream)}
        sets = {"A": found, "B": found}
        again = RESULTS / f"consistent-times-{grid}-Y1.csv"
        if again.exists():
            with again.open(encoding="utf-8") as stream:
                sets["B"] = {row["entry"]: row for row in csv.DictReader(stream)}
        for reference in ("A", "B"):
            taken = sets[reference][f"{reference}-copy"]
            null = abs(float(taken[f"over_{reference}_median"]) - 1.0)
            rows.append(
                {
                    "mark": "null",
                    "where": f"{grid}: a second {reference} over {reference}, less 1",
                    "value": null,
                    "bound": 0.05,
                    "holds": null <= 0.05,
                }
            )
        for mark, reference, bound in (("Y1", "B", Y1_BOUND), ("Y2", "A", Y2_BOUND)):
            value = float(sets[reference]["C+"][f"over_{reference}_median"])
            rows.append(
                {
                    "mark": mark,
                    "where": f"{grid}: C+ over {reference}",
                    "value": value,
                    "bound": bound,
                    "holds": value <= bound,
                }
            )
    write_csv(RESULTS / "marks-consistent.csv", rows)
    log.info("%s", json.dumps(rows, indent=1))


def main() -> None:
    """Run one job."""
    parser = argparse.ArgumentParser(description=__doc__)
    jobs = ["checks", "time", "clya", "clya-Y1", "steps", "share", "uncompiled", "realcompile"]
    parser.add_argument("job", choices=[*jobs, "whole", "score"])
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--mesh", choices=GRIDS, default="working")
    parser.add_argument("--model", choices=["A", "B", "C", "C+"], default="A")
    parser.add_argument("--diagnostic", choices=["shipped", "compiled"], default="shipped")
    given = parser.parse_args()
    begin(f"consistent {given.job}")
    if given.job == "score":
        score()
        return
    with Tally(f"consistent-{given.job}-{given.mesh}-{given.model}-{given.diagnostic}"):
        if given.job == "checks":
            checks(given.work)
        elif given.job == "time":
            timing(given.work, given.mesh)
        elif given.job in ("clya", "clya-Y1"):
            clya(given.work, against_B=given.job == "clya-Y1")
        elif given.job == "steps":
            steps(given.work)
        elif given.job == "share":
            share(given.work)
        elif given.job == "whole":
            whole(given.work, given.model, given.diagnostic)
        else:
            compiled(given.work, given.job)


if __name__ == "__main__":
    main()
