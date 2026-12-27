"""The speed-up's timed runs: each cost of a solve against a limit registered before timing."""

from __future__ import annotations

import argparse
import contextlib
import functools
import json
import logging
import math
import os
import platform
import shutil
import statistics
import sys
import tempfile
import time
from collections.abc import Callable, Iterator, Mapping, Sequence
from pathlib import Path
from typing import cast

from threadpoolctl import threadpool_limits

from nanopnp.core.errors import listed
from nanopnp.io.case import CaseDocument, FieldValue, dump_case
from nanopnp.io.case_paths import substitute
from nanopnp.io.models import read_case
from nanopnp.validation.costs import (
    SOLVE_RUN,
    THREAD_VARIABLES,
    CategoryTimer,
    CostStudyError,
    charged_case,
    check_stage_total,
    environment_record,
    instrument,
    peak_rss_mb,
    quickstart_case,
    resolve,
    run_child,
)

__all__ = [
    "ASSEMBLY_RATIO",
    "BUILDING_SHARE",
    "HELD_PEAK_RATIO",
    "QR07_PEAK_MARGIN",
    "QR07_TIME_MARGIN",
    "QUANTITY_RTOL",
    "REV171",
    "SMALL_FLOOR_S",
    "SMALL_SHARE",
    "STEP_RATIO",
    "TUBE_CATEGORIES",
    "VARIANTS",
    "WHOLE_BUDGET_S",
    "WHOLE_VARIANTS",
    "against_umfpack",
    "judge",
    "main",
    "measure_tube",
    "measure_walks",
    "measure_whole",
    "round_up",
    "variant_entry",
]

logger = logging.getLogger(__name__)

BUILDING_SHARE = 0.50
STEP_RATIO = 2.0
SMALL_SHARE = 0.05
SMALL_FLOOR_S = 1.0
"""The limits registered in WP7.16's plan, D2, before any timed run (RUL-7.16-1)."""

ASSEMBLY_RATIO = 2 / 3
HELD_PEAK_RATIO = 1.10
QUANTITY_RTOL = 1e-8
"""What adopts a fix: D4's and D5's criteria."""

WHOLE_BUDGET_S = 10_800
QR07_TIME_MARGIN = 1.25
QR07_PEAK_MARGIN = 1.10
"""The whole solve's budget and QR-07's margins on its seconds and peak (RUL-7.16-2)."""

TUBE_CASE = Path("docs/user-testing/sessions/03-numerics/wall-0175.case.yaml")
TUBE_MESH_NM = 0.175
WHOLE_MESH_NM = 0.068
SWEEP = Path("docs/sweeps/phase1-reference.sweep.yaml")
SWEEP_CASE = Path("docs/sweeps/phase1-reference.case.yaml")
SWEEP_MESH = "clya-reference.msh"
RECORD_PATH = Path("docs/project/speed-up.json")

VARIANTS: tuple[str, ...] = ("before", "plain", "fresh", "untasked", "pardiso")
WHOLE_VARIANTS: tuple[str, ...] = ("plain", "pardiso")

TUBE_CATEGORIES: dict[str, list[str]] = {
    "jacobian": ["ngsolve.BilinearForm.AssembleLinearization"],
    "residual": ["ngsolve.BilinearForm.Apply"],
    "linear": ["nanopnp.numerics.linear.UmfpackSolver.solve"],
}

REV171: dict[str, list[str]] = {
    "enforce_spacing": ["nanopnp.geometry.contour.enforce_spacing"],
    "locate": ["nanopnp.charge.deposit.locate"],
    "union_deposit": ["nanopnp.density.union.deposit"],
    "reduce_map": ["nanopnp.symmetry.reduce.reduce_map"],
    "pb_form": ["nanopnp.physics.pb.screened_residual"],
    "coefficients": ["nanopnp.physics.coupled_model.CoupledModel.coefficients"],
    "corrections": ["nanopnp.materials.corrections.load_corrections"],
}

