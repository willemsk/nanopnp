"""The forms of the tree's nodes."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import TYPE_CHECKING

from nanopnp.api.project.results import SHOWN
from nanopnp.api.results import RunData
from nanopnp.core.errors import InvalidValueError, NanopnpError
from nanopnp.core.quantities import in_order
from nanopnp.gui.web.analysis import (
    UNKNOWN_DEVIATIONS,
    AnalysisModel,
    quantities_of,
    recorded_name,
    row_name,
)
from nanopnp.gui.web.fields import label_of
from nanopnp.gui.web.numbers import typeset, with_unit
from nanopnp.gui.web.plane import DOMAINS
from nanopnp.gui.workbench.forms import (
    Action,
    Choice,
    FormField,
    FormNote,
    FormSection,
    FormTable,
    ServedForm,
    TableRow,
)
from nanopnp.gui.workbench.interface import Look
from nanopnp.gui.workbench.suites.analysis.maps import DIFFERENCES
from nanopnp.gui.workbench.suites.analysis.read import _AnalysisRead
from nanopnp.gui.workbench.suites.analysis.sets import END_FIELDS, LAYERS, MEASURES, TWO_RUNS
from nanopnp.gui.workbench.suites.analysis.tree import NO_RUN
from nanopnp.gui.workbench.suites.analysis.words import (
    BRANCHES,
    _both,
    _case_differences,
    _checks,
    _cut_label,
    _draws,
    _entry,
    _export_section,
    _facts,
    _floor_field,
    _gone,
    _info,
    _look_fields,
    _measured_fields,
    _noun,
    _parts,
    _points,
    _relative,
    _shown,
    _sweep_study,
    _sweep_words,
    _time_of,
    _vector_name,
)
from nanopnp.gui.workbench.suites.served import refused, to_run
from nanopnp.io.results import (
    BOUNDARY_OPACITY,
    ComparisonNode,
    DatasetNode,
    GlobalGroup,
    LineGroup,
    MapGroup,
    MaterialLook,
    PlotGroup,
    PointGroup,
    ResultsFile,
    RevolutionNode,
    RunNode,
    SectionGroup,
    SetNode,
    SweepNode,
)
from nanopnp.io.runs import held_record
from nanopnp.plot.data import CENTRED_KINDS, SCALE_KINDS, cell_materials
from nanopnp.post.fields import FIELD_ALIASES, field_values, quantity_name

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.api.project import Project
    from nanopnp.gui.workbench.interface import Context
    from nanopnp.gui.workbench.suites.analysis.side import AnalysisSide

TERMS = {
    "data": ["data-node"],
    "group": ["plot-group"],
    "deviations": ["changed-setting"],
}
"""The glossary's terms each part of the forms names."""
SCALES = {"linear": "Linear", "log": "Log", "symlog": "Symmetric log"}
"""The colour scales a map takes, by the value its group holds."""

KEPT_UNTIL = "The runs stay until you delete them in Settings \u203a Runs and storage."
"""What a deleted study's node says of its runs."""


