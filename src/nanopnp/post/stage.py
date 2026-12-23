"""Stages 11 and 12 of section 5.2: the quantities of interest, and the report."""

from __future__ import annotations

import logging
from dataclasses import dataclass, replace
from pathlib import Path
from typing import TYPE_CHECKING

from nanopnp.core.errors import ComputedValueError
from nanopnp.core.stages import (
    CancelToken,
    Progress,
    StageDescription,
    check_cancelled,
    describe,
    report,
)
from nanopnp.io.artefact import Artefact, QoIArtefact, ReportArtefact, StageInputs
from nanopnp.io.manifest import ManifestRecord, mapping_in
from nanopnp.io.workspace import scratch_directory
from nanopnp.mesh.ingest import deployed_mesh
from nanopnp.numerics.measures import AXISYMMETRIC
from nanopnp.physics.registry import declaration
from nanopnp.post import qoi as qoi_post
from nanopnp.post.export import EXPORT_SCHEMA, export_solution
from nanopnp.post.indicator import axial_indicator
from nanopnp.post.outputs import (
    ALWAYS_KEYS,
    EXTENSION_INNER,
    EXTENSION_OUTER,
    Extraction,
    SelectionError,
    extension_shell,
    output,
)
from nanopnp.post.reversal import SOLVING_OUTPUTS, BiasSolver
from nanopnp.solve.continuation import Rung, electrode_potential, run_ladder
from nanopnp.solve.state import STATE_FILENAME, STATE_KEY, restore_rung

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from collections.abc import Mapping

    from nanopnp.core.hashing import Canonicalisable
    from nanopnp.io.resolved import ResolvedCase
    from nanopnp.mesh.adapter import MeshData
    from nanopnp.physics.interface import ModelSolution

__all__ = [
    "BAND_FRACTION",
    "EXTENSION_INNER",
    "EXTENSION_OUTER",
    "MEMBRANE_MATERIAL",
    "QoIStage",
    "ReportStage",
    "SelectionError",
    "extension_shell",
    "membrane_band",
]

logger = logging.getLogger(__name__)

MEMBRANE_MATERIAL = "membrane"

BAND_FRACTION = 0.8


def membrane_band(
    data: MeshData,
    *,
    fraction: float = BAND_FRACTION,
    material: str = MEMBRANE_MATERIAL,
) -> tuple[float, float]:
    """Return the transition band ``(lower_nm, upper_nm)`` of the membrane, in nm.

    Raises
    ------
    SelectionError
        If ``fraction`` is not in (0, 1], or the mesh carries no such material.
    """
    import numpy as np

    if not 0.0 < fraction <= 1.0:
        raise SelectionError(f"The fraction is {fraction}. It must lie in (0, 1].")
    if material not in data.materials:
        known = ", ".join(data.materials) or "none"
        raise SelectionError(
            f"The indicator band is taken from the {material!r} material's axial extent. This mesh "
            f"carries no such material. It has {known}. A band across the "
            "whole domain puts grad(psi) on the reservoir caps. There, the indicator's identity "
            "with the cap flux no longer holds.",
            rule=("NUM-24",),
        )
    index = data.materials.index(material)
    selected = data.triangles[data.triangle_material == index]
    z = data.vertices[np.unique(selected), 1]
    lower, upper = float(z.min()), float(z.max())
    middle = 0.5 * (lower + upper)
    half = 0.5 * (upper - lower) * fraction
    return (middle - half, middle + half)


def _band(data: MeshData, options: Mapping[str, Canonicalisable]) -> tuple[float, float]:
    supplied = options.get("indicator_band_nm")
    if supplied is None:
        return membrane_band(data)
    lower, upper = supplied
    if not lower < upper:
        raise SelectionError(
            f"indicator_band_nm is ({lower}, {upper}). It must be increasing in z. An inverted "
            "band flips the sign of every current."
        )
    return (float(lower), float(upper))


def _check_selection(outputs: tuple[str, ...]) -> None:
    for word in outputs:
        refusal = output(word).refusal
        if refusal is not None:
            raise SelectionError(refusal)


def _key_parameters(
    data: MeshData, outputs: tuple[str, ...], options: Mapping[str, Canonicalisable]
) -> dict[str, Canonicalisable]:
    merged: dict[str, Canonicalisable] = {}
    for word in outputs:
        parameters = output(word).parameters
        if parameters is not None:
            merged.update(parameters(data, options))
    return merged


@dataclass(frozen=True)
class _Prepared:
    resolved: ResolvedCase
    data: MeshData
    case_hash: str
    solution: Artefact
    outputs: tuple[str, ...]
    band: tuple[float, float] | None
    parameters: Mapping[str, Canonicalisable]


