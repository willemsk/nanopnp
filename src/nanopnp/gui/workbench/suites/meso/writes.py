"""The writes of Meso's forms, and what the tab picks, probes and shows."""

from __future__ import annotations

from typing import TYPE_CHECKING

from nanopnp.charge.fields import ChargeFieldError
from nanopnp.core.errors import InvalidValueError, listed
from nanopnp.gui.render import RenderFailed, RenderStep
from nanopnp.gui.web import meso
from nanopnp.gui.web.builds import BUILDS
from nanopnp.gui.web.fields import plain, value_in
from nanopnp.gui.web.layers import acted, written
from nanopnp.gui.web.meso import IMAGE_TITLES, OVERLAY_TITLES, MesoModel
from nanopnp.gui.web.molview import atom_residues
from nanopnp.gui.web.plane import IMAGES, STAGE_THREE
from nanopnp.gui.workbench.interface import Context, Look
from nanopnp.gui.workbench.suites.continuum import BUILT_OVER, TOPIC, _held_reason
from nanopnp.gui.workbench.suites.meso.form import NO_ATOMS, STOPPED, VOLUME_UNIT
from nanopnp.gui.workbench.suites.meso.outline import POLL_S, _MesoOutline
from nanopnp.gui.workbench.suites.meso.read import LayerName, _MesoRead
from nanopnp.gui.workbench.suites.meso.shown import LOOK
from nanopnp.gui.workbench.suites.meso.words import (
    NAME,
    TITLES,
    _editor,
    _float,
    _index,
    _paths,
    _tool,
)
from nanopnp.gui.workbench.suites.molecular import LAYERS_TOPIC
from nanopnp.gui.workbench.suites.served import (
    end_build,
    file_changed,
    project_of,
    refused,
    start_build,
    typed,
    write_value,
)

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.gui.web.screens import Tool
    from nanopnp.gui.workbench.opened import Opened
    from nanopnp.io.project import Layer
    from nanopnp.post.deployed import ChargeQuantity


