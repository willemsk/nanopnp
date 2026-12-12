"""The Meso suite's tool pages: a continuum model's pore and charge, drawn from its molecule."""

from __future__ import annotations

import json
import shutil
import tempfile
from collections.abc import Callable
from pathlib import Path
from typing import ClassVar, Literal, cast
from urllib.parse import urlencode

from nicegui import context, events, run, ui
from nicegui.elements.mixins.text_element import TextElement

from nanopnp.charge.fields import ChargeFieldError
from nanopnp.core.errors import InvalidValueError, NanopnpError
from nanopnp.gui.assess import (
    Assessed,
    AssessFailed,
    Assessment,
    AssessProcess,
    AssessRequest,
    Seeded,
)
from nanopnp.gui.geometry import ProfileEditor
from nanopnp.gui.render import RenderedElements, RenderFailed
from nanopnp.gui.web import meso
from nanopnp.gui.web.checks import POINT_GROUP
from nanopnp.gui.web.continuum import SUPPLIED
from nanopnp.gui.web.continuum_tools import _ContinuumPane, _keyed, _mapping
from nanopnp.gui.web.frame import Views, heading
from nanopnp.gui.web.meso import (
    IMAGE_TITLES,
    MOVED_LISTED,
    MOVED_TITLES,
    OVERLAY_TITLES,
    PORE_TOOLS,
    MesoLook,
    MesoModel,
    science,
)
from nanopnp.gui.web.molview import (
    MOVED_COLOURS,
    REPRESENTATIONS,
    Representation,
    study_side_view,
)
from nanopnp.gui.web.plane import IMAGES, STAGE_THREE
from nanopnp.gui.web.screens import Tool
from nanopnp.gui.web.shell import Shell
from nanopnp.gui.web.tools import charge_colours
from nanopnp.io.models import Kind
from nanopnp.io.project import STORE_FOLDER
from nanopnp.plot.data import OVERLAY_SMOOTHING_NM

__all__ = ["meso_page"]


