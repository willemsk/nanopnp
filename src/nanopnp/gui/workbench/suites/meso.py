"""Meso's Python side: the reads that build its tools' forms and views, and its writes."""

from __future__ import annotations

import dataclasses
import json
import math
import shutil
import tempfile
import threading
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from functools import partial
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal
from urllib.parse import urlencode

from nanopnp.charge.fields import ChargeFieldError
from nanopnp.core.errors import InvalidValueError, UnknownNameError, listed
from nanopnp.geometry.profile import vertices_from_text
from nanopnp.gui.assess import (
    Assessed,
    AssessFailed,
    Assessment,
    AssessProcess,
    AssessRequest,
    Seeded,
)
from nanopnp.gui.geometry import EditorState, ProfileEditor
from nanopnp.gui.render import RenderFailed, RenderStep
from nanopnp.gui.web import meso
from nanopnp.gui.web.builds import BUILDS, MODEL_BLOCKED
from nanopnp.gui.web.checks import POINT_GROUP, said
from nanopnp.gui.web.continuum import SUPPLIED, held_edits, hold_edits
from nanopnp.gui.web.fields import plain
from nanopnp.gui.web.layers import acted, section, written
from nanopnp.gui.web.meso import (
    IMAGE_TITLES,
    MOVED_TITLES,
    OVERLAY_TITLES,
    VOLUMES,
    MesoLook,
    MesoModel,
)
from nanopnp.gui.web.molview import MOVED_COLOURS, atom_residues, variation_most_nm
from nanopnp.gui.web.plane import (
    IMAGE_BARS,
    IMAGES,
    STAGE_THREE,
    Plane,
    _picture,
    charge_ends,
    unit_text,
)
from nanopnp.gui.web.screens import SUITES
from nanopnp.gui.workbench import scenes
from nanopnp.gui.workbench.forms import (
    Action,
    Choice,
    FormField,
    FormNote,
    FormSection,
    FormTable,
    ServedForm,
    TableRow,
    ToolEntry,
)
from nanopnp.gui.workbench.held import rekey
from nanopnp.gui.workbench.history import TOPIC as HISTORY
from nanopnp.gui.workbench.history import Holder
from nanopnp.gui.workbench.interface import Context, Look, Text
from nanopnp.gui.workbench.suites.continuum import (
    BUILT_OVER,
    TOPIC,
    _Form,
    _held_reason,
    _value_of,
)
from nanopnp.gui.workbench.suites.molecular import (
    BACKGROUNDS,
    EMPTY_ELSEWHERE,
    LAYERS_TOPIC,
    _bar,
    _empty,
    _variation_bar,
)
from nanopnp.gui.workbench.suites.served import (
    every_state,
    file_changed,
    point_nm,
    project_of,
    recorded,
    refused,
    states_of,
    to_box,
    to_build,
    to_structure,
    to_tool,
    typed,
    write_value,
)
from nanopnp.io.project import STORE_FOLDER
from nanopnp.plot.data import OVERLAY_SMOOTHING_NM

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.core.plugins import Handler
    from nanopnp.gui.geometry import ImageModel
    from nanopnp.gui.web.screens import Tool
    from nanopnp.gui.workbench.opened import Opened
    from nanopnp.io.artefact import Artefact
    from nanopnp.io.project import Layer
    from nanopnp.post.deployed import ChargeQuantity

__all__ = ["CHOSEN", "LOOK", "NAME", "POLL_S", "SCENE_TOPICS", "TOPIC", "MesoSide"]

NAME = "meso"
"""The plugin Meso's front end reads and writes through."""

LOOK = "meso:look"
"""The topic of a change of what Meso's views show that no file holds: the tool shown, a pick, a
probe, the picture, the overlay or the held edit of the outline."""

CHOSEN = "meso:chosen"
"""The topic of the vertex chosen alone, which the marks and the form show and no scene draws:
a press that chooses the vertex it drags reads no scene again."""

SCENE_TOPICS = (TOPIC, LAYERS_TOPIC, "frame:queue", "frame:store", "frame:settings", LOOK)
"""The topics on which Meso's views read their scenes again."""

POLL_S = 0.25
"""How often a measure of the outline, a seed or the deployed charge's drawing is read, in s."""

TITLES = {"density": "Density", "outline": "Outline", "charge": "Charge map"}
LAYER_TITLES = {
    "lattice": "Lattice map",
    "deployed": "Deployed on the mesh",
    "dielectric": "Dielectric on the mesh",
}
LayerName = Literal["lattice", "deployed", "dielectric"]
MINUS = "\N{MINUS SIGN}"
NO_VALUE = "No value here."
NO_MOLECULE = "The model draws its own pore, so there is no molecule to draw."
NO_ATOMS = "No atoms are built to draw yet."
VOLUME_UNIT = "e nm\N{SUPERSCRIPT MINUS}\N{SUPERSCRIPT THREE}"
SKETCHER_LATER = "Drawing the pore's outline by hand comes in a later phase."
WEDGE = "The overlay shows the charge in this subunit's wedge, a neighbour's share included."
SUPPLIED_HELD = "The model supplies its outline. Save an edit as a new model to change it."
NO_EDIT = "No edit of the outline is held. Press Edit outline first."
STOPPED = "The drawing stopped before it finished."
NONE_CHOSEN = "Choose a vertex on the map first."
FEWER_THAN_TWO = "Select more than one vertex."
ONE_RUN = "Select one run to paste over."
THREE_KEPT = "A loop keeps three vertices."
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
STALE = "The outline or the model changed during the measure. Measure it again."
SHARPNESS = "geometry.density.sharpness"
SHARPNESS_HELP = "Each atom's kernel width is its radius times the kernel sharpness."
POINT_HELP = "Probe a point of the map, or type one."
NEAREST_HELP = "The residues listed are the five nearest, by distance in kernel widths."
LAYER_HELP = (
    "The charge on the lattice, the deployed charge as the solve reads it, or the solid "
    "fraction by which the dielectric blends each element's permittivity."
)
TRANSITION = "charge.dielectric_transition_nm"
DRAWN_WORDS = {"charge": "the deployed charge", "chi": "the dielectric"}
"""What each layer on the mesh draws, as the form's notes name it."""
BRANCHES = {"solid": "Solid", "fluid": "Fluid"}
"""The side a material's mean solid fraction must lie on, as *Materials* says it."""
TRANSITION_HELP = (
    "How far the solid fraction falls from 1 to 0 across the protein's surface. At 0, each "
    "material takes its constant permittivity."
)
TERMS = {
    "density": ["kernel-width", "kernel-sharpness"],
    "layer": ["deployed-charge"],
}
"""The glossary's terms each part of the forms names."""

