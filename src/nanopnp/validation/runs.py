"""Reopening a finished run for the Tier-3 comparison, without re-solving it."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

from nanopnp.core.errors import EXIT_CASE, NanopnpError
from nanopnp.core.hashing import Canonicalisable

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.core.scaling import Scales
    from nanopnp.io.artefact import Artefact
    from nanopnp.io.case import CaseDocument
    from nanopnp.io.resolved import ResolvedCase
    from nanopnp.io.runs import ArtefactRef, RunRecord
    from nanopnp.io.store import Store
    from nanopnp.physics.interface import ModelSolution
    from nanopnp.solve.continuation import Rung

__all__ = ["ReopenedRun", "RunError", "reopen"]

SOLVE_STAGE = "solve"


class RunError(NanopnpError):
    """A run directory cannot be reopened for comparison."""

    exit_code = EXIT_CASE


@dataclass(frozen=True)
class ReopenedRun:
    """One finished run, ready to be sampled on a probe grid.

    Parameters
    ----------
    rung
        The ladder's top rung the solution was solved as, to solve the case again from it.
    mesh
        The run's stage-6 artefact; None where the case supplies its mesh file.
    """

    directory: Path
    case: CaseDocument
    resolved: ResolvedCase
    solution: ModelSolution
    scales: Scales
    quantities: Mapping[str, Canonicalisable]
    upstream: Mapping[str, Artefact]
    rung: Rung
    mesh: Artefact | None


def reopen(directory: str | Path, *, store: Store | None = None) -> ReopenedRun:
    """Return a finished run's solution and recorded quantities.

    Parameters
    ----------
    directory
        A run directory holding ``run.json``, ``manifest.json`` and ``case.yaml``, read as
        :func:`nanopnp.pipeline.run.read_run` reads it.
    store
        Artefact store overriding the one the run record names.

    Raises
    ------
    RunError
        The run stopped before the solve, or the store lacks its artefact.
    MissingFileError
        Not a run directory.
    RunRecordError
        The run record is not one this version reads.
    ManifestHashError
        The manifest, the run record or the case file was edited after the run wrote it.
    StateMismatchError
        A correction file of the case changed since the run, or the store lost its record.
    """
    from nanopnp.io.store import Store
    from nanopnp.physics.coefficients import mesh_unit_scales
    from nanopnp.pipeline.case import resolve
    from nanopnp.pipeline.run import read_run, recorded_base
    from nanopnp.solve.state import check_corrections, restore_rung, warm_start_payload

    source = Path(directory)
    recorded = read_run(source)
    record = recorded.record
    entry = _solve_entry(source, record)

    holding = store if store is not None else Store(record.store or None)
    artefact = holding.get(entry.schema_, entry.hash)
    if artefact is None:
        raise RunError(
            f"The store at {holding.root} holds no {entry.schema_} artefact "
            f"{entry.hash[:12]}, which is the converged state {source} names. The run "
            "was made against another store, or the store has been pruned. Point --store at the "
            "one the run used, or re-run the member."
        )

    document = recorded.document
    # Against the directory of the case file the run read, as ``open_run`` reads it: a relative
    # path of the case would otherwise be read against whatever directory the reader stands in.
    resolved = resolve(document, base=recorded_base(recorded.manifest.inputs))
    materials = record.artefacts.get("materials")
    check_corrections(
        resolved, None if materials is None else holding.get(materials.schema_, materials.hash)
    )
    mesh = record.artefacts.get("mesh")
    # A generated mesh is read from the run's own stage-6 payload, never
    # regenerated; a supplied one is re-read from inputs.mesh.
    generated = holding.get(mesh.schema_, mesh.hash) if mesh is not None else None
    stored = resolved.mesh is not None and resolved.mesh.path is None
    if mesh is not None and generated is None and (resolved.generates_mesh or stored):
        raise RunError(
            f"The store at {holding.root} holds no {mesh.schema_} artefact "
            f"{mesh.hash[:12]}, which is the mesh {source} was solved on. The "
            "run was made against another store, or the store has been pruned. Point --store at "
            "the one the run used, or re-run the member."
        )
    # A deposited charge and a derived chi are read from the run's own stage-7
    # artefact, never made again; a supplied field is re-read
    # from inputs:.
    charge = record.artefacts.get("charge")
    stage7 = holding.get(charge.schema_, charge.hash) if charge is not None else None
    needed = (
        "deposited charge"
        if resolved.deposits_charge
        else "derived solid fraction"
        if resolved.derives_eps_r
        else None
    )
    if charge is not None and stage7 is None and needed is not None:
        raise RunError(
            f"The store at {holding.root} holds no {charge.schema_} artefact "
            f"{charge.hash[:12]}, which is the {needed} {source} was solved with. "
            "The run was made against another store, or the store has been pruned. Point --store "
            "at the one the run used, or re-run the member."
        )
    upstream = _upstream(source, record.artefacts, holding, resolved)
    solution, rung = restore_rung(
        warm_start_payload(artefact),
        resolved=resolved,
        mesh_artefact=generated,
        charge_artefact=stage7,
    )
    return ReopenedRun(
        directory=source,
        case=document,
        resolved=resolved,
        solution=solution,
        scales=mesh_unit_scales(resolved.electrolyte, resolved.concentration_M),
        quantities=dict(record.quantities),
        upstream=upstream,
        rung=rung,
        mesh=generated,
    )


def _upstream(
    source: Path, artefacts: Mapping[str, ArtefactRef], holding: Store, resolved: ResolvedCase
) -> dict[str, Artefact]:
    # What `case_identity` reads of a run: it keys the region a case builds and the charge or chi
    # stage 7 makes by the run's own inputs, and a supplied mesh by neither.
    makes = resolved.generates_mesh or resolved.deposits_charge or resolved.derives_eps_r
    names = [
        name
        for name, read in (
            ("structure", resolved.structure is not None and makes),
            ("protonation", resolved.deposits_charge),
            ("region", resolved.profile is not None and resolved.generates_mesh),
        )
        if read
    ]
    found: dict[str, Artefact] = {}
    for name in names:
        entry = artefacts.get(name)
        if entry is None:
            raise RunError(
                f"{source} records no {name!r} artefact, and the case's identity is read from "
                "one. Re-run the member."
            )
        artefact = holding.get(entry.schema_, entry.hash)
        if artefact is None:
            raise RunError(
                f"The store at {holding.root} holds no {entry.schema_} artefact "
                f"{entry.hash[:12]}, which is the {name} {source} was solved from. The "
                "run was made against another store, or the store has been pruned. Point --store "
                "at the one the run used, or re-run the member."
            )
        found[name] = artefact
    return found


def _solve_entry(directory: Path, record: RunRecord) -> ArtefactRef:
    entry = record.artefacts.get(SOLVE_STAGE)
    if entry is None:
        produced = ", ".join(sorted(record.artefacts)) or "nothing"
        raise RunError(
            f"{directory} records no {SOLVE_STAGE!r} artefact. It produced {produced}. The run "
            "stopped before the solve, so there is no converged state to compare."
        )
    return entry
