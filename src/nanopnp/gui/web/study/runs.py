"""A study's runs and its sweeps, as the queue and the project's folder hold them."""

from __future__ import annotations

from collections.abc import Hashable, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import datetime
from pathlib import Path
from typing import TYPE_CHECKING, Any, cast

from nanopnp.core.errors import listed as listed_words
from nanopnp.core.paths import without_root
from nanopnp.core.quantities import unit_of
from nanopnp.gui.web.runs import mesh_label, recorded_convergence, sweep_label
from nanopnp.gui.web.study.model import RECORD_KINDS, RUNS_LISTED, StudyModel, record_of
from nanopnp.io.project import RUNS_FOLDER
from nanopnp.io.runs import RUN_RECORD_FILENAME
from nanopnp.io.stamps import Stamped, stamp_of
from nanopnp.sweep.plan import PLAN_FILENAME, SweepPlanError, read_plan
from nanopnp.sweep.run import MEMBERS_DIRNAME

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.api.project import Project
    from nanopnp.api.project.runs import SweepPoint
    from nanopnp.gui.convergence import ConvergenceModel
    from nanopnp.gui.web.queue import Entry, Queue


def study_entries(model: StudyModel, queue: Queue, *, every: bool = False) -> list[Entry]:
    """Return the queue's runs of the study: the last :data:`RUNS_LISTED`, or with ``every`` all.

    They are copies, as :meth:`~nanopnp.gui.web.queue.Queue.snapshot` gives them.
    """
    found = [
        entry for entry in queue.snapshot() if entry.run is not None and entry.study == model.name
    ]
    return found if every else found[-RUNS_LISTED:]


@dataclass(frozen=True)
class Listed:
    """One run of a study, listed once: a queue's entry, a run record, or a sweep's point.

    An entry is listed while it has not ended, and after it ends where its run wrote no record the
    study holds: refused, broken off or stopped first. ``place`` counts the study's runs from its
    oldest, 1, and is 0 for a sweep's point, which is not counted; ``entry`` is a copy, as the
    queue's entry stood when the rows were listed; ``at`` is when the record was written or the
    entry queued, in seconds since the epoch; ``number`` is the queue's entry the run came from,
    None for a record no entry of the queue wrote; ``earlier`` numbers the entries before it that
    wrote the same record.

    A point is listed by its sweep's folder and its index in the plan, whether the queue holds an
    entry for it or not: ``word`` is its state, ``member`` what its sweep's folder says of it,
    ``entry`` the last of the queue's that did not leave it to an earlier solve, and ``record``
    the run its member names, None while an entry of it has not ended.
    """

    entry: Entry | None = None
    record: Path | None = None
    place: int = 0
    at: float | None = None
    number: int | None = None
    earlier: tuple[int, ...] = ()
    sweep: str = ""
    index: int = 0
    label: str = ""
    word: str = ""
    member: SweepPoint | None = None

    @property
    def key(self) -> str:
        """The key: ``entry:<number>``, ``record:<folder>`` or ``point:<sweep>:<index>``."""
        if self.point:
            return f"point:{self.sweep}:{self.index}"
        if self.entry is not None:
            return f"entry:{self.entry.number}"
        return f"record:{'' if self.record is None else self.record.name}"

    @property
    def numbers(self) -> tuple[str, ...]:
        """The numbers of the queue's entries that lead to the row, as a key writes them."""
        return tuple(str(each) for each in (*self.earlier, self.number) if each is not None)

    @property
    def identifier(self) -> str:
        """The record's folder as its first 12 characters; empty where no record is listed."""
        return "" if self.record is None else self.record.name[:12]

    @property
    def point(self) -> bool:
        """Whether the run is a sweep's point."""
        return self.sweep != ""

    @property
    def name(self) -> str:
        """The run's name: its place and when it ran, ``Run 2, 12 Dec 14:03``; a point's label."""
        if self.point:
            return self.label
        if self.at is None:
            return f"Run {self.place}"
        return f"Run {self.place}, {_when(self.at)}"


