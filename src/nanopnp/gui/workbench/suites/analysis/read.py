"""What every part of Analysis reads: the project, its results, its runs and their names."""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from pathlib import Path, PurePosixPath
from typing import TYPE_CHECKING

from nanopnp.api.project.results import SHOWN
from nanopnp.core.errors import InvalidValueError, NanopnpError
from nanopnp.core.errors import listed as listed_words
from nanopnp.gui.web.analysis import AnalysisModel, recorded_name
from nanopnp.gui.web.study import record_of
from nanopnp.gui.workbench.interface import Look
from nanopnp.gui.workbench.outdated import stale_words
from nanopnp.gui.workbench.suites.analysis.words import (
    MEASURED,
    _along,
    _compared,
    _initial,
    _own_runs,
    _points,
    _Run,
    _run_words,
    _sweep_study,
    _sweep_words,
    _swept_axes,
    _told_apart,
)
from nanopnp.gui.workbench.suites.served import refused
from nanopnp.io.results import (
    ComparisonNode,
    DataNode,
    DatasetNode,
    GlobalGroup,
    LineGroup,
    MapGroup,
    PlotGroup,
    PointGroup,
    ResultsFile,
    RevolutionNode,
    RunNode,
    SectionGroup,
    SetNode,
    SweepNode,
)
from nanopnp.post.fields import quantity_name

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.api.project import Project
    from nanopnp.gui.workbench.interface import Context
    from nanopnp.gui.workbench.opened import Opened
    from nanopnp.gui.workbench.suites.analysis.side import AnalysisSide
    from nanopnp.post.fields import SolutionFields


