"""One tool's form of one continuum model: the sections that the host draws."""

from __future__ import annotations

import time
from typing import TYPE_CHECKING, Any, Literal

from nanopnp.gui.web.builds import BUILDS, MODEL_BLOCKED, REFUSED
from nanopnp.gui.web.checks import said
from nanopnp.gui.web.continuum import (
    DOMAIN_FIELDS,
    GLOBAL,
    PART_ROWS,
    PORE_RADIUS,
    WALL,
    ContinuumModel,
)
from nanopnp.gui.web.fields import FIELDS, term_of, value_in
from nanopnp.gui.web.plane import (
    COLOURINGS,
    DOMAINS,
    PARTS,
    QUALITY_TITLES,
    band_key,
    mesh_quality,
    mesh_worst,
)
from nanopnp.gui.web.study import number_held
from nanopnp.gui.workbench.forms import (
    Action,
    Choice,
    FormField,
    FormNote,
    FormSection,
    FormTable,
    TableRow,
)
from nanopnp.gui.workbench.suites.continuum.words import _held_reason, _option_held, _symbol
from nanopnp.gui.workbench.suites.served import (
    EXPOSE,
    Exposing,
    blocked_note,
    default,
    field_refusal,
    fork_of,
    misread_field,
    problem_words,
    recorded,
    shown_default,
    unloaded,
)
from nanopnp.mesh.quality import QUALITY_FLOOR, quality_histogram
from nanopnp.mesh.sizing import SIZES
from nanopnp.pipeline.checks import options_at

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.gui.web.screens import Tool
    from nanopnp.gui.workbench.interface import Context

BUILT_OVER = "built-over"
DOMAIN = "domain"
ALL_DOMAINS = "all"
COLOUR = "colour"
COLOUR_TITLES = {"material": "Material", **QUALITY_TITLES}
TIMES = "\N{MULTIPLICATION SIGN}"
GROUPS = ("Domains", "Boundaries", "Global")
"""The tables of Mesh's parts, in order; a part of no group is the global size's."""
SOURCES = {"typed": "typed", "default": "default", "global": "the global size", "auto": "auto"}
"""Where a part's size comes from, in words."""
REGION_LATER = "Drawing the domains by hand is not available yet."
MESH_LATER = "Refinement regions and boundary layers are not available yet."
WALL_HINT = f"Blank: a fifth of the Debye length, at most 0.05 nm, {TIMES} the size scale."
TERMS = {
    BUILT_OVER: ["molecular-model"],
    EXPOSE: ["exposed-value"],
    COLOUR: ["sicn", "gamma", "quality-check"],
}
"""The glossary's terms each field names."""


