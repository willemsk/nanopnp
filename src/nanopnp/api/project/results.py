"""A project's results: the results file, the runs each entry reads, and what is wrong with it."""

from __future__ import annotations

import logging
import re
import threading
from collections.abc import Callable, Iterator, Mapping, Sequence
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, ClassVar

import yaml
from pydantic import ValidationError

from nanopnp.api.project import exports, scripts
from nanopnp.api.project.folder import ProjectError, ProjectFolder, _body
from nanopnp.api.project.inputs import staging
from nanopnp.api.project.runs import ProjectRuns
from nanopnp.api.results import RunData
from nanopnp.core.errors import MissingFileError, NanopnpError, UnknownNameError
from nanopnp.io.project import (
    FOLDERS,
    INPUTS_FOLDER,
    ComparisonFile,
    item_reference,
    valid_name,
)
from nanopnp.io.results import (
    RESULTS_FILENAME,
    Column,
    ComparisonNode,
    Cut,
    DataNode,
    DatasetNode,
    ErrorColumn,
    GlobalGroup,
    LineGroup,
    MapGroup,
    MapLayers,
    MapView,
    PlotGroup,
    ResultsFile,
    ResultsFormatError,
    RunNode,
    SetNode,
    SweepNode,
    read_results,
    write_results,
)
from nanopnp.io.runs import RUN_RECORD_FILENAME, held_record
from nanopnp.io.variables import Variable
from nanopnp.physics.registry import declaration
from nanopnp.plot.data import sweep_curves, sweep_lines
from nanopnp.post.datasets import Dataset, Residuals, read_dataset, residuals
from nanopnp.post.definitions import DefinitionError, Definitions, check_written, reads
from nanopnp.post.fields import field_values
from nanopnp.post.outputs import OUTPUTS, provided
from nanopnp.solve.state import LostRecordError
from nanopnp.sweep.collect import SweepCollectionError, read_members
from nanopnp.sweep.plan import PLAN_FILENAME

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np
    from matplotlib.figure import Figure

    from nanopnp.io.store import Store
    from nanopnp.plot.data import MeshElements
    from nanopnp.post.fields import SolutionFields
    from nanopnp.post.sections import SectionCurrents

__all__ = ["SHOWN", "DatasetResiduals", "ProjectResults", "ResultsProblem"]

_LOG = logging.getLogger(__name__)

FileStamp = tuple[int, int]
# A file's time in ns and its size in bytes.

_VIEWS: dict[str, tuple[MapView, bool]] = {
    "difference": ("difference", False),
    "maps": ("side_by_side", False),
    "mirrored": ("mirrored", False),
    "mesh": ("mirrored", True),
}
"""A comparison's view as a map group's view, and whether the mesh is drawn over it."""

SHOWN = "shown"
"""The id of the run entry Analysis shows: a project's defaults follow the project's newest run."""

_BIAS = "boundary_conditions.bias_V"

_RECORDED = ("current_A", "conductance_S", "transport_number", "currents_A", "bias_V")
"""The record keys the defaults show, in their order, where a run records them."""

_KEPT_SCALES = 64

_SWEPT = {"bias_V": _BIAS}
"""The sweep's axis a measured file's ``x`` key stands for, where one does."""


@dataclass(frozen=True)
class ResultsProblem:
    """One thing wrong with the results: an entry's id or a definition's name, and what."""

    where: str
    message: str


@dataclass(frozen=True)
class DatasetResiduals:
    """A measured file's residuals against one line of a sweep a global group draws.

    Parameters
    ----------
    dataset, sweep
        The ids of the dataset entry and the sweep entry.
    line
        The line's values of the sweep's other axes, as the plot labels it; empty for the one.
    """

    dataset: str
    sweep: str
    line: str
    residuals: Residuals


