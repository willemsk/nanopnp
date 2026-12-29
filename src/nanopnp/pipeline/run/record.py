"""A case run to its directory, and a solution exported."""

from __future__ import annotations

import hashlib
import shutil
from collections.abc import Mapping
from pathlib import Path
from typing import TYPE_CHECKING

from nanopnp.core.errors import InvalidValueError, UnknownNameError
from nanopnp.core.hashing import file_hash
from nanopnp.core.stages import (
    ArtefactHook,
    CancelToken,
    Progress,
    SolveHook,
    StageHook,
    StageOption,
)
from nanopnp.io.case import CaseDocument
from nanopnp.io.manifest import CASE_FILENAME
from nanopnp.io.store import Store, StoreError
from nanopnp.pipeline.extension import FunctionStage
from nanopnp.pipeline.extension import walked as with_installed
from nanopnp.pipeline.run.reopen import held_corrections, open_run
from nanopnp.pipeline.run.result import CORRECTIONS_DIRNAME, RunResult, _solve_inputs
from nanopnp.pipeline.run.walk import _READ_BY, _given, _Walk, _walk, input_files, selected_stages
from nanopnp.post.export import export_solution
from nanopnp.post.outputs import check_selection

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.io.resolved import ResolvedCase

EXPORT_DIRNAME = "export"
"""The folder of a run's directory its export goes to by default."""


def run_document(  # noqa: PLR0913
    document: CaseDocument,
    *,
    case_text: str,
    case_path: Path | None = None,
    base: Path | None = None,
    store: Store | None = None,
    upto: str | None = None,
    only: bool = False,
    arguments: Mapping[str, Mapping[str, StageOption]] | None = None,
    workspace: Path | None = None,
    overwrite_workspace: bool = False,
    write: bool = True,
    progress: Progress | None = None,
    cancel: CancelToken | None = None,
    on_stage: StageHook | None = None,
    on_solve: SolveHook | None = None,
    on_artefact: ArtefactHook | None = None,
    stages: Mapping[str, FunctionStage] | None = None,
    resolved: ResolvedCase | None = None,
) -> RunResult:
    """Walk the pipeline for one validated case and return what it produced.

    Parameters
    ----------
    case_text
        The case file verbatim, embedded in the manifest.
    case_path
        Where the case was read from; ``None`` for a case assembled in memory.
    base
        The directory a relative path of the case is read against; the working directory when
        ``None``.
    upto
        Stop after this stage; ``None`` walks the whole pipeline.
    only
        Take every upstream payload-writing stage from the store, aborting naming it if absent.
    arguments
        Per-stage constructor arguments, by stage name; none enters an artefact key.
    workspace
        Directory for the file-writing stages; a fresh one under ``store`` when ``None``.
    overwrite_workspace
        Let the stages replace files an earlier run left in ``workspace``; refused otherwise.
    write
        Whether to write the run directory.
    progress
        Called with a monotone fraction in [0, 1] and a message.
    cancel
        Checked before every stage and threaded into each of them.
    on_stage
        Called before each stage with its name and its position in the walk.
    on_solve
        Called with each continuation rung and accepted Newton step of the solve.
    on_artefact
        Called after each stage with its artefact's schema, hash and whether the store held it.
    stages
        Stages of one's own, by name, walked after every stage of the pipeline.
    resolved
        The document already resolved against ``base``, so it is not resolved again; another
        document's is refused.

    Raises
    ------
    MissingUpstreamError
        If ``only`` is set and an upstream artefact is not in the store.
    nanopnp.post.outputs.SelectionError
        If the walk reaches the quantities and ``outputs`` names one that no single run gives.
    nanopnp.core.stages.Cancelled
        If ``cancel`` turns true; no run directory is written.
    """
    target = store if store is not None else Store()
    walk = _Walk(
        document=document,
        resolved=_given(document, resolved, base),
        base=base,
        store=target,
        arguments=dict(arguments or {}),
        workspace=Path(workspace) if workspace is not None else None,
        only=only,
        overwrite_workspace=overwrite_workspace,
        own=with_installed(stages),
    )
    if "qoi" in selected_stages(walk.resolved, upto, stages=walk.own):
        # The stage refuses the same words, after a solve that may take hours.
        check_selection(walk.resolved.outputs)
    # Taken before they are read: a file edited while the solve runs is not the one it read.
    late = {role for roles in _READ_BY.values() for role in roles}
    walk.hash_inputs(role for role in input_files(walk.resolved, None) if role not in late)
    read = walk.resolved.correction_digests
    walk.digests |= {Path(path).resolve(): digest for path, digest in read.items()}
    if case_path is not None and document.models_record is None:
        # The run folder's case.yaml is this text, and a reproduction hashes that file.
        text = case_text.encode("utf-8")
        walk.digests[case_path.resolve()] = hashlib.sha256(text).hexdigest()
    elif case_path is not None and case_path.is_file():
        walk.digests[case_path.resolve()] = file_hash(case_path)
    try:
        with target.using() as walk.held:
            return _walk(
                walk,
                upto=upto,
                case_text=case_text,
                case_path=case_path,
                write=write,
                progress=progress,
                cancel=cancel,
                on_stage=on_stage,
                on_solve=on_solve,
                on_artefact=on_artefact,
            )
    finally:
        if walk.scratch is not None:
            # Store.put copied every payload a stage wrote here into the store,
            # and every artefact the walk holds points there, so nothing reads
            # this directory once the walk is over. Left behind, it doubled every
            # mesh, field export and solution on disk, once per sweep member.
            shutil.rmtree(walk.scratch, ignore_errors=True)