class _AnalysisForms:
    def __init__(self, side: AnalysisSide, read: _AnalysisRead) -> None:
        self._side = side
        self._read = read

    def pane(self, context: Context, item: str, tool: str) -> object:
        """Return the form of ``tool`` for the node ``item``."""
        project = self._read.project(context)
        noun = _noun(tool)
        branch, key = _parts(item)
        if BRANCHES[branch][1] != noun:
            raise InvalidValueError(f"The node {item} is shown by {BRANCHES[branch][1]}'s form.")
        results = self._read.results(project, context.look)
        builders: dict[str, Callable[[Context, Project, ResultsFile, str], list[FormSection]]] = {
            "data": self._data_form,
            "definitions": _definition_form,
            "marks": _marks_form,
            "quantities": _quantities_form,
            "group": self._group_form,
        }
        with refused(project, context.look):
            sections = builders[noun](context, project, results, key)
        return ServedForm(sections=sections).shown_in(context.look).model_dump(mode="json")

    def _data_form(
        self, context: Context, project: Project, results: ResultsFile, key: str
    ) -> list[FormSection]:
        kind, _, folder = key.partition("/")
        if kind == "study" and folder:
            said = "Each run and sweep of the study."
            lines = [said] if folder in project.items("study") else [_gone(folder), KEPT_UNTIL]
            return [FormSection(notes=[_info(kind, lines)])]
        if kind in ("run", "sweep") and folder:
            run = project.root / folder
            if kind == "sweep":
                return [
                    FormSection(
                        tables=[
                            _facts(
                                [
                                    (
                                        "Sweep",
                                        _sweep_words(context.look, _sweep_study(project, run), run),
                                    ),
                                    ("Folder", folder),
                                ]
                            )
                        ],
                    )
                ]
            return self._run_sections(context, project, run, [])
        node = _entry(results, key)
        label = FormField(
            id="label",
            label="Label",
            kind="text",
            value=node.label or "",
            hint=self._read.entry_label(
                project, context.look, node.model_copy(update={"label": None})
            ),
            resets=node.label is not None,
            changed="value" if node.label is not None else None,
            terms=TERMS["data"],
        )
        if isinstance(node, RunNode):
            runs = project.results.runs_of(node.id)
            study = node.study or self._read._study_of_entry(project, results, node)
            heading = [
                ("Study", study or "none yet"),
                (
                    "Follows",
                    "one run"
                    if node.run is not None
                    else "the study's newest run"
                    if node.study is not None
                    else "the newest run of any study",
                ),
            ]
            if not runs:
                return [
                    FormSection(
                        fields=[label],
                        tables=[_facts(heading)],
                        notes=[
                            FormNote(
                                id="none",
                                tone="info",
                                lines=[NO_RUN],
                                actions=[to_run(project, study)],
                            )
                        ],
                    )
                ]
            return self._run_sections(context, project, runs[0], heading, label, node)
        if isinstance(node, ComparisonNode):
            first, second = (project.root / each for each in node.runs)
            one, two = RunData.open(first), RunData.open(second)
            rows = [
                TableRow(
                    id=path,
                    label=label_of(path),
                    lines=[" and ".join(_both(context.look, path, a, b))],
                )
                for path, a, b in _case_differences(one, two)
            ]
            return [
                FormSection(
                    fields=[label],
                    tables=[
                        _facts(
                            [
                                ("First", self._read.label_of(project, context.look, first)),
                                ("Second", self._read.label_of(project, context.look, second)),
                            ]
                        ),
                        FormTable(
                            id="differences",
                            title="Differences",
                            rows=rows,
                            empty="The two cases are equal.",
                        ),
                    ],
                )
            ]
        if isinstance(node, SweepNode):
            folder_path = project.root / node.sweep
            return [
                FormSection(
                    fields=[label],
                    tables=[
                        _facts(
                            [
                                (
                                    "Sweep",
                                    _sweep_words(
                                        context.look,
                                        _sweep_study(project, folder_path),
                                        folder_path,
                                    ),
                                ),
                                ("Folder", node.sweep),
                            ]
                        )
                    ],
                )
            ]
        if isinstance(node, SetNode):
            listed = {
                _relative(project, run.folder): run.label
                for run in self._read.runs(project, context.look)
            }
            for member in node.runs:
                listed.setdefault(member, member)
            return [
                FormSection(
                    fields=[label],
                    tables=[_checks("member", "Runs drawn", list(listed), node.runs, listed)],
                )
            ]
        if isinstance(node, DatasetNode):
            facts = [
                ("File", node.file),
                ("x", f"{node.x.column} as {recorded_name(node.x.key)}, in {node.x.unit}"),
                ("y", f"{node.y.column} as {recorded_name(node.y.key)}, in {node.y.unit}"),
            ]
            if node.error is not None:
                facts.append(("Error", f"{node.error.column}, in {node.error.unit}"))
            return [FormSection(fields=[label], tables=[_facts(facts)])]
        return [
            FormSection(
                fields=[label],
                tables=[
                    _facts(
                        [
                            (
                                "Revolves",
                                self._read._entry_words(project, context.look, results, node.of),
                            )
                        ]
                    )
                ],
            )
        ]

    def _run_sections(
        self,
        context: Context,
        project: Project,
        run: Path,
        heading: list[tuple[str, str]],
        label: FormField | None = None,
        node: RunNode | None = None,
    ) -> list[FormSection]:
        model = AnalysisModel(project)
        notes = [
            FormNote(id="stale", tone="warning", title="Out of date", lines=[why])
            for why in self._read._stale(project, [run], context.look).values()
        ]
        deviations = self._deviations_note(project, model, run)
        if deviations is not None:
            notes.append(deviations)
        if model.state(run) == "removed":
            notes.append(
                FormNote(
                    id="removed",
                    tone="warning",
                    title="Solve deleted",
                    lines=["The run's fields are not available until it is solved again."],
                    actions=[Action(id="again", label="Solve again")],
                )
            )
        rows = [
            TableRow(
                id=row["quantity"],
                label=row_name(row["quantity"]),
                lines=[typeset(with_unit(str(row["value"]), str(row["unit"])))],
            )
            for row in model.quantity_rows(run)
        ]
        # What a run offers stands first: follow the newest, show it, open it in Study's Runs.
        actions: list[Action] = []
        if node is not None and node.id == SHOWN:
            if node.run is not None:
                actions.append(Action(id="follow", label="Follow newest"))
        else:
            actions.append(Action(id="show", label="Show"))
        actions.append(self._to_runs(project, run))
        facts = [
            *heading,
            ("Run", self._read.label_of(project, context.look, run)),
            ("Folder", _relative(project, run)),
            ("Written", _time_of(run)),
        ]
        return [
            FormSection(actions=actions),
            FormSection(
                notes=notes,
                fields=[label] if label is not None else [],
                tables=[
                    FormTable(
                        id="quantities",
                        title="Quantities",
                        rows=rows,
                        empty="The run recorded no quantities.",
                    ),
                    _facts(facts),
                ],
            ),
        ]

    def _to_runs(self, project: Project, run: Path) -> Action:
        # Study's Runs with the run's study, held where that study is deleted.
        study = self._read._listed_study(project, run)
        held = _gone(study) if study and study not in project.items("study") else None
        return Action(id="runs", label="Open in Runs", held=held)

    def _deviations_note(
        self, project: Project, model: AnalysisModel, run: Path
    ) -> FormNote | None:
        # One line counting the settings away from the validated model; its list one press away.
        lines = model.deviations(run)
        if not lines:
            return None
        if lines == [UNKNOWN_DEVIATIONS]:
            return FormNote(
                id="deviations",
                tone="warning",
                title="Deviations unknown",
                lines=lines,
                terms=TERMS["deviations"],
            )
        count = len(lines)
        unfolded = (str(project.root), str(run.resolve())) in self._side.unfolded
        return FormNote(
            id="deviations",
            tone="warning",
            title=f"{count} changed setting{'' if count == 1 else 's'}",
            list=lines if unfolded else None,
            terms=TERMS["deviations"],
            actions=[Action(id="deviations", label="Hide list" if unfolded else "Show list")],
        )

    def _group_form(
        self, context: Context, project: Project, results: ResultsFile, key: str
    ) -> list[FormSection]:
        ident = key.partition("/")[2]
        group = next((each for each in results.plot_groups if each.id == ident), None)
        if group is None:
            raise InvalidValueError(f"The results have no plot group {ident}.")
        sections = self._group_sections(context, project, results, group)
        # A group over one run leads back to it: under what it draws, over its export.
        run = self._one_run(project, results, group)
        if run is None:
            return sections
        actions = [*sections[0].actions, self._to_runs(project, run)]
        return [sections[0].model_copy(update={"actions": actions}), *sections[1:]]

    @staticmethod
    def _one_run(project: Project, results: ResultsFile, group: PlotGroup) -> Path | None:
        if isinstance(group, GlobalGroup):
            return None
        node = next((each for each in results.data if each.id == group.data), None)
        if not isinstance(node, RunNode):
            return None
        try:
            return next(iter(project.results.runs_of(node.id)), None)
        except NanopnpError:
            return None

    def _group_sections(
        self, context: Context, project: Project, results: ResultsFile, group: PlotGroup
    ) -> list[FormSection]:
        entries = [
            Choice(value=node.id, label=self._read.entry_label(project, context.look, node))
            for node in results.data
        ]
        fields = [
            FormField(
                id="label",
                label="Label",
                kind="text",
                value=group.label or "",
                hint=self._read.group_label(
                    project, context.look, results, group.model_copy(update={"label": None})
                ),
                resets=group.label is not None,
                changed="value" if group.label is not None else None,
                terms=TERMS["group"],
            ),
        ]
        tables: list[FormTable] = []
        if isinstance(group, SectionGroup):
            entries = [
                each
                for each, node in zip(entries, results.data, strict=True)
                if not isinstance(node, DatasetNode | RevolutionNode)
            ]
        if isinstance(group, MapGroup | LineGroup | PointGroup | SectionGroup):
            fields.append(
                FormField(
                    id="data",
                    label="Data",
                    kind="choice",
                    value=group.data,
                    choices=entries,
                    terms=TERMS["data"],
                )
            )
        offered = self._quantities(project, group)
        if isinstance(group, MapGroup) and _draws(results, group) == "revolved":
            fields += [
                FormField(
                    id="quantity",
                    label="Quantity",
                    kind="choice",
                    value=group.quantity,
                    choices=[Choice(value=q, label=quantity_name(q)) for q in offered],
                ),
                FormField(
                    id="layers.surface",
                    label="Cut faces",
                    kind="toggle",
                    value=group.layers.surface,
                ),
                FormField(
                    id="layers.outline",
                    label="Fluid's boundary",
                    kind="toggle",
                    value=group.layers.outline,
                ),
            ]
            return [
                FormSection(fields=fields, tables=tables),
                FormSection(title="Materials", fields=self._materials(project, group)),
            ]
        if isinstance(group, MapGroup):
            scales = CENTRED_KINDS if group.view in DIFFERENCES else SCALE_KINDS
            fields += [
                FormField(
                    id="quantity",
                    label="Quantity",
                    kind="choice",
                    value=group.quantity,
                    choices=[Choice(value=q, label=quantity_name(q)) for q in offered],
                ),
                *(
                    [
                        FormField(
                            id="view",
                            label="Two runs",
                            kind="choice",
                            value=group.view or "mirrored",
                            choices=[Choice(value=v, label=w) for v, w in TWO_RUNS.items()],
                        )
                    ]
                    if _draws(results, group) in TWO_RUNS
                    else []
                ),
                *_floor_field(context.look, group),
                *self._scrubber(project, context.look, results, group),
                FormField(
                    id="scale",
                    label="Colour scale",
                    kind="choice",
                    # A difference of a group saved with a log scale is drawn on a symmetric log.
                    value="symlog" if group.scale not in scales else group.scale,
                    choices=[Choice(value=v, label=SCALES[v]) for v in scales],
                ),
                *(
                    FormField(
                        id=f"layers.{layer}",
                        label=layer.capitalize(),
                        kind="toggle",
                        value=getattr(group.layers, layer),
                    )
                    for layer in LAYERS
                ),
                # A difference is drawn on a grid of its own, over no run's mesh.
                *(
                    []
                    if group.view in DIFFERENCES
                    else [FormField(id="mesh", label="Mesh", kind="toggle", value=group.mesh)]
                ),
                *(
                    FormField(
                        id=f"layers.{layer}",
                        label=title,
                        kind="choice",
                        value=getattr(group.layers, layer) or "",
                        hint="The first run's." if group.view in DIFFERENCES else None,
                        choices=[
                            Choice(value="", label="None"),
                            *(
                                Choice(value=v, label=_vector_name(v))
                                for v in self._vectors(project, group)
                            ),
                        ],
                    )
                    for layer, title in (("arrows", "Arrows"), ("streamlines", "Streamlines"))
                ),
            ]
        elif isinstance(group, LineGroup):
            fields.append(
                FormField(
                    id="cut",
                    label="Cut",
                    kind="choice",
                    value=group.cut,
                    choices=[Choice(value=c.id, label=_cut_label(c)) for c in results.cuts],
                )
            )
            tables.append(_checks("quantities", "Quantities", offered, group.quantities))
        elif isinstance(group, PointGroup):
            fields.append(
                FormField(
                    id="quantity",
                    label="Quantity",
                    kind="choice",
                    value=group.quantity,
                    choices=[Choice(value=q, label=quantity_name(q)) for q in offered],
                )
            )
            tables.append(_checks("probe", "Probes", [p.id for p in results.probes], group.probes))
        elif isinstance(group, SectionGroup):
            fields += [
                FormField(
                    id="measure",
                    label="Over each section",
                    kind="choice",
                    value=group.measure,
                    choices=[Choice(value=v, label=w) for v, w in MEASURES.items()],
                ),
                FormField(
                    id="current",
                    label="Current",
                    kind="toggle",
                    value=group.current,
                    help="Uses only sections between the membrane's faces, where a section "
                    "separates the two electrodes.",
                ),
            ]
            tables.append(_checks("quantities", "Quantities", offered, group.quantities))
        else:
            drawn = (RunNode, SweepNode, SetNode, DatasetNode)
            tables.append(
                _checks(
                    "data",
                    "Data",
                    [n.id for n in results.data if isinstance(n, drawn)],
                    group.data,
                    {n.id: self._read.entry_label(project, context.look, n) for n in results.data},
                )
            )
            recorded = ["current_A", "conductance_S", "transport_number", "bias_V"]
            tables.append(_checks("quantities", "Quantities", recorded, group.quantities))
            fields.append(
                FormField(
                    id="residuals",
                    label="Residuals",
                    kind="toggle",
                    value=group.residuals,
                    help="Adds a plot below with each line of a sweep minus each measured file.",
                )
            )
            return [
                FormSection(fields=fields, tables=tables),
                FormSection(
                    title="Measured data",
                    fields=_measured_fields(self._read.measured(project, group.id)),
                ),
                _export_section(group),
            ]
        return [FormSection(fields=fields, tables=tables), _export_section(group)]

    def _materials(self, project: Project, group: MapGroup) -> list[FormField]:
        # A revolution's materials: each an opacity, and a colour where the field does not
        # map it; then the fluid's boundary, swept about the axis.
        fields: list[FormField] = []
        runs = project.results.runs_of(group.data)
        mesh = project.results.mesh(runs[0]) if runs else None
        if mesh is not None:
            import numpy as np

            points, cells, _ = field_values(self._read.fields(project, runs[0]), group.quantity)
            mapped = set(
                np.unique(cell_materials(np.asarray(points)[:, :2] * 1e9, cells, mesh)).tolist()
            )
            for index, material in enumerate(mesh.materials):
                if not np.any(np.asarray(mesh.material) == index):
                    continue
                title = DOMAINS.get(material, material.capitalize())
                own = group.materials.get(material, MaterialLook())
                fields += _look_fields(
                    f"materials.{material}", title, own, 1.0, colour=index not in mapped
                )
        fields += _look_fields(
            "boundary", "Fluid's boundary", group.boundary, BOUNDARY_OPACITY, colour=True
        )
        return fields

    def _scrubber(
        self, project: Project, look: Look, results: ResultsFile, group: MapGroup
    ) -> list[FormField]:
        # A map over a sweep steps through its points here as in its view's strip.
        node = next((each for each in results.data if each.id == group.data), None)
        if not isinstance(node, SweepNode):
            return []
        folder = project.root / node.sweep
        points = _points(project, look, _sweep_study(project, folder), folder)
        if not points:
            return []
        return [
            FormField(
                id="point",
                label="Point",
                kind="choice",
                value=str(self._read.point_of(project, group.id, len(points))),
                choices=[Choice(value=str(k), label=p.label) for k, p in enumerate(points)],
            )
        ]

    def _quantities(self, project: Project, group: PlotGroup) -> list[str]:
        if isinstance(group, GlobalGroup):
            return []
        try:
            runs = project.results.runs_of(group.data)
            if runs:
                # A scalar held under its key is offered by its name, as a group names it.
                named = {key: alias for alias, (key, part) in FIELD_ALIASES.items() if part is None}
                held = quantities_of(self._read.fields(project, runs[0]))
                return [named.get(key, key) for key in held]
        except NanopnpError:
            pass
        return ["potential"]

    def _vectors(self, project: Project, group: MapGroup) -> list[str]:
        try:
            runs = project.results.runs_of(group.data)
            if not runs:
                return []
            fields = self._read.fields(project, runs[0])
        except NanopnpError:
            return []
        held = {**fields.whole[2], **fields.fluid[2]}
        return [key for key, array in held.items() if array.ndim == 2 and array.shape[1] == 2]