class ProjectResults:
    """A project's results file: what the tree of results shows, kept beside the project file."""

    # Shared by every project of the process: a scale is read once per set of solves.
    _scales: ClassVar[dict[tuple[tuple[str, ...], str], tuple[float, float]]] = {}
    _lock: ClassVar[threading.Lock] = threading.Lock()
    # Held while a fields file is written: two threads restoring solves in NGSolve at once crash
    # the process, as two views read on one press do in the workbench's server.
    _writing: ClassVar[threading.Lock] = threading.Lock()

    def __init__(self, folder: ProjectFolder, runs: ProjectRuns) -> None:
        """Keep the results of the project in ``folder``, its runs found by ``runs``."""
        self._folder = folder
        self._runs = runs
        self._last: ResultsFile | None = None
        """The file as the caller last read or wrote it, a copy; None where it did neither."""
        self._steps: dict[FileStamp | None, FileStamp] = {}
        """Each write of the file this object made: its stamp after, by its stamp before."""

    @property
    def root(self) -> Path:
        """The project's folder."""
        return self._folder.root

    def read(self) -> ResultsFile:
        """Return the results file; an empty one where the project holds none.

        Each comparison file of the project is read into the results first, as a comparison
        entry and a map group, and removed; one its reader refuses stays where it is, and all
        stay while the project's folder cannot be written.

        Raises
        ------
        ProjectError
            If the file is not a results file of this release; it names the file.
        """
        found = self._read()
        # A copy, since the caller may change what it was given in place and write that.
        self._last = found.model_copy(deep=True)
        return found

    def _read(self) -> ResultsFile:
        # What a method reads for its own use: a write is checked against the caller's own read.
        try:
            try:
                self._move_comparisons()
            except OSError as error:
                _LOG.warning(
                    "The comparisons stay in their files: %s cannot be written (%s).",
                    error.filename,
                    error.strerror,
                )
            try:
                self._reserve_shown()
            except OSError as error:
                _LOG.warning(
                    "The entry %s keeps its id: %s cannot be written (%s).",
                    SHOWN,
                    error.filename,
                    error.strerror,
                )
            found = read_results(self._folder.root)
        except ResultsFormatError as error:
            raise ProjectError(error.message, file=error.file, rule=error.rule) from None
        return ResultsFile() if found is None else found

    def _move_comparisons(self) -> None:
        folder = self._folder.root / FOLDERS["comparison"]
        if folder.is_dir() and any(folder.glob("*.yaml")):
            with self._folder.changing():
                self._move_waiting(folder)

    def _move_waiting(self, folder: Path) -> None:
        files = sorted(folder.glob("*.yaml")) if folder.is_dir() else []
        results = read_results(self._folder.root) or ResultsFile()
        data: list[DataNode] = list(results.data)
        groups: list[PlotGroup] = list(results.plot_groups)
        moved: list[Path] = []
        for path in files:
            try:
                comparison = ComparisonFile.model_validate(_body(path))
            except (ProjectError, ValidationError, ValueError, OSError, yaml.YAMLError):
                continue
            if not valid_name(path.stem):
                continue
            try:
                taken = _taken(data, groups, path.stem, comparison)
                if taken is not None:
                    # A comparison the results file refuses stays an item, not a refused file.
                    _extended(results, [*data, taken[0]], [*groups, taken[1]])
            except ValidationError:
                continue
            if taken is not None:
                data.append(taken[0])
                groups.append(taken[1])
                if path.stem == SHOWN:
                    _LOG.warning(
                        "The comparison %s is read in as %s: %s is the run Analysis shows.",
                        path.stem,
                        taken[0].id,
                        SHOWN,
                    )
            moved.append(path)
        if not moved:
            return
        if len(data) != len(results.data):
            # Written before any file goes, and the index before the files: a stop between any two
            # steps leaves files the next opening indexes and the next read finds held, equal.
            self._save(results.model_copy(update={"data": data, "plot_groups": groups}))
        self._forget({path.stem for path in moved})
        for path in moved:
            path.unlink()
        if not any(folder.iterdir()):
            folder.rmdir()

    def _reserve_shown(self) -> None:
        # An entry shown that is no run, as a comparison read in before shown was reserved, takes
        # the id a comparison file of that name is read in as, its group and their readers with it.
        if _shown_taken(read_results(self._folder.root)) is None:
            return
        with self.changing():
            results = read_results(self._folder.root)
            held = _shown_taken(results)
            if results is None or held is None:
                return
            free = _free_id(results.data, results.plot_groups, _stem(SHOWN))
            data = [
                node.model_copy(update={"id": free}) if node is held else node
                for node in results.data
            ]
            groups = [_renamed(group, SHOWN, free) for group in results.plot_groups]
            self._save(_extended(results, data, groups))
            _LOG.warning(
                "The %s %s is read in as %s: %s is the run Analysis shows.",
                held.kind,
                SHOWN,
                free,
                SHOWN,
            )

    def _forget(self, names: set[str]) -> None:
        references = {item_reference("comparison", name) for name in names}
        with self._folder.changing() as file:
            indexed = file.names("comparison")
            indexed[:] = [name for name in indexed if name not in names]
            file.open[:] = [reference for reference in file.open if reference not in references]
            if file.current in references:
                file.current = None

    @contextmanager
    def changing(self) -> Iterator[None]:
        """Hold the project between a :meth:`read` and a :meth:`write` of the results.

        No other program changes the results meanwhile, so what it saved before stays. Keep the
        block short: every other program that changes the project waits for its end.

        Raises
        ------
        ProjectError
            If another program has held the project for too long.
        """
        with self._folder.locked():
            yield

    def write(self, results: ResultsFile) -> Path:
        """Write the results file once it reads back as ``results``; return its path.

        A comparison file still waiting is not read in by a write, so ``results`` cannot drop it:
        the next :meth:`read` takes it in.

        Raises
        ------
        ProjectError
            If the file held is not one this release reads: it is never written over. Also if the
            file changed since :meth:`read` or :meth:`write` was last called on this object,
            whether another program or another method changed it, so that no change is lost:
            :meth:`changing` keeps both.
        """
        with self.changing():
            now = self._held()
            if self._last is not None and now != self._last:
                raise ProjectError(
                    f"{RESULTS_FILENAME} was changed since it was read here, by another program "
                    "or by another change of this one. Read the results again, make the change "
                    "on them and write them, all inside project.results.changing().",
                    file=str(self._folder.root / RESULTS_FILENAME),
                    rule=("FR-32",),
                )
            target = self._write(results)
            self._last = results.model_copy(deep=True)
            return target

    def _held(self) -> ResultsFile:
        try:
            return read_results(self._folder.root) or ResultsFile()
        except ResultsFormatError as error:
            raise ProjectError(error.message, file=error.file, rule=error.rule) from None

    def _write(self, results: ResultsFile) -> Path:
        # Called with the project held since the file was read, so no change is written over.
        try:
            return self._save(results)
        except ResultsFormatError as error:
            raise ProjectError(error.message, file=error.file, rule=error.rule) from None

    def _save(self, results: ResultsFile) -> Path:
        # Every write of the file by this object, called with the project held.
        path = self._folder.root / RESULTS_FILENAME
        before = _stamp(path)
        target = write_results(self._folder.root, results)
        after = _stamp(path)
        if after is not None:
            self._steps[before] = after
        return target

    def wrote(self, before: FileStamp | None, after: FileStamp | None) -> bool:
        """Whether this object's writes alone took the results file from one stamp to another.

        False where another program changed the file between the two, also where a write of this
        object then took that change in.

        Parameters
        ----------
        before, after
            The file's time in ns and its size in bytes; None where there was no file.
        """
        at = before
        for _ in range(len(self._steps)):
            if at == after or at not in self._steps:
                break
            at = self._steps[at]
        return at == after

    def _folder_of(self, run: str | Path) -> Path:
        return Path(run) if Path(run).is_absolute() else self._folder.root / run

    def _from_either_store[Read](self, data: RunData, read: Callable[[Store | None], Read]) -> Read:
        try:
            return read(self._folder.store())
        except (UnknownNameError, LostRecordError) as here:
            try:
                return read(None)  # the store the run's record names
            except UnknownNameError:
                if isinstance(here, LostRecordError):
                    raise here from None
                raise MissingFileError(
                    f"The run {data.directory.name}'s solve is in neither the project's store "
                    "nor the one its record names. Solve it again.",
                    file=str(data.directory),
                ) from None

    def fields(self, run: str | Path) -> SolutionFields:
        """Return a run's fields, writing its fields file first where it is not written.

        The solve is read from the project's store first, then from the store the run's record
        names: a project moved or copied keeps its store under its new folder.

        Parameters
        ----------
        run
            The run's folder, absolute or relative to the project.

        Raises
        ------
        MissingFileError
            The run's folder holds no record, or neither store holds its solve.
        LostRecordError
            The case names a correction file by path, and neither store shows that it is unchanged.
        """
        data = RunData.open(self._folder_of(run))
        found = data.fields()
        if found is not None:
            return found
        with self._writing:
            # Another thread may have written it while this one waited.
            found = data.fields()
            if found is not None:
                return found
            self._from_either_store(data, lambda store: data.write_fields(store=store))
        found = data.fields()
        if found is None:
            raise MissingFileError(
                f"The run {data.directory.name}'s fields file does not read back. Solve it again.",
                file=str(data.directory),
            )
        return found

    def section_currents(
        self, run: str | Path, z_nm: Sequence[float] | None = None, *, by_term: bool = False
    ) -> SectionCurrents:
        """Return the current through sections of a run between the membrane's faces.

        The solve is read from the project's store first, then from the store the run's record
        names, as :meth:`fields` reads it.

        Parameters
        ----------
        run
            The run's folder, absolute or relative to the project.
        z_nm
            The sections' heights, each strictly between the faces; None takes nine evenly
            inside them.
        by_term
            Whether to give the current of each term of each species' flux too.

        Raises
        ------
        MissingFileError
            Neither store holds the run's solve.
        LostRecordError
            The case names a correction file by path, and neither store shows that it is unchanged.
        InvalidValueError
            A section at or beyond a face, or a model that solves no transport.
        """
        data = RunData.open(self._folder_of(run))
        return self._from_either_store(
            data, lambda store: data.section_currents(z_nm, by_term=by_term, store=store)
        )

    def mesh(self, run: str | Path) -> MeshElements | None:
        """Return the mesh a run solved on, each element's material named; None where unheld.

        The mesh is read from the project's store first, then from the store the run's record
        names, as :meth:`fields` reads the solve.

        Parameters
        ----------
        run
            The run's folder, absolute or relative to the project.
        """
        data = RunData.open(self._folder_of(run))
        found = data.mesh(store=self._folder.store())
        return found if found is not None else data.mesh()

    def scale_of(self, entry: str, quantity: str) -> tuple[float, float]:
        """Return the lowest and highest nodal value of a quantity over an entry's runs, in SI.

        A map over a sweep draws each of its points on this one scale. It is kept by the runs'
        solve hashes, so a run solved again is read again.

        Raises
        ------
        ProjectError
            If the entry reads no run, or the quantity is nowhere finite over its runs.
        MissingFileError
            What :meth:`fields` raises.
        UnknownNameError
            A run holds no field of that name.
        """
        import numpy as np

        runs = self.runs_of(entry)
        if not runs:
            raise ProjectError(f"The entry {entry} reads no run yet. Run its study first.")
        solves = []
        for run in runs:
            named = RunData.open(run).record.artefacts.get("solve")
            solves.append("" if named is None else named.hash)
        key = (tuple(solves), quantity)
        with self._lock:
            held = self._scales.get(key)
        if held is not None:
            return held
        lows, highs = [], []
        for run in runs:
            values = field_values(self.fields(run), quantity)[2]
            if np.isfinite(values).any():
                lows.append(float(np.nanmin(values)))
                highs.append(float(np.nanmax(values)))
        if not lows:
            raise ProjectError(f"{quantity} is nowhere finite over the runs of {entry}.")
        found = (min(lows), max(highs))
        with self._lock:
            self._scales[key] = found
            while len(self._scales) > _KEPT_SCALES:
                self._scales.pop(next(iter(self._scales)))
        return found

    def defaults(self) -> bool:
        """Write the tree's defaults once a run reached its quantities; return whether it wrote.

        The defaults follow the project's newest run and what its model declares: the run entry
        :data:`SHOWN` following the newest run of every study, an entry per sweep of that run's
        study, a map of the potential, of each ion's
        concentration where the model solves transport and of the flow with its arrows where it
        solves flow, the cut on the axis and its line, the current against the bias over the
        sweeps that vary it, and the record keys the run holds of the current, the conductance,
        the transport number, each ion's current and the bias. Each id the file holds is kept,
        and once written the file says so, so a second call writes nothing.

        Raises
        ------
        ProjectError
            If the file held is not one this release reads.
        """
        if self._read().defaults_written:
            return False
        newest = self._newest()
        if newest is None:
            return False
        study, run = newest
        try:
            fields = self.fields(run)
        except NanopnpError:
            return False
        sweeps = [folder for folder in self._runs.sweeps(study) if valid_name(folder.name)]
        biased = self._biased(sweeps)
        record = RunData.open(run).record
        # Read again and written under the project's lock, after the slow reads above: a write
        # made meanwhile is kept, not overwritten by the file as it was read first.
        with self.changing():
            results = self._read()
            if results.defaults_written:
                return False
            data: list[DataNode] = list(results.data)
            held = {node.id for node in data}

            def add(node: DataNode) -> None:
                if node.id not in held:
                    data.append(node)
                    held.add(node.id)

            add(RunNode(id=SHOWN))
            for folder in sweeps:
                add(
                    SweepNode(
                        id=folder.name, sweep=folder.relative_to(self._folder.root).as_posix()
                    )
                )
            ids = {node.sweep: node.id for node in data if isinstance(node, SweepNode)}
            groups: list[PlotGroup] = list(results.plot_groups)
            for group in _default_groups(fields, [ids[each] for each in biased if each in ids]):
                if all(held_group.id != group.id for held_group in groups):
                    groups.append(group)
            cuts = list(results.cuts)
            if all(cut.id != "axis" for cut in cuts):
                cuts.append(Cut(id="axis", axis="r", at_nm=0.0))
            quantities = list(results.quantities)
            quantities += [
                key for key in _RECORDED if key in record.quantities and key not in quantities
            ]
            try:
                written = _extended(
                    results.model_copy(
                        update={"cuts": cuts, "quantities": quantities, "defaults_written": True}
                    ),
                    data,
                    groups,
                )
            except ValidationError as error:
                # An entry the file already holds under a default's id, such as a comparison
                # named shown, leaves the defaults unwritten rather than the tree unread.
                _LOG.warning("The tree's defaults are not written: %s", error.errors()[0]["msg"])
                return False
            self._write(written)
        return True

    def _newest(self) -> tuple[str, Path] | None:
        # The study whose newest run that reached its quantities is the newest of all.
        found: list[tuple[float, str, Path]] = []
        for study in self._folder.names("study"):
            run = next((run for run in self._runs.newest_first(study) if _quantified(run)), None)
            if run is not None:
                found.append((_written(run), study, run))
        if not found:
            return None
        _, study, run = max(found, key=lambda one: one[0])
        return study, run

    def _biased(self, sweeps: list[Path]) -> list[str]:
        # The folders, relative to the project, of the sweeps whose points vary the bias.
        found = []
        for folder in sweeps:
            try:
                members = read_members(folder)
            except SweepCollectionError:
                continue
            # Assigned, or recorded where a variable the bias reads is swept.
            assigned = {repr(member.assignments.get(_BIAS)) for member in members}
            recorded = {
                repr(member.quantities.get("bias_V"))
                for member in members
                if member.quantities is not None
            }
            if max(len(assigned), len(recorded)) > 1:
                found.append(folder.relative_to(self._folder.root).as_posix())
        return found

    def set_definition(self, name: str, variable: Variable | None) -> Path:
        """Set one of the user's definitions, checked as written with no run; None removes it.

        Raises
        ------
        ProjectError
            If the name, the unit or the expression is refused, or the file held is not one this
            release reads; nothing is written.
        """
        if variable is not None:
            try:
                check_written(name, variable)
            except DefinitionError as error:
                raise ProjectError(error.message, rule=error.rule) from None
        with self.changing():
            results = self._read()
            own = dict(results.definitions.own)
            if variable is None:
                own.pop(name, None)
            else:
                own[name] = variable
            definitions = results.definitions.model_copy(update={"own": own})
            return self._write(results.model_copy(update={"definitions": definitions}))

    def definitions(
        self, run: str | Path, *, names: Mapping[str, str] | None = None
    ) -> tuple[Definitions, tuple[ResultsProblem, ...]]:
        """Return the file's definitions checked over one run, and each the run refuses.

        A definition the run refuses, and each that reads it, is a problem naming it; the others
        are returned with the library's. The run's fields file is written where it is not.

        Parameters
        ----------
        run
            The run's folder, absolute or relative to the project.
        names
            The names the run's fields are read by; the run's own where None. Over two runs
            compared, the second is read under the first's.

        Raises
        ------
        MissingFileError
            The run's folder holds no record, or its fields cannot be written.
        ProjectError
            If the results file is not one this release reads, or the run refuses its own fields
            under ``names``.
        """
        folder = self._folder_of(run)
        data = RunData.open(folder)
        self.fields(folder)
        own = self._read().definitions.own
        try:
            data.definitions({}, names=names)
        except DefinitionError as error:
            raise ProjectError(error.message, file=str(folder), rule=error.rule) from None
        uses = reads(own)
        problems: list[ResultsProblem] = []
        for name in own:
            needed = _closure(name, uses)
            try:
                data.definitions({key: own[key] for key in own if key in needed}, names=names)
            except DefinitionError as error:
                problems.append(ResultsProblem(name, error.message))
        refused = {problem.where for problem in problems}
        kept = {key: variable for key, variable in own.items() if key not in refused}
        try:
            return data.definitions(kept, names=names), tuple(problems)
        except DefinitionError as error:
            raise ProjectError(error.message, file=str(folder), rule=error.rule) from None

    def values(
        self, entry: str, name: str, r_nm: np.ndarray, z_nm: np.ndarray
    ) -> tuple[np.ndarray, ...]:
        """Return a definition at the points ``(r_nm, z_nm)``, one array for each run of an entry.

        Over two runs compared the second run is read under the first run's names. A point
        outside the run's fields, or where a field read has no value, reads NaN.

        Raises
        ------
        ProjectError
            If the entry reads no run, or a run's definitions lack the name; it gives the reason.
        """
        runs = self.runs_of(entry)
        if not runs:
            raise ProjectError(f"The entry {entry} reads no run yet. Run its study first.")
        compared = isinstance(self._node(entry), ComparisonNode)
        found = []
        for index, run in enumerate(runs):
            names = RunData.open(runs[0]).names() if compared and index == 1 else None
            definitions, problems = self.definitions(run, names=names)
            if name not in definitions.names:
                said = next((p.message for p in problems if p.where == name), None)
                raise ProjectError(
                    said or f"{name} is no definition of the run {run.name}. Define it first."
                )
            fields = self.fields(run)
            found.append(definitions.at(name, fields.locate(r_nm, z_nm)))
        return tuple(found)

    def _node(self, entry: str) -> DataNode | None:
        return next((node for node in self._read().data if node.id == entry), None)

    def runs_of(self, entry: str) -> tuple[Path, ...]:
        """Return the run folders a data entry reads, in order.

        A run entry that follows its study gives the study's newest run that reached its
        quantities, one naming no study the project's newest, and none where there is none; a
        sweep gives the members that ran; two runs compared give the first then the second; a set
        gives its runs in order; a revolution gives its run entry's; a measured file gives none.

        Raises
        ------
        ProjectError
            If the file holds no entry of that id.
        """
        return self._runs_of(self._read(), entry)

    def problems(self) -> tuple[ResultsProblem, ...]:
        """Return each entry whose run, sweep, study or measured file is lost.

        An entry is listed where its run holds no record this version reads, a set once for each
        such run, where its sweep's folder holds no sweep, where it is a run entry naming a study
        the project does not hold, unless it names a run of a deleted study that is kept, and where
        it is a dataset whose file is not in the project. A study not yet run is no problem: an
        entry following it reads no run until it is run.
        """
        results = self._read()
        studies = set(self._folder.names("study"))
        # A run of a deleted study that an entry names is read while it is kept.
        kept = {each.name for each in self._runs.deleted()}
        found: list[ResultsProblem] = []
        for node in results.data:
            if (
                isinstance(node, RunNode)
                and node.study is not None
                and node.study not in studies
                and (node.run is None or node.study not in kept)
            ):
                found.append(
                    ResultsProblem(
                        node.id, f"The project holds no study {node.study}. Name one it holds."
                    )
                )
                continue
            if isinstance(node, SweepNode):
                plan = self._folder.root / node.sweep / PLAN_FILENAME
                if not plan.is_file():
                    found.append(
                        ResultsProblem(node.id, f"{node.sweep} holds no sweep. Run it again.")
                    )
                    continue
            if isinstance(node, DatasetNode) and not (self._folder.root / node.file).is_file():
                found.append(
                    ResultsProblem(
                        node.id,
                        f"The project holds no file {node.file}. Add the measured file again.",
                    )
                )
                continue
            try:
                runs = self._runs_of(results, node.id)
            except NanopnpError as error:
                found.append(ResultsProblem(node.id, error.message))
                continue
            for run in runs:
                if held_record(run) is None:
                    found.append(
                        ResultsProblem(
                            node.id,
                            f"{run.relative_to(self._folder.root).as_posix()} holds no run record "
                            "this version reads. Run its study again.",
                        )
                    )
        return tuple(found)

    def add_dataset(
        self,
        path: str | Path,
        *,
        x: Column,
        y: Column,
        error: ErrorColumn | None = None,
        id: str | None = None,
        label: str | None = None,
    ) -> str:
        """Copy a measured file into ``inputs/`` and add an entry reading it; return its id.

        The file is read where it lies first, so a file refused leaves nothing in the project,
        and a copy made is removed again where the entry is refused.

        Parameters
        ----------
        id
            The entry's id; None takes the file's stem, or the first of ``-2``, ``-3``, … after
            it that the file does not hold.

        Raises
        ------
        MissingFileError, UnknownNameError, InvalidValueError
            The file is refused on its read (:func:`~nanopnp.post.datasets.read_dataset`).
        ProjectError
            The id is held or is no id, a different file has the name in ``inputs/``, or the
            results file held is not one this release reads.
        """
        source = Path(path).expanduser().resolve()
        read_dataset(source, x, y, error)
        with staging(self._folder, [source]) as copies, self.changing():
            results = self._read()
            stem = _id_of(source.stem)
            name = id or _free_id(
                results.data, results.plot_groups, stem if valid_name(stem) else "measured"
            )
            if _entry_named(results.data, name) is not None:
                raise ProjectError(f"The results hold an entry {name} already. Name another.")
            try:
                node = DatasetNode(
                    id=name,
                    label=label,
                    file=f"{INPUTS_FOLDER}/{source.name}",
                    x=x,
                    y=y,
                    error=error,
                )
                extended = _extended(results, [*results.data, node], list(results.plot_groups))
            except ValidationError:
                raise ProjectError(
                    f"{name} is no id: an id is a letter or a digit, then up to 63 letters, "
                    "digits, dots, dashes and underscores."
                ) from None
            copies.place(source)
            try:
                self._write(extended)
            except BaseException:
                copies.withdraw()
                raise
        return name

    def dataset(self, entry: str) -> Dataset:
        """Return a dataset entry's measured points in SI.

        Raises
        ------
        ProjectError
            The file holds no dataset entry of that id.
        MissingFileError, UnknownNameError, InvalidValueError
            The file is lost, or refused on its read.
        """
        node = self._node(entry)
        if not isinstance(node, DatasetNode):
            raise ProjectError(f"The results hold no measured file of the id {entry}.")
        return read_dataset(self._folder.root / node.file, node.x, node.y, node.error)

    def residuals(self, group: str) -> tuple[DatasetResiduals, ...]:
        """Return each of a global group's measured files' residuals against its sweeps' lines.

        One is given per dataset and per line of a sweep over the dataset's ``x``, where the
        group draws the dataset's ``y``: the line's points that ended ``ok``, a bias at the one
        its current is reported against (:func:`~nanopnp.plot.data.cis_referenced_bias_V`), as
        the plot places them. A dataset whose file is lost, and a sweep whose folder holds none,
        give none.

        Raises
        ------
        ProjectError
            The file holds no global group of that id.
        UnknownNameError, InvalidValueError
            A measured file is refused on its read.
        """
        results = self._read()
        found = next(
            (
                held
                for held in results.plot_groups
                if held.id == group and isinstance(held, GlobalGroup)
            ),
            None,
        )
        if found is None:
            raise ProjectError(f"The results hold no global plot group {group}.")
        nodes = [_entry_named(results.data, entry) for entry in found.data]
        sweeps = [node for node in nodes if isinstance(node, SweepNode)]
        answers: list[DatasetResiduals] = []
        for node in nodes:
            if not isinstance(node, DatasetNode) or node.y.key not in found.quantities:
                continue
            try:
                measured = read_dataset(self._folder.root / node.file, node.x, node.y, node.error)
            except MissingFileError:
                continue
            for sweep in sweeps:
                try:
                    members = read_members(self._folder.root / sweep.sweep)
                except SweepCollectionError:
                    continue
                curves = sweep_curves([member.row() for member in members])
                if (
                    curves is None
                    or curves.axis != _SWEPT.get(measured.x_key)
                    or measured.y_key not in curves.quantities
                ):
                    continue
                y = curves.quantities[measured.y_key]
                for line in sweep_lines(curves, ok_only=True):
                    answers.append(
                        DatasetResiduals(
                            node.id,
                            sweep.id,
                            line.group,
                            residuals(measured, line.x, y[line.points]),
                        )
                    )
        return tuple(answers)

    def export_figure(
        self,
        group: str,
        path: str | Path,
        *,
        width_mm: float | None = None,
        dpi: int | None = None,
        point: int = 0,
        positive: exports.Positive = "blue",
    ) -> Path:
        """Draw a plot group with Matplotlib and save it as PDF, SVG or PNG by its suffix.

        See :func:`~nanopnp.api.project.exports.export_figure`: None takes the group's
        ``export``, and each run drawn is named in the file's metadata. ``positive``, ``blue`` or
        ``red``, colours a positive value on a map that crosses zero.
        """
        return exports.export_figure(
            self, group, path, width_mm=width_mm, dpi=dpi, point=point, positive=positive
        )

    def export_data(self, group: str, path: str | Path, *, point: int = 0) -> Path:
        """Write a plot group's numbers in SI as CSV or NPZ, or a map's as NPZ or VTU, by suffix.

        See :func:`~nanopnp.api.project.exports.export_data`.
        """
        return exports.export_data(self, group, path, point=point)

    def data(self, group: str, *, point: int = 0) -> dict[str, np.ndarray]:
        """Return a plot group's numbers by name in SI, as :meth:`export_data` writes them as NPZ.

        See :func:`~nanopnp.api.project.exports.data`.
        """
        return exports.data(self, group, point=point)

    def figure(
        self,
        group: str,
        *,
        width_mm: float | None = None,
        point: int = 0,
        positive: exports.Positive = "blue",
    ) -> Figure:
        """Return a plot group drawn by Matplotlib, as :meth:`export_figure` saves it.

        See :func:`~nanopnp.api.project.exports.figure`: None takes the group's ``export``.
        """
        return exports.figure(self, group, width_mm=width_mm, point=point, positive=positive)

    def script(self, group: str, *, point: int = 0, positive: exports.Positive = "blue") -> str:
        """Return a short script that reads a plot group's numbers and saves its figure by its id.

        See :func:`~nanopnp.api.project.scripts.script`.
        """
        return scripts.script(
            self, group, name=self._folder.file.name, point=point, positive=positive
        )

    def notebook(self, group: str, *, point: int = 0, positive: exports.Positive = "blue") -> str:
        """Return a Marimo notebook of a plot group's calls, kept in the project's ``notebooks/``.

        See :func:`~nanopnp.api.project.scripts.notebook`.
        """
        return scripts.notebook(
            self,
            group,
            name=self._folder.file.name,
            runs=self._runs,
            point=point,
            positive=positive,
        )

    def _runs_of(self, results: ResultsFile, entry: str) -> tuple[Path, ...]:
        root = self._folder.root
        node = next((node for node in results.data if node.id == entry), None)
        if node is None:
            raise ProjectError(f"The results hold no entry {entry}.")
        if isinstance(node, RunNode):
            if node.run is not None:
                return (root / node.run,)
            if node.study is None:
                newest = self._newest()
                return () if newest is None else (newest[1],)
            return next(
                ((run,) for run in self._runs.newest_first(node.study) if _quantified(run)), ()
            )
        if isinstance(node, SweepNode):
            sweep = root / node.sweep
            return tuple(
                self._runs.member(sweep, member.directory)
                for member in read_members(sweep)
                if member.directory is not None
            )
        if isinstance(node, ComparisonNode):
            return (root / node.runs[0], root / node.runs[1])
        if isinstance(node, SetNode):
            return tuple(root / run for run in node.runs)
        if isinstance(node, DatasetNode):
            return ()
        return self._runs_of(results, node.of)