class _AnalysisRead:
    def __init__(self, opened: Opened, side: AnalysisSide) -> None:
        self.opened = opened
        self._side = side

    @staticmethod
    def project(context: Context) -> Project:
        """Return the project open."""
        if context.project is None:
            raise InvalidValueError("No project is open. Open or create one first.")
        return context.project

    @staticmethod
    def results(project: Project, look: Look) -> ResultsFile:
        """Return the project's results file, refused in plain words where it does not read."""
        with refused(project, look):
            return project.results.read()

    @staticmethod
    def fields(project: Project, run: Path) -> SolutionFields:
        """Return a run's fields, writing its fields file first where it is not written."""
        found = AnalysisModel(project).fields(run, write=True)
        if found is None:
            raise InvalidValueError(
                f"The run {run.name}'s solve is not in the project's store. Solve it again."
            )
        return found

    def runs(self, project: Project, look: Look) -> list[_Run]:
        """Return each run of each study: its own runs newest first, then its sweeps' points.

        The runs of the deleted studies follow, while they are kept.
        """
        found: list[_Run] = []
        for study in project.items("study"):
            found.extend(
                _Run(run, study, _run_words(look, study, run))
                for run in project.runs.newest_first(study, read=record_of)
            )
            for sweep in project.runs.sweeps(study):
                found += _points(project, look, study, sweep)
        for gone in project.runs.deleted(read=record_of):
            found.extend(
                _Run(run, gone.name, _run_words(look, gone.name, run))
                for run in _own_runs(project, gone)
            )
            for sweep in gone.sweeps:
                found += _points(project, look, gone.name, sweep)
        _told_apart(found)
        return found

    def label_of(self, project: Project, look: Look, run: Path) -> str:
        """Return a run's name: its study with its bias or its sweep's values, and its time."""
        return self.labels_of(project, look, [run])[run]

    def labels_of(self, project: Project, look: Look, runs: Iterable[Path]) -> dict[Path, str]:
        """Return each run's name, as :meth:`label_of` gives it, from one reading of the project."""
        listed = {each.folder: each.label for each in self.runs(project, look)}
        return {run: listed.get(run, run.name) for run in runs}

    def entry_label(self, project: Project, look: Look, node: DataNode) -> str:
        """Return an entry's name: its label, else what it reads said."""
        if node.label:
            return node.label
        if isinstance(node, RunNode):
            try:
                runs = project.results.runs_of(node.id)
            except NanopnpError:
                runs = ()
            if runs:
                return self.label_of(project, look, runs[0])
            return f"{node.study}, no run yet" if node.study else "No run yet"
        if isinstance(node, SweepNode):
            folder = project.root / node.sweep
            return _sweep_words(look, _sweep_study(project, folder), folder)
        if isinstance(node, ComparisonNode):
            return _compared(project, look, node)
        if isinstance(node, SetNode):
            return f"{len(node.runs)} runs overlaid"
        if isinstance(node, DatasetNode):
            return f"Measured, {PurePosixPath(node.file).name}"
        return f"{node.of} revolved"

    def group_label(
        self, project: Project, look: Look, results: ResultsFile, group: PlotGroup
    ) -> str:
        """Return a plot group's name: its label, else what it draws and of which entry.

        The tree, the view's tab and the properties' head all name a group by it.
        """
        if group.label:
            return group.label
        if isinstance(group, GlobalGroup):
            named = listed_words([recorded_name(q) for q in group.quantities]) or "nothing"
            return f"{_initial(named)} against {self._swept(project, results, group)}"
        of = self._entry_words(project, look, results, group.data)
        if isinstance(group, MapGroup):
            return f"{_initial(quantity_name(group.quantity))} map, {of}"
        if isinstance(group, LineGroup):
            named = listed_words([quantity_name(q) for q in group.quantities]) or "nothing"
            cut = next((each for each in results.cuts if each.id == group.cut), None)
            along = "along lost cut" if cut is None else _along(cut)
            return f"{_initial(named)} {along}, {of}"
        if isinstance(group, SectionGroup):
            named = listed_words([quantity_name(q) for q in group.quantities]) or "nothing"
            return f"{_initial(named)}, section {group.measure}, {of}"
        return f"{_initial(quantity_name(group.quantity))} at probes, {of}"

    def _entry_words(self, project: Project, look: Look, results: ResultsFile, key: str) -> str:
        if key == SHOWN:
            return "shown run"
        found = next((node for node in results.data if node.id == key), None)
        return key if found is None else self.entry_label(project, look, found)

    def _swept(self, project: Project, results: ResultsFile, group: GlobalGroup) -> str:
        for key in group.data:
            node = next((each for each in results.data if each.id == key), None)
            if isinstance(node, SweepNode):
                axes = _swept_axes(project.root / node.sweep)
                if axes:
                    return listed_words([recorded_name(path.rsplit(".", 1)[-1]) for path in axes])
        return "swept value"

    def _study_of_entry(self, project: Project, results: ResultsFile, node: DataNode) -> str:
        # The study an entry belongs to, for Data grouped by study; "" where it belongs to none.
        if isinstance(node, RunNode):
            if node.study is not None:
                return node.study
            try:
                read = project.results.runs_of(node.id)
            except NanopnpError:
                return ""
            return self._listed_study(project, read[0]) if read else ""
        if isinstance(node, SweepNode):
            return _sweep_study(project, project.root / node.sweep)
        if isinstance(node, ComparisonNode | SetNode):
            return self._listed_study(project, project.root / node.runs[0])
        if isinstance(node, DatasetNode):
            return ""
        of = next((each for each in results.data if each.id == node.of), None)
        if of is None or isinstance(of, RevolutionNode):
            return ""
        return self._study_of_entry(project, results, of)

    def _listed_study(self, project: Project, run: Path) -> str:
        # The study of a run the tree lists; "" for one it does not.
        folder = run.resolve()
        listed = self.runs(project, Look())
        return next((each.study for each in listed if each.folder.resolve() == folder), "")

    def _stale(self, project: Project, runs: Sequence[Path], look: Look) -> dict[Path, str]:
        # What makes each of the runs out of date in words, of those that are.
        found = self.opened.outdated.of(project, tuple(runs))
        return {run: f"{stale_words(each, look)}." for run, each in found.items() if each.stale}

    def point_of(self, project: Project, group: str, count: int) -> int:
        """Return the point of a group's sweep the scrubber holds, 0 until it is moved."""
        held = self._side.scrubbed.get((str(project.root), group), 0)
        return max(0, min(held, count - 1))

    def _group[G: MapGroup | LineGroup | PointGroup | GlobalGroup | SectionGroup](
        self, project: Project, look: Look, group: str, kind: type[G]
    ) -> G:
        found = next(
            (each for each in self.results(project, look).plot_groups if each.id == group),
            None,
        )
        if not isinstance(found, kind):
            raise InvalidValueError(
                f"The results hold no {kind.model_fields['kind'].default} group {group}."
            )
        return found

    @staticmethod
    def _shown_runs(project: Project) -> tuple[Path, ...]:
        try:
            return project.results.runs_of(SHOWN)
        except NanopnpError:
            return ()

    def measured(self, project: Project, group: str) -> dict[str, str]:
        """Return how a global group's form maps a measured file's columns, else the defaults."""
        return dict(self._side.columns.get((str(project.root), group), MEASURED))
