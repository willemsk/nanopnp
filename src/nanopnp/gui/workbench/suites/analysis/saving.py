"""A plot group's figure, its Python and its notebook."""

from __future__ import annotations

import contextlib
import tempfile
from pathlib import Path, PurePosixPath
from typing import TYPE_CHECKING

from nanopnp.api.project.scripts import opens_runs
from nanopnp.core.errors import InvalidValueError
from nanopnp.gui.workbench.interface import Arrays
from nanopnp.gui.workbench.notebooks import require_marimo
from nanopnp.gui.workbench.suites.analysis.read import _AnalysisRead
from nanopnp.gui.workbench.suites.analysis.words import _entry, _plot_group, _scripted_group
from nanopnp.gui.workbench.suites.served import project_of, refused
from nanopnp.io.project import NOTEBOOKS_FOLDER
from nanopnp.io.results import MapGroup, PlotGroup, ResultsFile, SweepNode

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.api.project import Project
    from nanopnp.gui.workbench.interface import Context
    from nanopnp.gui.workbench.opened import Opened

NOTEBOOK_TOPIC = "analysis:notebook"
"""The topic named once a notebook server that was starting stands, or did not start."""


class _AnalysisSaving:
    def __init__(self, opened: Opened, read: _AnalysisRead) -> None:
        self.opened = opened
        self._read = read

    def export(self, context: Context, group: str, kind: str = "figure", **_view: str) -> Arrays:
        """Return a plot group saved as its figure or as its data: one file, as bytes.

        ``kind`` is ``figure``, drawn by the plotting library as the group's ``export`` says, a
        positive value in the colour that the setting *Charge colours* gives it, or
        ``data``, its numbers in SI; the array ``file`` holds the file's bytes and the head its
        ``name``. A map over a sweep saves the point the scrubber holds.
        """
        import numpy as np

        project = self._read.project(context)
        if kind not in ("figure", "data"):
            raise InvalidValueError(f"A plot group is saved as its figure or its data, not {kind}.")
        results = self._read.results(project, context.look)
        found = _plot_group(results, group)
        with refused(project, context.look):
            point = self._saved_point(project, results, found)
            with tempfile.TemporaryDirectory(prefix="nanopnp-export-") as folder:
                if kind == "figure":
                    path = Path(folder) / f"{group}.{found.export.figure}"
                    project.results.export_figure(
                        group, path, point=point, positive=context.look.positive
                    )
                else:
                    plotted = "npz" if isinstance(found, MapGroup) else "csv"
                    path = Path(folder) / f"{group}.{found.export.data or plotted}"
                    project.results.export_data(group, path, point=point)
                held = np.frombuffer(path.read_bytes(), dtype=np.uint8).copy()
        return Arrays(head={"name": path.name, "kind": kind}, arrays={"file": held})

    def _saved_point(self, project: Project, results: ResultsFile, group: PlotGroup) -> int:
        # The point of its sweep a map saves, its script reads and its notebook opens: the
        # scrubber's; a group of another kind draws every point.
        node = _entry(results, group.data) if isinstance(group, MapGroup) else None
        if not isinstance(node, SweepNode):
            return 0
        return self._read.point_of(project, group.id, len(project.results.runs_of(node.id)))

    def python(self, context: Context, group: str, **_view: str) -> object:
        """Return a plot group's script, which *Copy Python* copies, and the name of its group.

        The script reads the group by its id and saves its figure; a map over a sweep reads the
        point the scrubber holds. A group over a revolution is refused, as :meth:`notebook`
        refuses it: a script draws the flat map, not what its view shows.
        """
        project = self._read.project(context)
        results = self._read.results(project, context.look)
        found = _scripted_group(results, group)
        with refused(project, context.look):
            point = self._saved_point(project, results, found)
            script = project.results.script(group, point=point, positive=context.look.positive)
        return {
            "script": script,
            "name": self._read.group_label(project, context.look, results, found),
        }

    def notebook(self, context: Context, root: str, group: str) -> object:
        """Write a plot group's notebook where none is there, and answer its file."""
        project = project_of(context, root)
        results = self._read.results(project, context.look)
        found = _scripted_group(results, group)
        # Refused before anything is written: without Marimo the notebook would not open.
        require_marimo()
        path = project.root / NOTEBOOKS_FOLDER / f"{found.id}.py"
        if opens_runs(path):
            raise InvalidValueError(
                f"{NOTEBOOKS_FOLDER}/{path.name} is a notebook of chosen runs and not of this plot "
                "group. Give that file another name, then open the plot group again."
            )
        if not path.exists():
            with refused(project, context.look):
                text = project.results.notebook(
                    group,
                    point=self._saved_point(project, results, found),
                    positive=context.look.positive,
                )
            path.parent.mkdir(exist_ok=True)
            # Made exclusively, so that a notebook written meanwhile by another hand is kept.
            with contextlib.suppress(FileExistsError), path.open("x", encoding="utf-8") as file:
                file.write(text)
        key = (NOTEBOOK_TOPIC, project.root)
        self.opened.notebooks.start(
            project.root, lambda: self.opened.later(key, 0.0, lambda: (NOTEBOOK_TOPIC,))
        )
        return {"file": path.relative_to(project.root).as_posix()}

    def notebook_address(self, context: Context, root: str, file: str) -> object:
        """Return where Marimo serves a notebook, or why it does not, without a wait."""
        project = project_of(context, root)
        address, why = self.opened.notebooks.address(project.root, PurePosixPath(file).name)
        return {"address": address, "refused": why}