# One tool's form of one model, read once: the sections the host draws.
class _Form:
    def __init__(
        self,
        context: Context,
        model: ContinuumModel,
        tool: Tool,
        look: dict[str, Any],
        exposing: Exposing | None = None,
    ) -> None:
        self.exposing = exposing
        self.context = context
        self.model = model
        self.tool = tool
        self.look = look
        self.body = model.written()
        self.loads = model.loads()
        self.unloaded = "" if self.loads else unloaded(model)
        try:
            listed = model.project.changes("continuum", model.name)
        except (*REFUSED, OSError):
            listed = ()
        self.changes = {change.path: change.kind for change in listed}
        self.fork = fork_of(context.look, model.project, "continuum", model.name, listed)
        self.problem = model.problem()
        self.refusal = model.refusal()
        self.said = None if self.refusal is None else said(self.refusal[1], self.context.look)
        self.usable = self.loads and self.problem is None
        self.unusable = self.unloaded or f"{MODEL_BLOCKED}. Correct it first."

    def text(self, value: object, unit: str = "", *, exact: bool = False) -> str:
        if not isinstance(value, int | float) or isinstance(value, bool):
            return "unknown"
        return self.context.look.text(value, unit, exact=exact)

    def sections(self) -> list[FormSection]:
        """Return the form: what it is built over, its build, the tool's own, its record."""
        drawn = getattr(self, f"_{self.tool.id}")()
        record = recorded(self.model, self.tool.id, self.context.look)
        return [self.head(), self.notes(), *drawn, *record]

    # -- the head, the notes and the build -------------------------------------------------

    def head(self) -> FormSection:
        model = self.model
        names = list(model.project.items("molecular"))
        supplied = model.own_outline() if self.usable else None
        held = (
            self.unloaded
            if not self.loads
            else "Not used, because the model draws its own pore."
            if supplied is not None
            else None
            if names
            else "The project has no molecular model."
        )
        chosen = model.molecular() if self.loads else None
        built_over = FormField(
            id=BUILT_OVER,
            label="Molecular model",
            kind="choice",
            value=chosen if chosen in names else None,
            choices=[Choice(value=name, label=name) for name in names],
            terms=TERMS[BUILT_OVER],
            held=held,
            help=("The molecular model to use when no study is involved. A study uses its own."),
        )
        return FormSection(fields=[built_over])

    def notes(self) -> FormSection:
        model = self.model
        # What the model is built over, or that it draws its own pore, is said at Built over alone.
        notes = []
        if self.fork is not None and self.tool.id != "exposed":
            notes.append(self.fork.note())
        progress = model.progress()
        if progress is not None:
            k, n, title, began = progress
            if began is None:
                said = f"Queued: {n} stages to build"
            else:
                started = time.strftime("%H:%M:%S", time.localtime(began))
                said = f"Building: stage {k} of {n}, {title}, started at {started}"
            notes.append(FormNote(id="progress", tone="info", lines=[f"{said}."]))
        if self.tool.id == "mesh":
            notes.append(self.gate())
        if self.problem is not None:
            notes.append(
                FormNote(
                    id="problem",
                    tone="error",
                    title="No case",
                    lines=[problem_words(self.model, self.problem, self.context.look)],
                )
            )
        if self.refusal is not None:
            notes.append(blocked_note(self.model, self.refusal, self.said, self.context.look))
        return FormSection(notes=notes, actions=self.actions(progress is not None))

    def gate(self) -> FormNote:
        found = self.model.gate() if self.usable else None
        if found is None:
            return FormNote(
                id="gate",
                tone="info",
                title="Quality check",
                lines=[
                    (
                        f"SICN and gamma must each be above {QUALITY_FLOOR:g}. The mesh is not "
                        "built yet."
                    )
                ],
                terms=["quality-check"],
                verdict=True,
            )
        sicn, gamma, floor = found
        return FormNote(
            id="gate",
            tone="ok",
            verdict=True,
            title="Quality check passed",
            lines=[
                f"Least SICN {self.text(sicn)}, least gamma {self.text(gamma)}. Each is above "
                f"{self.text(floor, exact=True)}."
            ],
        )

    def actions(self, building: bool) -> list[Action]:
        stage, label, _ = BUILDS.get(self.tool.id, (None, "", ""))
        if stage is None or (self.usable and self.model.unbuilt(self.tool.id) is not None):
            return []
        held = (
            self.unloaded
            if not self.loads
            else self.unusable
            if not self.usable
            else "A build of the model is running."
            if building
            else self.model.build_held()
        )
        found = [Action(id="build", label=label, primary=True, held=held)]
        if building:
            found.append(Action(id="cancel", label="Cancel"))
        return found

    # -- a field ---------------------------------------------------------------------------

    def field(self, path: str, *, label: str | None = None, hint: str | None = None) -> FormField:
        spec = FIELDS[path]
        own = value_in(self.body, path)
        shown = own if own is not None else default(path)
        options = [str(option) for option in options_at(path) or ()]
        value: Any
        kind: Literal["number", "text", "choice", "toggle"]
        choices = None
        if spec.kind == "switch":
            kind, value = "toggle", bool(shown)
        elif spec.kind == "number":
            kind, value = "number", number_held(shown)
        elif options:
            kind, value = "choice", None if shown is None else str(shown)
            choices = [
                Choice(value=option, label=option, held=_option_held(path, option))
                for option in options
            ]
        else:
            kind, value = "text", None if shown is None else str(shown)
        if hint is None and value is None and spec.hint:
            hint = spec.hint
        held = self.unloaded if not self.loads else None
        if held is None and self.usable and self.model.held(path):
            held = _held_reason(self.model, path)
        field = FormField(
            id=path,
            label=label or spec.label,
            kind=kind,
            value=value,
            unit=spec.unit or None,
            choices=choices,
            default=shown_default(path),
            changed=self.changes.get(path),
            hint=hint,
            help=spec.help or None,
            term=term_of(path),
            held=held,
            resets=own is not None,
            **field_refusal(path, self.body, self.problem, self.refusal, self.said),
        )
        if self.fork is not None:
            field = self.fork.field(field)
        return field.model_copy(update=misread_field(self.model, path, self.context.look))

    def built(self) -> FormSection:
        rows = [
            TableRow(
                id=name,
                label=name,
                lines=[str(value) if unit is None else self.text(value, _symbol(unit))],
            )
            for name, value, unit in (self.model.readout(self.tool.id) if self.usable else [])
        ]
        # Each row's value stands under its name, so no head stands over the column.
        table = FormTable(
            id="built",
            title="Built",
            columns=[],
            rows=rows,
            empty="Not built yet.",
        )
        return FormSection(title="Built", tables=[table])

    # -- each tool's sections ----------------------------------------------------------------

    def _region(self) -> list[FormSection]:
        model = self.model
        named = model.domains() if self.usable else [d for d in DOMAINS if d != "exclusion"]
        picked = self.look["domain"]
        domain = FormField(
            id=DOMAIN,
            label="Domain",
            kind="choice",
            value=picked if picked in named else ALL_DOMAINS,
            choices=[
                Choice(value=ALL_DOMAINS, label="All domains"),
                *(Choice(value=name, label=DOMAINS[name]) for name in named),
            ],
            held=None if self.usable else self.unusable,
            help="Or select one on the map.",
        )
        paths = list(self.tool.fields)
        if self.usable and model.own_outline() == "geometry.pore":
            # An idealised pore is declared by its radius, which only such a model holds.
            paths.append(PORE_RADIUS)
        first = [path for path in DOMAIN_FIELDS.get(picked, ()) if path in paths]
        rest = [path for path in paths if path not in first]
        # A picked domain's values stand first, under its name; the rest under Other values.
        values = (
            [
                FormSection(fields=[domain]),
                FormSection(title=DOMAINS[picked], fields=[self.field(path) for path in first]),
                FormSection(title="Other values", fields=[self.field(path) for path in rest]),
            ]
            if first and picked in DOMAINS
            else [FormSection(fields=[domain, *(self.field(path) for path in rest)])]
        )
        return [
            *values,
            FormSection(notes=[FormNote(id="later", tone="info", lines=[REGION_LATER])]),
            self.built(),
        ]

    def _mesh(self) -> list[FormSection]:
        return [
            FormSection(fields=[self.field(path) for path in self.tool.fields]),
            self.parts(),
            self.elements(),
            self.built(),
        ]

    def parts(self) -> FormSection:
        model = self.model
        usable = self.usable
        sizes = model.part_sizes() if usable else {}
        used = model.used() if usable else {row[0] for row in PART_ROWS}
        scale = model.scale() if usable else 1.0
        built = model.built_table() if usable else {}
        table = built or (model.next_table() if usable else {})
        wall_used = model.built_wall_nm() if usable else None
        said = "Size used" if built else "Next build"
        column = f"Element size, size scale {scale:g}"
        rows: list[TableRow] = []
        for part, group, path, row in PART_ROWS:
            base, source = sizes.get(part, (None, ""))
            if not usable:
                size, source = "unknown", ""
            elif part not in used:
                size, source = "not used", ""
            elif base is None:
                size = self.text(wall_used, "nm") if wall_used is not None else "auto"
            else:
                size = self.text(table.get(row or "", base * scale), "nm", exact=True)
            # The box below holds the size before the scale, so the line says which size it gives.
            of = SOURCES.get(source, source)
            lines = [f"{said}: {size}{f' ({of})' if of != size else ''}" if source else size]
            fields = []
            if part == "membrane":
                lines.append("The membrane uses the global size.")
            elif part in used or not usable:
                fields.append(self.part_field(path, row))
            elif model.own_outline() == "inputs.mesh":
                lines.append("The model supplies its mesh, so no size is used.")
            else:
                lines.append("The mesh of an idealised pore uses only the global and wall sizes.")
            rows.append(
                TableRow(
                    id=part,
                    label=PARTS[part],
                    lines=lines,
                    fields=fields,
                    pressed=self.look["part"] == part,
                    actions=[Action(id=f"pick:{part}", label=f"Select {PARTS[part].lower()}")],
                    group=group or "Global",
                )
            )
        # One table under one header row; each group's header folds its rows.
        order = {group: k for k, group in enumerate(GROUPS)}
        rows.sort(key=lambda row: order[row.group or "Global"])
        tables = [FormTable(id="parts", columns=["Part", column], rows=rows, folds=True)]
        notes = []
        case = model.case() if usable else None
        if case is not None and case.electrolyte is not None:
            salt = self.text(case.electrolyte.concentration_M, "M", exact=True)
            notes.append(
                FormNote(
                    id="salt",
                    tone="info",
                    lines=[
                        (
                            f"Without a study, the mesh is built for {salt}. A study with "
                            "another salt concentration builds its own mesh."
                        )
                    ],
                )
            )
        notes.append(FormNote(id="later", tone="info", lines=[MESH_LATER]))
        return FormSection(title="Mesh parts", notes=notes, tables=tables)

    def part_field(self, path: str, row: str | None) -> FormField:
        # A part's box is named as its size, the part's name alone naming its row's toggle.
        label = FIELDS[GLOBAL].label if path == GLOBAL else f"Size, {FIELDS[path].label.lower()}"
        if path == WALL:
            # The wall's auto is no number: the box shows blank, and the hint says it.
            return self.field(path, label=label, hint=WALL_HINT)
        table = getattr(SIZES, row or "", None)
        hint = None if table is None else f"Blank: {table:g} nm {TIMES} size scale."
        return self.field(path, label=label, hint=hint)

    def elements(self) -> FormSection:
        colour = self.look["colour"]
        choice = FormField(
            id=COLOUR,
            label="Coloured by",
            kind="choice",
            value=colour,
            choices=[Choice(value=name, label=COLOUR_TITLES[name]) for name in COLOURINGS],
            held=None if self.usable else self.unusable,
            help="SICN and gamma measure each element's quality.",
        )
        # The bars list the colouring's measure, and SICN under Material, as the probe reads it.
        measure = colour if colour in QUALITY_TITLES else "sicn"
        quality = mesh_quality(self.model, measure) if self.usable else None
        rows = []
        if quality is not None:
            histogram = quality_histogram(quality)
            band = self.look["band"]
            for low, high, count in zip(
                histogram.edges[:-1], histogram.edges[1:], histogram.counts, strict=True
            ):
                said = f"{low:.1f} to {high:.1f}"
                key = band_key(measure, low, high)
                rows.append(
                    TableRow(
                        id=key,
                        label=said,
                        lines=[f"{int(count)} elements"],
                        pressed=band == (measure, float(low), float(high)),
                        actions=[Action(id=f"band:{key}", label=f"Outline {said}")],
                    )
                )
        bands = FormTable(
            id="bands",
            title=COLOUR_TITLES[measure],
            # Each band's count stands under its range, so one head names the column.
            columns=["Quality"],
            rows=rows,
            empty="The mesh is not built yet. Build it to see its quality.",
            folds=True,
        )
        return FormSection(title="Elements", fields=[choice], tables=[bands, self.worst()])

    def worst(self) -> FormTable:
        found = (mesh_worst(self.model) if self.usable else None) or []
        picked = self.look["element"]
        rows = []
        for each in found:
            text = self.context.look.text
            rows.append(
                TableRow(
                    id=f"element-{each.index}",
                    label=f"Element {each.index}",
                    lines=[
                        f"SICN {text(each.sicn, '')}, gamma {text(each.gamma, '')}",
                        f"At r = {text(each.r_nm, 'nm')}, z = {text(each.z_nm, 'nm')}",
                    ],
                    pressed=picked == each.index,
                    actions=[
                        Action(id=f"element:{each.index}", label=f"Outline element {each.index}")
                    ],
                )
            )
        return FormTable(
            id="worst",
            title="Worst elements",
            columns=["Element"],
            rows=rows,
            empty="The mesh is not built yet. Build it to see its worst elements.",
            folds=True,
        )

    def _exposed(self) -> list[FormSection]:
        if self.exposing is None:
            return []
        return [
            self.exposing.section(
                self.model, self.context.look, loads=self.loads, terms=TERMS[EXPOSE]
            )
        ]