Key = tuple[str, str]


# ``edits`` counts the held edit's changes, and ``measuring`` the count a running measure was
# started at: an answer for a loop the edit has left is stale. ``judged`` is the case measured.
@dataclass
class _Held:
    tool: str = "density"
    images: dict[str, str] = field(default_factory=dict)
    residue: str = ""
    subunit: bool = False
    overlay: meso.Overlay = field(default_factory=meso.Overlay)
    layer: LayerName = "lattice"
    spans: dict[str, float | None] = field(default_factory=dict)
    point: tuple[float, float] | None = None
    charge_point: tuple[float, float] | None = None
    linked: bool = True
    chosen: int | None = None
    selected: tuple[int, ...] = ()
    assess: AssessProcess | None = None
    folder: Path | None = None
    assessed: Assessment | str | None = None
    edits: int = 0
    measuring: int = 0
    judged: str = ""
    name: str = ""
    drawing: str | None = None
    drawing_step: RenderStep | None = None

    def choose(self, chosen: int | None, selected: Sequence[int] = ()) -> None:
        """Hold ``chosen`` and the vertices ``selected`` with it; none chosen selects none."""
        self.chosen = chosen
        self.selected = () if chosen is None else tuple(sorted({*selected, chosen}))


def _case_text(model: MesoModel) -> str:
    # Without the model's name, which a rename changes and no outline is measured by.
    case = model.case()
    return "" if case is None else case.model_copy(update={"name": ""}).dumps()


def _no_molecule(model: MesoModel, tool: str) -> tuple[str, Action | None]:
    """Return what the molecule says where it draws none, and the button to what is missing."""
    source = meso.molecular_model(model)
    if source is None:
        return NO_MOLECULE, None
    if source.problem() is None and not source.has_structure() and source.pqr() is None:
        return EMPTY_ELSEWHERE, to_structure(source.name)
    waits = _to_build_shown(model, tool)
    if model.problem() is not None or model.running_stage() is not None:
        return meso.plane_note(model), waits
    if waits is None:
        # The tool's own stage is supplied, so the molecular model's build alone gives the atoms.
        return (
            "The molecule is not built yet: build the molecular model to draw it.",
            to_build(source, "molecular:protonation"),
        )
    return f"The molecule is not built yet: build the {TITLES[tool].lower()} to draw it.", waits


def _to_outline(model: MesoModel) -> Action:
    """Return the button to what an edit of the outline waits for: a supplied one is edited too."""
    tool = f"{NAME}:outline"
    return to_build(model, tool, model.molecular()) or to_tool(f"continuum/{model.name}", tool)


def _on_outline(model: MesoModel) -> Action | None:
    """Return the button to what builds the outline while Outline is the tool shown.

    None where it is built or supplied: the form shown holds *Edit outline*.
    """
    return None if "contour" in model.artefacts() else _to_build_shown(model, "outline")


def _to_build_shown(model: MesoModel, tool: str) -> Action | None:
    """Return the button to what the unbuilt picture of ``tool`` waits for while ``tool`` is shown.

    The button to the tool itself moves the focus to the form's *Build*, and says so.
    """
    waits = to_build(model, f"{NAME}:{tool}", model.molecular())
    if waits is None or waits.id != "to-tool":
        return waits
    return waits.model_copy(update={"label": "Go to Build"})


def _no_residues(model: MesoModel, look: meso.MesoLook) -> Action | None:
    """Return the button to what the empty table of residues waits for; None where none is found."""
    stored = model.artefacts()
    if look.tool == "outline":
        return None if model.editor() is not None else _on_outline(model)
    if look.tool == "density" and "density" in stored:
        if look.point is not None:
            return None
        return to_box(f"continuum/{model.name}", "point.r", f"{NAME}:density", "Type a point")
    if look.tool in stored:
        return None
    return _to_build_shown(model, look.tool)


