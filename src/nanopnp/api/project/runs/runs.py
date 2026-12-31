"""The runs and sweeps of a project's studies, listed, compared and removed."""

from __future__ import annotations

import copy
import shutil
import time
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from contextlib import suppress
from functools import cache
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal

from nanopnp.api.case import Case
from nanopnp.api.project.folder import ProjectError, ProjectFolder, _holds, _json_object
from nanopnp.api.project.runs.read import (
    _REMOVED,
    _compare_shared,
    _finer_points,
    _manifest_files,
    _Now,
    _Recorded,
    _recorded,
    _sharers,
    _solved_study,
    _study_layer,
    _swept_by,
    _varied,
    _within,
    _written,
    remove_folder,
)
from nanopnp.api.project.runs.records import (
    DeletedStudy,
    PointStatus,
    RebuildForecast,
    Staleness,
    SweepPoint,
    _Change,
)
from nanopnp.api.reproduce import Reproduction, reproduce
from nanopnp.api.results import RunData
from nanopnp.api.solver import RunEvent, RunRequest, SolveOutcome, SolverProcess, follow_solve
from nanopnp.api.trust import TrustSummary, trust_summary
from nanopnp.core.errors import EXIT_CASE, EXIT_GATE, InvalidValueError, NanopnpError
from nanopnp.io.artefact import CaseArtefact
from nanopnp.io.case import CaseValidationError, FieldValue, validate_mapping
from nanopnp.io.case_paths import moved_inputs
from nanopnp.io.manifest import CASE_FILENAME, MANIFEST_FILENAME
from nanopnp.io.models import (
    MODEL_KINDS,
    Kind,
    ModelKind,
    _blocks,
    _compare,
    _dump,
    merge_layers,
    owner_of,
)
from nanopnp.io.project import RUNS_FOLDER, STORE_FOLDER, SWEEPS_FOLDER
from nanopnp.io.runs import RUN_RECORD_FILENAME, held_record, read_record
from nanopnp.io.store import Store
from nanopnp.pipeline.case import resolve
from nanopnp.pipeline.run import earlier_projects, read_run
from nanopnp.sweep.collect import (
    SweepCollectionError,
    read_dataset,
    read_member,
    read_members,
)
from nanopnp.sweep.estimate import StageTimes, times_of
from nanopnp.sweep.plan import PLAN_FILENAME, SweepPlanError, read_plan
from nanopnp.sweep.run import MEMBERS_DIRNAME

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.core.stages import CancelToken, Progress
    from nanopnp.io.artefact import SweepArtefact
    from nanopnp.io.runs import RunRecord, StageRecord
    from nanopnp.sweep.plan import Point
    from nanopnp.sweep.run import MemberResult


RunState = Literal["solved", "removed", "unsolved"]
"""A run's solve: in the store, recorded but cleaned from the store, or never reached."""

_POINT_STATUS: Mapping[str, PointStatus] = {
    "ok": "ok",
    "failed": "failed",
    "cancelled": "cancelled",
}

# A model's kind and name, and the values a study merges of it.
type _Layers = Mapping[tuple[ModelKind, str], Mapping[str, Any]]

# What reads the record of a run's folder, None where it holds none this version reads.
type _ReadRecord = Callable[[Path], RunRecord | None]