def _definition_form(
    context: Context, project: Project, results: ResultsFile, key: str
) -> list[FormSection]:
    held = results.definitions.own.get(key)
    if held is None:
        raise InvalidValueError(f"The results have no definition {key}.")
    written = held.expression if held.expression is not None else f"{held.value:g}"
    return [
        FormSection(
            fields=[
                _shown(
                    "name",
                    "Name",
                    key,
                    ("The name cannot be changed after the definition is added."),
                ),
                FormField(
                    id="expression",
                    label="Value or expression",
                    kind="text",
                    value=written,
                    help="Enter a number, or an expression that uses fields and other definitions.",
                ),
                FormField(id="unit", label="Unit", kind="text", value=held.unit),
            ]
        )
    ]


def _marks_form(
    context: Context, project: Project, results: ResultsFile, key: str
) -> list[FormSection]:
    kind, _, ident = key.partition("/")
    if kind == "probe":
        probe = next((each for each in results.probes if each.id == ident), None)
        if probe is None:
            raise InvalidValueError(f"The results have no probe {ident}.")
        return [
            FormSection(
                fields=[
                    FormField(id="label", label="Label", kind="text", value=probe.label or ""),
                    FormField(id="r_nm", label="r", kind="number", value=probe.r_nm, unit="nm"),
                    FormField(id="z_nm", label="z", kind="number", value=probe.z_nm, unit="nm"),
                ]
            )
        ]
    cut = next((each for each in results.cuts if each.id == ident), None)
    if kind != "cut" or cut is None:
        raise InvalidValueError(f"The results have no mark {key}.")
    label = FormField(id="label", label="Label", kind="text", value=cut.label or "")
    if cut.ends_nm is not None:
        ends = [
            FormField(
                id=field,
                label=f"{('First', 'Second')[end]} end, {'rz'[axis]}",
                kind="number",
                value=cut.ends_nm[end][axis],
                unit="nm",
            )
            for field, (end, axis) in END_FIELDS.items()
        ]
        held = "This cut stays between two points. For a cut along r or z, add a new one on a map."
        return [
            FormSection(
                fields=[label, _shown("axis", "Line", "Two points", held), *ends],
                notes=[
                    _info(
                        "ends",
                        ["To move the last two-point cut, drag either of its ends on a map."],
                    )
                ],
            )
        ]
    return [
        FormSection(
            fields=[
                label,
                FormField(
                    id="axis",
                    label="Line",
                    kind="choice",
                    value=cut.axis,
                    choices=[
                        Choice(value="r", label="Along z, at a fixed r"),
                        Choice(value="z", label="Along r, at a fixed z"),
                        Choice(value="points", label="Between two points"),
                    ],
                ),
                FormField(id="at_nm", label="Position", kind="number", value=cut.at_nm, unit="nm"),
            ]
        )
    ]


def _quantities_form(
    context: Context, project: Project, results: ResultsFile, key: str
) -> list[FormSection]:
    recorded: list[str] = []
    try:
        runs = project.results.runs_of(SHOWN)
    except NanopnpError:
        runs = ()
    record = held_record(runs[0]) if runs else None
    if record is not None:
        recorded = in_order(record.quantities)
    return [
        FormSection(
            title=recorded_name(key),
            tables=[_checks("quantities", "Quantities shown", recorded, results.quantities)],
        )
    ]
