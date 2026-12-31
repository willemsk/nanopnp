"""The reads: Meso's tools, their states and forms, its molecule, its map and its tables."""

from __future__ import annotations

import dataclasses
import json
from typing import TYPE_CHECKING, Any
from urllib.parse import urlencode

from nanopnp.core.errors import InvalidValueError, listed
from nanopnp.gui.web import meso
from nanopnp.gui.web.builds import BUILDS
from nanopnp.gui.web.meso import MOVED_TITLES, OVERLAY_TITLES, VOLUMES, MesoLook, MesoModel
from nanopnp.gui.web.molview import MOVED_COLOURS, variation_most_nm
from nanopnp.gui.web.plane import charge_ends
from nanopnp.gui.workbench import scenes
from nanopnp.gui.workbench.forms import ServedForm
from nanopnp.gui.workbench.history import TOPIC as HISTORY
from nanopnp.gui.workbench.interface import Context, Text
from nanopnp.gui.workbench.suites.continuum import TOPIC
from nanopnp.gui.workbench.suites.meso.form import VOLUME_UNIT, _MesoForm
from nanopnp.gui.workbench.suites.meso.read import _MesoRead
from nanopnp.gui.workbench.suites.meso.words import (
    NAME,
    TITLES,
    _grid,
    _grids,
    _no_molecule,
    _no_residues,
    _on_outline,
    _picture_words,
    _shown_picture,
    _suite_tools,
    _to_build_shown,
    _to_outline,
    _tool,
)
from nanopnp.gui.workbench.suites.molecular import (
    BACKGROUNDS,
    LAYERS_TOPIC,
    _bar,
    _empty,
    _variation_bar,
)
from nanopnp.gui.workbench.suites.served import item_states, point_nm, states_of, tool_entries

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.gui.workbench.opened import Opened

LOOK = "meso:look"
"""The topic of a change of what Meso's views show that no file holds: the tool shown, a pick, a
probe, the picture, the overlay or the held edit of the outline."""

CHOSEN = "meso:chosen"
"""The topic of the vertex chosen alone, which the marks and the form show and no scene draws:
a press that chooses the vertex it drags reads no scene again."""

SCENE_TOPICS = (TOPIC, LAYERS_TOPIC, "frame:queue", "frame:store", "frame:settings", LOOK)
"""The topics on which Meso's views read their scenes again."""
MINUS = "\N{MINUS SIGN}"
NO_VALUE = "No value here."
VERTEX_COLUMNS = ("Vertex", "r (nm)", "z (nm)")
"""*Vertices*' columns: each unit in its header alone, so that a copy of the rows reads back."""
OUTLINE_TOOLS = (
    ("insert", "Insert vertex", "vertex-insert"),
    ("delete", "Delete vertex", "vertex-delete"),
    ("select-all", "Select all", "select-all"),
    ("smooth", "Smooth", "smooth"),
    ("snap", "Snap to isolevel", "snap-contour"),
    ("align-r", "Align r", "align-r"),
    ("align-z", "Align z", "align-z"),
    ("paste", "Paste vertices", "paste"),
    ("undo", "Undo", "undo"),
    ("redo", "Redo", "redo"),
)
"""Outline's tools on the map's strip, in their order: each id, label and icon."""