class MesoSide:
    """Meso's reads and writes, each over the project ``opened`` holds when it is called.

    A read takes the item, ``continuum/<name>``, or the model's name, and a write the folder of
    the project its page laid out, ``root``: one that names another project acts on nothing.
    What is shown, the tool, the picture, the residue picked, Density's point, the overlay, the
    charge map's layer and range and the vertex chosen, is held here by project and model: every
    tab shares it, and a restart forgets it. The held edit of the outline is the model's own.
    """

    def __init__(self, opened: Opened) -> None:
        self.opened = opened
        self.lock = threading.Lock()
        self.kept: dict[Key, _Held] = {}
        opened.hold("outline", Holder("Outline", "continuum", held_edits, self._hold_outline))
        opened.follows("continuum", self._moved)
        opened.forgets(self._forget)

    def _moved(self, root: Path, name: str, new: str | None) -> None:
        with self.lock:
            held = self.kept.get((str(root), name))
            rekey((self.kept,), root, name, new)
        if held is None or held.assess is None:
            return
        if new is None:
            held.assess.terminate()
            if held.folder is not None:
                shutil.rmtree(held.folder, ignore_errors=True)
            return
        # The measure under way is read on under the new name.
        self._watch_assess(str(root), new)

    def _forget(self, root: Path) -> None:
        with self.lock:
            names = [name for folder, name in self.kept if folder == str(root)]
        for name in names:
            self._moved(root, name, None)

    # -- the model a call names ------------------------------------------------------------

    def model(self, context: Context, item: str) -> MesoModel:
        """Return the continuum model ``item`` names, over the window's queue."""
        project = context.project
        if project is None:
            raise InvalidValueError("No project is open. Open or create one first.")
        name = item.removeprefix("continuum/")
        if name not in project.items("continuum"):
            raise UnknownNameError(f"The project has no continuum model {name}.")
        return MesoModel(project, name, self.opened.bench.queue)

    def _key(self, model: MesoModel) -> Key:
        return str(model.project.root), model.name

    def held(self, model: MesoModel) -> _Held:
        """Return what is held of the model, made where none is."""
        with self.lock:
            return self.kept.setdefault(self._key(model), _Held())

    def look(self, context: Context, model: MesoModel, tool: str | None = None) -> MesoLook:
        """Return what the views show of the model, or a form of ``tool`` shows of it."""
        held = self.held(model)
        held.overlay.held(model)
        if held.assess is None and held.assessed is not None and _case_text(model) != held.judged:
            # A verdict is of one case: a change of it, here, in Molecular or by an undo, ends it.
            held.assessed = None
        shown = held.tool if tool is None else tool
        image = held.images.get(shown, "")
        pictures = STAGE_THREE if shown == "outline" else IMAGES
        # A measure's failures are places on the edited outline, which Outline's map alone draws.
        measured = (
            held.assessed if shown == "outline" and isinstance(held.assessed, Assessment) else None
        )
        return MesoLook(
            tool=shown,
            image=image if image in pictures else "",
            residue=held.residue,
            positive=context.look.positive,
            subunit=held.subunit,
            overlay=held.overlay.drawn(),
            layer=held.layer,
            span=held.spans.get(held.layer),
            point=held.point,
            probe=held.charge_point,
            measured=tuple(
                failure.refusal() for failure in (() if measured is None else measured.failures)
            ),
        )

    # -- the reads ---------------------------------------------------------------------------

    def tools(self, context: Context) -> object:
        """Return Meso's tools in their order, each with its title, case paths and topics."""
        return [
            ToolEntry(
                id=f"{NAME}:{tool.id}",
                title=tool.title,
                paths=[*tool.fields, *tool.parts, *tool.conditional],
                topics=[TOPIC, LAYERS_TOPIC, "frame:queue", "frame:store", LOOK, CHOSEN],
            ).model_dump(mode="json")
            for tool in _suite_tools()
        ]

    def pane(self, context: Context, item: str, tool: str) -> object:
        """Return the form of ``tool`` for the continuum model ``item``."""
        found = _tool(tool)
        model = self.model(context, item)
        held = self.held(model)
        # The views follow the write ``shown`` alone: a read that held the tool would publish no
        # change, and a view read before it would keep drawing the tool before.
        with model.keyed_once():
            look = self.look(context, model, found.id)
            sections = _MesoForm(context, model, found, held, look).sections()
        return ServedForm(sections=sections).shown_in(context.look).model_dump(mode="json")

    def states(self, context: Context, item: str = "") -> object:
        """Return each tool's state for ``item``, by tool id; none for an item not a continuum's.

        With no item, each continuum model's, by item.
        """
        if not item:
            return every_state(context, "continuum", lambda each: self.states(context, each))
        if not item.startswith("continuum/"):
            return {}
        return states_of(self.model(context, item), NAME, _suite_tools())

    def scene(self, context: Context, model: str, **_view: str) -> object:
        """Return the molecule from the side, cut at the axis, or one subunit with its wedge."""
        shown = self.model(context, model)
        held = self.held(shown)
        where = {"root": str(shown.project.root), "model": shown.name}
        chosen = self.opened.settings.value("viewer_background")
        background = BACKGROUNDS.get(str(chosen), BACKGROUNDS["near-black"])
        with shown.keyed_once():
            look = self.look(context, shown)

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
        shown = self.model(context, model)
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
                    raise InvalidValueError("The model deposits no charge to overlay.")
                return Text(text, "text/plain")
        raise InvalidValueError(
            f"A Meso molecule's file is its structure, its colours or a volume, not {what}."
        )

    def map(self, context: Context, model: str, **view: str) -> object:
        """Return the map of the tool shown: Density's or Outline's picture, or the charge."""
        shown = self.model(context, model)
        with shown.keyed_once():
            look = self.look(context, shown)
            drawn = meso.plane(shown, look, context.look.text)
            if look.tool == "charge" and shown.artefacts().get("charge") is None:
                drawn = dataclasses.replace(drawn, notes=(meso.plane_note(shown),))
            places = meso.places(shown, look, drawn, context.look.text)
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
        shown = self.model(context, model)
        with shown.keyed_once():
            look = self.look(context, shown)
            identifier = _shown_picture(look)
            grid = None if identifier is None else _grid(shown, look, identifier)
            found = None if grid is None or identifier is None else grid.at(r, z)
            if found is None or identifier is None:
                return scenes.hovered(None, NO_VALUE)
            quantity, unit = _picture_words(shown, identifier)
            return scenes.hovered(found, f"{quantity} {context.look.text(found, unit)}")

    def marks(self, context: Context, model: str, **_view: str) -> object:
        """Return the map's marks: the outline's vertices, Density's point or the charge's probe."""
        shown = self.model(context, model)
        held = self.held(shown)
        where = {"root": str(shown.project.root), "model": shown.name}
        topics = [TOPIC, LOOK, CHOSEN]
        if held.tool == "outline":
            editor = shown.editor()
            if editor is None:
                return scenes.marks(writes={}, topics=topics, context=where)
            count = len(editor.vertices)
            chosen = held.chosen if held.chosen is not None and held.chosen < count else None
            with shown.keyed_once():
                reasons = self._reasons(shown, editor)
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
                        "text": "the residues nearest it are listed in Residues",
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
        shown = self.model(context, model)
        with shown.keyed_once():
            look = self.look(context, shown)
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
        shown = self.model(context, model)
        held = self.held(shown)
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

    # -- the writes --------------------------------------------------------------------------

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
        """Set ``field``, reset it, or run ``action``, in ``tool``'s form of ``item``.

        Saving the held edit answers ``{select: "continuum/<name>"}``, which the host selects.
        """
        project = project_of(context, root)
        found = _tool(tool)
        model = self.model(context, item)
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
        model = self.model(context, item)
        held = self.held(model)
        if held.tool != found.id:
            held.tool = found.id
            context.changed(LOOK)
        return True

    def pick(self, context: Context, root: str, model: str, key: str | None = None) -> object:
        """Pick the residue ``key``, every copy, or none; the one picked again unpicks."""
        project_of(context, root)
        shown = self.model(context, model)
        held = self.held(shown)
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
        shown = self.model(context, model)
        held = self.held(shown)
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
                raise InvalidValueError("Outline takes no point: choose a vertex.")
        if found is not None:
            held.residue = found[0]
        context.changed(LOOK)
        return None if found is None else found[0]

    def switch(self, context: Context, root: str, model: str, id: str, on: bool) -> object:
        """Press a switch of the molecule's strip: ``subunit`` draws one subunit and its wedge."""
        project_of(context, root)
        if id != "subunit":
            raise InvalidValueError(f"The molecule has no switch {id}.")
        self.held(self.model(context, model)).subunit = bool(on)
        context.changed(LOOK)
        return bool(on)

    def vertex(
        self, context: Context, root: str, model: str, index: int, r_nm: float, z_nm: float
    ) -> object:
        """Move vertex ``index`` of the held edit to (r, z), and choose it."""
        project_of(context, root)
        shown = self.model(context, model)
        editor = _editor(shown)
        at = _index(editor, index)
        editor.move(at, _float(r_nm, "A vertex's r"), _float(z_nm, "A vertex's z"))
        self._edited(context, shown, at, self.held(shown).selected)
        return True

    def pick_vertex(self, context: Context, root: str, model: str, key: str) -> object:
        """Choose the vertex of *Vertices*' row ``key``, as a click on it on the map does."""
        return self.choose(context, root, model, _row(key))

    def edit_vertex(
        self, context: Context, root: str, model: str, key: str, field: str, value: object
    ) -> object:
        """Move the vertex of *Vertices*' row ``key`` to the r or z typed in its cell."""
        if field not in ("r", "z"):
            raise InvalidValueError(f"A vertex's cell is its r or its z, not {field}.")
        shown = self.model(context, model)
        editor = _editor(shown)
        index = _index(editor, _row(key))
        r_nm, z_nm = editor.vertices[index]
        typed = _float(value, f"A vertex's {field}")
        return self.vertex(
            context,
            root,
            model,
            index,
            typed if field == "r" else float(r_nm),
            typed if field == "z" else float(z_nm),
        )

    def choose(self, context: Context, root: str, model: str, index: int | None = None) -> object:
        """Choose vertex ``index`` of the held edit, or none."""
        project_of(context, root)
        shown = self.model(context, model)
        editor = _editor(shown)
        at = None if index is None else _index(editor, index)
        self.held(shown).choose(at, () if at is None else (at,))
        context.changed(CHOSEN)
        return True

    def select(
        self,
        context: Context,
        root: str,
        model: str,
        index: int | None = None,
        span: bool = False,
        extend: int | None = None,
        box_nm: Sequence[float] | None = None,
        all: bool = False,
    ) -> object:
        """Select vertices of the held edit; with no keyword, clear the selection.

        ``index`` chooses a vertex alone, or with ``span`` selects the run from the chosen
        vertex to it the shorter way round, ties forward. ``extend``, 1 or -1, adds the next
        vertex past the chosen vertex's run forward or back; ``box_nm``, ``[r0, r1, z0, z1]``,
        selects every vertex inside; ``all`` every vertex.
        """
        project_of(context, root)
        shown = self.model(context, model)
        editor = _editor(shown)
        held = self.held(shown)
        count = len(editor.vertices)
        chosen = held.chosen if held.chosen is not None and held.chosen < count else None
        selected = tuple(index for index in held.selected if index < count)
        if all:
            held.choose(0 if chosen is None else chosen, range(count))
        elif box_nm is not None:
            inside = _boxed(editor, box_nm)
            held.choose(chosen if chosen in inside else (inside[0] if inside else None), inside)
        elif extend is not None:
            if extend not in (1, -1) or isinstance(extend, bool):
                raise InvalidValueError(f"A run is extended by 1 or -1, not {extend}.")
            if chosen is None:
                raise InvalidValueError(NONE_CHOSEN)
            run = next(each for each in _runs(selected, count) if chosen in each)
            added = (run[-1] + 1) % count if extend == 1 else (run[0] - 1) % count
            held.choose(chosen, (*selected, added))
        elif index is not None:
            at = _index(editor, index)
            if span and chosen is not None:
                held.choose(chosen, _span(chosen, at, count))
            else:
                held.choose(at, (at,))
        else:
            held.choose(None)
        context.changed(CHOSEN)
        return True

    def shift(self, context: Context, root: str, model: str, dr_nm: float, dz_nm: float) -> object:
        """Move every selected vertex of the held edit by (dr, dz), as one step."""
        project_of(context, root)
        shown = self.model(context, model)
        editor = _editor(shown)
        held = self.held(shown)
        dr, dz = _float(dr_nm, "A step in r"), _float(dz_nm, "A step in z")
        selected = self._selected(editor, held)
        editor.replace(
            [
                (r + dr, z + dz) if index in selected else (r, z)
                for index, (r, z) in enumerate(editor.vertices)
            ]
        )
        self._edited(context, shown, held.chosen, selected)
        return True

    def tool(self, context: Context, root: str, model: str, id: str) -> object:
        """Press a tool of Outline's map strip on the held edit's selection."""
        project_of(context, root)
        shown = self.model(context, model)
        editor = _editor(shown)
        if id not in {each for each, _, _ in OUTLINE_TOOLS}:
            named = listed([label for _, label, _ in OUTLINE_TOOLS], "or")
            raise InvalidValueError(f"Outline's tools are {named}, not {id}.")
        with shown.keyed_once():
            reason = self._reasons(shown, editor)[id]
            if reason is not None:
                raise InvalidValueError(reason)
            if id == "paste":
                raise InvalidValueError(
                    "Paste vertices sends the clipboard's text: press Ctrl+V on the Vertices table."
                )
            if id == "select-all":
                return self.select(context, root, model, all=True)
            if id in ("insert", "delete", "undo", "redo"):
                self._step(context, shown, id)
                return True
            self._reshape(context, shown, editor, id)
        return True

    def paste(self, context: Context, root: str, model: str, text: str) -> object:
        """Place the vertices of pasted rows over the selected run, or over the whole loop."""
        project_of(context, root)
        shown = self.model(context, model)
        editor = _editor(shown)
        held = self.held(shown)
        rows = vertices_from_text(str(text))
        if not rows:
            raise InvalidValueError("The text holds no vertex. Paste rows of r and z in nm.")
        count = len(editor.vertices)
        runs = _runs(tuple(index for index in held.selected if index < count), count)
        if len(runs) > 1:
            raise InvalidValueError(ONE_RUN)
        loop = list(editor.vertices)
        if not runs or len(runs[0]) == count:
            kept: list[tuple[float, float]] = []
            loop = []
        elif runs[0][0] <= runs[0][-1]:
            first, last = runs[0][0], runs[0][-1]
            kept, loop = loop[:first], loop[last + 1 :]
        else:
            # A run across the loop's first vertex: the rows close the loop after the rest.
            kept, loop = loop[runs[0][-1] + 1 : runs[0][0]], []
        placed = [*kept, *rows, *loop]
        if len(placed) < 3:
            raise InvalidValueError(THREE_KEPT)
        editor.replace(placed)
        indices = range(len(kept), len(kept) + len(rows))
        self._edited(context, shown, indices[0], indices)
        return True

    def insert(self, context: Context, root: str, model: str, edge: int) -> object:
        """Insert a vertex at the middle of edge ``edge`` of the held edit, and choose it."""
        project_of(context, root)
        shown = self.model(context, model)
        editor = _editor(shown)
        self._edited(context, shown, editor.insert(_index(editor, edge)))
        return True

    def remove(self, context: Context, root: str, model: str, index: int) -> object:
        """Delete vertex ``index`` of the held edit; a loop of three keeps it."""
        project_of(context, root)
        shown = self.model(context, model)
        editor = _editor(shown)
        editor.delete(_index(editor, index))
        self._edited(context, shown, None)
        return True

    def reads(self) -> dict[str, Handler]:
        """Return the reads by the names the page calls them by."""
        return {
            "tools": self.tools,
            "pane": self.pane,
            "states": self.states,
            "scene": self.scene,
            "file": self.file,
            "map": self.map,
            "marks": self.marks,
            "value": self.value,
            "residues": self.residues,
            "vertices": self.vertices,
        }

    def writes(self) -> dict[str, Handler]:
        """Return the writes by the names the page calls them by."""
        return {
            "set": self.set,
            "shown": self.shown,
            "pick": self.pick,
            "probe": self.probe,
            "switch": self.switch,
            "vertex": self.vertex,
            "choose": self.choose,
            "insert": self.insert,
            "remove": self.remove,
            "select": self.select,
            "shift": self.shift,
            "tool": self.tool,
            "paste": self.paste,
            "pick-vertex": self.pick_vertex,
            "edit-vertex": self.edit_vertex,
        }

    # -- what the writes do ------------------------------------------------------------------

    def _hold_outline(self, root: Path, states: Mapping[str, object | None]) -> None:
        # An outline set back by the history moves as an edit does: its last measure no longer
        # holds, and the vertex chosen stays inside the loop. A step that changes the vertex
        # count leaves the chosen vertex alone selected, so no index comes to name another.
        before = held_edits(root)
        hold_edits(root, states)
        after = held_edits(root)
        for name in states:
            with self.lock:
                held = self.kept.setdefault((str(root), name), _Held())
            state, old = after.get(name), before.get(name)
            held.edits += 1
            if held.assess is None:
                held.assessed = None
            if not isinstance(state, EditorState) or held.chosen is None:
                held.choose(None)
                continue
            count = len(state.vertices)
            same = isinstance(old, EditorState) and len(old.vertices) == count
            chosen = min(held.chosen, count - 1)
            held.choose(chosen, held.selected if same else (chosen,))

    def _edited(
        self,
        context: Context,
        model: MesoModel,
        chosen: int | None,
        selected: Sequence[int] | None = None,
    ) -> None:
        # An edit moved: its last measure no longer holds. A write that keeps the vertex count
        # passes the selection it keeps, where the chosen vertex lies; any other selects the
        # chosen vertex alone.
        held = self.held(model)
        kept = selected is not None and chosen is not None and chosen in selected
        held.choose(chosen, selected if kept and selected is not None else ())
        held.edits += 1
        if held.assess is None:
            held.assessed = None
        context.changed(LOOK)

    def _act(self, context: Context, model: MesoModel, tool: Tool, action: str) -> object:
        verb, _, what = action.partition(":")
        held = self.held(model)
        stage = BUILDS.get(tool.id, (None, "", ""))[0]
        if verb == "build" and stage is not None:
            refusal = model.build_held()
            if refusal is not None:
                raise InvalidValueError(refusal)
            model.build(stage)
            context.changed(TOPIC)
            context.changed("frame:queue")
        elif verb == "cancel":
            model.cancel()
            context.changed(TOPIC)
            context.changed("frame:queue")
        elif verb == "dismiss":
            model.dismiss()
            context.changed(TOPIC)
            context.changed("frame:problems")
        elif verb in ("edit", "seed", "measure", "discard", "save"):
            return self._outline(context, model, verb)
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

    def _outline(self, context: Context, model: MesoModel, verb: str) -> object:
        held = self.held(model)
        if verb == "edit":
            model.start_edit()
        elif verb == "seed":
            self._assess(model, None)
        elif verb == "measure":
            self._assess(model, tuple(_editor(model).vertices))
        elif verb == "discard":
            model.drop_edit()
        else:
            name = held.name.strip() or f"{model.name}-edit"
            model.save_edit(name)
            held.assessed, held.name = None, ""
            held.choose(None)
            held.edits += 1
            file_changed(context, TOPIC)
            context.changed(LOOK)
            return {"select": f"continuum/{name}"}
        if verb in ("edit", "discard"):
            held.assessed = None
            held.choose(None)
            held.edits += 1
        # A held edit holds the model's build, which every continuum form says.
        context.changed(TOPIC)
        context.changed(LOOK)
        return True

    def _step(self, context: Context, model: MesoModel, verb: str) -> None:
        editor = _editor(model)
        held = self.held(model)
        chosen = held.chosen
        if verb in ("insert", "delete"):
            if chosen is None:
                raise InvalidValueError(NONE_CHOSEN)
            at = _index(editor, chosen)
            if verb == "insert":
                self._edited(context, model, editor.insert(at))
                return
            selected = self._selected(editor, held)
            if len(editor.vertices) - len(selected) < 3:
                raise InvalidValueError(THREE_KEPT)
            editor.replace(
                [vertex for index, vertex in enumerate(editor.vertices) if index not in selected]
            )
            self._edited(context, model, None)
            return
        # Undo and Redo here run the project's history, as Ctrl+Z does: the last edit may be
        # another model's or another suite's.
        history = self.opened.history()
        step = None
        if history is not None:
            step = (history.undo if verb == "undo" else history.redo)(self.opened, context)
        if step is None:
            raise InvalidValueError(f"There is no edit to {verb}.")
        context.changed(LOOK)

    def _selected(self, editor: ProfileEditor, held: _Held) -> tuple[int, ...]:
        count = len(editor.vertices)
        selected = tuple(index for index in held.selected if index < count)
        if not selected:
            raise InvalidValueError(NONE_CHOSEN)
        return selected

    def _reasons(self, model: MesoModel, editor: ProfileEditor) -> dict[str, str | None]:
        # Why each of Outline's strip tools cannot act on the held edit, None where it can.
        held = self.held(model)
        count = len(editor.vertices)
        chosen = held.chosen if held.chosen is not None and held.chosen < count else None
        selected = tuple(index for index in held.selected if index < count)
        none = None if selected else NONE_CHOSEN
        history = self.opened.history()
        steps = (
            (False, False)
            if history is None
            else (history.next_undo() is not None, history.next_redo() is not None)
        )
        snap = none
        if snap is None:
            lines = meso.isolevel_lines(model)
            snap = lines if isinstance(lines, str) else None
        align = none or (None if len(selected) > 1 else FEWER_THAN_TWO)
        return {
            "insert": None if chosen is not None else NONE_CHOSEN,
            "delete": none or (THREE_KEPT if count - len(selected) < 3 else None),
            "select-all": None,
            "smooth": none,
            "snap": snap,
            "align-r": align,
            "align-z": align,
            "paste": ONE_RUN if len(_runs(selected, count)) > 1 else None,
            "undo": None if steps[0] else "Nothing to undo.",
            "redo": None if steps[1] else "Nothing to redo.",
        }

    def _reshape(
        self,
        context: Context,
        model: MesoModel,
        editor: ProfileEditor,
        id: str,
    ) -> None:
        # Smooth, snap or align the selected vertices: one write, one step of the history.
        # The contour module loads shapely and scikit-image, which the server's import must not
        # load (VER-43), so it is imported here.
        import numpy as np

        from nanopnp.geometry.contour import smooth_vertices, snap_to_lines

        held = self.held(model)
        selected = self._selected(editor, held)
        loop = np.asarray(editor.vertices, dtype=np.float64)
        if id == "smooth":
            loop = smooth_vertices(loop, selected)
        elif id == "snap":
            lines = meso.isolevel_lines(model)
            if isinstance(lines, str):
                raise InvalidValueError(lines)
            loop[list(selected)] = snap_to_lines(loop[list(selected)], lines)
        else:
            chosen = held.chosen if held.chosen is not None else selected[0]
            axis = 0 if id == "align-r" else 1
            loop[list(selected), axis] = loop[chosen, axis]
        editor.replace([(float(r), float(z)) for r, z in loop])
        self._edited(context, model, held.chosen, selected)

    def _assess(self, model: MesoModel, vertices: tuple[tuple[float, float], ...] | None) -> None:
        held = self.held(model)
        if held.assess is not None:
            raise InvalidValueError("A measure of the outline is running. Wait for its answer.")
        case = model.case()
        if case is None:
            raise InvalidValueError(f"{MODEL_BLOCKED}, so no outline is measured.")
        folder = Path(tempfile.mkdtemp(prefix="nanopnp-assess-"))
        written = folder / f"{model.name}.case.yaml"
        written.write_text(case.dumps(), encoding="utf-8")
        process = AssessProcess(
            AssessRequest(
                case=str(written),
                store=str(model.project.root / STORE_FOLDER),
                vertices=vertices,
            )
        )
        process.start()
        held.assess, held.folder, held.assessed = process, folder, None
        held.measuring, held.judged = held.edits, _case_text(model)
        self._watch_assess(*self._key(model))

    def _watch_assess(self, root: str, name: str) -> None:
        self.opened.later(
            (NAME, "assess", root, name), POLL_S, lambda: self._poll_assess(root, name)
        )

    def _poll_assess(self, root: str, name: str) -> tuple[str, ...]:
        with self.lock:
            held = self.kept.get((root, name))
        process = None if held is None else held.assess
        if held is None or process is None:
            return ()
        ended = not process.running
        traced: tuple[str, ...] = ()
        for event in process.drain():
            if isinstance(event, Assessed):
                # A measure of a loop the edit has since left marks places the outline lacks.
                held.assessed = event.assessment if held.edits == held.measuring else STALE
                model = self._opened_model(root, name)
                now = held.judged if model is None else _case_text(model)
                if now != held.judged:
                    held.assessed, held.judged = STALE, now
            elif isinstance(event, Seeded):
                model = self._opened_model(root, name)
                seed = event.seed
                if model is not None:
                    traced = self._traced(model, seed.vertices, seed.digest, seed.name)
                held.assessed = seed.assessment
                held.choose(None)
            elif isinstance(event, AssessFailed):
                held.assessed = event.message
            ended = True
        if not ended:
            self._watch_assess(root, name)
            return ()
        if held.assessed is None:
            held.assessed = "The measure ended with no answer. Measure the outline again."
        held.assess = None
        if held.folder is not None:
            shutil.rmtree(held.folder, ignore_errors=True)
            held.folder = None
        return tuple(dict.fromkeys((TOPIC, LOOK, *traced)))

    def _traced(
        self, model: MesoModel, vertices: Sequence[tuple[float, float]], digest: str, name: str
    ) -> tuple[str, ...]:
        # A seed replaces the outline outside any write: the history keeps it as a step of its
        # own, so that an earlier outline step is never undone over the traced loop. Answers the
        # topics it changed.
        editor = ProfileEditor.from_seed(vertices, digest=digest, name=name)
        history = self.opened.history()
        if history is None:
            model.hold_edit(editor)
            return ()
        context = Context(project=model.project)
        with history.recording(context, label="Outline traced"):
            model.hold_edit(editor)
            context.changed(TOPIC)
            context.changed(LOOK)
        return tuple(context.topics)

    def _opened_model(self, root: str, name: str) -> MesoModel | None:
        project = self.opened.project
        if project is None or str(project.root) != root or name not in project.items("continuum"):
            return None
        return MesoModel(project, name, self.opened.bench.queue)

    def _render(self, model: MesoModel, quantity: ChargeQuantity = "charge") -> None:
        process = meso.start_render(model, quantity)
        if process is None or model.elements(quantity) is not None:
            return
        held = self.held(model)
        held.drawing, held.drawing_step = None, None
        root, name = self._key(model)
        self.opened.later(
            (NAME, "render", quantity, root, name),
            POLL_S,
            lambda: self._poll_render(root, name, quantity),
        )

    def _poll_render(self, root: str, name: str, quantity: ChargeQuantity) -> tuple[str, ...]:
        model = self._opened_model(root, name)
        process = None if model is None else meso.render_of(model, quantity)
        if model is None or process is None:
            return ()
        held = self.held(model)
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
        overlay = self.held(model).overlay
        overlay.held(model)
        if on and overlay.peaks is None:
            try:
                volumes = model.volumes()
            except ChargeFieldError as error:
                raise InvalidValueError(
                    f"The overlay is refused: {plain(str(error), context.look)}"
                ) from None
            if volumes is None:
                raise InvalidValueError("This model deposits no charge to overlay.")
            overlay.read(volumes)
        overlay.show(which, on)
        context.changed(LOOK)

    def _write(
        self, context: Context, model: MesoModel, tool: Tool, field: str, value: object
    ) -> None:
        held = self.held(model)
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
                raise InvalidValueError(_held_reason(model, field))
            if value is None and _value_of(model.written(), field) is None:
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
        held = self.held(model)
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
            self._edited(context, model, at, held.selected)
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
        held = self.held(model)
        if value is None:
            held.spans[held.layer] = None
            return
        shown = meso.map_range(model, held.layer, held.spans.get(held.layer))
        if shown is None:
            raise InvalidValueError("Build the charge map first: it has no range to set.")
        number = _float(value, "The map's range")
        if number <= 0.0:
            raise InvalidValueError("The map's range is above zero. Range > 0.")
        held.spans[held.layer] = number * shown.factor

    @staticmethod
    def _level(look: Look, which: str, overlay: meso.Overlay, value: object) -> None:
        if which not in overlay.shown:
            raise InvalidValueError("Show the volume first: its level is set while it is drawn.")
        if value is None:
            overlay.show(which, on=True)
            return
        number = _float(value, "A level")
        if number <= 0.0:
            raise InvalidValueError("A level is above zero. Level > 0.")
        overlay.shown[which] = number / look.unit(VOLUME_UNIT)[1]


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
        said = SUPPLIED.get(supplied or "", "reads no structure")
        where = "here" if self.tool.id == "outline" else "in Outline"
        line = f"This model {said}, so Density and Outline do not run. Edit the outline {where}."
        return FormSection(
            fields=[*head.fields], notes=[FormNote(id="supplied", tone="info", lines=[line])]
        )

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
                held=f"Set in Molecular, Prepare, of {molecular}.",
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
            held=None if drawn else "Build the density to draw its pictures.",
        )

    def layers(self) -> FormSection:
        # The molecular model's list; none where the pore is the continuum model's own.
        named = self.usable and self.meso.molecular() is not None
        return section(meso.layers_of(self.meso), None if named else NO_ATOMS)

    def own_fields(self) -> list[FormField]:
        named = {"help": SHARPNESS_HELP, "terms": TERMS["density"]}
        return [
            self.field(path).model_copy(update=named if path == SHARPNESS else {})
            for path in self.tool.fields
        ]

    # -- each tool's sections ----------------------------------------------------------------

    def _density(self) -> list[FormSection]:
        point = self.held.point
        usable = "density" in self.stored
        held = None if usable else "Build the density to name the residues near a point."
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
        busy = "A measure of the outline is running." if measuring else None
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
            lines = ["Edit the built outline, or the one the model supplies."]
            if measurable:
                mapped = model.states().get("symmetry") == "built"
                actions.append(
                    Action(
                        id="seed",
                        label="Seed from map",
                        held=busy or (None if mapped else "Build the density first."),
                    )
                )
                lines.append("Where the outline does not build, Seed from map traces one to edit.")
            notes = [FormNote(id="edit", tone="info", lines=lines), *self.measured(), later]
            return FormSection(title="Edit outline", notes=notes, actions=actions)
        count = len(editor.vertices)
        parent = (
            "the built outline"
            if editor.parent_name.startswith("contour-")
            else f"the outline {editor.parent_name}"
        )
        state = (
            f"Editing {parent}: {count} vertices, edited, not saved."
            if editor.changed
            else f"Editing {parent}: no change yet."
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
                        "Click a vertex or press [ and ]. Drag it or press the arrows to move it. "
                        "Double-click an edge to insert one. Shift and a click or a drag selects "
                        "several, which the tools on the map's strip act on."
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
                    else "This model reads no structure to measure the outline against."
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
            "The outline does not load. Correct it first."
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
                    lines=["The outline meets every check."],
                )
            ]
        lines = []
        for failure in answer.failures:
            worded = said(failure.refusal(), self.context.look.text)
            if worded is None:
                lines.append(f"{failure.criterion}: {plain(failure.message, self.context.look)}")
            else:
                lines.append(f"{worded.title}: {worded.lines[0]}" if worded.lines else worded.title)
        lines.append("Move the outline at the mark.")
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
                "No structure deposits this charge, so it has no conservation check."
                if built
                else "No charge is built, so nothing is checked yet."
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
                            f"{self.text(leg.value)} against {self.text(leg.tolerance)}: "
                            f"{leg.glyph} {leg.word}"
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
                    lines=[self.text(figure.value, figure.unit)],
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
        width = self.field(TRANSITION).model_copy(update={"help": TRANSITION_HELP})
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
                    help="How far the colour scale runs each side of zero.",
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
        lines = [
            f"Each charged atom smoothed to at least {self.text(OVERLAY_SMOOTHING_NM, 'nm')}, "
            "drawn at plus and minus a level."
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
            f"Residue {held.residue}. Pick another on the map, the molecule or Residues."
            if held.residue
            else "Pick a residue on the map, the molecule or Residues."
        )
        linked = (
            "The map, the molecule and Residues are linked."
            if held.linked
            else "Not linked: a click on the map or the molecule picks nothing."
        )
        actions = [
            Action(
                id="unlink" if held.linked else "link", label="Unlink" if held.linked else "Link"
            )
        ]
        if held.residue:
            actions.append(Action(id="unpick", label="Clear pick"))
        if held.charge_point is not None:
            actions.append(Action(id="clear-probe", label="Clear probe"))
        return FormSection(
            title="Residue",
            notes=[FormNote(id="residue", tone="info", lines=[picked, linked])],
            actions=actions,
        )


