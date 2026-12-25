"""The 2D ePNP-NS reference of Spike 2: the pilot, the factorial and their collection.

Every solve goes through the public interface: ``nanopnp.Case`` writes the base case, and the
``nanopnp sweep`` command plans, runs and collects each sweep on one thread. Run from the
repository's root::

    uv run python <folder>/reference.py pilot-base --phase pilot --work <scratch>
    uv run python <folder>/reference.py pilot-checks --phase pilot --work <scratch>
    uv run python <folder>/reference.py pilot-report --phase pilot --work <scratch>
    (the same three with --phase refined, after the one refinement)
    uv run python <folder>/reference.py factorial --work <scratch>
    uv run python <folder>/reference.py mouths --work <scratch>
    uv run python <folder>/reference.py collect --work <scratch>

``--work`` holds the store, the sweeps and the log of core-hours, outside the repository. A
command run again takes finished members from the store.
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

import numpy as np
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

# The design set of the brief.
CONCENTRATIONS_M = (0.01, 0.03, 0.1, 0.3, 1.0)
RADII_NM = (0.5, 0.75, 1.0, 2.0, 3.5, 5.0)
THICKNESSES_NM = (4.0, 6.0, 12.0)
CHARGES_C_M2 = (-0.1, -0.03, -0.01, 0.0, 0.03)
STEPPING_STONES_C_M2 = (-0.02, -0.04, -0.055, -0.07, -0.085)
NARROW_NM = 1.0
BIAS_V = 0.05
PARAMETERS = "willems2020_nacl"

# The one refinement the brief allows, for the whole set. The pilot's strongly charged pores at
# low salt move G by up to 1.97 % as the reservoir doubles. What a reservoir cuts off falls as
# its inverse radius, so three times the rule's radius leaves about 0.66 % of the limit's 1 %,
# where twice it would leave 0.98 %.
REFINEMENT = 3.0
# The brief's R_res / 20 is then 32 nm at the widest pore, and the elements it leaves in the 4 nm
# membrane fail the mesh quality gate, as do those of R_res / 30. Every mesh passes at / 40.
REFINED_SHARE = 40.0

# mesh-error's own ladder: size_scale divided by 1.5, 2.25 and 3.375.
LADDER = (1.0, 1.0 / 1.5, 1.0 / 2.25, 1.0 / 3.375)

THREADS = {"OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "MKL_NUM_THREADS": "1"}

PHASES = ("pilot", "refined")
COMMANDS = ("pilot-base", "pilot-checks", "pilot-report", "factorial", "mouths", "collect")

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
    size_scale: float = 1.0
    ladder: tuple[float, ...] = ()
    reservoir_factor: float = 1.0

    @property
    def reservoir_nm(self) -> float:
        """Return the reservoir's radius that sets the element size: the rule's, refined or not."""
        rule = reservoir_radius_nm(self.concentration_M, self.radius_nm, self.thickness_nm)
        return rule if self.phase == "pilot" else REFINEMENT * rule

    @property
    def maxh_nm(self) -> float:
        """Return the far element size: the brief's rule, and half of it on the refined radius."""
        share = 20.0 if self.phase == "pilot" else REFINED_SHARE
        return max(4.0, self.reservoir_nm / share)

    @property
    def tag(self) -> str:
        """Name the sweep's directory."""
        parts = [
            self.phase,
            f"c{self.concentration_M:g}",
            f"R{self.radius_nm:g}",
            f"L{self.thickness_nm:g}",
        ]
        if self.size_scale != 1.0:
            parts.append(f"s{self.size_scale:.4g}")
        if self.ladder:
            parts.append("ladder")
        if self.reservoir_factor != 1.0:
            parts.append(f"res{self.reservoir_factor:g}")
        if len(self.charges_C_m2) == 1:
            parts.append(f"q{self.charges_C_m2[0]:g}")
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


def reservoir_radius_nm(concentration_M: float, radius_nm: float, thickness_nm: float) -> float:
    """Return the reservoir's radius of the brief."""
    pore = thickness_nm / (math.pi * radius_nm**2) + 1.0 / (2.0 * radius_nm)
    return max(20.0, 10.0 * debye_length_nm(concentration_M), 100.0 / (math.pi * pore))


def base_case(task: SweepTask) -> Case:
    """Return the sweep's base case, on the validated model with every correction on."""
    case = Case.cylinder(
        concentration_M=task.concentration_M,
        bias_V=BIAS_V,
        pore_radius_nm=task.radius_nm,
        membrane_thickness_nm=task.thickness_nm,
        reservoir_radius_nm=round(task.reservoir_nm * task.reservoir_factor, 3),
        parameters=PARAMETERS,
        # The doubled reservoir keeps the element size, so that it alone moves.
        maxh_nm=round(task.maxh_nm, 3),
        wall_h_nm="auto",
        name=task.tag,
    )
    return case if task.size_scale == 1.0 else case.with_(size_scale=task.size_scale)


