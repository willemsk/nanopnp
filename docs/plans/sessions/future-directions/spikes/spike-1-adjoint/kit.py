"""Spike 1's kit: the cases, the meshes, the discrete problem and its solves past NUM-16.

Everything here is the program's own: the case, the mesh, the residual form, the Newton loop, the
gates and the quantities. The kit adds what the program has no door for: the ring as a symbolic
expression, a deformed mesh, a deposit carried with the material, and each term of the residual
under an explicit quadrature rule.
"""

from __future__ import annotations

import csv
import itertools
import json
import math
import os
import subprocess
import tempfile
import time
from collections.abc import Iterator, Mapping, Sequence
from contextlib import contextmanager
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any

import ngsolve as ngs
import numpy as np
import yaml

from nanopnp.charge.deposit import DepositedCharge, deposit
from nanopnp.charge.fields import (
    DEFAULT_AXIS_CUTOFF_NM,
    FIELD_QUADRATURE_ORDER,
    ChargeField,
    case_field,
)
from nanopnp.core.constants import ELEMENTARY_CHARGE
from nanopnp.geometry.region import derive_idealised_region
from nanopnp.io.vocabulary import VELOCITY, concentration_field_name
from nanopnp.mesh.adapter import MeshData
from nanopnp.mesh.generate import GeneratedMesh, generate
from nanopnp.mesh.primitives import ELECTROLYTE_DOMAINS
from nanopnp.mesh.quality import QualityReport, check_quality
from nanopnp.numerics.gates import FieldSampler, check_all
from nanopnp.numerics.measures import AXISYMMETRIC, FixedCharge
from nanopnp.numerics.newton import NewtonSettings, damped_newton
from nanopnp.physics import kernel
from nanopnp.physics.coupled import coupled_slots
from nanopnp.physics.distance import wall_distance
from nanopnp.physics.interface import ModelSolution
from nanopnp.physics.registry import case_model
from nanopnp.physics.spaces import set_boundary_values
from nanopnp.pipeline.case import loads_case, resolve
from nanopnp.post.indicator import axial_indicator
from nanopnp.post.reaction_flux import boundary_indicator
from nanopnp.post.stage import membrane_band
from nanopnp.solve.continuation import electrode_potential

HERE = Path(__file__).resolve().parent
CASES = HERE / "cases"
RESULTS = HERE / "results"

CACHE = Path(tempfile.gettempdir()) / "nanopnp-spike-1"
"""Converged base states, for the scripts of one machine; nothing here is a result."""

ORDER = 2
RADIUS_NM = 2.0
THICKNESS_NM = 6.0
BIAS_STEP_V = 0.05

WORKING: tuple[float, float | str] = (4.0, "auto")
FINER: tuple[float, float | str] = (2.0, 0.025)
COARSE: tuple[float, float | str] = (4.0, 0.35)
MESHES = {"working": WORKING, "finer": FINER, "coarse": COARSE}

STATES: dict[str, tuple[float, float]] = {
    "0.1M+100mV": (0.1, 0.1),
    "0.1M-100mV": (0.1, -0.1),
    "1M+100mV": (1.0, 0.1),
}
"""Each state's concentration in M and bias in V."""

BASE_CHARGE = {"q1": -0.05, "q2": 0.0, "q3": -4.0, "q4": 1.5, "q5": 3.0, "q6": 0.4}
"""The charge parameters at the base: C/m^2, C/m^2, e, and three lengths in nm."""

CHARGE_SCALE = {"q1": 0.05, "q2": 0.05, "q3": 4.0, "q4": 1.0, "q5": 1.0, "q6": 1.0}
SHAPES = ("s1", "s2", "s3", "s4", "s5")
CHARGES = tuple(BASE_CHARGE)
PARAMETERS = (*SHAPES, *CHARGES)
QUANTITIES = ("I", "I_Na", "Q")

