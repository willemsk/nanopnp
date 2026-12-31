"""A map group's scenes: one run, two compared, a revolution, and values at probes."""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path
from typing import TYPE_CHECKING, cast

from nanopnp.core.errors import InvalidValueError, UnknownNameError
from nanopnp.gui.web.analysis import MAP_CELLS, field_title, point_chart, swept_units
from nanopnp.gui.web.plane import DOMAINS
from nanopnp.gui.workbench import scenes
from nanopnp.gui.workbench.interface import Arrays, Look
from nanopnp.gui.workbench.suites.analysis.read import _AnalysisRead
from nanopnp.gui.workbench.suites.analysis.segments import _layered
from nanopnp.gui.workbench.suites.analysis.tree import MAP_TOPICS, SCENE_TOPICS, _AnalysisTree
from nanopnp.gui.workbench.suites.analysis.words import (
    NAME,
    _chosen,
    _entry,
    _names,
    _noted,
    _places,
    _probe_label,
    _titled,
)
from nanopnp.gui.workbench.suites.served import refused
from nanopnp.io.results import (
    ComparisonNode,
    DataNode,
    MapGroup,
    PointGroup,
    Probe,
    RevolutionNode,
    SweepNode,
)
from nanopnp.plot.data import pore_window
from nanopnp.sweep.collect import SweepCollectionError, read_members

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

    from nanopnp.api.project import Project
    from nanopnp.gui.workbench.interface import Context

SIDE_BY_SIDE = (
    "Side by side. Select the group in the tree to open the second run's map beside this one."
)
DIFFERENCES = ("difference", "relative")
"""The views of two runs that draw their difference, whose colours are centred on zero."""


