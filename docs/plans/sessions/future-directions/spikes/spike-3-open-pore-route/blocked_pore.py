"""The case of Spike 3: the pore with and without a sphere, its solves and their record."""

from __future__ import annotations

import argparse
import csv
import json
import logging
import multiprocessing
import subprocess
import time
from collections.abc import Callable, Iterable, Sequence
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import netgen.occ as occ
import ngsolve as ngs

from nanopnp.core.constants import ELEMENTARY_CHARGE
from nanopnp.core.errors import NanopnpError
from nanopnp.core.threads import pinned_threads
from nanopnp.geometry.analyte import ANALYTE_DOMAIN, NM3_PER_M3, SphereBody
from nanopnp.geometry.pore import CylinderPore
from nanopnp.mesh.adapter import from_ngsolve
from nanopnp.mesh.primitives import CoupledBoundaries
from nanopnp.mesh.quality import check_quality
from nanopnp.mesh.sizing import GRADING, size_wall
from nanopnp.numerics.measures import AXISYMMETRIC
from nanopnp.physics.distance import wall_distance
from nanopnp.physics.interface import ModelSolution
from nanopnp.post import forces, qoi
from nanopnp.post.indicator import axial_indicator, lumen_band
from nanopnp.solve.continuation import LadderResult, default_ladder, run_ladder

logger = logging.getLogger(__name__)

FOLDER = Path(__file__).resolve().parent
RESULTS = FOLDER / "results"

# The brief's table, "The case".
PORE_RADIUS_NM = 4.5
MEMBRANE_THICKNESS_NM = 13.0
HALF_LENGTH_NM = 0.5 * MEMBRANE_THICKNESS_NM
RESERVOIR_RADIUS_NM = 30.0
CONCENTRATION_M = 0.3
SURFACE_CHARGE_C_M2 = -0.02
CORRECTIONS = "willems2020_nacl"
# PHY-20's membrane; the analyte's value is that of tests/tier2/physics/test_force_convergence.py.
MEMBRANE_PERMITTIVITY = 3.2
ANALYTE_PERMITTIVITY = 20.0

RATIOS = (0.1, 0.2, 0.3, 0.5, 0.7)
POSITIONS_NM = (
    -14.0,
    -10.0,
    -7.5,
    -6.5,
    -5.5,
    -4.0,
    -2.0,
    0.0,
    2.0,
    4.0,
    5.5,
    6.5,
    7.5,
    10.0,
    14.0,
)

# ``NUM-28``'s extension: the shell of each ratio, in nm from the body, which the pilot settles.
SHELLS_NM: dict[float, tuple[float, float]] = {
    0.1: (0.25, 2.0),
    0.2: (0.25, 2.0),
    0.3: (0.25, 2.0),
    0.5: (0.25, 1.6),
    0.7: (0.26, 1.05),
}

# The shells the pilot also tries, and that repair an extraction which refuses the first.
OTHER_SHELLS_NM: dict[float, tuple[tuple[float, float], ...]] = {
    0.1: ((0.2, 1.5), (0.3, 2.5)),
    0.2: ((0.2, 1.5), (0.3, 2.5)),
    0.3: ((0.2, 1.5), (0.3, 2.5)),
    0.5: ((0.2, 1.2), (0.3, 1.9)),
    0.7: ((0.2, 1.0), (0.26, 1.2)),
}


@dataclass(frozen=True)
class Condition:
    """One bias and one analyte charge."""

    bias_V: float
    charge_e: float

    @property
    def label(self) -> str:
        charge = f"{self.charge_e:+.0f}" if self.charge_e else "0"
        return f"{self.bias_V * 1e3:+.0f} mV, {charge} e"


CONDITIONS = (
    Condition(0.05, 0.0),
    Condition(0.05, -4.0),
    Condition(0.05, -8.0),
    Condition(0.025, -4.0),
    Condition(0.1, -4.0),
)
BIASES_V = (0.025, 0.05, 0.1)


def conditions_at(ratio: float) -> tuple[Condition, ...]:
    """Return the conditions the brief poses at ``ratio``: -8 e is left out at 0.1."""
    if ratio == 0.1:
        return tuple(each for each in CONDITIONS if each.charge_e != -8.0)
    return CONDITIONS