class QoIStage:
    """Stage 11: a converged solution to the scalar quantities of interest."""

    name = "qoi"

    def describe(self) -> StageDescription:
        """Return the registry's description of this stage."""
        return describe(self.name)

    def manifest_record(self, inputs: StageInputs) -> ManifestRecord:
        """Return the clamp activations and stabilisation's contribution to the current."""
        summary = inputs.require(self.name).summary
        clamps = summary.get("clamp_activations")
        return ManifestRecord(
            clamp_activations=clamps if isinstance(clamps, int) else None,
            stabilisation_currents_A=mapping_in(summary, "stabilisation_currents_A"),
        )

    def key(self, inputs: StageInputs) -> QoIArtefact:
        """Return the artefact key this extraction will produce, without running it."""
        prepared = self._prepare(inputs)
        return QoIArtefact(
            case_hash=prepared.case_hash,
            solution_hash=prepared.solution.hash,
            outputs=prepared.outputs,
            indicator_band_nm=prepared.band,
            output_parameters=prepared.parameters,
        )

    def _prepare(self, inputs: StageInputs) -> _Prepared:
        resolved = inputs.resolved
        outputs = tuple(resolved.outputs)
        # Before the mesh is read, so that a walk keyed with no mesh built yet is refused too.
        _check_selection(outputs)
        ingested = deployed_mesh(resolved, inputs.upstream.get("mesh"))
        parameters = _key_parameters(ingested.data, outputs, inputs.options)
        # A model without transport has no current to take, and its mesh may carry no membrane.
        transport = declaration(resolved.model).transport
        band = _band(ingested.data, inputs.options) if transport else None
        return _Prepared(
            resolved=resolved,
            data=ingested.data,
            case_hash=inputs.require("case").hash,
            solution=inputs.require("solve"),
            outputs=outputs,
            band=band,
            parameters=parameters,
        )

    def run(
        self,
        inputs: StageInputs,
        *,
        progress: Progress | None = None,
        cancel: CancelToken | None = None,
    ) -> QoIArtefact:
        """Extract every selected quantity and emit the stage-11 artefact.

        Raises
        ------
        SelectionError
            If ``outputs:`` asks for something this run cannot produce.
        Cancelled
            If ``cancel`` turns true; no artefact is written.
        """
        check_cancelled(cancel, "the extraction")
        report(progress, 0.0, "resolving the case")
        prepared = self._prepare(inputs)
        bias_V = qoi_post.cis_referenced_bias(prepared.resolved.bias_V, prepared.resolved.ground)
        band = prepared.band
        if band is None:
            # No transport: nothing to extract, no indicator, and nothing to restore.
            report(progress, 1.0, "the model declares no quantity of interest")
            return QoIArtefact(
                case_hash=prepared.case_hash,
                solution_hash=prepared.solution.hash,
                outputs=prepared.outputs,
                indicator_band_nm=None,
                output_parameters=prepared.parameters,
                summary={"bias_V": bias_V},
            )

        report(progress, 0.2, "restoring the converged state")
        check_cancelled(cancel, "restoring the state")
        state_path = prepared.solution.payload.get(STATE_KEY)
        if state_path is None:
            carried = ", ".join(sorted(prepared.solution.payload)) or "nothing"
            raise ComputedValueError(
                f"The solve artefact carries no {STATE_KEY!r} payload (the {STATE_FILENAME} "
                f"record). It carries {carried}. "
                "Stage 11 restores the state to reassemble the residual and cannot extract "
                "from a summary alone.",
                rule=("NUM-25",),
            )
        solution, rung = restore_rung(
            Path(state_path),
            resolved=inputs.resolved,
            mesh_artefact=inputs.upstream.get("mesh"),
            charge_artefact=inputs.upstream.get("charge"),
        )
        order = int(prepared.resolved.model_options.get("order", AXISYMMETRIC.element_order))
        measures = AXISYMMETRIC.at_order(order)
        mesh = solution.space.mesh

        report(progress, 0.4, "building the domain indicator")  # NUM-24
        check_cancelled(cancel, "the indicator")
        lower, upper = band
        indicator = axial_indicator(mesh, lower_nm=lower, upper_nm=upper, order=order)

        report(progress, 0.5, "extracting the scalar quantities")
        check_cancelled(cancel, "the scalar extraction")
        quantities = qoi_post.extract(
            solution,
            measures,
            indicator,
            # With trans grounded the bias sits on cis, and the +z current responds to its negative.
            bias_V=bias_V,
            equal_reservoirs=prepared.resolved.reservoir_ratio is None,
        )

        extraction = Extraction(
            solution=solution,
            measures=measures,
            data=prepared.data,
            bias_V=bias_V,
            band_nm=band,
            quantities=quantities,
            parameters=prepared.parameters,
            indicator=indicator,
            solve_at=(
                _bias_solver(prepared.resolved, rung, cancel)
                if SOLVING_OUTPUTS & set(prepared.outputs)
                else None
            ),
        )
        record = quantities.summary()
        summary: dict[str, Canonicalisable] = {
            "indicator_band_nm": list(band),
            **{key: value for key, value in record.items() if key in ALWAYS_KEYS},
        }
        for word in prepared.outputs:
            selected = output(word)
            if selected.extract is not None:
                report(progress, 0.8, f"extracting {word}")
                check_cancelled(cancel, f"the {word} extraction")
                extracted = selected.extract(extraction)
                # Resolution reserved only the stated keys from physics.names; another would be
                # a number no formula over the run could read.
                beyond = sorted(set(extracted) - selected.keys)
                if beyond:
                    raise ComputedValueError(
                        f"The output {word!r} wrote {', '.join(beyond)}, beyond the keys it "
                        f"states ({', '.join(sorted(selected.keys))})."
                    )
                summary.update(extracted)

        report(progress, 1.0, f"extracted {len(prepared.outputs)} selected outputs")
        return QoIArtefact(
            case_hash=prepared.case_hash,
            solution_hash=prepared.solution.hash,
            outputs=prepared.outputs,
            indicator_band_nm=prepared.band,
            output_parameters=prepared.parameters,
            summary=summary,
        )