_MODULE = "nanopnp.validation.speedup"
_STAGE_TOTAL_GROUP = "stage-total"
_LINEAR = "nanopnp.numerics.linear.UmfpackSolver.solve"
_TASK_MANAGER = "nanopnp.solve.stage._task_manager"
_WALKED = tuple(name for name in REV171 if name != "corrections")


def round_up(value: float, figures: int = 2) -> float:
    """Return ``value`` rounded up to ``figures`` significant figures."""
    if value <= 0.0:
        return value
    scale = 10.0 ** (math.floor(math.log10(value)) - figures + 1)
    # Rounded first, so that a quotient such as 1.3 / 0.1 = 13.000000000000002 is not raised.
    return math.ceil(round(value / scale, 9)) * scale


def _plain_environment() -> dict[str, str]:
    return {key: value for key, value in os.environ.items() if key not in THREAD_VARIABLES}


def _repository() -> Path:
    return Path(__file__).resolve().parents[3]


def _emit(result: Mapping[str, object]) -> None:
    sys.stdout.write(json.dumps(result) + "\n")


def _mesh_case(
    repository: Path, mesh_nm: float, directory: Path, solver: str | None = None
) -> Path:
    assignments: dict[str, FieldValue] = {
        "name": f"speedup-{mesh_nm}",
        "numerics.mesh": {"maxh_nm": mesh_nm, "wall_h_nm": mesh_nm},
    }
    if solver is not None:
        assignments["numerics.linear"] = {"solver": solver}
    document = substitute(
        read_case(repository / TUBE_CASE, model=CaseDocument),
        assignments,
    )
    return dump_case(document, directory / f"speedup-{mesh_nm}.case.yaml")


def _register_pardiso() -> None:  # pragma: no cover - needs pip's mkl; the script, not CI
    # In the child alone: a subclass of the held-factorisation solver that names PARDISO, so the
    # timers on UmfpackSolver.solve time it too. `mkl` comes from `uv run --with mkl` (RUL-7.16-4).
    from nanopnp.numerics.linear import SOLVERS, UmfpackSolver

    class PardisoSolver(UmfpackSolver):
        name = "pardiso"

    SOLVERS.register("pardiso", PardisoSolver)


def _fresh_solve(
    self: object, matrix: object, rhs: object, correction: object, freedofs: object
) -> None:
    # The solve as it stood before the held factorisation: a new inverse, analysis included.
    correction.data = matrix.Inverse(freedofs, inverse="umfpack") * rhs  # type: ignore[attr-defined]


@contextlib.contextmanager
def _replaced(name: str, value: object) -> Iterator[None]:
    owner, attribute, _ = resolve(name)
    raw = vars(owner)[attribute] if attribute in vars(owner) else getattr(owner, attribute)
    setattr(owner, attribute, value)
    try:
        yield
    finally:
        setattr(owner, attribute, raw)


@contextlib.contextmanager
def _untasked() -> Iterator[int]:
    # No task manager, the BLAS held as inside it: `untasked` differs from `plain` in one change.
    with threadpool_limits(1, user_api="blas"):
        yield 1


@contextlib.contextmanager
def _recorded_calls(calls: list[dict[str, float]]) -> Iterator[None]:
    _, _, original = resolve(_LINEAR)

    @functools.wraps(original)
    def recorder(
        self: object, matrix: object, rhs: object, correction: object, freedofs: object
    ) -> None:
        started = time.perf_counter()
        original(self, matrix, rhs, correction, freedofs)
        calls.append(
            {
                "unknowns": float(matrix.height),  # type: ignore[attr-defined]
                "seconds": time.perf_counter() - started,
            }
        )

    with _replaced(_LINEAR, recorder):
        yield


