"""A project's runs and sweeps and their solves."""

from __future__ import annotations

import copy
import dataclasses
import errno
import json
import logging
import os
import re
import secrets
import shutil
import time
from collections.abc import Callable, Hashable, Iterable, Iterator, Mapping, Sequence
from contextlib import contextmanager, suppress
from dataclasses import dataclass
from functools import cache, partial
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal, cast

import yaml

from nanopnp.api.case import Case
from nanopnp.api.project.folder import (
    ProjectError,
    ProjectFolder,
    _body,
    _holds,
    _json_object,
    _json_opened,
)
from nanopnp.api.reproduce import Reproduction, reproduce
from nanopnp.core.errors import EXIT_CASE, EXIT_GATE, NanopnpError
from nanopnp.core.hashing import (
    SHORT_LENGTH,
    Canonicalisable,
    canonical,
    decode_floats,
    file_hash,
)
from nanopnp.io.artefact import CaseArtefact
from nanopnp.io.case import CaseValidationError, FieldValue, validate_mapping
from nanopnp.io.case_paths import block_paths, moved_inputs, schema_default
from nanopnp.io.manifest import CASE_FILENAME, MANIFEST_FILENAME
from nanopnp.io.models import (
    MODEL_KINDS,
    OWNERS,
    Kind,
    ModelKind,
    _blocks,
    _compare,
    _dump,
    _is_default,
    _put,
    _value_in,
    leaves,
    merge_layers,
    owner_of,
    read_model_file,
)
from nanopnp.io.project import (
    FOLDERS,
    PROJECT_FILENAME,
    RUNS_FOLDER,
    STORE_FOLDER,
    SWEEPS_FOLDER,
    item_folder,
)
from nanopnp.io.results import (
    ComparisonNode,
    DataNode,
    ResultsFormatError,
    RunNode,
    SetNode,
    read_results,
    write_results,
)
from nanopnp.io.runs import RUN_RECORD_FILENAME, held_record, read_record, write_record
from nanopnp.io.stamps import KEPT_RUNS, Stamped, stamp_of
from nanopnp.io.store import (
    STALE_STAGING_SECONDS,
    Store,
    StoreError,
    _flush,
    atomic_write_bytes,
)
from nanopnp.pipeline.run import check_run, read_run
from nanopnp.sweep.collect import (
    DATASET_FILENAME,
    SweepCollectionError,
    read_member,
    read_members,
)
from nanopnp.sweep.estimate import StageTimes, times_of
from nanopnp.sweep.plan import ID_LENGTH, PLAN_FILENAME, SweepPlanError, read_plan
from nanopnp.sweep.run import MEMBERS_DIRNAME, member_from_row

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.core.stages import CancelToken, Progress
    from nanopnp.io.runs import RunRecord
    from nanopnp.sweep.plan import Point
    from nanopnp.sweep.run import MemberResult

__all__ = [
    "AdoptedRuns",
    "DeletedStudy",
    "PointStatus",
    "ProjectRuns",
    "RunState",
    "Staleness",
    "SweepPoint",
]

RunState = Literal["solved", "removed", "unsolved"]
"""A run's solve: in the store, recorded but cleaned from the store, or never reached."""

PointStatus = Literal["ok", "failed", "cancelled", "unread", "not_run"]
"""What a sweep's point came to: its member's status, a file that does not read, or no file."""

_POINT_STATUS: Mapping[str, PointStatus] = {
    "ok": "ok",
    "failed": "failed",
    "cancelled": "cancelled",
}

logger = logging.getLogger(__name__)

type _Change = tuple[ModelKind, str, str, FieldValue, FieldValue]

# A model's kind and name, and the values a study merges of it.
type _Layers = Mapping[tuple[ModelKind, str], Mapping[str, Any]]

# What reads the record of a run's folder, None where it holds none this version reads.
type _ReadRecord = Callable[[Path], RunRecord | None]


# A model's values as a study merges them, and the digests of its file and of the one it follows.
type _Read = tuple[Mapping[str, Any], tuple[str, str | None]]