def _grids(model: MesoModel, look: MesoLook, drawn: Plane) -> dict[str, scenes.Grid]:
    grids: dict[str, scenes.Grid] = {}
    for layer in drawn.layers:
        identifier = str(layer["id"])
        if layer["kind"] == "image" and (grid := _grid(model, look, identifier)) is not None:
            grids[identifier] = grid
    return grids


def _grid(model: MesoModel, look: MesoLook, identifier: str) -> scenes.Grid | None:
    # Each grid is kept by its artefact's hash, so the map and the value under the pointer read
    # one copy.
    stored = model.artefacts()
    if identifier in IMAGES:
        artefact = stored.get("density" if identifier == "density" else "symmetry")
        if artefact is None:
            return None
        return meso.kept(
            ("grid", identifier, artefact.hash), partial(_section, artefact, identifier)
        )
    if identifier == "lattice":
        shown, charge = model.charge_map(), stored.get("charge")
        if shown is not None and charge is not None:
            return meso.kept(
                ("lattice", charge.hash, look.positive),
                partial(_lattice, shown.image, blue=look.positive == "blue"),
            )
    return None


def _shown_picture(look: MesoLook) -> str | None:
    # The picture the map draws: Density's and Outline's chosen one, the charge's lattice.
    if look.tool != "charge":
        return look.picture
    return None if look.layer in meso.LAYER_QUANTITIES else "lattice"


