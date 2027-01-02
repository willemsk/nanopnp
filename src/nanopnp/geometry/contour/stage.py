"""Stage 4: the parameters that key a contour, and the stage itself (FR-07)."""

from __future__ import annotations

import logging
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import TYPE_CHECKING

from nanopnp.core.hashing import Canonicalisable
from nanopnp.core.stages import (
    CancelToken,
    Progress,
    StageDescription,
    check_cancelled,
    describe,
    report,
)
from nanopnp.density.radii import KERNEL_RADII, radius_set_digest
from nanopnp.geometry.contour.measured import (
    BAND_HIGH_NM,
    CLOSING_SPACINGS,
    FEATURE_FACTOR,
    RESAMPLE_SPACINGS,
    SPLINE_SPACINGS,
    condition_map,
    gate,
    gate_inputs,
    lumen_change,
)
from nanopnp.geometry.contour.outline import (
    CONNECTIVITY,
    QUAD_SEGS,
    TAUBIN_LAMBDA,
    TAUBIN_MU,
    TAUBIN_PASSES,
)
from nanopnp.geometry.profile import (
    LOCAL_EDGES,
    PIPELINE_SOURCE,
    PROFILE_SCHEMA,
    PoreProfile,
    ProfileProvenance,
    min_feature_size,
    min_vertex_spacing,
    signed_area,
    write_profile,
)
from nanopnp.geometry.profile import PAYLOAD_NAME as PROFILE_PAYLOAD
from nanopnp.io.artefact import ProfileArtefact
from nanopnp.io.case import Contour, Density, UnsupportedCaseSection
from nanopnp.io.manifest import ManifestRecord, picked
from nanopnp.io.workspace import scratch_directory
from nanopnp.structure.ensemble import PAYLOAD_NAME as ENSEMBLE_PAYLOAD
from nanopnp.structure.ensemble import AlignedEnsemble
from nanopnp.structure.protonated import RadiusEdit
from nanopnp.symmetry.reduce import PAYLOAD_NAME as REDUCED_PAYLOAD
from nanopnp.symmetry.reduce import ReducedMap

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.io.artefact import StageInputs
    from nanopnp.io.resolved import ResolvedCase

logger = logging.getLogger(__package__)

KEY_CONSTANTS: Mapping[str, Canonicalisable] = {
    "connectivity": CONNECTIVITY,
    "closing": {"radius": f"{CLOSING_SPACINGS:g}h", "quad_segs": QUAD_SEGS},
    "taubin": {
        "lambda": TAUBIN_LAMBDA,
        "mu": TAUBIN_MU,
        "passes": TAUBIN_PASSES,
        "resample": f"h/{1.0 / RESAMPLE_SPACINGS:g}",
    },
    "spacing": "h",
    "feature": {"factor": FEATURE_FACTOR, "local_edges": LOCAL_EDGES},
    "band": {"low": "-h", "high_nm": BAND_HIGH_NM},
}

PAYLOAD_NAME = PROFILE_PAYLOAD

CITATION = "nanopnp stage 4, SPECIFICATION.md section 5.2.1"


def _specs(inputs: StageInputs) -> tuple[Contour, Density]:
    resolved = inputs.resolved
    if resolved.contour is None or resolved.density is None:
        raise UnsupportedCaseSection(
            f"The case {inputs.resolved.name!r} carries no structure: section, so stage 4 has "
            "no map to contour. Add a structure: section.",
            case_paths=("structure",),
        )
    return resolved.contour, resolved.density


def contour_parameters(
    contour: Contour, density: Density, radius_edits: Sequence[RadiusEdit] = ()
) -> dict[str, Canonicalisable]:
    """Return the stage-4 key's parameters: the block, h, the constants and the radius set.

    The radius edits enter only where there are some, and the spline only where it is on.
    """
    name = KERNEL_RADII[density.kernel]
    parameters: dict[str, Canonicalisable] = {
        "contour": contour.model_dump(mode="json", exclude=None if contour.spline else {"spline"}),
        "h_nm": density.grid_spacing_nm,
        **KEY_CONSTANTS,
        "radius_set": {"name": name, "sha256": radius_set_digest(name)},
    }
    if contour.spline:
        parameters["spline"] = {"curve": "periodic cubic", "sample": f"{SPLINE_SPACINGS:g}h"}
    if radius_edits:
        parameters["radius_edits"] = [list(edit) for edit in radius_edits]
    return parameters


def probe_radius_edits(resolved: ResolvedCase) -> tuple[RadiusEdit, ...]:
    """Return the case's radius edits that stage 2 applied, and so the probe applies too.

    Under ``geometry.density.atoms: as_loaded`` stage 2 does not scale, so there are none.
    """
    if resolved.density is None or resolved.density.atoms != "protonated":
        return ()
    return tuple(
        (edit.parent, edit.resid, edit.icode, float(edit.value))
        for edit in sorted(
            resolved.protonation.edits, key=lambda edit: (edit.parent, edit.resid, edit.icode)
        )
        if edit.kind == "radius"
    )


_RECORDED: tuple[str, ...] = (
    "isolevel",
    "smoothing",
    "simplify_tol_nm",
    "spline",
    "h_c_nm",
    "vertex_count",
    "min_vertex_spacing_nm",
    "min_feature_size_nm",
    "holes_filled",
    "band",
    "constriction",
)