RULES = {
    "poisson.stiffness": 3,
    "poisson.mobile_charge": 3,
    "poisson.fixed_charge": FIELD_QUADRATURE_ORDER,
    "poisson.surface_charge": 4,
    "flux:Na+": 3,
    "flux:Cl-": 3,
    "momentum.viscous": 3,
    "momentum.hoop": 7,
    "momentum.pressure": 7,
    "continuity": 7,
    "momentum.force": 3,
}
"""Each term's quadrature order: the one at which ``checks.py`` finds production bit for bit."""

DEPOSIT_RULE = 3
"""The rule of the fixed charge's term where the charge is a deposit, found the same way."""

EOF_RULE = 5
"""The rule of ``Measures.integrate`` at element order 2, which ``indicator_eof`` takes."""

UPDATE_FLOOR = 1.0e-11
"""Every solve of a test iterates until the undamped update is below this part of each field."""

Ngs = Any
"""An NGSolve object, or a value whose type the program leaves open: the wheel has no types."""


# --- records ---------------------------------------------------------------------------------


def commit() -> str:
    """Return the commit the scripts run at, marked where the tree is not clean."""

    def git(*words: str) -> str:
        return subprocess.run(
            ("git", *words), cwd=HERE, check=True, capture_output=True, text=True
        ).stdout.strip()

    dirty = "+" if git("status", "--porcelain", "--", ":(top)", ":(exclude)results") else ""
    return git("rev-parse", "HEAD") + dirty


def _plain(value: object) -> object:
    if isinstance(value, np.ndarray):
        return [_plain(item) for item in value.tolist()]
    if isinstance(value, np.generic):
        return value.item()
    if isinstance(value, Mapping):
        return {str(key): _plain(item) for key, item in value.items()}
    if isinstance(value, list | tuple):
        return [_plain(item) for item in value]
    return value


def write(name: str, record: Mapping[str, object]) -> Path:
    """Write one result as JSON beside the others and return its path."""
    RESULTS.mkdir(exist_ok=True)
    path = RESULTS / f"{name}.json"
    path.write_text(json.dumps(_plain({"commit": commit(), **record}), indent=1) + "\n")
    return path


@contextmanager
def core_hours(stage: str) -> Iterator[None]:
    """Append the stage's core time to the running log; every stage is one thread."""
    ngs.SetNumThreads(1)
    wall, core = time.perf_counter(), time.process_time()
    outcome = "failed"
    try:
        yield
        outcome = "done"
    finally:
        RESULTS.mkdir(exist_ok=True)
        path = RESULTS / "core-hours.csv"
        new = not path.exists()
        with path.open("a", newline="") as stream:
            log = csv.writer(stream, lineterminator="\n")
            if new:
                log.writerow(["when_utc", "stage", "outcome", "wall_s", "core_s", "core_hours"])
            spent = time.process_time() - core
            log.writerow(
                [
                    time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                    stage,
                    outcome,
                    f"{time.perf_counter() - wall:.1f}",
                    f"{spent:.1f}",
                    f"{spent / 3600.0:.4f}",
                ]
            )


# --- the case and its mesh -------------------------------------------------------------------


@dataclass(frozen=True)
class Pore:
    """A case resolved and meshed afresh, its labels asserted."""

    resolved: Ngs
    generated: GeneratedMesh

    @property
    def mesh(self) -> Ngs:
        """The NGSolve mesh."""
        return self.generated.ingested.mesh

    @property
    def data(self) -> MeshData:
        """The mesh's arrays, undeformed."""
        return self.generated.ingested.data


def case_text(
    *,
    concentration_M: float = 0.1,
    radius_nm: float = RADIUS_NM,
    thickness_nm: float = THICKNESS_NM,
    sizes: tuple[float, float | str] = WORKING,
    grid: bool = False,
) -> str:
    """Return a case of the spike: the file of T or of T-grid with the values given."""
    source = CASES / f"{'T-grid' if grid else 'T-0.1M'}.case.yaml"
    document = yaml.safe_load(source.read_text())
    document["electrolyte"]["concentration_M"] = concentration_M
    document["geometry"]["pore"]["radius_nm"] = radius_nm
    document["geometry"]["membrane"]["thickness_nm"] = thickness_nm
    document["numerics"]["mesh"] = {"maxh_nm": sizes[0], "wall_h_nm": sizes[1]}
    return yaml.safe_dump(document, sort_keys=False)