def _when(at: float) -> str:
    when = datetime.fromtimestamp(at).astimezone()  # the zone of the computer that serves the page
    return f"{when.day} {when:%b %H:%M}"


POINT_WORDS = (
    "solved",
    "blocked",
    "failed",
    "stopped",
    "running",
    "waiting",
    "not run",
    "no record",
)
"""The words of a point's state, in the order a sweep's row counts them."""


@dataclass(frozen=True)
class ListedSweep:
    """One sweep of a study, its folder's, with each of its points.

    ``at`` is when its newest entry was queued, else its newest point written, else its plan;
    ``axes`` holds each axis's name and the case paths it varies; ``refusal`` says why its plan
    does not read, and it then has no points.
    """

    folder: str
    at: float
    axes: tuple[tuple[str, tuple[str, ...]], ...] = ()
    points: tuple[Listed, ...] = ()
    refusal: str | None = None

    @property
    def key(self) -> str:
        """The sweep's key, ``sweep:<folder>``."""
        return f"sweep:{self.folder}"

    @property
    def counts(self) -> str:
        """The count of its points by state, ``3 solved, 1 failed``."""
        if self.refusal is not None:
            return "unreadable"
        words = [point.word for point in self.points]
        return ", ".join(f"{words.count(each)} {each}" for each in POINT_WORDS if each in words)

    def named(self, labels: Mapping[str, str]) -> str:
        """Return the sweep's name, ``Sweep over bias, 22 Dec 13:40``, its paths by ``labels``."""
        axes = [
            labels.get(paths[0], name) if len(paths) == 1 else name for name, paths in self.axes
        ]
        over = f" over {listed_words(axes)}" if axes else ""
        return f"Sweep{over}, {_when(self.at)}"


def listed_runs(model: StudyModel, queue: Queue) -> list[Listed]:
    """Return each run of the study once, the newest first.

    A run is a record, or an entry of the queue that is the study's own run: one not ended, or
    ended with no record the study holds. An ended entry whose run wrote a record is listed as that
    record; of several that wrote one record, the last is. A run's place counts from the oldest, by
    when it was queued, a record no entry of the queue wrote by when it was written; a sweep's
    point (:func:`listed_sweeps`) and a rebuild are not counted. The queue's line names a run by
    the same place (:func:`queue_places`).
    """
    # Before the records: a run done by then has written its own.
    entries = queue.snapshot()
    folders = model.project.runs.of(model.name, read=record_of)
    written = {folder.name: (folder / RUN_RECORD_FILENAME).stat().st_mtime for folder in folders}
    by_name = {folder.name: folder for folder in folders}
    # The runs of an unchanged study share one record: the last that wrote it stands for them all.
    wrote: dict[str, list[int]] = {}
    for entry in entries:
        if entry.counted and entry.study == model.name and _record_name(entry) in by_name:
            wrote.setdefault(_record_name(entry), []).append(entry.number)
    # Each run with the time it is ordered by and the entry's number, which breaks a tie.
    ordered: list[tuple[float, int, Listed]] = []
    for entry in entries:
        if not entry.counted or entry.study != model.name:
            continue
        name = _record_name(entry)
        *earlier, last = wrote.get(name, [entry.number])
        if last != entry.number:
            continue
        folder = by_name.pop(name, None)
        found = (
            Listed(entry=entry, at=entry.queued, number=entry.number)
            if folder is None
            else Listed(record=folder, at=written[folder.name], number=last, earlier=tuple(earlier))
        )
        ordered.append((entry.queued, entry.number, found))
    for name, folder in by_name.items():
        ordered.append((written[name], 0, Listed(record=folder, at=written[name])))
    ordered.sort(key=lambda each: each[:2])
    placed = [replace(found, place=place) for place, (_, _, found) in enumerate(ordered, start=1)]
    return placed[::-1]


def _record_name(entry: Entry) -> str:
    # The name of the run folder an ended entry wrote, or "" where it wrote none.
    directory = None if entry.run is None else entry.run.directory
    return Path(directory).name if entry.ended and directory else ""