@dataclass(frozen=True)
class MeshSizes:
    """The three element sizes of a mesh, in nm: in the far field, at the wall and on the sphere."""

    maxh_nm: float
    wall_h_nm: float
    analyte_h_nm: float

    def halved(self) -> MeshSizes:
        return MeshSizes(0.5 * self.maxh_nm, 0.5 * self.wall_h_nm, 0.5 * self.analyte_h_nm)


# The pilot's choice, one for every solve of the spike (``pilot.py``).
BASE_MESH = MeshSizes(maxh_nm=3.0, wall_h_nm=0.12, analyte_h_nm=0.03)


def sphere_mesh(
    sizes: MeshSizes,
    *,
    body: SphereBody | None = None,
    reservoir_radius_nm: float = RESERVOIR_RADIUS_NM,
) -> ngs.Mesh:
    """Return the gated mesh of the pore, open or with ``body`` anywhere on its axis.

    The lumen and both reservoirs are one ``electrolyte`` face, from which the body is taken.
    """
    pore = CylinderPore(PORE_RADIUS_NM, MEMBRANE_THICKNESS_NM, reservoir_radius_nm)
    lumen, membrane, cis, trans = pore.faces()
    fluid = lumen + cis + trans
    parts = [fluid, membrane]
    if body is not None:
        solid = body.face(maxh_nm=sizes.analyte_h_nm)
        fluid = fluid - solid
        parts = [fluid, solid, membrane]
    fluid.name = "electrolyte"
    shape = occ.Glue(parts)
    pore.name_edges(shape)
    size_wall(shape, sizes.wall_h_nm)
    geometry = occ.OCCGeometry(shape, dim=2)
    mesh = ngs.Mesh(geometry.GenerateMesh(maxh=sizes.maxh_nm, grading=GRADING))
    check_quality(from_ngsolve(mesh), where="the spike's pore")
    return mesh


def meshed_volume_nm3(mesh: ngs.Mesh, domain: str = ANALYTE_DOMAIN) -> float:
    """Return the revolved volume of a domain as the mesh holds it, in nm^3."""
    area = AXISYMMETRIC.integrate(ngs.CF(1.0), mesh, definedon=mesh.Materials(domain))
    return AXISYMMETRIC.azimuthal_factor * area


def smeared_charge_C_m3(mesh: ngs.Mesh, charge_e: float) -> float:
    """Return the density that puts exactly ``charge_e`` on the sphere as the mesh holds it."""
    return charge_e * ELEMENTARY_CHARGE * NM3_PER_M3 / meshed_volume_nm3(mesh)


@dataclass(frozen=True)
class Solved:
    """One converged ladder and the fields its extraction needs."""

    mesh: ngs.Mesh
    distance_nm: ngs.GridFunction
    ladder: LadderResult

    @property
    def solution(self) -> ModelSolution:
        return self.ladder.solution


def solve(mesh: ngs.Mesh, condition: Condition) -> Solved:
    """Solve ``epnp-ns`` with every correction on, under the default ladder."""
    blocked = ANALYTE_DOMAIN in mesh.GetMaterials()
    permittivities = {"membrane": MEMBRANE_PERMITTIVITY}
    if blocked:
        permittivities[ANALYTE_DOMAIN] = ANALYTE_PERMITTIVITY
    charge: dict[str, Any] = {}
    if condition.charge_e != 0.0:
        charge = {
            "fixed_charge_C_m3": smeared_charge_C_m3(mesh, condition.charge_e),
            "fixed_charge_domain": ANALYTE_DOMAIN,
        }
    # PHY-02: the distance is to the pore's wall alone; the sphere is no source of it.
    distance = wall_distance(mesh, "wall", order=AXISYMMETRIC.element_order)
    ladder = run_ladder(
        default_ladder(
            mesh,
            concentration_M=CONCENTRATION_M,
            bias_V=condition.bias_V,
            corrections=CORRECTIONS,
            surface_charge_C_m2=SURFACE_CHARGE_C_M2,
            wall_distance_nm=distance,
            solid_permittivities=permittivities,
            boundaries=CoupledBoundaries(
                velocity="wall|membrane|analyte" if blocked else "wall|membrane"
            ),
            **charge,
        )
    )
    return Solved(mesh=mesh, distance_nm=distance, ladder=ladder)


