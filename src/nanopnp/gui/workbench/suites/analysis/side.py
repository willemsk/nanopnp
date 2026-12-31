"""Analysis's Python side: its state, and its reads and writes by their names."""

from __future__ import annotations

import functools
import threading
from pathlib import Path
from typing import TYPE_CHECKING

from nanopnp.gui.workbench.held import forget_folder
from nanopnp.gui.workbench.interface import Arrays
from nanopnp.gui.workbench.suites.analysis.charts import _AnalysisCharts
from nanopnp.gui.workbench.suites.analysis.forms import _AnalysisForms
from nanopnp.gui.workbench.suites.analysis.maps import _AnalysisMaps
from nanopnp.gui.workbench.suites.analysis.marks import _AnalysisMarks
from nanopnp.gui.workbench.suites.analysis.read import _AnalysisRead
from nanopnp.gui.workbench.suites.analysis.saving import _AnalysisSaving
from nanopnp.gui.workbench.suites.analysis.tree import _AnalysisTree
from nanopnp.gui.workbench.suites.analysis.words import _pythoned
from nanopnp.gui.workbench.suites.analysis.writes import _AnalysisWrites

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.core.plugins import Handler
    from nanopnp.gui.workbench.interface import Context
    from nanopnp.gui.workbench.opened import Opened


class AnalysisSide:
    """Analysis's reads and writes, each over the project ``opened`` holds when it is called.

    The tree's nodes name what the results file holds by its id, and a run or a sweep it does not
    hold by its folder: ``run/<folder>`` and ``sweep/<folder>``.
    """

    def __init__(self, opened: Opened) -> None:
        self.opened = opened
        self.lock = threading.Lock()
        # The runs whose list of deviations is shown, by project folder and run folder: what no
        # file holds and no step takes back.
        self.unfolded: set[tuple[str, str]] = set()
        # The point of its sweep each map group draws, by project folder and group: what the
        # scrubber moves, which no file holds and no step takes back.
        self.scrubbed: dict[tuple[str, str], int] = {}
        # A measured file's columns as each global group's form maps them, by project folder and
        # group: what the next file sent is read by, which no file holds until it is added.
        self.columns: dict[tuple[str, str], dict[str, str]] = {}
        opened.forgets(self._forget)
        self._read = _AnalysisRead(opened, self)
        self._tree = _AnalysisTree(self._read)
        self._maps = _AnalysisMaps(self._read, self._tree)
        self._charts = _AnalysisCharts(self._read, self._tree)
        self._marks = _AnalysisMarks(self._read)
        self._saving = _AnalysisSaving(opened, self._read)
        self._forms = _AnalysisForms(self, self._read)
        self._writes = _AnalysisWrites(opened, self, self._read)

    def _forget(self, root: Path) -> None:
        with self.lock:
            forget_folder((self.unfolded, self.scrubbed, self.columns), root)

    def tools(self, context: Context) -> object:
        """Return Analysis's tools in their order, each with its title and topics."""
        return self._tree.tools(context)

    def tree(self, context: Context) -> object:
        """Return the tree of results: Data, Definitions, Probes and cuts, Quantities, Plot groups.

        The first read once a run reached its quantities writes the tree's defaults.
        """
        return self._tree.tree(context)

    def pane(self, context: Context, item: str, tool: str) -> object:
        """Return the form of ``tool`` for the node ``item``."""
        return self._forms.pane(context, item, tool)

    def map(self, context: Context, group: str, **view: str) -> Arrays:
        """Return a map group's scene: its quantity over its entry's run, with its layers.

        A sweep draws the point the scrubber holds on one scale over every point: the group's
        range, else the lowest and highest nodal value over the sweep's points. Two runs compared
        are drawn as the group's view says: mirrored, the first's side alone, or the difference.
        """
        return self._maps.map(context, group, **view)

    def notebook(self, context: Context, root: str, group: str) -> object:
        """Write a plot group's notebook where none is there, and answer its file.

        The notebook is ``notebooks/<group>.py`` in the project; one written before, as the user
        may since have changed it, is kept as it is. The project's notebook server is started
        where none runs, and this waits for none of it: :meth:`notebook_address` gives the
        address. Answers ``{file}``, relative to the project.
        """
        return self._saving.notebook(context, root, group)

    def notebook_address(self, context: Context, root: str, file: str) -> object:
        """Return where Marimo serves a notebook that :meth:`notebook` answered, without a wait.

        Answers ``{address, refused}``, each None while the project's server starts:
        :data:`NOTEBOOK_TOPIC` names its end. ``refused`` says why it did not start.
        """
        return self._saving.notebook_address(context, root, file)

    def reads(self) -> dict[str, Handler]:
        """Return the reads by the names the page calls them by."""
        return {
            "tools": self._tree.tools,
            "tree": self._tree.tree,
            "pane": self._forms.pane,
            "map": self._tree._dated(_pythoned(self._maps.map)),
            "pair": self._tree._dated(_pythoned(self._maps.pair)),
            "difference": self._tree._dated(_pythoned(self._maps.difference)),
            "revolved": self._tree._dated(self._maps.revolved),
            "point": self._tree._dated(_pythoned(self._maps.point)),
            "line": self._tree._dated(_pythoned(self._charts.line)),
            "global": self._tree._dated(_pythoned(self._charts.global_)),
            "section": self._tree._dated(_pythoned(self._charts.section)),
            "export": self._saving.export,
            "python": self._saving.python,
            "notebook_address": self._saving.notebook_address,
            "marks": self._marks.marks,
            "pair_marks": functools.partial(self._marks.marks, drawn="pair"),
            "difference_marks": functools.partial(self._marks.marks, drawn="difference"),
            "value": self._marks.value,
            "pair_value": functools.partial(self._marks.value, drawn="pair"),
            "difference_value": functools.partial(self._marks.value, drawn="difference"),
            "quantities": self._tree._dated(self._marks.quantities),
            "numbers": self._tree._dated(self._marks.numbers),
            "probes": self._tree._dated(self._marks.probes),
            "cuts": self._tree._dated(self._marks.cuts),
        }

    def writes(self) -> dict[str, Handler]:
        """Return the writes by the names the page calls them by."""
        return {
            "set": self._writes.set,
            "act": self._writes.act,
            "probe": self._writes.probe,
            "cut": self._writes.cut,
            "ends": self._writes.ends,
            "edit": self._writes.edit,
            "show": self._writes.show,
            "compare-runs": self._writes.compare_runs,
            "picked": self._writes.picked,
            "scrub": self._writes.scrub,
            "choose": self._writes.choose,
            "dataset": self._writes.dataset,
            "notebook": self._saving.notebook,
        }