def _charge_axis(charges: Sequence[float]) -> dict[str, Any]:
    ordered = sorted(charges)
    origin = min(range(len(ordered)), key=lambda index: abs(ordered[index]))
    return {"name": "charge", "path": CHARGE, "values": ordered, "origin": origin}


def run_task(task: SweepTask, work: Path) -> dict[str, Any]:
    """Plan and run one sweep on one thread, log its cost, and return the log's record."""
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
    store = str(work / "store")
    plan = directory / "run"
    if task.ladder and len(task.charges_C_m2) == 1:
        # The command itself; its ladder is the sweep's below.
        case = base_case(task).with_({CHARGE: task.charges_C_m2[0]})
        (directory / "base.case.yaml").write_text(case.dumps(), encoding="utf-8")
        commands = [["mesh-error", str(directory / "base.case.yaml"), "--json"]]
    else:
        commands = [
            ["sweep", "plan", str(directory / "sweep.yaml"), "--directory", str(plan)],
            ["sweep", "run", str(plan / "plan.json"), "--workers", "1", "--csv"],
        ]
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
    with (work / "core-hours.jsonl").open("a", encoding="utf-8") as sink:
        sink.write(json.dumps(record) + "\n")
    return record


def run_all(tasks: Iterable[SweepTask], work: Path, workers: int) -> None:
    """Run the sweeps, at most ``workers`` at once, in the order given."""
    # One process per sweep, so that each worker's count of its children's time is its own.
    with ProcessPoolExecutor(workers) as pool:
        futures = {pool.submit(run_task, task, work): task for task in tasks}
        for future in as_completed(futures):
            record = future.result()
            log.info(
                "%s: exits %s, %.0f s wall, %.0f s CPU",
                record["tag"],
                record["exit_codes"],
                record["wall_s"],
                record["cpu_s"],
            )
    log.info("core-hours so far: %.2f", core_hours(work))


def core_hours(work: Path) -> float:
    """Return the processor time of every sweep, each on one thread, in hours."""
    path = work / "core-hours.jsonl"
    if not path.is_file():
        return 0.0
    lines = path.read_text(encoding="utf-8").splitlines()
    return sum(float(json.loads(line)["cpu_s"]) for line in lines) / 3600.0


def _stones(radius_nm: float) -> tuple[float, ...]:
    return STEPPING_STONES_C_M2 if radius_nm <= NARROW_NM else ()


# The pilot's twelve designs: the corners at -0.1 C/m2, and at 0.1 M and 6 nm the two middle
# radii at the two middle charges that carry a flow.
CORNERS = tuple(
    (concentration, radius, thickness, -0.1)
    for concentration in (0.01, 1.0)
    for radius in (0.5, 5.0)
    for thickness in (4.0, 12.0)
)
CENTRE = tuple((0.1, radius, 6.0, charge) for radius in (1.0, 2.0) for charge in (-0.01, -0.03))


def pilot_base_tasks(phase: str) -> list[SweepTask]:
    """Return the pilot's solves on the case's own mesh and reservoir, charge swept outwards."""
    tasks = []
    for concentration, radius, thickness, _ in (*CORNERS, CENTRE[0], CENTRE[2]):
        charges = tuple(q for q in (*CHARGES_C_M2, *_stones(radius)) if q <= 0.0)
        tasks.append(SweepTask(phase, concentration, radius, thickness, charges))
    return tasks


def pilot_check_tasks(phase: str) -> list[SweepTask]:
    """Return each pilot design's mesh-error ladder and its solve at twice the reservoir.

    ``mesh-error`` starts cold, so a narrow corner repeats its charge sweep on each of the
    ladder's meshes; the collector then writes ``mesh-error``'s own estimate at each charge.
    """
    tasks = []
    for concentration, radius, thickness, charge in (*CORNERS, *CENTRE):
        # The centre's two charges share the sweep that ends at the larger.
        end = -0.1 if charge == -0.1 else -0.03
        swept = tuple(q for q in (*CHARGES_C_M2, *_stones(radius)) if end <= q <= 0.0)
        narrow_corner = radius <= NARROW_NM and charge == -0.1
        ladder = swept if narrow_corner else (charge,)
        for charges, extra in ((ladder, {"ladder": LADDER}), (swept, {"reservoir_factor": 2.0})):
            task = SweepTask(phase, concentration, radius, thickness, charges, **extra)
            if task not in tasks:
                tasks.append(task)
    return tasks


# --- the pilot's verdict ----------------------------------------------------------------------

# The brief's limits: a relative change of G and of Q, an absolute one of t+.
LIMITS = {"conductance_S": 0.01, "transport_number": 0.005, "eof_m3_s": 0.03}