def listed_sweeps(model: StudyModel, queue: Queue) -> list[ListedSweep]:
    """Return each sweep of the study on disk, the newest first, with the state of each point.

    A point's state is the word of its last entry in the queue while that has not ended. After
    that, a point whose file in the sweep's folder says it was solved is *solved*, however the
    entry ended, since an earlier solve wrote the file and its results stand; any other takes the
    word of an entry that did not end well, else what its file says.
    """
    queued: dict[tuple[str, int], list[Entry]] = {}
    # Before the sweeps' folders: a point done by then has written its file.
    for entry in queue.snapshot():
        if entry.index is not None and entry.study == model.name:
            queued.setdefault((entry.sweep, entry.index), []).append(entry)
    found = [_listed_sweep(model, path, queued) for path in model.project.runs.sweeps(model.name)]
    return sorted(found, key=lambda sweep: (sweep.at, sweep.folder), reverse=True)


# What a sweep's folder holds: its axes, its points and when the newest was written, else its plan,
# and whether it is a mesh check, whose plan alone names its study.
@dataclass(frozen=True)
class _Swept:
    written: float
    axes: tuple[tuple[str, tuple[str, ...]], ...] = ()
    points: tuple[SweepPoint, ...] = ()
    refusal: str | None = None
    checks: bool = False


def _sweep_stamp(folder: Path) -> Hashable:
    plan = stamp_of(folder / PLAN_FILENAME)
    members = folder / MEMBERS_DIRNAME
    files = sorted(members.iterdir()) if members.is_dir() else ()
    return None if plan is None else (plan, tuple((each.name, stamp_of(each)) for each in files))


def _read_sweep(project: Project, folder: Path) -> _Swept:
    members = folder / MEMBERS_DIRNAME
    files = list(members.glob("*.json")) if members.is_dir() else []
    stamps = [stamp_of(each) for each in files or (folder / PLAN_FILENAME,)]
    written = max((stamp[0] for stamp in stamps if stamp is not None), default=0) / 1e9
    try:
        points = project.runs.sweep_points(folder, read=record_of)
        plan = read_plan(folder / PLAN_FILENAME)
        drawn = cast("list[dict[str, Any]]", plan.document["axes"])
    except SweepPlanError as error:
        return _Swept(written, refusal=without_root(str(error), project.root))
    axes = tuple((str(axis["name"]), tuple(map(str, axis["paths"]))) for axis in drawn)
    return _Swept(written, axes, points, checks=plan.study is not None)


_SWEEPS: Stamped[_Swept] = Stamped(_sweep_stamp)


def _listed_sweep(
    model: StudyModel, folder: Path, queued: Mapping[tuple[str, int], Sequence[Entry]]
) -> ListedSweep:
    held = _SWEEPS(folder, lambda path: _read_sweep(model.project, path))
    mine = {index: entries for (sweep, index), entries in queued.items() if sweep == folder.name}
    at = max((entry.queued for entries in mine.values() for entry in entries), default=held.written)
    if held.refusal is not None:
        return ListedSweep(folder.name, at, refusal=held.refusal)
    label = mesh_label if held.checks else sweep_label
    points = tuple(
        _listed_point(
            folder.name,
            label(model.name, member.index, len(held.points)),
            member,
            mine.get(member.index, ()),
        )
        for member in held.points
    )
    return ListedSweep(folder.name, at, held.axes, points)


# Each status of a member's file as a point's state; a failed one a check refused is *blocked*.
_MEMBER_WORDS = {
    "ok": "solved",
    "failed": "failed",
    "cancelled": "stopped",
    "not_run": "not run",
    "unread": "no record",
}