def _bias_solver(resolved: ResolvedCase, rung: Rung, cancel: CancelToken | None) -> BiasSolver:
    thermal_V = rung.model.scales.potential_V

    def solve(bias_V: float, initial: ModelSolution) -> ModelSolution:
        at = replace(
            rung,
            name=f"{rung.name}-at-{bias_V * 1e3:+.4f}mV",
            solve_kwargs={
                **rung.solve_kwargs,
                "potential_values": electrode_potential(
                    rung.mesh,
                    ground=resolved.ground,
                    # The search runs on the cis-referenced bias; the case's is its negative under
                    # trans.
                    bias_V=qoi_post.cis_referenced_bias(bias_V, resolved.ground),
                    ratio=resolved.reservoir_ratio,
                    thermal_V=thermal_V,
                ),
                "settings": resolved.newton,
                "solver": resolved.linear_solver,
            },
        )

        def on_rung(index: int, each: Rung) -> None:
            check_cancelled(cancel, f"the solve at {bias_V:+.6e} V")

        return run_ladder((at,), initial=initial, on_rung=on_rung).solution

    return BiasSolver(
        solve=solve,
        tolerance_V=resolved.newton.relative_tolerance * thermal_V,
        thermal_V=thermal_V,
        reservoir_ratio=resolved.reservoir_ratio,
    )


class ReportStage:
    """Stage 12: what the run wrote, and the hashes of what it was written from."""

    name = "report"

    def __init__(self, *, workspace: Path | None = None, overwrite_workspace: bool = False) -> None:
        self._workspace = Path(workspace) if workspace is not None else None
        self._overwrite = overwrite_workspace

    def describe(self) -> StageDescription:
        """Return the registry's description of this stage."""
        return describe(self.name)

    def key(self, inputs: StageInputs) -> ReportArtefact:
        """Return the artefact key this report will produce, without writing it."""
        case_hash, qoi, solution = self._hashes(inputs)
        return ReportArtefact(
            case_hash=case_hash,
            qoi_hash=qoi.hash,
            solution_hash=solution.hash,
            exports=self._exports(inputs),
            export_schema=EXPORT_SCHEMA,
        )

    def _exports(self, inputs: StageInputs) -> tuple[str, ...]:
        return tuple(word for word in inputs.resolved.outputs if output(word).export)

    def _hashes(self, inputs: StageInputs) -> tuple[str, Artefact, Artefact]:
        return inputs.require("case").hash, inputs.require("qoi"), inputs.require("solve")

    def run(
        self,
        inputs: StageInputs,
        *,
        progress: Progress | None = None,
        cancel: CancelToken | None = None,
    ) -> ReportArtefact:
        """Write whatever ``outputs:`` selected and emit the stage-12 artefact.

        Raises
        ------
        Cancelled
            If ``cancel`` turns true; no artefact and no file are written.
        """
        check_cancelled(cancel, "the report")
        report(progress, 0.0, "collecting the run's artefacts")
        exports = self._exports(inputs)
        case_hash, qoi, solution = self._hashes(inputs)

        payload: dict[str, Path] = {}
        summary: dict[str, Canonicalisable] = {"exports": list(exports)}
        if exports:
            report(progress, 0.3, "restoring the converged state for export")
            check_cancelled(cancel, "the field export")
            payload, written = self._export(inputs, solution)
            summary["files"] = written
        report(progress, 1.0, f"wrote {len(payload)} file(s)")
        return ReportArtefact(
            case_hash=case_hash,
            qoi_hash=qoi.hash,
            solution_hash=solution.hash,
            exports=exports,
            export_schema=EXPORT_SCHEMA,
            payload=payload,
            summary=summary,
        )

    def _export(
        self, inputs: StageInputs, solution: Artefact
    ) -> tuple[dict[str, Path], dict[str, Canonicalisable]]:
        export = export_solution(inputs, solution, self._directory())
        payload = {path.name: path for path in export.paths()}
        record: dict[str, Canonicalisable] = {
            "paths": sorted(payload),
            "attributes": {key: list(value) for key, value in export.attributes.items()},
        }
        return payload, record

    def _directory(self) -> Path:
        return scratch_directory(self._workspace, self.name, overwrite=self._overwrite)