def _solve_child(  # pragma: no cover - runs a whole solve; the script, not CI, runs it
    case: Path, store: Path, variant: str
) -> dict[str, object]:
    from nanopnp.api.case import Case
    from nanopnp.api.session import Session

    timer = CategoryTimer()
    calls: list[dict[str, float]] = []
    with contextlib.ExitStack() as stack:
        if variant == "fresh":
            stack.enter_context(_replaced(_LINEAR, _fresh_solve))
        elif variant == "pardiso":
            _register_pardiso()
        elif variant == "untasked":
            try:
                resolve(_TASK_MANAGER)
            except CostStudyError:
                raise CostStudyError(
                    f"The variant 'untasked' replaces {_TASK_MANAGER}, which does not exist."
                ) from None
            stack.enter_context(_replaced(_TASK_MANAGER, _untasked))
        stack.enter_context(_recorded_calls(calls))
        stack.enter_context(
            instrument(timer, {"solve-stage": [SOLVE_RUN]}, group=_STAGE_TOTAL_GROUP)
        )
        stack.enter_context(instrument(timer, TUBE_CATEGORIES, within=_STAGE_TOTAL_GROUP))
        started = time.perf_counter()
        result = Session(store, write=False).run(Case.load(case))
        wall = time.perf_counter() - started
    solve = result.artefacts["solve"].summary
    rungs = cast(list[dict[str, object]], solve["rungs"])
    mesh = cast(dict[str, object], solve["mesh"])
    return {
        "wall_s": wall,
        "solve_s": next(record.seconds for record in result.stages if record.name == "solve"),
        "peak_mb": peak_rss_mb(),
        "totals": dict(timer.totals),
        "linear_calls": calls,
        "cells": mesh.get("elements"),
        "rungs": [
            {
                "rung": rung["rung"],
                "stage": rung["stage"],
                "seconds": rung["seconds"],
                "iterations": cast(dict[str, object], rung["newton"] or {}).get("iterations"),
            }
            for rung in rungs
        ],
        "quantities": {
            key: value
            for key, value in result.quantities.items()
            if isinstance(value, float) and math.isfinite(value)
        },
    }


def _walk_child(  # pragma: no cover - runs a full walk; the script, not CI, runs it
    case: Path, store: Path
) -> dict[str, object]:
    from nanopnp.api.case import Case
    from nanopnp.api.session import Session

    timer = CategoryTimer()
    with contextlib.ExitStack() as stack:
        stack.enter_context(
            instrument(timer, {"solve-stage": [SOLVE_RUN]}, group=_STAGE_TOTAL_GROUP)
        )
        for name in _WALKED:
            stack.enter_context(instrument(timer, {name: REV171[name]}))
        started = time.perf_counter()
        Session(store, write=False).run(Case.load(case))
        wall = time.perf_counter() - started
    return {"wall_s": wall, "totals": dict(timer.totals)}


def _reference_sweep(repository: Path, directory: Path) -> Path:  # pragma: no cover - the script
    # The sweep's mesh is not checked in, and its plan gates the mesh, as `nanopnp sweep plan`
    # does: the document and its base case are copied beside a mesh generated untimed.
    from nanopnp.mesh.idealised import write_gated_msh
    from nanopnp.mesh.reference import ReferenceGeometry

    directory.mkdir()
    for name in (SWEEP.name, SWEEP_CASE.name):
        shutil.copyfile(repository / SWEEP.parent / name, directory / name)
    write_gated_msh(
        ReferenceGeometry.from_fixture().generate(check_quality=False),
        directory / SWEEP_MESH,
    )
    return directory / SWEEP.name


def _plan_child(sweep: Path) -> dict[str, object]:  # pragma: no cover - the script, not CI
    from nanopnp.sweep.plan import plan_from_document

    timer = CategoryTimer()
    with instrument(timer, {"corrections": REV171["corrections"]}):
        started = time.perf_counter()
        plan_from_document(sweep)
        wall = time.perf_counter() - started
    return {"wall_s": wall, "totals": dict(timer.totals)}


def _per_step(rung: Mapping[str, object]) -> float | None:
    iterations = rung.get("iterations")
    if not isinstance(iterations, int) or iterations <= 0:
        return None
    return cast(float, rung["seconds"]) / iterations


