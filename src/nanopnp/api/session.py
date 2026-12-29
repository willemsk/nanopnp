"""The Session: the one object that runs a case, for the command line, the shells and Python."""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
from typing import TYPE_CHECKING

from nanopnp.core.errors import InvalidValueError
from nanopnp.core.hashing import Canonicalisable
from nanopnp.core.stages import (
    ArtefactHook,
    CancelToken,
    Progress,
    SolveHook,
    StageHook,
    StageOption,
    descriptions,
    figure_target,
    walk_order,
)
from nanopnp.io.store import Store

if TYPE_CHECKING:  # pragma: no cover - annotations only; the run imports them when it needs them
    from nanopnp.api.case import Case
    from nanopnp.api.sweep import SweepResult
    from nanopnp.io.artefact import StageInputs
    from nanopnp.io.case import CaseDocument, FieldValue
    from nanopnp.io.resolved import ResolvedCase
    from nanopnp.pipeline.extension import FunctionStage
    from nanopnp.pipeline.run import RecordedRun, RunResult

__all__ = ["CaseCheck", "Session", "StageInfo"]


@dataclass(frozen=True)
class StageInfo:
    """What a stage takes and produces, read without importing the stage."""

    name: str
    number: int
    title: str
    inputs: tuple[str, ...]
    outputs: tuple[str, ...]
    schema: str
    figure: bool


@dataclass(frozen=True)
class CaseCheck:
    """A case resolved as a run would resolve it, and the stages a run of it walks."""

    resolved: ResolvedCase
    stages: tuple[str, ...]