class _MesoShown:
    def __init__(self, opened: Opened, read: _MesoRead) -> None:
        self.opened = opened
        self._read = read

    def tools(self, context: Context) -> object:
        """Return Meso's tools in their order, each with its title, case paths and topics."""
        topics = (TOPIC, LAYERS_TOPIC, "frame:queue", "frame:store", LOOK, CHOSEN)
        return tool_entries(NAME, _suite_tools(), topics)

    def pane(self, context: Context, item: str, tool: str) -> object:
        """Return the form of ``tool`` for the continuum model ``item``."""
        found = _tool(tool)
        model = self._read.model(context, item)
        held = self._read.held(model)
        # The views follow the write ``shown`` alone: a read that held the tool would publish no
        # change, and a view read before it would keep drawing the tool before.
        with model.keyed_once():
            look = self._read.look(context, model, found.id)
            sections = _MesoForm(context, model, found, held, look).sections()
        return ServedForm(sections=sections).shown_in(context.look).model_dump(mode="json")

    def states(self, context: Context, item: str = "") -> object:
        """Return each tool's state for ``item``, or with no item each model's, by item."""
        return item_states(context, "continuum", item, lambda each: self._states(context, each))

    def _states(self, context: Context, item: str) -> object:
        return states_of(self._read.model(context, item), NAME, _suite_tools(), context.look)

    def scene(self, context: Context, model: str, **_view: str) -> object:
        """Return the molecule from the side, cut at the axis, or one subunit with its wedge."""
        shown = self._read.model(context, model)
        held = self._read.held(shown)
        where = {"root": str(shown.project.root), "model": shown.name}
        chosen = self.opened.settings.value("viewer_background")
        background = BACKGROUNDS.get(str(chosen), BACKGROUNDS["near-black"])
        with shown.keyed_once():
            look = self._read.look(context, shown)

            def address(what: str, query: Any) -> str:  # noqa: ANN401 - a mapping of words
                asked = {"model": shown.name, "what": what, **dict(query)}
                return f"api/read/{NAME}/file?{urlencode(asked)}"

            drawn = meso.scene(shown, look, address)
            if drawn is None:
                words, waits = _no_molecule(shown, look.tool)
                return scenes.molecule(
                    _empty(),
                    {},
                    background=background,
                    topics=SCENE_TOPICS,
                    context=where,
                    empty=words,
                    leads_to=waits,
                )
            found = meso.group(shown, look.tool, look.residue)
            keys = [
                {"text": MOVED_TITLES[which], "colour": MOVED_COLOURS[which]}
                for which in ("out", "in")
                if "moved" in drawn.colourings
            ]
            positive, negative = charge_ends(look.positive)
            density_unit, density_factor = context.look.unit(VOLUME_UNIT)
            for which, level in look.overlay:
                level_text = meso.figures(level * density_factor)
                keys += [
                    {
                        "text": f"{OVERLAY_TITLES[which]}, +{level_text} {density_unit}",
                        "colour": positive,
                    },
                    {
                        "text": f"{OVERLAY_TITLES[which]}, {MINUS}{level_text} {density_unit}",
                        "colour": negative,
                    },
                ]
            pickable = look.tool != "charge" or held.linked
            return scenes.molecule(
                drawn.document,
                {url: url for url in drawn.files},
                background=background,
                topics=SCENE_TOPICS,
                picked=[] if found is None else list(found[1]),
                bar=self.bar(context, shown, look, drawn.colourings),
                pick=f"{NAME}/pick" if pickable else None,
                context=where,
                # A structure of fewer than two chains has no subunit to draw alone.
                switches=[
                    {"id": "subunit", "label": "One subunit", "on": look.subunit, "icon": "subunit"}
                ]
                if drawn.ring
                else None,
                keys=keys or None,
                switch=f"{NAME}/switch",
                # The atoms drawn, and whether one subunit stands alone, frame the camera.
                framing=meso.scene_key(shown) + ("-alone" if look.subunit and drawn.ring else ""),
                axis=drawn.extent_a,
            )

    def bar(
        self, context: Context, model: MesoModel, look: MesoLook, colourings: tuple[str, ...]
    ) -> dict[str, Any] | None:
        """Return the colour bar of the first layer coloured by charge or variation, if any."""
        for colour in colourings:
            if colour == "charge" and meso.held_atoms(model).charged:
                return _bar(look.positive, context.look.text)
            molecular = meso.molecular_model(model) if colour == "variation" else None
            if molecular is not None and (most := variation_most_nm(molecular)) is not None:
                return _variation_bar(context.look.text, most)
        return None

    def file(  # noqa: PLR0913 - a scene's file names one of these
        self,
        context: Context,
        model: str,
        what: str,
        v: str = "",
        colour: str = "chain",
        positive: str = "blue",
        edit: str = "",
        which: str = "full",
        frame: str = "0",
    ) -> object:
        """Return a file a molecule's scene names: its atoms, their colours, or an overlay volume.

        ``v`` and ``edit`` are stamps of what is drawn, which the address alone carries; Meso
        draws one frame, so ``frame`` is always its first.
        """
        shown = self._read.model(context, model)
        with shown.keyed_once():
            if what == "structure":
                return Text(meso.structure(shown), "chemical/x-pdb")
            if what == "annotation":
                if colour not in meso.COLOURINGS:
                    named = listed(list(meso.COLOURINGS), "or")
                    raise InvalidValueError(f"A Meso molecule is coloured by {named}.")
                if positive not in ("blue", "red"):
                    raise InvalidValueError("A positive charge is blue or red.")
                rows = meso.annotation(shown, colour, positive=positive)  # type: ignore[arg-type]
                return Text(json.dumps(rows), "application/json")
            if what == "volume":
                if which not in VOLUMES:
                    raise InvalidValueError(f"An overlay volume is {listed(list(VOLUMES), 'or')}.")
                text = shown.volume_text(which)
                if text is None:
                    raise InvalidValueError("The model has no deposited charge to overlay.")
                return Text(text, "text/plain")
        raise InvalidValueError(
            f"A Meso molecule's file is its structure, its colours or a volume, not {what}."
        )

    def map(self, context: Context, model: str, **view: str) -> object:
        """Return the map of the tool shown: Density's or Outline's picture, or the charge."""
        shown = self._read.model(context, model)
        with shown.keyed_once():
            look = self._read.look(context, shown)
            drawn = meso.plane(shown, look, context.look)
            if look.tool == "charge" and shown.artefacts().get("charge") is None:
                drawn = dataclasses.replace(drawn, notes=(meso.plane_note(shown),))
            places = meso.places(shown, look, drawn, context.look)
            return scenes.from_plane(
                drawn,
                look=context.look,
                grids=_grids(shown, look, drawn),
                title=f"{TITLES[look.tool]}, {shown.name}",
                colours=scenes.colours_of(view),
                marks=f"{NAME}/marks",
                values=f"{NAME}/value",
                topics=SCENE_TOPICS,
                places=[dataclasses.asdict(place) for place in places],
                leads_to=None
                if BUILDS[look.tool][0] in shown.artefacts()
                else _to_build_shown(shown, look.tool),
            )

    def value(
        self, context: Context, model: str, r_nm: object, z_nm: object, **_view: str
    ) -> object:
        """Return the value under the pointer on the map: the shown picture's at the point, said."""
        r, z = point_nm(r_nm, z_nm)
        shown = self._read.model(context, model)
        with shown.keyed_once():
            look = self._read.look(context, shown)
            identifier = _shown_picture(look)
            grid = None if identifier is None else _grid(shown, look, identifier)
            found = None if grid is None or identifier is None else grid.at(r, z)
            if found is None or identifier is None:
                return scenes.hovered(None, NO_VALUE)
            quantity, unit = _picture_words(shown, identifier)
            return scenes.hovered(found, f"{quantity} {context.look.text(found, unit)}")

    def marks(self, context: Context, model: str, **_view: str) -> object:
        """Return the map's marks: the outline's vertices, Density's point or the charge's probe."""
        shown = self._read.model(context, model)
        held = self._read.held(shown)
        where = {"root": str(shown.project.root), "model": shown.name}
        topics = [TOPIC, LOOK, CHOSEN]
        if held.tool == "outline":
            editor = shown.editor()
            if editor is None:
                return scenes.marks(writes={}, topics=topics, context=where)
            count = len(editor.vertices)
            chosen = held.chosen if held.chosen is not None and held.chosen < count else None
            with shown.keyed_once():
                reasons = self._read._reasons(shown, editor)
            return scenes.marks(
                vertices=[(float(r), float(z)) for r, z in editor.vertices],
                outline="contour",
                chosen=chosen,
                selected=[index for index in held.selected if index < count],
                tools=[
                    {
                        "id": id,
                        "label": label,
                        "icon": icon,
                        "held": reasons[id],
                        "clipboard": id == "paste",
                    }
                    for id, label, icon in OUTLINE_TOOLS
                ],
                writes={
                    each: f"{NAME}/{each}"
                    for each in (
                        "vertex",
                        "choose",
                        "insert",
                        "remove",
                        "select",
                        "shift",
                        "tool",
                        "paste",
                    )
                },
                # The strip's Undo and Redo follow the project's history, which any write moves.
                topics=[*topics, HISTORY],
                context=where,
            )
        if held.tool == "density":
            probes = []
            if held.point is not None:
                r_nm, z_nm = held.point
                probes.append(
                    {
                        "r_nm": r_nm,
                        "z_nm": z_nm,
                        "value": None,
                        "text": "the nearest residues are listed in Residues",
                    }
                )
            return scenes.marks(
                probes=probes, writes={"probe": f"{NAME}/probe"}, topics=topics, context=where
            )
        probes = []
        if held.charge_point is not None:
            with shown.keyed_once():
                found = meso.charge_probe(shown, *held.charge_point)
            if found is not None:
                r_nm, z_nm = held.charge_point
                density = context.look.text(found.density_e_nm3, VOLUME_UNIT)
                # The map draws C m⁻² or C m⁻³; the probe reads a volume density, which its
                # text names, so it holds no value of the map's.
                probes.append(
                    {
                        "r_nm": r_nm,
                        "z_nm": z_nm,
                        "value": None,
                        "text": f"\N{GREEK SMALL LETTER RHO} = {density}",
                    }
                )
        return scenes.marks(
            probes=probes, writes={"probe": f"{NAME}/probe"}, topics=topics, context=where
        )

    def residues(self, context: Context, model: str, **_view: str) -> object:
        """Return *Residues* of the tool shown: near Density's point, the edit's or the charge's."""
        shown = self._read.model(context, model)
        with shown.keyed_once():
            look = self._read.look(context, shown)
            found = meso.residues(shown, look)
            picked = meso.group(shown, look.tool, look.residue)
            waits = None if found.rows else _no_residues(shown, look)
        rows = [
            [
                cell
                if isinstance(cell, str)
                else f"{cell:.0f}"
                if column == "Copies"
                else context.look.text(
                    context.look.converted(cell, unit), context.look.unit(unit)[0]
                )
                for cell, column, unit in zip(row.cells, found.columns, found.units, strict=True)
            ]
            for row in found.rows
        ]
        values = [
            [
                None if isinstance(cell, str) else context.look.converted(float(cell), unit)
                for cell, unit in zip(row.cells, found.units, strict=True)
            ]
            for row in found.rows
        ]
        return scenes.table(
            f"{found.title}, {shown.name}",
            found.columns,
            rows,
            values=values,
            notes=[found.note] if found.note else [],
            topics=SCENE_TOPICS,
            keys=[row.key for row in found.rows],
            picked=[] if picked is None else [picked[0]],
            filter=found.filter,
            pick=f"{NAME}/pick",
            context={"root": str(shown.project.root), "model": shown.name},
            leads_to=waits,
        )

    def vertices(self, context: Context, model: str, **_view: str) -> object:
        """Return *Vertices*: a row a vertex of the held edit, its r and z plain decimals in nm.

        The cells are not the workbench's text of a number, so that the table's copy reads back
        as typed rows (`vertices_from_text`); r and z are typed in their cells.
        """
        shown = self._read.model(context, model)
        held = self._read.held(shown)
        editor = shown.editor() if held.tool == "outline" else None
        where = {"root": str(shown.project.root), "model": shown.name}
        topics = [*SCENE_TOPICS, CHOSEN]
        if editor is None:
            note = (
                "Press Edit outline to list the vertices of the outline."
                if held.tool == "outline"
                else "Show Outline and press Edit outline to list its vertices."
            )
            return scenes.table(
                f"Vertices, {shown.name}",
                VERTEX_COLUMNS,
                [],
                notes=[note],
                topics=topics,
                leads_to=(_on_outline(shown) if held.tool == "outline" else _to_outline(shown)),
            )
        loop = [(float(r), float(z)) for r, z in editor.vertices]
        count = len(loop)
        return scenes.table(
            f"Vertices, {shown.name}",
            VERTEX_COLUMNS,
            [[str(k + 1), f"{r:.6f}", f"{z:.6f}"] for k, (r, z) in enumerate(loop)],
            topics=topics,
            keys=[str(k) for k in range(count)],
            picked=[str(k) for k in held.selected if k < count],
            values=[[float(k + 1), r, z] for k, (r, z) in enumerate(loop)],
            edits=[[None, "r", "z"]] * count,
            pick=f"{NAME}/pick-vertex",
            edit=f"{NAME}/edit-vertex",
            paste=f"{NAME}/paste",
            context=where,
        )
