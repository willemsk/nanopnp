"""Spike 5c's bench: the pipeline's own mesh, distance and gates, then solves through the library.

A solve here calls ``CoupledModel.solve`` itself, because no case states these models. Everything
before it is the solve stage's: the resolved case, the gated mesh, the wall-distance field and its
gate. The state gates (positivity, packing) and the increment cap are the model's own, inside the
solve. Charge conservation is a gate of a deposited charge, and no case here deposits one.
"""

from __future__ import annotations

import csv
import hashlib
import json
import logging
import math
import os
import subprocess
import sys
import time
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import TYPE_CHECKING, Any

SPIKE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE / "extension"))

import yaml  # noqa: E402
from nanopnp_spike5c import (  # noqa: E402
    ANION_FITS,
    CATION_FITS,
    Buffer,
    BufferModel,
    MixtureIon,
    ReactingModel,
    Reservoirs,
    TraceModel,
    Tracer,
    conserved_fluxes,
    further_species,
    trace_model,
)

from nanopnp import Case, Session, Store  # noqa: E402
from nanopnp.core.constants import FARADAY, thermal_voltage  # noqa: E402
from nanopnp.geometry.pore import CylinderPore  # noqa: E402
from nanopnp.io.vocabulary import concentration_field_name  # noqa: E402
from nanopnp.mesh.ingest import deployed_mesh  # noqa: E402
from nanopnp.numerics.iterative import SplitGmres  # noqa: E402
from nanopnp.numerics.measures import AXISYMMETRIC, Measures  # noqa: E402
from nanopnp.physics.coupled_model import CoupledModel  # noqa: E402
from nanopnp.physics.interface import ModelSolution  # noqa: E402
from nanopnp.physics.registry import case_model  # noqa: E402
from nanopnp.post import qoi  # noqa: E402
from nanopnp.post.indicator import axial_indicator, lumen_band  # noqa: E402
from nanopnp.solve.continuation import electrode_potential  # noqa: E402
from nanopnp.solve.state import check_wall_distance, wall_distance_field  # noqa: E402

if TYPE_CHECKING:
    from nanopnp.core.typing import Expression, FESpace, GridFunction, Mesh, Option
    from nanopnp.pipeline.case import ResolvedCase

log = logging.getLogger("spike5c")

CASES = SPIKE / "cases"
RESULTS = SPIKE / "results"
DATA = SPIKE / "data"
HOURS = RESULTS / "core-hours.csv"

SALT_M = 0.15
"""Parts I and II's main salt (the brief)."""

RADIUS_NM = 2.0
RESERVOIR_NM = 20.0

MESHES: Mapping[str, tuple[float, float | str]] = {
    "working": (4.0, "auto"),
    "level3": (1.0, 0.05),
    "level4": (0.5, 0.025),
}
"""K1's working mesh, third level and finest level (Spike 5a's brief, *The cases*)."""

THREADS = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS")


def require_one_thread() -> None:
    """Refuse to solve unless the environment pins every run to one thread."""
    loose = [name for name in THREADS if os.environ.get(name) != "1"]
    if loose:
        raise SystemExit(f"Set {', '.join(loose)} to 1. Every solve runs on one thread.")


def begin(name: str) -> None:
    """Pin the threads, start the log, and note the hours of this process when it ends."""
    require_one_thread()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
    log.info("%s starts on commit %s", name, commit())


