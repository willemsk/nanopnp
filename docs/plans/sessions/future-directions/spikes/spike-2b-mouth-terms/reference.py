"""The 2D ePNP-NS reference of Spike 2b: the pilot, the factorial, the block outside, the ladders.

Every solve goes through the public interface: ``nanopnp.Case`` writes the base case, and the
``nanopnp sweep`` command plans, runs and collects each sweep on one thread. Run from the
repository's root, in this order::

    uv run python <folder>/reference.py mouths --work <scratch>    # before any solve
    uv run python <folder>/reference.py pilot --work <scratch>
    uv run python <folder>/reference.py pilot-report --work <scratch>
    uv run python <folder>/reference.py factorial --work <scratch>
    uv run python <folder>/reference.py block --work <scratch>
    uv run python <folder>/reference.py ladders --work <scratch>   # one at a time, alone
    uv run python <folder>/reference.py mouths --work <scratch>    # again, with every mesh
    uv run python <folder>/reference.py collect --work <scratch>

``--work`` holds the store, the sweeps, the log of core-hours and one file of records for each
finished sweep, outside the repository. A command run again skips each sweep whose records are
there; ``collect`` writes them all to ``results/`` and ``restore`` reads them back from it, for
a machine that has lost its ``--work``.
"""

from __future__ import annotations

import argparse
import csv
import json
import logging
import math
import os
import re
import resource
import subprocess
import sys
import time
from collections.abc import Iterable, Sequence
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any

import designs
import numpy as np
import rom
import yaml

from nanopnp import Case
from nanopnp.core.constants import (
    AVOGADRO,
    BOLTZMANN,
    ELEMENTARY_CHARGE,
    VACUUM_PERMITTIVITY,
)
from nanopnp.core.hashing import decode_floats
from nanopnp.geometry.pore import CylinderPore
from nanopnp.materials.electrolyte import Electrolyte
from nanopnp.mesh import adapter

log = logging.getLogger("reference")

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
CODE_COMMIT = "a89c64aff263b3370cb12f395cf7300669ee15d0"  # Spike 2's src/, data/ and uv.lock

BIAS_V = rom.BIAS_V
PARAMETERS = rom.PARAMETERS

# Spike 2's settings after its one refinement.
RESERVOIR_FACTOR = 3.0
ELEMENTS_PER_RESERVOIR = 40.0
# mesh-error's own ladder: size_scale divided by 1.5, 2.25 and 3.375.
LADDER = (1.0, 1.0 / 1.5, 1.0 / 2.25, 1.0 / 3.375)

# The reference error of each observable: relative on G and Q, absolute on t+.
LIMITS = {"conductance_S": 0.01, "transport_number": 0.005, "eof_m3_s": 0.03}
# The pilot's limits, G and t+ corrected to an unbounded reservoir.
PILOT_LIMITS = {
    "conductance_unbounded_S": 0.003,
    "transport_number_unbounded": 0.005,
    "eof_m3_s": 0.03,
}
PILOT = ((0.6, 12.0), (2.5, 12.0), (5.0, 5.0), (5.0, 12.0))  # radius, thickness
PILOT_CONCENTRATION_M, PILOT_CHARGE_C_M2 = 0.02, -0.1
LADDERS = ((0.06, 1.5, 20.0, -0.15), (0.2, 4.0, 20.0, -0.15))