def variant_entry(child: Mapping[str, object]) -> dict[str, object]:
    """Return one timed solve's record with its building share and step ratio against D2.

    Raises
    ------
    CostStudyError
        The timed stage total is off the recorded one, or the ladder ran no ``6-flow`` step.
    """
    totals = cast(Mapping[str, float], child["totals"])
    solve_s = cast(float, child["solve_s"])
    measured = totals.get("solve-stage")
    if measured is None:
        raise CostStudyError("Stage 10 ran untimed, because a stored solve answered the run.")
    check_stage_total(measured, solve_s)
    building = totals.get("jacobian", 0.0) + totals.get("residual", 0.0)
    rungs = cast(Sequence[Mapping[str, object]], child["rungs"])
    flow = next((_per_step(rung) for rung in rungs if rung["rung"] == "6-flow"), None)
    if flow is None:
        raise CostStudyError("The ladder ran no step of 6-flow, so no step ratio is defined.")
    steps = [
        (str(rung["rung"]), step)
        for rung in rungs
        if rung["stage"] in (7, 8, 9)
        for step in (_per_step(rung),)
        if step is not None
    ]
    worst = max(steps, key=lambda item: item[1], default=None)
    ratio = None if worst is None else worst[1] / flow
    return {
        **child,
        "building_share": {
            "seconds": building,
            "share": building / solve_s,
            "limit": BUILDING_SHARE,
            "over": building / solve_s > BUILDING_SHARE,
        },
        "step_ratio": {
            "flow_step_s": flow,
            "rung": None if worst is None else worst[0],
            "ratio": ratio,
            "limit": STEP_RATIO,
            "over": ratio is not None and ratio > STEP_RATIO,
        },
    }


def _largest_difference(left: Mapping[str, float], right: Mapping[str, float]) -> float:
    shared = set(left) & set(right)
    if set(left) != set(right):
        raise CostStudyError(
            f"Two runs report different quantities: {listed(sorted(set(left) ^ set(right)))}."
        )
    largest = 0.0
    for key in shared:
        if not (math.isfinite(left[key]) and math.isfinite(right[key])):
            raise CostStudyError(
                f"Two runs report {key} as {left[key]:g} and {right[key]:g}. Both must be finite."
            )
        scale = max(abs(left[key]), abs(right[key]))
        if scale > 0.0:
            largest = max(largest, abs(left[key] - right[key]) / scale)
    return largest


def _small(seconds: float, whole_s: float) -> dict[str, object]:
    share = seconds / whole_s
    return {
        "seconds": seconds,
        "share": share,
        "limit": SMALL_SHARE,
        "over": seconds > SMALL_FLOOR_S and share > SMALL_SHARE,
    }


def _computer(entry: Mapping[str, object]) -> dict[str, object]:
    # Memory is left out: one machine reports it differently from one kernel to the next.
    machine = entry.get("machine")
    if isinstance(machine, Mapping):
        return {"processor": machine.get("processor"), "cores": machine.get("cores")}
    environment = entry.get("environment")
    if not isinstance(environment, Mapping):
        return {}
    versions = environment.get("versions")
    platform_name = versions.get("platform") if isinstance(versions, Mapping) else None
    return {"platform": platform_name, "cores": environment.get("cpu_count")}


def _across(entries: Mapping[str, Mapping[str, object]]) -> dict[str, object] | None:
    # Says so where timed runs name different machines, whose seconds give no speed-up.
    machines = {name: _computer(entry) for name, entry in entries.items()}
    first, *others = machines.values()
    if all(other == first for other in others):
        return None
    return {
        "not_compared": f"The runs {listed(machines)} do not name one machine, so no speed-up is "
        "given. A run recorded by an earlier version names no processor. Time them all again on "
        "one machine.",
        "machines": machines,
    }