def _picture_words(model: MesoModel, identifier: str) -> tuple[str, str]:
    # The quantity and unit the picture's bar names, as the map's plane writes them.
    if identifier in IMAGE_BARS:
        return IMAGE_BARS[identifier]
    shown = model.charge_map()
    if shown is None:
        return identifier, ""
    return shown.quantity.replace("_", " ").capitalize(), unit_text(shown.units)


def _section(artefact: Artefact, picture: str) -> scenes.Grid:
    return scenes.grid_of(_picture(artefact, picture))


def _lattice(image: ImageModel, *, blue: bool) -> scenes.Grid:
    import numpy as np

    # Where the lattice carries no charge the canvas shows through, on either theme.
    values = np.where(np.asarray(image.values) == 0.0, np.nan, image.values)
    light = "diverging_r" if blue else "diverging"
    coloured = dataclasses.replace(image, values=values, palette=light)
    return scenes.grid_of(coloured, dark="diverging_dark_r" if blue else "diverging_dark")


def _editor(model: MesoModel) -> ProfileEditor:
    editor = model.editor()
    if editor is None:
        raise InvalidValueError(NO_EDIT)
    return editor


def _index(editor: ProfileEditor, index: object) -> int:
    if isinstance(index, bool) or not isinstance(index, int):
        raise InvalidValueError(f"A vertex is a whole number, not {index}.")
    count = len(editor.vertices)
    if not 0 <= index < count:
        raise InvalidValueError(f"The outline has {count} vertices: 0 ≤ index < {count}.")
    return index


