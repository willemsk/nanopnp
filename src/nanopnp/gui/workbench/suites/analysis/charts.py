"""The scenes of a line, a global and a section group."""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path
from typing import TYPE_CHECKING

from nanopnp.core.errors import InvalidValueError, MissingFileError, NanopnpError
from nanopnp.gui.web.analysis import (
    GlobalDataset,
    GlobalRun,
    GlobalSweep,
    cut_chart,
    global_chart,
    group_words,
    section_chart,
    section_current_chart,
    stacked,
    swept_units,
)
from nanopnp.gui.workbench import scenes
from nanopnp.gui.workbench.interface import Look
from nanopnp.gui.workbench.suites.analysis.read import _AnalysisRead
from nanopnp.gui.workbench.suites.analysis.tree import SCENE_TOPICS, _AnalysisTree
from nanopnp.gui.workbench.suites.analysis.words import NAME, _entry, _names, _relative
from nanopnp.gui.workbench.suites.served import refused
from nanopnp.io.results import (
    DatasetNode,
    GlobalGroup,
    LineGroup,
    ResultsFile,
    RunNode,
    SectionGroup,
    SetNode,
    SweepNode,
)
from nanopnp.io.runs import held_record
from nanopnp.sweep.collect import SweepCollectionError, read_members

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.api.project import Project
    from nanopnp.api.project.results import DatasetResiduals
    from nanopnp.gui.web.chart import Chart
    from nanopnp.gui.workbench.interface import Context