def build(
    *,
    check_labels: bool = True,
    **options: Ngs,
) -> Pore:
    """Resolve a case of the spike and generate its mesh by stage 6's own route."""
    document = loads_case(case_text(**options), source="spike 1", base=CASES)
    resolved = resolve(document, base=CASES)
    geometry = document.geometry
    record = derive_idealised_region(geometry.pore, geometry.membrane, geometry.reservoir)
    with tempfile.TemporaryDirectory() as directory:
        generated = generate(record, resolved, Path(directory))
    pore = Pore(resolved, generated)
    if check_labels:
        assert_labels(pore.mesh, geometry.pore.radius_nm, geometry.membrane.thickness_nm)
    return pore


def labels(mesh: Ngs, radius_nm: float, thickness_nm: float) -> dict[str, float]:
    """Return the seams' length and the length of any electrode that lies on a mouth."""
    half = 0.5 * thickness_nm

    def length(name: str) -> float:
        return float(ngs.Integrate(ngs.CF(1.0), mesh, definedon=mesh.Boundaries(name)))

    on_mouth = ngs.IfPos(1e-6 - ngs.sqrt((ngs.sqrt(ngs.y**2) - half) ** 2), 1.0, 0.0) * ngs.IfPos(
        radius_nm - ngs.x, 1.0, 0.0
    )
    stray = float(ngs.Integrate(on_mouth, mesh, definedon=mesh.Boundaries("cis|trans")))
    return {"interface_nm": length("interface"), "electrode_on_mouth_nm": stray}


def assert_labels(mesh: Ngs, radius_nm: float, thickness_nm: float) -> None:
    """Refuse a fresh mesh whose seams are not both mouths, or that has an electrode on one."""
    found = labels(mesh, radius_nm, thickness_nm)
    if abs(found["interface_nm"] - 2.0 * radius_nm) > 1e-9 or found["electrode_on_mouth_nm"] != 0.0:
        raise RuntimeError(f"the seams of a {radius_nm} by {thickness_nm} nm pore: {found}")


# --- the discrete problem --------------------------------------------------------------------


def problem(state: str, sizes: tuple[float, float | str] = WORKING, **options: Ngs) -> Problem:
    """Return the problem a state of the base is posed in, on a mesh of its own."""
    concentration_M, _ = STATES[state]
    grid = options.get("ring") == "grid"
    return Problem(build(concentration_M=concentration_M, sizes=sizes, grid=grid), **options)


def ring_field() -> ChargeField:
    """Return the ring as production takes it: the grid of T-grid's case."""
    document = loads_case(case_text(grid=True), source="spike 1", base=CASES)
    return case_field(document.inputs.charge.form)


@dataclass(frozen=True)
class Piece:
    """One term of the residual under its explicit rule."""

    name: str
    integral: Ngs
    reads_distance: bool


@dataclass
class State:
    """A converged state of the base, with the Newton record that reached it."""

    label: str
    bias_V: float
    vector: Ngs
    values: dict[str, float]
    record: dict[str, object] = field(default_factory=dict)


