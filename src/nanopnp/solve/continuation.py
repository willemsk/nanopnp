"""The NUM-18 continuation ladder and the warm start between its rungs."""

from __future__ import annotations

import logging
import math
import time
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field, replace

from nanopnp.core.errors import EXIT_CONVERGENCE, InvalidValueError, NanopnpError, listed
from nanopnp.core.scaling import debye_length_nm
from nanopnp.core.stages import Cancelled
from nanopnp.core.typing import Expression, GridFunction, Mesh, Option
from nanopnp.io.vocabulary import PRESSURE, concentration_field_name
from nanopnp.materials.electrolyte import CorrectionSwitches, Electrolyte
from nanopnp.mesh.primitives import DEFAULT_BOUNDARIES, CoupledBoundaries
from nanopnp.numerics.gates import FieldSampler, PecletDiagnostic, PecletMeasurement
from nanopnp.numerics.measures import AXISYMMETRIC, FixedCharge, Measures
from nanopnp.physics.coefficients import SATURATED_WALL_DISTANCE_NM
from nanopnp.physics.interface import LADDER_TARGETS, ModelSolution, PhysicsModel
from nanopnp.physics.kernel import wind_text
from nanopnp.physics.registry import (
    create,
    declaration,
    solves_transport,
    splits_pressure,
    transport_model,
)

__all__ = [
    "LadderResult",
    "Rung",
    "RungResult",
    "TransferError",
    "bias_schedule",
    "default_ladder",
    "electrode_potential",
    "mesh_report",
    "model_reads_wall",
    "ramp_schedule",
    "reads_wall",
    "reservoir_values",
    "run_ladder",
    "transfer",
]

logger = logging.getLogger(__name__)

# The bias ramp and the salt ladder's foot: SPECIFICATION.md NUM-18 stages 5 and 9.
BIAS_ONSET_V = 0.05

FINE_BIAS_STEP_V = 0.01

COARSE_BIAS_STEP_V = 0.025

ELECTRODES: frozenset[str] = frozenset({"cis", "trans"})

LADDER_START_CONCENTRATION_M = 0.05

# Two salts closer than this ratio are split no further: SPECIFICATION.md NUM-18's NOTE.
CLOSEST_SALT_RATIO = 1.05


class TransferError(NanopnpError):
    """A solution cannot be carried onto the next rung's space; raised rather than guessed at."""

    exit_code = EXIT_CONVERGENCE


@dataclass(frozen=True)
class Rung:
    """One rung of the ladder: a model, a mesh, and the arguments to solve it with.

    Parameters
    ----------
    stage
        Which stage the rung belongs to.
    salt_M
        The salt the rung solves its ions at; None where it solves none.
    between
        Builds the same rung at another salt. Where it is given, the ladder solves a salt
        between first if the rung's start would pack its ions past the limit.
    """

    name: str
    stage: int
    model: PhysicsModel
    mesh: Mesh
    boundaries: CoupledBoundaries = DEFAULT_BOUNDARIES
    measures: Measures = AXISYMMETRIC
    solve_kwargs: Mapping[str, Option] = field(default_factory=dict)
    salt_M: float | None = None
    between: Callable[[float], Rung] | None = None


def _read_stabilisation_entry(model: object, key: str, *, expect_mapping: bool = False) -> object:
    name = getattr(model, "name", "unknown")
    provenance = getattr(model, "provenance", {})
    if key not in provenance:
        raise InvalidValueError(
            f"The model {name!r} records no {key} in its provenance. Every model names its "
            "stabilisation mode, that mode's parameters and their provenance. The mode is "
            "'none' where it assembles no transport term.",
            rule=("NUM-13", "§5.3.3"),
        )
    value = provenance[key]
    if expect_mapping and not isinstance(value, Mapping):
        raise InvalidValueError(
            f"The model {name!r} records {key} as {type(value).__name__}, not a mapping.",
            rule=("NUM-13", "§5.3.3"),
        )
    return value


