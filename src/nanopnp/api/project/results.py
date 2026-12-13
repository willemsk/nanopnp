"""A project's results: the results file, the runs each entry reads, and what is wrong with it."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from nanopnp.api.project.folder import ProjectError, ProjectFolder
from nanopnp.api.project.runs import ProjectRuns
from nanopnp.core.errors import NanopnpError
from nanopnp.io.results import (
    ComparisonNode,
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

        Raises
        ------
        ProjectError
            If the file is not a results file of this release; it names the file.
        """
        try:
            found = read_results(self._folder.root)
        except ResultsFormatError as error:
            raise ProjectError(error.message, file=error.file, rule=error.rule) from None
        return ResultsFile() if found is None else found

    def write(self, results: ResultsFile) -> Path:
        """Write the results file once it reads back as ``results``; return its path.

        Raises
        ------
        ProjectError
            If the file held is not one this release reads: it is never written over.
        """
        self.read()
        try:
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
