"""The systems, runs and on-line reductions of Spike 4, for a Colab runtime with OpenMM.

``python md.py <job.json>`` runs one job and leaves its results in the job's folder. A job that is
started again continues from its last whole nanosecond.
"""

from __future__ import annotations

import json
import math
import os
import sys
import time
import xml.etree.ElementTree as ElementTree
import zlib
from pathlib import Path
from typing import Any

import numpy as np
import openmm as mm
from openmm import app, unit

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
IN = HERE / "in"

K_B = 1.380649e-23  # J/K, exact in the SI
N_A = 6.02214076e23  # 1/mol, exact in the SI
K_B_KJ = 8.31446261815324e-3  # kJ/(mol K)
T_K = 298.15
DT_PS = 0.002
STEPS_PER_PS = 500
CUTOFF_NM = 1.0
EWALD_TOLERANCE = 5e-4
FRICTION_PER_PS = 1.0
RELAX_PS = 200
PS_PER_NS = int(os.environ.get("S4_PS_PER_NS", "1000"))  # shortened by a test alone

MODEL_FILES = {
    "M": str(HERE / "madrid-transport-tip4p2005.xml"),
    "O": "amber14/opc.xml",
}
# Ion pairs, waters and the first guess of the box edge in nm (the brief's table of systems).
BULK = {
    "water": (0, 1430, 3.5),
    "b1": (20, 1110, 3.2),
    "b01": (8, 4441, 5.1),
    "large": (30, 16650, 8.0),
}
WATERS_FOR_MSD = 2000
LAGS = np.array([*range(1, 10), *range(10, 50, 5), *range(50, 501, 10)])  # ps
WATER_LAGS = LAGS[LAGS <= 200]
RDF_BIN_NM, RDF_BINS = 0.002, 500
RDF_EVERY_PS = 2
BLOCK_NS = 2
QUANTUM_NM = 1e-4

# The wall (the brief's section "The wall"); the slit's width between the two charged layers is the
# session's choice, 4 nm of water plus the 0.33 nm that the sites' own size keeps free of it.
WALL_SITES, WALL_PITCH_NM, WALL_LAYER_NM = 24, 0.3165, 0.3
WALL_SIGMA_NM, WALL_EPSILON = 0.34, 0.36
SLIT_NM = 4.33
WALLS = {
    "W1": {"grid": (3, 6), "charge": -1.0, "excess": 24},
    "W2p": {"grid": (4, 6), "charge": -0.75, "excess": 24},
    "W2": {"grid": (3, 6), "charge": -0.75, "excess": 18},
}
WALL_SALT_PAIRS = 20
WALL_BIN_NM, WALL_SUB_PS = 0.01, 200


def log(text: str) -> None:
    """Print one time-stamped line at once."""
    print(time.strftime("%H:%M:%S"), text, flush=True)


def seed_of(*parts: object) -> int:
    """Return a positive seed fixed by the parts' text."""
    return zlib.crc32("/".join(map(str, parts)).encode()) % 2147483000 + 1


def write_json(path: Path, value: object) -> None:
    """Write JSON so that a reader never sees half a file."""
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(value, indent=1))
    temporary.replace(path)


def write_npz(target: Path, /, **arrays: object) -> None:
    """Write a compressed archive so that a reader never sees half a file."""
    temporary = target.with_name(target.name + ".tmp")
    with temporary.open("wb") as handle:
        np.savez_compressed(handle, **arrays)
    temporary.replace(target)


# ---------------------------------------------------------------------------------------------
# The models


def lorentz_berthelot(a: tuple[float, float], b: tuple[float, float]) -> tuple[float, float]:
    """Return sigma and epsilon of a pair under the Lorentz-Berthelot rules."""
    return (a[0] + b[0]) / 2, math.sqrt(a[1] * b[1])


def pair_table() -> dict[frozenset[str], tuple[float, float]]:
    """Return model M's Lennard-Jones terms, pair by pair, as its force-field file gives them."""
    names = {"tip4p2005-O": "O", "madrid-Na": "Na", "madrid-Cl": "Cl"}
    root = ElementTree.parse(MODEL_FILES["M"]).getroot()
    return {
        frozenset({names[row.attrib["type1"]], names[row.attrib["type2"]]}): (
            float(row.attrib["sigma"]),
            float(row.attrib["epsilon"]),
        )
        for row in root.iter("NBFixPair")
    }


def topology(n_water: int, n_na: int, n_cl: int, box: tuple[float, float, float]) -> app.Topology:
    """Return the topology of the waters, then the cations, then the anions."""
    top = app.Topology()
    chain = top.addChain()
    oxygen, hydrogen = app.element.oxygen, app.element.hydrogen
    for _ in range(n_water):
        residue = top.addResidue("HOH", chain)
        o = top.addAtom("O", oxygen, residue)
        h1 = top.addAtom("H1", hydrogen, residue)
        h2 = top.addAtom("H2", hydrogen, residue)
        top.addAtom("M", None, residue)
        top.addBond(o, h1)
        top.addBond(o, h2)
    for name, element, count in (
        ("NA", app.element.sodium, n_na),
        ("CL", app.element.chlorine, n_cl),
    ):
        for _ in range(count):
            top.addAtom(name, element, top.addResidue(name, chain))
    top.setPeriodicBoxVectors(np.diag(box) * unit.nanometer)
    return top


def nonbonded(system: mm.System) -> mm.NonbondedForce:
    """Return the system's one ``NonbondedForce``."""
    (force,) = [f for f in system.getForces() if isinstance(f, mm.NonbondedForce)]
    return force


def effective_ions(
    table: dict[frozenset[str], tuple[float, float]],
) -> dict[str, tuple[float, float]]:
    """Return the ions' sigma and epsilon that give the file's ion-water terms under the rule."""
    oxygen = table[frozenset({"O"})]
    return {
        ion: (
            2 * table[frozenset({ion, "O"})][0] - oxygen[0],
            table[frozenset({ion, "O"})][1] ** 2 / oxygen[1],
        )
        for ion in ("Na", "Cl")
    }