@dataclass(frozen=True)
class RungResult:
    """What one rung cost and how it converged, for the manifest."""

    name: str
    stage: int
    model: str
    seconds: float
    transferred_fields: tuple[str, ...]
    cold_fields: tuple[str, ...]
    stabilisation: str
    newton: Mapping[str, Option] | None
    deviations: tuple[str, ...] = ()

    @property
    def iterations(self) -> int:
        """Newton iterations this rung took; 0 for a linear model."""
        return 0 if self.newton is None else int(self.newton["iterations"])

    @property
    def minimum_damping_used(self) -> float:
        """Smallest damping any accepted step of this rung was taken with."""
        return 1.0 if self.newton is None else float(self.newton["minimum_damping_used"])

    def summary(self) -> dict[str, Option]:
        """Return the record of this rung."""
        return {
            "rung": self.name,
            "stage": self.stage,
            "model": self.model,
            "seconds": self.seconds,
            "transferred_fields": list(self.transferred_fields),
            "cold_fields": list(self.cold_fields),
            "deviations_from_validated_default": list(self.deviations),
            "stabilisation": self.stabilisation,
            "newton": dict(self.newton) if self.newton is not None else None,
        }


@dataclass(frozen=True)
class LadderResult:
    """The converged state at the top of the ladder, and the record of getting there."""

    solution: ModelSolution
    rungs: tuple[RungResult, ...]
    mesh: Mapping[str, Option]
    peclet: PecletMeasurement | None = None

    @property
    def seconds(self) -> float:
        """Total wall time of the ladder."""
        return math.fsum(rung.seconds for rung in self.rungs)

    @property
    def iterations(self) -> int:
        """Total Newton iterations over every rung."""
        return sum(rung.iterations for rung in self.rungs)

    @property
    def minimum_damping_used(self) -> float:
        """Smallest damping any rung needed."""
        return min((rung.minimum_damping_used for rung in self.rungs), default=1.0)

    @property
    def stabilisation(self) -> str:
        """The stabilisation mode the top rung's number was produced on."""
        return str(_read_stabilisation_entry(self.solution.model, "stabilisation"))

    @property
    def stabilisation_parameters(self) -> Mapping[str, Option]:
        """The tuning constants of the mode the top rung was solved in."""
        found = _read_stabilisation_entry(
            self.solution.model, "stabilisation_parameters", expect_mapping=True
        )
        assert isinstance(found, Mapping)
        return dict(found)

    @property
    def stabilisation_provenance(self) -> Mapping[str, Option]:
        """Where the mode's constants came from, as the mode itself reports them."""
        found = _read_stabilisation_entry(
            self.solution.model, "stabilisation_provenance", expect_mapping=True
        )
        assert isinstance(found, Mapping)
        return dict(found)

    @property
    def max_cell_peclet(self) -> float | None:
        """The largest cell Peclet number on the converged top rung, or ``None`` if unmeasured."""
        return None if self.peclet is None else self.peclet.maximum

    def summary(self) -> dict[str, Option]:
        """Return the whole ladder's record for the provenance manifest."""
        return {
            "rungs": [rung.summary() for rung in self.rungs],
            "stages": sorted({rung.stage for rung in self.rungs}),
            "mesh": dict(self.mesh),
            "seconds": self.seconds,
            "iterations": self.iterations,
            "minimum_damping_used": self.minimum_damping_used,
            "stabilisation": self.stabilisation,
            "stabilisation_parameters": dict(self.stabilisation_parameters),
            "stabilisation_provenance": dict(self.stabilisation_provenance),
            "max_cell_peclet": self.max_cell_peclet,
            "peclet": None if self.peclet is None else self.peclet.summary(),
        }


def reads_wall(electrolyte: Electrolyte) -> bool:
    """Return whether any resolved correction of ``electrolyte`` reads the distance field."""
    return any(
        # A model that does not say, as an installed package's need not, is taken to read it.
        correction.name != "none" and bool(getattr(correction, "use_wall", True))
        for correction in electrolyte.corrections.values()
    )


def model_reads_wall(model: PhysicsModel) -> bool:
    """Return whether this built model evaluates the distance field."""
    if not declaration(model.name).wall_distance:
        return False
    if not solves_transport(model):
        return True
    return reads_wall(transport_model(model).electrolyte)


def mesh_report(mesh: Mesh) -> dict[str, Option]:
    """Return the mesh's size, for the record."""
    return {
        "elements": mesh.ne,
        "vertices": mesh.nv,
        "materials": list(mesh.GetMaterials()),
        "boundaries": sorted(set(mesh.GetBoundaries())),
    }