class ProjectRuns:
    """The runs and sweeps a project's studies recorded."""

    def __init__(self, folder: ProjectFolder) -> None:
        self._folder = folder

    def of(self, study: str, *, read: _ReadRecord = held_record) -> tuple[Path, ...]:
        """Return the run directories of one study whose record this version reads.

        A run an earlier version recorded is not listed until its study is run again. ``read``
        reads each run folder's record.
        """
        base = self._folder.root / RUNS_FOLDER / study
        if not base.is_dir():
            return ()
        # A hidden folder is a run on its way out, half deleted.
        listed = (run for run in base.iterdir() if not run.name.startswith("."))
        return tuple(sorted(run for run in listed if read(run) is not None))

    def newest_first(self, study: str, *, read: _ReadRecord = held_record) -> tuple[Path, ...]:
        """Return a study's runs by their record's time, the newest first.

        Two records of one time keep the order of their folders' names. ``read`` reads each run
        folder's record.
        """
        return tuple(sorted(self.of(study, read=read), key=_written, reverse=True))

    def sweeps(self, study: str) -> tuple[Path, ...]:
        """Return the sweep directories of one study, each holding its plan.

        A sweep is of the study that its plan records, or whose file it varies, whatever its own
        name; one that varies another case is of the study it is named after.
        """
        base = self._folder.root / SWEEPS_FOLDER
        if not base.is_dir():
            return ()
        return tuple(
            sorted(
                folder
                for folder in base.iterdir()
                if (folder / PLAN_FILENAME).is_file() and _swept_by(folder / PLAN_FILENAME) == study
            )
        )

    def kept_of(self, name: str, *, read: _ReadRecord = held_record) -> DeletedStudy:
        """Return the runs and sweeps of a study's own, whether or not the study exists.

        A run is a study's own where its record names the study's file, and a sweep where it
        varies that file, each read by the file's place, since a project may have moved. A mesh
        check is one too, since its plan records the study. A run of another case under the
        study's name, and a sweep of one, is none of them. ``read`` reads a run folder's record.
        """
        sweeps = tuple(
            sweep for sweep in self.sweeps(name) if _varied(sweep / PLAN_FILENAME) == name
        )
        runs = {run: None for run in self.of(name, read=read) if _solved_study(run) == name}
        base = self._folder.root / RUNS_FOLDER
        for sweep in sweeps:
            for named in self._named_by(sweep, read):
                # A run outside runs/ is no run of the project's, whatever names it.
                run = base / named.parent.name / named.name
                own = run.resolve() == named.resolve() and _solved_study(run) in (name, None)
                if own and read(run) is not None:
                    runs[run] = None
        return DeletedStudy(name, tuple(sorted(runs)), sweeps)

    def deleted(self, *, read: _ReadRecord = held_record) -> tuple[DeletedStudy, ...]:
        """Return each study that is gone while runs of its own are kept, with those runs."""
        found = (
            self.kept_of(name, read=read)
            for name in self._folder.file.deleted
            if not self.is_study(name)
        )
        return tuple(each for each in found if each)

    def is_study(self, name: str) -> bool:
        """Return whether the project holds a study of that name."""
        return name in self._folder.names("study") or self._folder.path("study", name).is_file()

    def refuse_deleted(self, name: str) -> None:
        """Refuse a name for a study whose runs would then show as the new study's.

        Raises
        ------
        ProjectError
            If the name is that of a deleted study whose runs are kept.
        """
        if any(each.name == name for each in self.deleted()):
            raise ProjectError(
                f"The runs of the deleted study {name} are still kept. Restore the study from "
                "the Edit menu, remove its runs in Settings, or choose another name."
            )

    def removable(self) -> tuple[Path, ...]:
        """Return the runs that :meth:`remove_deleted` removes, which no sweep that stays names."""
        gone = self.deleted()
        named = self._staying(gone)
        return tuple(run for each in gone for run in each.runs if run.resolve() not in named)

    def _staying(self, gone: Iterable[DeletedStudy]) -> frozenset[Path]:
        # Each run that a sweep of none of these studies names, by its place on the disk.
        base = self._folder.root / SWEEPS_FOLDER
        removed = {sweep for each in gone for sweep in each.sweeps}
        stay = [
            sweep
            for sweep in (base.iterdir() if base.is_dir() else ())
            if sweep not in removed and (sweep / PLAN_FILENAME).is_file()
        ]
        return frozenset(run.resolve() for sweep in stay for run in self._named_by(sweep))

    def remove_deleted(self) -> tuple[str, ...]:
        """Remove the runs and sweeps of each deleted study; return the names that are done with.

        A run that a sweep which stays names is that sweep's point, and stays. A study is not
        done with where a folder of its could not be removed. The caller holds the project and
        its store, so that no walk writes a run meanwhile.
        """
        gone, root = self.deleted(), self._folder.root
        base = root / SWEEPS_FOLDER
        for left in (*base.glob(f".*{_REMOVED}"), *root.glob(f"{RUNS_FOLDER}/*/.*{_REMOVED}")):
            shutil.rmtree(left, ignore_errors=True)  # an earlier removal that stopped partway
        named = self._staying(gone)
        for each in gone:
            for run in each.runs:
                if run.resolve() not in named:
                    remove_folder(run)
            for sweep in each.sweeps:
                remove_folder(sweep)
            # A point's run lies in a folder of its own, beside the study's.
            for folder in {run.parent for run in each.runs} | {root / RUNS_FOLDER / each.name}:
                with suppress(OSError):  # it holds another run, or was never there
                    folder.rmdir()
        kept = {
            each.name
            for each in self.deleted()
            if each.sweeps or any(run.resolve() not in named for run in each.runs)
        }
        return tuple(name for name in self._folder.file.deleted if name not in kept)

    def _named_by(self, sweep: Path, read: _ReadRecord = held_record) -> Iterator[Path]:
        # Each run folder a sweep's members name; a member that does not read names none.
        for member in sorted((sweep / MEMBERS_DIRNAME).glob("*.json")):
            directory = _json_object(member).get("directory")
            if isinstance(directory, str):
                yield self.member(sweep, directory, read=read)

    def sweep_points(
        self, sweep: str | Path, *, read: _ReadRecord = held_record
    ) -> tuple[SweepPoint, ...]:
        """Return each point of a sweep's plan with what its member's file says, in plan order.

        Parameters
        ----------
        sweep
            The sweep's folder, relative to the project where it is not absolute.
        read
            What reads a run folder's record.

        Raises
        ------
        SweepPlanError
            The sweep's plan is not one this version reads.
        """
        folder = self._folder.root / sweep
        path = folder / PLAN_FILENAME
        try:
            plan = read_plan(path)
        except SweepPlanError:
            raise
        except (AttributeError, KeyError, OSError, TypeError, ValueError) as error:
            raise SweepPlanError(
                f"The file is not a sweep's plan that this version reads: {error}.",
                file=str(path),
            ) from error
        return tuple(self._point(folder, point, read) for point in plan.points)

    def dataset(self, sweep: str | Path) -> SweepArtefact:
        """Return a sweep's collected dataset, whose ``summary`` holds its points' numbers.

        Parameters
        ----------
        sweep
            The sweep's folder, relative to the project where it is not absolute.

        Raises
        ------
        MissingFileError
            The folder holds no plan, or no dataset yet.
        SweepCollectionError
            The dataset is not one this version reads, or was collected from another plan.
        """
        return read_dataset(self._folder.root / sweep)

    def stage_times(self, study: str, *, read: _ReadRecord = held_record) -> StageTimes:
        """Return what each stage took in the study's finished runs and its sweeps' points.

        Of a ladder of meshes that estimates a mesh error, only the point on the study's own mesh
        counts.
        ``read`` reads a run folder's record.
        """
        finished = self._finished(study, read=read, finer=False).items()
        return times_of(
            (record, member) for run, member in finished if (record := read(run)) is not None
        )

    def _point(self, sweep: Path, point: Point, read: _ReadRecord) -> SweepPoint:
        status: PointStatus = "not_run"
        error: str | None = None
        member: MemberResult | None = None
        path = sweep / MEMBERS_DIRNAME / f"{point.index:06d}.json"
        if path.is_file():
            try:
                member = read_member(path)
            except SweepCollectionError as refusal:
                status, error = "unread", str(refusal)
            else:
                status, error = _POINT_STATUS.get(member.status, "unread"), member.error
        return SweepPoint(
            index=point.index,
            point_id=point.point_id,
            assignments=point.assignments,
            wave=point.wave,
            status=status,
            refused=member is not None
            and member.status == "failed"
            and member.exit_class in (EXIT_CASE, EXIT_GATE),
            error=error,
            run=None
            if member is None or member.directory is None
            else self.member(sweep, member.directory, read=read),
            quantities=None if member is None else member.quantities,
            seconds=None if member is None else member.seconds,
        )

    def member(
        self, sweep: Path, directory: str | Path, *, read: _ReadRecord = held_record
    ) -> Path:
        """Return the run folder a sweep's member names.

        A relative folder is read under the sweep. An absolute one that ends in
        ``runs/<folder>/<run>`` is read as the project's own run of that place where that holds a
        run record, since a project moved or copied by hand keeps its members' old folders; any
        other is read as written. ``read`` reads that record.
        """
        named = Path(directory)
        if not named.is_absolute():
            return sweep / named
        parts = named.parts
        if len(parts) >= 3 and parts[-3] == RUNS_FOLDER:
            own = self._folder.root / RUNS_FOLDER / parts[-2] / parts[-1]
            if read(own) is not None:
                return own
        return named

    def state(self, run: str | Path) -> RunState:
        """Return whether a run's solve is in the store, cleaned from it, or never reached.

        The project's store is read first, then the store the record names: a project moved
        or copied keeps its store and its records' old folder.

        Raises
        ------
        MissingFileError
            The run's folder holds no run record.
        RunRecordError
            The run's record is not one this version reads.
        """
        record = read_record(self._run_folder(run))
        solve = record.artefacts.get("solve")
        if solve is None:
            return "unsolved"
        named = record.store
        stores = [self._folder.store(), *([Store(Path(named))] if named else [])]
        found = any(
            store.get(solve.schema_, solve.hash, mark=False) is not None for store in stores
        )
        return "solved" if found else "removed"

    def staleness(self, run: str | Path, *, read: _ReadRecord = held_record) -> Staleness:
        """Return what makes a run out of date, empty where its models still give its case.

        The models the run recorded are read as they are now, each found by its new name where
        it was renamed. A value the run's study sets itself, or its sweep's point, is the
        study's, and no change to a model's value under it counts. A parameter set the run read
        from a file counts by its text, and any other input by its path. A model file outside the
        project is read where the run recorded it. A run that recorded no model is never out of
        date. ``read`` reads the records of the project's other runs, among which the run is
        found; its own files are always read as they are.

        Raises
        ------
        MissingFileError
            The run's folder holds no run record.
        RunRecordError, ManifestHashError
            The run's own files are not ones this version reads, or disagree.
        """
        folder = self._run_folder(run)
        study, member = self._listed_by(folder, read)
        return self._staleness(_recorded(folder), study, member, {}, _Now(self._folder))

    def each_staleness(
        self, runs: Iterable[Path], *, read: _ReadRecord = held_record
    ) -> Iterator[tuple[Path, Staleness | None]]:
        """Give each run with what :meth:`staleness` returns of it, None where its files refuse.

        Each run is compared as it is asked for, and all of them with the project as it is at the
        first, whose studies and models are read once. ``read`` reads a run folder's record.
        A study whose folders do not read leaves the runs that no other study lists with None.
        """
        (listing, whole), now = self._listing(read), _Now(self._folder)
        for run in runs:
            try:
                listed = listing.get(run.resolve())
                if listed is None and not whole:
                    # Its study, and so its sweep's values, are not known: it is not compared.
                    yield run, None
                    continue
                study, member = listed or ("", None)
                found = self._staleness(_recorded(self._run_folder(run)), study, member, {}, now)
            except (NanopnpError, OSError, ValueError):
                yield run, None
            else:
                yield run, found

    def stale(self, study: str, *, read: _ReadRecord = held_record) -> tuple[Path, ...]:
        """Return a study's finished runs that are out of date, its sweeps' points among them.

        ``read`` reads each run folder's record.

        Raises
        ------
        RunRecordError, ManifestHashError
            A run's own files are not ones this version reads, or disagree.
        """
        now = _Now(self._folder)
        return tuple(
            run
            for run, member in self._finished(study, read=read).items()
            if self._staleness(_recorded(run), study, member, {}, now).stale
        )

    def standing(self, study: str, *, read: _ReadRecord = held_record) -> Path | None:
        """Return the newest whole run of a study as its files stand now, None where none is.

        Where :meth:`stale` passes over the values the study sets itself, here every value of the
        study's case is the one the run recorded, and each input file has the text it had. A run
        whose manifest does not state the ions' unknown is an earlier version's, and none stands;
        nor does one that kept the water's volume where the case now keeps its mass, or the
        reverse.
        ``read`` reads each run folder's record.

        Raises
        ------
        NanopnpError
            The study forms no case.
        """
        case = Case.load(self._folder.path("study", study))
        body = _dump(case)
        now = _Now(self._folder)
        hashes: dict[Path, str] = {}

        def hash_at(root: Path) -> str:
            # The case's hash with the project's inputs under ``root``, where it once stood.
            if root not in hashes:
                there = copy.deepcopy(body)
                moved_inputs(there, self._folder.root, root, where=self._folder.root)
                hashes[root] = CaseArtefact(validate_mapping(there, str(root))).hash
            return hashes[root]

        @cache
        def mass_kept() -> bool:
            return resolve(case, base=case.source.base).unknowns.density_continuity

        for run in self.newest_first(study, read=read):
            record = read(run)
            if record is None or "solve" not in record.artefacts or run.name.startswith("upto-"):
                continue
            try:
                recorded = _recorded(run)
                # An earlier version solved an unset unknown of the ions as the concentrations,
                # under the case hash that the case still has, and stated no unknown.
                if not recorded.states_unknown or all(
                    hash_at(root) != recorded.case_hash
                    for root in (self._folder.root, *self._earlier(recorded))
                ):
                    continue
                # An unset key moves no case hash, whatever the default of its version.
                if recorded.density_continuity != mass_kept():
                    continue
            except (NanopnpError, OSError, ValueError):
                continue
            if all(
                now.digest(self._place(recorded, path)) == digest
                for role, (path, digest) in recorded.files.items()
                if role != "case" and not role.startswith("models.")
            ):
                return run
        return None

    def trust(self, run: str | Path) -> TrustSummary:
        """Return what a run's record says of how far to trust it, this project's sweeps searched.

        Raises
        ------
        ProjectError
            The folder is not a run's.
        RunRecordError, MissingFileError, ManifestHashError
            One of the run's files is missing, does not read, or was edited after the run.
        """
        found = RunData.open(self._run_folder(run))
        return trust_summary(found, sweeps=self._folder.root / SWEEPS_FOLDER)

    def rebuild(
        self,
        run: str | Path,
        *,
        progress: Progress | None = None,
        cancel: CancelToken | None = None,
    ) -> Reproduction:
        """Walk a run's recorded case again into the project's store; return what moved.

        Every scalar the record holds is compared at the reproduction's tolerance; a drift is
        returned, not raised.

        Raises
        ------
        ReproductionError
            The run's files disagree, or its solve was served from the store.
        InputMovedError
            An input it read has changed. A correction file is then read from the run's own copy.
        """
        return reproduce(
            self._run_folder(run), store=self._folder.store(), progress=progress, cancel=cancel
        )

    def rebuild_forecast(self, run: str | Path) -> RebuildForecast:
        """Return what :meth:`rebuild` of a run would build and reuse; no stage runs.

        Raises
        ------
        ProjectError
            The folder holds no run.
        RunRecordError
            The run's record is not one this version reads.
        """
        record, store = read_record(self._run_folder(run)), self._folder.store()
        builds: list[StageRecord] = []
        reuses: list[StageRecord] = []
        for stage in record.stages:
            held = store.get(stage.schema_, stage.hash, mark=False) is not None
            (reuses if held else builds).append(stage)
        took = [stage.took for stage in builds if stage.took is not None]
        return RebuildForecast(
            builds=tuple(stage.name for stage in builds),
            reuses=tuple(stage.name for stage in reuses),
            seconds=sum(took) if len(took) == len(builds) else None,
            key=record.manifest,
        )

    def rebuild_apart(
        self,
        run: str | Path,
        *,
        time_limit_s: float | None = None,
        started: float | None = None,
        threads: int = 1,
        cancel: CancelToken | None = None,
        on_event: Callable[[RunEvent], None] | None = None,
        clock: Callable[[], float] = time.monotonic,
        agreed: str | None = None,
    ) -> SolveOutcome:
        """Rebuild a run as :meth:`rebuild` does, in a process of its own, to its end.

        The run's folder stays as it is, however the rebuild ends: a drift, a refusal and a
        failed solve are outcomes and are not raised. The other parameters are those of
        :meth:`ProjectStudies.run <nanopnp.api.project.ProjectStudies.run>`, but that ``agreed``
        is the :attr:`RebuildForecast.key` of the run.

        Raises
        ------
        ProjectError
            The folder holds no run.
        InvalidValueError
            The time limit is not over 0, or there is no thread.
        """
        if threads < 1:
            raise InvalidValueError(f"The run has threads={threads}. A run needs 1 thread or more.")
        folder = self._run_folder(run)
        root = self._folder.root
        request = RunRequest(
            case=str(folder / CASE_FILENAME),
            store=str(root / STORE_FOLDER),
            runs=str(root / RUNS_FOLDER),
            threads=threads,
            rebuild=str(folder),
            agreed=agreed,
        )
        return follow_solve(
            SolverProcess(request),
            time_limit_s=time_limit_s,
            started=started,
            cancel=cancel,
            on_event=on_event,
            clock=clock,
        )

    def _listed_by(
        self, run: Path, read: _ReadRecord = held_record
    ) -> tuple[str, MemberResult | None]:
        # The study that lists the run, and then the point; an empty name where none does.
        run = run.resolve()
        for study in self._folder.names("study"):
            for own, member in self._listed(study, read):
                if own == run:
                    return study, member
        return "", None

    def _listing(
        self, read: _ReadRecord
    ) -> tuple[dict[Path, tuple[str, MemberResult | None]], bool]:
        # What :meth:`_listed_by` gives for every run listed, and whether every study read.
        found: dict[Path, tuple[str, MemberResult | None]] = {}
        whole = True
        for study in self._folder.names("study"):
            try:
                for own, member in self._listed(study, read):
                    found.setdefault(own, (study, member))
            except (NanopnpError, OSError, ValueError):
                whole = False
        return found, whole

    def _listed(self, study: str, read: _ReadRecord) -> Iterator[tuple[Path, MemberResult | None]]:
        # Each of a study's own runs, and then of its sweeps' points.
        for own in self.of(study, read=read):
            yield own.resolve(), None
        yield from self._points(study, read=read).items()

    def _points(
        self, study: str, *, read: _ReadRecord = held_record, finer: bool = True
    ) -> dict[Path, MemberResult]:
        # Each run folder a study's sweeps name, with the first point that names it; without
        # ``finer``, not the points of a ladder of meshes on another mesh than the study's.
        found: dict[Path, MemberResult] = {}
        for sweep in self.sweeps(study):
            try:
                members = read_members(sweep)
            except SweepCollectionError:
                continue
            passed = frozenset[int]() if finer else _finer_points(sweep / PLAN_FILENAME)
            for member in members:
                if member.directory is not None and member.index not in passed:
                    own = self.member(sweep, member.directory, read=read)
                    found.setdefault(own.resolve(), member)
        return found

    def _finished(
        self, study: str, *, read: _ReadRecord = held_record, finer: bool = True
    ) -> dict[Path, MemberResult | None]:
        # A study's own runs and its sweeps' points whose record names a solve.
        listed: dict[Path, MemberResult | None] = {
            **dict.fromkeys(self.of(study, read=read)),
            **self._points(study, read=read, finer=finer),
        }
        records = {run: read(run) for run in listed}
        return {
            run: member
            for run, member in listed.items()
            if (record := records[run]) is not None and "solve" in record.artefacts
        }

    def _reached(
        self, kind: ModelKind, names: Sequence[str], edited: _Layers | None
    ) -> tuple[str, ...]:
        # The finished runs, not out of date, that recorded one of the models; with ``edited``,
        # only those it makes so.
        found: dict[str, None] = {}
        now = _Now(self._folder)
        for study in self._folder.names("study"):
            for run, member in self._finished(study).items():
                if self._models_now(run, now).get(kind) not in names:
                    continue
                read = _recorded(run)
                if self._staleness(read, study, member, {}, now).stale:
                    continue
                if edited is None or self._staleness(read, study, member, edited, now).stale:
                    found[self._relative(run)] = None
        return tuple(found)

    def _current(
        self, read: _ReadRecord = held_record
    ) -> tuple[dict[str, dict[ModelKind, str]], set[tuple[ModelKind, str]]]:
        # Each finished run that is not out of date, with the models of the project it recorded by
        # the names they have now; and the models of the finished runs that do not read.
        current: dict[str, dict[ModelKind, str]] = {}
        unread: set[tuple[ModelKind, str]] = set()
        now = _Now(self._folder)
        for study in self._folder.names("study"):
            for run, member in self._finished(study, read=read).items():
                models = self._models_now(run, now)
                try:
                    stale = self._staleness(_recorded(run), study, member, {}, now).stale
                except (NanopnpError, ValueError, KeyError, OSError):
                    unread.update(models.items())
                    continue
                if not stale:
                    current[self._relative(run)] = models
        return current, unread

    def _models_now(self, run: Path, now: _Now) -> dict[ModelKind, str]:
        # The project's models a run recorded, by the names they have now. A run whose files
        # refuse each other still names them.
        files, base = _manifest_files(run / MANIFEST_FILENAME)
        found: dict[ModelKind, str] = {}
        for kind in MODEL_KINDS:
            recorded = files.get(f"models.{kind}")
            if recorded is None or now.outside(kind, recorded[0], base):
                continue
            name = now.named(kind, recorded[0].stem)
            if name is not None:
                found[kind] = name
        return found

    def _staleness(
        self,
        run: _Recorded,
        study: str,
        member: MemberResult | None,
        edited: _Layers,
        now: _Now,
    ) -> Staleness:
        # ``edited`` holds values not yet written, each read in place of its model's file.
        folder = self._folder
        files = run.files
        missing: list[str] = []
        changes: list[_Change] = []
        refused: list[_Change] = []
        names: dict[ModelKind, str] = {}
        layers: dict[ModelKind, Mapping[str, Any]] = {}
        moved: list[ModelKind] = []
        for kind in MODEL_KINDS:
            if f"models.{kind}" not in files:
                continue
            recorded = files[f"models.{kind}"][0]
            if now.outside(kind, recorded, run.base):
                name, location = self._relative(recorded), recorded
            else:
                held = now.named(kind, recorded.stem)
                if held is None:
                    missing.append(f"{kind}/{recorded.stem}")
                    continue
                name, location = held, folder.path(kind, held)
            if (kind, name) in edited:
                layers[kind], same = edited[kind, name], False
            else:
                found = now.model(kind, location)
                if isinstance(found, str):
                    refused.append((kind, name, self._relative(location), None, found))
                    changes.append(refused[-1])
                    continue
                layers[kind], digests = found
                same = digests == (
                    files[f"models.{kind}"][1],
                    files.get(f"models.{kind}.parent", (None, None))[1],
                )
            names[kind] = name
            if not same:
                moved.append(kind)
        # Files of the same bytes give the values they gave, whatever became of another model.
        unread = ""
        if moved:
            try:
                found_now, formed = self._changes(run, study, member, names, layers, moved, now)
            except CaseValidationError as error:
                # A project edited to open in this version keeps the runs of the earlier one.
                found_now, formed, unread = [], True, error.message
            changes += found_now
            if not formed:
                refused += found_now
        sets = self._changed_sets(run, now)
        return Staleness(tuple(changes), sets, tuple(missing), tuple(refused), unread)

    def _changes(
        self,
        run: _Recorded,
        study: str,
        member: MemberResult | None,
        names: Mapping[ModelKind, str],
        layers: Mapping[ModelKind, Mapping[str, Any]],
        moved: list[ModelKind],
        now: _Now,
    ) -> tuple[list[_Change], bool]:
        # Each value that differs, and whether the models form a case; where they do not, the
        # one change is their refusal.
        # Read here alone: a run whose models are the files it recorded needs no case.
        recorded = _dump(read_run(run.directory, project=self._folder.root).document)
        kinds: frozenset[Kind] = frozenset(layers)
        given = {*run.overrides, *now.study_paths(study)}
        if member is not None:
            for path, value in member.assignments.items():
                block = isinstance(value, Mapping) and path in _blocks()
                given |= {leaf for leaf, _ in _within(value, path)} if block else {path}
        kept = _study_layer(recorded, kinds, given)
        merged = merge_layers([*(layers[kind] for kind in MODEL_KINDS if kind in layers), kept])
        try:
            formed = _dump(validate_mapping(merged, str(run.directory)))
        except (CaseValidationError, ValueError) as error:
            paths = error.case_paths if isinstance(error, CaseValidationError) else ()
            path = paths[0] if paths else ""
            owner = owner_of(path)
            blamed = owner if owner != "study" and owner in layers else moved[0]
            said = error.message if isinstance(error, CaseValidationError) else str(error)
            return [(blamed, names[blamed], path, None, said)], False
        found: dict[str, tuple[FieldValue, FieldValue]] = {}
        _compare(recorded, formed, "", kinds, found)
        _compare_shared(recorded, formed, found)
        changes: list[_Change] = []
        for path, (before, after) in found.items():
            owner = owner_of(path)
            if owner == "study":
                # A block the models share came or went whole: the model that brought it, else
                # the one that may have dropped it.
                holding = [kind for kind in moved if _holds(layers[kind], path)]
                owner = (holding or [kind for kind in moved if kind in _sharers(path)] or moved)[0]
            changes.append((owner, names[owner], path, before, after))
        return changes, True

    def _changed_sets(self, run: _Recorded, now: _Now) -> tuple[str, ...]:
        found: dict[str, None] = {}
        for role, (path, digest) in run.files.items():
            if not role.startswith("electrolyte."):
                continue
            here = self._place(run, path)
            if now.digest(here) != digest:
                found[self._relative(here)] = None
        return tuple(found)

    def _place(self, run: _Recorded, path: Path) -> Path:
        # Where a file of the project a run recorded stands now that the project was moved.
        root = self._folder.root
        if path.is_relative_to(root):
            return path
        for before in self._earlier(run):
            if path.is_relative_to(before):
                return root / path.relative_to(before)
        return path

    def _earlier(self, run: _Recorded) -> list[Path]:
        return earlier_projects(
            self._folder.root,
            run.directory,
            written=run.written,
            store=run.store,
            base=run.base,
            files={role: path for role, (path, _) in run.files.items()},
        )

    def _relative(self, path: Path) -> str:
        root = self._folder.root
        return (path.relative_to(root) if path.is_relative_to(root) else path).as_posix()

    def _run_folder(self, run: str | Path) -> Path:
        folder = Path(run)
        folder = folder if folder.is_absolute() else self._folder.root / folder
        if not (folder / RUN_RECORD_FILENAME).is_file():
            raise ProjectError(f"{folder} holds no {RUN_RECORD_FILENAME}. It is not a run.")
        return folder