def ion_terms(
    table: dict[frozenset[str], tuple[float, float]], inside: dict[str, tuple[float, float]]
) -> mm.CustomNonbondedForce:
    """Return the table that turns the rule's ion-ion and ion-wall terms into the wanted ones."""
    wall = (WALL_SIGMA_NM, WALL_EPSILON)
    names = ("Na", "Cl", "wall")
    twelve, six = np.zeros((3, 3)), np.zeros((3, 3))
    for i, a in enumerate(names):
        for j, b in enumerate(names):
            own = [wall if n == "wall" else table[frozenset({n})] for n in (a, b)]
            wanted = (
                lorentz_berthelot(own[0], own[1]) if "wall" in (a, b) else table[frozenset({a, b})]
            )
            given = [wall if n == "wall" else inside[n] for n in (a, b)]
            for sign, (sigma, epsilon) in (
                (1, wanted),
                (-1, lorentz_berthelot(given[0], given[1])),
            ):
                twelve[i, j] += sign * 4 * epsilon * sigma**12
                six[i, j] += sign * 4 * epsilon * sigma**6
    extra = mm.CustomNonbondedForce("s*(twelve(kind1,kind2)*s-six(kind1,kind2)); s=r^(-6)")
    extra.addPerParticleParameter("kind")
    extra.addTabulatedFunction("twelve", mm.Discrete2DFunction(3, 3, twelve.ravel().tolist()))
    extra.addTabulatedFunction("six", mm.Discrete2DFunction(3, 3, six.ravel().tolist()))
    extra.setNonbondedMethod(mm.CustomNonbondedForce.CutoffPeriodic)
    extra.setCutoffDistance(CUTOFF_NM)
    return extra


def build(
    model: str,
    n_water: int,
    n_na: int,
    n_cl: int,
    box: tuple[float, float, float],
    wall_charges: np.ndarray | None = None,
    pair_form: str = "fast",
) -> mm.System:
    """Return the system of one model.

    Model M has two forms with the same energy. The ``"file"`` form is what OpenMM makes of the
    force-field file: a table over every pair of particles. In the ``"fast"`` form each ion's own
    sigma and epsilon in the ``NonbondedForce`` are those that give the file's ion-water term under
    the Lorentz-Berthelot rule, and a table over the ions alone, and over the ions with the wall,
    replaces the terms that the rule then gets wrong.
    """
    walls = wall_charges is not None
    system = app.ForceField(MODEL_FILES[model]).createSystem(
        topology(n_water, n_na, n_cl, box),
        nonbondedMethod=app.PME,
        nonbondedCutoff=CUTOFF_NM * unit.nanometer,
        constraints=None,
        rigidWater=True,
        removeCMMotion=not walls,
    )
    base = nonbonded(system)
    base.setEwaldErrorTolerance(EWALD_TOLERANCE)
    base.setUseDispersionCorrection(True)
    base.setUseSwitchingFunction(False)
    if model != "M" or pair_form == "file":
        if walls:
            raise ValueError("the wall is built in model M's fast form alone")
        return system

    table = pair_table()
    oxygen = table[frozenset({"O"})]
    inside = effective_ions(table)
    for index in reversed(range(system.getNumForces())):
        if isinstance(system.getForce(index), mm.CustomNonbondedForce):
            system.removeForce(index)
    first_ion, n_ions = 4 * n_water, n_na + n_cl
    for i in range(n_water):
        base.setParticleParameters(4 * i, 0.0, *oxygen)
    for i in range(n_ions):
        charge = base.getParticleParameters(first_ion + i)[0]
        base.setParticleParameters(first_ion + i, charge, *inside["Na" if i < n_na else "Cl"])
    for charge in () if wall_charges is None else wall_charges:
        system.addParticle(0.0)
        base.addParticle(float(charge), WALL_SIGMA_NM, WALL_EPSILON)
    if n_ions:
        kinds = [0] * (first_ion + n_na) + [1] * n_cl
        kinds += [2] * (system.getNumParticles() - len(kinds))
        extra = ion_terms(table, inside)
        for kind in kinds:
            extra.addParticle([kind])
        for i in range(base.getNumExceptions()):
            a, b = base.getExceptionParameters(i)[:2]
            extra.addExclusion(a, b)
        ions = range(first_ion, first_ion + n_ions)
        extra.addInteractionGroup(ions, ions)
        if walls:
            extra.addInteractionGroup(ions, range(first_ion + n_ions, system.getNumParticles()))
        extra.setUseLongRangeCorrection(not walls)
        system.addForce(extra)
    return system


def dipole_factor(system: mm.System) -> float:
    """Return the charge that turns ``r_H1 + r_H2 - 2 r_O`` into one water's dipole, in e."""
    site = system.getVirtualSite(3)
    charge = nonbonded(system).getParticleParameters(1)[0].value_in_unit(unit.elementary_charge)
    return float(charge * (1 - 2 * site.getWeight(1)))


def water_geometry(system: mm.System) -> np.ndarray:
    """Return one water's four sites in nm, its oxygen at the origin, from the constraints."""
    length = {}
    for i in range(system.getNumConstraints()):
        a, b, distance = system.getConstraintParameters(i)
        if max(a, b) < 3:
            length[frozenset({a, b})] = distance.value_in_unit(unit.nanometer)
    bond, across = length[frozenset({0, 1})], length[frozenset({1, 2})]
    height = math.sqrt(bond**2 - across**2 / 4)
    h1, h2 = np.array([across / 2, height, 0]), np.array([-across / 2, height, 0])
    return np.array([[0, 0, 0], h1, h2, system.getVirtualSite(3).getWeight(1) * (h1 + h2)])


def rotations(count: int, rng: np.random.Generator) -> np.ndarray:
    """Return ``count`` random rotation matrices."""
    q = rng.normal(size=(count, 4))
    w, x, y, z = (q / np.linalg.norm(q, axis=1, keepdims=True)).T
    return np.stack(
        [
            np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)], -1),
            np.stack([2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)], -1),
            np.stack([2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)], -1),
        ],
        1,
    )


def place(
    system: mm.System, sites: np.ndarray, n_water: int, rng: np.random.Generator
) -> np.ndarray:
    """Put randomly turned waters on the first sites and the ions on the rest."""
    turned = np.einsum("nij,kj->nki", rotations(n_water, rng), water_geometry(system))
    waters = sites[:n_water, None, :] + turned
    return np.concatenate([waters.reshape(-1, 3), sites[n_water:]])


# ---------------------------------------------------------------------------------------------
# Contexts


def context_of(system: mm.System, integrator: mm.Integrator) -> mm.Context:
    """Return a context on the CUDA platform at mixed precision."""
    return mm.Context(
        system, integrator, mm.Platform.getPlatformByName("CUDA"), {"Precision": "mixed"}
    )


def langevin(seed: int, friction: float = 1.0) -> mm.Integrator:
    """Return the Langevin integrator of the equilibrations."""
    integrator = mm.LangevinMiddleIntegrator(T_K, friction, DT_PS)
    integrator.setRandomNumberSeed(seed)
    return integrator