def bias_schedule(
    target_V: float,
    *,
    onset_V: float = BIAS_ONSET_V,
    fine_step_V: float = FINE_BIAS_STEP_V,
    coarse_step_V: float = COARSE_BIAS_STEP_V,
) -> tuple[float, ...]:
    """Return the bias ramp in volts, ending exactly on the target.

    Parameters
    ----------
    fine_step_V, coarse_step_V
        Step magnitudes below and above the onset; both must be positive.
    """
    if fine_step_V <= 0.0 or coarse_step_V <= 0.0:
        raise InvalidValueError(
            f"The bias steps are {fine_step_V} V and {coarse_step_V} V. They must be positive."
        )
    magnitude = abs(target_V)
    if magnitude == 0.0:
        return ()
    sign = math.copysign(1.0, target_V)
    tolerance = 1e-12 * max(magnitude, 1.0)
    schedule: list[float] = []
    reached = 0.0
    while reached < magnitude - tolerance:
        step = fine_step_V if reached < onset_V - tolerance else coarse_step_V
        reached = min(reached + step, magnitude)
        schedule.append(sign * reached)
    return tuple(schedule)


def ramp_schedule(steps: int) -> tuple[float, ...]:
    """Return ``(1/n, 2/n, ..., 1)``, the fractions of a linear ramp."""
    if steps < 1:
        raise InvalidValueError(f"A ramp needs at least one step. It has {steps}.")
    return tuple((index + 1) / steps for index in range(steps))


def electrode_potential(
    mesh: Mesh,
    *,
    ground: str,
    bias_V: float,
    ratio: float | None,
    thermal_V: float,
) -> Expression:
    """Return the potential's essential data on the reservoirs, in units of ``V_T``.

    ``bias_V`` is the case's, of the driven electrode against the grounded one. Between
    Ag/AgCl electrodes, the solutions differ by the electrodes' term ``V_T ln r`` too, ``r``
    the trans reservoir's concentration over cis's: added on trans where it is driven, taken
    from cis where it is. ``ratio`` None is equal reservoirs, which add nothing.
    """
    if ground not in ELECTRODES:
        raise InvalidValueError(
            f"ground={ground!r} must be one of {', '.join(sorted(ELECTRODES))}."
        )
    driven = next(iter(ELECTRODES - {ground}))
    offset = 0.0 if ratio is None else math.log(ratio)
    sign = 1.0 if driven == "trans" else -1.0
    return mesh.BoundaryCF({ground: 0.0, driven: bias_V / thermal_V + sign * offset})


def reservoir_values(species: Sequence[str], mesh: Mesh, ratio: float) -> dict[str, Expression]:
    """Return each species' essential data, its bulk on cis and ``ratio`` times it on trans."""
    return {name: mesh.BoundaryCF({"cis": 1.0, "trans": ratio}) for name in species}


def _fields_of(model: PhysicsModel) -> dict[str, tuple[str, int]]:
    return {declared.name: (declared.element, declared.order) for declared in model.fields}


def _shared_fields(source: PhysicsModel, target: PhysicsModel) -> tuple[str, ...]:
    before = _fields_of(source)
    return tuple(name for name, kind in _fields_of(target).items() if before.get(name) == kind)


def _log_branch(model: PhysicsModel) -> bool:
    return solves_transport(model) and transport_model(model).log_variables


def _pressure_for(previous: ModelSolution, model: PhysicsModel) -> Expression:
    # Two models that split the pressure alike hold one unknown; from one that does not, the
    # physical pressure less what the target leaves out.
    if splits_pressure(previous.model) == splits_pressure(model):
        return previous.solved(PRESSURE)
    if not splits_pressure(model):
        return previous.component(PRESSURE)
    source = transport_model(previous.model)
    solved = {name: previous.solved(name) for name in _fields_of(source)}
    return previous.solved(PRESSURE) - source.osmotic_pressure(solved)[0]


def _component(state: GridFunction, model: PhysicsModel, name: str) -> GridFunction:
    names = list(_fields_of(model))
    if len(names) == 1:
        return state
    return state.components[names.index(name)]