class Problem:
    """One case on one mesh: solvable at any parameters, on the mesh deformed by the shapes.

    Parameters
    ----------
    ring
        ``symbolic`` for T, ``grid`` for T-grid, ``deposit`` for T-dep.
    carried
        Whether a deposit's elements keep their charge under a deformation, or their density.
    smoothing_nm
        The mollifying pass's length, or None for the production chain.
    """

    def __init__(
        self,
        pore: Pore,
        *,
        ring: str = "symbolic",
        carried: bool = True,
        smoothing_nm: float | None = None,
    ) -> None:
        self.pore, self.ring, self.carried, self.smoothing_nm = pore, ring, carried, smoothing_nm
        self.resolved, self.mesh, self.data = pore.resolved, pore.mesh, pore.data
        self.model = case_model(self.resolved)
        self.measures = AXISYMMETRIC.at_order(ORDER)
        self.half_nm = 0.5 * float(self.resolved.membrane.thickness_nm)
        self.radius_nm = float(self.resolved.pore.radius_nm)
        # The samplers locate their points on the undeformed mesh, once, before any deformation.
        for materials in (None, ELECTROLYTE_DOMAINS):
            _ = FieldSampler.shared(self.mesh, materials=materials).located
        self.vertex_space = ngs.VectorH1(self.mesh, order=1)
        self.deformation = ngs.GridFunction(self.vertex_space, name="deformation")
        self.amplitudes = np.zeros(len(SHAPES))
        self.fields: dict[str, Ngs] = {}
        self.distance = self.production_distance()
        self.parameters = {name: ngs.Parameter(value) for name, value in BASE_CHARGE.items()}
        self.density = self._ring_density()
        self.space = self.model.space(self.mesh)
        self.names = [declared.name for declared in self.model.fields]
        self.state = ngs.GridFunction(self.space, name="state")
        self.increment = ngs.GridFunction(self.space, name="increment")
        self.residual = ngs.BilinearForm(self.space)
        self.residual += self.model.residual_form(self.space, self.measures, **self.keywords())
        self.gates = self.model.gates(
            self.mesh, self.state, self.measures, increment=self.increment
        )
        self.eof_indicator = axial_indicator(
            self.mesh,
            lower_nm=membrane_band(self.data)[0],
            upper_nm=membrane_band(self.data)[1],
            order=ORDER,
        )
        self.flux_weights = self._flux_weights()
        self.newton_steps = 0

    # -- its coefficients

    def production_distance(self) -> Ngs:
        """Return the program's own distance field on the mesh as it is deformed now."""
        return wall_distance(
            self.mesh,
            self.resolved.wall_distance_sources,
            order=ORDER,
            max_distance_nm=self.resolved.wall_distance_max_nm,
            smoothing_length_nm=self.smoothing_nm,
        )

    def symbolic_ring_C_m3(self) -> Ngs:
        """Return ``gaussian_ring`` as an expression, projected to a volume density in C/m^3.

        The formula and the axis guard are ``charge/fields.py``'s, in the parameters q3 to q6.
        """
        q = self.parameters
        width_m = q["q6"] * 1e-9
        distance2 = ((ngs.x - q["q5"]) ** 2 + (ngs.y - q["q4"]) ** 2) * 1e-18
        areal = (
            q["q3"] * ELEMENTARY_CHARGE / (ngs.pi * width_m**2) * ngs.exp(-distance2 / width_m**2)
        )
        projected = areal / (2.0 * ngs.pi * ngs.x * 1e-9)
        return ngs.IfPos(ngs.x - DEFAULT_AXIS_CUTOFF_NM, projected, 0.0)

    def _ring_density(self) -> FixedCharge:
        if self.ring == "symbolic":
            return FixedCharge(self.symbolic_ring_C_m3(), FIELD_QUADRATURE_ORDER)
        source = ring_field()
        if self.ring == "grid":
            return source.fixed_charge_C_m3()
        self.deposit = deposit(source.grid, self.data, ORDER)
        self.deposited = DepositedCharge.bind(self.deposit, self.mesh)
        bound = self.deposited.fixed_charge_C_m3()
        factor = self.carry_factor() if self.carried else 1.0
        return FixedCharge(bound.density * factor, bound.rule_order)

    def carry_factor(self, *, radius: bool = True) -> Ngs:
        """Return ``r0 / (r det F)``, or ``1 / det F`` alone, as fields of the deformed mesh."""
        moved = self.deformation
        inverse = ngs.Det(ngs.Id(2) - ngs.grad(moved))
        return inverse * (ngs.x - moved[0]) / ngs.x if radius else inverse

    def keywords(self) -> dict[str, Ngs]:
        """Return the coefficients of the residual form, as the solve takes them."""
        scales = self.model.scales
        slope = self.parameters["q2"] * ngs.y / self.half_nm
        return {
            "wall_distance_nm": self.distance,
            "fixed_charge": self.density.scaled(1.0 / scales.charge_density_C_m3),
            "surface_charge": (self.parameters["q1"] + slope) / scales.surface_charge_C_m2,
            "surface_charge_boundary": "wall",
        }

    # -- its parameters

    def set_shape(self, amplitudes: Sequence[float] | None = None) -> None:
        """Deform the mesh by the five fields at these amplitudes, in nm; rebuild the distance."""
        self.amplitudes[:] = 0.0 if amplitudes is None else amplitudes
        self.deform()
        self.distance.vec.data = self.production_distance().vec

    def deform(self) -> None:
        """Apply the present amplitudes to the mesh, leaving the distance field as it is."""
        self.deformation.vec[:] = 0.0
        for amplitude, name in zip(self.amplitudes, SHAPES, strict=True):
            if amplitude != 0.0:
                self.deformation.vec.data += float(amplitude) * self.fields[name].vec
        self.mesh.SetDeformation(self.deformation)

    def set_charge(self, offsets: Mapping[str, float] | None = None) -> None:
        """Set each charge parameter to its base value plus an offset in its scale."""
        for name, parameter in self.parameters.items():
            moved = 0.0 if offsets is None else offsets.get(name, 0.0)
            parameter.Set(BASE_CHARGE[name] + moved * CHARGE_SCALE[name])

    def set_point(self, direction: Mapping[str, float], step: float) -> None:
        """Move from the base by ``step`` along a direction in the parameters' scales."""
        self.set_charge({name: step * direction.get(name, 0.0) for name in CHARGES})
        self.set_shape([step * direction.get(name, 0.0) for name in SHAPES])

    def moved_data(self) -> MeshData:
        """Return the mesh's arrays with each vertex where the deformation puts it."""
        count = self.data.vertices.shape[0]
        moved = np.asarray(self.deformation.vec.FV().NumPy()).reshape(2, count).T
        return replace(self.data, vertices=self.data.vertices + moved)

    def quality(self) -> QualityReport:
        """Gate the quality of the mesh as it is deformed now."""
        return check_quality(self.moved_data(), where="the deformed mesh")

    # -- its solves

    def set_bias(self, bias_V: float) -> None:
        """Write the electrodes' potential into the state."""
        values = electrode_potential(
            self.mesh,
            ground=self.resolved.ground,
            bias_V=bias_V,
            ratio=None,
            thermal_V=self.model.scales.potential_V,
        )
        potential = self.state.components[0]
        set_boundary_values(potential, values, self.mesh.Boundaries("cis|trans"))

    def reach(self, label: str, bias_V: float) -> State:
        """Solve from zero bias in steps of 50 mV by the model's own solve, then past NUM-16."""
        count = round(abs(bias_V) / BIAS_STEP_V)
        solution: ModelSolution | None = None
        iterations = []
        for step in range(count + 1):
            bias = math.copysign(step * BIAS_STEP_V, bias_V)
            solution = self.model.solve(
                self.mesh,
                self.measures,
                potential_values=electrode_potential(
                    self.mesh,
                    ground=self.resolved.ground,
                    bias_V=bias,
                    ratio=None,
                    thermal_V=self.model.scales.potential_V,
                ),
                initial=solution,
                settings=self.resolved.newton,
                solver=self.resolved.linear_solver,
                **self.keywords(),
            )
            iterations.append(solution.newton.iterations)
        assert solution is not None
        self.state.vec.data = solution.state.vec
        updates = self.polish()
        vector = self.state.vec.CreateVector()
        vector.data = self.state.vec
        record = {"iterations_per_bias": iterations, "last_updates": updates}
        return State(label, bias_V, vector, self.values(), record)

    def base(self, label: str) -> State:
        """Return a base state, reached from zero bias or read back from this machine's cache.

        A state read back takes the undamped steps again, so it is held to the same update.
        """
        concentration_M, bias_V = STATES[label]
        if not math.isclose(self.resolved.concentration_M, concentration_M):
            raise RuntimeError(f"the case is at {self.resolved.concentration_M} M, not {label}")
        words = (self.data.content_hash[:16], self.ring, str(self.carried), str(self.smoothing_nm))
        path = CACHE / f"{'-'.join(words)}-{label}.npy"
        if not path.exists():
            found = self.reach(label, bias_V)
            CACHE.mkdir(parents=True, exist_ok=True)
            partial = path.with_suffix(f".{os.getpid()}.npy")
            np.save(partial, np.asarray(found.vector.FV().NumPy()))
            partial.replace(path)
            return found
        self.state.vec.FV().NumPy()[:] = np.load(path)
        updates = self.polish()
        vector = self.state.vec.CreateVector()
        vector.data = self.state.vec
        return State(
            label, bias_V, vector, self.values(), {"cached": True, "last_updates": updates}
        )

    def solve_from(self, start: Ngs) -> list[float]:
        """Solve afresh at the present parameters from ``start``; return the last updates.

        The program's damped loop runs first, with its gates, from an undamped step and with its
        absolute floor at zero; undamped steps follow until each field's update is below 1e-11.
        """
        self.state.vec.data = start
        settings = NewtonSettings(
            initial_damping=1.0,
            max_iterations=self.resolved.newton.max_iterations,
            relative_tolerance=self.resolved.newton.relative_tolerance,
            absolute_tolerance=0.0,
        )
        state_gates, increment_gates = self.gates
        result = damped_newton(
            self.residual,
            self.state,
            settings=settings,
            solver=self.resolved.linear_solver,
            state_gates=state_gates,
            increment=self.increment,
            increment_gates=increment_gates,
        )
        self.newton_steps += result.iterations
        return self.polish()

    def polish(self, limit: int = 12) -> list[float]:
        """Take undamped Newton steps until every field's update is below 1e-11 of the field."""
        free = self.space.FreeDofs()
        projector = ngs.Projector(free, True)
        residual = self.state.vec.CreateVector()
        step = ngs.GridFunction(self.space)
        updates: list[float] = []
        while True:
            self.residual.Apply(self.state.vec, residual)
            projector.Project(residual)
            self.residual.AssembleLinearization(self.state.vec)
            step.vec.data = self.residual.mat.Inverse(free, inverse="umfpack") * residual
            self.state.vec.data -= step.vec
            self.newton_steps += 1
            updates.append(
                max(
                    ngs.Norm(part.vec) / ngs.Norm(whole.vec)
                    for part, whole in zip(step.components, self.state.components, strict=True)
                )
            )
            if updates[-1] < UPDATE_FLOOR:
                check_all(self.gates[0])
                return updates
            if len(updates) >= limit:
                raise RuntimeError(f"the undamped update stalls at {updates}")

    def solution(self) -> ModelSolution:
        """Return the present state as the program's own record of a solve."""
        words = self.keywords()
        return ModelSolution(
            model=self.model,
            space=self.space,
            state=self.state,
            newton=None,  # type: ignore[arg-type]
            residual=self.residual,
            wall_distance_nm=self.distance,
            solid_fraction=None,
            solid_fraction_gradient=None,
            fixed_charge=words["fixed_charge"],
        )

    # -- its quantities

    def _flux_weights(self) -> dict[str, Ngs]:
        # NUM-25's indicator in each ion's block, times what turns its flux into amperes.
        scale = self.measures.azimuthal_factor * self.model.scales.current_A
        weights = {}
        for quantity, species in (("I", self.model.species), ("I_Na", ("Na+",))):
            total = self.state.vec.CreateVector()
            total[:] = 0.0
            for name in species:
                block = self.names.index(concentration_field_name(name))
                valence = float(self.model.electrolyte.ion(name).valence)
                indicator = boundary_indicator(self.space, "cis", component=block)
                total.data += valence * scale * indicator.vec
            weights[quantity] = total
        return weights

    def eof_integrand(self, velocity: Ngs) -> Ngs:
        """Return ``Q``'s integral in SI under its explicit rule, for a velocity or its test."""
        scale = self.measures.azimuthal_factor * self.model.scales.volumetric_flow_m3_s
        density = scale * ngs.InnerProduct(velocity, ngs.grad(self.eof_indicator))
        return density * ngs.x * volume(EOF_RULE, self.mesh.Materials(self.model.fluid))

    def values(self) -> dict[str, float]:
        """Return ``I`` and ``I_Na`` in A, by the reaction flux on cis, and ``Q`` in m^3/s."""
        residual = self.state.vec.CreateVector()
        self.residual.Apply(self.state.vec, residual)
        found = {
            name: float(ngs.InnerProduct(residual, weight))
            for name, weight in self.flux_weights.items()
        }
        velocity = self.state.components[self.names.index(VELOCITY)]
        found["Q"] = float(ngs.Integrate(self.eof_integrand(velocity), self.mesh))
        return found

    # -- its terms

    def split(self, functions: Sequence[Ngs]) -> dict[str, Ngs]:
        """Return a product space's functions by field name."""
        return dict(zip(self.names, functions, strict=True))

    def pieces(
        self,
        trial: Mapping[str, Ngs],
        tests: Mapping[str, Ngs],
        *,
        rules: Mapping[str, int | None] | None = None,
    ) -> list[Piece]:
        """Return the residual's terms at ``trial`` tested by ``tests``, each under its own rule.

        Parameters
        ----------
        rules
            The order of each term, by slot; None in it takes production's integral as it stands,
            whose rule NGSolve estimates again for each derivative.
        """
        words = self.keywords()
        context = self.model.context(self.mesh, self.measures, trial=trial, tests=tests, **words)
        charge = words["fixed_charge"]
        orders: dict[str, int | None] = dict(self.rules if rules is None else rules)
        found = []
        for slot in coupled_slots(self.model.species, self.names, charge.rule_order, {}):
            closed = kernel.integrand(context.terms, slot, context)
            if closed is None:
                continue
            order = orders[slot.name]
            compiled = closed.Compile(realcompile=False)
            region = None if slot.domain == "omega" else context.fluid
            if order is None:
                # Production's own integral: its bonus orders, and NGSolve's estimate under them.
                (_, integral), *_ = kernel.integrals(context.terms, (slot,), context)
            elif slot.kind == "surface":
                integral = compiled * ngs.x * surface(order, context.inputs.surface_region)
            else:
                integral = compiled * ngs.x * volume(order, region)
            reads = slot.name.startswith(("flux:", "momentum.viscous", "momentum.hoop"))
            found.append(Piece(slot.name, integral, reads))
        return found

    @property
    def rules(self) -> dict[str, int]:
        """The explicit rules of this problem's terms; a deposit's charge takes its own."""
        if self.ring != "deposit":
            return RULES
        return {**RULES, "poisson.fixed_charge": DEPOSIT_RULE}

    def fluid_region(self) -> Ngs:
        """Return the fluid's materials as a region of the mesh."""
        return self.mesh.Materials(self.model.fluid)


