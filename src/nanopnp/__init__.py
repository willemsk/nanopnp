"""nanopnp: continuum simulation of biological nanopores with the ePNP-NS framework."""

from __future__ import annotations

import importlib
from typing import TYPE_CHECKING

from nanopnp.core.public import PUBLIC, __version__

if TYPE_CHECKING:  # pragma: no cover - annotations only; resolved lazily below
    # ``X as X`` marks a re-export; the type checker cannot read ``__all__`` through ``PUBLIC``.
    from nanopnp.api.case import Case as Case
    from nanopnp.api.case import case_schema as case_schema
    from nanopnp.api.project import Project as Project
    from nanopnp.api.project.inputs import ProjectInputs as ProjectInputs
    from nanopnp.api.project.library import LibraryModel as LibraryModel
    from nanopnp.api.project.library import ProjectLibrary as ProjectLibrary
    from nanopnp.api.project.library import Update as Update
    from nanopnp.api.project.models import BuiltOn as BuiltOn
    from nanopnp.api.project.models import Impact as Impact
    from nanopnp.api.project.models import ModelUsers as ModelUsers
    from nanopnp.api.project.models import ProjectModels as ProjectModels
    from nanopnp.api.project.models import SentBack as SentBack
    from nanopnp.api.project.results import ProjectResults as ProjectResults
    from nanopnp.api.project.runs import ProjectRuns as ProjectRuns
    from nanopnp.api.project.runs import Staleness as Staleness
    from nanopnp.api.project.storage import ProjectStorage as ProjectStorage
    from nanopnp.api.project.studies import ProjectStudies as ProjectStudies
    from nanopnp.api.project.window import ProjectWindow as ProjectWindow
    from nanopnp.api.results import RunComparison as RunComparison
    from nanopnp.api.results import RunData as RunData
    from nanopnp.api.results import compare_runs as compare_runs
    from nanopnp.api.session import Session as Session
    from nanopnp.api.solver import RunRequest as RunRequest
    from nanopnp.api.solver import SolveOutcome as SolveOutcome
    from nanopnp.api.solver import SolverProcess as SolverProcess
    from nanopnp.api.solver import follow_solve as follow_solve
    from nanopnp.api.sweep import Sweep as Sweep
    from nanopnp.api.sweep import SweepResult as SweepResult
    from nanopnp.api.trust import TrustSummary as TrustSummary
    from nanopnp.api.trust import trust_summary as trust_summary
    from nanopnp.core.errors import NanopnpError as NanopnpError
    from nanopnp.core.stages import ArtefactHook as ArtefactHook
    from nanopnp.core.stages import CancelFlag as CancelFlag
    from nanopnp.core.stages import Cancelled as Cancelled
    from nanopnp.core.stages import CancelToken as CancelToken
    from nanopnp.core.stages import Progress as Progress
    from nanopnp.core.stages import SolveHook as SolveHook
    from nanopnp.core.stages import StageHook as StageHook
    from nanopnp.io.artefact import Artefact as Artefact
    from nanopnp.io.models import Origin as Origin
    from nanopnp.io.store import Store as Store
    from nanopnp.physics.interface import ModelDeclaration as ModelDeclaration
    from nanopnp.physics.interface import PhysicsModel as PhysicsModel
    from nanopnp.physics.interface import TransportModel as TransportModel
    from nanopnp.pipeline.registrar import Registrar as Registrar
    from nanopnp.pipeline.run import RunResult as RunResult
    from nanopnp.structure.orient import orient_pore as orient_pore
    from nanopnp.sweep.estimate import Estimate as Estimate

__all__ = ["__version__", *PUBLIC]  # noqa: PLE0604 - PUBLIC's keys are the names


def __getattr__(name: str) -> object:
    module = PUBLIC.get(name)
    if module is None:
        raise AttributeError(f"module 'nanopnp' has no attribute {name!r}")
    value = getattr(importlib.import_module(module), name)
    globals()[name] = value
    return value


def __dir__() -> list[str]:
    return sorted({*globals(), *PUBLIC})