def transfer(
    previous: ModelSolution,
    model: PhysicsModel,
    mesh: Mesh,
    boundaries: CoupledBoundaries = DEFAULT_BOUNDARIES,
    *,
    initial_concentrations: Mapping[str, float] | None = None,
) -> ModelSolution:
    """Carry a converged solution onto another model's space, interpolating shared fields by name.

    Parameters
    ----------
    initial_concentrations
        Cold-start values for concentrations the previous model did not solve.

    Raises
    ------
    TransferError
        If the meshes differ.
    """
    import ngsolve as ngs

    if previous.space.mesh is not mesh:
        raise TransferError(
            "A transfer between continuation steps must stay on one mesh. The mesh can be "
            "adapted between steps. But a solution interpolated onto a different mesh is a point "
            "evaluation. It returns a plausible number outside the source domain rather than "
            "raising, so that path is not taken implicitly.",
            rule=("NUM-19",),
        )

    source = _fields_of(previous.model)
    target = _fields_of(model)
    shared = _shared_fields(previous.model, model)
    cold = tuple(name for name in target if name not in shared)

    if not shared:
        raise TransferError(
            f"{previous.model.name!r} and {model.name!r} share no field at the same "
            f"discretisation ({listed(sorted(source))} against {listed(sorted(target))}). "
            "There is nothing to "
            "warm-start from. Solve the next continuation step cold instead."
        )

    space = model.space(mesh, boundaries)
    # A log-variable and a primitive model share names, order and ndof, so a shape
    # test alone would copy w_i across as c~_i (NUM-02), or a pressure without its osmotic part
    # across as the whole one.
    same_branch = _log_branch(previous.model) == _log_branch(model) and splits_pressure(
        previous.model
    ) == splits_pressure(model)
    # Ordered items: a verbatim copy needs the product-space blocks in the same order.
    same_shape = list(target.items()) == list(source.items())
    if same_branch and same_shape and space.ndof == previous.space.ndof:
        # No cold start: the copy would overwrite it, and each interpolation is a mass-matrix solve.
        state = ngs.GridFunction(space, name=f"{model.name}_state")
        state.vec.data = previous.state.vec
        logger.debug("transfer to %r: copied %d fields verbatim", model.name, len(shared))
        return ModelSolution(model=model, space=state.space, state=state)

    # A model with no species refuses ion data.
    state = model.cold_state(mesh, boundaries, initial_concentrations=initial_concentrations)

    species = set(model.species)
    for name in shared:
        matched = [ion for ion in species if concentration_field_name(ion) == name]
        if matched:
            # The concentration, not the solved variable (they differ by an exponential
            # in the log branch).
            value: Expression = previous.concentration(matched[0])
            if _log_branch(model):
                value = ngs.log(value)
        elif name == PRESSURE:
            value = _pressure_for(previous, model)
        else:
            value = previous.component(name)
        _component(state, model, name).Set(value)

    logger.debug(
        "transfer to %r: interpolated %s, cold-started %s", model.name, list(shared), list(cold)
    )
    return ModelSolution(model=model, space=state.space, state=state)


def _halfway(rung: Rung, below_M: float | None, start: ModelSolution | None) -> Rung | None:
    # The scaled concentrations are carried over unchanged, so a start holds the packing of the
    # state below times the ratio of the two salts, and can pass the limit where its solution does
    # not. None where the rung can start, and where the salts stand too close to split again.
    if rung.between is None or rung.salt_M is None or below_M is None or start is None:
        return None
    gate = transport_model(rung.model).packing(rung.mesh, start.state, rung.measures)
    packed, _ = gate.measure()
    if packed < gate.limit:
        return None
    if max(rung.salt_M / below_M, below_M / rung.salt_M) < CLOSEST_SALT_RATIO:
        return None
    added = rung.between(math.sqrt(below_M * rung.salt_M))
    logger.info(
        "step %r would start at a packing fraction of %.4g, so step %r comes first",
        rung.name,
        packed,
        added.name,
    )
    return added


