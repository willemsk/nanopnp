"""Stage 10 of section 5.2: the solve (IF-01, FR-25, FR-27)."""

from __future__ import annotations

import logging
import math
from collections.abc import Callable, Iterator, Mapping
from contextlib import contextmanager
from dataclasses import replace
from pathlib import Path
from typing import TYPE_CHECKING, Any
from zipfile import BadZipFile

from threadpoolctl import threadpool_limits

from nanopnp.charge.stage import (
    ResolvedFields,
    case_fields,
    read_fields,
    require_charge_artefact,
)
from nanopnp.core.errors import ComputedValueError, InvalidValueError
from nanopnp.core.hashing import canonical, short
from nanopnp.core.stages import (
    CancelToken,
    Progress,
    SolveHook,
    StageDescription,
    check_cancelled,
    describe,
    report,
)
from nanopnp.core.threads import pinned_threads, thread_count
from nanopnp.io.artefact import FIELD_NORMS, Artefact, SolutionArtefact, StageInputs
from nanopnp.io.defaults import ContributedDeviation
from nanopnp.io.manifest import ManifestRecord, mapping_in
from nanopnp.io.vocabulary import PRESSURE, concentration_field_name
from nanopnp.io.workspace import require_workspace, scratch_directory
from nanopnp.mesh.ingest import IngestedMesh, deployed_mesh
from nanopnp.mesh.primitives import CoupledBoundaries
from nanopnp.numerics.gates import PACKING_LIMIT, GateViolationError
from nanopnp.numerics.iterative import IterativeSolveError
from nanopnp.numerics.measures import AXISYMMETRIC
from nanopnp.numerics.newton import NewtonDivergenceError
from nanopnp.physics.registry import (
    TERMS_PATH,
    composition,
    declaration,
    solves_transport,
    splits_pressure,
    transport_model,
)
from nanopnp.solve.continuation import LadderResult, Rung, RungResult, run_ladder
from nanopnp.solve.state import (
    NEWTON_HISTORY_FILENAME,
    NEWTON_HISTORY_KEY,
    STATE_FILENAME,
    STATE_KEY,
    StateMismatchError,
    WarmStart,
    check_wall_distance,
    cold_start,
    ladder,
    load_initial,
    reads_distance,
    save,
    wall_distance_field,
    warm_start_payload,
)

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.core.typing import Expression, Mesh, Option
    from nanopnp.io.resolved import ResolvedCase
    from nanopnp.numerics.gates import WallDistanceMeasurement
    from nanopnp.numerics.measures import Measures
    from nanopnp.numerics.newton import NewtonStep
    from nanopnp.physics.interface import ModelSolution

logger = logging.getLogger(__name__)


LOAD_FRACTION = 0.05

# What a solve raises where its start is no usable one. A cancel is none of them.
_FAILED_START = (ComputedValueError, GateViolationError, IterativeSolveError, NewtonDivergenceError)


def _rising(progress: Progress | None) -> Progress | None:
    # The ladder that follows a failed start begins again at its first rung; the bar holds.
    if progress is None:
        return None
    reached = [0.0]

    def raised(fraction: float, message: str) -> None:
        reached[0] = max(reached[0], fraction)
        progress(reached[0], message)

    return raised