def log_hours(task: str, wall: float, cpu: float) -> None:
    """Append one row to the running tally of ``results/core-hours.csv``."""
    fresh = not HOURS.exists()
    with HOURS.open("a", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        if fresh:
            writer.writerow(["task", "wall_s", "cpu_s"])
        writer.writerow([task, f"{wall:.1f}", f"{cpu:.1f}"])


class Tally:
    """A context that adds its wall and processor seconds to the tally, whether it ends or fails."""

    def __init__(self, task: str) -> None:
        self.task = task

    def __enter__(self) -> Tally:
        self.wall, self.cpu = time.perf_counter(), time.process_time()
        return self

    def __exit__(self, *_: object) -> None:
        log_hours(self.task, time.perf_counter() - self.wall, time.process_time() - self.cpu)


def commit() -> str:
    """Return the commit the scripts run on, marked where the tree differs from it."""

    def git(*words: str) -> str:
        return subprocess.run(
            ["git", *words], cwd=SPIKE, capture_output=True, text=True, check=True
        ).stdout.strip()

    dirty = git("status", "--porcelain", "--", "src", str(SPIKE / "extension"))
    return git("rev-parse", "--short=12", "HEAD") + ("+changes" if dirty else "")


def record_header(script: str) -> dict[str, Any]:
    """Return what identifies a library run: the commit, the script and the models' file."""
    models = (SPIKE / "extension" / "nanopnp_spike5c.py").read_bytes()
    return {
        "commit": commit(),
        "script": script,
        "models_sha256": hashlib.sha256(models).hexdigest()[:16],
        "threads": 1,
    }


def write_json(path: Path, content: object) -> None:
    """Write a record as indented JSON."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(content, indent=1, default=float) + "\n", encoding="utf-8")


def write_csv(path: Path, rows: Sequence[Mapping[str, Any]]) -> None:
    """Write rows whose columns are the union of their keys, in order of first use."""
    header = list(dict.fromkeys(key for row in rows for key in row))
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=header, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


# -- the case and what the solve stage builds before a solve -----------------------------------


@dataclass
class Bench:
    """One case's mesh with what the solve stage builds and gates before it solves."""

    name: str
    resolved: ResolvedCase
    mesh: Mesh
    mesh_hash: str
    distance: Expression
    wall_distance: Mapping[str, Any]
    measures: Measures
    indicator: GridFunction
    length_nm: float
    supplied: Mapping[str, Any] = field(default_factory=dict)
    """What the ladder's last rung hands a solve beside the potential, the distance and the wall."""

    @property
    def v1(self) -> CoupledModel:
        """Return ``epnp-ns`` as the program builds it for this case, from unpatched source."""
        model = case_model(self.resolved)
        assert type(model) is CoupledModel
        return model

    def potential(self, bias_V: float) -> Expression:
        """Return the potential's essential data at a bias, as the ladder's last rung sets it."""
        return electrode_potential(
            self.mesh,
            ground=self.resolved.ground,
            bias_V=bias_V,
            ratio=None,
            thermal_V=thermal_voltage(self.resolved.temperature_K),
        )

    def surface_charge(self, model: CoupledModel) -> Expression | None:
        """Return the case's wall charge in the model's units, or None where it is zero."""
        import ngsolve as ngs

        charge = self.resolved.wall_charge_C_m2
        return None if charge == 0.0 else ngs.CF(charge / model.scales.surface_charge_C_m2)

    def summary(self) -> dict[str, Any]:
        """Return the mesh's identity and the gates it passed."""
        return {
            "mesh": self.name,
            "mesh_hash": self.mesh_hash,
            "elements": int(self.mesh.ne),
            "vertices": int(self.mesh.nv),
            "wall_distance": dict(self.wall_distance),
        }


def k1_case(mesh: str, *, salt_M: float = SALT_M, length_nm: float = 6.0, **edits: Option) -> Case:
    """Return K1's case on one of its meshes."""
    maxh_nm, wall_h_nm = MESHES[mesh]
    return Case.load(CASES / "k1.case.yaml").with_(
        {
            "name": f"spike5c-k1-{mesh}-{length_nm:g}nm".replace(".", "p"),
            "electrolyte.concentration_M": salt_M,
            "geometry.membrane.thickness_nm": length_nm,
            "numerics.mesh.maxh_nm": maxh_nm,
            "numerics.mesh.wall_h_nm": wall_h_nm,
            **edits,
        }
    )


def prepare(
    case: Case, work: Path, *, name: str, length_nm: float, band: tuple[float, float] | None = None
) -> Bench:
    """Return a case's bench: the program's mesh, its distance field and both of their gates.

    ``deployed_mesh`` gates the mesh's quality and names, and ``check_wall_distance`` the distance.
    """
    inputs = Session(Store(work / "store")).inputs(case, "solve")
    resolved = inputs.resolved
    ingested = deployed_mesh(resolved, inputs.upstream.get("mesh"))
    mesh = ingested.mesh
    measures = AXISYMMETRIC.at_order(2)
    distance = wall_distance_field(resolved, mesh, order=2)
    measured = check_wall_distance(resolved, mesh, distance, coordinates=("r", "z"))
    assert measured is not None
    lower, upper = band or lumen_band(
        CylinderPore(
            pore_radius_nm=RADIUS_NM,
            membrane_thickness_nm=length_nm,
            reservoir_radius_nm=RESERVOIR_NM,
        )
    )
    indicator = axial_indicator(mesh, lower_nm=lower, upper_nm=upper)
    return Bench(
        name=name,
        resolved=resolved,
        mesh=mesh,
        mesh_hash=ingested.content_hash,
        distance=distance,
        wall_distance=measured.summary(),
        measures=measures,
        indicator=indicator,
        length_nm=length_nm,
    )


def k1_bench(
    mesh: str, work: Path, *, salt_M: float = SALT_M, length_nm: float = 6.0, **edits: Option
) -> Bench:
    """Return K1's bench on one of its meshes."""
    case = k1_case(mesh, salt_M=salt_M, length_nm=length_nm, **edits)
    return prepare(case, work, name=mesh, length_nm=length_nm)


# -- the species and the buffers ---------------------------------------------------------------

TRACER_D0_M2_S = 0.8e-9
"""A tracer's diffusivity at infinite dilution (the brief, *A tracer*)."""

FURTHER_M = 0.015
"""Each further species' concentration in both reservoirs (the brief's table)."""

NEUTRAL = Tracer("N0", 0, TRACER_D0_M2_S)
CATION = Tracer("T+", 1, TRACER_D0_M2_S)
SECOND_CATION = MixtureIon("M+", CATION_FITS)
SECOND_ANION = MixtureIon("X-", ANION_FITS)


@dataclass(frozen=True)
class Mixture:
    """One of Part I's models: its further species and both reservoirs' composition, in M."""

    further: tuple[Tracer | MixtureIon, ...]
    reservoir_M: Mapping[str, float]


MIXTURES: Mapping[str, Mixture] = {
    "A2": Mixture((), {"Na+": SALT_M, "Cl-": SALT_M}),
    "A3": Mixture((NEUTRAL,), {"Na+": SALT_M, "Cl-": SALT_M, "N0": FURTHER_M}),
    "A4": Mixture(
        (NEUTRAL, CATION),
        {"Na+": SALT_M, "Cl-": SALT_M + FURTHER_M, "N0": FURTHER_M, "T+": FURTHER_M},
    ),
    "A3m": Mixture((SECOND_CATION,), {"Na+": SALT_M, "Cl-": SALT_M + FURTHER_M, "M+": FURTHER_M}),
    "A4m": Mixture(
        (SECOND_CATION, SECOND_ANION),
        {"Na+": SALT_M, "Cl-": SALT_M, "M+": FURTHER_M, "X-": FURTHER_M},
    ),
}


def mixture_model(bench: Bench, mixture: Mixture) -> tuple[CoupledModel, dict[str, float]]:
    """Return a model of Part I and its reservoir values over the model's concentration."""
    v1 = bench.v1
    # A2 is the program's own object: nothing of the extension touches it.
    model = further_species(v1, mixture.further) if mixture.further else v1
    values = {name: value / v1.concentration_M for name, value in mixture.reservoir_M.items()}
    charge = math.fsum(
        ion.valence * mixture.reservoir_M[ion.name] for ion in model.electrolyte.species
    )
    if abs(charge) > 1.0e-12:
        raise ValueError(f"The reservoirs carry a charge of {charge} M.")
    return model, values


def load_buffer(name: str) -> Buffer:
    """Return one buffer of ``data/buffers.yaml`` with water's constants beside it."""
    document = yaml.safe_load((DATA / "buffers.yaml").read_text(encoding="utf-8"))
    water, given = document["water"], document["buffers"][name]

    def species(node: Mapping[str, Any]) -> Tracer:
        return Tracer(node["name"], int(node["z"]), float(node["D0_m2_s"]["value"]))

    return Buffer(
        name=name,
        acid=species(given["acid"]),
        base=species(given["base"]),
        hydrogen=species(water["hydrogen"]),
        hydroxide=species(water["hydroxide"]),
        K_a_M=10.0 ** -float(given["pK_a"]["value"]),
        K_w_M2=10.0 ** -float(water["pK_w"]["value"]),
        dissociation_per_s=float(given["dissociation_per_s"]["value"]),
        recombination_per_M_s=float(water["recombination_per_M_s"]["value"]),
    )


TRIS, ACETATE = "tris-like", "acetate-like"

RESERVOIRS: Mapping[str, Reservoirs] = {
    TRIS: Reservoirs(SALT_M, 0.015, 7.5),
    ACETATE: Reservoirs(SALT_M, 0.010, 4.0),
}
"""The brief's table of the two buffers."""


def buffer_model(bench: Bench, name: str, **changes: Option) -> BufferModel:
    """Return Bf for one buffer; ``changes`` go to its reservoirs, ``regulated`` to the wall."""
    regulated = changes.pop("regulated", None)
    reservoirs = replace(RESERVOIRS[name], **changes)
    built = trace_model(
        BufferModel,
        bench.v1,
        load_buffer(name),
        reservoirs,
        total_scale_M=RESERVOIRS[name].total_M,
        regulated=regulated,
    )
    assert isinstance(built, BufferModel)
    return built


def reacting_model(bench: Bench, name: str, rate_factor: float, **changes: Option) -> ReactingModel:
    """Return F4 for one buffer at one factor on both rates."""
    built = trace_model(
        ReactingModel,
        bench.v1,
        load_buffer(name),
        replace(RESERVOIRS[name], **changes),
        rate_factor=rate_factor,
    )
    assert isinstance(built, ReactingModel)
    return built


# -- one solve ---------------------------------------------------------------------------------


@dataclass
class Solved:
    """One solve: its state, what Newton did, and the linear solver's record where it keeps one."""

    model: CoupledModel
    solution: ModelSolution
    bias_V: float
    seconds: float
    gmres: list[int] = field(default_factory=list)
    reservoir: Mapping[str, float] | None = None

    @property
    def iterations(self) -> int:
        """Return the Newton iterations."""
        assert self.solution.newton is not None
        return self.solution.newton.iterations

    def record(self) -> dict[str, Any]:
        """Return the solve's own record."""
        newton = self.solution.newton
        assert newton is not None
        found: dict[str, Any] = {
            "bias_V": self.bias_V,
            "unknowns": int(self.solution.space.ndof),
            "free_unknowns": int(self.solution.space.FreeDofs().NumSet()),
            "converged": newton.converged,
            "iterations": newton.iterations,
            "final_update": newton.history[-1].update if newton.history else None,
            "residual": newton.residual,
            "forced_steps": newton.forced_steps,
            "minimum_damping": newton.minimum_damping_used,
            "seconds": self.seconds,
        }
        if self.gmres:
            found["gmres"] = list(self.gmres)
            found["gmres_mean"] = sum(self.gmres) / len(self.gmres)
        return found


def solve(  # noqa: PLR0913
    bench: Bench,
    model: CoupledModel,
    bias_V: float,
    *,
    start: Solved | ModelSolution | None = None,
    reservoir: Mapping[str, float] | None = None,
    iterative: bool = False,
    surface_charge: Expression | None = None,
    initial: Mapping[str, float] | None = None,
    charged: bool = True,
) -> Solved:
    """Solve one point through ``CoupledModel.solve``, from a state or cold.

    Parameters
    ----------
    reservoir
        The essential value of each species over the model's concentration, for v1's own rows.
    iterative
        Use ``SplitGmres`` in place of the direct solver.
    surface_charge
        A wall charge in the model's units, in place of the case's.
    initial
        Values of the further fields to start a cold solve from, in place of the reservoirs'.
    charged
        False leaves the wall without its charge.
    """
    built: list[SplitGmres] = []

    def split(space: FESpace) -> SplitGmres:
        built.append(SplitGmres(space, bench.measures))
        return built[-1]

    options: dict[str, Any] = {}
    if reservoir is not None:
        options["concentration_values"] = dict(reservoir)
        options["initial_concentrations"] = dict(reservoir)
    elif initial is not None:
        options["initial_concentrations"] = dict(initial)
    if start is not None:
        options["initial"] = start.solution if isinstance(start, Solved) else start
    charge = surface_charge if surface_charge is not None else bench.surface_charge(model)
    began = time.perf_counter()
    solution = model.solve(
        bench.mesh,
        bench.measures,
        potential_values=bench.potential(bias_V),
        wall_distance_nm=bench.distance,
        surface_charge=charge if charged else None,
        settings=bench.resolved.newton,
        **bench.supplied,
        **({"solver": split} if iterative else {}),
        **options,
    )
    done = Solved(model, solution, bias_V, time.perf_counter() - began, reservoir=reservoir)
    done.gmres = [count for each in built for count in each.iterations]
    return done


# -- what is read off a state ------------------------------------------------------------------


def functions_of(solution: ModelSolution) -> dict[str, Expression]:
    """Return each field's converged function by its name."""
    return {each.name: solution.component(each.name) for each in solution.model.fields}


def main_quantities(bench: Bench, solved: Solved) -> dict[str, Any]:
    """Return the ions' currents, their transport number and the flow, both routes checked.

    ``qoi.extract`` is the program's own, its route gate included. On a trace model it sees the
    main ions alone.
    """
    found = qoi.extract(solved.solution, bench.measures, bench.indicator, bias_V=solved.bias_V)
    return {
        "current_A": found.current_A,
        "transport_number": found.transport_number,
        "eof_m3_s": found.eof_m3_s,
        **{f"current_{name}_A": value for name, value in found.currents_A.items()},
    }


def flux_unit_mol_s(bench: Bench, model: CoupledModel) -> float:
    """Return the molar flux, in mol/s, of a unit flux of the solve through the pore."""
    return bench.measures.azimuthal_factor * model.scales.current_A / FARADAY


def trace_fluxes(bench: Bench, solved: Solved) -> dict[str, float]:
    """Return each trace species' molar flux from *cis*, in mol/s, by the indicator form.

    Only a conserved combination is the same at every section: with reactions, a species alone is
    not.
    """
    import ngsolve as ngs

    model = solved.model
    assert isinstance(model, TraceModel)
    context = model.context(
        bench.mesh,
        bench.measures,
        trial=functions_of(solved.solution),
        wall_distance_nm=solved.solution.wall_distance_nm,
    )
    gradient = ngs.grad(bench.indicator)
    unit = flux_unit_mol_s(bench, model)
    return {
        each.name: -unit
        * bench.measures.integrate(
            context.ops.dot(model.trace_flux(context, {each.name: 1.0}), gradient),
            bench.mesh,
            definedon=context.fluid,
        )
        for each in model.given()[0].species
    }


def combined_fluxes(model: TraceModel, fluxes: Mapping[str, float]) -> dict[str, float]:
    """Return the two conserved fluxes from the species'."""
    return {
        name: math.fsum(weight * fluxes[each] for each, weight in weights.items())
        for name, weights in conserved_fluxes(model.given()[0]).items()
    }


def trace_current_A(model: TraceModel, fluxes: Mapping[str, float]) -> float:
    """Return the trace species' part of the current."""
    return FARADAY * math.fsum(
        each.valence * fluxes[each.name] for each in model.given()[0].species
    )


def row_reactions(bench: Bench, solved: Solved) -> dict[str, dict[str, float]]:
    """Return each transported row's reaction at *cis* and *trans*, over the vertex unknowns alone.

    The higher-order shape functions are hierarchical, so the vertices' alone sum to 1. Each is in
    mol/s, from the reservoir into the pore's side.
    """
    import ngsolve as ngs

    solution, model = solved.solution, solved.model
    residual = solution.state.vec.CreateVector()
    assert solution.residual is not None
    solution.residual.Apply(solution.state.vec, residual)
    names = [each.name for each in model.fields]
    vertices = bench.mesh.nv
    unit = flux_unit_mol_s(bench, model)
    scales = {concentration_field_name(name): 1.0 for name in model.species}
    if isinstance(model, BufferModel):
        scales |= {
            "c_buffer_total": model.total_row_scale,
            "pH": model.proton_row_scale,
        }
    elif isinstance(model, ReactingModel):
        scales |= {
            concentration_field_name(name): model.concentration_M / held
            for name, held in model.held_M().items()
        }
    found: dict[str, dict[str, float]] = {}
    for row, scale in scales.items():
        index = names.index(row)
        span = solution.space.Range(index)
        component = solution.space.components[index]
        values = residual.FV().NumPy()[span.start : span.stop]
        sides = {}
        for side in ("cis", "trans"):
            held = component.GetDofs(bench.mesh.Boundaries(side))
            # An H1 space numbers its vertices first.
            sides[side] = unit / scale * math.fsum(values[i] for i in range(vertices) if held[i])
        found[row] = sides
    assert isinstance(ngs.Norm(residual), float)
    return found


LUMEN_CLEAR_NM = 0.5
"""What a mean over the lumen leaves out at each mouth: ``|z| <= 2.5 nm`` on K1's 6 nm."""


def lumen_mean(bench: Bench, value: Expression) -> float:
    """Return a mean over the lumen's cross-section, weighted by ``r``, the mouths left out."""
    import ngsolve as ngs

    half = 0.5 * bench.length_nm - LUMEN_CLEAR_NM
    lumen = ngs.IfPos(half - ngs.IfPos(ngs.y, ngs.y, -ngs.y), 1.0, 0.0) * ngs.IfPos(
        RADIUS_NM + 1.0e-6 - ngs.x, 1.0, 0.0
    )
    region = bench.mesh.Materials("electrolyte")
    volume = bench.measures.integrate(lumen * ngs.CF(1.0), bench.mesh, definedon=region)
    return bench.measures.integrate(lumen * value, bench.mesh, definedon=region) / volume


def wall_mean(bench: Bench, value: Expression) -> float:
    """Return a mean over the charged wall's area."""
    import ngsolve as ngs

    wall = bench.mesh.Boundaries("wall")
    area = bench.measures.integrate(ngs.CF(1.0), bench.mesh, definedon=wall)
    return bench.measures.integrate(value, bench.mesh, definedon=wall) / area


def axis_profile(
    bench: Bench, value: Expression, *, half_nm: float, count: int = 481, r_nm: float = 0.0
) -> list[float]:
    """Return a field at evenly spaced points along the axis, or along a line at ``r_nm``."""
    import numpy as np

    z = np.linspace(-half_nm, half_nm, count)
    points = bench.mesh(np.full(count, r_nm), z)
    return [float(v) for v in np.asarray(value(points)).ravel()]


def field_differences(one: Solved, other: Solved) -> dict[str, float]:
    """Return each field's ``||one - other|| / ||other||`` over its unknowns, NUM-22's measure."""
    import ngsolve as ngs

    found = {}
    pairs = zip(one.solution.state.components, other.solution.state.components, strict=True)
    for declared, (a, b) in zip(one.model.fields, pairs, strict=True):
        difference = a.vec.CreateVector()
        difference.data = a.vec - b.vec
        found[declared.name] = float(ngs.Norm(difference)) / float(ngs.Norm(b.vec))
    return found


def relative(value: float, reference: float) -> float:
    """Return ``|value - reference| / |reference|``."""
    return abs(value - reference) / abs(reference)


# -- the timing protocol -----------------------------------------------------------------------


@dataclass
class Timed:
    """One entry of a comparison: a solved state, the solver it is timed with, and its times."""

    name: str
    solved: Solved
    iterative: bool = False
    residual_s: list[float] = field(default_factory=list)
    jacobian_s: list[float] = field(default_factory=list)
    linear_s: list[float] = field(default_factory=list)
    gmres: list[int] = field(default_factory=list)

    @property
    def step_s(self) -> list[float]:
        """Return each repeat's whole step: both assemblies and the linear solve."""
        return [
            sum(parts)
            for parts in zip(self.residual_s, self.jacobian_s, self.linear_s, strict=True)
        ]


NULL_LIMIT = 0.05
"""How far from 1 the null ratio may lie before the times are void (the brief, *Times*)."""


def time_steps(bench: Bench, entries: Sequence[Timed], *, repeats: int, next_V: float) -> None:
    """Time one Newton step of each entry at its converged state, the entries taken in turn.

    The residual and the Jacobian are assembled at the state itself. The linear solve's right-hand
    side is the residual the next step of the path starts from, the state with the next bias on
    the reservoirs: at the converged state the residual is rounding, and GMRES would be timed on
    noise. Each entry keeps its own factorisation's analysis, as Newton does after its first step.
    One round before the first is discarded.
    """
    import gc

    import ngsolve as ngs

    from nanopnp.mesh.primitives import DEFAULT_BOUNDARIES
    from nanopnp.numerics.linear import create_solver

    prepared = []
    for entry in entries:
        solution, model = entry.solved.solution, entry.solved.model
        space = solution.space
        following = ngs.GridFunction(space)
        following.vec.data = solution.state.vec
        model._apply_essential(
            following,
            bench.mesh,
            DEFAULT_BOUNDARIES,
            bench.potential(next_V),
            entry.solved.reservoir,
            None,
        )
        rhs = solution.state.vec.CreateVector()
        assert solution.residual is not None
        solution.residual.Apply(following.vec, rhs)
        ngs.Projector(space.FreeDofs(), True).Project(rhs)
        solver = SplitGmres(space, bench.measures) if entry.iterative else create_solver("umfpack")
        scratch = solution.state.vec.CreateVector()
        direction = solution.state.vec.CreateVector()
        prepared.append((entry, solution, space.FreeDofs(), solver, rhs, scratch, direction))
    gc.collect()
    gc.disable()
    try:
        for turn in range(repeats + 1):
            for entry, solution, freedofs, solver, rhs, scratch, direction in prepared:
                form, at = solution.residual, solution.state.vec
                began = time.perf_counter()
                form.Apply(at, scratch)
                applied = time.perf_counter()
                form.AssembleLinearization(at)
                assembled = time.perf_counter()
                solver.solve(form.mat, rhs, direction, freedofs)
                ended = time.perf_counter()
                if turn == 0:
                    continue
                entry.residual_s.append(applied - began)
                entry.jacobian_s.append(assembled - applied)
                entry.linear_s.append(ended - assembled)
        for entry, _, _, solver, *_ in prepared:
            if entry.iterative:
                entry.gmres = solver.iterations[1:]
    finally:
        gc.enable()


def spread_of(values: Sequence[float]) -> dict[str, float]:
    """Return a sample's median, minimum and quartiles."""
    import numpy as np

    lower, median, upper = np.percentile(values, (25, 50, 75))
    return {"median": float(median), "min": min(values), "q1": float(lower), "q3": float(upper)}


def write_repeats(path: Path, entries: Sequence[Timed], **given: str) -> None:
    """Write every repeat's times, so that a set's scatter can be read afterwards."""
    write_csv(
        path,
        [
            {
                **given,
                "entry": entry.name,
                "repeat": at + 1,
                "residual_s": round(entry.residual_s[at], 5),
                "jacobian_s": round(entry.jacobian_s[at], 5),
                "linear_s": round(entry.linear_s[at], 5),
            }
            for entry in entries
            for at in range(len(entry.linear_s))
        ],
    )


def timing_rows(entries: Sequence[Timed], references: Mapping[str, str]) -> list[dict[str, Any]]:
    """Return one row per entry: its parts, its step, and its ratio to the reference it names.

    ``references`` maps an entry to the entry it is compared with; a reference's second copy is
    mapped to the reference, and its ratio is the null's.
    """
    by_name = {entry.name: entry for entry in entries}
    rows = []
    for entry in entries:
        row: dict[str, Any] = {
            "entry": entry.name,
            "repeats": len(entry.step_s),
            "unknowns": int(entry.solved.solution.space.ndof),
        }
        for part in ("residual_s", "jacobian_s", "linear_s", "step_s"):
            for key, value in spread_of(getattr(entry, part)).items():
                row[f"{part[:-2]}_{key}_s"] = round(value, 5)
        for reference in references.get(entry.name, "").split():
            other = by_name[reference]
            one, against = spread_of(entry.step_s), spread_of(other.step_s)
            row[f"over_{reference}_median"] = round(one["median"] / against["median"], 4)
            row[f"over_{reference}_min"] = round(one["min"] / against["min"], 4)
        if entry.gmres:
            row["gmres"] = sum(entry.gmres) / len(entry.gmres)
        rows.append(row)
    return rows