def judge(tube: Mapping[str, Mapping[str, object]]) -> dict[str, object]:
    """Judge the held factorisation and the threaded assembly on the three after-runs.

    Where the runs name different machines, only their quantities are compared.
    """
    plain, fresh, untasked = (tube[name] for name in ("plain", "fresh", "untasked"))

    def total(entry: Mapping[str, object], *names: str) -> float:
        totals = cast(Mapping[str, float], entry["totals"])
        return sum(totals.get(name, 0.0) for name in names)

    def quantities(entry: Mapping[str, object]) -> Mapping[str, float]:
        return cast(Mapping[str, float], entry["quantities"])

    against_fresh = _largest_difference(quantities(plain), quantities(fresh))
    against_untasked = _largest_difference(quantities(plain), quantities(untasked))
    across = _across({"plain": plain, "fresh": fresh, "untasked": untasked})
    if across is not None:
        return {
            **across,
            "quantities_against_fresh": against_fresh,
            "quantities_against_untasked": against_untasked,
        }
    fresh_solve = cast(float, fresh["solve_s"])
    saving = _small(total(fresh, "linear") - total(plain, "linear"), fresh_solve)
    held_peak = cast(float, plain["peak_mb"]) / cast(float, fresh["peak_mb"])
    assembly = total(plain, "jacobian", "residual") / total(untasked, "jacobian", "residual")
    return {
        "held_saving": saving,
        "held_peak": held_peak,
        "assembly_ratio": assembly,
        "quantities_against_fresh": against_fresh,
        "quantities_against_untasked": against_untasked,
        "adopt_held": cast(float, saving["share"]) > SMALL_SHARE
        and held_peak <= HELD_PEAK_RATIO
        and against_fresh <= QUANTITY_RTOL,
        "adopt_threads": assembly <= ASSEMBLY_RATIO
        and cast(float, plain["solve_s"]) < cast(float, untasked["solve_s"])
        and against_untasked <= QUANTITY_RTOL,
    }


def _machine() -> dict[str, object]:
    name = ""
    with contextlib.suppress(OSError):
        for line in Path("/proc/cpuinfo").read_text(encoding="utf-8").splitlines():
            if line.startswith("model name"):
                name = line.partition(":")[2].strip()
                break
    memory_gib: float | None = None
    with contextlib.suppress(ValueError, OSError, AttributeError):
        memory_gib = os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 1024.0**3
    return {
        "processor": name or platform.processor(),
        "cores": os.cpu_count() or 0,
        "memory_gib": memory_gib,
    }


def _factorisation(calls: Sequence[Mapping[str, float]]) -> dict[str, object]:
    if not calls:
        raise CostStudyError("The solve made no call of the linear solver.")
    largest = max(call["unknowns"] for call in calls)
    seconds = [call["seconds"] for call in calls if call["unknowns"] == largest]
    return {
        "unknowns": int(largest),
        "calls": len(seconds),
        "first_s": seconds[0],
        "later_median_s": statistics.median(seconds[1:]) if len(seconds) > 1 else None,
    }


def _solve_environment(repository: Path) -> dict[str, object]:
    record = environment_record(repository)
    record["threads"] = dict.fromkeys(THREAD_VARIABLES, "unset")
    return record


def measure_tube(  # pragma: no cover - runs whole solves; the script, not CI, runs them
    repository: Path, variants: Sequence[str]
) -> dict[str, dict[str, object]]:
    """Solve the tube once per variant, each in a fresh process with no thread count set."""
    found: dict[str, dict[str, object]] = {}
    with tempfile.TemporaryDirectory(prefix="speedup-tube-") as scratch:
        root = Path(scratch)
        case = _mesh_case(repository, TUBE_MESH_NM, root)
        for variant in variants:
            logger.info("timing the tube, variant %s", variant)
            child = run_child(
                ["_solve", str(case), str(root / f"store-{variant}"), variant],
                module=_MODULE,
                environment=_plain_environment(),
            )
            found[variant] = variant_entry(child)
    return found


