"""The public surface and package version."""

from __future__ import annotations

from importlib.metadata import PackageNotFoundError, version

try:
    __version__ = version("nanopnp")
except PackageNotFoundError:  # pragma: no cover - only when running from a bare source tree
    __version__ = "0.0.0.dev0"

PUBLIC: dict[str, str] = {
    "Case": "nanopnp.api.case",
    "Session": "nanopnp.api.session",
    "Project": "nanopnp.api.project",
    "RunResult": "nanopnp.pipeline.run",
    "SweepResult": "nanopnp.api.sweep",
    "Artefact": "nanopnp.io.artefact",
    "Store": "nanopnp.io.store",
    "orient_pore": "nanopnp.structure.orient",
    "PhysicsModel": "nanopnp.physics.interface",
    "TransportModel": "nanopnp.physics.interface",
    "ModelDeclaration": "nanopnp.physics.interface",
    "register_model": "nanopnp.physics.registry",
    "registered_models": "nanopnp.physics.registry",
    "Progress": "nanopnp.core.stages",
    "CancelToken": "nanopnp.core.stages",
    "CancelFlag": "nanopnp.core.stages",
    "Cancelled": "nanopnp.core.stages",
    "StageHook": "nanopnp.core.stages",
    "SolveHook": "nanopnp.core.stages",
    "ArtefactHook": "nanopnp.core.stages",
}

__all__ = ["PUBLIC", "__version__"]
