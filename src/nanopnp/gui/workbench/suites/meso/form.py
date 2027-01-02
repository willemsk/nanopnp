"""One tool's form of one continuum model in Meso: the sections that the host draws."""

from __future__ import annotations

from typing import TYPE_CHECKING

from nanopnp.gui.web import meso
from nanopnp.gui.web.checks import POINT_GROUP, said
from nanopnp.gui.web.continuum import SUPPLIED
from nanopnp.gui.web.fields import plain, term_of
from nanopnp.gui.web.layers import section
from nanopnp.gui.web.meso import (
    IMAGE_TITLES,
    OVERLAY_TITLES,
    SMOOTHING,
    SPLINE_OFF_FIRST,
    MesoLook,
    MesoModel,
)
from nanopnp.gui.web.plane import IMAGES, STAGE_THREE
from nanopnp.gui.workbench.forms import (
    Action,
    Choice,
    FormField,
    FormNote,
    FormSection,
    FormTable,
    TableRow,
)
from nanopnp.gui.workbench.interface import Context
from nanopnp.gui.workbench.suites.continuum import _Form
from nanopnp.gui.workbench.suites.meso.read import _Held
from nanopnp.gui.workbench.suites.served import recorded
from nanopnp.plot.data import OVERLAY_SMOOTHING_NM

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.gui.web.screens import Tool

LAYER_TITLES = {
    "lattice": "Lattice map",
    "deployed": "Deployed on the mesh",
    "dielectric": "Dielectric on the mesh",
}
NO_ATOMS = "The atoms are not built yet."
VOLUME_UNIT = "e nm\N{SUPERSCRIPT MINUS}\N{SUPERSCRIPT THREE}"
SKETCHER_LATER = "Drawing the pore's outline by hand is not available yet."
WEDGE = "Shows the charge in this subunit's wedge, including the share of its neighbours."
SUPPLIED_HELD = "The model supplies its outline. Save an edit as a new model to change it."
STOPPED = "The drawing stopped before it finished."
SHARPNESS = "geometry.density.sharpness"
POINT_HELP = "Click a point on the map, or enter one."
NEAREST_HELP = "Lists the five nearest residues, by distance in kernel widths."
LAYER_HELP = (
    "The charge on the lattice, the deployed charge that the solve uses, or the solid fraction "
    "that sets the permittivity of each element."
)
TRANSITION = "charge.dielectric_transition_nm"
DRAWN_WORDS = {"charge": "the deployed charge", "chi": "the dielectric"}
"""What each layer on the mesh draws, as the form's notes name it."""
BRANCHES = {"solid": "Solid", "fluid": "Fluid"}
"""The side a material's mean solid fraction must lie on, as *Materials* says it."""
TERMS = {
    "density": ["kernel-width", "kernel-sharpness"],
    "layer": ["deployed-charge"],
}
"""The glossary's terms each part of the forms names."""