def _listed_point(sweep: str, label: str, member: SweepPoint, entries: Sequence[Entry]) -> Listed:
    last = entries[-1] if entries else None
    found = Listed(
        entry=last,
        number=None if last is None else last.number,
        earlier=tuple(entry.number for entry in entries[:-1]),
        sweep=sweep,
        index=member.index,
        label=label,
        word="blocked" if member.refused else _MEMBER_WORDS[member.status],
        member=member,
    )
    if last is not None and not last.ended:
        return replace(found, word=last.word)
    run = member.run
    if run is not None and (run / RUN_RECORD_FILENAME).is_file():
        found = replace(found, record=run)
    if last is None or last.status == "done":
        return found
    # An earlier solve's results stand, and the entry that left them says nothing of them.
    return replace(found, entry=None) if member.status == "ok" else replace(found, word=last.word)


def queue_places(project: Project, queue: Queue) -> dict[int, int]:
    """Return the place in its study of each run of the queue that *Runs* lists, by entry number."""
    places: dict[int, int] = {}
    for study in dict.fromkeys(entry.study for entry in queue.entries if entry.counted):
        places.update(_study_places(project, study, queue))
    return places


def _study_places(project: Project, study: str, queue: Queue) -> dict[int, int]:
    rows = listed_runs(StudyModel(project, study, queue), queue)
    return {
        number: row.place
        for row in rows
        if row.number is not None
        for number in (*row.earlier, row.number)
    }


class QueuePlaces:
    """:func:`queue_places` kept per study, counted again only where the study's runs moved.

    A study's runs move where a record folder comes or goes, a ``run.json`` is written, or one of
    its counted entries is queued or changes state.
    """

    def __init__(self) -> None:
        self._kept: dict[tuple[Path, str], tuple[Hashable, dict[int, int]]] = {}

    def __call__(self, project: Project, queue: Queue) -> dict[int, int]:
        """Return the place in its study of each run of the queue that *Runs* lists."""
        kept: dict[tuple[Path, str], tuple[Hashable, dict[int, int]]] = {}
        places: dict[int, int] = {}
        for study in dict.fromkeys(entry.study for entry in queue.entries if entry.counted):
            key = (project.root, study)
            seen = _runs_seen(project, study, queue)
            found = self._kept.get(key)
            if found is None or found[0] != seen:
                found = (seen, _study_places(project, study, queue))
            kept[key] = found
            places.update(found[1])
        self._kept = kept
        return places


# Each record folder of a study's runs by its name, with its run.json's time: a scan and a stat
# each, no record read.
def _written(project: Project, study: str) -> tuple[tuple[str, int | None], ...]:
    base = project.root / RUNS_FOLDER / study
    written: list[tuple[str, int | None]] = []
    for folder in sorted(base.iterdir()) if base.is_dir() else ():
        try:
            written.append((folder.name, (folder / RUN_RECORD_FILENAME).stat().st_mtime_ns))
        except OSError:
            written.append((folder.name, None))
    return tuple(written)


# What a study's places are counted from: its records, and each counted entry's number and state.
def _runs_seen(project: Project, study: str, queue: Queue) -> Hashable:
    entries = tuple(
        (entry.number, entry.status)
        for entry in queue.entries
        if entry.counted and entry.study == study
    )
    return _written(project, study), entries


def replayed(model: StudyModel, directory: Path) -> ConvergenceModel | None:
    """Return a recorded run's convergence, read from the project's store first."""
    record = record_of(directory)
    if record is None:
        return None
    return recorded_convergence(directory, model.project.session().store, record=record)


def record_quantities(directory: Path) -> list[tuple[str, float, str]]:
    """Return a record's scalar quantities, each its name, value and unit, as Runs lists them."""
    record = record_of(directory)
    return scalar_quantities(None if record is None else record.quantities)


def scalar_quantities(quantities: Mapping[str, object] | None) -> list[tuple[str, float, str]]:
    """Return the scalars of a run's quantities, each its name, value and unit."""
    found: list[tuple[str, float, str]] = []
    for name, value in quantities.items() if quantities is not None else ():
        unit = unit_of(name)
        if (
            unit is None
            or unit.kind not in RECORD_KINDS
            or not isinstance(value, int | float)
            or isinstance(value, bool)
        ):
            continue
        found.append((name, float(value), unit.pint))
    return found