def _dataset(task: SweepTask, work: Path) -> dict[str, Any]:
    directory = work / "sweeps" / task.tag
    path = directory / "run" / "dataset.json"
    if task.ladder and len(task.charges_C_m2) == 1:
        # mesh-error keeps its sweep in the store, one directory per case.
        found = sorted((work / "store" / "sweeps").glob(f"{task.tag}-*/dataset.json"))
        if len(found) != 1:
            return {}
        path = found[0]
    if not path.is_file():
        return {}
    return dict(decode_floats(json.loads(path.read_text(encoding="utf-8"))))


def _charge_of(row: dict[str, Any], task: SweepTask) -> float:
    return float(row["assignments"].get(CHARGE, task.charges_C_m2[0]))


def _change(quantity: str, change: float, value: float) -> float:
    return abs(change) if quantity == "transport_number" else abs(change / value)


def pilot_report(work: Path, phase: str) -> None:
    """Log each pilot design's mesh-error bar and reservoir change against the limits."""
    checks = pilot_check_tasks(phase)
    for concentration, radius, thickness, charge in (*CORNERS, *CENTRE):
        here = [
            task
            for task in checks
            if (task.concentration_M, task.radius_nm, task.thickness_nm)
            == (concentration, radius, thickness)
        ]
        ladder = next(t for t in here if t.ladder and charge in t.charges_C_m2)
        doubled = next(t for t in here if t.reservoir_factor != 1.0)
        found = _dataset(ladder, work)
        rows = {int(row["index"]): row for row in found.get("rows", [])}
        far = {_charge_of(row, doubled): row for row in _dataset(doubled, work).get("rows", [])}
        shown = []
        for quantity, limit in LIMITS.items():
            bar = "missing"
            value = math.nan
            for estimate in found.get("mesh_error", []):
                if (
                    estimate["quantity"] == quantity
                    and _charge_of(rows[int(estimate["line"][0])], ladder) == charge
                ):
                    value = float(estimate["value"])
                    size = _change(quantity, float(estimate["bar"]), value)
                    spread = _change(quantity, float(estimate["estimate"]), value)
                    mark = "" if size <= limit else " MISS"
                    bar = f"{size:.2e} (estimate {spread:.2e}, {estimate['verdict']}){mark}"
            moved = "missing"
            row = far.get(charge)
            if row is not None and row["status"] == "ok":
                size = _change(quantity, float(row["quantities"][quantity]) - value, value)
                moved = f"{size:.2e}{'' if size <= limit else ' MISS'}"
            shown.append(f"{quantity} {value:.4g}: bar {bar}, reservoir {moved}")
        log.info("c %g R %g L %g q %g", concentration, radius, thickness, charge)
        for line in (*shown, *found.get("mesh_error_notes", [])):
            log.info("    %s", line)
    log.info("core-hours so far: %.2f", core_hours(work))


# --- the factorial ----------------------------------------------------------------------------


def factorial_tasks() -> list[SweepTask]:
    """Return the factorial's sweeps, the narrow pores' with the stepping stones."""
    return [
        SweepTask("factorial", c, radius, thickness, (*CHARGES_C_M2, *_stones(radius)))
        for c in CONCENTRATIONS_M
        for radius in RADII_NM
        for thickness in THICKNESSES_NM
    ]


def _rows(task: SweepTask, work: Path) -> list[dict[str, Any]]:
    return list(_dataset(task, work).get("rows", []))


def repair_tasks(work: Path) -> list[SweepTask]:
    """Return the wider pores' sweeps that aborted, with the stepping stones added."""
    tasks = []
    for task in factorial_tasks():
        rows = _rows(task, work)
        aborted = any(row["status"] != "ok" for row in rows)
        if aborted and task.radius_nm > NARROW_NM:
            charges = (*CHARGES_C_M2, *STEPPING_STONES_C_M2)
            tasks.append(replace(task, phase="factorial-stones", charges_C_m2=charges))
    return tasks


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
    """Check that no geometry or mesh of the spike has an electrode across a mouth."""
    lines = []
    for geometry in FAULTY_NM:
        found = seams_named_electrode(*geometry)
        lines.append(f"control   R, L, R_res = {geometry} nm: {found or 'not found'}")
        if not found:
            raise ValueError(f"The check misses the known fault at {geometry}.")
    tasks = [*factorial_tasks()]
    for phase in PHASES:
        tasks += [*pilot_base_tasks(phase), *pilot_check_tasks(phase)]
    geometries = sorted(
        {
            (t.radius_nm, t.thickness_nm, round(t.reservoir_nm * t.reservoir_factor, 3))
            for t in tasks
        }
    )
    hit = [geometry for geometry in geometries if seams_named_electrode(*geometry)]
    lines.append(f"geometry  {len(geometries)} distinct R, L and R_res, {len(hit)} faulty: {hit}")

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