class Session:
    """Runs cases into one store.

    Parameters
    ----------
    store
        The artefact store, or the directory of one; the default store when ``None``.
    write
        Whether a run writes its run directory.
    workspace
        Where the file-writing stages put their files; a fresh directory in the store when
        ``None``.
    overwrite_workspace
        Let the stages replace files an earlier run left in ``workspace``.
    """

    def __init__(
        self,
        store: Store | str | Path | None = None,
        *,
        write: bool = True,
        workspace: str | Path | None = None,
        overwrite_workspace: bool = False,
    ) -> None:
        self.store = store if isinstance(store, Store) else Store(store) if store else Store()
        self._store_given = store is not None
        self.write = write
        self.workspace = Path(workspace) if workspace is not None else None
        self.overwrite_workspace = overwrite_workspace
        self._own: dict[str, FunctionStage] = {}

    def run(
        self,
        case: Case,
        *,
        upto: str | None = None,
        only: bool = False,
        progress: Progress | None = None,
        cancel: CancelToken | None = None,
        on_stage: StageHook | None = None,
        on_solve: SolveHook | None = None,
        on_artefact: ArtefactHook | None = None,
    ) -> RunResult:
        """Walk the pipeline for ``case`` and return what it produced.

        Parameters
        ----------
        upto
            Stop after this stage; ``None`` walks the whole pipeline.
        only
            Take every upstream payload-writing stage from the store, aborting naming it if
            absent.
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

        Raises
        ------
        MissingUpstreamError
            If ``only`` is set and an upstream artefact is not in the store.
        nanopnp.core.stages.Cancelled
            If ``cancel`` turns true; no run directory is written.
        """
        source = case.source
        return self._walk(
            case,
            case_text=source.text,
            case_path=source.path,
            base=source.base,
            upto=upto,
            only=only,
            progress=progress,
            cancel=cancel,
            on_stage=on_stage,
            on_solve=on_solve,
            on_artefact=on_artefact,
        )

    def _walk(  # noqa: PLR0913
        self,
        document: CaseDocument,
        *,
        case_text: str,
        case_path: Path | None = None,
        base: Path | None = None,
        upto: str | None = None,
        only: bool = False,
        progress: Progress | None = None,
        cancel: CancelToken | None = None,
        on_stage: StageHook | None = None,
        on_solve: SolveHook | None = None,
        on_artefact: ArtefactHook | None = None,
        arguments: Mapping[str, Mapping[str, StageOption]] | None = None,
        resolved: ResolvedCase | None = None,
    ) -> RunResult:
        from nanopnp.pipeline.run import run_document

        return run_document(
            document,
            case_text=case_text,
            case_path=case_path,
            base=base,
            store=self.store,
            upto=upto,
            only=only,
            arguments=arguments,
            workspace=self.workspace,
            overwrite_workspace=self.overwrite_workspace,
            write=self.write,
            progress=progress,
            cancel=cancel,
            on_stage=on_stage,
            on_solve=on_solve,
            on_artefact=on_artefact,
            stages=self._own,
            resolved=resolved,
        )

    def open(self, directory: str | Path) -> RunResult:
        """Open a run directory written by an earlier run, with its artefacts.

        The artefacts are read from this session's store if it was given one, else from the
        store the run's record names.
        """
        from nanopnp.pipeline.run import open_run

        return open_run(directory, store=self.store if self._store_given else None)

    def inputs(self, case: Case, stage: str, *, cancel: CancelToken | None = None) -> StageInputs:
        """Return what a run hands ``stage``, building the stages it reads, writing no run.

        The artefacts are the walk's, from this session's store or built into it, so a stage
        invoked on them keys as it does in a run.

        Raises
        ------
        UnknownStageError
            If a run of ``case`` does not walk ``stage``.
        """
        from nanopnp.pipeline.run import stage_inputs

        return stage_inputs(
            case, stage, store=self.store, base=case.source.base, stages=self._own, cancel=cancel
        )

    def check(self, case: Case, *, files: bool = True) -> CaseCheck:
        """Resolve a case as a run would and list the stages a run walks, without running one.

        Parameters
        ----------
        files
            Whether to check that the files the case names exist first.
        """
        from nanopnp.pipeline.case import check_referenced_files, resolve
        from nanopnp.pipeline.run import selected_stages

        base = case.source.base
        if files:
            check_referenced_files(case, base=base)
        resolved = resolve(case, base=base)
        return CaseCheck(resolved, selected_stages(resolved, None, stages=self._own))

    @staticmethod
    def read(
        directory: str | Path,
        *,
        project: Path | None = None,
        manifest: Mapping[str, Canonicalisable] | None = None,
        record: Mapping[str, Canonicalisable] | None = None,
    ) -> RecordedRun:
        """Read a run directory's case, manifest and run record, without its store.

        Parameters
        ----------
        project
            The folder of the project that the run belongs to, whose inputs are read where it was
            moved since; the one above the run's folder where None.
        manifest, record
            The files' content already parsed and float-decoded by the caller, so it is read once.

        Raises
        ------
        RunRecordError
            The run record is not one this version reads: an earlier version's is run again.
        """
        from nanopnp.pipeline.run import read_run

        return read_run(
            directory, project=project, manifest_document=manifest, record_document=record
        )

    @property
    def stages(self) -> tuple[StageInfo, ...]:
        """Every stage, by stage number, then the installed ones and this session's own."""
        built_in = [
            (description, figure_target(description.artefact_schema) is not None)
            for description in descriptions()
        ]
        from nanopnp.pipeline.extension import walked

        own = [(stage.describe(), False) for stage in walked(self._own).values()]
        return tuple(
            StageInfo(
                name=description.name,
                number=description.number,
                title=description.title,
                inputs=description.inputs,
                outputs=description.outputs,
                schema=description.artefact_schema,
                figure=figure,
            )
            for description, figure in (*built_in, *own)
        )

    def register_stage(
        self,
        function: Callable[..., Mapping[str, Canonicalisable]],
        *,
        name: str | None = None,
        manifest_group: str | None = None,
    ) -> str:
        """Add a stage of one's own to this session's walk and return its name.

        The function is called with one artefact for each parameter, each named for the stage it
        reads, and returns a mapping that becomes the stage's artefact. It walks after every
        stage of the pipeline and is keyed by its code and the artefacts it reads, so an edited
        body is another artefact. Registering a name again on this session replaces the stage.
        With ``manifest_group``, a run's manifest files the artefact's summary in that group,
        under ``stages`` and the stage's name.

        Raises
        ------
        InvalidValueError
            If the name is a stage of the pipeline or not of the form ``[a-z][a-z0-9_-]*``, a
            parameter is variadic or names no stage registered before it, or ``manifest_group``
            names none of the groups ``geometry_and_mesh``, ``charge``, ``materials``,
            ``solver`` and ``stabilisation``.
        """
        from nanopnp.pipeline.extension import INSTALLED_STAGES, function_stage

        label = name if name is not None else function.__name__
        installed = INSTALLED_STAGES.items()
        if label in dict(installed):
            raise InvalidValueError(
                f"{label!r} is a stage that an installed package adds. Name the stage of your "
                "own differently."
            )
        earlier = list(self._own)
        if label in self._own:
            earlier = earlier[: earlier.index(label)]
        number = (
            self._own[label].number
            if label in self._own
            else 1 + max(d.number for d in descriptions()) + len(installed) + len(self._own)
        )
        stage = function_stage(
            function,
            label,
            known={*walk_order(), *(each for each, _ in installed), *earlier},
            number=number,
            manifest_group=manifest_group,
        )
        self._own[label] = stage
        return label

    @property
    def own_stages(self) -> Mapping[str, FunctionStage]:
        """The stages added to this session, by label."""
        return MappingProxyType(self._own)

    def sweep(
        self,
        case: Case,
        *,
        axis: str,
        values: Sequence[FieldValue],
        origin: int = 0,
        workers: int = 1,
        check_meshes: bool = True,
        progress: Progress | None = None,
        cancel: CancelToken | None = None,
    ) -> SweepResult:
        """Plan, run and collect a sweep of ``case`` over one field, into this session's store.

        Parameters
        ----------
        axis
            The field swept: a dotted case path, or the leaf name one field ends in.
        values
            The values the field takes, one point each.
        origin
            Index into ``values`` of the point every other point warm-starts towards.
        workers
            Processes the points of a wave are spread over; 1 runs them in this one.
        check_meshes
            Whether to run the mesh gate once per distinct mesh with a wall correction.
        progress
            Called as each point ends, with the share of the points that ended.
        cancel
            Polled between the points, and within each one where ``workers`` is 1. A cancelled
            sweep collects the points that finished and raises ``Cancelled``.
        """
        from nanopnp.api.sweep import sweep

        if workers > 1 and self._own:
            raise InvalidValueError(
                f"workers={workers} runs the members in other processes, which do not hold this "
                f"session's stages of its own ({', '.join(self._own)}). Run the sweep with "
                "workers=1."
            )
        return sweep(
            case,
            session=self,
            axis=axis,
            values=values,
            origin=origin,
            workers=workers,
            check_meshes=check_meshes,
            progress=progress,
            cancel=cancel,
        )

    def mesh_error(
        self,
        case: Case,
        *,
        meshes: int = 4,
        ratio: float = 1.5,
        workers: int = 1,
        progress: Progress | None = None,
        cancel: CancelToken | None = None,
    ) -> SweepResult:
        """Solve ``case`` on its own mesh and finer ones and estimate each quantity's mesh error.

        The dataset's ``mesh_error`` holds each quantity's order, error bar and verdict; the value
        it reports is the case mesh's.

        Parameters
        ----------
        meshes
            The meshes of the ladder, the case's own first; three or more.
        ratio
            The factor by which ``numerics.mesh.size_scale`` falls from one mesh to the next.
        workers
            Processes the points of a wave are spread over; 1 runs them in this one.
        progress, cancel
            As :meth:`sweep` takes them.
        """
        from nanopnp.api.sweep import mesh_error

        if workers > 1 and self._own:
            raise InvalidValueError(
                f"workers={workers} runs the members in other processes, which do not hold this "
                f"session's stages of its own ({', '.join(self._own)}). Run the estimate with "
                "workers=1."
            )
        return mesh_error(
            case,
            session=self,
            meshes=meshes,
            ratio=ratio,
            workers=workers,
            progress=progress,
            cancel=cancel,
        )

    def _member(self) -> Session:
        # A sweep member writes its run directory and takes no workspace of this session's, but
        # walks the stages of one's own.
        member = Session(self.store)
        member._own = dict(self._own)
        return member