def volume(order: int, region: Ngs = None) -> Ngs:
    """Return ``dx`` under the rule of an order."""
    options = {} if region is None else {"definedon": region}
    return ngs.dx(intrules={ngs.TRIG: ngs.IntegrationRule(ngs.TRIG, order)}, **options)


def surface(order: int, region: Ngs) -> Ngs:
    """Return ``ds`` on a boundary under the rule of an order."""
    return ngs.ds(intrules={ngs.SEGM: ngs.IntegrationRule(ngs.SEGM, order)}, definedon=region)


def summed(pieces: Sequence[Piece]) -> Ngs:
    """Return the sum of the terms' integrals."""
    total = pieces[0].integral
    for piece in pieces[1:]:
        total = total + piece.integral
    return total


def orders_of(remainders: Sequence[float], floor: float = 0.0) -> list[float | None]:
    """Return the order of each halving; None where either remainder is at or under the floor."""
    return [
        math.log2(a / b) if a > floor and b > floor else None
        for a, b in itertools.pairwise(remainders)
    ]


def falls(orders: Sequence[float | None], least: float = 1.9) -> bool:
    """Return whether three consecutive halvings each fall at an order of at least ``least``."""
    return any(
        all(value is not None and value >= least for value in orders[k : k + 3])
        for k in range(len(orders) - 2)
    )


def say(text: str) -> None:
    """Report progress on the terminal."""
    print(f"[{time.strftime('%H:%M:%S')}] {text}", flush=True)