@dataclass(frozen=True)
class Staleness:
    """What makes a run out of date: how its models read now against the case it recorded.

    Parameters
    ----------
    changes
        Each value that differs, as its model's kind, its model, its case path, the recorded
        value and the value now. A model file that no longer reads, and models that no longer
        form a case together, are each one change whose value now is the refusal.
    sets
        Each parameter set the run read that was changed or removed, relative to the project.
    missing
        Each recorded model the project no longer holds, as ``<kind>/<name>``.
    refused
        Those of ``changes`` whose value now is a refusal and not a value of the case.
    """

    changes: tuple[_Change, ...] = ()
    sets: tuple[str, ...] = ()
    missing: tuple[str, ...] = ()
    refused: tuple[_Change, ...] = ()

    @property
    def stale(self) -> bool:
        """Whether the run is out of date."""
        return bool(self.changes or self.sets or self.missing)

    def summary(self) -> dict[str, Any]:
        """Return this record as plain data."""
        keys = ("kind", "model", "path", "recorded", "now")
        return {
            "stale": self.stale,
            "changes": [dict(zip(keys, change, strict=True)) for change in self.changes],
            "sets": list(self.sets),
            "missing": list(self.missing),
        }


@dataclass(frozen=True)
class DeletedStudy:
    """A study's name, with the runs and the sweeps of its own that the project keeps.

    Parameters
    ----------
    runs
        Its run folders, its sweeps' points among them.
    sweeps
        Its sweeps' folders.
    """

    name: str
    runs: tuple[Path, ...] = ()
    sweeps: tuple[Path, ...] = ()

    def __bool__(self) -> bool:
        return bool(self.runs or self.sweeps)


@dataclass(frozen=True)
class SweepPoint:
    """One point of a sweep's plan and what its member's file says it did.

    Parameters
    ----------
    refused
        Whether a failed point was refused, by its case or by a check, rather than broke off.
    error
        The member's diagnostic, or why its file does not read; None where neither is there.
    run
        The member's run folder, which may no longer be there.
    """

    index: int
    point_id: str
    assignments: Mapping[str, FieldValue]
    wave: int
    status: PointStatus
    refused: bool = False
    error: str | None = None
    run: Path | None = None
    quantities: Mapping[str, Canonicalisable] | None = None
    seconds: float | None = None


# A sweep's point runs as ``<study>-<point>``, both ids of fixed length, which tells its folder
# in the store from a continuum model's charge built alone, ``<model>-upto-charge-<key>``.
_STRAY = re.compile(
    rf"(?P<name>.+-[0-9a-f]{{{ID_LENGTH}}})(?:-upto-(?P<upto>[a-z_-]+))?"
    rf"-(?P<key>[0-9a-f]{{{SHORT_LENGTH}}})"
)

_MOVED = ".moved"
# The suffix of a run's old folder while it is deleted, on a store that lies on another disk.

_REMOVED = ".removed"
# The suffix of a deleted study's run or sweep while it is deleted.

_PARTIAL = ".partial"
# The suffix of a run's hidden copy beside its place, from a store that lies on another disk.


