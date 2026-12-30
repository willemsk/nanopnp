"""The tree of results, its tools, and what makes a view's runs out of date."""

from __future__ import annotations

import functools
from collections.abc import Callable, Collection, Mapping, Sequence
from pathlib import Path
from typing import TYPE_CHECKING, Any

from nanopnp.api.project.results import SHOWN
from nanopnp.core.errors import NanopnpError
from nanopnp.gui.web.analysis import recorded_name
from nanopnp.gui.web.study import record_of
from nanopnp.gui.workbench import scenes
from nanopnp.gui.workbench.forms import Action, FormNote, ToolEntry
from nanopnp.gui.workbench.interface import Arrays, Look
from nanopnp.gui.workbench.outdated import STALE_TOPIC
from nanopnp.gui.workbench.suites.analysis.read import _AnalysisRead
from nanopnp.gui.workbench.suites.analysis.sets import TWO_RUNS
from nanopnp.gui.workbench.suites.analysis.words import (
    NAME,
    TOOLS,
    _cut_label,
    _delete,
    _deviation_mark,
    _draws,
    _entry,
    _moves,
    _node,
    _parts,
    _plot_group,
    _points,
    _probe_label,
    _relative,
    _Run,
    _sweep_actions,
    _sweep_study,
    _sweep_words,
    node_id,
)
from nanopnp.gui.workbench.suites.served import refused, to_study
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
    RunNode,
    SectionGroup,
    SetNode,
    SweepNode,
)

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.api.project import Project
    from nanopnp.gui.workbench.interface import Context

TOPIC = "analysis:results"
"""The topic a write of the results file names: the tree, forms and views read again on it."""

SCENE_TOPICS = (TOPIC, "frame:queue", "frame:store", STALE_TOPIC)
"""The topics on which Analysis's tree, forms and views read again: a run ended, the store was
cleaned, or a run came to be out of date, too."""

SCRUB_TOPIC = "analysis:scrub"
"""The topic the scrubber's write names: the point of a sweep a map draws moved."""

MAP_TOPICS = (*SCENE_TOPICS, SCRUB_TOPIC)
"""The topics on which a map reads again: the scrubber's too."""

NO_RUN = "Run a study to see its results here."