def _extended(results: ResultsFile, data: list[DataNode], groups: list[PlotGroup]) -> ResultsFile:
    # The whole file with its two lists replaced, checked as a file read is: its probes and cuts
    # are what its line and point groups name.
    return ResultsFile.model_validate(
        {
            **results.model_dump(by_alias=True),
            "data": [node.model_dump() for node in data],
            "plot_groups": [group.model_dump() for group in groups],
        }
    )


def _taken(
    data: list[DataNode], groups: list[PlotGroup], stem: str, comparison: ComparisonFile
) -> tuple[ComparisonNode, MapGroup] | None:
    # The entry and group a comparison becomes, under the first id free in both lists; None where
    # an id already holds the two, equal.
    view, mesh = _VIEWS[comparison.view]
    held_data = {node.id: node for node in data}
    held_groups = {group.id: group for group in groups}
    first = _stem(stem)
    count = 1
    while True:
        name = first if count == 1 else f"{first}-{count}"
        node = ComparisonNode(id=name, runs=comparison.runs)
        group = MapGroup(
            id=name,
            data=name,
            quantity=comparison.quantity,
            view=view,
            colour_map=comparison.colour_map,
            range=comparison.range,
            mesh=mesh,
        )
        if held_data.get(name) == node and held_groups.get(name) == group:
            return None
        if name not in held_data and name not in held_groups:
            return node, group
        count += 1