class ContourStage:
    """Stage 4: stage 3's (r, z) mean to a conditioned, gated profile loop."""

    name = "contour"

    def __init__(self, *, workspace: Path | None = None, overwrite_workspace: bool = False) -> None:
        self._workspace = Path(workspace) if workspace is not None else None
        self._overwrite = overwrite_workspace

    def describe(self) -> StageDescription:
        """Return the registry's description of this stage."""
        return describe(self.name)

    def manifest_record(self, inputs: StageInputs) -> ManifestRecord:
        """Return the contour's level, smoothing and measures the manifest records."""
        return ManifestRecord(contour=picked(inputs.require(self.name).summary, _RECORDED))

    def key(self, inputs: StageInputs) -> ProfileArtefact:
        """Return the artefact key from the block, h, the constants and stages 1 and 3."""
        return self._key(inputs, *_specs(inputs))

    def _key(self, inputs: StageInputs, contour: Contour, density: Density) -> ProfileArtefact:
        return ProfileArtefact(
            parameters=contour_parameters(contour, density, probe_radius_edits(inputs.resolved)),
            inputs={
                "structure": inputs.require("structure").hash,
                "symmetry": inputs.require("symmetry").hash,
            },
        )

    def run(
        self,
        inputs: StageInputs,
        *,
        progress: Progress | None = None,
        cancel: CancelToken | None = None,
    ) -> ProfileArtefact:
        """Extract, condition and gate the contour, and emit the stage-4 artefact.

        Raises
        ------
        ContourGateError
            At the first criterion the contour fails.
        """
        contour, density = _specs(inputs)
        key = self._key(inputs, contour, density)
        structure = inputs.require("structure")
        symmetry = inputs.require("symmetry")
        h = density.grid_spacing_nm
        directory = scratch_directory(self._workspace, self.name, overwrite=self._overwrite)

        check_cancelled(cancel, "reading the reduced map")
        report(progress, 0.0, "reading the reduced map")
        reduced = ReducedMap.read(symmetry.payload[REDUCED_PAYLOAD])
        conditioned = condition_map(reduced, contour, density)
        loop = conditioned.loop
        report(progress, 0.1, f"contour conditioned to {len(loop)} vertices")

        check_cancelled(cancel, "reading the aligned ensemble")
        ensemble = AlignedEnsemble.read(structure.payload[ENSEMBLE_PAYLOAD])

        def scaled(fraction: float, message: str) -> None:
            report(progress, 0.15 + 0.8 * fraction, message)

        planes, probe, radii = gate_inputs(
            loop,
            reduced.z_nm,
            ensemble,
            density,
            radius_edits=probe_radius_edits(inputs.resolved),
            progress=scaled,
            cancel=cancel,
        )
        checked = gate(loop, spacing_nm=h, planes_nm=planes, probe_nm=probe)
        change = lumen_change(conditioned.raw_loops, loop, planes)

        digest = reduced.digest()
        profile = PoreProfile(
            schema=PROFILE_SCHEMA,
            name=f"contour-{key.hash[:12]}",
            description=(
                f"The isolevel-{contour.isolevel:g} contour of stage 3's mean, conditioned and "
                "gated by stage 4, in the stage-1 frame"
            ),
            provenance=ProfileProvenance(
                source=PIPELINE_SOURCE,
                citation=CITATION,
                sha256=digest,
                vertex_count=len(loop),
                min_vertex_spacing_nm=min_vertex_spacing(loop),
                min_feature_size_nm=min_feature_size(loop),
                signed_area_nm2=signed_area(loop),
            ),
            vertices=[(float(r), float(z)) for r, z in loop],
        )
        path = write_profile(profile, directory / f"{PAYLOAD_NAME}.yaml")
        logger.info(
            "contour: %d vertices, spacing %.4f nm, feature size %.4f nm, band [%+.3f, %+.3f] nm, "
            "constriction %.3f nm at z = %.2f nm",
            len(loop),
            profile.provenance.min_vertex_spacing_nm,
            profile.provenance.min_feature_size_nm,
            checked["band"]["low"]["value_nm"],
            checked["band"]["high"]["value_nm"],
            checked["constriction"]["r_nm"],
            checked["constriction"]["z_nm"],
        )
        report(progress, 1.0, "contour written")
        summary: dict[str, Canonicalisable] = {
            "isolevel": contour.isolevel,
            "smoothing": contour.smoothing,
            # The spline replaces the simplification, so a record names one of the two.
            **(
                {"spline": True} if contour.spline else {"simplify_tol_nm": contour.simplify_tol_nm}
            ),
            "h_c_nm": h,
            "vertex_count": len(loop),
            "min_vertex_spacing_nm": profile.provenance.min_vertex_spacing_nm,
            "min_feature_size_nm": profile.provenance.min_feature_size_nm,
            "signed_area_nm2": profile.provenance.signed_area_nm2,
            "holes_filled": conditioned.record["holes_filled"],
            "band": checked["band"],
            "constriction": checked["constriction"],
            "conditioning": {**conditioned.record, "lumen_change": change},
            "gate": checked,
            "radius_set": {"name": radii.name, "sha256": radii.sha256},
            "reduced_payload_digest": digest,
        }
        return ProfileArtefact(
            parameters=key.parameters,
            inputs=key.inputs,
            payload={PAYLOAD_NAME: path},
            summary=summary,
        )