def _field_norms(solution: ModelSolution, measures: Measures) -> dict[str, dict[str, float]]:
    # What a reproduction stopped at its solve compares, since the solve's key covers its inputs
    # and not the state it reached: per field, the r-weighted L2 norm, that of its gradient, which
    # weighs the pore and the double layer the reservoirs' volume would swamp, and each
    # component's r-weighted integral, which a reversed flow changes the sign of.
    import ngsolve as ngs

    mesh = solution.space.mesh
    found: dict[str, dict[str, float]] = {}
    ions = {concentration_field_name(species): species for species in solution.model.species}
    for field in solution.model.fields:
        if field.element == "number":
            continue
        # A concentration is no zero off the fluid on the logarithmic branch, so each field is
        # integrated where it is solved.
        where = {} if field.domain is None else {"definedon": mesh.Materials(field.domain)}
        value, gradient = solution.component(field.name), solution.gradient(field.name)
        if field.name in ions:
            # Of c~ whichever unknown ran, so that a run compares with one of the other branch.
            species = ions[field.name]
            value = solution.concentration(species)
            gradient = solution.concentration_gradient(species)
        # The squared value of an order-p field times r is of degree 2p + 1. A pressure holds the
        # ions' osmotic part, of their order.
        whole = field.name == PRESSURE and splits_pressure(solution.model)
        order = max(field.order, transport_model(solution.model).order) if whole else field.order
        extra = max(0, 2 * order + 1 - measures.integration_order())

        def squared_norm(
            integrand: Expression,
            what: str,
            name: str = field.name,
            extra: int = extra,
            where: Mapping[str, Option] = where,
        ) -> float:
            squared = measures.integrate(
                integrand, mesh, extra_order=extra, what=f"the squared {what} of {name}", **where
            )
            if not squared >= 0.0:
                raise ComputedValueError(
                    f"The squared {what} of {name} integrates to {squared:.3e} < 0. The r weight "
                    "is negative somewhere, so the mesh crosses the axis."
                )
            return math.sqrt(squared)

        entry = {
            "l2": squared_norm(ngs.InnerProduct(value, value), "norm"),
            "gradient": squared_norm(ngs.InnerProduct(gradient, gradient), "gradient norm"),
        }
        components = (value,) if field.element == "h1" else (value[0], value[1])
        for index, component in enumerate(components):
            key = "integral" if len(components) == 1 else f"integral_{'rz'[index]}"
            entry[key] = measures.integrate(
                component, mesh, extra_order=extra, what=f"the integral of {field.name}", **where
            )
        found[field.name] = entry
    return found


def _input_hashes(mesh: Artefact, materials: Artefact, fields: Artefact | None) -> dict[str, str]:
    hashes = {"mesh": mesh.hash, "materials": materials.hash}
    if fields is not None:
        hashes["charge"] = fields.hash
    return hashes


@contextmanager
def _task_manager() -> Iterator[int]:
    # The assembly runs on the count the run was pinned to, and on every core where none was;
    # a threaded assembly agrees with the serial one at rounding, not bit for bit, so two
    # threaded solves of one case differ in their last digits (RUL-p888-1). The BLAS under the
    # direct solver is held to one thread inside it: its threads oversubscribe the cores the task
    # manager holds, which slows a small solve threefold, and buy nothing on a large one.
    import ngsolve as ngs

    count = thread_count()
    ngs.SetNumThreads(count)
    with threadpool_limits(1, user_api="blas"), ngs.TaskManager():
        yield count


def _field_summary(fields: ResolvedFields) -> dict[str, object]:
    summary = fields.summary()
    return {"fields": summary} if summary else {}


def _wall_distance_summary(measured: WallDistanceMeasurement | None) -> dict[str, object]:
    return {} if measured is None else {"wall_distance": measured.summary()}


def _packing_summary(solution: ModelSolution, measures: Measures) -> dict[str, object]:
    # The gate holds a model with the steric term below the limit at every iterate. A model of
    # point ions passes it by construction, so its result says how far it did.
    if not solves_transport(solution.model):
        return {}
    model = transport_model(solution)
    if model.steric_form is not None:
        return {}
    value, (r_nm, z_nm) = model.packing(solution.space.mesh, solution.state, measures).measure()
    if value >= PACKING_LIMIT:
        logger.warning(
            "The packing fraction of the ions is %.4g at r = %.6g nm, z = %.6g nm. Ions with a "
            "size cannot pack this densely: packing fraction < 1. This model leaves out the size "
            "of the ions, so the result stands.",
            value,
            r_nm,
            z_nm,
            extra={"rule": ("PHY-06",)},
        )
    return {
        "packing_fraction": {"maximum": value, "r_nm": r_nm, "z_nm": z_nm, "limit": None},
    }