def measure_walks(  # pragma: no cover - runs two walks and a plan; the script, not CI
    repository: Path,
) -> dict[str, dict[str, object]]:
    """Time REV-171's costs on the quick-start and 2WCD walks and the reference sweep's plan."""
    record: dict[str, dict[str, object]] = {}
    with tempfile.TemporaryDirectory(prefix="speedup-walk-") as scratch:
        root = Path(scratch)
        for name in ("quickstart", "2wcd"):
            (root / name).mkdir()
        cases = {
            "quickstart": quickstart_case(repository, root / "quickstart"),
            "2wcd": charged_case(repository, root / "2wcd"),
        }
        for name, case in cases.items():
            logger.info("timing the %s walk", name)
            child = run_child(["_walk", str(case), str(root / f"store-{name}")], module=_MODULE)
            wall = cast(float, child["wall_s"])
            totals = cast(Mapping[str, float], child["totals"])
            record[name] = {
                "wall_s": wall,
                "solve_s": totals.get("solve-stage"),
                "costs": {cost: _small(totals.get(cost, 0.0), wall) for cost in _WALKED},
            }
        logger.info("meshing the reference sweep's geometry")
        sweep = _reference_sweep(repository, root / "sweep")
        logger.info("timing the reference sweep's plan")
        child = run_child(["_plan", str(sweep)], module=_MODULE)
    wall = cast(float, child["wall_s"])
    totals = cast(Mapping[str, float], child["totals"])
    record["plan"] = {
        "wall_s": wall,
        "costs": {"corrections": _small(totals.get("corrections", 0.0), wall)},
    }
    return record


def measure_whole(  # pragma: no cover - runs the large solve; the script, not CI, runs it
    repository: Path, variant: str = "plain"
) -> dict[str, object]:
    """Solve the case at QR-07's size within its budget; under ``plain``, derive QR-07's numbers.

    Under ``pardiso`` the child registers PARDISO and the case names it; QR-07 stays UMFPACK's.
    """
    if variant not in WHOLE_VARIANTS:
        raise CostStudyError(
            f"The whole solve has no variant {variant!r}. It has {listed(WHOLE_VARIANTS, 'or')}."
        )
    pardiso = variant == "pardiso"
    with tempfile.TemporaryDirectory(prefix="speedup-whole-") as scratch:
        root = Path(scratch)
        case = _mesh_case(repository, WHOLE_MESH_NM, root, "pardiso" if pardiso else None)
        child = run_child(
            ["_solve", str(case), str(root / "store"), variant],
            module=_MODULE,
            environment=_plain_environment(),
            timeout_s=WHOLE_BUDGET_S,
        )
    entry = {
        **variant_entry(child),
        "factorisation": _factorisation(cast(Sequence[Mapping[str, float]], child["linear_calls"])),
        "machine": _machine(),
        "budget_s": WHOLE_BUDGET_S,
    }
    if pardiso:
        return entry
    wall = cast(float, child["wall_s"])
    peak_gib = cast(float, child["peak_mb"]) / 1024.0
    return {
        **entry,
        "qr07": {
            "seconds": round_up(wall * QR07_TIME_MARGIN),
            "peak_gib": round_up(peak_gib * QR07_PEAK_MARGIN),
            "time_margin": QR07_TIME_MARGIN,
            "peak_margin": QR07_PEAK_MARGIN,
        },
    }


def _ratio(numerator: object, denominator: object) -> float | None:
    if not isinstance(numerator, float | int) or not isinstance(denominator, float | int):
        return None
    return None if denominator == 0 else float(numerator) / float(denominator)


def against_umfpack(
    pardiso: Mapping[str, object], umfpack: Mapping[str, object]
) -> dict[str, object]:
    """Return PARDISO's whole solve over UMFPACK's, recorded and not judged (RUL-7.16-4).

    Where the two name different machines, only their quantities are compared.
    """
    quantities = _largest_difference(
        cast(Mapping[str, float], pardiso["quantities"]),
        cast(Mapping[str, float], umfpack["quantities"]),
    )
    across = _across({"pardiso": pardiso, "whole": umfpack})
    if across is not None:
        return {**across, "quantities": quantities}
    factorised = cast(Mapping[str, object], pardiso["factorisation"])
    reference = cast(Mapping[str, object], umfpack["factorisation"])
    return {
        "solve_s": _ratio(pardiso["solve_s"], umfpack["solve_s"]),
        "peak_mb": _ratio(pardiso["peak_mb"], umfpack["peak_mb"]),
        "first_factorisation_s": _ratio(factorised["first_s"], reference["first_s"]),
        "later_factorisation_s": _ratio(factorised["later_median_s"], reference["later_median_s"]),
        "quantities": quantities,
    }


