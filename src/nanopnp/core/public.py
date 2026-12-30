"""The public surface and package version."""

from __future__ import annotations

from importlib.metadata import PackageNotFoundError, version

try:
    __version__ = version("nanopnp")
except PackageNotFoundError:  # pragma: no cover - only when running from a bare source tree
    __version__ = "0.0.0.dev0"

PUBLIC: dict[str, str] = {
    "Case": "nanopnp.api.case",
    "case_schema": "nanopnp.api.case",
    "Session": "nanopnp.api.session",
    "Project": "nanopnp.api.project",
    "ProjectModels": "nanopnp.api.project.models",
    "ProjectStudies": "nanopnp.api.project.studies",
    "ProjectRuns": "nanopnp.api.project.runs",
    "ProjectResults": "nanopnp.api.project.results",
    "ProjectInputs": "nanopnp.api.project.inputs",
    "ProjectStorage": "nanopnp.api.project.storage",
    "ProjectWindow": "nanopnp.api.project.window",
    "ProjectLibrary": "nanopnp.api.project.library",
    "ModelUsers": "nanopnp.api.project.models",
    "BuiltOn": "nanopnp.api.project.models",
    "Impact": "nanopnp.api.project.models",
    "SentBack": "nanopnp.api.project.models",
    "Staleness": "nanopnp.api.project.runs",
    "SweepPoint": "nanopnp.api.project.runs",
    "Preflight": "nanopnp.api.project.studies",
    "LibraryModel": "nanopnp.api.project.library",
    "Update": "nanopnp.api.project.library",
    "Origin": "nanopnp.io.models",
    "RunResult": "nanopnp.pipeline.run",
    "SolverProcess": "nanopnp.api.solver",
    "RunRequest": "nanopnp.api.solver",
    "SolveOutcome": "nanopnp.api.solver",
    "follow_solve": "nanopnp.api.solver",
    "RunData": "nanopnp.api.results",
    "compare_runs": "nanopnp.api.results",
    "RunComparison": "nanopnp.api.results",
    "trust_summary": "nanopnp.api.trust",
    "TrustSummary": "nanopnp.api.trust",
    "Sweep": "nanopnp.api.sweep",
    "SweepResult": "nanopnp.api.sweep",
    "Estimate": "nanopnp.sweep.estimate",
    "Artefact": "nanopnp.io.artefact",
    "Store": "nanopnp.io.store",
    "orient_pore": "nanopnp.structure.orient",
    "PhysicsModel": "nanopnp.physics.interface",
    "TransportModel": "nanopnp.physics.interface",
    "ModelDeclaration": "nanopnp.physics.interface",
    "Registrar": "nanopnp.pipeline.registrar",
    "Progress": "nanopnp.core.stages",
    "CancelToken": "nanopnp.core.stages",
    "CancelFlag": "nanopnp.core.stages",
    "Cancelled": "nanopnp.core.stages",
    "StageHook": "nanopnp.core.stages",
    "SolveHook": "nanopnp.core.stages",
    "ArtefactHook": "nanopnp.core.stages",
    "NanopnpError": "nanopnp.core.errors",
}

__all__ = ["PUBLIC", "__version__"]