def _stem(stem: str) -> str:
    # The first id a comparison of this file stem takes: shown is the shown run's.
    return f"{SHOWN}-comparison" if stem == SHOWN else stem


def _shown_taken(results: ResultsFile | None) -> DataNode | None:
    # The entry that holds the shown run's id and is no run.
    held = None if results is None else _entry_named(results.data, SHOWN)
    return None if isinstance(held, RunNode) else held


def _entry_named(data: list[DataNode], name: str) -> DataNode | None:
    return next((node for node in data if node.id == name), None)


def _free_id(data: list[DataNode], groups: list[PlotGroup], first: str) -> str:
    # The first of first, first-2, first-3, … that neither an entry nor a group holds.
    held = {node.id for node in data} | {group.id for group in groups}
    count = 1
    while (name := first if count == 1 else f"{first}-{count}") in held:
        count += 1
    return name


def _renamed(group: PlotGroup, old: str, new: str) -> PlotGroup:
    # A group naming an entry renamed names it by its new id; a map of the entry's own id takes
    # the new id too, as a comparison's group does.
    update: dict[str, object] = {}
    if isinstance(group.data, list):
        if old in group.data:
            update["data"] = [new if each == old else each for each in group.data]
    elif group.data == old:
        update["data"] = new
        if group.id == old and isinstance(group, MapGroup):
            update["id"] = new
    return group.model_copy(update=update) if update else group