class SolveStage:
    """Stage 10: a case and a mesh to a converged state and its record."""

    name = "solve"

    def __init__(
        self,
        *,
        workspace: Path | None = None,
        overwrite_workspace: bool = False,
        warm_start: Artefact | None = None,
        cold_reason: str = "",
        solve_hook: SolveHook | None = None,
    ) -> None:
        self._workspace = Path(workspace) if workspace is not None else None
        self._overwrite = overwrite_workspace
        self._warm_start = warm_start
        self._cold_reason = cold_reason
        self._solve_hook = solve_hook

    def with_solve_hook(self, hook: SolveHook) -> SolveStage:
        """Return a copy of this stage reporting its progress through ``hook``."""
        return SolveStage(
            workspace=self._workspace,
            overwrite_workspace=self._overwrite,
            warm_start=self._warm_start,
            cold_reason=self._cold_reason,
            solve_hook=hook,
        )

    def describe(self) -> StageDescription:
        """Return the registry's description of this stage."""
        return describe(self.name)

    def manifest_record(self, inputs: StageInputs) -> ManifestRecord:
        """Return what the solve did: its ladder, warm start, wall distance and stabilisation."""
        summary = inputs.require(self.name).summary
        # ``wall_distance`` is absent when no wall correction read the field; a solve always
        # records ``warm_start``, ``cold`` with its reason when it was offered no neighbour.
        return ManifestRecord(
            ladder=dict(summary),
            stabilisation=str(summary["stabilisation"]) if "stabilisation" in summary else None,
            stabilisation_parameters=mapping_in(summary, "stabilisation_parameters"),
            stabilisation_provenance=mapping_in(summary, "stabilisation_provenance"),
            peclet=mapping_in(summary, "peclet"),
            warm_start=mapping_in(summary, "warm_start"),
            wall_distance=mapping_in(summary, "wall_distance"),
        )

    def deviations(self, inputs: StageInputs) -> tuple[ContributedDeviation, ...]:
        """Return the terms a composed model leaves out of its registered model and adds to it."""
        parameters = inputs.require(self.name).parameters
        composed = (mapping_in(parameters, "model_options") or {}).get("terms")
        if composed is None:
            return ()
        model = str(parameters["model"])
        left_out, added = composition(model, composed)
        said = [
            f"{words} {', '.join(names)}"
            for words, names in (("leaves out", left_out), ("adds", added))
            if names
        ]
        return (
            ContributedDeviation(
                source=TERMS_PATH,
                # FR-25, FR-40
                description=f"a model composed of terms, which {' and '.join(said)}. Its base is "
                f"{model}, and no reference verifies the composed model as a whole",
            ),
        )

    def key(self, inputs: StageInputs) -> SolutionArtefact:
        """Return the artefact key this case will produce, without solving it."""
        resolved, ingested, mesh, materials, fields, supplied = self._prepare(inputs, load=False)
        del ingested, supplied
        return SolutionArtefact(
            parameters=resolved.solve_provenance,
            inputs=_input_hashes(mesh, materials, fields),
        )

    def _prepare(
        self, inputs: StageInputs, *, load: bool
    ) -> tuple[
        ResolvedCase,
        IngestedMesh | None,
        Artefact,
        Artefact,
        Artefact | None,
        ResolvedFields | None,
    ]:
        resolved = inputs.resolved
        mesh = inputs.require("mesh")
        # A key needs the mesh artefact's hash, not the mesh it points at.
        ingested = deployed_mesh(resolved, mesh) if load else None
        materials = inputs.require("materials")
        # A deposited charge comes only from the stage-7 artefact handed down.
        require_charge_artefact(resolved, inputs.upstream.get("charge"))
        reads_supplied = resolved.charge is not None or resolved.eps_r is not None
        fields = inputs.require("charge") if reads_supplied else inputs.upstream.get("charge")
        # Read, not gated: the key must not need an integral over the mesh.
        supplied = read_fields(resolved) if reads_supplied and load else None
        return resolved, ingested, mesh, materials, fields, supplied

    def run(
        self,
        inputs: StageInputs,
        *,
        progress: Progress | None = None,
        cancel: CancelToken | None = None,
    ) -> SolutionArtefact:
        """Solve the case and emit the stage-10 artefact."""
        check_cancelled(cancel, "the solve")
        # The payload is written only after the ladder has run; refuse a missing workspace first.
        scratch_directory(self._workspace, self.name, overwrite=self._overwrite)
        report(progress, 0.0, "reading and gating the mesh")
        resolved, ingested, mesh_artefact, materials, fields_artefact, supplied = self._prepare(
            inputs, load=True
        )
        assert ingested is not None  # load=True ingests

        report(progress, 0.0, f"loading the mesh from {ingested.source.name}")
        check_cancelled(cancel, "loading the mesh")
        mesh = ingested.mesh
        order = int(resolved.model_options.get("order", AXISYMMETRIC.element_order))
        measures = AXISYMMETRIC.at_order(order)

        if reads_distance(resolved):
            report(progress, LOAD_FRACTION / 2, "solving for the wall distance field")
            check_cancelled(cancel, "the wall-distance solve")
        distance: Expression = wall_distance_field(resolved, mesh, order=order)
        # NUM-34 on the field the corrections read: a low sample would be clamped (PHY-02)
        # into a plausible wrong current.
        wall_distance = check_wall_distance(
            resolved, mesh, distance, coordinates=measures.coordinate_names
        )

        if supplied is not None or resolved.deposits_charge:
            report(progress, LOAD_FRACTION, "gating the supplied fields, reading the deposit")
            check_cancelled(cancel, "the fields")
        # Gated, not re-read: the reference table is 77 MB of text and two reads can key
        # one field and assemble another.
        fields = case_fields(
            resolved, supplied, fields_artefact, mesh, measures=measures, cancel=cancel
        )

        path = ladder(resolved, mesh, measures, distance, fields)
        warm, cold_reason = self._warm(
            resolved,
            mesh,
            measures,
            distance,
            fields,
            mesh_content_hash=ingested.content_hash,
        )
        history: list[dict[str, Any]] = []
        rising = _rising(progress)

        def climb(rungs: tuple[Rung, ...], initial: ModelSolution | None) -> LadderResult:
            prepared, on_rung, on_solved = self._instrumented(
                resolved, rungs, history, progress=rising, cancel=cancel
            )
            with _task_manager():
                return run_ladder(prepared, initial=initial, on_rung=on_rung, on_solved=on_solved)

        result: LadderResult | None = None
        refused: GateViolationError | None = None
        if warm is not None:
            try:
                # The ladder's last rung is the target point; the rest is a path the
                # neighbour already supplies.
                result = climb(path[-1:], warm.solution)
            except _FAILED_START as error:
                logger.warning(
                    "The solve from the warm start %s failed, and the ladder climbs cold: %s",
                    short(warm.source),
                    error,
                )
                cold_reason = f"the solve from the neighbour's state failed: {error}"
                if isinstance(error, GateViolationError):
                    # Without its frames, which keep the failed solve's matrix alive.
                    refused = error.with_traceback(None)
        if result is None:
            # After the handler, whose exception keeps the failed solve's matrix alive.
            warm = None
            history.clear()
            try:
                result = climb(path, None)
            except _FAILED_START as error:
                if refused is None:
                    raise
                # What is raised is the cold solve's, the same whichever neighbour was offered.
                raise error from refused
        report(progress, 1.0, f"converged in {result.iterations} Newton iterations")

        payload = self._write(
            result.solution,
            resolved=resolved,
            mesh_content_hash=ingested.content_hash,
            boundaries=path[-1].boundaries,
        )
        payload[NEWTON_HISTORY_KEY] = self._write_history(history)
        return SolutionArtefact(
            parameters=resolved.solve_provenance,
            inputs=_input_hashes(mesh_artefact, materials, fields_artefact),
            payload=payload,
            summary={
                **result.summary(),
                **_field_summary(fields),
                **_wall_distance_summary(wall_distance),
                **_packing_summary(result.solution, measures),
                FIELD_NORMS: _field_norms(result.solution, measures),
                "warm_start": cold_start(cold_reason) if warm is None else warm.summary(),
                # A record, not a parameter: no key reads it.
                "threads": pinned_threads(),
            },
        )

    def _warm(
        self,
        resolved: ResolvedCase,
        mesh: Mesh,
        measures: Measures,
        distance: Expression,
        fields: ResolvedFields,
        *,
        mesh_content_hash: str,
    ) -> tuple[WarmStart | None, str]:
        if self._warm_start is None:
            return None, self._cold_reason or "no warm start was offered to this solve"
        try:
            payload = warm_start_payload(self._warm_start)
            found = load_initial(
                payload,
                resolved=resolved,
                mesh=mesh,
                measures=measures,
                distance=distance,
                fields=fields,
                mesh_content_hash=mesh_content_hash,
                source=self._warm_start.hash,
            )
        except (
            StateMismatchError,
            InvalidValueError,
            ComputedValueError,
            OSError,
            ValueError,
            BadZipFile,
        ) as error:
            logger.warning(
                "The warm start from %s is refused, and the ladder climbs cold: %s",
                self._warm_start.short_hash,
                error,
            )
            return None, f"the neighbour's state was refused: {error}"
        return found, ""

    def _instrumented(
        self,
        resolved: ResolvedCase,
        rungs: tuple[Rung, ...],
        history: list[dict[str, Any]],
        *,
        progress: Progress | None,
        cancel: CancelToken | None,
    ) -> tuple[tuple[Rung, ...], Callable[[int, Rung], None], Callable[[int, RungResult], None]]:
        settings = resolved.newton
        hook = self._solve_hook
        span = 1.0 - LOAD_FRACTION
        # Grows with each rung the ladder adds.
        total = [max(len(rungs), 1)]
        iterations = max(settings.max_iterations, 1)

        # One decision for both the hook and the injection, so they cannot disagree.
        def reports(rung: Rung) -> bool:
            return declaration(rung.model.name).reports_newton

        # A cell: ``solve`` knows nothing of the ladder.
        current = [0]

        def on_rung(index: int, rung: Rung) -> None:
            current[0] = index
            history.append(
                {
                    "name": rung.name,
                    "stage": rung.stage,
                    "reporting": reports(rung),
                    "tolerance": settings.relative_tolerance,
                    "steps": [],
                }
            )
            check_cancelled(cancel, f"continuation step {rung.name!r}")
            report(
                progress, LOAD_FRACTION + span * index / total[0], f"continuation step {rung.name}"
            )
            if hook is not None:
                hook.rung(
                    rung.name,
                    rung.stage,
                    index,
                    total[0],
                    reports(rung),
                    settings.relative_tolerance,
                )

        def on_solved(index: int, record: RungResult) -> None:
            if hook is not None:
                hook.rung_solved(record.name, record.seconds, record.iterations)

        def on_step(step: NewtonStep) -> None:
            history[-1]["steps"].append(
                {
                    "iteration": step.iteration,
                    "residual": step.residual,
                    "update": step.update,
                    "damping": step.damping,
                    "trials": step.trials,
                    "forced": step.forced,
                }
            )
            check_cancelled(cancel, f"Newton iteration {step.iteration}")
            within = min(1.0, step.iteration / iterations)
            report(
                progress,
                LOAD_FRACTION + span * (current[0] + within) / total[0],
                f"iteration {step.iteration}, residual {step.residual:.3e}",
            )
            if hook is not None:
                hook.step(
                    step.iteration,
                    step.residual,
                    step.update,
                    step.damping,
                    step.trials,
                    step.forced,
                )

        def counted(build: Callable[[float], Rung]) -> Callable[[float], Rung]:
            def added(salt_M: float) -> Rung:
                total[0] += 1
                return prepared(build(salt_M))

            return added

        def prepared(rung: Rung) -> Rung:
            return replace(
                rung,
                solve_kwargs={
                    **dict(rung.solve_kwargs),
                    "settings": settings,
                    "solver": resolved.linear_solver,
                    **({"callback": on_step} if reports(rung) else {}),
                },
                between=None if rung.between is None else counted(rung.between),
            )

        return tuple(prepared(rung) for rung in rungs), on_rung, on_solved

    def _write(
        self,
        solution: ModelSolution,
        *,
        resolved: ResolvedCase,
        mesh_content_hash: str,
        boundaries: CoupledBoundaries,
    ) -> dict[str, Path]:
        directory = scratch_directory(self._workspace, self.name, overwrite=self._overwrite)
        target = save(
            solution,
            directory / STATE_FILENAME,
            resolved=resolved,
            mesh_content_hash=mesh_content_hash,
            boundaries=boundaries,
        )
        return {STATE_KEY: target}

    def _write_history(self, history: list[dict[str, Any]]) -> Path:
        record = require_workspace(self._workspace, self.name) / NEWTON_HISTORY_FILENAME
        record.write_bytes(canonical({"rungs": history}))
        return record