@dataclass(frozen=True)
class AdoptedRuns:
    """What :meth:`ProjectRuns.adopt` did with the runs an earlier parallel sweep left.

    Parameters
    ----------
    moved
        Each run's folder where it is now.
    without_results
        Those of ``moved`` whose solve an earlier clean-up took from the store;
        :meth:`ProjectRuns.rebuild` computes it again.
    skipped
        Each run left where it was, since the project already holds a run of its place.
    """

    moved: tuple[Path, ...]
    without_results: tuple[Path, ...]
    skipped: tuple[Path, ...]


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
        # A hidden folder is a run on its way here, whole only once it has its name.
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

        A sweep is of the study whose file it varies, whatever its own name; one that varies
        another case is of the study it is named after.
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
        varies that file, each read by the file's place, since a project may have moved. A run of
        another case under the study's name, and a sweep of one, is none of them. ``read`` reads
        a run folder's record.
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
                    _removed(run)
            for sweep in each.sweeps:
                _removed(sweep)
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

    def stage_times(self, study: str, *, read: _ReadRecord = held_record) -> StageTimes:
        """Return what each stage took in the study's finished runs and its sweeps' points.

        ``read`` reads a run folder's record.
        """
        finished = self._finished(study, read=read).items()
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

    def strays(self) -> tuple[Path, ...]:
        """Return the runs an earlier parallel sweep left in the store, which :meth:`adopt` moves.

        They lie in ``store/runs/``, where the project neither lists nor exports them.
        """
        return tuple(run for run, place in _strays(self._folder) if not place.exists())

    def adopt(self) -> AdoptedRuns:
        """Move the runs an earlier parallel sweep left in the store into ``runs/``.

        Each sweep and each entry of the results that names such a run names its new folder.
        No run held is written over. A move that is interrupted loses nothing: calling this
        again finishes it. Where the store lies on another disk, each run is copied before the
        project is held, so another program saves to it meanwhile.

        Raises
        ------
        ProjectError
            If a run is active in another program, the store takes no lock, or the results file
            or a sweep's record is not one this release reads; nothing is moved.
        """
        folder = self._folder
        with _copied_ahead(folder) as copies, folder.locked():
            try:
                with folder.store().cleaning():
                    return self._adopt(copies)
            except StoreError as error:
                raise ProjectError(
                    "The runs are not moved, because another program is using the project's "
                    "store or the store takes no lock. Wait for its run to end, then try again.",
                    file=str(folder.root),
                    rule=("FR-32",),
                ) from error
            except ResultsFormatError as error:
                raise ProjectError(error.message, file=error.file, rule=error.rule) from None

    def _adopt(self, copies: Mapping[Path, _RunCopy]) -> AdoptedRuns:
        store = self._folder.store().root
        found = _strays(self._folder)
        skipped = [run for run, place in found if place.exists()]
        moves = {run: place for run, place in found if not place.exists()}
        for left in (store / RUNS_FOLDER).glob(f".*{_MOVED}"):
            shutil.rmtree(left, ignore_errors=True)
        _clear_copies(self._folder.root / RUNS_FOLDER)
        # Every file that names a run names its new folder before the run moves in one step, so
        # that a stop in between leaves the run in the store, where the next call finds it.
        # Each file is read before the first is written, so one that does not read stops it here.
        renamed = self._renames(moves)
        try:
            for write in renamed:
                write()
            for run, place in moves.items():
                copied = copies.get(run)
                if copied is not None and copied.stamps != _stamps(run):
                    copied = None  # the run was changed after its copy, which is made again
                _redirect(run, place, store)
                if copied is None:
                    _move(run, place)
                else:
                    _redirect(run, place, store, into=copied.folder)
                    _take_place(run, copied.folder, place)
        except BaseException:
            # A run is moved once its place exists, whatever is left of its folder in the store.
            stay = {place: run for run, place in moves.items() if not place.exists()}
            for write in self._renames(stay):
                write()
            for place, run in stay.items():
                if read_record(run).directory == str(place):
                    _redirect(run, run, store)
            raise
        moved = tuple(moves.values())
        return AdoptedRuns(
            moved=moved,
            without_results=tuple(run for run in moved if self.state(run) == "removed"),
            skipped=tuple(skipped),
        )

    def _renames(self, moves: dict[Path, Path]) -> list[Callable[[], object]]:
        # Every file that names a run of ``moves`` is read here; each call returned writes one,
        # naming the run's new folder.
        root = self._folder.root
        exact = {str(run): str(place) for run, place in moves.items()}
        # A project moved or copied since its sweep keeps the old folder's name in its members,
        # so a run is known by its place under the project.
        placed = {run.relative_to(root).parts: str(place) for run, place in moves.items()}

        def named(directory: str) -> str:
            place = placed.get(Path(directory).parts[-3:])
            return exact.get(directory, directory) if place is None else place

        writes: list[Callable[[], object]] = []
        for base in (root / SWEEPS_FOLDER, root / STORE_FOLDER / SWEEPS_FOLDER):
            for sweep in sorted(base.iterdir()) if base.is_dir() else ():
                if sweep.is_dir():
                    writes += _member_renames(sweep, named)
        relative = {
            run.relative_to(root).as_posix(): place.relative_to(root).as_posix()
            for run, place in moves.items()
        }
        results = read_results(root)
        if results is None:
            return writes
        data = [_renamed(node, relative) for node in results.data]
        if data != results.data:
            writes.append(partial(write_results, root, results.model_copy(update={"data": data})))
        return writes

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
        study's case is the one the run recorded, and each input file has the text it had. ``read``
        reads each run folder's record.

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

        for run in self.newest_first(study, read=read):
            record = read(run)
            if record is None or "solve" not in record.artefacts or run.name.startswith("upto-"):
                continue
            try:
                recorded = _recorded(run)
            except (NanopnpError, OSError, ValueError):
                continue
            if all(
                hash_at(root) != recorded.case_hash
                for root in (self._folder.root, *self._earlier(recorded, now))
            ):
                continue
            if all(
                now.digest(self._place(recorded, path, now)) == digest
                for role, (path, digest) in recorded.files.items()
                if role != "case" and not role.startswith("models.")
            ):
                return run
        return None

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

    def _points(self, study: str, *, read: _ReadRecord = held_record) -> dict[Path, MemberResult]:
        # Each run folder a study's sweeps name, with the first point that names it.
        found: dict[Path, MemberResult] = {}
        for sweep in self.sweeps(study):
            try:
                members = read_members(sweep)
            except SweepCollectionError:
                continue
            for member in members:
                if member.directory is not None:
                    own = self.member(sweep, member.directory, read=read)
                    found.setdefault(own.resolve(), member)
        return found

    def _finished(
        self, study: str, *, read: _ReadRecord = held_record
    ) -> dict[Path, MemberResult | None]:
        # A study's own runs and its sweeps' points whose record names a solve.
        listed: dict[Path, MemberResult | None] = {
            **dict.fromkeys(self.of(study, read=read)),
            **self._points(study, read=read),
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
        files = _manifest_files(run / MANIFEST_FILENAME)
        found: dict[ModelKind, str] = {}
        for kind in MODEL_KINDS:
            recorded = files.get(f"models.{kind}")
            if recorded is None or now.outside(kind, recorded[0]):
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
            if now.outside(kind, recorded):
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
        if moved:
            found_now, formed = self._changes(run, study, member, names, layers, moved, now)
            changes += found_now
            if not formed:
                refused += found_now
        return Staleness(
            tuple(changes), self._changed_sets(run, now), tuple(missing), tuple(refused)
        )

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
        recorded = _dump(read_run(run.directory).document)
        # The run's reader finds the project above the run's folder, and so not from behind a link.
        for before in self._earlier(run, now):
            moved_inputs(recorded, before, self._folder.root)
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
            here = self._place(run, path, now)
            if now.digest(here) != digest:
                found[self._relative(here)] = None
        return tuple(found)

    def _place(self, run: _Recorded, path: Path, now: _Now) -> Path:
        # Where a file of the project a run recorded stands now that the project was moved.
        root = self._folder.root
        if path.is_relative_to(root):
            return path
        for before in self._earlier(run, now):
            if path.is_relative_to(before):
                return root / path.relative_to(before)
        return path

    def _earlier(self, run: _Recorded, now: _Now) -> list[Path]:
        # The folders the project may have stood in when it wrote the run. An export writes the
        # record's folder anew and keeps the manifest's paths, and a record written behind a
        # linked runs folder names the link's target, so the store's and the models' paths are
        # read too. A folder that a link leads to may stand in no project, so one that is there
        # without a project file is left out.
        root = self._folder.root
        linked = (root / RUNS_FOLDER).resolve()
        earlier: list[Path] = []
        here, old = run.directory.resolve(), run.written
        behind: list[Path] = []
        if here.is_relative_to(root):
            inside = here.relative_to(root).parts
            if old.parts[-len(inside) :] == inside:
                earlier.append(Path(*old.parts[: -len(inside)]))
        elif here.is_relative_to(linked):
            inside = (RUNS_FOLDER, *here.relative_to(linked).parts)
            if old.parts[-len(inside) :] == inside:
                behind.append(Path(*old.parts[: -len(inside)]))
        store = run.store
        if store.name == STORE_FOLDER:
            behind.append(store.parent)
        earlier += [
            each for each in behind if not each.is_dir() or (each / PROJECT_FILENAME).is_file()
        ]
        for kind in MODEL_KINDS:
            model = run.files.get(f"models.{kind}")
            if model is None or not _in_models(kind, model[0]) or now.outside(kind, model[0]):
                continue
            earlier.append(model[0].parents[2])
        return earlier

    def _relative(self, path: Path) -> str:
        root = self._folder.root
        return (path.relative_to(root) if path.is_relative_to(root) else path).as_posix()

    def _run_folder(self, run: str | Path) -> Path:
        folder = Path(run)
        folder = folder if folder.is_absolute() else self._folder.root / folder
        if not (folder / RUN_RECORD_FILENAME).is_file():
            raise ProjectError(f"{folder} holds no {RUN_RECORD_FILENAME}. It is not a run.")
        return folder


def _strays(folder: ProjectFolder) -> list[tuple[Path, Path]]:
    # Each run a parallel sweep left in the store, and its place in the project.
    base = folder.root / STORE_FOLDER / RUNS_FOLDER
    found: list[tuple[Path, Path]] = []
    for run in sorted(base.iterdir()) if base.is_dir() else ():
        match = _STRAY.fullmatch(run.name)
        if match is None or held_record(run) is None:
            continue
        name, upto, key = match["name"], match["upto"], match["key"]
        if upto == "charge" and name in folder.names("continuum"):
            continue
        leaf = key if upto is None else f"upto-{upto}-{key}"
        found.append((run, folder.root / RUNS_FOLDER / name / leaf))
    return found


def _redirect(run: Path, place: Path, store: Path, *, into: Path | None = None) -> None:
    # The record names the folder it is about to stand in, and the store it lay in, which a
    # project moved since has under another name. A study's newest run is found by its record's
    # time, which stays. It is written in the run, or in ``into``, the run's copy.
    record = read_record(run)
    folders = [(Path(record.directory), place)]
    if record.store is not None:
        folders.append((Path(record.store), store))

    def moved(file: str) -> str:
        for old, new in folders:
            if Path(file).is_relative_to(old):
                return str(new / Path(file).relative_to(old))
        return file

    update = {
        "directory": str(place),
        "store": str(store),
        "files": tuple(moved(file) for file in record.files),
    }
    written = (run / RUN_RECORD_FILENAME).stat()
    path = write_record(run if into is None else into, record.model_copy(update=update))
    os.utime(path, ns=(written.st_atime_ns, written.st_mtime_ns))


@dataclass(frozen=True)
class _RunCopy:
    # A run's copy beside its place, and the run's files as they were when it was made.
    folder: Path
    stamps: dict[str, tuple[int, int]]


def _stamps(run: Path) -> dict[str, tuple[int, int]]:
    # Each file's size and time, by its path in the run.
    found: dict[str, tuple[int, int]] = {}
    for path in run.rglob("*"):
        if path.is_file():
            held = path.stat()
            found[path.relative_to(run).as_posix()] = (held.st_size, held.st_mtime_ns)
    return found


def _other_disk(run: Path, place: Path) -> bool:
    beside = next(each for each in place.parents if each.exists())
    return run.stat().st_dev != beside.stat().st_dev


@contextmanager
def _copied_ahead(folder: ProjectFolder) -> Iterator[Mapping[Path, _RunCopy]]:
    # Each run whose place is on another disk, copied beside it. A copy takes as long as the run
    # is large, so it is made while neither the project nor its store is held. One that fails is
    # made again by the move, which then says why. At the end each copy left is removed.
    copies: dict[Path, _RunCopy] = {}
    try:
        for run, place in _strays(folder):
            with suppress(OSError):
                if not place.exists() and _other_disk(run, place):
                    stamps = _stamps(run)
                    copies[run] = _RunCopy(_copied(run, place), stamps)
        yield copies
    finally:
        for copy in copies.values():
            shutil.rmtree(copy.folder, ignore_errors=True)


def _copied(run: Path, place: Path) -> Path:
    place.parent.mkdir(parents=True, exist_ok=True)
    copied = place.with_name(f".{place.name}.{os.getpid()}.{secrets.token_hex(4)}{_PARTIAL}")
    try:
        shutil.copytree(run, copied)
        # On the disk before the run's own folder is deleted.
        for path in copied.rglob("*"):
            if path.is_file():
                with suppress(PermissionError):  # Windows opens no read-only file to flush it
                    _flush(path)
    except BaseException:
        shutil.rmtree(copied, ignore_errors=True)
        raise
    return copied


def _clear_copies(runs: Path) -> None:
    # The copies a killed adoption left, by their age: another program may be making one now. The
    # change time is read, since a copied folder has the modification time of its run's.
    for left in runs.glob(f"*/.*{_PARTIAL}"):
        with suppress(OSError):
            if time.time() - left.stat().st_ctime > STALE_STAGING_SECONDS:
                shutil.rmtree(left, ignore_errors=True)


def _move(run: Path, place: Path) -> None:
    place.parent.mkdir(parents=True, exist_ok=True)
    try:
        run.rename(place)
    except OSError as error:
        if error.errno != errno.EXDEV:
            raise
        # The store is linked to another disk: the copy is whole before it takes the place.
        copied = _copied(run, place)
        try:
            _take_place(run, copied, place)
        except BaseException:
            shutil.rmtree(copied, ignore_errors=True)
            raise


def _take_place(run: Path, copied: Path, place: Path) -> None:
    copied.rename(place)
    # The run has moved. Its old folder is renamed first, so that one half deleted is taken
    # for no run; what cannot be deleted now, the next adoption deletes.
    with suppress(OSError):
        old = run.rename(run.with_name(f".{run.name}{_MOVED}"))
        shutil.rmtree(old, ignore_errors=True)


def _renamed(node: DataNode, named: dict[str, str]) -> DataNode:
    if isinstance(node, RunNode) and node.run in named:
        return node.model_copy(update={"run": named[node.run]})
    if isinstance(node, ComparisonNode):
        first, second = (named.get(run, run) for run in node.runs)
        return node.model_copy(update={"runs": (first, second)})
    if isinstance(node, SetNode):
        return node.model_copy(update={"runs": [named.get(run, run) for run in node.runs]})
    return node


def rename_members(sweep: Path, named: Callable[[str], str]) -> None:
    """Write a sweep's member records and its dataset with each run folder as ``named`` gives it.

    Raises
    ------
    ProjectError
        If one of the files does not read; none is then written.
    """
    for write in _member_renames(sweep, named):
        write()


def _member_renames(sweep: Path, named: Callable[[str], str]) -> list[Callable[[], object]]:
    # Each file of the sweep is read here; each call returned writes one that changes.
    found: list[Callable[[], object]] = []
    for path in sorted((sweep / MEMBERS_DIRNAME).glob("*.json")):
        with _reading(path):
            raw = decode_floats(json.loads(path.read_bytes()))
            if not isinstance(raw, dict):
                continue
            member = member_from_row(raw)
        if member.directory is not None and named(member.directory) != member.directory:
            moved = dataclasses.replace(member, directory=named(member.directory))
            found.append(partial(moved.write, path.parent))
    dataset = sweep / DATASET_FILENAME
    if not dataset.is_file():
        return found
    before = dataset.read_bytes()
    with _reading(dataset):
        document = decode_floats(json.loads(before))
    rows = document.get("rows") if isinstance(document, dict) else None
    for row in rows if isinstance(rows, list) else ():
        if isinstance(row, dict) and isinstance(directory := row.get("directory"), str):
            row["directory"] = named(directory)
    after = canonical(cast("Canonicalisable", document)) + b"\n"
    if after != before:
        found.append(partial(atomic_write_bytes, dataset, after))
    return found


@contextmanager
def _reading(path: Path) -> Iterator[None]:
    try:
        yield
    except (KeyError, TypeError, ValueError) as error:
        raise ProjectError(
            f"{path.name} is not a record that this version reads, so the runs it names keep "
            "their folders. Restore the file, or delete the sweep's folder.",
            file=str(path),
            rule=("FR-32",),
        ) from error


def _written(directory: Path) -> float:
    # A record removed since it was listed sorts last.
    try:
        return (directory / RUN_RECORD_FILENAME).stat().st_mtime
    except OSError:
        return 0.0


# The study of each sweep's plan: a plan of many points is long, and every study asks for it.
_SWEPT: Stamped[object] = Stamped()


def _swept_by(plan: Path) -> object:
    # A plan that does not open now names no study, and is opened again at the next ask.
    try:
        return _SWEPT(plan, lambda path: _swept_study(_json_opened(path)))
    except OSError:
        return None


_VARIED: Stamped[str | None] = Stamped()


def _varied(plan: Path) -> str | None:
    # The study whose file a sweep varies, None where it varies another case.
    try:
        return _VARIED(plan, _varied_study)
    except OSError:
        return None


def _varied_study(plan: Path) -> str | None:
    base = _json_opened(plan).get("base")
    return _study_at(base.get("path")) if isinstance(base, dict) else None


def _solved_study(run: Path) -> str | None:
    # The study whose file a run's record names as its case, None where it names another file.
    case = _manifest_files(run / MANIFEST_FILENAME).get("case")
    return None if case is None else _study_at(str(case[0]))


def _study_at(path: object) -> str | None:
    named = Path(str(path or ""))
    return named.stem if named.parent.name == FOLDERS["study"] else None


def _removed(folder: Path) -> None:
    # Hidden first, in one step, so that a stop partway leaves no run half read. A folder kept
    # elsewhere by a link loses the link alone.
    try:
        if folder.is_symlink():
            folder.unlink()
        else:
            hidden = folder.with_name(f".{folder.name}{_REMOVED}")
            folder.rename(hidden)
            shutil.rmtree(hidden, ignore_errors=True)
    except OSError as error:
        logger.warning("%s was not removed: %s", folder, error)


def _swept_study(plan: Mapping[str, Any]) -> object:
    base = plan.get("base")
    path = Path(str(base.get("path", ""))) if isinstance(base, dict) else Path()
    return path.stem if path.parent.name == FOLDERS["study"] else plan.get("name")


def _files(inputs: Mapping[str, Any]) -> dict[str, tuple[Path, str]]:
    # Each file a manifest's inputs record, by role, with its digest.
    files = inputs.get("files")
    return {
        role: (Path(str(entry["path"])), str(entry["sha256"]))
        for role, entry in (files.items() if isinstance(files, Mapping) else ())
    }


def _in_models(kind: ModelKind, path: Path) -> bool:
    # Whether a file stands where a project keeps its models of the kind.
    place = Path(item_folder(kind)).parts
    return path.parent.parts[-len(place) :] == place


def _study_layer(
    recorded: Mapping[str, Any],
    kinds: frozenset[Kind],
    given: Iterable[str],
) -> dict[str, Any]:
    # What a run's study gave the case: the recorded value of each path no model of ``kinds`` owns,
    # and of each path ``given``, that the study overrode, writes or sweeps.
    layer: dict[str, Any] = {}
    shared = _shared_blocks()
    for path, value in leaves(recorded):
        owner = owner_of(path)
        if owner in kinds or (value is None and path in _blocks()):
            continue
        within = any(path.startswith(f"{block}.") for block in shared)
        if owner == "study" and within and _is_default(path, value):
            # The default of a block that a model may bring or drop whole; written here, it would
            # hold the block after its model dropped it.
            continue
        _put(layer, path, value)
    # A block goes before the values in it.
    for path in sorted(given):
        for leaf, value in _recorded_at(recorded, path):
            if value != {} or not _holds(layer, leaf):
                _put(layer, leaf, value)
    return layer


def _recorded_at(recorded: Mapping[str, Any], path: str) -> list[tuple[str, FieldValue]]:
    # The recorded values that a path the study sets stands for: one leaf, or of a block each
    # value away from its default. None within a block the case lacked, which the study has
    # written since the run.
    cursor: Any = recorded
    parts = path.split(".")
    for depth, part in enumerate(parts, start=1):
        here = ".".join(parts[:depth])
        if part not in cursor:
            return []
        cursor = cursor[part]
        if here not in _blocks():
            return [(here, cursor)]
        if cursor is None:
            return [(here, None)] if here == path else []
    inner = [(leaf, value) for leaf, value in _within(cursor, path) if not _is_default(leaf, value)]
    return [(path, {}), *inner]


def _within(block: FieldValue, path: str) -> list[tuple[str, FieldValue]]:
    whole: dict[str, Any] = {}
    _put(whole, path, block)
    return list(leaves(whole))


def _compare_shared(
    recorded: Mapping[str, Any],
    now: Mapping[str, Any],
    found: dict[str, tuple[FieldValue, FieldValue]],
) -> None:
    # An optional block the models share that came or went whole changes the case even where each
    # value in it is its default, which the comparison leaf by leaf passes over.
    for block in _shared_blocks():
        before, after = _value_in(recorded, block), _value_in(now, block)
        if (before is None) == (after is None):
            continue
        inside = [path for path in found if path.startswith(f"{block}.")]
        kept = [path for path in inside if not _is_default(path, found[path][0])]
        if after is None:
            for path in inside:
                if path not in kept:
                    del found[path]
        else:
            kept = inside
        if not kept:
            found[block] = (before, after)


@cache
def _shared_blocks() -> tuple[str, ...]:
    # The optional blocks of the case that no model owns whole and models hold values of.
    return tuple(
        path
        for path in block_paths()
        if owner_of(path) == "study" and schema_default(path) == (True, None) and _sharers(path)
    )


@cache
def _sharers(block: str) -> frozenset[ModelKind]:
    return frozenset(
        kind for path, kind in OWNERS.items() if path.startswith(f"{block}.") and kind != "study"
    )


# What a run's own files say of it, as far as the project is compared with them. The case is left
# out: only a run whose models moved needs it, and it is most of the time and the memory.
@dataclass(frozen=True)
class _Recorded:
    directory: Path
    written: Path
    store: Path
    files: Mapping[str, tuple[Path, str]]
    overrides: tuple[str, ...]
    case_hash: str


def _run_stamp(run: Path) -> Hashable:
    return tuple(
        stamp_of(run / name) for name in (RUN_RECORD_FILENAME, MANIFEST_FILENAME, CASE_FILENAME)
    )


def _read_recorded(run: Path) -> _Recorded:
    manifest, record = check_run(run)
    overrides = manifest.inputs.get("overrides")
    return _Recorded(
        directory=run,
        written=Path(record.directory),
        store=Path(record.store or ""),
        files=_files(manifest.inputs),
        overrides=tuple(overrides) if isinstance(overrides, Mapping) else (),
        case_hash=manifest.case_hash,
    )


_RECORDED: Stamped[_Recorded] = Stamped(_run_stamp, most=KEPT_RUNS)


def _recorded(run: Path) -> _Recorded:
    # Checked once while the run's three files stand; one that refuses is read again each time.
    return _RECORDED(run, _read_recorded)


def _read_files(manifest: Path) -> dict[str, tuple[Path, str]]:
    inputs = _json_opened(manifest).get("inputs")
    return _files(inputs if isinstance(inputs, dict) else {})


_MANIFEST_FILES: Stamped[dict[str, tuple[Path, str]]] = Stamped(most=KEPT_RUNS)


def _manifest_files(manifest: Path) -> dict[str, tuple[Path, str]]:
    # One that does not open now names no file, and is opened again at the next ask.
    try:
        return _MANIFEST_FILES(manifest, _read_files)
    except OSError:
        return {}


# A file's digest, kept while its stamp stands: a trajectory takes seconds to hash.
_DIGESTS: Stamped[str] = Stamped()


# The project as the runs of one call are compared with it: each model, study and parameter set
# is read once for them all, however many recorded it.
class _Now:
    def __init__(self, folder: ProjectFolder) -> None:
        self._folder = folder
        self._places = {kind: (folder.root / item_folder(kind)).resolve() for kind in MODEL_KINDS}
        self._names: dict[tuple[ModelKind, str], str | None] = {}
        self._outside: dict[tuple[ModelKind, Path], bool] = {}
        self._models: dict[tuple[ModelKind, Path], _Read | str] = {}
        self._digests: dict[Path, str | None] = {}
        self._paths: dict[str, frozenset[str]] = {}

    def named(self, kind: ModelKind, name: str) -> str | None:
        # The model that a name a run recorded stands for now.
        if (kind, name) not in self._names:
            self._names[kind, name] = self._folder.now_named(kind, name)
        return self._names[kind, name]

    def outside(self, kind: ModelKind, path: Path) -> bool:
        # Whether a model file a run recorded is one beside the project, such as a shared one its
        # study names by its path, and no model of the project or of where the project stood.
        if (kind, path) not in self._outside:
            self._outside[kind, path] = path.parent != self._places[kind] and (
                not _in_models(kind, path)
                or (path.is_file() and not (path.parents[2] / PROJECT_FILENAME).is_file())
            )
        return self._outside[kind, path]

    def model(self, kind: ModelKind, location: Path) -> _Read | str:
        # What a study merges of a model's file, with the digests of the file and of the model it
        # follows; or its refusal.
        if (kind, location) not in self._models:
            try:
                found = read_model_file(kind, location.resolve())
            except (CaseValidationError, OSError, ValueError) as error:
                self._models[kind, location] = str(error)
            else:
                parent = None if found.parent is None else file_hash(found.parent)
                self._models[kind, location] = (found.body, (found.sha256, parent))
        return self._models[kind, location]

    def digest(self, path: Path) -> str | None:
        # A file's digest, None where none stands.
        if path not in self._digests:
            self._digests[path] = _DIGESTS(path, file_hash) if path.is_file() else None
        return self._digests[path]

    def study_paths(self, study: str) -> frozenset[str]:
        # The case paths a study's file sets itself.
        if study not in self._paths:
            try:
                body = _body(self._folder.path("study", study)) if study else {}
            except (ProjectError, OSError, ValueError, yaml.YAMLError):
                body = {}
            self._paths[study] = frozenset(path for path, _ in leaves(body))
        return self._paths[study]