def nose_hoover() -> mm.Integrator:
    """Return the integrator of every production run: one global Nose-Hoover chain."""
    return mm.NoseHooverIntegrator(T_K, FRICTION_PER_PS, DT_PS)


def positions(context: mm.Context) -> np.ndarray:
    """Return the positions in nm."""
    found = context.getState(getPositions=True).getPositions(asNumpy=True)
    return np.asarray(found.value_in_unit(unit.nanometer))


def velocities(context: mm.Context) -> np.ndarray:
    """Return the velocities in nm/ps."""
    found = context.getState(getVelocities=True).getVelocities(asNumpy=True)
    return np.asarray(found.value_in_unit(unit.nanometer / unit.picosecond))


def box_of(context: mm.Context) -> np.ndarray:
    """Return the three box edges in nm."""
    vectors = context.getState().getPeriodicBoxVectors(asNumpy=True)
    return np.diag(np.asarray(vectors.value_in_unit(unit.nanometer))).copy()


def freedom(system: mm.System) -> int:
    """Return the number of degrees of freedom that carry kinetic energy."""
    massive = sum(
        system.getParticleMass(i).value_in_unit(unit.dalton) > 0
        for i in range(system.getNumParticles())
    )
    removed = any(isinstance(f, mm.CMMotionRemover) for f in system.getForces())
    return 3 * massive - system.getNumConstraints() - 3 * removed


def kinetic_temperature(context: mm.Context, degrees: int) -> tuple[float, float]:
    """Return the temperature in K and the potential energy in kJ/mol."""
    state = context.getState(getEnergy=True)
    kinetic = state.getKineticEnergy().value_in_unit(unit.kilojoule_per_mole)
    potential = state.getPotentialEnergy().value_in_unit(unit.kilojoule_per_mole)
    return 2 * kinetic / (degrees * K_B_KJ), potential


# ---------------------------------------------------------------------------------------------
# Equilibration of a bulk box


def bulk_start(model: str, name: str, seed: int) -> tuple[mm.System, np.ndarray, float]:
    """Return a bulk system with its particles on a random part of a cubic lattice."""
    pairs, n_water, edge = BULK[name]
    rng = np.random.default_rng(seed)
    system = build(model, n_water, pairs, pairs, (edge, edge, edge))
    count = n_water + 2 * pairs
    side = math.ceil(count ** (1 / 3))
    cells = np.stack(np.unravel_index(rng.permutation(side**3)[:count], (side,) * 3), -1)
    sites = (cells + 0.5) * edge / side
    return system, place(system, sites, n_water, rng), edge


def settle(context: mm.Context, start: np.ndarray, seed: int) -> None:
    """Put the start in the context, relax its overlaps and give it velocities."""
    context.setPositions(start)
    context.computeVirtualSites()
    mm.LocalEnergyMinimizer.minimize(context, 100.0, 500)
    context.setVelocitiesToTemperature(T_K, seed)


def held_from(job: str) -> Path:
    """Return where a finished job's checkpoint is: on this runtime, or brought to it."""
    here = OUT / job / "safe"
    return here if (OUT / job / "DONE").exists() else IN / job