def quantities(solved: Solved, bias_V: float) -> qoi.QuantitiesOfInterest:
    """Return the current and the flow rate, the current by both of its routes."""
    lower_nm, upper_nm = lumen_band(
        CylinderPore(PORE_RADIUS_NM, MEMBRANE_THICKNESS_NM, RESERVOIR_RADIUS_NM)
    )
    indicator = axial_indicator(solved.mesh, lower_nm=lower_nm, upper_nm=upper_nm)
    return qoi.extract(
        solved.solution,
        AXISYMMETRIC,
        indicator,
        bias_V=bias_V,
        wall_distance_nm=solved.distance_nm,
    )


def analyte_forces(solved: Solved, shell_nm: tuple[float, float]) -> forces.AnalyteForces:
    """Return the force on the sphere by the domain route, checked against the other two."""
    extension = forces.axial_extension(solved.mesh, inner_nm=shell_nm[0], outer_nm=shell_nm[1])
    return forces.extract(
        solved.solution,
        AXISYMMETRIC,
        extension,
        wall_distance_nm=solved.distance_nm,
        data=from_ngsolve(solved.mesh),
        check_routes=True,
    )


@dataclass(frozen=True)
class Task:
    """One blocked-pore solve, or an open-pore one where ``ratio`` is 0."""

    ratio: float
    z_nm: float
    bias_V: float
    charge_e: float
    sizes: MeshSizes = BASE_MESH
    reservoir_radius_nm: float = RESERVOIR_RADIUS_NM
    note: str = ""

    @property
    def radius_nm(self) -> float:
        return self.ratio * PORE_RADIUS_NM


def _force_record(solved: Solved, ratio: float) -> dict[str, Any]:
    """Return the force's record from the first shell that extracts it."""
    refused = ""
    for shell in (SHELLS_NM[ratio], *OTHER_SHELLS_NM[ratio]):
        try:
            measured = analyte_forces(solved, shell)
        except NanopnpError as error:
            refused = f"{type(error).__name__}: {' '.join(str(error).split())[:400]}"
            continue
        assert measured.agreement is not None
        return {
            "shell_inner_nm": shell[0],
            "shell_outer_nm": shell[1],
            "F_em_pN": measured.forces.em_N * 1e12,
            "F_hd_pN": measured.forces.hd_N * 1e12,
            "F_pN": measured.total_N * 1e12,
            "F_surface_pN": measured.agreement.surface.total_N * 1e12,
            "F_routes_pN": measured.agreement.total_difference_N * 1e12,
            "F_hd_reaction_pN": (measured.agreement.reaction_hd_N or 0.0) * 1e12,
        }
    return {"status": "extraction refused", "detail": refused}


def run_task(task: Task) -> dict[str, Any]:
    """Solve one task and return its flat record; a gate's abort is recorded by its name."""
    if pinned_threads() != 1:
        raise RuntimeError("Set OMP_NUM_THREADS, OPENBLAS_NUM_THREADS and MKL_NUM_THREADS to 1.")
    ngs.SetNumThreads(1)
    wall, cpu = time.perf_counter(), time.process_time()
    record: dict[str, Any] = {
        "note": task.note,
        "ratio": task.ratio,
        "radius_nm": task.radius_nm,
        "z_nm": task.z_nm,
        "bias_mV": task.bias_V * 1e3,
        "charge_e": task.charge_e,
        "maxh_nm": task.sizes.maxh_nm,
        "wall_h_nm": task.sizes.wall_h_nm,
        "analyte_h_nm": task.sizes.analyte_h_nm,
        "reservoir_nm": task.reservoir_radius_nm,
        "status": "ok",
        "detail": "",
    }
    try:
        body = SphereBody(task.radius_nm, task.z_nm) if task.ratio else None
        mesh = sphere_mesh(task.sizes, body=body, reservoir_radius_nm=task.reservoir_radius_nm)
        solved = solve(mesh, Condition(task.bias_V, task.charge_e))
        found = quantities(solved, task.bias_V)
        assert found.agreement is not None and found.eof_m3_s is not None
        record |= {
            "elements": mesh.ne,
            "dofs": solved.solution.space.ndof,
            "newton": solved.ladder.iterations,
            "stabilisation": solved.ladder.stabilisation,
            "current_pA": found.current_A * 1e12,
            "eof_nm3_ns": found.eof_m3_s * 1e18,
            "current_routes_rel": found.agreement.relative_difference,
        }
        if body is not None:
            record |= _force_record(solved, task.ratio)
    except NanopnpError as error:
        record |= {"status": type(error).__name__, "detail": " ".join(str(error).split())[:400]}
    record |= {"wall_s": time.perf_counter() - wall, "cpu_s": time.process_time() - cpu}
    return record