# --- the collection ---------------------------------------------------------------------------


def _record(
    task: SweepTask, row: dict[str, Any], work: Path, commit: str, *, scored: bool
) -> dict[str, Any]:
    values = dict(row["assignments"])
    charge = float(values.get(CHARGE, task.charges_C_m2[0]))
    scale = float(values.get(SCALE, task.size_scale))
    solved = row["status"] == "ok"
    found = dict(row["quantities"] or {}) if solved else {}
    currents = dict(found.get("currents_A") or {})
    warm = dict(row["warm_start"] or {})
    error = " ".join(str(row["error"] or "").split())
    deviations: object = ""
    if solved:
        manifest = json.loads(
            (Path(row["directory"]) / "manifest.json").read_text(encoding="utf-8")
        )
        deviations = manifest["deviations"]["count"]
    return {
        "phase": task.phase,
        "scored": "yes" if scored else "no",
        "concentration_M": task.concentration_M,
        "radius_nm": task.radius_nm,
        "thickness_nm": task.thickness_nm,
        "wall_charge_C_m2": charge,
        "size_scale": scale,
        "reservoir_nm": round(task.reservoir_nm * task.reservoir_factor, 3),
        "maxh_nm": round(task.maxh_nm, 3),
        "status": row["status"],
        "exit_code": row["exit_class"],
        "gate": error[:160],
        "current_A": found.get("current_A", ""),
        "current_Na_A": currents.get("Na+", ""),
        "current_Cl_A": currents.get("Cl-", ""),
        "conductance_S": found.get("conductance_S", ""),
        "transport_number": found.get("transport_number", ""),
        "eof_m3_s": found.get("eof_m3_s", ""),
        "route_agreement": row["route_agreement"] if solved else "",
        "warm_start": warm.get("status", ""),
        "seconds": round(float(row["seconds"]), 2),
        "deviations": deviations,
        "manifest": row["manifest"] or "",
        "nanopnp_commit": commit,
    }


def collect(work: Path) -> None:
    """Write every solve of the pilot and the factorial to ``results/reference.csv``."""
    commit = subprocess.run(
        ["git", "log", "-1", "--format=%H", "--", ":/src", ":/data", ":/uv.lock"],
        cwd=HERE,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    repaired = {
        (t.concentration_M, t.radius_nm, t.thickness_nm): t
        for t in repair_tasks(work)
        if _rows(t, work)
    }
    records = []
    for task in factorial_tasks():
        # A sweep repeated with the stepping stones takes the first one's place.
        used = repaired.get((task.concentration_M, task.radius_nm, task.thickness_nm), task)
        for row in _rows(used, work):
            charge = float(row["assignments"][CHARGE])
            record = _record(used, row, work, commit, scored=charge in CHARGES_C_M2)
            records.append({**record, "phase": "factorial"})
    pilots = [
        task for phase in PHASES for task in (*pilot_base_tasks(phase), *pilot_check_tasks(phase))
    ]
    for task in pilots:
        for row in _rows(task, work):
            records.append(_record(task, row, work, commit, scored=False))
    RESULTS.mkdir(exist_ok=True)
    with (RESULTS / "reference.csv").open("w", encoding="utf-8", newline="") as sink:
        writer = csv.DictWriter(sink, list(records[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)
    log.info("wrote %d solves; core-hours %.2f", len(records), core_hours(work))


def main() -> None:
    """Run the command named on the command line."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=COMMANDS)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--phase", choices=PHASES, default=PHASES[0], help="which pilot")
    parser.add_argument("--match", default="", help="run only the tags this pattern finds")
    parser.add_argument("--without", default="", help="leave out the tags this pattern finds")
    parser.add_argument("--workers", type=int, default=4)
    options = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    work = options.work.resolve()
    work.mkdir(parents=True, exist_ok=True)

    def chosen(tasks: list[SweepTask]) -> list[SweepTask]:
        out = options.without
        return [
            task
            for task in tasks
            if re.search(options.match, task.tag) and not (out and re.search(out, task.tag))
        ]

    if options.command == "pilot-base":
        run_all(chosen(pilot_base_tasks(options.phase)), work, options.workers)
    elif options.command == "pilot-checks":
        run_all(chosen(pilot_check_tasks(options.phase)), work, options.workers)
    elif options.command == "pilot-report":
        pilot_report(work, options.phase)
    elif options.command == "factorial":
        run_all(factorial_tasks(), work, options.workers)
        run_all(repair_tasks(work), work, options.workers)
    elif options.command == "mouths":
        check_mouths(work)
    else:
        collect(work)


if __name__ == "__main__":
    main()