class _MesoPane(_ContinuumPane):
    """A Meso tool's page: the molecule cut at its axis beside its (r, z) reduction."""

    kind: ClassVar[str] = "meso"
    model_kind: ClassVar[Kind] = "continuum"
    model_type: ClassVar[type[MesoModel]] = MesoModel

    def __init__(self, shell: Shell, tool: Tool, built: Views, focus: str) -> None:
        super().__init__(shell, tool, built, focus)
        self.look["image"] = "density" if tool.id == "density" else "mean"
        self.vertex: int | None = None
        self.assess: AssessProcess | None = None
        self.assessed: Assessment | str | None = None
        self.folder = Path()
        self.edit_box: ui.column
        self.vertex_r: ui.number
        self.vertex_z: ui.number
        self.near_box: ui.column
        self.point_r: ui.number
        self.point_z: ui.number
        self.point: tuple[float, float] | None = None
        # The residues nearest the point, read off the loop: a list drawn again reads none.
        self.near: list[tuple[str, float]] = []
        self.charge_box: ui.column
        self.layer: Literal["lattice", "deployed"] = "lattice"
        self.residue = ""
        self.linked = True
        self.drawn_render: str | None = None
        self.overlay = meso.Overlay()
        self.computing = False
        # Each layer's typed scale, in its own unit; None opens on the layer's clip.
        self.spans: dict[str, float | None] = {"lattice": None, "deployed": None}
        self.range_mark: ui.label
        self.range_reset: ui.button

    @property
    def meso(self) -> MesoModel | None:
        """The continuum model as Meso reads it, over its molecular model."""
        return cast("MesoModel | None", self.model)

    def subject(self) -> str:
        model = self.model
        if self.project is None or model is None:
            return super().subject()
        return f"Continuum model {model.name}"

    def before_fields(self) -> None:
        if self.tool.id == "outline":
            self.outline_verdict()
        self.built_over()

    def own_status(self) -> None:
        model = self.model
        if model is None:
            return
        molecular = model.molecular()
        if self.tool.id in PORE_TOOLS and "contour" not in self.walked:
            said = SUPPLIED.get(self.supplied or "", "reads no structure")
            lead = f"This model {said}, so stages 2 to 4 do not run. Draw and edit the outline"
            if self.tool.id == "outline":
                ui.label(f"{lead} here.")
            else:
                # A pointer to another place is a link.
                with ui.element("p"):
                    ui.label(f"{lead} in ").classes("inline")
                    ui.link("Outline", "/meso/outline").props("data-control=meso-outline-link")
                    ui.label(".").classes("inline")
        elif molecular is not None:
            ui.label(f"Built over molecular model {molecular}, outside any study.")
        else:
            ui.label("The project holds no molecular model for this model to be drawn from.")

    def signature(self) -> object:
        model = self.meso
        editing = model is not None and model.editor() is not None
        if model is None or self.tool.id != "charge":
            return editing
        record = model.charge_record()
        return [editing, str(record) if record else None, self.drawn_render]

    def readout(self) -> list[tuple[str, str, Callable[[], None] | None]]:
        model = self.model
        if model is None or self.tool.id != "outline":
            return []
        held = model.artefacts()
        if "contour" not in held:
            return []
        # The vertices and the narrowest radius lead the pane, with stage 4's verdict.
        summary = held["contour"].summary
        return [("Smallest feature", self.text(summary.get("min_feature_size_nm"), "nm"), None)]

    def after_refresh(self) -> None:
        if self.tool.id == "charge":
            self.show_charge()

    # -- the sections ---------------------------------------------------------------------------

    def representation(self) -> Representation:
        """Return how Mol* draws the structure on this tool: the user's choice, else its default."""
        chosen = self.shell.looks.get(f"meso/{self.tool.id}", "")
        model = self.meso
        if model is None:
            return "cartoon"
        return meso.representation(model, chosen)

    def meso_look(self) -> MesoLook:
        """Return what the views show, as the shared Meso logic reads it."""
        return MesoLook(
            tool=self.tool.id,
            image=str(self.look["image"]),
            residue=self.residue,
            positive=charge_colours(self.shell),
            representation=self.representation(),
            overlay=self.overlay.drawn(),
            layer=self.layer,
            span=self.spans[self.layer],
            point=self.point,
        )

    def structure_row(self) -> None:
        with self.named("Structure"):
            ui.select(
                dict(REPRESENTATIONS),
                value=self.representation(),
                on_change=lambda e: self.represent(str(e.value)),
            ).props(
                "dense outlined options-dense data-control=view-representation "
                'aria-label="Structure"'
            ).set_enabled(bool(self.scene_key()))

    async def represent(self, representation: str) -> None:
        if representation in REPRESENTATIONS:
            self.shell.looks[f"meso/{self.tool.id}"] = representation
            await self.show()

    def density_section(self) -> None:
        self.picture_choice(IMAGES, "Drawn", "density")
        heading("Atoms near a point", 2)
        # The picture's click, typed: a point named from the keyboard.
        usable = self.model is not None and "density" in self.walked
        with self.named("Point, r"):
            self.point_r = ui.number(suffix="nm", step=0.1).props(
                'dense outlined data-control=density-r aria-label="r of the point, in nm"'
            )
            self.point_r.set_enabled(usable)
        with self.named("Point, z"):
            self.point_z = ui.number(suffix="nm", step=0.1).props(
                'dense outlined data-control=density-z aria-label="z of the point, in nm"'
            )
            self.point_z.set_enabled(usable)
        ui.button("Name residues", on_click=self.name_typed).props(
            "outline dense no-caps data-control=density-name"
        ).set_enabled(usable)
        self.near_box = ui.column().classes("w-full gap-1").props("data-control=density-near")
        self.show_near()

    def outline_section(self) -> None:
        self.picture_choice(STAGE_THREE, "Drawn under the outline", "symmetry")
        self.outline_editor()

    def outline_verdict(self) -> None:
        held = {} if self.model is None or not self.usable() else self.model.artefacts()
        if "contour" not in held:
            return
        # A stored outline passed stage 4's checks: the stage refuses one that does not.
        summary = held["contour"].summary
        narrowest = _mapping(summary.get("constriction"))
        ui.label(
            f"✓ Stage 4's checks passed: narrowest radius {self.text(narrowest.get('r_nm'), 'nm')} "
            f"at z = {self.text(narrowest.get('z_nm'), 'nm')}, "
            f"{summary.get('vertex_count', '?')} vertices."
        ).classes("state-ok").props("data-control=contour-verdict")

    def picture_choice(self, images: tuple[str, ...], label: str, stage: str) -> None:
        """Draw the point group, the picture the view draws and the structure's look."""
        case = None if self.model is None else self.model.case()
        if case is not None and case.structure is not None:
            group = case.structure.symmetry.point_group
            with self.named("Point group"):
                ui.link(
                    f"{group}, set in Prepare",
                    f"/molecular/prepare?field={POINT_GROUP}",
                ).props("data-control=geometry-point-group")
        heading("View", 2)
        with self.named(label):
            ui.select(
                {name: IMAGE_TITLES[name] for name in images},
                value=self.look["image"],
                on_change=lambda e: self.restyle("image", str(e.value)),
            ).props(
                'dense outlined options-dense data-control=plane-image aria-label="Picture"'
            ).set_enabled(self.model is not None and stage in self.walked)
        self.structure_row()

    def outline_editor(self) -> None:
        """Draw the outline's editor."""
        heading("Outline", 2)
        self.edit_box = ui.column().classes("w-full gap-1").props("data-control=contour-edit")
        self.show_edit()
        ui.label(
            "Later: the pore's (r, z) domain drawn by hand, with lines, arcs and booleans, "
            "comes with the sketcher in a later phase."
        ).classes("later later-banner")

    # -- the outline's editor ----------------------------------------------------------

    def measurable(self) -> bool:
        """Say whether an edit can be measured: the model walks stages 2 to 4 over a structure."""
        return self.meso is not None and meso.measurable(self.meso)

    @_keyed
    def show_edit(self) -> None:
        self.edit_box.clear()
        model = self.model
        with self.edit_box:
            if model is None:
                ui.label("No continuum model is open, so there is no outline to edit.").classes(
                    "later"
                )
                return
            editor = model.editor()
            if editor is None:
                with ui.row().classes("items-center no-wrap"):
                    # An outline is there to edit once stage 4 is built, or where it is supplied.
                    outlined = model.profile() is not None or (
                        model.states().get("contour") == "built"
                    )
                    ui.button("Edit outline", on_click=self.start_edit).props(
                        "outline dense no-caps data-control=contour-start"
                    ).set_enabled(self.usable() and outlined and not self.assessing())
                    if self.measurable():
                        mapped = model.states().get("symmetry") == "built"
                        ui.button("Seed from the map", on_click=self.seed).props(
                            "outline dense no-caps data-control=contour-seed"
                        ).set_enabled(self.usable() and mapped and not self.assessing())
                if self.measurable():
                    ui.label(
                        "Edit the built outline. If stage 4 blocks the outline, Seed from the "
                        "map traces a loop from the stored map to edit."
                    ).classes("later")
                self.show_assessment()
                return
            parent = (
                "stage 4's outline"
                if editor.parent_name.startswith("contour-")
                else f"the outline {editor.parent_name}"
            )
            state = (
                f"Editing {parent}: {len(editor.vertices)} vertices, edited; not saved."
                if editor.changed
                else f"Editing {parent}: no change yet."
            )
            ui.label(state).props("data-control=contour-state")
            with ui.row().classes("items-center no-wrap"):
                ui.button(icon="sym_o_undo", on_click=self.undo).props(
                    'flat dense aria-label="Undo the last edit" data-control=contour-undo'
                ).set_enabled(editor.can_undo)
                ui.button(icon="sym_o_redo", on_click=self.redo).props(
                    'flat dense aria-label="Redo the edit undone" data-control=contour-redo'
                ).set_enabled(editor.can_redo)
                ui.button("Delete vertex", on_click=self.delete_vertex).props(
                    "outline dense no-caps data-control=contour-delete"
                ).set_enabled(self.vertex is not None)
                ui.button("Measure", on_click=self.measure_edit).props(
                    "outline dense no-caps data-control=contour-measure"
                ).set_enabled(self.measurable() and not self.assessing())
            if self.vertex is not None and self.vertex < len(editor.vertices):
                r, z = editor.vertices[self.vertex]
                # One row each, as the pane's values: side by side they leave no width to read.
                with self.named(f"Vertex {self.vertex}, r"):
                    self.vertex_r = ui.number(value=round(r, 4), suffix="nm", step=0.01).props(
                        'dense outlined data-control=contour-r aria-label="r of the vertex, in nm"'
                    )
                with self.named(f"Vertex {self.vertex}, z"):
                    self.vertex_z = ui.number(value=round(z, 4), suffix="nm", step=0.01).props(
                        'dense outlined data-control=contour-z aria-label="z of the vertex, in nm"'
                    )
                ui.button("Move vertex", on_click=self.move_vertex).props(
                    "outline dense no-caps data-control=contour-move"
                )
            else:
                ui.label(
                    "Pick a vertex in the view to move or delete it; double-click an edge to "
                    "insert one."
                ).classes("later")
            problem = editor.problem
            if problem is not None:
                self.card("warn", "The loop would not load", problem, None)
            if not self.measurable():
                ui.label(
                    "This model reads no structure to measure an edit against; a study that "
                    "pairs it with a molecular model runs the checks."
                ).classes("later")
            self.show_assessment()
            with ui.row().classes("items-center no-wrap"):
                ui.button("Discard edit…", on_click=self.ask_discard).props(
                    "flat dense no-caps data-control=contour-discard"
                )
                ui.button("Save edit…", on_click=self.ask_save).props(
                    "unelevated dense no-caps color=primary data-control=contour-save"
                ).set_enabled(problem is None and editor.changed)
            self.show_moved()

    def show_assessment(self) -> None:
        said = self.assessed
        if said is None:
            if self.assessing():
                ui.label("Measuring the loop…").props("role=status")
            return
        if isinstance(said, str):
            self.card("err", "Not measured", said, None)
            return
        if said.passed:
            ui.label("✓ The loop meets every check of stage 4.").classes("state-ok")
            return
        for refusal in said.failures:
            self.card("err", f"Fails the {refusal.criterion} check", refusal.message, None)

    def assessing(self) -> bool:
        return self.assess is not None and self.assess.running

    def start_assess(self, vertices: tuple[tuple[float, float], ...] | None) -> None:
        model = self.model
        case = None if model is None else model.case()
        # One that ended is still held until the next tick reads its answer and removes its folder.
        if model is None or case is None or self.assess is not None:
            return
        self.folder = Path(tempfile.mkdtemp(prefix="nanopnp-assess-"))
        written = self.folder / f"{model.name}.case.yaml"
        written.write_text(case.dumps(), encoding="utf-8")
        self.assess = AssessProcess(
            AssessRequest(
                case=str(written), store=str(model.project.root / STORE_FOLDER), vertices=vertices
            )
        )
        self.assessed = None
        self.assess.start()
        self.show_edit()

    async def poll_assess(self) -> None:
        if self.assess is None or self.model is None:
            return
        ended = not self.assess.running
        for event in self.assess.drain():
            if isinstance(event, Assessed):
                self.assessed = event.assessment
            elif isinstance(event, Seeded):
                seed = event.seed
                self.model.hold_edit(
                    ProfileEditor.from_seed(seed.vertices, digest=seed.digest, name=seed.name)
                )
                self.assessed = seed.assessment
            elif isinstance(event, AssessFailed):
                self.assessed = event.message
            ended = True
        if ended:
            self.assess = None
            shutil.rmtree(self.folder, ignore_errors=True)
            self.show_edit()
            self.refresh()
            await self.show()

    async def start_edit(self) -> None:
        if self.model is None:
            return
        try:
            self.model.start_edit()
        except (InvalidValueError, ValueError) as error:
            ui.notify(str(error), type="negative", multi_line=True)
            return
        # The refresh deletes the button this click came from, and with it the slot's client.
        client = context.client
        await self.edited()
        # The editor opens at the pane's foot: bring it into view.
        client.run_javascript(
            "document.querySelector('[data-control=contour-edit]')"
            "?.scrollIntoView({block: 'start', behavior: 'smooth'})"
        )

    def seed(self) -> None:
        self.start_assess(None)

    def measure_edit(self) -> None:
        editor = None if self.model is None else self.model.editor()
        if editor is not None:
            self.start_assess(tuple(editor.vertices))

    async def edited(self) -> None:
        self.assessed = None
        # The view first: the control that asked runs its script in its own slot, which the
        # box's rebuild deletes.
        await self.show()
        self.show_edit()
        self.refresh()

    async def undo(self) -> None:
        editor = None if self.model is None else self.model.editor()
        if editor is not None and editor.undo():
            await self.edited()

    async def redo(self) -> None:
        editor = None if self.model is None else self.model.editor()
        if editor is not None and editor.redo():
            await self.edited()

    async def move_vertex(self) -> None:
        editor = None if self.model is None else self.model.editor()
        r, z = self.vertex_r.value, self.vertex_z.value
        if editor is None or self.vertex is None or r is None or z is None:
            return
        editor.move(self.vertex, float(r), float(z))
        await self.edited()

    async def delete_vertex(self, index: int | None = None) -> None:
        editor = None if self.model is None else self.model.editor()
        chosen = self.vertex if index is None else index
        if editor is None or chosen is None:
            return
        try:
            editor.delete(chosen)
        except InvalidValueError as error:
            ui.notify(str(error), type="warning", multi_line=True)
            return
        self.vertex = None
        await self.edited()

    def ask_discard(self) -> None:
        with ui.dialog() as dialog, ui.card().classes("dialog").props("data-control=confirm"):
            heading("Discard the edit?", 2)
            ui.label("The edited outline is not saved; the model keeps its own.")
            with ui.row().classes("justify-end w-full"):
                ui.button("Cancel", on_click=dialog.close).props("flat no-caps autofocus")
                ui.button("Discard edit", on_click=lambda: self.discard(dialog)).props(
                    "no-caps color=negative data-control=confirm-accept"
                )
        dialog.open()

    async def discard(self, dialog: ui.dialog) -> None:
        dialog.close()
        if self.model is not None:
            self.model.drop_edit()
        self.vertex = None
        await self.edited()

    def ask_save(self) -> None:
        if self.model is None:
            return
        with ui.dialog() as dialog, ui.card().classes("dialog").props("data-control=contour-ask"):
            heading("Save the edit as a continuum model", 2)
            ui.label(
                "The new model supplies the edited outline as inputs.profile. A study runs it with "
                "its molecular model's structure and charge."
            ).classes("later")
            name = ui.input("Name", value=f"{self.model.name}-edit").props(
                "autofocus outlined dense data-control=contour-name"
            )
            with ui.row().classes("justify-end w-full"):
                ui.button("Cancel", on_click=dialog.close).props("flat no-caps")
                ui.button("Save", on_click=lambda: self.save_edit(dialog, name)).props(
                    "unelevated no-caps color=primary data-control=contour-save-accept"
                )
        dialog.open()

    def save_edit(self, dialog: ui.dialog, name: ui.input) -> None:
        model = self.model
        chosen = str(name.value or "").strip()
        if model is None or not chosen:
            name.error = "Give the new model a name."
            return
        try:
            model.save_edit(chosen)
        except (NanopnpError, ValueError) as error:
            name.error = str(error).replace(f"{model.project.root}/", "")
            return
        dialog.close()
        model.project.window.open_item(f"continuum/{chosen}")
        ui.run_javascript("window.location.assign('/meso/outline')")

    # -- the view's events ---------------------------------------------------------

    async def on_plane_insert(self, event: events.GenericEventArguments) -> None:
        editor = None if self.model is None else self.model.editor()
        if editor is None or self.tool.id != "outline":
            return
        self.vertex = editor.insert(int(event.args.get("edge", 0)))
        await self.edited()

    async def on_plane_delete(self, event: events.GenericEventArguments) -> None:
        if self.tool.id == "outline":
            await self.delete_vertex(int(event.args.get("index", 0)))

    # -- Charge map --------------------------------------------------------------------------

    def charge_section(self) -> None:
        self.charge_box = ui.column().classes("w-full gap-2").props("data-control=charge-pane")

    def held_overlay(self) -> None:
        """Clear the overlay where the charge it was computed from is no longer the model's."""
        if self.meso is not None:
            self.overlay.held(self.meso)

    def show_charge(self) -> None:
        model = self.meso
        self.held_overlay()
        self.charge_box.clear()
        with self.charge_box:
            if model is None:
                return
            with ui.row().classes("items-center no-wrap"):
                toggle = ui.toggle(
                    {"lattice": "Lattice map", "deployed": "Deployed on the mesh"},
                    value=self.layer,
                    on_change=lambda e: self.choose_layer(str(e.value)),
                ).props('dense no-caps data-control=charge-layer aria-label="Charge layer"')
                toggle.set_enabled(model.artefacts().get("charge") is not None)
            charges = model.charges()
            if charges is not None:
                # A link only where the residues are on the map.
                with ui.row().classes("items-center no-wrap"):
                    ui.badge(
                        "Map, molecule and list linked" if self.linked else "Not linked"
                    ).props("data-control=charge-link-state")
                    ui.button("Unlink" if self.linked else "Link", on_click=self.toggle_link).props(
                        "flat dense no-caps data-control=charge-link"
                    )
            if charges is None:
                said = (
                    "Correct the value the message above names, then build the charge."
                    if model.problem() is not None
                    else "Build the charge map to see it."
                    if model.artefacts().get("charge") is None
                    else "The charge does not come from a structure, so no residue is linked."
                )
                ui.label(said).classes("later").props("data-control=charge-residue")
            else:
                picked = (
                    f"Residue {self.residue}. Pick another on the map, the molecule or the list."
                    if self.residue
                    else "Pick a residue on the map, the molecule or the list."
                )
                ui.label(picked).props("data-control=charge-residue role=status")
                listed = charges.residues()
                counted = (
                    "1 charged residue" if len(listed) == 1 else f"{len(listed)} charged residues"
                )
                ui.label(f"{counted}, each named once with its copies.").classes(
                    "field-hint"
                ).props("data-control=charge-strip-count")
                with (
                    ui.element("div")
                    .classes("charge-strip")
                    .props('role=group aria-label="Charged residues"')
                ):
                    for key, name, charge_e, copies in listed:
                        # Its sign beside its name: the list is read for where the charge is. A
                        # charge between whole ones, as half the frames', keeps its tenth.
                        whole = abs(charge_e - round(charge_e)) < 0.05
                        sign = f"{charge_e:+.{0 if whole else 1}f}".replace("-", "\u2212")
                        each = f", each of {copies} copies" if copies > 1 else ""
                        ui.button(
                            f"{key} {name} {sign}", on_click=lambda _, k=key: self.select(k)
                        ).props(
                            f"flat dense no-caps data-control=charge-strip-item "
                            f"aria-pressed={'true' if key == self.residue else 'false'} "
                            f'title="{name} {key}, {charge_e:+.2f} e{each}"'
                        ).classes("strip-item")
            self.view_rows()
            self.overlay_rows()
            self.conservation_rows()
            self.render_note()

    def view_rows(self) -> None:
        model = self.meso
        heading("View", 2)
        self.structure_row()
        shown = None if model is None else meso.map_range(model, self.layer, self.spans[self.layer])
        if shown is None:
            return
        factor, typed_in, typed = shown.factor, shown.unit, shown.typed
        with ui.element("div").classes("field-row"):
            # A typed range is marked as a changed value is, with its reset to the clip.
            self.range_mark = ui.label("\u25c6").classes("changed mark").props("aria-hidden=true")
            if not typed:
                self.range_mark.classes(add="invisible")
            ui.label("Map range").classes("field-label")
            with ui.row().classes("items-center no-wrap"):
                ui.number(
                    value=shown.value,
                    min=0.0,
                    format="%.3g",
                    suffix=typed_in,
                    on_change=lambda e, f=factor: self.set_span(e.value, f),
                ).props(
                    f"dense outlined data-control=charge-range "
                    f'aria-label="How far the colour scale runs each side of zero, in {typed_in}"'
                )
                self.range_reset = ui.button(icon="sym_o_undo", on_click=self.reset_span).props(
                    'flat dense aria-label="Reset the map range" data-control=reset-charge-range'
                )
                if not typed:
                    self.range_reset.classes(add="invisible")
        ui.label(shown.hint).classes("field-hint").props("data-control=charge-range-hint")

    async def set_span(self, value: object, factor: float) -> None:
        if not isinstance(value, int | float) or value <= 0:
            return
        self.spans[self.layer] = float(value) * factor
        # Marked in place: the field keeps its focus while a range is typed.
        self.range_mark.classes(remove="invisible")
        self.range_reset.classes(remove="invisible")
        await self.redraw()

    async def reset_span(self) -> None:
        self.spans[self.layer] = None
        await self.redraw()
        self.shown_state = ""
        self.refresh()

    def overlay_rows(self) -> None:
        model = self.meso
        heading("Overlay", 2)
        built = model is not None and model.artefacts().get("charge") is not None
        if built:
            ui.label(
                f"Smoothed to {self.text(OVERLAY_SMOOTHING_NM, 'nm')}: each charged atom's "
                "Gaussian widened to at least that width, drawn over the structure at plus and "
                "minus a level."
            ).classes("later").props("data-control=overlay-smoothing")
        if self.computing:
            ui.label("Computing the overlay…").props("role=status data-control=overlay-busy")
        for which, title in OVERLAY_TITLES.items():
            with ui.row().classes("items-center no-wrap"):
                ui.checkbox(
                    title,
                    value=which in self.overlay.shown,
                    on_change=lambda e, w=which: self.toggle_overlay(w, bool(e.value)),
                ).props(f"dense data-control=overlay-{which}").set_enabled(
                    built and not self.computing
                )
                peaks = self.overlay.peaks
                if which in self.overlay.shown and peaks is not None:
                    level = (
                        ui.number(
                            value=float(f"{self.overlay.shown[which]:.3g}"),
                            min=0.0,
                            format="%.3g",
                            suffix="e nm⁻³",
                            on_change=lambda e, w=which: self.set_level(w, e.value),
                        )
                        .props(
                            f"dense outlined data-control=overlay-level-{which} "
                            f'aria-label="{title}: the isosurfaces\' level, in e nm⁻³"'
                        )
                        .style("width: 9rem")
                    )
                    level.props(f'title="Largest magnitude {peaks[which]:.3g} e nm⁻³"')

    async def toggle_overlay(self, which: str, on: bool) -> None:
        model = self.meso
        if model is None:
            return
        # A redraw deletes the checkbox that asked, and its slot: what follows runs in the box's.
        with self.charge_box:
            if on and self.overlay.peaks is None:
                self.computing = True
                self.show_charge()
                try:
                    shown = await run.io_bound(model.volumes)
                except ChargeFieldError as error:
                    shown, refused = None, f"The overlay is refused by {error}."
                else:
                    refused = "This model deposits no charge to overlay."
                self.computing = False
                if shown is None:
                    ui.notify(refused, type="warning")
                    self.show_charge()
                    return
                self.overlay.read(shown)
            self.overlay.show(which, on)
            self.show_charge()
            await self.show()

    async def set_level(self, which: str, value: object) -> None:
        if which not in self.overlay.shown or not isinstance(value, int | float) or value <= 0:
            return
        self.overlay.shown[which] = float(value)
        await self.show()

    def conservation_rows(self) -> None:
        model = self.meso
        view = None if model is None else model.conservation()
        heading("Conservation", 2)
        if view is None:
            built = model is not None and model.artefacts().get("charge") is not None
            said = (
                "The charge record holds no conservation check: no structure deposits it."
                if built
                else "No charge is built, so nothing is checked yet."
            )
            ui.label(said).classes("later")
            return
        with ui.element("table").classes("view-table legs").props("data-control=charge-legs"):
            with ui.element("thead"), ui.element("tr"):
                for text in ("Leg", "Relative error", "Tolerance", "Verdict"):
                    TextElement(tag="th", text=text).props("scope=col")
            with ui.element("tbody"):
                for leg in meso.conservation_rows(view):
                    with ui.element("tr"):
                        # Where the leg is worst, under its name: the pane holds four columns.
                        with ui.element("td"):
                            ui.label(leg.name)
                            if leg.location:
                                ui.label(leg.location).classes("field-hint")
                        TextElement(tag="td", text="" if leg.value is None else science(leg.value))
                        TextElement(
                            tag="td",
                            text="" if leg.tolerance is None else science(leg.tolerance, 1),
                        )
                        # The verdict's glyph and word, in its state's colour.
                        TextElement(tag="td", text=f"{leg.glyph} {leg.word}".strip()).classes(
                            f"state-{leg.state}"
                        )
        with ui.element("dl").classes("readout-list").props("data-control=charge-figures"):
            for figure in meso.conservation_figures(view):
                TextElement(tag="dt", text=figure.name)
                shown = (
                    f"{figure.value:.3g} %"
                    if figure.unit == "%"
                    else f"{figure.value:.3g}"
                    if not figure.unit
                    else f"{figure.value:+.4f} {figure.unit}"
                )
                TextElement(tag="dd", text=shown)

    def render_note(self) -> None:
        model = self.meso
        if model is None or self.layer != "deployed":
            return
        record = model.charge_record()
        process = meso.render_of(model)
        if record is None:
            ui.label("Build the charge map: the deployed charge is read from its record.")
        elif model.elements() is None and process is not None and process.running:
            ui.label("Drawing the deployed charge…").props("role=status")

    async def choose_layer(self, layer: str) -> None:
        self.layer = "deployed" if layer == "deployed" else "lattice"
        if self.layer == "deployed":
            self.start_render()
        await self.redraw()
        self.shown_state = ""
        self.refresh()

    def start_render(self) -> None:
        if self.meso is not None:
            meso.start_render(self.meso)

    # -- Density's point ---------------------------------------------------------------------

    def show_near(self) -> None:
        self.near_box.clear()
        model = self.meso
        atoms = None if model is None else model.residue_atoms()
        with self.near_box:
            if not self.near:
                ui.label(
                    "Click the picture, or type a point, to name the residues whose atoms reach "
                    "it first at any angle about the axis: stage 2's density is a union of its "
                    "atoms, so each is ranked by its distance in (r, z), in its own atom's "
                    "kernel width."
                ).classes("later")
                return
            for key, widths in self.near:
                named = f"{key} {'' if atoms is None else atoms.name(key)}".strip()
                copies = 0 if atoms is None else len(atoms.copies(key))
                each = f", each of {copies} copies" if copies > 1 else ""
                ui.button(
                    f"{named}  {float(widths):.1f} widths",
                    on_click=lambda _, k=key: self.select(k),
                ).props(
                    "flat dense no-caps align=left data-control=density-near-item "
                    f"aria-pressed={'true' if key == self.residue else 'false'} "
                    f'title="{named}: its nearest atom {float(widths):.2f} kernel widths '
                    f'away{each}"'
                ).classes("strip-item")

    # -- the atoms an edit moves -------------------------------------------------------------

    def show_moved(self) -> None:
        model = self.meso
        atoms = None if model is None else model.residue_atoms()
        moved = None if model is None else model.moved()
        if model is None or atoms is None or moved is None:
            return
        listed = meso.residues(model, MesoLook(tool="outline")).rows
        with ui.column().classes("w-full gap-1").props("data-control=contour-moved"):
            for which, title in MOVED_TITLES.items():
                rows = [row for row in listed if row.cells[1] == title]
                # The heading's swatch is the colour Mol* marks these residues in.
                with ui.row().classes("items-center no-wrap gap-2"):
                    ui.element("span").classes("swatch").style(
                        f"background:{MOVED_COLOURS[which]}"
                    ).props("aria-hidden=true")
                    heading(title, 3)
                if not rows:
                    ui.label("No atom crosses the outline this way.").classes("later")
                    continue
                for row in rows[:MOVED_LISTED]:
                    named, _, copies, counted, charge_e = row.cells
                    each = f", each of {copies:.0f} copies" if float(copies) > 1 else ""
                    sign = f"{float(charge_e):+.2f}".replace("-", "\u2212")
                    ui.button(
                        f"{named}  {float(counted):.1f} atoms, {sign} e",
                        on_click=lambda _, k=row.key: self.select(k),
                    ).props(
                        "flat dense no-caps align=left data-control=contour-moved-item "
                        f"aria-pressed={'true' if row.key == self.residue else 'false'} "
                        f'title="{named}: per copy and frame{each}"'
                    ).classes("strip-item")
                if len(rows) > MOVED_LISTED:
                    ui.label(f"and {len(rows) - MOVED_LISTED} more residues.").classes("later")

    # -- the views' events -------------------------------------------------------------------

    def listen(self) -> None:
        super().listen()
        self.built.listen("plane_insert", self.on_plane_insert)
        self.built.listen("plane_delete", self.on_plane_delete)
        self.built.listen("plane_point", self.on_point)
        self.built.listen("mol_pick", self.on_mol)

    def on_plane_pick(self, event: events.GenericEventArguments) -> None:
        layer, index = str(event.args.get("layer", "")), int(event.args.get("index", 0))
        if layer == "contour" and self.tool.id == "outline":
            self.vertex = index
            self.show_edit()
            return
        super().on_plane_pick(event)

    async def on_point(self, event: events.GenericEventArguments) -> None:
        model = self.meso
        if model is None:
            return
        r, z = float(event.args["r"]), float(event.args["z"])
        if self.tool.id == "density":
            # The section's x is r on its right half; its left half is the same pore.
            self.point_r.set_value(round(abs(r), 3))
            self.point_z.set_value(round(z, 3))
            await self.name_near(abs(r), z)
            return
        charges = model.charges()
        if charges is None or not self.linked:
            return
        found = charges.at(r, z)
        if found:
            await self.select(found[0][0])

    async def name_typed(self) -> None:
        r, z = self.point_r.value, self.point_z.value
        if r is not None and z is not None:
            await self.name_near(abs(float(r)), float(z))

    async def name_near(self, r: float, z: float) -> None:
        model = self.meso
        if model is None:
            return
        self.point = (r, z)
        # A first read gathers the structure's atoms: off the loop, so the window stays live.
        self.near = await run.io_bound(meso.near, model, r, z)
        self.show_near()
        if self.near:
            await self.select(self.near[0][0])

    async def on_mol(self, event: events.GenericEventArguments) -> None:
        if self.tool.id != "charge" or self.linked:
            await self.select(str(event.args.get("key", "")), move=False)

    def group(self, key: str) -> tuple[str, tuple[str, ...]] | None:
        """Return the key a residue is named by and its copies' keys, or None where none is."""
        return None if self.meso is None else meso.group(self.meso, self.tool.id, key)

    async def select(self, key: str, *, move: bool = True) -> None:
        found = self.group(key)
        if found is None:
            return
        self.residue, copies = found
        # The views first: the refresh rebuilds the box that holds the button that asked.
        await self.redraw()
        if move:
            await ui.run_javascript(f"nano.show({json.dumps(list(copies))})", timeout=30)
        if self.tool.id == "density":
            self.show_near()
        elif self.tool.id == "outline":
            self.show_edit()
        self.shown_state = ""
        self.refresh()

    async def tick(self) -> None:
        await self.poll_assess()
        await super().tick()
        model = self.meso
        if model is None or self.tool.id != "charge" or self.layer != "deployed":
            return
        process = meso.render_of(model)
        if process is None:
            return
        for event in process.drain():
            if isinstance(event, RenderFailed):
                ui.notify(f"The deployed charge was not drawn: {event.message}", type="negative")
            elif isinstance(event, RenderedElements):
                self.drawn_render = event.path
                self.shown_state = ""
                self.refresh()
                await self.redraw()

    def toggle_link(self) -> None:
        self.linked = not self.linked
        self.shown_state = ""
        self.refresh()

    # -- the views ---------------------------------------------------------------------------

    async def redraw(self) -> None:
        """Draw the map again, the molecule kept: a pick or a layer changes the map alone."""
        url = self.plane_url()
        await ui.run_javascript(f"nano.plane({json.dumps(url) if url else 'null'}, '')", timeout=60)

    def scene_key(self) -> str:
        return "" if self.meso is None else meso.scene_key(self.meso)

    def scene_url(self) -> str | None:
        model = self.meso
        if model is None or not self.scene_key():
            return None
        self.held_overlay()
        look = self.meso_look()
        # The stamp moves with the charge, which the overlay is read from, and with an edit's
        # moves, which Mol* marks: another drawing, another address.
        query = {
            "tool": look.tool,
            "positive": look.positive,
            "v": meso.scene_stamp(model, look),
            "representation": look.representation,
        }
        for which, level in look.overlay:
            query[which] = f"{level:.6g}"
        atoms = meso.held_atoms(model)
        seen = study_side_view(atoms.table, atoms.frame)
        if seen is not None and seen.chain is not None:
            # A pore of two chains or more offers One subunit, which the page swaps to 1.
            query["subunit"] = "0"
        return f"/api/meso/{model.name}/scene?{urlencode(query)}"

    def plane_url(self) -> str | None:
        model = self.meso
        if model is None:
            return None
        if self.tool.id != "charge":
            query = {"tool": self.tool.id, "image": self.look["image"], "residue": self.residue}
            return (
                f"/api/meso/{model.name}/plane?{urlencode({k: v for k, v in query.items() if v})}"
            )
        charge = model.artefacts().get("charge")
        if charge is None:
            return None
        drawn = {
            "layer": self.layer,
            "residue": self.residue,
            "positive": charge_colours(self.shell),
            "v": charge.hash[:12],
        }
        span = self.spans[self.layer]
        if span is not None:
            drawn["span"] = f"{span:.6g}"
        return f"/api/meso/{model.name}/charge/plane?{urlencode(drawn)}"

    def plane_note(self) -> str:
        """Say why the (r, z) view draws nothing, where it has no drawing to ask for."""
        return meso.plane_note(self.meso, project=self.project is not None)

    async def show(self) -> None:
        await self.built.show_pair(
            self.scene_url(), self.plane_url(), self.scene_key(), self.plane_note()
        )


def meso_page(shell: Shell, tool: Tool) -> Callable[..., None]:
    """Return the page of one Meso tool, which the frame's sub-pages build."""

    def page(built: Views, field: str = "") -> None:
        shell.last_tool["meso"] = tool.id
        _MesoPane(shell, tool, built, field).build()

    return page