def export_run(
    directory: str | Path, out: str | Path | None = None, *, store: Store | None = None
) -> tuple[Path, ...]:
    """Export a finished run's solved fields and its case file; return the files written.

    The fields are restored from the store and written as stage 12 writes them; the case file and
    the correction files it names by path are the run folder's, byte for byte.

    Parameters
    ----------
    out
        The folder written into; the run's ``export`` folder where None.
    store
        Artefact store overriding the one the run record names.

    Raises
    ------
    UnknownNameError
        The run did not reach stage 10, ``solve``.
    StoreError
        The store no longer holds the run's solve.
    InvalidValueError
        ``out`` is a file.
    """
    opened = open_run(directory, store=store)
    solve = opened.artefacts.get("solve")
    if solve is None:
        reached = ", ".join(record.name for record in opened.stages) or "none"
        where = opened.store.root if opened.store is not None else None
        if "solve" not in {record.name for record in opened.stages}:
            raise UnknownNameError(
                f"The run in {opened.directory} did not reach stage 10, 'solve', so it has no "
                f"fields to export. Its record reached {reached}."
            )
        raise StoreError(
            f"The store at {where} no longer holds the 'solve' artefact of the run in "
            f"{opened.directory}. Its record reached {reached}. Point --store at the store the "
            "run used, or run it again."
        )
    if opened.resolved is None:
        raise UnknownNameError("The fields are restored with the resolved case. This run has none.")
    target = opened.directory / EXPORT_DIRNAME if out is None else Path(out)
    if target.exists() and not target.is_dir():
        raise InvalidValueError(
            "The export's target is a file, not a folder to export a run's fields into. "
            "Give a folder.",
            file=str(target),
        )
    written = export_solution(_solve_inputs(opened.resolved, opened.artefacts), solve, target)
    source = opened.directory / CASE_FILENAME
    case = target / CASE_FILENAME
    # An export into the run's own folder holds its case file already.
    if not (case.exists() and case.samefile(source)):
        shutil.copyfile(source, case)
    copies: list[Path] = []
    kept = held_corrections(opened.directory, opened.manifest.inputs)
    for held in dict.fromkeys(kept.values()):
        copy = target / CORRECTIONS_DIRNAME / held.name
        copy.parent.mkdir(exist_ok=True)
        if not (copy.exists() and copy.samefile(held)):
            shutil.copyfile(held, copy)
        copies.append(copy)
    return (*written.paths(), case, *copies)
