"""A project's results: the results file, the runs each entry reads, and what is wrong with it."""

from __future__ import annotations

import logging
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

import yaml
from pydantic import ValidationError

from nanopnp.api.project.folder import ProjectError, ProjectFolder, _body
from nanopnp.api.project.runs import ProjectRuns
from nanopnp.api.results import RunData
from nanopnp.core.errors import NanopnpError
from nanopnp.io.project import FOLDERS, ComparisonFile, item_reference, valid_name
from nanopnp.io.results import (
    ComparisonNode,
    DataNode,
    MapGroup,
    MapView,
    ResultsFile,
    ResultsFormatError,
    RunNode,
    SweepNode,
    read_results,
    write_results,
)
from nanopnp.io.runs import held_record
from nanopnp.io.variables import Variable
from nanopnp.post.definitions import DefinitionError, Definitions, check_written, reads
from nanopnp.sweep.collect import read_members
from nanopnp.sweep.plan import PLAN_FILENAME

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

__all__ = ["ProjectResults", "ResultsProblem"]

_LOG = logging.getLogger(__name__)

_VIEWS: dict[str, tuple[MapView, bool]] = {
    "difference": ("difference", False),
    "maps": ("side_by_side", False),
    "mirrored": ("mirrored", False),
    "mesh": ("mirrored", True),
}
"""A comparison's view as a map group's view, and whether the mesh is drawn over it."""


@dataclass(frozen=True)
class ResultsProblem:
    """One thing wrong with the results: an entry's id or a definition's name, and what."""

    where: str
    message: str


class ProjectResults:
    """A project's results file: what the tree of results shows, kept beside the project file."""

    def __init__(self, folder: ProjectFolder, runs: ProjectRuns) -> None:
        """Keep the results of the project in ``folder``, its runs found by ``runs``."""
        self._folder = folder
        self._runs = runs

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
        try:
            try:
                self._move_comparisons()
            except OSError as error:
                _LOG.warning(
                    "The comparisons stay in their files: %s cannot be written (%s).",
                    error.filename,
                    error.strerror,
                )
            found = read_results(self._folder.root)
        except ResultsFormatError as error:
            raise ProjectError(error.message, file=error.file, rule=error.rule) from None
        return ResultsFile() if found is None else found

    def _move_comparisons(self) -> None:
        folder = self._folder.root / FOLDERS["comparison"]
        files = sorted(folder.glob("*.yaml")) if folder.is_dir() else []
        if not files:
            return
        results = read_results(self._folder.root) or ResultsFile()
        data, groups = list(results.data), list(results.plot_groups)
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
                    ResultsFile(data=[*data, taken[0]], plot_groups=[*groups, taken[1]])
            except ValidationError:
                continue
            if taken is not None:
                data.append(taken[0])
                groups.append(taken[1])
            moved.append(path)
        if not moved:
            return
        if len(data) != len(results.data):
            # Written before any file goes, and the index before the files: a stop between any two
            # steps leaves files the next opening indexes and the next read finds held, equal.
            write_results(
                self._folder.root, results.model_copy(update={"data": data, "plot_groups": groups})
            )
        self._forget({path.stem for path in moved})
        for path in moved:
            path.unlink()
        if not any(folder.iterdir()):
            folder.rmdir()

    def _forget(self, names: set[str]) -> None:
        file = self._folder.file
        indexed = self._folder.names("comparison")
        kept = [name for name in indexed if name not in names]
        references = {item_reference("comparison", name) for name in names}
        opened = [reference for reference in file.open if reference not in references]
        if kept == indexed and opened == file.open and file.current not in references:
            return
        held = list(indexed), list(file.open), file.current
        indexed[:] = kept
        file.open[:] = opened
        if file.current in references:
            file.current = None
        try:
            self._folder.write()
        except OSError:
            # The index held in memory stays the one on disk, so the next read forgets again.
            indexed[:], file.open[:], file.current = held
            raise

    def write(self, results: ResultsFile) -> Path:
        """Write the results file once it reads back as ``results``; return its path.

        A comparison file still waiting is not read in by a write, so ``results`` cannot drop it:
        the next :meth:`read` takes it in.

        Raises
        ------
        ProjectError
            If the file held is not one this release reads: it is never written over.
        """
        try:
            read_results(self._folder.root)
            return write_results(self._folder.root, results)
        except ResultsFormatError as error:
            raise ProjectError(error.message, file=error.file, rule=error.rule) from None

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
        results = self.read()
        own = dict(results.definitions.own)
        if variable is None:
            own.pop(name, None)
        else:
            own[name] = variable
        definitions = results.definitions.model_copy(update={"own": own})
        return self.write(results.model_copy(update={"definitions": definitions}))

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
        folder = Path(run) if Path(run).is_absolute() else self._folder.root / run
        data = RunData.open(folder)
        data.fields(write=True)
        own = self.read().definitions.own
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
            fields = RunData.open(run).fields()
            if fields is None:
                raise ProjectError(f"The run {run.name} holds no fields. Run its study again.")
            found.append(definitions.at(name, fields.locate(r_nm, z_nm)))
        return tuple(found)

    def _node(self, entry: str) -> DataNode | None:
        return next((node for node in self.read().data if node.id == entry), None)

    def runs_of(self, entry: str) -> tuple[Path, ...]:
        """Return the run folders a data entry reads, in order.

        A run entry that follows its study gives the study's newest run that reached its
        quantities, and none where it has none; a sweep gives the members that ran; two runs
        compared give the first then the second; a revolution gives its run entry's.

        Raises
        ------
        ProjectError
            If the file holds no entry of that id.
        """
        return self._runs_of(self.read(), entry)

    def problems(self) -> tuple[ResultsProblem, ...]:
        """Return each entry whose run, sweep or study is lost.

        An entry is listed where its run holds no record this version reads, where its sweep's
        folder holds no sweep, and where it is a run entry naming a study the project does not
        hold. A study not yet run is no problem: an entry following it reads no run until it is run.
        """
        results = self.read()
        studies = set(self._folder.names("study"))
        found: list[ResultsProblem] = []
        for node in results.data:
            if isinstance(node, RunNode) and node.study not in studies:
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

    def _runs_of(self, results: ResultsFile, entry: str) -> tuple[Path, ...]:
        root = self._folder.root
        node = next((node for node in results.data if node.id == entry), None)
        if node is None:
            raise ProjectError(f"The results hold no entry {entry}.")
        if isinstance(node, RunNode):
            if node.run is not None:
                return (root / node.run,)
            return next(
                ((run,) for run in self._runs.newest_first(node.study) if _quantified(run)), ()
            )
        if isinstance(node, SweepNode):
            sweep = root / node.sweep
            return tuple(
                sweep / member.directory
                for member in read_members(sweep)
                if member.directory is not None
            )
        if isinstance(node, ComparisonNode):
            return (root / node.runs[0], root / node.runs[1])
        return self._runs_of(results, node.of)


def _taken(
    data: list[DataNode], groups: list[MapGroup], stem: str, comparison: ComparisonFile
) -> tuple[ComparisonNode, MapGroup] | None:
    # The entry and group a comparison becomes, under the first id free in both lists; None where
    # an id already holds the two, equal.
    view, mesh = _VIEWS[comparison.view]
    held_data = {node.id: node for node in data}
    held_groups = {group.id: group for group in groups}
    count = 1
    while True:
        name = stem if count == 1 else f"{stem}-{count}"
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