# One tool's form of one model, read once: the sections the host draws.
class _MesoForm(_Form):
    def __init__(
        self,
        context: Context,
        model: MesoModel,
        tool: Tool,
        held: _Held,
        shown: MesoLook,
    ) -> None:
        super().__init__(context, model, tool, {})
        self.meso = model
        self.held = held
        self.shown = shown
        self.stored = model.artefacts() if self.usable else {}

    def sections(self) -> list[FormSection]:
        """Return the form: its notes and build, the tool's own, then its record."""
        drawn: list[FormSection] = getattr(self, f"_{self.tool.id}")()
        return [self.notes(), *drawn, *recorded(self.model, self.tool.id, self.context.look)]

    # -- the parts the tools share -----------------------------------------------------------

    def built_over(self) -> FormSection:
        head = self.head()
        if self.tool.id == "charge" or not self.usable or "contour" in self.meso.walked():
            return head
        supplied = self.meso.own_outline()
        said = SUPPLIED.get(supplied or "", "uses no structure")
        where = "here" if self.tool.id == "outline" else "in Outline"
        line = f"This model {said}, so Density and Outline are not used. Edit the outline {where}."
        return FormSection(
            fields=[*head.fields], notes=[FormNote(id="supplied", tone="info", lines=[line])]
        )

    def field(self, path: str, *, label: str | None = None, hint: str | None = None) -> FormField:
        found = super().field(path, label=label, hint=hint)
        if not (self.loads and self.usable):
            return found
        reason = self.meso.spline_held(path)
        if reason is not None:
            return found.model_copy(update={"held": reason})
        if path == SMOOTHING and self.meso.splined():
            choices = [
                each.model_copy(update={"held": SPLINE_OFF_FIRST}) if each.value == "none" else each
                for each in found.choices or ()
            ]
            return found.model_copy(update={"choices": choices})
        return found

    def point_group(self) -> list[FormField]:
        case = self.meso.case() if self.usable else None
        if case is None or case.structure is None:
            return []
        molecular = self.meso.molecular() or "the molecular model"
        return [
            FormField(
                id=POINT_GROUP,
                label="Point group",
                kind="text",
                value=str(case.structure.symmetry.point_group),
                term=term_of(POINT_GROUP),
                held=f"Set in Molecular \u203a Prepare for {molecular}.",
            )
        ]

    def picture(self, pictures: tuple[str, ...]) -> FormField:
        stored = self.stored
        drawn = "density" in stored if self.tool.id == "density" else "symmetry" in stored
        return FormField(
            id="look.image",
            label="Map",
            kind="choice",
            value=self.shown.picture,
            choices=[
                Choice(
                    value=name,
                    label=IMAGE_TITLES[name],
                    held=None
                    if ("density" if name == "density" else "symmetry") in stored
                    else "Not built yet.",
                )
                for name in pictures
            ],
            held=None if drawn else "Build the density to see its maps.",
        )

    def layers(self) -> FormSection:
        # The molecular model's list; none where the pore is the continuum model's own.
        named = self.usable and self.meso.molecular() is not None
        return section(
            meso.layers_of(self.meso),
            None if named else NO_ATOMS,
            positive=self.shown.positive,
        )

    def own_fields(self) -> list[FormField]:
        named = {"terms": TERMS["density"]}
        return [
            self.field(path).model_copy(update=named if path == SHARPNESS else {})
            for path in self.tool.fields
        ]

    # -- each tool's sections ----------------------------------------------------------------

    def _density(self) -> list[FormSection]:
        point = self.held.point
        usable = "density" in self.stored
        held = None if usable else "Build the density to list the residues near a point."
        places = [
            FormField(
                id=f"point.{axis}",
                label=f"Point, {axis}",
                kind="number",
                value=None if point is None else round(point[k], 4),
                unit="nm",
                step=0.1,
                held=held,
                help=POINT_HELP,
            )
            for k, axis in enumerate("rz")
        ]
        places[0] = places[0].model_copy(
            update={"help": f"{POINT_HELP} {NEAREST_HELP}", "terms": TERMS["density"]}
        )
        return [
            self.built_over(),
            FormSection(fields=[*self.own_fields(), *self.point_group()]),
            FormSection(title="View", fields=[self.picture(IMAGES)]),
            self.layers(),
            FormSection(title="Point", fields=places),
        ]

    def _outline(self) -> list[FormSection]:
        model = self.meso
        supplied = self.usable and model.own_outline() == "inputs.profile"
        if supplied:
            path = model.profile()
            fields = [
                FormField(
                    id="inputs.profile",
                    label="Outline file",
                    kind="text",
                    value=None if path is None else path.name,
                    held=SUPPLIED_HELD,
                )
            ]
        else:
            fields = self.own_fields()
        notes = []
        if "contour" in self.stored:
            summary = self.stored["contour"].summary
            narrowest = summary.get("constriction")
            narrowest = narrowest if isinstance(narrowest, dict) else {}
            notes.append(
                FormNote(
                    id="verdict",
                    tone="ok",
                    verdict=True,
                    title="Outline checks passed",
                    lines=[
                        f"Narrowest radius {self.text(narrowest.get('r_nm'), 'nm')} at z = "
                        f"{self.text(narrowest.get('z_nm'), 'nm')}. Smallest feature "
                        f"{self.text(summary.get('min_feature_size_nm'), 'nm')}. "
                        f"{summary.get('vertex_count', 'Unknown')} vertices."
                    ],
                )
            )
        return [
            self.built_over(),
            FormSection(fields=fields, notes=notes),
            FormSection(title="View", fields=[self.picture(STAGE_THREE)]),
            self.layers(),
            self.editing(),
        ]

    def editing(self) -> FormSection:
        model, held = self.meso, self.held
        editor = model.editor()
        measuring = held.assess is not None
        measurable = self.usable and meso.measurable(model)
        busy = "A measurement of the outline is running." if measuring else None
        later = FormNote(id="later", tone="info", lines=[SKETCHER_LATER])
        if editor is None:
            outlined = self.usable and (
                model.profile() is not None or model.states().get("contour") == "built"
            )
            actions = [
                Action(
                    id="edit",
                    label="Edit outline",
                    held=self.unloaded
                    if not self.loads
                    else busy or (None if outlined else "Build the outline first."),
                )
            ]
            lines = ["Edit the built outline, or the one that the model supplies."]
            if measurable:
                mapped = model.states().get("symmetry") == "built"
                actions.append(
                    Action(
                        id="seed",
                        label="Seed from map",
                        held=busy or (None if mapped else "Build the density first."),
                    )
                )
                lines.append(
                    "If the outline cannot be built, use Seed from map to trace one and edit it."
                )
            notes = [FormNote(id="edit", tone="info", lines=lines), *self.measured(), later]
            return FormSection(title="Edit outline", notes=notes, actions=actions)
        count = len(editor.vertices)
        parent = (
            "the built outline"
            if editor.parent_name.startswith("contour-")
            else f"the outline {editor.parent_name}"
        )
        state = (
            f"Editing {parent}: {count} vertices, not saved."
            if editor.changed
            else f"Editing {parent}: no changes yet."
        )
        notes = [FormNote(id="state", tone="info", lines=[state])]
        chosen = held.chosen if held.chosen is not None and held.chosen < count else None
        fields: list[FormField] = []
        if chosen is None:
            notes.append(
                FormNote(
                    id="vertex",
                    tone="info",
                    lines=[
                        "Click a vertex or press [ and ] to select it. Drag it or press the arrow "
                        "keys to move it. Double-click an edge to insert a vertex. Shift with a "
                        "click or a drag selects several vertices for the tools above the map."
                    ],
                )
            )
        else:
            r_nm, z_nm = editor.vertices[chosen]
            fields = [
                FormField(
                    id=f"vertex.{axis}",
                    label=f"Vertex {chosen + 1} of {count}, {axis}",
                    kind="number",
                    value=round(float(value), 4),
                    unit="nm",
                    step=0.01,
                )
                for axis, value in (("r", r_nm), ("z", z_nm))
            ]
        # The vertex tools, Insert to Redo, stand on the map's strip, apart from the form (WB-128).
        actions = [
            Action(
                id="measure",
                label="Measure",
                held=busy
                or (
                    None
                    if measurable
                    else (
                        "This model uses no structure, so the outline cannot be measured "
                        "against one."
                    )
                ),
            ),
        ]
        if editor.problem is not None:
            notes.append(
                FormNote(
                    id="problem",
                    tone="warning",
                    title="Loop not loaded",
                    lines=[plain(editor.problem, self.context.look)],
                )
            )
        notes += self.measured()
        name = FormField(
            id="edit.name",
            label="Name",
            kind="text",
            value=held.name or f"{model.name}-edit",
            help="The new continuum model supplies the edited outline.",
        )
        saving = (
            "The outline cannot be loaded. Correct it first."
            if editor.problem is not None
            else None
            if editor.changed
            else "Change the outline first."
        )
        closing = [
            Action(
                id="discard",
                label="Discard edit",
            ),
            Action(id="save", label="Save edit", primary=True, held=saving),
        ]
        return FormSection(
            title="Edit outline",
            notes=[*notes, later],
            fields=[*fields, name],
            actions=[*actions, *closing],
        )

    def measured(self) -> list[FormNote]:
        """Return the last measure's answer: running, refused, passed, or each check failed."""
        answer = self.held.assessed
        if self.held.assess is not None:
            return [
                FormNote(
                    id="measure",
                    tone="info",
                    lines=["The outline is being measured."],
                    verdict=True,
                )
            ]
        if answer is None:
            return []
        if isinstance(answer, str):
            return [
                FormNote(
                    id="measure",
                    tone="error",
                    title="Not measured",
                    lines=[plain(answer, self.context.look)],
                    verdict=True,
                )
            ]
        if answer.passed:
            return [
                FormNote(
                    id="measure",
                    tone="ok",
                    verdict=True,
                    lines=["The outline passes every check."],
                )
            ]
        lines = []
        for failure in answer.failures:
            worded = said(failure.refusal(), self.context.look)
            if worded is None:
                lines.append(f"{failure.criterion}: {plain(failure.message, self.context.look)}")
            else:
                lines.append(f"{worded.title}: {worded.lines[0]}" if worded.lines else worded.title)
        lines.append("Move the outline at the marked point.")
        count = len(answer.failures)
        return [
            FormNote(
                id="measure",
                tone="error",
                title=f"{count} failed check{'s' if count != 1 else ''}",
                lines=lines,
                verdict=True,
            )
        ]

    def _charge(self) -> list[FormSection]:
        return [
            self.conservation(),
            self.built_over(),
            self.layer(),
            self.layers(),
            self.overlay(),
            *self.wedge(),
            self.residue(),
        ]

    def conservation(self) -> FormSection:
        view = self.meso.conservation() if self.usable else None
        if view is None:
            built = "charge" in self.stored
            line = (
                "This charge does not come from a structure, so it has no conservation check."
                if built
                else "The charge map is not built yet, so nothing is checked."
            )
            return FormSection(
                title="Conservation", notes=[FormNote(id="conservation", tone="info", lines=[line])]
            )
        legs = FormTable(
            id="legs",
            title="Conservation checks",
            columns=[],
            rows=[
                TableRow(
                    id=f"leg-{k}",
                    label=leg.name,
                    lines=[
                        (
                            f"Relative error: {self.text(leg.value)}. "
                            # The verdict keeps its mark: no line breaks between the two.
                            f"Limit: {self.text(leg.tolerance, exact=True)}. "
                            f"{leg.glyph}\u00a0{leg.word}"
                            if leg.value is not None
                            else leg.word
                        ),
                        *([leg.location] if leg.location else []),
                    ],
                )
                for k, leg in enumerate(meso.conservation_rows(view))
            ],
        )
        figures = FormTable(
            id="figures",
            title="Charges",
            columns=[],
            rows=[
                TableRow(
                    id=f"figure-{k}",
                    label=figure.name,
                    lines=[f"{self.text(figure.value, figure.unit)} {figure.of}".rstrip()],
                )
                for k, figure in enumerate(meso.conservation_figures(view))
            ],
        )
        return FormSection(title="Conservation", tables=[legs, figures])

    def layer(self) -> FormSection:
        model, held = self.meso, self.held
        built = "charge" in self.stored
        solid = model.solid_fraction() if built else None
        # Where the charge holds no solid fraction its layer is held, saying why.
        unheld = None if solid is not None or not built else meso.deployed_note(model, "dielectric")
        layer = FormField(
            id="look.layer",
            label="Layer",
            kind="choice",
            value=held.layer,
            choices=[
                Choice(value=key, label=label, held=unheld if key == "dielectric" else None)
                for key, label in LAYER_TITLES.items()
            ],
            held=None if built else "Build the charge map first.",
            help=LAYER_HELP,
            terms=TERMS["layer"],
        )
        width = self.field(TRANSITION)
        fields = [width, layer]
        shown = meso.map_range(model, held.layer, held.spans.get(held.layer)) if built else None
        if shown is not None:
            fields.append(
                FormField(
                    id="map.range",
                    label="Map range",
                    kind="number",
                    value=shown.value,
                    unit=shown.unit,
                    changed="value" if shown.typed else None,
                    resets=shown.typed,
                    hint=shown.hint,
                    help="The largest value of the colour scale, on both sides of zero.",
                )
            )
        notes = self.drawing() if built and held.layer in meso.LAYER_QUANTITIES else []
        process = (
            meso.render_of(model, meso.LAYER_QUANTITIES[held.layer])
            if built and held.layer in meso.LAYER_QUANTITIES
            else None
        )
        # A drawing that stopped unanswered is cancelled too: its record is then dropped, so the
        # layer chosen again draws anew.
        actions = (
            [Action(id="cancel-drawing", label="Cancel drawing")]
            if process is not None and (process.running or held.drawing == STOPPED)
            else []
        )
        tables = []
        if solid is not None and held.layer == "dielectric":
            dielectric = meso.dielectric(solid)
            notes.append(FormNote(id="dielectric", tone="info", lines=[dielectric.source]))
            tables.append(
                FormTable(
                    id="materials",
                    title="Materials",
                    columns=["Mean solid fraction", "Counts as"],
                    rows=[
                        TableRow(
                            id=f"material-{k}",
                            label=material,
                            lines=[self.text(mean, ""), BRANCHES.get(branch, branch)],
                        )
                        for k, (material, mean, branch) in enumerate(dielectric.means)
                    ],
                )
            )
        return FormSection(title="View", fields=fields, notes=notes, tables=tables, actions=actions)

    def drawing(self) -> list[FormNote]:
        # The drawing of the layer on the mesh: none yet, running, refused or ended.
        model, held = self.meso, self.held
        quantity = meso.LAYER_QUANTITIES[held.layer]
        drawn = DRAWN_WORDS[quantity]
        process = meso.render_of(model, quantity)
        elements = model.elements(quantity)
        if model.charge_record() is None or (quantity == "chi" and model.solid_fraction() is None):
            line = meso.deployed_note(model, held.layer)
        elif elements is None and process is not None and process.running:
            step = held.drawing_step
            line = (
                f"Drawing {drawn}\N{HORIZONTAL ELLIPSIS}"
                if step is None
                else f"Drawing {drawn}: step {step.index} of {step.count}, "
                f"{step.words[:1].lower()}{step.words[1:]}\N{HORIZONTAL ELLIPSIS}"
            )
        elif elements is None and held.drawing is not None:
            return [
                FormNote(
                    id="drawing",
                    tone="error",
                    title=f"{drawn[:1].upper()}{drawn[1:]} not drawn",
                    lines=[plain(held.drawing, self.context.look)],
                )
            ]
        elif elements is not None:
            # The drawing's end is said as its start is: the pane's status reads a changed note.
            line = f"{drawn[:1].upper()}{drawn[1:]} is drawn."
        else:
            return []
        return [FormNote(id="drawing", tone="info", lines=[line])]

    def overlay(self) -> FormSection:
        overlay, built = self.held.overlay, "charge" in self.stored
        unit, factor = self.context.look.unit(VOLUME_UNIT)
        rows = []
        for which, title in OVERLAY_TITLES.items():
            on = which in overlay.shown
            # In a sentence the title's first letter alone is lowered: "charge in 3D".
            named = title[:1].lower() + title[1:]
            fields = []
            if on and overlay.peaks is not None:
                fields.append(
                    FormField(
                        id=f"overlay.{which}",
                        label=f"Level, {named}",
                        kind="number",
                        value=float(f"{overlay.shown[which] * factor:.3g}"),
                        unit=unit,
                        changed="value"
                        if overlay.levels is not None
                        and overlay.shown[which] != overlay.levels[which]
                        else None,
                        resets=True,
                        hint=f"Largest {meso.figures(overlay.peaks[which] * factor)} {unit}.",
                    )
                )
            rows.append(
                TableRow(
                    id=which,
                    label=title,
                    lines=["Drawn at plus and minus its level." if on else "Not drawn."],
                    fields=fields,
                    pressed=on,
                    actions=[
                        Action(
                            id=f"overlay:{which}",
                            label=f"{'Hide' if on else 'Show'} {named}",
                            held=None if built else "Build the charge map first.",
                        )
                    ],
                )
            )
        least = self.text(OVERLAY_SMOOTHING_NM, "nm", exact=True)
        lines = [
            f"The charge of each atom is smoothed to at least {least} and drawn at plus and minus "
            "a level."
        ]
        return FormSection(
            title="Overlay",
            notes=[FormNote(id="overlay", tone="info", lines=lines)] if built else [],
            tables=[FormTable(id="volumes", columns=["Volume"], rows=rows)],
        )

    def wedge(self) -> list[FormSection]:
        # The overlay's rows come first; the wedge they are cut to is said under them.
        if not (self.held.subunit and self.held.overlay.shown):
            return []
        return [FormSection(notes=[FormNote(id="wedge", tone="info", lines=[WEDGE])])]

    def residue(self) -> FormSection:
        held = self.held
        charges = self.meso.charges() if "charge" in self.stored else None
        if charges is None:
            return FormSection(title="Residue")
        picked = (
            f"Residue {held.residue}. Select another on the map, the molecule or Residues."
            if held.residue
            else "Select a residue on the map, the molecule or Residues."
        )
        linked = (
            "The map, the molecule and Residues are linked."
            if held.linked
            else "Not linked. A click on the map or the molecule selects nothing."
        )
        actions = [
            Action(
                id="unlink" if held.linked else "link", label="Unlink" if held.linked else "Link"
            )
        ]
        if held.residue:
            actions.append(Action(id="unpick", label="Clear selection"))
        if held.charge_point is not None:
            actions.append(Action(id="clear-probe", label="Clear probe"))
        return FormSection(
            title="Residue",
            notes=[FormNote(id="residue", tone="info", lines=[picked, linked])],
            actions=actions,
        )