class _AnalysisTree:
    def __init__(self, read: _AnalysisRead) -> None:
        self._read = read

    def tools(self, context: Context) -> object:
        """Return Analysis's tools in their order, each with its title and topics."""
        return [
            ToolEntry(id=f"{NAME}:{noun}", title=title, topics=list(MAP_TOPICS)).model_dump(
                mode="json"
            )
            for noun, title in TOOLS.items()
        ]

    def tree(self, context: Context) -> object:
        """Return the tree of results by its branches, writing its defaults where it has none."""
        project = self._read.project(context)
        with refused(project, context.look):
            project.results.defaults()
        results = self._read.results(project, context.look)
        branches = [
            {
                "id": "data",
                "title": "Data",
                "nodes": self._data_nodes(project, results, context.look, marked=True),
            },
            {
                "id": "definitions",
                "title": "Definitions",
                "nodes": [
                    _node("definitions", name, name, "definition", actions=[_delete()])
                    for name in results.definitions.own
                ],
                "add": Action(id="add", label="Add definition").model_dump(mode="json"),
            },
            {
                "id": "marks",
                "title": "Probes and cuts",
                "nodes": [
                    _node(
                        "marks",
                        f"probe/{probe.id}",
                        _probe_label(probe),
                        "probe",
                        actions=[_delete()],
                    )
                    for probe in results.probes
                ]
                + [
                    _node("marks", f"cut/{cut.id}", _cut_label(cut), "cut", actions=[_delete()])
                    for cut in results.cuts
                ],
                "add": Action(id="add", label="Add probe").model_dump(mode="json"),
            },
            {
                "id": "quantities",
                "title": "Quantities",
                "nodes": [
                    _node(
                        "quantities",
                        key,
                        recorded_name(key),
                        "quantity",
                        actions=_moves(results.quantities, key),
                    )
                    for key in results.quantities
                ],
            },
            {
                "id": "groups",
                "title": "Plot groups",
                "nodes": [
                    {
                        **_node(
                            "groups",
                            f"{group.kind}/{group.id}",
                            self._read.group_label(project, context.look, results, group),
                            group.kind,
                            actions=[_delete()],
                        ),
                        "draws": _draws(results, group),
                    }
                    for group in results.plot_groups
                ],
                "add": Action(id="add", label="Add map").model_dump(mode="json"),
            },
        ]
        studies = project.items("study")
        empty = FormNote(
            id="no-run",
            tone="info",
            title="No results yet",
            lines=[NO_RUN],
            actions=[
                Action(id="runs", label="Open Runs") if studies else to_study(project),
            ],
        )
        found: dict[str, Any] = {
            "branches": branches,
            "empty": empty.model_dump(mode="json", exclude_none=True),
        }
        if results.plot_groups:
            first = branches[-1]["nodes"][0]  # type: ignore[index]
            closed = FormNote(
                id="closed",
                tone="info",
                title="No plot open",
                actions=[
                    Action(
                        id="open-first",
                        label=f"Open {first['label']}",
                        command="app:show-item",
                        args={"item": first["id"]},
                    )
                ],
            )
            found["closed"] = closed.model_dump(mode="json", exclude_none=True)
        return found

    def _data_nodes(
        self, project: Project, results: ResultsFile, look: Look, *, marked: bool
    ) -> list[dict[str, Any]]:
        # Shown run first; then each study with its runs, newest first, and its sweeps with their
        # points; then what belongs to no study: the comparisons and the revolutions.
        runs = self._read.runs(project, look)
        # Each run out of date marked, where the tree asks: a chooser lists the names alone.
        old = {} if not marked else self._read._stale(project, [run.folder for run in runs], look)
        nodes = [
            self._entry_node(project, look, node, runs, old)
            for node in results.data
            if node.id == SHOWN
        ]
        entries = [node for node in results.data if node.id != SHOWN]
        named: dict[Path, list[RunNode]] = {}
        following: dict[str, list[RunNode]] = {}
        swept: dict[Path, list[SweepNode]] = {}
        for node in entries:
            if isinstance(node, RunNode) and node.run is not None:
                named.setdefault((project.root / node.run).resolve(), []).append(node)
            elif isinstance(node, RunNode) and node.study is not None:
                following.setdefault(node.study, []).append(node)
            elif isinstance(node, SweepNode):
                swept.setdefault((project.root / node.sweep).resolve(), []).append(node)
        placed: set[str] = set()
        own = {node_id("data", node.id) for node in entries if node.label}

        def entry(node: DataNode) -> dict[str, Any]:
            placed.add(node.id)
            return self._entry_node(project, look, node, runs, old)

        listed = [
            (study, f"Study {study}", project.runs.sweeps(study))
            for study in project.items("study")
        ]
        listed += [
            (gone.name, f"Study {gone.name}, deleted", gone.sweeps)
            for gone in project.runs.deleted(read=record_of)
        ]
        for study, title, sweeps in listed:
            held = [entry(node) for node in following.get(study, [])]
            for run in runs:
                if run.point or run.study != study:
                    continue
                saved = named.get(run.folder.resolve())
                held += (
                    [entry(node) for node in saved]
                    if saved
                    else [self._run_node(project, run, old)]
                )
            for sweep in sweeps:
                saved_sweeps = swept.get(sweep.resolve())
                if saved_sweeps:
                    held += [entry(node) for node in saved_sweeps]
                    continue
                held.append(
                    _node(
                        "data",
                        f"sweep/{_relative(project, sweep)}",
                        _sweep_words(look, study, sweep),
                        "sweep",
                        actions=_sweep_actions(),
                        nodes=[
                            self._run_node(project, p, old)
                            for p in _points(project, look, study, sweep)
                        ],
                    )
                )
            if held:
                if marked:  # A chooser draws no study's row over its entries.
                    _leave_out(f"{study}, ", held, own)
                nodes.append(_node("data", f"study/{study}", title, "data", tool=None, nodes=held))
        # Run entries of a sweep's point, of a lost run or following the project's newest, then
        # the comparisons, the sets, the revolutions and the measured files.
        order = {"run": 0, "sweep": 1, "comparison": 2, "set": 3, "revolution": 4, "dataset": 5}
        rest = sorted(
            (node for node in entries if node.id not in placed), key=lambda n: order[n.kind]
        )
        nodes += [self._entry_node(project, look, node, runs, old) for node in rest]
        return nodes

    def _run_node(self, project: Project, run: _Run, old: Mapping[Path, str]) -> dict[str, Any]:
        mark, word, count = _deviation_mark(project, run.folder)
        return _node(
            "data",
            f"run/{_relative(project, run.folder)}",
            run.label,
            "run",
            mark=mark,
            word=word,
            count=count,
            stale=old.get(run.folder),
            actions=[
                Action(id="show", label="Show"),
                Action(id="compare", label="Compare with shown"),
                Action(id="overlay", label="Overlay on shown"),
                Action(id="map", label="Plot map"),
                Action(id="line", label="Plot along axis"),
                Action(id="section", label="Plot over sections"),
                Action(id="revolve", label="Turn in 3D"),
            ],
        )

    def _entry_node(
        self,
        project: Project,
        look: Look,
        node: DataNode,
        runs: list[_Run],
        old: Mapping[Path, str],
    ) -> dict[str, Any]:
        label = self._read.entry_label(project, look, node)
        actions: list[Action] = []
        mark: str | None = None
        word: str | None = None
        count: int | None = None
        stale: str | None = None
        children: list[dict[str, Any]] = []
        if isinstance(node, RunNode):
            if node.id == SHOWN:
                label = f"Shown: {label}"
                if node.run is not None:
                    actions.append(Action(id="follow", label="Follow newest"))
            else:
                actions.append(Action(id="show", label="Show"))
                actions.append(Action(id="compare", label="Compare with shown"))
                actions.append(Action(id="overlay", label="Overlay on shown"))
            actions += [
                Action(id="map", label="Plot map"),
                Action(id="line", label="Plot along axis"),
                Action(id="section", label="Plot over sections"),
                Action(id="revolve", label="Turn in 3D"),
            ]
            try:
                read = project.results.runs_of(node.id)
            except NanopnpError:
                read = ()
            if read:
                mark, word, count = _deviation_mark(project, read[0])
                stale = old.get(read[0])
        elif isinstance(node, SweepNode):
            actions += _sweep_actions()
            points = _points(project, look, "", project.root / node.sweep)
            members = {run.folder.resolve() for run in points}
            children = [
                self._run_node(project, run, old)
                for run in runs
                if run.point and run.folder.resolve() in members
            ]
        elif isinstance(node, ComparisonNode):
            actions.append(Action(id="map", label="Plot map"))
            actions.append(Action(id="section", label="Plot over sections"))
        elif isinstance(node, SetNode):
            actions.append(Action(id="line", label="Plot along axis"))
            actions.append(Action(id="section", label="Plot over sections"))
            actions.append(Action(id="global", label="Plot current against bias"))
        elif isinstance(node, DatasetNode):
            actions.append(Action(id="global", label="Plot measured points"))
        if node.id != SHOWN:
            actions.append(_delete())
        found = _node(
            "data",
            node.id,
            label,
            node.kind,
            mark=mark,
            word=word,
            count=count,
            stale=stale,
            actions=actions,
            nodes=children,
        )
        # Two runs compared open the table of their numbers.
        return {**found, "draws": "numbers"} if isinstance(node, ComparisonNode) else found

    def _stale_line(self, project: Project, runs: Sequence[Path], look: Look) -> str | None:
        # The one line over what draws the runs: the first of them out of date, and why.
        old = self._read._stale(project, runs, look)
        first = next((run for run in runs if run in old), None)
        if first is None:
            return None
        if len(runs) == 1:
            return f"Out of date. {old[first]}"
        if len(old) == len(runs):
            counted = "Both runs" if len(runs) == 2 else f"All {len(runs)} runs"
        else:
            counted = f"{len(old)} of the {len(runs)} runs"
        verb = "is" if len(old) == 1 else "are"
        named = (
            "" if len(old) == len(runs) else f", first {self._read.label_of(project, look, first)}"
        )
        return f"{counted} drawn {verb} out of date{named}. {old[first]}"

    def _drawn_runs(
        self, project: Project, look: Look, group: str, view: Mapping[str, str]
    ) -> list[Path]:
        # The runs a view's read draws: a group's, one side's alone of two, the point of a sweep a
        # map holds; the shown run where the view is no group's.
        if not group and view.get("data"):
            return list(dict.fromkeys(project.results.runs_of(view["data"])))
        if not group:
            return list(self._read._shown_runs(project))
        held = _plot_group(self._read.results(project, look), group)
        entries = held.data if isinstance(held, GlobalGroup) else [held.data]
        runs = [run for entry in entries for run in project.results.runs_of(entry)]
        if isinstance(held, MapGroup) and runs:
            node = _entry(self._read.results(project, look), held.data)
            if isinstance(node, SweepNode):
                return [runs[self._read.point_of(project, group, len(runs))]]
            side = view.get("side", "") or ("first" if held.view == "side_by_side" else "")
            if isinstance(node, ComparisonNode) and side:
                return runs[:1] if side == "first" else runs[1:]
        return list(dict.fromkeys(runs))

    def _dated(self, read: Callable[..., Any]) -> Callable[..., Any]:
        # A view's read whose scene says over it what makes the runs it draws out of date.
        @functools.wraps(read)
        def scene(context: Context, group: str = "", **view: str) -> object:
            drawn = read(context, group, **view) if group else read(context, **view)
            project = self._read.project(context)
            try:
                line = self._stale_line(
                    project, self._drawn_runs(project, context.look, group, view), context.look
                )
            except NanopnpError:
                return drawn
            if isinstance(drawn, Arrays):
                return Arrays(head={**drawn.head, "stale": line}, arrays=drawn.arrays)
            return {**drawn, "stale": line} if isinstance(drawn, dict) else drawn

        return scene

    def choosers(
        self, project: Project, look: Look, results: ResultsFile, group: PlotGroup
    ) -> list[Any]:
        """Return the choices a group's views draw in their strips.

        Each map, line, section and point group chooses its data entry, listed as *Data* lists
        it: a map or a line the shown run, each study's runs and sweeps, the comparisons, sets
        and revolutions; a section group no revolution; a point group the sweeps; a ``global``
        group checks each of its sweeps, runs, sets and measured files. A map
        over a sweep chooses the point the scrubber holds, and one over two runs compared how it
        draws them.
        """
        root = str(project.root)
        if isinstance(group, GlobalGroup):
            # Its sweeps and runs, each checked or not, as its form lists them.
            return [
                scenes.chooser(
                    "data",
                    "Data",
                    "",
                    [
                        (f"data:{node.id}", self._read.entry_label(project, look, node))
                        for node in results.data
                        if isinstance(node, RunNode | SweepNode | SetNode | DatasetNode)
                    ],
                    write=f"{NAME}/set",
                    context={
                        "root": root,
                        "item": node_id("groups", f"global/{group.id}"),
                        "tool": f"{NAME}:group",
                    },
                    key="action",
                    checked=[f"data:{key}" for key in group.data],
                )
            ]
        kinds = {"sweep"} if isinstance(group, PointGroup) else {"run", "comparison", "revolution"}
        if isinstance(group, MapGroup):
            kinds.add("sweep")
        elif isinstance(group, LineGroup):
            kinds.add("set")
        elif isinstance(group, SectionGroup):
            kinds = {"run", "sweep", "comparison", "set"}
        listed: list[tuple[str, str]] = []

        def walk(nodes: Sequence[dict[str, Any]]) -> None:
            for node in nodes:
                if node.get("icon") in kinds:
                    listed.append((_parts(node["id"])[1], node["label"]))
                walk(node.get("nodes", ()))

        walk(self._data_nodes(project, results, look, marked=False))
        if all(value != group.data for value, _ in listed):
            listed.insert(
                0, (group.data, self._read._entry_words(project, look, results, group.data))
            )
        found = [
            scenes.chooser(
                "data",
                "Data",
                group.data,
                listed,
                write=f"{NAME}/choose",
                context={"root": root, "group": group.id},
                key="data",
            )
        ]
        if not isinstance(group, MapGroup):
            return found
        node = next((each for each in results.data if each.id == group.data), None)
        if isinstance(node, SweepNode):
            folder = project.root / node.sweep
            points = _points(project, look, _sweep_study(project, folder), folder)
            if points:
                found.append(
                    scenes.chooser(
                        "point",
                        "Point",
                        str(self._read.point_of(project, group.id, len(points))),
                        [(str(k), point.label) for k, point in enumerate(points)],
                        write=f"{NAME}/scrub",
                        context={"root": root, "group": group.id},
                        key="point",
                    )
                )
        elif isinstance(node, ComparisonNode):
            found.append(
                scenes.chooser(
                    "view",
                    "Two runs",
                    group.view or "mirrored",
                    list(TWO_RUNS.items()),
                    write=f"{NAME}/set",
                    context={
                        "root": root,
                        "item": node_id("groups", f"map/{group.id}"),
                        "tool": f"{NAME}:group",
                        "field": "view",
                    },
                    key="value",
                )
            )
        return found


def _leave_out(study: str, nodes: Sequence[dict[str, Any]], own: Collection[str]) -> None:
    # The runs and sweeps under a study's row leave its name out, which the row over them says; a
    # label that the user gave, of an entry of ``own``, stays as it was typed.
    for node in nodes:
        if node["id"] not in own:
            node["label"] = node["label"].removeprefix(study)
        _leave_out(study, node.get("nodes", ()), own)