def _limits() -> dict[str, float]:
    return {
        "building_share": BUILDING_SHARE,
        "step_ratio": STEP_RATIO,
        "small_share": SMALL_SHARE,
        "small_floor_s": SMALL_FLOOR_S,
        "assembly_ratio": ASSEMBLY_RATIO,
        "held_peak_ratio": HELD_PEAK_RATIO,
        "quantity_rtol": QUANTITY_RTOL,
        "whole_budget_s": WHOLE_BUDGET_S,
        "qr07_time_margin": QR07_TIME_MARGIN,
        "qr07_peak_margin": QR07_PEAK_MARGIN,
    }


def _child(leg: str, rest: Sequence[str]) -> dict[str, object]:  # pragma: no cover - children
    children: dict[str, Callable[..., dict[str, object]]] = {
        "_solve": lambda case, store, variant: _solve_child(Path(case), Path(store), variant),
        "_walk": lambda case, store: _walk_child(Path(case), Path(store)),
        "_plan": lambda sweep: _plan_child(Path(sweep)),
    }
    return children[leg](*rest)


def main(argv: Sequence[str] | None = None) -> int:
    """Run a leg of the speed-up's timed runs and merge it into the record."""
    parser = argparse.ArgumentParser(prog=f"python -m {_MODULE}")
    parser.add_argument("leg", choices=["tube", "walks", "whole", "_solve", "_walk", "_plan"])
    parser.add_argument("rest", nargs="*")
    parser.add_argument("--variant", action="append", choices=VARIANTS, default=None)
    parser.add_argument("--repository", type=Path, default=_repository())
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args(argv)
    if args.leg.startswith("_"):
        _emit(_child(args.leg, args.rest))
        return 0

    repository = args.repository
    out = args.out or repository / RECORD_PATH
    record: dict[str, object] = json.loads(out.read_text(encoding="utf-8")) if out.is_file() else {}
    stored = record.get("environment")
    environments: dict[str, object] = dict(stored) if isinstance(stored, dict) else {}
    record["limits"] = _limits()
    if args.leg == "tube":
        if "pardiso" in (args.variant or []):
            raise CostStudyError("The tube leg has no variant 'pardiso': it times the whole solve.")
        held = record.get("tube")
        tube: dict[str, dict[str, object]] = dict(held) if isinstance(held, dict) else {}
        environment = _solve_environment(repository)
        measured = measure_tube(repository, args.variant or ["plain"])
        tube.update(
            {
                name: {**entry, "environment": environment, "machine": _machine()}
                for name, entry in measured.items()
            }
        )
        record["tube"] = tube
        environments["tube"] = environment
        if all(name in tube for name in ("plain", "fresh", "untasked")):
            record["judgement"] = judge(tube)
    elif args.leg == "walks":
        record["walks"] = measure_walks(repository)
        environments["walks"] = environment_record(repository)
    elif args.variant in (None, ["plain"]):
        whole = measure_whole(repository)
        record["whole"] = whole
        kept = record.get("pardiso")
        if isinstance(kept, dict):
            # Its ratios stood on the solve that this one replaces, perhaps of another machine.
            kept["against_umfpack"] = against_umfpack(kept, whole)
        environments["whole"] = _solve_environment(repository)
    elif args.variant == ["pardiso"]:
        pardiso = measure_whole(repository, "pardiso")
        umfpack = record.get("whole")
        if isinstance(umfpack, dict):
            pardiso["against_umfpack"] = against_umfpack(pardiso, umfpack)
        record["pardiso"] = pardiso
        environments["pardiso"] = _solve_environment(repository)
    else:
        raise CostStudyError(f"The whole leg takes one variant of {listed(WHOLE_VARIANTS)}.")
    record["environment"] = environments
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    logger.info("wrote %s", out)
    return 0


if __name__ == "__main__":  # pragma: no cover - the module is run as a script
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    raise SystemExit(main())