BUDGET_CORE_HOURS = 12.0
THREADS = {"OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "MKL_NUM_THREADS": "1"}
COMMANDS = (
    "mouths",
    "pilot",
    "pilot-report",
    "factorial",
    "block",
    "ladders",
    "collect",
    "restore",
)

CHARGE = "boundary_conditions.wall_charge_C_m2"
SCALE = "numerics.mesh.size_scale"


@dataclass(frozen=True)
class SweepTask:
    """One sweep of the wall charge at one concentration, radius and thickness."""

    phase: str
    concentration_M: float
    radius_nm: float
    thickness_nm: float
    charges_C_m2: tuple[float, ...]
    ladder: tuple[float, ...] = ()
    reservoir_multiple: float = 1.0

    @property
    def rule_nm(self) -> float:
        """Return the reservoir's radius by the brief's rule, which sets the element size."""
        pore = self.thickness_nm / (math.pi * self.radius_nm**2) + 1.0 / (2.0 * self.radius_nm)
        debye_nm = debye_length_nm(self.concentration_M)
        return RESERVOIR_FACTOR * max(20.0, 10.0 * debye_nm, 100.0 / (math.pi * pore))

    @property
    def reservoir_nm(self) -> float:
        """Return the reservoir's radius as solved."""
        return round(self.rule_nm * self.reservoir_multiple, 3)

    @property
    def maxh_nm(self) -> float:
        """Return the far element size, which the doubled reservoir keeps."""
        return round(max(4.0, self.rule_nm / ELEMENTS_PER_RESERVOIR), 3)

    @property
    def geometry(self) -> tuple[float, float, float]:
        """Return the radius, the thickness and the reservoir's radius, in nm."""
        return self.radius_nm, self.thickness_nm, self.reservoir_nm

    @property
    def tag(self) -> str:
        """Name the sweep's directory and its records."""
        parts = [
            self.phase,
            f"c{self.concentration_M:g}",
            f"R{self.radius_nm:g}",
            f"L{self.thickness_nm:g}",
        ]
        if self.reservoir_multiple != 1.0:
            parts.append(f"res{self.reservoir_multiple:g}")
        return "-".join(parts)


def debye_length_nm(concentration_M: float) -> float:
    """Return the Debye length at the permittivity of infinite dilution, as NUM-30 takes it."""
    electrolyte = Electrolyte.from_parameter_file(PARAMETERS)
    permittivity = VACUUM_PERMITTIVITY * electrolyte.permittivity_0
    number_density = 2.0 * AVOGADRO * concentration_M * 1e3
    return 1e9 * math.sqrt(
        permittivity
        * BOLTZMANN
        * electrolyte.temperature_K
        / (ELEMENTARY_CHARGE**2 * number_density)
    )


def base_case(task: SweepTask) -> Case:
    """Return the sweep's base case, on the validated model with every correction on."""
    return Case.cylinder(
        concentration_M=task.concentration_M,
        bias_V=BIAS_V,
        pore_radius_nm=task.radius_nm,
        membrane_thickness_nm=task.thickness_nm,
        reservoir_radius_nm=task.reservoir_nm,
        parameters=PARAMETERS,
        maxh_nm=task.maxh_nm,
        wall_h_nm="auto",
        name=task.tag,
    )


# --- the sweeps -------------------------------------------------------------------------------


def factorial_tasks() -> list[SweepTask]:
    """Return the factorial's 72 sweeps, the narrow pores' with the stepping stones."""
    return [
        SweepTask(
            "factorial",
            c,
            radius,
            designs.thickness_nm(c, radius, level),
            (
                *designs.CHARGES_C_M2,
                *(designs.STEPPING_STONES_C_M2 if radius < designs.NARROW_NM else ()),
            ),
        )
        for c in designs.CONCENTRATIONS_M
        for radius in designs.RADII_NM
        for level in designs.THICKNESSES_NM
    ]


def pilot_tasks() -> tuple[list[SweepTask], list[SweepTask]]:
    """Return the pilot's four sweeps, which are the factorial's own, and their doubles."""
    own = []
    for radius, level in PILOT:
        c = PILOT_CONCENTRATION_M
        thickness = designs.thickness_nm(c, radius, level)
        own += [
            task
            for task in factorial_tasks()
            if (task.concentration_M, task.radius_nm, task.thickness_nm) == (c, radius, thickness)
        ]
    doubled = [
        replace(
            task,
            phase="pilot",
            reservoir_multiple=2.0,
            charges_C_m2=tuple(q for q in task.charges_C_m2 if q <= 0.0),
        )
        for task in own
    ]
    return own, doubled


def block_tasks() -> list[SweepTask]:
    """Return the block outside's 18 sweeps, each from zero charge outwards."""
    path = (*(q for q in designs.CHARGES_C_M2 if q <= 0.0), *designs.BLOCK_STONES_C_M2)
    return [
        SweepTask(
            "block",
            c,
            radius,
            designs.thickness_nm(c, radius, level),
            tuple(dict.fromkeys((*charges, *path))),
        )
        for c in designs.BLOCK_CONCENTRATIONS_M
        for radius in designs.BLOCK_RADII_NM
        for level, charges in designs.BLOCK_CHARGES_C_M2.items()
    ]


def ladder_tasks() -> list[SweepTask]:
    """Return the two ladders, the charge swept from zero on each of mesh-error's meshes."""
    path = (*(q for q in designs.CHARGES_C_M2 if q <= 0.0), *designs.BLOCK_STONES_C_M2)
    return [
        SweepTask(
            "ladder", c, radius, designs.thickness_nm(c, radius, level), (*path, charge), LADDER
        )
        for c, radius, level, charge in LADDERS
    ]


def repair_tasks(tasks: Iterable[SweepTask], work: Path) -> list[SweepTask]:
    """Return the sweeps of wider pores that aborted, with more steps on the way."""
    more = {
        "factorial": designs.STEPPING_STONES_C_M2,
        "block": designs.BLOCK_FINE_STONES_C_M2,
    }
    found = []
    for task in tasks:
        aborted = any(row["status"] != "ok" for row in records_of(task, work))
        if aborted and task.radius_nm >= designs.NARROW_NM:
            charges = [*task.charges_C_m2]
            charges += [q for q in more[task.phase] if min(abs(q - p) for p in charges) > 1e-9]
            if task.phase == "block" and max(task.charges_C_m2) == 0.0:
                charges = [q for q in charges if q <= 0.0]
            found.append(replace(task, phase=f"{task.phase}-stones", charges_C_m2=tuple(charges)))
    return found


def _charge_axis(charges: Sequence[float]) -> dict[str, Any]:
    ordered = sorted(round(charge, 9) for charge in charges)
    origin = min(range(len(ordered)), key=lambda index: abs(ordered[index]))
    return {"name": "charge", "path": CHARGE, "values": ordered, "origin": origin}


def run_task(task: SweepTask, work: Path, budget: float) -> dict[str, Any]:
    """Plan and run one sweep on one thread, log its cost, write its records, return the log's."""
    if core_hours(work) >= budget:
        return {"tag": task.tag, "exit_codes": "not run: the budget is spent"}
    directory = work / "sweeps" / task.tag
    directory.mkdir(parents=True, exist_ok=True)
    text = base_case(task).dumps()
    axes = [_charge_axis(task.charges_C_m2)]
    if task.ladder:
        text = text.replace("outputs:\n", "outputs:\n- mesh_error\n")
        axes.insert(0, {"name": "scale", "path": SCALE, "values": list(task.ladder), "origin": 0})
    (directory / "base.case.yaml").write_text(text, encoding="utf-8")
    document = {
        "schema": "nanopnp/sweep/v0.5",
        "name": task.tag,
        "base": "base.case.yaml",
        "axes": axes,
    }
    (directory / "sweep.yaml").write_text(yaml.safe_dump(document, sort_keys=False), "utf-8")
    store, plan = str(work / "store"), directory / "run"
    commands = [
        ["sweep", "plan", str(directory / "sweep.yaml"), "--directory", str(plan)],
        ["sweep", "run", str(plan / "plan.json"), "--workers", "1", "--csv"],
    ]
    _append(work / "started.jsonl", {"tag": task.tag, "started": time.time()})
    before = resource.getrusage(resource.RUSAGE_CHILDREN)
    started = time.time()
    codes = []
    with (directory / "log.txt").open("a") as sink, (directory / "out.txt").open("w") as out:
        for command in commands:
            done = subprocess.run(
                [str(Path(sys.executable).parent / "nanopnp"), *command, "--store", store, "-v"],
                stdout=out,
                stderr=sink,
                env={**os.environ, **THREADS},
                check=False,
            )
            codes.append(done.returncode)
    after = resource.getrusage(resource.RUSAGE_CHILDREN)
    record = {
        "tag": task.tag,
        "phase": task.phase,
        "started": started,
        "wall_s": time.time() - started,
        "cpu_s": after.ru_utime + after.ru_stime - before.ru_utime - before.ru_stime,
        "exit_codes": codes,
    }
    _append(work / "core-hours.jsonl", record)
    write_records(task, work)
    return record


def _append(path: Path, record: dict[str, Any]) -> None:
    with path.open("a", encoding="utf-8") as sink:
        sink.write(json.dumps(record) + "\n")


def run_all(tasks: Iterable[SweepTask], work: Path, workers: int, budget: float) -> None:
    """Run the sweeps that hold no records yet, at most ``workers`` at once, in their order."""
    left = [task for task in tasks if not records_of(task, work)]
    # One process per sweep, so that each worker's count of its children's time is its own.
    with ProcessPoolExecutor(workers, max_tasks_per_child=1) as pool:
        futures = [pool.submit(run_task, task, work, budget) for task in left]
        for done, future in enumerate(as_completed(futures), start=1):
            record = future.result()
            log.info(
                "%d of %d, %s: exits %s, %.0f s CPU, core-hours so far %.2f",
                done,
                len(left),
                record["tag"],
                record["exit_codes"],
                record.get("cpu_s", 0.0),
                core_hours(work),
            )


def core_hours(work: Path) -> float:
    """Return the processor time of every sweep, each on one thread, in hours."""
    path = work / "core-hours.jsonl"
    if not path.is_file():
        return 0.0
    lines = path.read_text(encoding="utf-8").splitlines()
    return sum(float(json.loads(line)["cpu_s"]) for line in lines) / 3600.0


# --- the records ------------------------------------------------------------------------------


def _dataset(task: SweepTask, work: Path) -> dict[str, Any]:
    path = work / "sweeps" / task.tag / "run" / "dataset.json"
    if not path.is_file():
        return {}
    return dict(decode_floats(json.loads(path.read_text(encoding="utf-8"))))


def unbounded(
    cation_S: float, anion_S: float, concentration_M: float, reservoir_nm: float
) -> tuple[float, float]:
    """Return ``G`` and ``t+`` in an unbounded reservoir, each ion's resistance beyond it added.

    ``1/G_i + 1/(pi kappa_i R_res)``, written to stay finite as a conductance passes zero.
    """
    kappa = rom.V3.bulk(concentration_M).conductivity(concentration_M * 1e3)
    cation, anion = (
        g / (1.0 + g / (math.pi * k * reservoir_nm * 1e-9))
        for g, k in zip((cation_S, anion_S), kappa, strict=True)
    )
    return cation + anion, cation / (cation + anion)


def _record(task: SweepTask, row: dict[str, Any]) -> dict[str, Any]:
    values = dict(row["assignments"])
    solved = row["status"] == "ok"
    found = dict(row["quantities"] or {}) if solved else {}
    currents = dict(found.get("currents_A") or {})
    warm = dict(row["warm_start"] or {})
    deviations: object = ""
    conductance: object = ""
    transport: object = ""
    if solved:
        manifest = Path(row["directory"]) / "manifest.json"
        deviations = json.loads(manifest.read_text(encoding="utf-8"))["deviations"]["count"]
        conductance, transport = unbounded(
            float(currents["Na+"]) / BIAS_V,
            float(currents["Cl-"]) / BIAS_V,
            task.concentration_M,
            task.reservoir_nm,
        )
    return {
        "sweep": task.tag,
        "phase": task.phase,
        "scored": "",
        "concentration_M": task.concentration_M,
        "radius_nm": task.radius_nm,
        "thickness_nm": task.thickness_nm,
        "wall_charge_C_m2": float(values[CHARGE]),
        "size_scale": float(values.get(SCALE, 1.0)),
        "reservoir_nm": task.reservoir_nm,
        "maxh_nm": task.maxh_nm,
        "status": row["status"],
        "exit_code": row["exit_class"],
        "gate": " ".join(str(row["error"] or "").split())[:160],
        "current_A": found.get("current_A", ""),
        "current_Na_A": currents.get("Na+", ""),
        "current_Cl_A": currents.get("Cl-", ""),
        "conductance_S": found.get("conductance_S", ""),
        "transport_number": found.get("transport_number", ""),
        "eof_m3_s": found.get("eof_m3_s", ""),
        "conductance_unbounded_S": conductance,
        "transport_number_unbounded": transport,
        "route_agreement": row["route_agreement"] if solved else "",
        "warm_start": warm.get("status", ""),
        "seconds": round(float(row["seconds"]), 2),
        "deviations": deviations,
        "manifest": row["manifest"] or "",
        "nanopnp_commit": CODE_COMMIT,
    }


def _write(path: Path, rows: Sequence[dict[str, Any]]) -> None:
    partial = path.with_suffix(".partial")
    with partial.open("w", encoding="utf-8", newline="") as sink:
        writer = csv.DictWriter(sink, list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    partial.replace(path)


def _read(path: Path) -> list[dict[str, str]]:
    if not path.is_file():
        return []
    with path.open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def write_records(task: SweepTask, work: Path) -> None:
    """Write a finished sweep's records, and a ladder's bars beside them."""
    dataset = _dataset(task, work)
    rows = [_record(task, row) for row in dataset.get("rows", [])]
    if not rows:
        return
    (work / "records").mkdir(exist_ok=True)
    if task.ladder:
        _write(work / "records" / f"{task.tag}.bars.csv", ladder_bars(task, dataset))
    _write(work / "records" / f"{task.tag}.csv", rows)


def records_of(task: SweepTask, work: Path) -> list[dict[str, str]]:
    """Return a finished sweep's records, or none."""
    return _read(work / "records" / f"{task.tag}.csv")


def ladder_bars(task: SweepTask, dataset: dict[str, Any]) -> list[dict[str, Any]]:
    """Return mesh-error's bar on each observable at the ladder's strongest charge."""
    charge = min(task.charges_C_m2)
    rows = {int(row["index"]): row for row in dataset["rows"]}
    bars = []
    for quantity, limit in LIMITS.items():
        here = [
            found
            for found in dataset.get("mesh_error", [])
            if found["quantity"] == quantity
            and float(rows[int(found["line"][0])]["assignments"][CHARGE]) == charge
        ]
        value = bar = size = math.nan
        verdict = "missing"
        if here:
            value, bar = float(here[0]["value"]), float(here[0]["bar"])
            size = bar if quantity == "transport_number" else abs(bar / value)
            verdict = str(here[0]["verdict"])
        bars.append(
            {
                "sweep": task.tag,
                "quantity": quantity,
                "wall_charge_C_m2": charge,
                "value": value,
                "bar": bar,
                "bar_compared": size,
                "limit": limit,
                "verdict": verdict,
                "met": "yes" if size <= limit else "no",
            }
        )
    return bars


def pilot_report(work: Path) -> None:
    """Write what each pilot design moves by as its reservoir doubles, against the limits."""
    rows, missed = [], False
    for own, doubled in zip(*pilot_tasks(), strict=True):
        near, far = (
            next(
                row
                for row in records_of(task, work)
                if float(row["wall_charge_C_m2"]) == PILOT_CHARGE_C_M2
            )
            for task in (own, doubled)
        )
        for quantity in ("conductance_S", "transport_number", *PILOT_LIMITS):
            solved = near["status"] == far["status"] == "ok"
            a, b = (float(row[quantity]) if solved else math.nan for row in (near, far))
            moved = b - a if quantity.startswith("transport") else b / a - 1.0
            limit = PILOT_LIMITS.get(quantity)
            met = limit is None or abs(moved) <= limit
            missed |= not met
            rows.append(
                {
                    "radius_nm": own.radius_nm,
                    "thickness_nm": own.thickness_nm,
                    "reservoir_nm": own.reservoir_nm,
                    "quantity": quantity,
                    "value": a,
                    "at_twice_the_reservoir": b,
                    "moved": moved,
                    "limit": "" if limit is None else limit,
                    "met": "" if limit is None else ("yes" if met else "no"),
                }
            )
    _write(RESULTS / "pilot.csv", rows)
    for row in rows:
        log.info(
            "R %(radius_nm)g L %(thickness_nm)g %(quantity)s: %(moved)+.3e, limit %(limit)s, "
            "met %(met)s",
            row,
        )
    log.info("the pilot is %s", "MISSED: stop and report" if missed else "met")


def check_code() -> None:
    """Refuse unless the working copy's ``src/``, ``data/`` and ``uv.lock`` are Spike 2's.

    By their trees and not by the log's last commit, which a shallow clone cuts off.
    """

    def differ(*words: str) -> bool:
        paths = (":/src", ":/data", ":/uv.lock")
        done = subprocess.run(
            ["git", *words, "--", *paths], cwd=HERE, capture_output=True, text=True, check=True
        )
        return bool(done.stdout.strip())

    if differ("diff", "--name-only", CODE_COMMIT) or differ("status", "--porcelain"):
        raise ValueError(f"src/, data/ or uv.lock is not that of {CODE_COMMIT}.")


def collect(work: Path) -> None:
    """Write every record to ``results/``, the factorial's and the block's designs marked."""
    check_code()
    wanted = {"factorial": designs.factorial(), "block": designs.block()}
    records: list[dict[str, str]] = []
    for phase, tasks in (("factorial", factorial_tasks()), ("block", block_tasks())):
        scored = {
            (d.concentration_M, d.radius_nm, d.thickness_nm, d.charge_C_m2) for d in wanted[phase]
        }
        for task in tasks:
            again = replace(task, phase=f"{phase}-stones")
            repeated = records_of(again, work)
            for used, rows in ((not repeated, records_of(task, work)), (True, repeated)):
                for row in rows:
                    key = tuple(
                        float(row[name])
                        for name in (
                            "concentration_M",
                            "radius_nm",
                            "thickness_nm",
                            "wall_charge_C_m2",
                        )
                    )
                    # A sweep repeated with more steps takes the first one's place.
                    named = phase if used else f"{phase}-superseded"
                    mark = "yes" if used and key in scored else "no"
                    records.append({**row, "phase": named, "scored": mark})
    for task in (*pilot_tasks()[1], *ladder_tasks()):
        records += [{**row, "scored": "no"} for row in records_of(task, work)]
    _write(RESULTS / "reference.csv", records)
    bars = [
        row for task in ladder_tasks() for row in _read(work / "records" / f"{task.tag}.bars.csv")
    ]
    if bars:
        _write(RESULTS / "ladders.csv", bars)
    (RESULTS / "core-hours.jsonl").write_bytes((work / "core-hours.jsonl").read_bytes())
    solved = sum(row["scored"] == "yes" and row["status"] == "ok" for row in records)
    log.info(
        "wrote %d solves, %d of them scored designs that solved; core-hours %.2f",
        len(records),
        solved,
        core_hours(work),
    )


def restore(work: Path) -> None:
    """Write ``--work``'s records again from ``results/``, where the machine has lost them."""
    (work / "records").mkdir(exist_ok=True)
    kept: dict[str, list[dict[str, str]]] = {}
    for row in _read(RESULTS / "reference.csv"):
        kept.setdefault(row["sweep"], []).append(row)
    for tag, rows in kept.items():
        _write(work / "records" / f"{tag}.csv", rows)
    bars: dict[str, list[dict[str, str]]] = {}
    for row in _read(RESULTS / "ladders.csv"):
        bars.setdefault(row["sweep"], []).append(row)
    for tag, rows in bars.items():
        _write(work / "records" / f"{tag}.bars.csv", rows)
    if (RESULTS / "core-hours.jsonl").is_file() and not (work / "core-hours.jsonl").is_file():
        text = (RESULTS / "core-hours.jsonl").read_text(encoding="utf-8")
        (work / "core-hours.jsonl").write_text(text, encoding="utf-8")
    log.info("restored %d sweeps; core-hours %.2f", len(kept), core_hours(work))


# --- the seams at the mouths ------------------------------------------------------------------

# Two pores whose upper seam CylinderPore.name_edges does name an electrode: R, L and R_res.
FAULTY_NM = ((1.95, 6.0, 20.0), (2.0, 6.2, 20.0))


def seams_named_electrode(radius_nm: float, thickness_nm: float, reservoir_nm: float) -> list[str]:
    """Return the names of the seams across the lumen's ends that say ``cis`` or ``trans``."""
    pore = CylinderPore(
        pore_radius_nm=radius_nm,
        membrane_thickness_nm=thickness_nm,
        reservoir_radius_nm=reservoir_nm,
    )
    return [
        str(edge.name)
        for edge in pore.shape().edges
        if edge.name in ("cis", "trans")
        and edge.center[0] < radius_nm - 1e-6
        and abs(abs(edge.center[1]) - thickness_nm / 2.0) < 1e-6
    ]


def seam_length_nm(mesh: Path) -> float:
    """Return the length of a stored mesh's ``interface`` boundary, twice the radius if whole."""
    data = adapter.read(mesh)
    ends = data.vertices[data.edges[data.edge_group == data.boundaries.index("interface")]]
    return float(np.linalg.norm(ends[:, 1] - ends[:, 0], axis=1).sum())


def check_mouths(work: Path) -> None:
    """Check that no geometry of the spike has an electrode across a mouth, nor any mesh so far."""
    lines = []
    for geometry in FAULTY_NM:
        named = seams_named_electrode(*geometry)
        lines.append(f"control   R, L, R_res = {geometry} nm: {named or 'not found'}")
        if not named:
            raise ValueError(f"The check misses the known fault at {geometry}.")
    faulty = []
    groups = (
        ("factorial", factorial_tasks()),
        ("pilot at twice the reservoir", pilot_tasks()[1]),
        ("block and its ladders", [*block_tasks(), *ladder_tasks()]),
    )
    for title, tasks in groups:
        geometries = {task.geometry: task for task in tasks}
        hit = [geometry for geometry in geometries if seams_named_electrode(*geometry)]
        lines.append(f"geometry  {title}: {len(geometries)} distinct, {len(hit)} faulty: {hit}")
        faulty += [geometries[geometry] for geometry in hit]
    for task in faulty:
        # The brief's repair: 0.01 nm at a time, at most five, each at its own reservoir.
        for step in range(1, 6):
            raised = replace(task, thickness_nm=round(task.thickness_nm + 0.01 * step, 2))
            sound = not seams_named_electrode(*raised.geometry)
            lines.append(
                f"raised    {task.tag}: L of {raised.thickness_nm} nm is "
                f"{'sound' if sound else 'faulty'}"
            )
            if sound:
                break

    meshes: dict[str, tuple[float, float, float]] = {}
    runs = 0
    for manifest in sorted((work / "store" / "runs").glob("*/manifest.json")):
        inputs = json.loads(manifest.read_text(encoding="utf-8"))["inputs"]["artefacts"]
        case = yaml.safe_load((manifest.parent / "case.yaml").read_text(encoding="utf-8"))
        shape = case["geometry"]
        meshes[inputs["mesh"]["hash"]] = (
            float(shape["pore"]["radius_nm"]),
            float(shape["membrane"]["thickness_nm"]),
            float(shape["reservoir"]["radius_nm"]),
        )
        runs += 1
    worst, broken = 0.0, []
    for name, geometry in meshes.items():
        (path,) = (work / "store" / "artefacts").glob(f"nanopnp-mesh-*/{name[:2]}/{name}/mesh.msh")
        departure = abs(seam_length_nm(path) / (2.0 * geometry[0]) - 1.0)
        worst = max(worst, departure)
        if departure > 1e-6:
            broken.append(geometry)
    lines.append(
        f"mesh      {len(meshes)} meshes behind {runs} solves, {len(broken)} whose seams are not "
        f"2 R long: {broken}; largest departure {worst:.1e}"
    )
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "mouth-checks.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    for line in lines:
        log.info(line)


def main() -> None:
    """Run the command named on the command line."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=COMMANDS)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--match", default="", help="run only the tags this pattern finds")
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--budget", type=float, default=BUDGET_CORE_HOURS, help="core-hours")
    options = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    work = options.work.resolve()
    work.mkdir(parents=True, exist_ok=True)

    def run(tasks: Iterable[SweepTask], workers: int = options.workers) -> None:
        chosen = [task for task in tasks if re.search(options.match, task.tag)]
        run_all(chosen, work, workers, options.budget)

    if options.command == "mouths":
        check_mouths(work)
    elif options.command == "pilot":
        own, doubled = pilot_tasks()
        run([*own, *doubled])
    elif options.command == "pilot-report":
        pilot_report(work)
    elif options.command == "factorial":
        run(factorial_tasks())
        run(repair_tasks(factorial_tasks(), work))
    elif options.command == "block":
        run(block_tasks())
        run(repair_tasks(block_tasks(), work))
    elif options.command == "ladders":
        run(ladder_tasks(), workers=1)
    elif options.command == "collect":
        collect(work)
    else:
        restore(work)


if __name__ == "__main__":
    main()
