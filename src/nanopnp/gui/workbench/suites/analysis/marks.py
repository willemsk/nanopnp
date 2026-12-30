"""The marks and values of a map, and the tables of quantities, probes and cuts."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from nanopnp.api.results import RunData, quantity_differences
from nanopnp.core.errors import InvalidValueError, NanopnpError
from nanopnp.core.quantities import ion_label
from nanopnp.gui.web.analysis import (
    MAP_CELLS,
    cut_extremes,
    field_title,
    probe_quantities,
    recorded_name,
    row_name,
    swept_in,
)
from nanopnp.gui.web.numbers import MINUS, typeset
from nanopnp.gui.workbench import scenes
from nanopnp.gui.workbench.interface import Look
from nanopnp.gui.workbench.suites.analysis.read import _AnalysisRead
from nanopnp.gui.workbench.suites.analysis.tree import MAP_TOPICS, NO_RUN, SCENE_TOPICS
from nanopnp.gui.workbench.suites.analysis.words import (
    NAME,
    PERCENT,
    _cut_label,
    _Drawn,
    _entry,
    _halved,
    _headed,
    _in_unit,
    _in_unit_apart,
    _names,
    _number,
    _places,
    _probe_label,
)
from nanopnp.gui.workbench.suites.served import point_nm, refused, to_run
from nanopnp.io.results import ComparisonNode, MapGroup, ResultsFile
from nanopnp.io.runs import held_record
from nanopnp.plot.data import qoi_rows
from nanopnp.post.sections import section_values

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

    from nanopnp.api.project import Project
    from nanopnp.gui.workbench.interface import Context
    from nanopnp.post.fields import SolutionFields

NO_VALUE = "no value here"
NO_PROBE = "No probe yet. Place one on a map, or add one under Probes and cuts."
NO_CUT = "No cut yet. Place one on a map."
NO_PAIR = "No two runs are compared yet. Choose Compare with shown in a run's menu."
NONE_IN_COMMON = "The two runs record no number in common."
type _Half = tuple[float, list[float | None]]
"""One half of a map: the sign of r it is drawn at, and its values at the points asked."""


def _held_number(text: str) -> float | None:
    # What a quantity's text holds, by which its column sorts and aligns; None for a word.
    try:
        return float(text)
    except ValueError:
        return None


class _AnalysisMarks:
    def __init__(self, read: _AnalysisRead) -> None:
        self._read = read

    def marks(
        self,
        context: Context,
        group: str = "",
        side: str = "",
        *,
        drawn: _Drawn = "map",
        **_view: str,
    ) -> object:
        """Return a map's marks: the file's probes, each with the map's value there, and cuts.

        A probe reads what the map draws at its place: the run it shows, a sweep's point the
        scrubber holds, the ``side`` of a pair, or the difference. A mirrored map marks it on
        both halves, each with its own run's value (WB-63), and once on the axis, with both.
        ``drawn`` is the read whose scene names these marks: an open map keeps its drawing after
        its group's view is set, until its views are opened again.

        A cut along r or z is a mark the map moves, one along z marked on both halves of a
        mirrored map; the file's last cut between two points has its ends as the map's two
        grips, its line the scene's layer ``cut/<id>``.
        """
        project = self._read.project(context)
        results = self._read.results(project, context.look)
        found = next((each for each in results.plot_groups if each.id == group), None)
        halves: list[_Half] = []
        unit = ""
        if isinstance(found, MapGroup) and results.probes:
            try:
                places = _places(results.probes)
                halves, unit = self._drawn_at(
                    project, context.look, results, found, side, drawn, places
                )
            except NanopnpError:
                halves = []
        halves = halves or [(1.0, [None] * len(results.probes))]

        def said(value: float | None) -> str:
            return NO_VALUE if value is None else context.look.text(value, unit)

        probes: list[dict[str, object]] = []
        for k, probe in enumerate(results.probes):
            read = [(sign, values[k]) for sign, values in halves]
            texts = [said(value) for _, value in read]
            if len(read) > 1 and probe.r_nm == 0.0:
                # The halves meet on the axis: one mark says each run's value, the left's first.
                read, texts = read[-1:], [f"{texts[0]} on the left, {texts[1]} on the right"]
            probes += [
                {
                    "r_nm": sign * probe.r_nm,
                    "z_nm": probe.z_nm,
                    "value": value,
                    "text": f"{_probe_label(probe)}: {text}",
                }
                for (sign, value), text in zip(read, texts, strict=True)
            ]
        halved = isinstance(found, MapGroup) and _halved(results, found, side, drawn)
        cuts = [
            {
                "id": cut.id,
                "axis": cut.axis,
                "at_nm": cut.at_nm,
                "text": _cut_label(cut),
                "mirrored": halved and cut.axis == "r",
            }
            for cut in results.cuts
            if cut.axis != "points"
        ]
        writes = {"probe": f"{NAME}/probe", "cut": f"{NAME}/cut"}
        held = {"root": str(project.root), "group": group}
        if halved:
            held["halves"] = "both"
        ends = next((cut for cut in reversed(results.cuts) if cut.ends_nm is not None), None)
        if ends is not None and ends.ends_nm is not None:
            writes["vertex"] = f"{NAME}/ends"
            held["cut"] = ends.id
        return scenes.marks(
            probes=probes,
            cuts=cuts,
            vertices=None if ends is None or ends.ends_nm is None else list(ends.ends_nm),
            closed=False,
            outline=None if ends is None else f"cut/{ends.id}",
            writes=writes,
            topics=list(MAP_TOPICS),
            context=held,
        )

    def value(
        self,
        context: Context,
        group: str,
        r_nm: object,
        z_nm: object,
        side: str = "",
        *,
        drawn: _Drawn = "map",
        **_view: str,
    ) -> object:
        """Return the value a map draws under the pointer, said with its unit.

        It is the solved field's own at the point, of what the map draws there, as :meth:`marks`
        reads a probe: the run or the sweep's point shown, a mirrored map's first run at r < 0
        and its second elsewhere, or the difference. A point outside the field's domain, or
        outside either fluid of a difference, holds no value.
        """
        import numpy as np

        r, z = point_nm(r_nm, z_nm)
        project = self._read.project(context)
        results = self._read.results(project, context.look)
        found = self._read._group(project, context.look, group, MapGroup)
        half = None
        if r < 0.0:
            if not _halved(results, found, side, drawn):
                return scenes.hovered(None, NO_VALUE)
            half, r = -1.0, -r
        elif _halved(results, found, side, drawn):
            half = 1.0
        place = np.array([r]), np.array([z])
        with refused(project, context.look):
            halves, unit = self._drawn_at(
                project, context.look, results, found, side, drawn, place, half
            )
        value = halves[0][1][0] if halves else None
        if value is None:
            return scenes.hovered(None, NO_VALUE)
        return scenes.hovered(value, context.look.text(value, unit))

    def _drawn_at(
        self,
        project: Project,
        look: Look,
        results: ResultsFile,
        group: MapGroup,
        side: str,
        drawn: _Drawn,
        places: tuple[np.ndarray, np.ndarray],
        half: float | None = None,
    ) -> tuple[list[_Half], str]:
        # Each half the read ``drawn`` draws of a map group, or the one ``half`` of a mirrored
        # map, with its values at the points ``places`` in (r, z), and their unit.
        runs = project.results.runs_of(group.data)
        if not runs:
            return [], ""
        unit, factor = scenes.display_of(group.quantity, look)

        def read(run: Path) -> list[float | None]:
            return self._values_at(self._read.fields(project, run), group.quantity, places, factor)

        if drawn == "map" or not isinstance(_entry(results, group.data), ComparisonNode):
            return [(1.0, read(runs[self._read.point_of(project, group.id, len(runs))]))], unit
        if drawn == "difference":
            first, second = (self._read.fields(project, run) for run in runs)
            values, unit = scenes.difference_at(
                first,
                second,
                group.quantity,
                *places,
                look=look,
                cells=MAP_CELLS,
                relative=group.view == "relative",
                floor=group.relative_floor,
            )
            return [(1.0, [_number(float(value)) for value in values])], unit
        if not _halved(results, group, side, drawn):
            return [(1.0, read(runs[1] if side == "second" else runs[0]))], unit
        signs = ((-1.0, runs[0]), (1.0, runs[1]))
        return [(sign, read(run)) for sign, run in signs if half in (None, sign)], unit

    @staticmethod
    def _values_at(
        fields: SolutionFields,
        quantity: str,
        places: tuple[np.ndarray, np.ndarray],
        factor: float,
    ) -> list[float | None]:
        import numpy as np

        read = fields.locate(*places).read(quantity)
        return [_number(float(value) * factor) for value in np.asarray(read)]

    def quantities(self, context: Context, **_view: str) -> object:
        """Return the shown run's recorded quantities in the results file's order, as a table."""
        project = self._read.project(context)
        results = self._read.results(project, context.look)
        runs = self._read._shown_runs(project)
        record = held_record(runs[0]) if runs else None
        if record is None:
            return scenes.table(
                "Quantities",
                ("Quantity", "Value", "Unit"),
                [],
                notes=[NO_RUN],
                topics=SCENE_TOPICS,
                leads_to=to_run(project),
            )
        rows = [
            (row_name(row["quantity"]), row["value"], row["unit"])
            for key in results.quantities
            if key in record.quantities
            for row in qoi_rows({key: record.quantities[key]}, zeros=True)
        ]
        return scenes.table(
            f"Quantities, {self._read.label_of(project, context.look, runs[0])}",
            ("Quantity", "Value", "Unit"),
            [(name, typeset(value), unit) for name, value, unit in rows],
            values=[(None, _held_number(value), None) for _, value, _ in rows],
            notes=[] if rows else ["The shown run records none of the quantities listed."],
            topics=SCENE_TOPICS,
        )

    def numbers(self, context: Context, data: str = "", **_view: str) -> object:
        """Return the numbers that two runs compared both record and that differ, as a table.

        ``data`` names the comparison's entry. Each row holds the first run's value, the
        second's, the second less the first, and that difference's share of the first's size.
        """
        project = self._read.project(context)
        look = context.look
        heads = ("Quantity", "First", "Second", "Difference", "Unit", "Share of first (%)")
        if not data:
            return scenes.table("Numbers", heads, [], notes=[NO_PAIR], topics=SCENE_TOPICS)
        node = _entry(self._read.results(project, look), data)
        if not isinstance(node, ComparisonNode):
            raise InvalidValueError(f"{data} compares no two runs.")
        one, two = (RunData.open(project.root / each) for each in node.runs)
        common = quantity_differences(one, two)
        rows, values = [], []
        for found in common:
            if found.first == found.second:
                continue
            # A species' current reads in a current's unit.
            key, _, species = found.key.partition(".")
            shown = "current_A" if key == "currents_A" else key
            sizes = (found.first, found.second, found.difference)
            # A count is a whole number in the records and a float in their difference.
            counted = all(isinstance(run.record.quantities.get(key), int) for run in (one, two))
            read = [int(size) for size in sizes] if counted else sizes
            first, second, unit = _in_unit_apart(look, shown, read[0], read[1], recorded=True)
            difference, _ = _in_unit(look, shown, read[2], signed=True, recorded=True)
            share = None if found.share is None else found.share * PERCENT
            said = "the first is zero" if share is None else f"{share:+.3g}".replace("-", MINUS)
            name = f"{ion_label(species)} current" if species else recorded_name(key)
            rows.append((name, first, second, difference, unit, said))
            _, factor = swept_in(look, shown, {})
            values.append((None, *(size * factor for size in sizes), None, share))
        none = "The two runs' numbers are equal." if common else NONE_IN_COMMON
        return scenes.table(
            f"Numbers, {self._read.entry_label(project, look, node)}",
            heads,
            rows,
            values=values,
            notes=[] if rows else [none],
            topics=SCENE_TOPICS,
        )

    def probes(self, context: Context, **_view: str) -> object:
        """Return each probe's place and the shown run's fields there, as a table.

        The fields are the potential and each ion's concentration, in their display units; a
        probe outside the fluid has no concentration there. Each row's r and z are edited in
        place, the text typed sent to :meth:`edit` with the row's key, ``probe/<id>``.
        """
        project = self._read.project(context)
        results = self._read.results(project, context.look)
        head = ("Probe", "r (nm)", "z (nm)")
        runs = self._read._shown_runs(project)
        if not runs:
            return scenes.table(
                "Probes",
                head,
                [],
                notes=[NO_RUN],
                topics=SCENE_TOPICS,
                leads_to=to_run(project),
            )
        fields = self._read.fields(project, runs[0])
        held = probe_quantities(fields)
        names = _names(runs[0])
        columns = (*head, *(_headed(context.look, key, names) for key in held))
        places = _places(results.probes)
        reads = [
            self._values_at(fields, key, places, scenes.display_of(key, context.look)[1])
            for key in held
        ]
        values: list[list[float | None]] = [
            [None, probe.r_nm, probe.z_nm, *(read[k] for read in reads)]
            for k, probe in enumerate(results.probes)
        ]
        look = context.look
        rows = [
            [
                probe.label or probe.id,
                *(look.text(value, "", exact=True) for value in row[1:3]),
                *(look.text(value, "") for value in row[3:]),
            ]
            for probe, row in zip(results.probes, values, strict=True)
        ]
        return scenes.table(
            f"Probes, {self._read.label_of(project, context.look, runs[0])}",
            columns,
            rows,
            notes=[] if rows else [NO_PROBE],
            topics=SCENE_TOPICS,
            values=values,
            keys=[f"probe/{probe.id}" for probe in results.probes],
            edits=[[None, "r_nm", "z_nm", *(None for _ in held)] for _ in results.probes],
            edit=f"{NAME}/edit",
            context={"root": str(project.root)},
        )

    def cuts(self, context: Context, **_view: str) -> object:
        """Return the lowest and highest of the shown run's fields along each cut, as a table.

        The fields are the potential and each ion's concentration, in their display units, each
        row's place the z or the r along the cut; a cut's rows stand under its name. A cut along
        r at a fixed z is a section, and its row gives the field's average over it and what
        that average is taken over: the electrolyte alone, or the solids it crosses as well.
        """
        import numpy as np

        project = self._read.project(context)
        results = self._read.results(project, context.look)
        columns = (
            "Quantity",
            "Lowest",
            "Lowest at (nm)",
            "Highest",
            "Highest at (nm)",
            "Section average",
            "Averaged over",
            "Unit",
        )
        runs = self._read._shown_runs(project)
        if not runs:
            return scenes.table(
                "Cut values",
                columns,
                [],
                notes=[NO_RUN],
                topics=SCENE_TOPICS,
                leads_to=to_run(project),
            )
        fields = self._read.fields(project, runs[0])
        names = _names(runs[0])
        look = context.look
        rows: list[list[str]] = []
        values: list[list[float | None]] = []
        groups: list[str | None] = []
        for cut in results.cuts:
            for key in probe_quantities(fields):
                unit, factor = scenes.display_of(key, context.look)
                low, high = cut_extremes(fields, key, cut.axis, cut.at_nm, cut.ends_nm)
                average, over = None, ""
                if cut.axis == "z" and cut.at_nm is not None:
                    found = section_values(fields, key, np.array([cut.at_nm]))
                    average = _number(float(found.average[0]) * factor)
                    if average is not None:
                        over = "electrolyte and solids" if found.solids[0] else "electrolyte"
                numbers = [
                    None,
                    None if low is None else low[1] * factor,
                    None if low is None else low[0],
                    None if high is None else high[1] * factor,
                    None if high is None else high[0],
                    average,
                    None,
                    None,
                ]
                values.append(numbers)
                rows.append(
                    [
                        field_title(key, names),
                        *(look.text(number, "") for number in numbers[1:6]),
                        over,
                        unit,
                    ]
                )
                groups.append(_cut_label(cut))
        return scenes.table(
            f"Cut values, {self._read.label_of(project, context.look, runs[0])}",
            columns,
            rows,
            notes=[] if rows else [NO_CUT],
            topics=SCENE_TOPICS,
            groups=groups,
            values=values,
        )