class _AnalysisCharts:
    def __init__(self, read: _AnalysisRead, tree: _AnalysisTree) -> None:
        self._read = read
        self._tree = tree

    def line(self, context: Context, group: str, **_view: str) -> object:
        """Return a line group's plot: each quantity along its cut, a series per run."""
        project = self._read.project(context)
        found = self._read._group(project, context.look, group, LineGroup)
        with refused(project, context.look):
            results = self._read.results(project, context.look)
            cut = next(each for each in results.cuts if each.id == found.cut)
            runs = project.results.runs_of(found.data)
            if not runs:
                raise InvalidValueError(f"The entry {found.data} has no run yet. Run its study.")
            names = _names(runs[0])
            labels = self._read.labels_of(project, context.look, runs)
            pairs = tuple((labels[run], self._read.fields(project, run)) for run in runs)
            chart = stacked(
                tuple(
                    cut_chart(pairs, quantity, cut=cut, names=names, look=context.look)
                    for quantity in found.quantities or ["potential"]
                ),
                label=found.label,
            )
            choosers = self._tree.choosers(project, context.look, results, found)
        scene = scenes.plot(chart, look=context.look, topics=SCENE_TOPICS)
        scene["choosers"] = choosers
        return scene

    def global_(self, context: Context, group: str, **_view: str) -> object:
        """Return a global group's plot: each of its quantities over its sweeps' points and runs.

        A point or a run clicked sets the shown run.
        """
        project = self._read.project(context)
        found = self._read._group(project, context.look, group, GlobalGroup)
        results = self._read.results(project, context.look)
        sweeps: list[GlobalSweep] = []
        runs: list[GlobalRun] = []
        measured: list[GlobalDataset] = []
        lost: list[str] = []
        with refused(project, context.look):
            for entry in found.data:
                node = _entry(results, entry)
                if isinstance(node, SweepNode):
                    folder = project.root / node.sweep
                    try:
                        members = read_members(folder)
                    except SweepCollectionError as error:
                        lost.append(
                            f"{self._read.entry_label(project, context.look, node)} is not "
                            f"drawn. {error}"
                        )
                        continue
                    sweeps.append(
                        GlobalSweep(
                            self._read.entry_label(project, context.look, node),
                            tuple(member.row() for member in members),
                            tuple(
                                None
                                if member.directory is None
                                else _relative(
                                    project, project.runs.member(folder, member.directory)
                                )
                                for member in members
                            ),
                            swept_units(folder),
                        )
                    )
                elif isinstance(node, DatasetNode):
                    try:
                        read = project.results.dataset(entry)
                    except MissingFileError:
                        lost.append(
                            f"The measured file {node.file} is not in the project. Add it again."
                        )
                        continue
                    measured.append(
                        GlobalDataset(
                            self._read.entry_label(project, context.look, node),
                            read.x_key,
                            read.y_key,
                            tuple(float(x) for x in read.x),
                            tuple(float(y) for y in read.y),
                            None if read.error is None else tuple(float(e) for e in read.error),
                        )
                    )
                elif isinstance(node, RunNode | SetNode):
                    held = project.results.runs_of(entry)
                    labels = self._read.labels_of(project, context.look, held)
                    for run in held:
                        record = held_record(run)
                        if record is not None:
                            runs.append(
                                GlobalRun(
                                    labels[run],
                                    record.quantities,
                                    _relative(project, run),
                                )
                            )
            residuals = project.results.residuals(found.id) if found.residuals else ()
            drawn = [
                global_chart(
                    tuple(sweeps),
                    tuple(runs),
                    quantity,
                    look=context.look,
                    label=found.label,
                    datasets=tuple(measured),
                    notes=(
                        *lost,
                        *self._residual_notes(
                            context, project, results, residuals, quantity, sweeps
                        ),
                    ),
                )
                for quantity in found.quantities or ["current_A"]
            ]
            chart = stacked(tuple(each for each, _ in drawn), label=found.label)
            picks = (
                drawn[0][1]
                if len(drawn) == 1
                else {
                    f"{index}-{ident}": keys
                    for index, (_, held) in enumerate(drawn)
                    for ident, keys in held.items()
                }
            )
        scene = scenes.plot(
            chart,
            look=context.look,
            topics=SCENE_TOPICS,
            picks=picks,
            pick=f"{NAME}/picked",
            context={"root": str(project.root)},
        )
        scene["choosers"] = self._tree.choosers(project, context.look, results, found)
        return scene

    def _residual_notes(
        self,
        context: Context,
        project: Project,
        results: ResultsFile,
        residuals: Sequence[DatasetResiduals],
        quantity: str,
        sweeps: Sequence[GlobalSweep],
    ) -> list[str]:
        # Each measured file's residuals against each line of a sweep the plot draws, simulated
        # less measured, in the quantity's display unit: what they are read from, and their sums.
        unit, factor = scenes.display_of(quantity, context.look)
        look = context.look
        notes = []
        for found in residuals:
            node = _entry(results, found.dataset)
            if not isinstance(node, DatasetNode) or node.y.key != quantity:
                continue
            line = self._read.entry_label(project, context.look, _entry(results, found.sweep))
            if found.line:
                own = [sweep for sweep in sweeps if sweep.label == line]
                rows = [row for sweep in own for row in sweep.rows]
                units = own[0].units if own else {}
                line = f"{line}, {group_words(look, found.line, rows, units)}"
            head = f"{self._read.entry_label(project, context.look, node)} against {line}"
            held = found.residuals
            if not held.count:
                notes.append(f"{head}: no measured point is in the simulated range.")
                continue
            chi = "" if held.chi_square is None else f", χ² {look.text(held.chi_square, '')}"
            notes.append(
                f"{head}, simulated minus measured: RMSE {look.text(held.rmse * factor, unit)}, "
                f"MAE {look.text(held.mae * factor, unit)}, largest difference "
                f"{look.text(held.largest * factor, unit)}{chi}. {held.count} "
                f"point{'' if held.count == 1 else 's'} used, {held.left_out} outside the "
                "simulated range."
            )
        return notes

    def section(self, context: Context, group: str, **_view: str) -> object:
        """Return a section group's plot: each quantity over the sections against z, per run.

        Each quantity's average or integral over the sections ``z = z₀`` is a panel; with
        ``current``, a last panel draws the current through nine sections between the membrane's
        faces, each by the indicator form, and says how far each is from the run's.
        """
        project = self._read.project(context)
        found = self._read._group(project, context.look, group, SectionGroup)
        with refused(project, context.look):
            results = self._read.results(project, context.look)
            runs = project.results.runs_of(found.data)
            if not runs:
                raise InvalidValueError(f"The entry {found.data} has no run yet. Run its study.")
            names = _names(runs[0])
            labels = self._read.labels_of(project, context.look, runs)
            pairs = tuple((labels[run], self._read.fields(project, run)) for run in runs)
            charts = [
                section_chart(pairs, quantity, found.measure, look=context.look, names=names)
                for quantity in found.quantities or ["potential"]
            ]
            if found.current:
                charts.append(self._section_currents(project, context.look, runs))
            chart = stacked(tuple(charts), label=found.label)
            choosers = self._tree.choosers(project, context.look, results, found)
        scene = scenes.plot(chart, look=context.look, topics=SCENE_TOPICS)
        scene["choosers"] = choosers
        return scene

    def _section_currents(self, project: Project, look: Look, runs: Sequence[Path]) -> Chart:
        held = []
        notes = []
        labels = self._read.labels_of(project, look, runs)
        for run in runs:
            label = labels[run]
            try:
                currents = project.results.section_currents(run)
            except NanopnpError as error:
                notes.append(f"{label}: no current through its sections. {error}")
                continue
            record = held_record(run)
            departure = None if record is None else currents.departure(record.quantities)
            held.append((label, currents, departure))
        return section_current_chart(tuple(held), look=look, notes=tuple(notes))