def _row(key: object) -> int:
    # *Vertices*' row key is its vertex's index, as text.
    if isinstance(key, str) and key.isdigit():
        return int(key)
    raise InvalidValueError(f"A row of Vertices is keyed by its vertex's index, not {key}.")


def _float(value: object, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, int | float | str):
        raise InvalidValueError(f"{label} is a number, not {value}.")
    try:
        number = float(value)
    except ValueError:
        raise InvalidValueError(f"{label} is a number, not {value}.") from None
    if not math.isfinite(number):
        raise InvalidValueError(f"{label} is a finite number, not {value}.")
    return number


def _suite_tools() -> tuple[Tool, ...]:
    return next(each for each in SUITES if each.id == NAME).tools


def _tool(tool: str) -> Tool:
    noun = tool.removeprefix(f"{NAME}:")
    found = next((each for each in _suite_tools() if each.id == noun), None)
    if found is None:
        raise UnknownNameError(f"Meso has no tool {tool}.")
    return found


def _paths() -> frozenset[str]:
    return frozenset(path for tool in _suite_tools() for path in tool.fields)


def _run(start: int, end: int, count: int) -> tuple[int, ...]:
    # The vertices from ``start`` forward along the loop to ``end``, both kept.
    return tuple((start + k) % count for k in range((end - start) % count + 1))