def equilibrate(job: dict[str, Any], folder: Path) -> dict[str, Any]:
    """Run 2 ns at 1 bar; keep the end, scaled to the mean volume of the second nanosecond."""
    model, name = job["model"], job["system"]
    seed = seed_of(model, name, "equilibration")
    system, start, _ = bulk_start(model, name, seed)
    barostat = mm.MonteCarloBarostat(1.0, T_K, 25)
    barostat.setRandomNumberSeed(seed)
    system.addForce(barostat)
    context = context_of(system, langevin(seed))
    settle(context, start, seed)
    begun = time.time()
    total_ps = int(job.get("ps", 2000))
    volumes, heat = [], []
    degrees = freedom(system)
    for sample in range(2 * total_ps):  # every 0.5 ps
        context.getIntegrator().step(STEPS_PER_PS // 2)
        volumes.append(float(np.prod(box_of(context))))
        if sample % 20 == 19:
            heat.append(kinetic_temperature(context, degrees))
    series = np.array(volumes)
    mean = float(series[len(series) // 2 :].mean())
    edge = float(box_of(context)[0])
    factor = (mean / edge**3) ** (1 / 3)
    where = positions(context)
    n_water = BULK[name][1]
    waters = where[: 4 * n_water].reshape(-1, 4, 3)
    waters = waters + (factor - 1) * waters[:, :1]
    end = np.concatenate([waters.reshape(-1, 3), where[4 * n_water :] * factor])
    write_npz(
        folder / "equil.npz",
        positions=end.astype(np.float32),
        edge=mean ** (1 / 3),
        volume_nm3=series.astype(np.float32),
        thermo=np.array(heat, dtype=np.float32),
        mass_g_mol=sum(
            system.getParticleMass(i).value_in_unit(unit.dalton)
            for i in range(system.getNumParticles())
        ),
    )
    (IN / f"equil-{model}-{name}.npz").write_bytes((folder / "equil.npz").read_bytes())
    speed = total_ps / 1000 / (time.time() - begun) * 86400
    return {"edge_nm": mean ** (1 / 3), "ns_per_day": speed}


# ---------------------------------------------------------------------------------------------
# Production in bulk


class Bulk:
    """A bulk replica at constant volume, its unwrapped paths and its samples."""

    def __init__(self, model: str, name: str, stress: bool = False, source: str = "equil") -> None:
        self.model, self.name = model, name
        self.pairs, self.n_water, _ = BULK[name]
        held = np.load(IN / f"{source}-{model}-{name}.npz")
        self.edge = float(held["edge"])
        self.start = held["positions"].astype(float)
        self.system = build(model, self.n_water, self.pairs, self.pairs, (self.edge,) * 3)
        self.barostat = None
        if stress:
            self.barostat = mm.MonteCarloFlexibleBarostat(1.0, T_K, 0)
            self.system.addForce(self.barostat)
        self.context = context_of(self.system, nose_hoover())
        self.charge = dipole_factor(self.system)
        self.degrees = freedom(self.system)
        weights = [self.system.getParticleMass(i).value_in_unit(unit.dalton) for i in range(3)]
        self.lever = weights[1] / sum(weights)
        self.path = np.zeros((self.n_water + 2 * self.pairs, 3))
        self.last = self.path.copy()

    def split(self, where: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Return the oxygens and ions, and each water's ``r_H1 + r_H2 - 2 r_O``."""
        waters = where[: 4 * self.n_water].reshape(-1, 4, 3)
        arm = waters[:, 1] + waters[:, 2] - 2 * waters[:, 0]
        return np.concatenate([waters[:, 0], where[4 * self.n_water :]]), arm

    def begin(self, seed: int, relax_ps: int = RELAX_PS) -> None:
        """Start from the equilibrated box with velocities of its own and let it settle."""
        self.context.setPositions(self.start)
        self.context.applyConstraints(1e-6)
        self.context.computeVirtualSites()
        self.context.setVelocitiesToTemperature(T_K, seed)
        self.context.getIntegrator().step(relax_ps * STEPS_PER_PS)
        self.last, _ = self.split(positions(self.context))
        self.path = self.last.copy()

    def follow(self, heads: np.ndarray) -> None:
        """Extend the unwrapped paths to the new positions."""
        step = heads - self.last
        self.path += step - self.edge * np.round(step / self.edge)
        self.last = heads

    def save(self, folder: Path, done_ns: int) -> None:
        """Write the checkpoint, with the plain state beside it, and then the count."""
        (folder / "checkpoint.tmp").write_bytes(self.context.createCheckpoint())
        write_npz(
            folder / "state.npz",
            positions=positions(self.context),
            velocities=velocities(self.context),
            box=box_of(self.context),
            path=self.path,
            last=self.last,
            done_ns=done_ns,
        )
        (folder / "checkpoint.tmp").replace(folder / "checkpoint.chk")
        write_json(folder / "progress.json", {"done_ns": done_ns, "time": time.time()})

    def load(self, folder: Path) -> tuple[int, str]:
        """Load the checkpoint, or the plain state where this GPU refuses it."""
        held = np.load(folder / "state.npz")
        self.path, self.last = held["path"], held["last"]
        try:
            self.context.loadCheckpoint((folder / "checkpoint.chk").read_bytes())
            how = "checkpoint"
        except Exception as error:  # OpenMM raises its own type for another GPU's checkpoint
            log(f"the checkpoint was refused, the state is used: {error}")
            self.context.setPositions(held["positions"])
            self.context.setVelocities(held["velocities"])
            how = "state"
        same = {
            "positions": np.array_equal(positions(self.context), held["positions"]),
            "velocities": np.array_equal(velocities(self.context), held["velocities"]),
            "box": np.array_equal(box_of(self.context), held["box"]),
        }
        write_json(folder / f"resumed-{int(time.time())}.json", {"how": how, "bit_for_bit": same})
        return int(held["done_ns"]), how

    def picosecond(self) -> tuple[np.ndarray, np.ndarray]:
        """Advance 1 ps; return the dipole every 0.1 ps in e nm, and the ions' and waters' sums."""
        dipoles = np.empty((10, 3))
        for tenth in range(10):
            self.context.getIntegrator().step(STEPS_PER_PS // 10)
            heads, arm = self.split(positions(self.context))
            dipoles[tenth] = self.charge * arm.sum(0)
        self.follow(heads)
        solvent = self.path[: self.n_water].mean(0) + self.lever * arm.mean(0)
        ions = self.path[self.n_water :]
        sums = np.concatenate(
            [
                ions[: self.pairs].sum(0) - self.pairs * solvent,
                ions[self.pairs :].sum(0) - self.pairs * solvent,
            ]
        )
        return dipoles, sums

    def count_pairs(self, histogram: np.ndarray) -> None:
        """Add this moment's Na-O, Cl-O and Na-Cl distances to the histogram."""
        ions, oxygens = self.last[self.n_water :], self.last[: self.n_water]
        cations, anions = ions[: self.pairs], ions[self.pairs :]
        for row, (a, b) in enumerate(((cations, oxygens), (anions, oxygens), (cations, anions))):
            gap = b[None] - a[:, None]
            gap -= self.edge * np.round(gap / self.edge)
            far = (gap**2).sum(-1)
            near = np.sqrt(far[far < (RDF_BIN_NM * RDF_BINS) ** 2])
            histogram[row] += np.bincount((near / RDF_BIN_NM).astype(int), minlength=RDF_BINS + 1)[
                :RDF_BINS
            ]


def displacement(path: np.ndarray, lags: np.ndarray) -> np.ndarray:
    """Return the mean-square displacement over the particles and every origin, for each lag."""
    return np.array([((path[lag:] - path[:-lag]) ** 2).sum(-1).mean() for lag in lags])


def bulk_run(job: dict[str, Any], folder: Path) -> dict[str, Any]:
    """Run the nanoseconds ``from_ns`` to ``to_ns`` of a replica and reduce them."""
    run = Bulk(job["model"], job["system"])
    first, last = int(job["from_ns"]), int(job["to_ns"])
    how = "start"
    if (folder / "progress.json").exists():
        done, how = run.load(folder)
    elif first > 0:
        done, how = run.load(held_from(job["resume"]))
        if done != first:
            raise ValueError(f"the checkpoint is at {done} ns, not at {first} ns")
    else:
        run.begin(seed_of(job["model"], job["system"], "replica", job["replica"]))
        done = 0
        run.save(folder, 0)
    begun, begun_ns = time.time(), done
    kept = min(run.n_water, WATERS_FOR_MSD)
    for ns in range(done, last):
        coll = np.empty((PS_PER_NS, 6))
        waters = np.empty((PS_PER_NS, kept, 3), dtype=np.float32)
        ions = np.empty((PS_PER_NS, 2 * run.pairs, 3))
        dipoles = np.empty((PS_PER_NS, 10, 3))
        histogram = np.zeros((3, RDF_BINS), dtype=np.int64)
        heat = []
        for ps in range(PS_PER_NS):
            dipoles[ps], coll[ps] = run.picosecond()
            waters[ps] = run.path[:kept]
            ions[ps] = run.path[run.n_water :]
            if run.pairs and ps % RDF_EVERY_PS == 0:
                run.count_pairs(histogram)
            if ps % 10 == 9:
                heat.append(kinetic_temperature(run.context, run.degrees))
        flat = dipoles.reshape(-1, 1000, 3)  # parts of 100 ps
        with (folder / f"part-{ns:03d}.tmp").open("wb") as handle:
            np.savez(
                handle,
                coll=coll,
                waters=waters,
                ions=ions,
                dipole_mean=flat.mean(1),
                dipole_square=(flat**2).mean(1),
                rdf=histogram,
                thermo=np.array(heat),
            )
        (folder / f"part-{ns:03d}.tmp").replace(folder / f"part-{ns:03d}.npz")
        whole = (ns + 1) % BLOCK_NS == 0
        if whole:
            reduce_block(run, folder, ns + 1 - BLOCK_NS)
        run.save(folder, ns + 1)
        if whole:  # the raw parts go once the checkpoint is past them
            for part in folder.glob("part-*.npz"):
                part.unlink()
            keep_safe(folder)
        speed = (ns + 1 - begun_ns) / (time.time() - begun) * 86400
        log(f"{job['id']}: {ns + 1} of {last} ns, {speed:.0f} ns/day")
    collect(run, job, folder, first, last)
    return {
        "resumed": how,
        "ns_per_day": (last - begun_ns) / max(time.time() - begun, 1e-9) * 86400,
    }


def reduce_block(run: Bulk, folder: Path, first: int) -> None:
    """Turn a block's raw parts into its curves and sums."""
    parts = [dict(np.load(folder / f"part-{first + i:03d}.npz")) for i in range(BLOCK_NS)]
    waters = np.concatenate([part["waters"] for part in parts])
    ions = np.concatenate([part["ions"] for part in parts])
    curves = np.zeros((2, len(LAGS)))
    if run.pairs:
        curves[0] = displacement(ions[:, : run.pairs], LAGS)
        curves[1] = displacement(ions[:, run.pairs :], LAGS)
    write_npz(
        folder / f"block-{first:03d}.npz",
        coll=np.concatenate([part["coll"] for part in parts]),
        msd_ions=curves,
        msd_water=displacement(waters, WATER_LAGS),
        dipole_mean=np.concatenate([part["dipole_mean"] for part in parts]),
        dipole_square=np.concatenate([part["dipole_square"] for part in parts]),
        rdf=sum(part["rdf"] for part in parts),
        thermo=np.concatenate([part["thermo"] for part in parts]),
    )


def keep_safe(folder: Path) -> None:
    """Copy the checkpoint at a block's end to where the session fetches it from."""
    safe = folder / "safe"
    safe.mkdir(exist_ok=True)
    for name in ("checkpoint.chk", "state.npz", "progress.json"):
        temporary = safe / f"{name}.tmp"
        temporary.write_bytes((folder / name).read_bytes())
        temporary.replace(safe / name)


def collect(run: Bulk, job: dict[str, Any], folder: Path, first: int, last: int) -> None:
    """Join the job's blocks in one file, the collective series in steps of 0.0001 nm."""
    blocks = [dict(np.load(folder / f"block-{ns:03d}.npz")) for ns in range(first, last, BLOCK_NS)]
    whole = np.round(np.concatenate([b["coll"] for b in blocks]) / QUANTUM_NM).astype(np.int64)
    steps = np.diff(whole, axis=0)
    if np.abs(steps).max() > 32767:
        raise ValueError("a step of the collective series does not fit in 16 bits")
    write_npz(
        folder / "result.npz",
        coll_first=whole[0],
        coll_steps=steps.astype(np.int16),
        msd_ions=np.stack([b["msd_ions"] for b in blocks]),
        msd_water=np.stack([b["msd_water"] for b in blocks]),
        dipole_mean=np.concatenate([b["dipole_mean"] for b in blocks]).astype(np.float32),
        dipole_square=np.concatenate([b["dipole_square"] for b in blocks]).astype(np.float32),
        rdf=np.stack([b["rdf"] for b in blocks]).astype(np.int32),
        thermo=np.concatenate([b["thermo"] for b in blocks]).astype(np.float32),
        edge=run.edge,
        pairs=run.pairs,
        waters=run.n_water,
        lags=LAGS,
        water_lags=WATER_LAGS,
        from_ns=first,
        to_ns=last,
    )


# ---------------------------------------------------------------------------------------------
# The stress runs


def stress_components(raw: unit.Quantity) -> np.ndarray:
    """Return the three off-diagonals and the two normal-stress differences, in Pa."""
    xx, yy, zz, xy, xz, yz = (float(v) for v in raw.value_in_unit(unit.bar))
    return 1e5 * np.array([xy, xz, yz, (xx - yy) / 2, (2 * zz - xx - yy) / (2 * math.sqrt(3))])


def stress_run(job: dict[str, Any], folder: Path) -> dict[str, Any]:
    """Sample the stress every 10 fs; keep its autocorrelation to 10 ps in blocks of 200 ps."""
    run = Bulk(job["model"], job["system"], stress=True)
    if run.barostat is None:
        raise AssertionError
    last = int(job["to_ns"])
    if (folder / "progress.json").exists():
        done, how = run.load(folder)
    else:
        run.begin(seed_of(job["model"], "stress", job["replica"]))
        done, how = 0, "start"
    begun, begun_ns = time.time(), done
    integrator = run.context.getIntegrator()
    samples, lags = 20000, 1001
    for ns in range(done, last):
        curves, means = np.empty((5, 5, lags)), np.empty((5, 5))
        for block in range(5):
            series = np.empty((samples, 5))
            for i in range(samples):
                integrator.step(5)
                series[i] = stress_components(run.barostat.computeStressTensor(run.context, True))
            means[block] = series.mean(0)
            size = 2 ** math.ceil(math.log2(samples + lags))
            power = np.abs(np.fft.rfft(series, size, axis=0)) ** 2
            total = np.fft.irfft(power, size, axis=0)[:lags]
            curves[block] = (total / (samples - np.arange(lags))[:, None]).T
        write_npz(folder / f"stress-{ns:03d}.npz", curves=curves.astype(np.float32), means=means)
        run.save(folder, ns + 1)
        speed = (ns + 1 - begun_ns) / (time.time() - begun) * 86400
        log(f"{job['id']}: {ns + 1} of {last} ns, {speed:.0f} ns/day")
    parts = [dict(np.load(folder / f"stress-{ns:03d}.npz")) for ns in range(last)]
    write_npz(
        folder / "result.npz",
        curves=np.concatenate([part["curves"] for part in parts]),
        means=np.concatenate([part["means"] for part in parts]),
        edge=run.edge,
        step_ps=0.01,
    )
    return {"resumed": how, "ns_per_day": (last - begun_ns) / (time.time() - begun) * 86400}


# ---------------------------------------------------------------------------------------------
# The wall


def slab(variant: str) -> tuple[np.ndarray, np.ndarray]:
    """Return the slab's sites and their charges; its charged layers lie at 0 and at 0.6 nm."""
    n, pitch = WALL_SITES, WALL_PITCH_NM
    grid = np.stack(np.meshgrid(range(n), range(n), indexing="ij"), -1).reshape(-1, 2)
    layers = [np.c_[(grid + 0.5) * pitch, np.full(n * n, k * WALL_LAYER_NM)] for k in range(3)]
    across, along = WALLS[variant]["grid"]
    chosen = (grid[:, 0] % (n // across) == 0) & (grid[:, 1] % (n // along) == 0)
    face = np.where(chosen, WALLS[variant]["charge"], 0.0)
    return np.concatenate(layers), np.concatenate([face, np.zeros(n * n), face])


class Wall:
    """The slit of model M between the two faces of the periodic slab."""

    def __init__(self, variant: str, n_water: int) -> None:
        self.variant, self.n_water = variant, n_water
        self.n_na = 2 * WALLS[variant]["excess"] + WALL_SALT_PAIRS
        self.n_cl = WALL_SALT_PAIRS
        self.width = WALL_SITES * WALL_PITCH_NM
        self.top = 2 * WALL_LAYER_NM
        self.height = self.top + SLIT_NM
        self.sites, self.charges = slab(variant)
        self.system = build(
            "M",
            n_water,
            self.n_na,
            self.n_cl,
            (self.width, self.width, self.height),
            wall_charges=self.charges,
        )
        net = sum(
            nonbonded(self.system).getParticleParameters(i)[0].value_in_unit(unit.elementary_charge)
            for i in range(self.system.getNumParticles())
        )
        if abs(net) > 1e-6:
            raise ValueError(f"the box carries {net} e")
        self.degrees = freedom(self.system)

    def start(self, rng: np.random.Generator) -> np.ndarray:
        """Return waters on a lattice in the slit, counter-ions near the faces, salt anywhere."""
        side, levels = 26, 12
        room = SLIT_NM - 0.6
        cells = np.stack(
            np.meshgrid(range(side), range(side), range(levels), indexing="ij"), -1
        ).reshape(-1, 3)
        points = np.c_[
            (cells[:, :2] + 0.5) * self.width / side,
            self.top + 0.3 + (cells[:, 2] + 0.5) * room / levels,
        ]
        excess = WALLS[self.variant]["excess"]
        free = rng.permutation(len(points))
        low = free[cells[free, 2] == 0][:excess]
        high = free[cells[free, 2] == levels - 1][:excess]
        rest = free[~np.isin(free, np.concatenate([low, high]))]
        n_salt = 2 * WALL_SALT_PAIRS
        if len(rest) < self.n_water + n_salt:
            raise ValueError("the lattice holds too few sites")
        salt, waters = rest[:n_salt], rest[n_salt : n_salt + self.n_water]
        cations = np.concatenate([low, high, salt[:WALL_SALT_PAIRS]])
        order = np.concatenate([waters, cations, salt[WALL_SALT_PAIRS:]])
        return np.concatenate([place(self.system, points[order], self.n_water, rng), self.sites])

    def heights(self, where: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Return how far each oxygen, cation and anion lies above the lower charged layer."""
        first = 4 * self.n_water
        z = np.concatenate([where[:first:4, 2], where[first : first + self.n_na + self.n_cl, 2]])
        z = np.mod(z - self.top, self.height)
        return (
            z[: self.n_water],
            z[self.n_water : self.n_water + self.n_na],
            z[self.n_water + self.n_na :],
        )

    def middle(self, context: mm.Context, picoseconds: int) -> tuple[float, float]:
        """Run on; return the mass density in kg/m3 and the molality in the middle 2 nm."""
        waters = cations = anions = 0
        for _ in range(picoseconds):
            context.getIntegrator().step(STEPS_PER_PS)
            inside = [
                int((np.abs(z - SLIT_NM / 2) < 1.0).sum()) for z in self.heights(positions(context))
            ]
            waters, cations, anions = (
                waters + inside[0],
                cations + inside[1],
                anions + inside[2],
            )
        grams = waters * 18.0154 + cations * 22.98977 + anions * 35.453
        volume = picoseconds * self.width**2 * 2.0
        molality = (cations + anions) / 2 / (waters * 18.0154e-3)
        return grams / N_A * 1e-3 / (volume * 1e-27), molality


def own_densities() -> np.ndarray:
    """Return the molality and the density in kg/m3 of model M's own equilibrated boxes."""
    rows = []
    for name in ("water", "b01", "b1"):
        held = np.load(IN / f"equil-M-{name}.npz")
        series = held["volume_nm3"]
        volume = float(series[len(series) // 2 :].mean())
        pairs, waters = BULK[name][0], BULK[name][1]
        density = float(held["mass_g_mol"]) / N_A * 1e-3 / (volume * 1e-27)
        rows.append([pairs / (waters * 18.0154e-3), density])
    return np.array(sorted(rows))


def wall_equilibrate(job: dict[str, Any], folder: Path) -> dict[str, Any]:
    """Find the number of waters that gives the bulk density at mid-slit, then run 2 ns."""
    variant = job["variant"]
    table = own_densities()
    log(f"wall {variant}: own densities {table.round(4).tolist()}")
    n_water = int(job.get("waters", 0))
    if "waters_from" in job:
        n_water = int(np.load(IN / f"equil-wall-{job['waters_from']}.npz")["waters"])
    within = float(job.get("within", 0.003))
    tried = []

    def ready(count: int) -> tuple[Wall, mm.Context]:
        seed = seed_of("wall", variant, count)
        wall = Wall(variant, count)
        context = context_of(wall.system, langevin(seed))
        settle(context, wall.start(np.random.default_rng(seed)), seed)
        return wall, context

    fixed = bool(job.get("fixed"))
    for _ in range(0 if fixed else 6):
        wall, context = ready(n_water)
        context.getIntegrator().step(150 * STEPS_PER_PS)
        density, molality = wall.middle(context, 200)
        wanted = float(np.interp(molality, table[:, 0], table[:, 1]))
        tried.append([n_water, density, molality, wanted])
        log(f"wall {variant}: {n_water} waters, {density:.1f} against {wanted:.1f} kg/m3")
        if abs(density / wanted - 1) < within:
            break
        within = 0.003
        n_water += round(n_water * (wanted / density - 1))
        del context
    wall, context = ready(n_water)
    context.getIntegrator().step(1000 * STEPS_PER_PS)
    density, molality = wall.middle(context, 1000)
    wanted = float(np.interp(molality, table[:, 0], table[:, 1]))
    write_npz(
        folder / "equil.npz",
        positions=positions(context).astype(np.float32),
        waters=n_water,
        tried=np.array(tried),
        middle=np.array([density, molality, wanted]),
    )
    (IN / f"equil-wall-{variant}.npz").write_bytes((folder / "equil.npz").read_bytes())
    return {"waters": n_water, "density": density, "wanted": wanted, "molality": molality}


def wall_run(job: dict[str, Any], folder: Path) -> dict[str, Any]:
    """Run a replica of the wall and keep the profiles from both faces every 200 ps."""
    variant = job["variant"]
    held = np.load(IN / f"equil-wall-{variant}.npz")
    wall = Wall(variant, int(held["waters"]))
    context = context_of(wall.system, nose_hoover())
    last = int(job["to_ns"])
    how, done = "start", 0
    if (folder / "progress.json").exists():
        done = json.loads((folder / "progress.json").read_text())["done_ns"]
        try:
            context.loadCheckpoint((folder / "checkpoint.chk").read_bytes())
            how = "checkpoint"
        except Exception as error:  # OpenMM raises its own type for another GPU's checkpoint
            log(f"the checkpoint was refused, the state is used: {error}")
            state = np.load(folder / "state.npz")
            context.setPositions(state["positions"])
            context.setVelocities(state["velocities"])
            how = "state"
    else:
        context.setPositions(held["positions"].astype(float))
        context.applyConstraints(1e-6)
        context.computeVirtualSites()
        context.setVelocitiesToTemperature(T_K, seed_of("wall", variant, job["replica"]))
        context.getIntegrator().step(RELAX_PS * STEPS_PER_PS)
    bins = math.ceil(SLIT_NM / WALL_BIN_NM)
    begun, begun_ns = time.time(), done
    for ns in range(done, last):
        profile = np.zeros((PS_PER_NS // WALL_SUB_PS, 3, bins), dtype=np.int64)
        heat = []
        for ps in range(PS_PER_NS):
            context.getIntegrator().step(STEPS_PER_PS)
            for row, z in enumerate(wall.heights(positions(context))):
                index = np.clip((z / WALL_BIN_NM).astype(int), 0, bins - 1)
                profile[ps // WALL_SUB_PS, row] += np.bincount(index, minlength=bins)
            if ps % 10 == 9:
                heat.append(kinetic_temperature(context, wall.degrees))
        write_npz(folder / f"profile-{ns:03d}.npz", profile=profile, thermo=np.array(heat))
        (folder / "checkpoint.tmp").write_bytes(context.createCheckpoint())
        write_npz(
            folder / "state.npz", positions=positions(context), velocities=velocities(context)
        )
        (folder / "checkpoint.tmp").replace(folder / "checkpoint.chk")
        write_json(folder / "progress.json", {"done_ns": ns + 1, "time": time.time()})
        keep_safe(folder)
        speed = (ns + 1 - begun_ns) / (time.time() - begun) * 86400
        log(f"{job['id']}: {ns + 1} of {last} ns, {speed:.0f} ns/day")
    parts = [dict(np.load(folder / f"profile-{ns:03d}.npz")) for ns in range(last)]
    write_npz(
        folder / "result.npz",
        profile=np.concatenate([part["profile"] for part in parts]).astype(np.int32),
        thermo=np.concatenate([part["thermo"] for part in parts]).astype(np.float32),
        waters=wall.n_water,
        cations=wall.n_na,
        anions=wall.n_cl,
        bin_nm=WALL_BIN_NM,
        slit_nm=SLIT_NM,
        width_nm=wall.width,
        part_ps=WALL_SUB_PS,
    )
    return {"resumed": how, "ns_per_day": (last - begun_ns) / (time.time() - begun) * 86400}


# ---------------------------------------------------------------------------------------------
# Stage 0


def quick(model: str, name: str) -> None:
    """Make a start good enough to time a system from, where there is none."""
    kept = IN / f"quick-{model}-{name}.npz"
    if kept.exists():
        return
    system, start, edge = bulk_start(model, name, 1)
    context = context_of(system, langevin(1))
    settle(context, start, 1)
    context.getIntegrator().step(20 * STEPS_PER_PS)
    write_npz(kept, positions=positions(context).astype(np.float32), edge=edge)


def timing(job: dict[str, Any], folder: Path) -> dict[str, Any]:
    """Time a system's production loop, sampling included, and the bare integrator."""
    seconds = float(job.get("seconds", 120))
    name = job["system"]
    found: dict[str, Any] = {"system": name, "model": job["model"]}
    if name.startswith("wall-"):
        wall = Wall(name[5:], int(job["waters"]))
        warm = context_of(wall.system, langevin(1))
        settle(warm, wall.start(np.random.default_rng(1)), 1)
        warm.getIntegrator().step(10 * STEPS_PER_PS)
        where = positions(warm)
        del warm
        context = context_of(wall.system, nose_hoover())
        found["particles"] = wall.system.getNumParticles()

        def sample() -> None:
            context.getIntegrator().step(STEPS_PER_PS)
            wall.heights(positions(context))
    else:
        quick(job["model"], name)
        run = Bulk(job["model"], name, stress=bool(job.get("stress")), source="quick")
        context, where = run.context, run.start
        found["particles"] = run.system.getNumParticles()
        if job.get("pair_form") == "file":
            box = (run.edge,) * 3
            slow = build(job["model"], run.n_water, run.pairs, run.pairs, box, pair_form="file")
            run.context = context = context_of(slow, nose_hoover())

        def sample() -> None:
            if run.barostat is not None:
                for _ in range(100):
                    context.getIntegrator().step(5)
                    stress_components(run.barostat.computeStressTensor(context, True))
            else:
                run.picosecond()

    context.setPositions(where)
    context.applyConstraints(1e-6)
    context.computeVirtualSites()
    context.setVelocitiesToTemperature(T_K, 1)
    context.getIntegrator().step(2 * STEPS_PER_PS)
    if not name.startswith("wall-"):
        run.last, _ = run.split(positions(context))
        run.path = run.last.copy()
    for label, share, action in (
        ("bare", 0.25, lambda: context.getIntegrator().step(STEPS_PER_PS)),
        ("sampled", 0.75, sample),
    ):
        positions(context)
        begun, count = time.time(), 0
        while time.time() - begun < share * seconds:
            action()
            count += 1
        positions(context)
        found[f"{label}_ns_per_day"] = count / 1000 / (time.time() - begun) * 86400
    log(json.dumps(found))
    return found


def survival(job: dict[str, Any], folder: Path) -> dict[str, Any]:
    """Run pure water for a fixed wall time, a checkpoint every nanosecond."""
    quick(job["model"], "water")
    run = Bulk(job["model"], "water", source="quick")
    if (folder / "progress.json").exists():
        done, how = run.load(folder)
    else:
        run.begin(1, relax_ps=10)
        done, how = 0, "start"
    begun, begun_ns = time.time(), done
    while time.time() - begun < float(job["seconds"]):
        for _ in range(PS_PER_NS):
            run.picosecond()
        done += 1
        run.save(folder, done)
        keep_safe(folder)
        with (folder / "survival.csv").open("a") as handle:
            handle.write(f"{time.time():.0f},{done}\n")
    return {
        "resumed": how,
        "ns": done,
        "ns_per_day": (done - begun_ns) / (time.time() - begun) * 86400,
    }


def restart(job: dict[str, Any], folder: Path) -> dict[str, Any]:
    """Load another runtime's checkpoint, compare it bit for bit and run one more nanosecond."""
    quick(job["model"], "water")  # a fresh runtime does not have the box yet
    run = Bulk(job["model"], "water", source="quick")
    source = held_from(job["resume"])
    done, how = run.load(source)
    report = json.loads(max(source.glob("resumed-*.json")).read_text())
    for _ in range(int(job.get("ps", 1000))):
        run.picosecond()
    temperature, _ = kinetic_temperature(run.context, run.degrees)
    return {"from_ns": done, "temperature_K": temperature, **report, "how": how}


def check_model(job: dict[str, Any], folder: Path) -> dict[str, Any]:
    """Read every pair term back from the built systems, and compare model M's two forms."""
    found: dict[str, Any] = {}
    reference = mm.Platform.getPlatformByName("Reference")
    for model in ("M", "O"):
        for form in ("fast", "file") if model == "M" else ("fast",):
            rows = {}
            system = build(model, 2, 2, 2, (6.0, 6.0, 6.0), pair_form=form)
            strip_charges(system)
            context = mm.Context(system, mm.VerletIntegrator(0.001), reference)
            who = {"O": (0, 4), "Na": (8, 9), "Cl": (10, 11)}
            for a in who:
                for b in who:
                    if a <= b:
                        first = who[a][0]
                        second = who[b][1] if a == b else who[b][0]
                        rows[f"{a}-{b}"] = probe(context, system, first, second)
            found[f"{model}-{form}"] = rows
    wall = Wall("W1", 2)
    strip_charges(wall.system)
    context = mm.Context(wall.system, mm.VerletIntegrator(0.001), reference)
    first_ion = 8
    probes = {"O": 0, "Na": first_ion, "Cl": first_ion + wall.n_na}
    free = first_ion + wall.n_na + wall.n_cl
    found["wall"] = {
        kind: probe(context, wall.system, index, free) for kind, index in probes.items()
    }

    pairs, n_water, _ = BULK["b1"]
    quick("M", "b1")
    held = np.load(IN / "quick-M-b1.npz")
    size = (float(held["edge"]),) * 3
    energy, force = [], []
    for form in ("fast", "file"):
        system = build("M", n_water, pairs, pairs, size, pair_form=form)
        context = mm.Context(
            system,
            mm.VerletIntegrator(0.001),
            mm.Platform.getPlatformByName("CUDA"),
            {"Precision": "double"},
        )
        context.setPositions(held["positions"].astype(float))
        context.computeVirtualSites()
        state = context.getState(getEnergy=True, getForces=True)
        energy.append(state.getPotentialEnergy().value_in_unit(unit.kilojoule_per_mole))
        force.append(
            np.asarray(
                state.getForces(asNumpy=True).value_in_unit(
                    unit.kilojoule_per_mole / unit.nanometer
                )
            )
        )
        del context
    found["forms"] = {
        "energy_kJ_mol": energy,
        "largest_force_difference": float(np.abs(force[0] - force[1]).max()),
        "root_mean_square_force": float(np.sqrt((force[1] ** 2).mean())),
    }
    write_json(folder / "check.json", found)
    return found


def strip_charges(system: mm.System) -> None:
    """Leave the Lennard-Jones terms alone, without their long-range corrections."""
    base = nonbonded(system)
    base.setUseDispersionCorrection(False)
    for i in range(base.getNumParticles()):
        _, sigma, epsilon = base.getParticleParameters(i)
        base.setParticleParameters(i, 0.0, sigma, epsilon)
    for i in range(base.getNumExceptions()):
        a, b, _, sigma, epsilon = base.getExceptionParameters(i)
        base.setExceptionParameters(i, a, b, 0.0, sigma, epsilon)
    for force in system.getForces():
        if isinstance(force, mm.CustomNonbondedForce):
            force.setUseLongRangeCorrection(False)


def probe(context: mm.Context, system: mm.System, a: int, b: int) -> list[float]:
    """Return sigma and epsilon of one pair, solved from its energy at two distances."""
    count = system.getNumParticles()
    # Everything else sits on one point far away: overlapping particles give no finite energy, so
    # the energies are taken as forces on ``a`` alone, which the far particles do not touch.
    where = np.zeros((count, 3))
    where[:] = [1.0, 1.0, 1.0]
    where[:, 0] += 1e-3 * (np.arange(count) % 40)
    where[:, 1] += 1e-3 * (np.arange(count) // 40)
    values = []
    for r in (0.30, 0.45):
        where[a] = [3.0, 3.0, 3.0]
        where[b] = [3.0 + r, 3.0, 3.0]
        context.setPositions(where)
        forces = context.getState(getForces=True).getForces(asNumpy=True)
        pull = forces.value_in_unit(unit.kilojoule_per_mole / unit.nanometer)[a][0]
        values.append(-pull * r)  # -r F = 12 A/r^12 - 6 B/r^6 with F the force on a, along +x
    rows = np.array([[12 / r**12, -6 / r**6] for r in (0.30, 0.45)])
    twelve, six = np.linalg.solve(rows, np.array(values))
    return [float((twelve / six) ** (1 / 6)), float(six**2 / (4 * twelve))]


KINDS = {
    "equilibrate": equilibrate,
    "bulk": bulk_run,
    "stress": stress_run,
    "wall-equilibrate": wall_equilibrate,
    "wall": wall_run,
    "timing": timing,
    "survival": survival,
    "restart": restart,
    "check": check_model,
}


def main() -> None:
    """Run the job named on the command line and mark it done."""
    job = json.loads(Path(sys.argv[1]).read_text())
    folder = OUT / job["id"]
    folder.mkdir(parents=True, exist_ok=True)
    begun = time.time()
    found = KINDS[job["kind"]](job, folder)
    write_json(
        folder / "result.json",
        {
            "job": job,
            "found": found,
            "seconds": time.time() - begun,
            "openmm": mm.version.full_version,
            "platform": "CUDA",
            "gpu": os.environ.get("S4_GPU", ""),
        },
    )
    (folder / "DONE").write_text("done\n")


if __name__ == "__main__":
    main()