class _MesoWrites:
    def __init__(self, opened: Opened, read: _MesoRead, outline: _MesoOutline) -> None:
        self.opened = opened
        self._read = read
        self._editing = outline

    def set(
        self,
        context: Context,
        root: str,
        item: str,
        tool: str,
        field: str | None = None,
        value: object = None,
        reset: bool = False,
        action: str | None = None,
    ) -> object:
        """Set ``field``, reset it, or run ``action``, in ``tool``'s form of ``item``."""
        project = project_of(context, root)
        found = _tool(tool)
        model = self._read.model(context, item)
        with refused(project, context.look, field), model.keyed_once():
            if action is not None:
                return self._act(context, model, found, action)
            if field is None:
                raise InvalidValueError("A write of a form names a field or an action.")
            self._write(context, model, found, field, None if reset else value)
        return True

    def shown(
        self, context: Context, root: str, item: str, tool: str, entry: int | None = None
    ) -> object:
        """Hold ``tool`` as the one shown of ``item``, which the views follow.

        ``entry`` names the queue's entry whose line showed the tool; Meso follows none.
        """
        project_of(context, root)
        found = _tool(tool)
        model = self._read.model(context, item)
        held = self._read.held(model)
        if held.tool != found.id:
            held.tool = found.id
            context.changed(LOOK)
        return True

    def pick(self, context: Context, root: str, model: str, key: str | None = None) -> object:
        """Pick the residue ``key``, every copy, or none; the one picked again unpicks."""
        project_of(context, root)
        shown = self._read.model(context, model)
        held = self._read.held(shown)
        with shown.keyed_once():
            found = meso.group(shown, held.tool, key or "")
        named = "" if found is None or found[0] == held.residue else found[0]
        held.residue = named
        context.changed(LOOK)
        return named or None

    def probe(self, context: Context, root: str, model: str, r_nm: float, z_nm: float) -> object:
        """Take a point of the map: Density's point, or Charge map's probe.

        Linked, Charge map's probe picks the residue adding most charge density there.
        """
        project_of(context, root)
        shown = self._read.model(context, model)
        held = self._read.held(shown)
        r, z = _float(r_nm, "A point's r"), _float(z_nm, "A point's z")
        with shown.keyed_once():
            if held.tool == "density":
                # The section's x is r on its right half; its left half is the same pore, read at
                # |x|, and the point stays where it was placed.
                held.point = (r, z)
                near = meso.near(shown, abs(r), z)
                found = meso.group(shown, "density", near[0][0]) if near else None
            elif held.tool == "charge":
                probed = meso.charge_probe(shown, r, z)
                held.charge_point = None if probed is None else (r, z)
                first = probed.rows[0][0] if probed is not None and probed.rows else None
                found = (
                    meso.group(shown, "charge", first)
                    if first is not None and held.linked
                    else None
                )
            else:
                raise InvalidValueError("Outline has no points to place. Choose a vertex.")
        if found is not None:
            held.residue = found[0]
        context.changed(LOOK)
        return None if found is None else found[0]

    def switch(self, context: Context, root: str, model: str, id: str, on: bool) -> object:
        """Press a switch of the molecule's strip: ``subunit`` draws one subunit and its wedge."""
        project_of(context, root)
        if id != "subunit":
            raise InvalidValueError(f"The molecule has no switch {id}.")
        self._read.held(self._read.model(context, model)).subunit = bool(on)
        context.changed(LOOK)
        return bool(on)

    def _act(self, context: Context, model: MesoModel, tool: Tool, action: str) -> object:
        verb, _, what = action.partition(":")
        held = self._read.held(model)
        stage = BUILDS.get(tool.id, (None, "", ""))[0]
        if verb == "build" and stage is not None:
            start_build(context, model, stage, model.build_held(), TOPIC)
        elif verb in ("cancel", "dismiss"):
            end_build(context, model, verb, TOPIC)
        elif verb in ("edit", "seed", "measure", "discard", "save"):
            return self._editing._outline(context, model, verb)
        elif verb == "overlay" and what in OVERLAY_TITLES:
            self._overlay(context, model, what, on=what not in held.overlay.shown)
        elif verb in ("link", "unlink"):
            held.linked = verb == "link"
            context.changed(LOOK)
        elif verb == "unpick":
            held.residue = ""
            context.changed(LOOK)
        elif verb == "clear-probe":
            held.charge_point = None
            context.changed(LOOK)
        elif verb == "cancel-drawing":
            if held.layer in meso.LAYER_QUANTITIES:
                meso.cancel_render(model, meso.LAYER_QUANTITIES[held.layer])
            held.layer, held.drawing, held.drawing_step = "lattice", None, None
            context.changed(LOOK)
        elif verb in ("add-layer", "remove-layer", "reset-layers"):
            self._set_layers(context, model, acted(meso.layers_of(model), action))
        else:
            raise InvalidValueError(f"Meso's forms have no action {action}.")
        return True

    def _set_layers(self, context: Context, model: MesoModel, layers: list[Layer] | None) -> None:
        # The list is the molecular model's, which Molecular draws too.
        name = model.molecular()
        if name is None:
            raise InvalidValueError(NO_ATOMS)
        model.project.models.set_layers(name, layers)
        context.changed(LAYERS_TOPIC)

    def _render(self, model: MesoModel, quantity: ChargeQuantity = "charge") -> None:
        process = meso.start_render(model, quantity)
        if process is None or model.elements(quantity) is not None:
            return
        held = self._read.held(model)
        held.drawing, held.drawing_step = None, None
        root, name = self._read._key(model)
        self.opened.later(
            (NAME, "render", quantity, root, name),
            POLL_S,
            lambda: self._poll_render(root, name, quantity),
        )

    def _poll_render(self, root: str, name: str, quantity: ChargeQuantity) -> tuple[str, ...]:
        model = self._editing._opened_model(root, name)
        process = None if model is None else meso.render_of(model, quantity)
        if model is None or process is None:
            return ()
        held = self._read.held(model)
        # Whether the child lives is read before what it posted: a child that posts its answer
        # and exits between the two is then read answered.
        alive = process.running
        stepped = False
        for event in process.drain():
            if isinstance(event, RenderFailed):
                held.drawing = event.message
            elif isinstance(event, RenderStep):
                held.drawing_step, stepped = event, True
        if not alive and not process.answered:
            # The record keeps the drawing, so it is not started again until it is cancelled.
            held.drawing = STOPPED
        if alive:
            self.opened.later(
                (NAME, "render", quantity, root, name),
                POLL_S,
                lambda: self._poll_render(root, name, quantity),
            )
            # A step begun is said in the form, which reads again on the look.
            return (LOOK,) if stepped else ()
        return (TOPIC, LOOK)

    def _overlay(self, context: Context, model: MesoModel, which: str, *, on: bool) -> None:
        overlay = self._read.held(model).overlay
        overlay.held(model)
        if on and overlay.peaks is None:
            try:
                volumes = model.volumes()
            except ChargeFieldError as error:
                raise InvalidValueError(
                    f"The overlay cannot be drawn: {plain(str(error), context.look)}"
                ) from None
            if volumes is None:
                raise InvalidValueError("This model has no deposited charge to overlay.")
            overlay.read(volumes)
        overlay.show(which, on)
        context.changed(LOOK)

    def _write(
        self, context: Context, model: MesoModel, tool: Tool, field: str, value: object
    ) -> None:
        held = self._read.held(model)
        if field.startswith(("look.", "point.", "vertex.", "overlay.", "map.", "edit.")):
            self._look(context, model, tool, field, value)
            return
        if field.startswith("layers."):
            atoms = meso.held_atoms(model)
            found = written(
                meso.layers_of(model), field, value, atom_residues(atoms.table, atoms.frame)
            )
            self._set_layers(context, model, found)
            return
        if field == BUILT_OVER:
            model.pair(None if value is None else str(value))
        elif field in _paths():
            if model.held(field):
                raise InvalidValueError(model.spline_held(field) or _held_reason(model, field))
            if value is None and value_in(model.written(), field) is None:
                return
            write_value(
                model.project, "continuum", model.name, field, typed(field, value, context.look)
            )
        else:
            raise InvalidValueError(f"Meso's forms have no field {field}.")
        held.overlay.held(model)
        model.dismiss()
        file_changed(context, TOPIC)

    def _look(
        self, context: Context, model: MesoModel, tool: Tool, field: str, value: object
    ) -> None:
        held = self._read.held(model)
        if field == "look.image":
            pictures = STAGE_THREE if tool.id == "outline" else IMAGES
            if value is not None and value not in pictures:
                named = listed([IMAGE_TITLES[name] for name in pictures], "or")
                raise InvalidValueError(f"{TITLES[tool.id]} draws {named}.")
            held.images[tool.id] = "" if value is None else str(value)
        elif field == "look.layer":
            layer: LayerName = (
                "deployed"
                if value == "deployed"
                else "dielectric"
                if value == "dielectric"
                else "lattice"
            )
            if layer == "dielectric" and model.solid_fraction() is None:
                raise InvalidValueError(meso.deployed_note(model, layer))
            held.layer = layer
            if layer in meso.LAYER_QUANTITIES:
                self._render(model, meso.LAYER_QUANTITIES[layer])
        elif field in ("point.r", "point.z"):
            r, z = held.point or (0.0, 0.0)
            number = 0.0 if value is None else _float(value, "A point's place")
            r, z = (number, z) if field == "point.r" else (r, number)
            held.point = (r, z)
            near = meso.near(model, r, z)
            found = meso.group(model, "density", near[0][0]) if near else None
            if found is not None:
                held.residue = found[0]
        elif field in ("vertex.r", "vertex.z"):
            editor = _editor(model)
            if held.chosen is None:
                raise InvalidValueError("Choose a vertex on the map first.")
            at = _index(editor, held.chosen)
            r, z = editor.vertices[at]
            number = _float(value, "A vertex's place")
            editor.move(
                at, number if field == "vertex.r" else r, z if field == "vertex.r" else number
            )
            self._editing._edited(context, model, at, held.selected)
        elif field == "edit.name":
            held.name = "" if value is None else str(value).strip()
        elif field == "map.range":
            self._range(model, value)
        elif field.startswith("overlay."):
            self._level(context.look, field.removeprefix("overlay."), held.overlay, value)
        else:
            raise InvalidValueError(f"Meso's forms have no value {field}.")
        context.changed(LOOK)

    def _range(self, model: MesoModel, value: object) -> None:
        held = self._read.held(model)
        if value is None:
            held.spans[held.layer] = None
            return
        shown = meso.map_range(model, held.layer, held.spans.get(held.layer))
        if shown is None:
            raise InvalidValueError(
                "Build the charge map first, because it has no range to set yet."
            )
        number = _float(value, "The map's range")
        if number <= 0.0:
            raise InvalidValueError("The map's range is above zero. Range > 0.")
        held.spans[held.layer] = number * shown.factor

    @staticmethod
    def _level(look: Look, which: str, overlay: meso.Overlay, value: object) -> None:
        if which not in overlay.shown:
            raise InvalidValueError(
                "Show the volume first. Its level can only be set while it is shown."
            )
        if value is None:
            overlay.show(which, on=True)
            return
        number = _float(value, "A level")
        if number <= 0.0:
            raise InvalidValueError("A level is above zero. Level > 0.")
        overlay.shown[which] = number / look.unit(VOLUME_UNIT)[1]