def run_ladder(
    rungs: Sequence[Rung],
    *,
    initial: ModelSolution | None = None,
    on_rung: Callable[[int, Rung], None] | None = None,
    on_solved: Callable[[int, RungResult], None] | None = None,
) -> LadderResult:
    """Solve every rung in order, each warm-started from the one before.

    Between two rungs at two salts, the ladder adds a rung at their geometric mean where the upper
    one's start would pack its ions past the limit.

    Parameters
    ----------
    on_rung
        Called with the 0-based index and the rung before it is solved; an exception from it
        cancels the ladder. An added rung takes the next index.
    on_solved
        Called with the 0-based index and the rung's record once the rung is solved.

    Raises
    ------
    InvalidValueError
        If the ladder is empty.
    """
    if not rungs:
        raise InvalidValueError("A continuation ladder needs at least one step.")

    previous: ModelSolution | None = initial
    records: list[RungResult] = []
    below_M: float | None = None
    waiting = list(reversed(rungs))
    while waiting:
        rung = waiting[-1]
        declared = tuple(_fields_of(rung.model))
        transferred_fields: tuple[str, ...] = ()
        cold_fields = declared
        carried: ModelSolution | None = None
        if previous is not None:
            # Cold-started concentrations take the rung's own value; ``solve`` ignores
            # it on a warm start.
            carried = transfer(
                previous,
                rung.model,
                rung.mesh,
                rung.boundaries,
                initial_concentrations=rung.solve_kwargs.get("initial_concentrations"),
            )
            transferred_fields = _shared_fields(previous.model, rung.model)
            cold_fields = tuple(name for name in declared if name not in transferred_fields)
            # Released before the next solve: the residual form keeps a system matrix alive, and one
            # factorisation of the five-field system is 6.2 GB at the reference mesh (section 6.6).
            previous = None

        added = _halfway(rung, below_M, carried)
        if added is not None:
            waiting.append(added)
            # The copy holds no form, so it is the one state carried to the added rung.
            previous = carried
            continue
        waiting.pop()
        index = len(records)
        if on_rung is not None:
            on_rung(index, rung)

        # Read before the solve so a model recording no mode is refused before its rung is paid for.
        stabilisation = str(_read_stabilisation_entry(rung.model, "stabilisation"))
        started = time.perf_counter()
        try:
            solution = rung.model.solve(
                rung.mesh,
                rung.measures,
                boundaries=rung.boundaries,
                **({"initial": carried} if carried is not None else {}),
                **dict(rung.solve_kwargs),
            )
        except Cancelled:
            # A cancel is not a failure; it stays out of the failure log.
            logger.info("continuation cancelled on step %r (stage %d)", rung.name, rung.stage)
            raise
        except Exception:
            # Re-raised unchanged: the gate's diagnostic names field and location.
            logger.error(
                "The continuation failed on step %r (stage %d, model %r).",
                rung.name,
                rung.stage,
                rung.model.name,
            )
            raise
        seconds = time.perf_counter() - started

        record = RungResult(
            name=rung.name,
            stage=rung.stage,
            model=rung.model.name,
            seconds=seconds,
            transferred_fields=transferred_fields,
            cold_fields=cold_fields,
            stabilisation=stabilisation,
            newton=solution.newton.summary() if solution.newton is not None else None,
            deviations=tuple(rung.model.provenance.get("deviations_from_validated_default", ())),
        )
        records.append(record)
        if on_solved is not None:
            on_solved(index, record)
        logger.info(
            "step %-28s stage %d  %6.2f s  %2d iterations  damping >= %.3f",
            rung.name,
            rung.stage,
            seconds,
            record.iterations,
            record.minimum_damping_used,
        )
        previous = solution
        below_M = rung.salt_M
        # The loop's own name would keep the released solution alive through the next solve.
        del solution

    if previous is None:  # pragma: no cover - the empty ladder was refused above
        raise InvalidValueError("A continuation ladder needs at least one step.")
    return LadderResult(
        solution=previous,
        rungs=tuple(records),
        mesh=mesh_report(rungs[-1].mesh),
        peclet=_report_peclet(previous, rungs[-1].measures),
    )


def _report_peclet(solution: ModelSolution, measures: Measures) -> PecletMeasurement | None:
    if not solves_transport(solution.model):
        return None
    model = transport_model(solution)
    return PecletDiagnostic(
        FieldSampler.shared(
            solution.space.mesh,
            coordinates=measures.coordinate_names,
            materials=model.fluid,
        ),
        model.cell_peclet(
            solution.state,
            measures,
            solution.wall_distance_nm,
            solid_fraction=solution.solid_fraction,
            solid_fraction_gradient=solution.solid_fraction_gradient,
        ),
        expression=f"||b_i|| h_K / (2 D_i), b_i = {wind_text(model.terms_in_force())}",
    ).report()