def library_commit() -> str:
    """Return the last commit that changed ``src/`` or ``data/``: the library a solve ran on."""
    found = subprocess.run(
        ["git", "log", "-1", "--format=%h", "--abbrev=12", "--", ":/src", ":/data"],
        cwd=FOLDER,
        capture_output=True,
        text=True,
        check=True,
    )
    return found.stdout.strip()


def run_all(
    tasks: Sequence[Task],
    *,
    log: Path,
    workers: int = 4,
    each: Callable[[dict[str, Any]], None] | None = None,
) -> list[dict[str, Any]]:
    """Run every task in a pool of one-thread processes, appending each record to ``log``."""
    done: list[dict[str, Any]] = []
    log.parent.mkdir(parents=True, exist_ok=True)
    context = multiprocessing.get_context("spawn")
    with ProcessPoolExecutor(max_workers=workers, mp_context=context) as pool:
        pending = {pool.submit(run_task, task): index for index, task in enumerate(tasks)}
        for number, future in enumerate(as_completed(pending), start=1):
            record = future.result() | {"order": pending[future]}
            done.append(record)
            with log.open("a") as stream:
                stream.write(json.dumps(record) + "\n")
            if each is not None:
                each(record)
            logger.info(
                "%d/%d ratio %.1f z %+.1f %+.0f mV %+.0f e: %s in %.0f s",
                number,
                len(tasks),
                record["ratio"],
                record["z_nm"],
                record["bias_mV"],
                record["charge_e"],
                record["status"],
                record["wall_s"],
            )
    return sorted(done, key=lambda record: int(record["order"]))


def write_table(path: Path, rows: Iterable[dict[str, Any]]) -> None:
    """Write rows of one shape as CSV, each with the nanopnp commit."""
    stamped = [row | {"nanopnp_commit": library_commit()} for row in rows]
    columns = list(dict.fromkeys(name for row in stamped for name in row if name != "order"))
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(
            stream, columns, extrasaction="ignore", restval="", lineterminator="\n"
        )
        writer.writeheader()
        for row in stamped:
            writer.writerow({k: f"{v:.8g}" if isinstance(v, float) else v for k, v in row.items()})


def read_table(path: Path) -> list[dict[str, Any]]:
    """Read a table back, its numbers as floats."""

    def value(text: str) -> float | str:
        try:
            return float(text)
        except ValueError:
            return text

    with path.open(newline="") as stream:
        return [
            {k: v if k == "nanopnp_commit" else value(v) for k, v in row.items()}
            for row in csv.DictReader(stream)
        ]


def script_arguments(description: str) -> argparse.Namespace:
    """Parse the options every script of the spike takes."""
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--workers", type=int, default=4, help="solves run at once")
    parser.add_argument("--log", type=Path, required=True, help="JSON-lines log of every solve")
    return parser.parse_args()


def start_logging() -> None:
    """Log the scripts' own progress and the library's warnings to standard error."""
    logging.basicConfig(level=logging.WARNING, format="%(asctime)s %(name)s: %(message)s")
    for name in ("__main__", "blocked_pore"):
        logging.getLogger(name).setLevel(logging.INFO)