class _AnalysisMaps:
    def __init__(self, read: _AnalysisRead, tree: _AnalysisTree) -> None:
        self._read = read
        self._tree = tree

    def map(self, context: Context, group: str, **view: str) -> Arrays:
        """Return a map group's scene: its quantity over its entry's run, with its layers."""
        project = self._read.project(context)
        found = self._read._group(project, context.look, group, MapGroup)
        with refused(project, context.look):
            node = _entry(self._read.results(project, context.look), found.data)
            if isinstance(node, ComparisonNode):
                if found.view in DIFFERENCES:
                    return self.difference(context, group, **view)
                return self.pair(context, group, **view)
            if isinstance(node, RevolutionNode):
                raise InvalidValueError(
                    f"The group {group} draws a revolution, which its 3D view shows. Select it "
                    "in the tree to open that view."
                )
            runs = project.results.runs_of(found.data)
            if not runs:
                raise InvalidValueError(f"The entry {found.data} has no run yet. Run its study.")
            run = runs[self._read.point_of(project, group, len(runs))]
            fields = self._read.fields(project, run)
            colours = self._colours(project, context.look, found, node, scenes.colours_of(view))
            drawn = scenes.field(
                fields,
                found.quantity,
                look=context.look,
                colours=colours,
                marks=f"{NAME}/marks",
                values=f"{NAME}/value",
                topics=MAP_TOPICS,
                names=_names(run),
            )
            if isinstance(node, SweepNode):
                drawn = _titled(drawn, self._read.label_of(project, context.look, run))
            results = self._read.results(project, context.look)
            choosers = self._tree.choosers(project, context.look, results, found)
        return _chosen(_layered(drawn, ((fields, 1.0),), found, results.cuts), choosers)

    def pair(self, context: Context, group: str, side: str = "", **view: str) -> Arrays:
        """Return a comparison's two runs on one bar: mirrored, or one ``side`` of the two.

        Mirrored, the first run is drawn at negative r beside the second; ``side``, ``first`` or
        ``second``, draws that run alone, as side by side draws each of two maps.
        """
        project = self._read.project(context)
        found = self._read._group(project, context.look, group, MapGroup)
        if side not in ("", "first", "second"):
            raise InvalidValueError(f"A side is first or second, not {side}.")
        with refused(project, context.look):
            results = self._read.results(project, context.look)
            node = _entry(results, found.data)
            if not isinstance(node, ComparisonNode):
                raise InvalidValueError(f"The group {group} does not compare two runs.")
            runs = project.results.runs_of(found.data)
            first, second = (self._read.fields(project, run) for run in runs)
            colours = self._colours(project, context.look, found, node, scenes.colours_of(view))
            names = _names(runs[0])
            alone = not side and found.view == "side_by_side"
            if alone:
                side = "first"
            if side:
                one, other = (first, second) if side == "first" else (second, first)
                drawn = scenes.field(
                    one,
                    found.quantity,
                    look=context.look,
                    window_nm=pore_window(first, second),
                    colours=colours,
                    marks=f"{NAME}/pair_marks",
                    values=f"{NAME}/pair_value",
                    topics=MAP_TOPICS,
                    names=names,
                    others=(other,),
                )
                run = runs[0] if side == "first" else runs[1]
                drawn = _layered(
                    _titled(drawn, self._read.label_of(project, context.look, run)),
                    ((one, 1.0),),
                    found,
                    results.cuts,
                )
                if alone:
                    drawn = _noted(drawn, SIDE_BY_SIDE)
                return _chosen(drawn, self._tree.choosers(project, context.look, results, found))
            drawn = scenes.mirrored(
                first,
                second,
                found.quantity,
                look=context.look,
                colours=colours,
                marks=f"{NAME}/pair_marks",
                values=f"{NAME}/pair_value",
                topics=MAP_TOPICS,
                names=names,
            )
            choosers = self._tree.choosers(project, context.look, results, found)
        return _chosen(
            _layered(drawn, ((first, -1.0), (second, 1.0)), found, results.cuts), choosers
        )

    def difference(self, context: Context, group: str, **view: str) -> Arrays:
        """Return a comparison's second run less its first, with its contours and the outline.

        The group's arrows and streamlines are the first run's, as a saved figure draws them.
        A group whose view is ``relative`` draws the difference over the first's magnitude, in
        percent, divided by its floor where the first is smaller.
        """
        project = self._read.project(context)
        found = self._read._group(project, context.look, group, MapGroup)
        with refused(project, context.look):
            results = self._read.results(project, context.look)
            node = _entry(results, found.data)
            if not isinstance(node, ComparisonNode):
                raise InvalidValueError(f"The group {group} does not compare two runs.")
            runs = project.results.runs_of(found.data)
            first, second = (self._read.fields(project, run) for run in runs)
            drawn = scenes.difference(
                first,
                second,
                found.quantity,
                look=context.look,
                cells=MAP_CELLS,
                colours=self._colours(project, context.look, found, node, scenes.colours_of(view)),
                marks=f"{NAME}/difference_marks",
                values=f"{NAME}/difference_value",
                topics=MAP_TOPICS,
                names=_names(runs[0]),
                relative=found.view == "relative",
                floor=found.relative_floor,
                contours=found.layers.contours,
            )
            labels = self._read.labels_of(project, context.look, runs)
            choosers = self._tree.choosers(project, context.look, results, found)
        drawn = _noted(drawn, f"First: {labels[runs[0]]}. Second: {labels[runs[1]]}.")
        layered = _layered(drawn, ((first, 1.0),), found, results.cuts, of_first=True)
        return _chosen(layered, choosers)

    def revolved(self, context: Context, group: str, **view: str) -> Arrays:
        """Return a map group over a revolution: its quantity revolved about the axis.

        The cut faces are parted by the mesh's materials, each drawn as the group's materials
        say; a material the field does not map is drawn from its own elements, with no value.
        """
        project = self._read.project(context)
        found = self._read._group(project, context.look, group, MapGroup)
        with refused(project, context.look):
            node = _entry(self._read.results(project, context.look), found.data)
            if not isinstance(node, RevolutionNode):
                raise InvalidValueError(f"The group {group} draws no revolution.")
            runs = project.results.runs_of(found.data)
            if not runs:
                raise InvalidValueError(f"The entry {found.data} has no run yet. Run its study.")
            return scenes.revolved(
                self._read.fields(project, runs[0]),
                found.quantity,
                look=context.look,
                colours=self._colours(project, context.look, found, node, scenes.colours_of(view)),
                topics=SCENE_TOPICS,
                names=_names(runs[0]),
                mesh=project.results.mesh(runs[0]),
                looks={**found.materials, scenes.BOUNDARY: found.boundary},
                titles=DOMAINS,
                shown=(found.layers.surface, found.layers.outline),
            )

    def point(self, context: Context, group: str, **_view: str) -> object:
        """Return a point group's plot: its quantity at each of its probes over its sweep's points.

        A field is read where it is located; another name is a definition, evaluated over each
        point by the results' definitions.
        """
        project = self._read.project(context)
        found = self._read._group(project, context.look, group, PointGroup)
        results = self._read.results(project, context.look)
        with refused(project, context.look):
            node = _entry(results, found.data)
            folder = project.root / cast("SweepNode", node).sweep
            try:
                members = [m for m in read_members(folder) if m.directory is not None]
            except SweepCollectionError as error:
                raise InvalidValueError(
                    f"The sweep {node.id} has no points to show: {error}"
                ) from None
            runs = project.results.runs_of(found.data)
            probes = [p for key in found.probes for p in results.probes if p.id == key]
            read = self._at_probes(project, context.look, found, runs, probes)
            unit, factor = read[1]
            values = tuple(
                (
                    _probe_label(probe),
                    tuple(float(at[k]) * factor for at in read[0]),
                )
                for k, probe in enumerate(probes)
            )
            name = field_title(found.quantity, _names(runs[0])) if runs else found.quantity
            chart = point_chart(
                tuple(member.row() for member in members),
                values,
                name,
                unit,
                look=context.look,
                units=swept_units(folder),
                label=found.label,
            )
        scene = scenes.plot(chart, look=context.look, topics=SCENE_TOPICS)
        scene["choosers"] = self._tree.choosers(project, context.look, results, found)
        return scene

    def _at_probes(
        self,
        project: Project,
        look: Look,
        group: PointGroup,
        runs: Sequence[Path],
        probes: Sequence[Probe],
    ) -> tuple[list[np.ndarray], tuple[str, float]]:
        import numpy as np

        r, z = _places(probes)
        try:
            found = [
                self._read.fields(project, run).locate(r, z).read(group.quantity) for run in runs
            ]
        except UnknownNameError:
            values = project.results.values(group.data, group.quantity, r, z) if runs else ()
            return [np.asarray(each, dtype=np.float64) for each in values], ("", 1.0)
        return [np.asarray(each, dtype=np.float64) for each in found], scenes.display_of(
            group.quantity, look
        )

    def _colours(
        self,
        project: Project,
        look: Look,
        group: MapGroup,
        node: DataNode,
        colours: dict[str, scenes.BarColours],
    ) -> dict[str, scenes.BarColours]:
        relative = group.view == "relative"
        unit, factor = scenes.display_of(group.quantity, look)
        # A range typed under another unit goes first, or it would hide the group's own.
        chosen = colours.get("field", scenes.BarColours()).within("%" if relative else unit)
        palette = chosen.palette or group.colour_map
        # A read that sets an end alone names no scale, and leaves the group's.
        kind = chosen.kind or group.scale
        ends = chosen.typed
        if ends is None:
            span = group.range
            if span is None and isinstance(node, SweepNode):
                span = project.results.scale_of(group.data, group.quantity)
            if span is not None:
                # A relative difference's range is a fraction, drawn in percent.
                shown = scenes.PERCENT if relative else factor
                ends = (span[0] * shown, span[1] * shown)
        low, high = (None, None) if ends is None else ends
        return {
            **colours,
            "field": scenes.BarColours(
                palette=palette, kind=kind, low=low, high=high, width=chosen.width
            ),
        }