def _span(chosen: int, index: int, count: int) -> tuple[int, ...]:
    # The run between two vertices the shorter way round the loop, ties forward.
    if (index - chosen) % count <= (chosen - index) % count:
        return _run(chosen, index, count)
    return _run(index, chosen, count)


def _runs(selected: Sequence[int], count: int) -> list[tuple[int, ...]]:
    # The selected vertices as runs along the loop, each in its forward order.
    marked = set(selected)
    if len(marked) == count:
        return [tuple(range(count))]
    runs = []
    for start in sorted(marked):
        if (start - 1) % count in marked:
            continue
        run = [start]
        while (run[-1] + 1) % count in marked:
            run.append((run[-1] + 1) % count)
        runs.append(tuple(run))
    return runs


def _boxed(editor: ProfileEditor, box_nm: object) -> tuple[int, ...]:
    # The vertices inside a box ``[r0, r1, z0, z1]`` in nm, its edges included.
    if not isinstance(box_nm, Sequence) or isinstance(box_nm, str) or len(box_nm) != 4:
        raise InvalidValueError("A box is four numbers in nm: r0, r1, z0 and z1.")
    r0, r1, z0, z1 = (_float(value, "A box's edge") for value in box_nm)
    (r_low, r_high), (z_low, z_high) = sorted((r0, r1)), sorted((z0, z1))
    return tuple(
        index
        for index, (r, z) in enumerate(editor.vertices)
        if r_low <= r <= r_high and z_low <= z <= z_high
    )