def _default_groups(fields: SolutionFields, biased: list[str]) -> list[PlotGroup]:
    # A map of each field the run's model declares, the line along the axis, and the current
    # against the bias where a sweep varies it.
    try:
        offered = [OUTPUTS.get(name).needs for name in provided(declaration(fields.model))]
    except NanopnpError:
        # A model no longer registered, its plugin gone, still has its potential drawn.
        offered = []
    groups: list[PlotGroup] = [MapGroup(id="potential", data=SHOWN, quantity="potential")]
    if any("transport" in needs for needs in offered):
        groups += [MapGroup(id=_id_of(key), data=SHOWN, quantity=key) for key in fields.bulk_mol_m3]
    if any("flow" in needs for needs in offered) and "u_m_s" in fields.fluid[2]:
        groups.append(
            MapGroup(id="u_z", data=SHOWN, quantity="u_z", layers=MapLayers(arrows="u_m_s"))
        )
    groups.append(LineGroup(id="axial", data=SHOWN, cut="axis"))
    if biased:
        groups.append(GlobalGroup(id="current-bias", data=biased))
    return groups


def _id_of(key: str) -> str:
    # A quantity's key as an id: each character a name cannot hold made '-'.
    return re.sub(r"[^A-Za-z0-9._-]", "-", key)[:64]


def _stamp(path: Path) -> FileStamp | None:
    try:
        stat = path.stat()
    except OSError:
        return None
    return stat.st_mtime_ns, stat.st_size


def _written(run: Path) -> float:
    try:
        return (run / RUN_RECORD_FILENAME).stat().st_mtime
    except OSError:
        return 0.0


def _quantified(run: Path) -> bool:
    # A walk stopped before its quantities holds no fields to evaluate.
    record = held_record(run)
    return record is not None and any(stage.name == "qoi" for stage in record.stages)


def _closure(name: str, uses: Mapping[str, frozenset[str]]) -> set[str]:
    # The name and every name it reads, directly or through another.
    found = {name}
    waiting = [name]
    while waiting:
        for used in uses.get(waiting.pop(), frozenset()):
            if used not in found:
                found.add(used)
                waiting.append(used)
    return found