def default_ladder(  # noqa: C901, PLR0913
    mesh: Mesh,
    *,
    concentration_M: float = 1.0,
    bias_V: float = 0.2,
    ground: str = "cis",
    electrolyte: Electrolyte | None = None,
    corrections: str = "willems2020_nacl",
    surface_charge_C_m2: float = 0.0,
    reservoir_ratio: float | None = None,
    fixed_charge_C_m3: float = 0.0,
    fixed_charge_domain: str | None = None,
    fixed_charge_field: FixedCharge | None = None,
    solid_fraction: Expression | None = None,
    solid_fraction_gradient: Expression | None = None,
    wall_potential_V: float = 0.0,
    wall_distance_nm: Expression = SATURATED_WALL_DISTANCE_NM,
    solid_permittivities: Mapping[str, float] | None = None,
    boundaries: CoupledBoundaries = DEFAULT_BOUNDARIES,
    measures: Measures = AXISYMMETRIC,
    start_concentration_M: float | None = LADDER_START_CONCENTRATION_M,
    charge_steps: int = 4,
    concentration_steps: int = 4,
    surface_charge_boundary: str = "wall",
    corrections_active: bool = True,
    target: str | None = None,
    switches: CorrectionSwitches | None = None,
    stabilisation: str = "none",
    log_variables: bool = False,
    density_continuity: bool = False,
    velocity_order: int | None = None,
    pressure_order: int = 1,
) -> tuple[Rung, ...]:
    """Build the stages of the ladder for one target operating point.

    Parameters
    ----------
    bias_V
        Target applied bias, of either sign.
    ground
        Which electrode is held at zero, ``"cis"`` or ``"trans"``.
    reservoir_ratio
        The trans reservoir's concentration over cis's; None holds both at ``concentration_M``.
    fixed_charge_domain
        Material the fixed charge is confined to; None spreads it over the whole domain.
    solid_fraction
        Passed to every rung that solves Poisson; not ramped.
    solid_fraction_gradient
        Passed beside ``solid_fraction``.
    log_variables
        Whether every rung that solves transport solves for ``ln c~_i``. It does not follow the
        flow as a case's unset key does, so a caller passes the case's.
    density_continuity
        Whether every ``epnp-ns`` rung that solves the flow keeps the water's mass; a caller
        passes the case's.
    """
    import ngsolve as ngs

    # The models the ladder can end at, shared with ``physics.registry.MODELS``.
    targets = LADDER_TARGETS
    if target is not None:
        if target not in targets:
            raise InvalidValueError(
                f"The continuation ladder ends at {' or '.join(targets)}, not at {target!r}.",
                rule=("NUM-18",),
            )
        corrections_active = target == targets[0]
    if ground not in ELECTRODES:
        raise InvalidValueError(
            f"ground={ground!r} must be one of {', '.join(sorted(ELECTRODES))}."
        )

    # ``MaterialCF`` leaves unmatched keys at the default, so a misspelt domain would silently
    # charge nothing (QR-12).
    if fixed_charge_domain is not None and mesh.Materials(fixed_charge_domain).Mask().NumSet() == 0:
        raise InvalidValueError(
            f"fixed_charge_domain={fixed_charge_domain!r} matches no material of the mesh. "
            f"The mesh carries {', '.join(sorted(set(mesh.GetMaterials())))}."
        )
    if fixed_charge_field is not None and fixed_charge_C_m3 != 0.0:
        raise InvalidValueError(
            "default_ladder takes either fixed_charge_C_m3 (a uniform density) or "
            "fixed_charge_field (a gridded one), not both. With both, the ladder ramps their "
            "sum. The manifest then records two charges, neither of which the solve carried.",
            rule=("FR-25",),
        )
    if wall_potential_V != 0.0 and surface_charge_C_m2 != 0.0:
        raise InvalidValueError(
            f"default_ladder takes either wall_potential_V ({wall_potential_V}) or "
            f"surface_charge_C_m2 ({surface_charge_C_m2}) on {surface_charge_boundary!r}, not "
            "both. With both, the Poisson-Boltzmann steps hold that boundary at a Dirichlet "
            "zeta while stage 4 ramps a surface charge onto it. That is two wall models for one "
            "wall, and it converges on neither.",
            rule=("NUM-18", "QR-12"),
        )

    solids = dict(solid_permittivities or {})
    build_M = concentration_M if start_concentration_M is None else start_concentration_M
    base = electrolyte if electrolyte is not None else Electrolyte.from_parameter_file(corrections)
    names = tuple(ion.name for ion in base.species)

    def _coupled(
        name: str, switches: CorrectionSwitches, *, flow: bool, salt: float
    ) -> PhysicsModel:
        return create(
            name,
            # ``replace`` would change only the record, not what each stage evaluates.
            electrolyte=base.with_switches(switches),
            concentration_M=salt,
            **({"flow": flow} if "flow" in declaration(name).options else {}),
            order=measures.element_order,
            velocity_order=velocity_order,
            pressure_order=pressure_order,
            solid_permittivities=solids,
            # Every rung: a mode switched on at the top would warm-start from a different operator.
            stabilisation=stabilisation,
            # Every rung too: a late change of unknown takes the logarithm of a primitive
            # concentration, which may stand below zero.
            log_variables=log_variables,
            # The corrected rungs with the flow alone: a classical density is constant.
            density_continuity=density_continuity and flow and name == targets[0],
        )

    classical = CorrectionSwitches.classical()
    # The fit follows the supplied electrolyte, not the ``corrections`` default, or one fit's
    # functions would be evaluated over the other's reference properties.
    correction_model = base.parameter_file or corrections
    corrected = switches if switches is not None else CorrectionSwitches.for_model(correction_model)
    without_steric = corrected.without("steric")

    reference = _coupled("pnp", classical, flow=False, salt=build_M)
    thermal_V = reference.scales.potential_V

    def _potential(bias: float, ratio: float | None = None) -> Expression:
        return electrode_potential(
            mesh, ground=ground, bias_V=bias, ratio=ratio, thermal_V=thermal_V
        )

    def _reservoirs() -> dict[str, Option]:
        if reservoir_ratio is None:
            return {}
        return {"concentration_values": reservoir_values(names, mesh, reservoir_ratio)}

    zero_bias = _potential(0.0)
    rungs: list[Rung] = []

    def _dielectric() -> dict[str, Option]:
        if solid_fraction is None:
            return {}
        return {
            "solid_fraction": solid_fraction,
            "solid_fraction_gradient": solid_fraction_gradient,
        }

    # -- stages 1 and 2: Poisson-Boltzmann --------------------------------
    screening_nm = debye_length_nm(build_M, relative_permittivity=base.permittivity_0)
    if wall_potential_V == 0.0:
        pb_boundaries = boundaries
        pb_values: Expression = zero_bias
    else:
        pb_boundaries = replace(
            boundaries, potential=f"{boundaries.potential}|{surface_charge_boundary}"
        )
        pb_values = mesh.BoundaryCF(
            {"cis": 0.0, "trans": 0.0, surface_charge_boundary: wall_potential_V / thermal_V}
        )
    pb_stages: tuple[tuple[int, str], ...] = ((1, "pb-linear"), (2, "pb"))
    for stage, name in pb_stages:
        rungs.append(
            Rung(
                name=f"{stage}-{name}",
                stage=stage,
                # Stated to the builder too: an initialiser must not be refused a
                # salt the case model is exact for only.
                model=create(
                    name,
                    electrolyte=base,
                    concentration_M=build_M,
                    order=measures.element_order,
                    debye_length_nm=screening_nm,
                ),
                mesh=mesh,
                boundaries=pb_boundaries,
                measures=measures,
                solve_kwargs={
                    "debye_length_nm": screening_nm,
                    "potential_values": pb_values,
                },
            )
        )

    # -- stage 3: equilibrium PNP -----------------------------------------
    rungs.append(
        Rung(
            name="3-equilibrium-pnp",
            stage=3,
            model=reference,
            mesh=mesh,
            boundaries=boundaries,
            measures=measures,
            solve_kwargs={"potential_values": zero_bias, **_dielectric()},
            salt_M=build_M,
        )
    )

    # -- stage 4: ramp the fixed and surface charges together --------------
    # Reused by every later rung: eps V_T / a^2 and eps V_T / a carry no c_0, so they do not
    # move with the salt.
    charge_scale = reference.scales.charge_density_C_m3
    surface_scale = reference.scales.surface_charge_C_m2

    def _charges(fraction: float = 1.0) -> dict[str, Option]:
        charges: dict[str, Option] = {}
        if fixed_charge_field is not None:
            charges["fixed_charge"] = fixed_charge_field.scaled(fraction / charge_scale)
        elif fixed_charge_C_m3 != 0.0:
            density = fraction * fixed_charge_C_m3 / charge_scale
            charges["fixed_charge"] = FixedCharge(
                ngs.CF(density)
                if fixed_charge_domain is None
                else mesh.MaterialCF({fixed_charge_domain: density}, default=0.0),
                None,
            )
        if surface_charge_C_m2 != 0.0:
            charges["surface_charge"] = ngs.CF(fraction * surface_charge_C_m2 / surface_scale)
            charges["surface_charge_boundary"] = surface_charge_boundary
        return charges

    if surface_charge_C_m2 != 0.0 or fixed_charge_C_m3 != 0.0 or fixed_charge_field is not None:
        rungs.extend(
            Rung(
                name=f"4-ramp-charge-{fraction:.2f}",
                stage=4,
                model=reference,
                mesh=mesh,
                boundaries=boundaries,
                measures=measures,
                solve_kwargs={
                    "potential_values": zero_bias,
                    **_charges(fraction),
                    **_dielectric(),
                },
                salt_M=build_M,
            )
            for fraction in ramp_schedule(charge_steps)
        )

    # -- stage 5: ramp the bias -------------------------------------------
    rungs.extend(
        Rung(
            name=f"5-ramp-bias-{bias * 1e3:+.0f}mV",
            stage=5,
            model=reference,
            mesh=mesh,
            boundaries=boundaries,
            measures=measures,
            solve_kwargs={
                "potential_values": _potential(bias),
                **_charges(),
                **_dielectric(),
            },
            salt_M=build_M,
        )
        for bias in bias_schedule(bias_V)
    )

    # The trans reservoir's salt, ramped geometrically on the classical model at the build salt,
    # the electrodes' term following it: a cold step to it would break the double layer.
    if reservoir_ratio is not None:
        for fraction in ramp_schedule(concentration_steps):
            held = reservoir_ratio**fraction
            rungs.append(
                Rung(
                    name=f"5-ramp-trans-{fraction:.2f}",
                    stage=5,
                    model=reference,
                    mesh=mesh,
                    boundaries=boundaries,
                    measures=measures,
                    solve_kwargs={
                        "potential_values": _potential(bias_V, held),
                        "concentration_values": reservoir_values(names, mesh, held),
                        **_charges(),
                        **_dielectric(),
                    },
                    salt_M=build_M,
                )
            )

    # -- stages 6 to 8: turn the physics on, one block at a time -----------
    physics_stages: tuple[tuple[int, str, str, CorrectionSwitches], ...] = (
        (6, "flow", "pnp-ns", classical),
    )
    if corrections_active:
        physics_stages += (
            (7, "corrections", "epnp-ns", without_steric),
            (8, "steric", "epnp-ns", corrected),
        )
    target_switches = corrected if corrections_active else classical
    target_name = targets[0] if corrections_active else targets[1]

    def _wall(model: PhysicsModel) -> dict[str, Option]:
        return {"wall_distance_nm": wall_distance_nm} if model_reads_wall(model) else {}

    for stage, label, name, switches in physics_stages:
        model = _coupled(name, switches, flow=True, salt=build_M)
        rungs.append(
            Rung(
                name=f"{stage}-{label}",
                stage=stage,
                model=model,
                mesh=mesh,
                boundaries=boundaries,
                measures=measures,
                solve_kwargs={
                    "potential_values": _potential(bias_V, reservoir_ratio),
                    **_reservoirs(),
                    **_charges(),
                    **_dielectric(),
                    **_wall(model),
                },
                salt_M=build_M,
            )
        )

    # -- stage 9: sweep the salt ------------------------------------------
    def _at(salt: float) -> Rung:
        model = _coupled(target_name, target_switches, flow=True, salt=salt)
        return Rung(
            name=f"9-salt-{salt:.4g}M",
            stage=9,
            model=model,
            mesh=mesh,
            boundaries=boundaries,
            measures=measures,
            solve_kwargs={
                "potential_values": _potential(bias_V, reservoir_ratio),
                **_reservoirs(),
                **_charges(),
                **_dielectric(),
                **_wall(model),
            },
            salt_M=salt,
            between=_at,
        )

    if start_concentration_M is not None and not math.isclose(build_M, concentration_M):
        # Geometric: the Debye length goes as c^(-1/2), so the ratio measures how far the
        # double layer moved.
        ratio = concentration_M / build_M
        rungs.extend(
            _at(build_M * ratio**fraction) for fraction in ramp_schedule(concentration_steps)
        )

    return tuple(rungs)
