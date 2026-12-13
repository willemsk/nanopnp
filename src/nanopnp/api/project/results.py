"""A project's results: the results file, the runs each entry reads, and what is wrong with it."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml
from pydantic import ValidationError

from nanopnp.api.project.folder import ProjectError, ProjectFolder, _body
from nanopnp.api.project.runs import ProjectRuns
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
from nanopnp.sweep.collect import read_members
from nanopnp.sweep.plan import PLAN_FILENAME

__all__ = ["ProjectResults", "ResultsProblem"]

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
        self._folder = folder
        self._runs = runs

    def read(self) -> ResultsFile:
        """Return the results file; an empty one where the project holds none.

        Each comparison file of the project is read into the results first, as a comparison
        entry and a map group, and removed; one its reader refuses stays where it is.

        Raises
        ------
        ProjectError
            If the file is not a results file of this release; it names the file.
        """
        try:
            self._move_comparisons()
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
            except ValidationError:
                continue
            if taken is not None:
                data.append(taken[0])
                groups.append(taken[1])
            moved.append(path)
        if not moved:
            return
        if len(data) != len(results.data):
            # Written before any file goes: a crash between the two leaves both, and the next read
            # finds each comparison held and adds none twice.
            write_results(
                self._folder.root, results.model_copy(update={"data": data, "plot_groups": groups})
            )
        for path in moved:
            path.unlink()
        if not any(folder.iterdir()):
            folder.rmdir()
        self._forget({path.stem for path in moved})

    def _forget(self, names: set[str]) -> None:
        file = self._folder.file
        indexed = self._folder.names("comparison")
        kept = [name for name in indexed if name not in names]
        references = {item_reference("comparison", name) for name in names}
        opened = [reference for reference in file.open if reference not in references]
        if kept == indexed and opened == file.open and file.current not in references:
            return
        indexed[:] = kept
        file.open[:] = opened
        if file.current in references:
            file.current = None
        self._folder.write()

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

    def runs_of(self, entry: str) -> tuple[Path, ...]:
        """Return the run folders a data entry reads, in order.

        A run entry that follows its study gives the study's newest run, and none where it has
        none; a sweep gives the members that ran; two runs compared give the first then the
        second; a revolution gives its run entry's.

        Raises
        ------
        ProjectError
            If the file holds no entry of that id.
        """
        return self._runs_of(self.read(), entry)

    def problems(self) -> tuple[ResultsProblem, ...]:
        """Return each entry whose run holds no record this version reads, and each lost sweep."""
        results = self.read()
        found: list[ResultsProblem] = []
        for node in results.data:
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
            return self._runs.newest_first(node.study)[:1]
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
