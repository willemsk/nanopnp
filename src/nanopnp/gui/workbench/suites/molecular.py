"""Molecular's Python side: the reads that build its tools' forms and views, and its writes."""

from __future__ import annotations

import hashlib
import json
import math
import tempfile
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal
from urllib.parse import urlencode

from nanopnp.api.project.first import PQR_NO_OUTLINE
from nanopnp.charge.pqr import parse_pqr
from nanopnp.charge.titration import averaged_net_charge, titrated_groups
from nanopnp.core.errors import InvalidValueError, NanopnpError, UnknownNameError, listed
from nanopnp.gui.geometry import lookup_table
from nanopnp.gui.web.builds import BUILDS, MODEL_BLOCKED, REFUSED, STAGE_TITLES
from nanopnp.gui.web.chart import Axis, Chart, Panel, Rule, Series
from nanopnp.gui.web.checks import said
from nanopnp.gui.web.fields import FIELDS, label_of, plain
from nanopnp.gui.web.layers import acted, components, named, section, written
from nanopnp.gui.web.misread import written_body
from nanopnp.gui.web.molecular import (
    EDIT_KINDS,
    EDIT_STATES,
    OVERLAY_MOST,
    PQR_SUFFIX,
    STRUCTURE_SUFFIXES,
    TRAJECTORY_SUFFIXES,
    MolecularModel,
    centre_shown,
    draft,
    draft_placement,
    edit_text,
    estimate,
    held_drafts,
    held_staged,
    hold_drafts,
    hold_staged,
    placed_in_membrane,
    save_prepared,
)
from nanopnp.gui.web.molview import (
    COLOURINGS,
    annotation,
    backbone,
    charged_keys,
    drawn_stamp,
    extent_a,
    frame_count,
    group_keys,
    net_changes,
    protonation_view,
    residues,
    scene,
    source_stamp,
    source_text,
    structure_stamp,
    structure_text,
    titration_states,
    variation_most_nm,
)
from nanopnp.gui.web.plane import SERIES
from nanopnp.gui.web.screens import SUITES
from nanopnp.gui.web.settings import SETTINGS
from nanopnp.gui.web.study import number_held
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
from nanopnp.gui.workbench.held import forget_folder, making, rekey
from nanopnp.gui.workbench.history import Holder
from nanopnp.gui.workbench.interface import Text, Upload
from nanopnp.gui.workbench.suites.served import (
    EXPOSE,
    ITEM_TOPICS,
    Exposing,
    default,
    every_state,
    file_changed,
    fork_of,
    misread_field,
    problem_words,
    project_of,
    recorded,
    refused,
    shown_default,
    states_of,
    to_box,
    to_build,
    to_structure,
    to_tool,
    typed,
    unloaded,
)
from nanopnp.io.project import INPUTS_FOLDER
from nanopnp.pipeline.checks import options_at
from nanopnp.structure.fetch import OPM_CITE, fetched_name
from nanopnp.structure.orient import chain_group
from nanopnp.structure.protonated import parent_residue

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.core.errors import Refusal
    from nanopnp.core.plugins import Handler
    from nanopnp.gui.charge import ProtonationView
    from nanopnp.gui.web.molview import NetChange
    from nanopnp.gui.web.screens import Tool
    from nanopnp.gui.workbench.interface import Context, Look
    from nanopnp.gui.workbench.opened import Opened
    from nanopnp.io.project import Layer
    from nanopnp.structure.orient import Placement

__all__ = [
    "EMPTY_ELSEWHERE",
    "EMPTY_MOLECULE",
    "FETCH_OFF",
    "FETCH_SETTING",
    "LAYERS_TOPIC",
    "NAME",
    "SCENE_TOPICS",
    "TOPIC",
    "MolecularSide",
]

NAME = "molecular"
"""The plugin Molecular's front end reads and writes through."""

TOPIC = ITEM_TOPICS["molecular"]
"""The topic a write of a molecular model names; Molecular's forms and views read again on it."""

LAYERS_TOPIC = "molecular:layers"
"""The topic a write of a molecular model's layers names; Molecular's and Meso's molecules read
again on it."""

SCENE_TOPICS = (TOPIC, LAYERS_TOPIC, "frame:queue", "frame:store", "frame:settings")
"""The topics on which Molecular's views read their scenes again."""

SOURCE = "structure.source.path"
CHAINS = "structure.source.chains"
POINT_GROUP = "structure.symmetry.point_group"
TRAJECTORY = "structure.ensemble.trajectory"
PQR_PATH = "inputs.pqr.path"
PQR_FORMAT = "inputs.pqr.format"
SETTING = "settings"
"""A look's value that follows the user's setting."""
BACKGROUNDS = {"near-black": "#0d0f13", "white": "#ffffff", "theme": "theme"}
"""The molecule's background for each value of the setting, the theme's followed by the page."""
CHARGES = {"blue-positive": "blue", "red-positive": "red"}
"""The colour a positive charge takes for each value of the setting."""
BAR_STOPS = 5
# A PQR model says why in its note ``pqr``: a held field and an empty table say it no more.
PQR_HELD = "Set by the PQR file."
GROUPED_HELD = "The chains are named in groups, as A+B: change the groups in Chains."
NO_STRUCTURE = "Name a structure file first."
# A PQR file is another model's: it carries the charges and radii that this model's stages compute.
HAS_STRUCTURE = "This model reads a structure. Make a new model for a PQR file."
EMPTY_MOLECULE = "No structure yet: drop a file here, or choose it in Prepare structure."
# A molecule that takes no file dropped, as Meso's, points to Prepare alone.
EMPTY_ELSEWHERE = "No structure yet: choose its file in Prepare structure."
UNBUILT_GROUPS = "Build the protonation to see the titratable groups."
UNBUILT_CHANGE = "Build the protonation to see how the edit changes the net charge."
UNBUILT_RMSD = "Build the ensemble to see each frame's RMSD."
PQR_RMSD = "A PQR file holds one frame: there is no RMSD to show."
ONE_FRAME = "The ensemble holds one frame."
PQR_GROUPS = "No titratable groups."
PQR_BUILT = "Nothing to build."
FETCH_SETTING = "fetch_structures"
FETCH_ID = "fetch.id"
FETCH_SOURCE = "fetch.source"
FETCH_ASSEMBLY = "fetch.assembly"
FETCH_OFF = "Fetching by PDB ID is off. Switch on Fetch structures by PDB ID in Settings, Network."
FETCH_UNTYPED = "Type a PDB ID first, such as 2WCD."
FETCH_SOURCES = {"rcsb": "RCSB databank", "opm": "OPM database"}
"""Where a structure is fetched from, by the library's name of it."""
ONE_FILE = "OPM holds one file for each entry."
"""Why no assembly is chosen of an entry fetched from OPM."""
GROUP_COLUMNS = (
    "Group",
    "Kind",
    "pKa",
    "Lowest pKa",
    "Highest pKa",
    "Residue's charge",
    "Expected charge",
    "State",
)
CHARGE_COLUMNS = GROUP_COLUMNS[5:7]
"""The columns that hold a charge, whose heads name its unit."""
UNBUILT_CURVE = "Build the protonation to see the net charge against pH."
STEADY_PQR = "The net charge does not vary with pH: the PQR file sets every charge."
STEADY_UNTITRATED = "The net charge does not vary with pH: the protonation titrated no group."
PH_RANGE = (0.0, 14.0)
PH_STEPS = 140
"""*Net charge against pH* from pH 0 to 14 in steps of 0.1."""
TERMS = {
    "structure.symmetry.point_group": ["point-group"],
    "charge.ph": ["pka"],
    "charge.titration": ["titration"],
    "prepare.registration": ["registration-residues"],
    "cis": ["cis-and-trans"],
    "variant.kind": ["variant"],
    EXPOSE: ["exposed-value"],
}
"""The glossary's terms each field names."""
EMPTY_SOURCE_HELP = (
    "A structure, or a PQR file, which gives the atoms with their charges and radii in place of a "
    "structure."
)
"""The structure file's help while the model reads no file, the one time it takes a PQR file."""
HELPS = {
    "structure.symmetry.point_group": "C1, or Cn for a point group of n chains in one ring.",
    "charge.ph": "PROPKA compares each group's pKa with it.",
    "charge.titration": "Without a titration, each group keeps the force field's standard state.",
}
"""Each field's help, which names the field's glossary term, the host marking it."""
LOOKS: dict[str, tuple[str, ...]] = {
    "look.colour": tuple(COLOURINGS),
    "look.background": (SETTING, *BACKGROUNDS),
    "look.charges": (SETTING, *CHARGES),
}
"""The look's choices, by field."""

Key = tuple[str, str]


class MolecularSide:
    """Molecular's reads and writes, each over the project ``opened`` holds when it is called.

    A read takes the item, ``molecular/<name>``, or the model's name, and a write the folder of
    the project its page laid out, ``root``: one that names another project acts on nothing.
    What is shown, the look, Charge edit's edit in hand and the warnings dismissed, is held here
    by project and model: every tab shares it, and a restart forgets it. Prepare's draft and the
    staged edits are the model's own (``gui/web/molecular.py``).
    """

    def __init__(self, opened: Opened) -> None:
        self.opened = opened
        self.lock = threading.Lock()
        self.looks: dict[Key, dict[str, Any]] = {}
        self.edits: dict[Key, dict[str, Any]] = {}
        self.dismissed: dict[Key, set[str]] = {}
        self.exposing = Exposing("molecular")
        opened.hold("prepare", Holder("Prepare's values", "molecular", held_drafts, hold_drafts))
        opened.hold("staged", Holder("Staged edits", "molecular", held_staged, hold_staged))
        opened.follows("molecular", self._moved)
        opened.forgets(self._forget)

    def _moved(self, root: Path, name: str, new: str | None) -> None:
        with self.lock:
            rekey((self.looks, self.edits, self.dismissed), root, name, new)

    def _forget(self, root: Path) -> None:
        with self.lock:
            forget_folder((self.looks, self.edits, self.dismissed), root)

    # -- the model a call names ------------------------------------------------------------

    def model(self, context: Context, item: str) -> MolecularModel:
        """Return the molecular model ``item`` names, over the window's queue."""
        project = context.project
        if project is None:
            raise InvalidValueError("No project is open. Open or create one first.")
        name = item.removeprefix(f"{NAME}/")
        if name not in project.items("molecular"):
            raise UnknownNameError(f"The project has no molecular model {name}.")
        return MolecularModel(project, name, self.opened.bench.queue)

    def _key(self, model: MolecularModel) -> Key:
        return str(model.project.root), model.name

    def look(self, model: MolecularModel) -> dict[str, Any]:
        """Return what is shown of the model, its colouring the charge where one stands."""
        with self.lock:
            held = dict(self.looks.get(self._key(model), {}))
        if "colour" not in held:
            held["colour"] = "charge" if model.charged("charge") else "chain"
        for name, value in (
            ("frame", 0),
            ("overlay", False),
            ("clip", False),
            ("find", ""),
            ("fetch", ""),
            ("fetch_source", "rcsb"),
            ("fetch_assembly", None),
        ):
            held.setdefault(name, value)
        held.setdefault("picked", [])
        held.setdefault("background", None)
        held.setdefault("charges", None)
        return held

    def _set_look(self, model: MolecularModel, **values: object) -> None:
        with self.lock:
            self.looks.setdefault(self._key(model), {}).update(values)

    def edit(self, model: MolecularModel) -> dict[str, Any]:
        """Return Charge edit's edit in hand: residue, kind, state, number, and the variant's."""
        with self.lock:
            held = dict(self.edits.get(self._key(model), {}))
        held.setdefault("residue", None)
        held.setdefault("kind", "state")
        held.setdefault("state", None)
        held.setdefault("number", None)
        held.setdefault("name", f"{model.name}-variant")
        held.setdefault("copy", False)
        return held

    def dismissed_of(self, model: MolecularModel) -> set[str]:
        """Return the keys of the warnings dismissed on the model."""
        with self.lock:
            return set(self.dismissed.get(self._key(model), set()))

    def _set_edit(self, model: MolecularModel, **values: object) -> None:
        with self.lock:
            self.edits.setdefault(self._key(model), {}).update(values)

    def background(self, context: Context, look: dict[str, Any]) -> str:
        """Return the molecule's background: the look's, else the setting's."""
        chosen = look["background"] or self.opened.settings.value("viewer_background")
        return BACKGROUNDS.get(str(chosen), BACKGROUNDS["near-black"])

    def positive(self, context: Context, look: dict[str, Any]) -> Literal["blue", "red"]:
        """Return the colour a positive charge takes: the look's, else the setting's."""
        chosen = look["charges"]
        return context.look.positive if chosen is None else CHARGES[str(chosen)]  # type: ignore[return-value]

    # -- the reads ---------------------------------------------------------------------------

    def tools(self, context: Context) -> object:
        """Return Molecular's tools in their order, each with its title, case paths and topics."""
        return [
            ToolEntry(
                id=f"{NAME}:{tool.id}",
                title=tool.title,
                paths=[*tool.fields, *tool.parts, *tool.conditional],
                topics=list(SCENE_TOPICS),
            ).model_dump(mode="json")
            for tool in _suite_tools()
        ]

    def pane(self, context: Context, item: str, tool: str) -> object:
        """Return the form of ``tool`` for the molecular model ``item``."""
        found = _tool(tool)
        model = self.model(context, item)
        with model.keyed_once():
            sections = _Form(self, context, model, found).sections()
        return ServedForm(sections=sections).shown_in(context.look).model_dump(mode="json")

    def states(self, context: Context, item: str = "") -> object:
        """Return each tool's state for ``item``, by tool id; none for an item not a molecular's.

        With no item, each molecular model's, by item.
        """
        if not item:
            return every_state(context, NAME, lambda each: self.states(context, each))
        if not item.startswith(f"{NAME}/"):
            return {}
        model = self.model(context, item)
        tools = _suite_tools()
        # The PQR file sets the values of each tool whose stage it takes the place of.
        held = {tool.id for tool in tools if model.unbuilt(tool.id) is not None}
        return states_of(model, NAME, tools, held)

    def scene(self, context: Context, model: str, part: str = "structure", **_view: str) -> object:
        """Return the molecule's scene: ``orientation`` for Prepare, else ``structure``.

        A pick or a look that keeps the structure names the same files, so the view reads none
        again.
        """
        if part not in ("structure", "orientation"):
            raise InvalidValueError(f"A molecule's view is structure or orientation, not {part}.")
        shown = self.model(context, model)
        look = self.look(shown)
        positive = self.positive(context, look)
        where = {"root": str(shown.project.root), "model": shown.name}
        with shown.keyed_once():
            background = self.background(context, look)
            placed = self.placed(shown, context.look) if part == "orientation" else None
            if isinstance(placed, str):
                # A draft the preparation refuses says why in place of the molecule.
                return scenes.molecule(
                    _empty(),
                    {},
                    background=background,
                    topics=SCENE_TOPICS,
                    context=where,
                    empty=placed,
                    leads_to=to_tool(f"{NAME}/{shown.name}", f"{NAME}:prepare"),
                )
            text, form = structure_text(shown) if placed is None else source_text(placed[0])
            if not text:
                return scenes.molecule(
                    _empty(),
                    {},
                    background=background,
                    topics=SCENE_TOPICS,
                    context=where,
                    empty=EMPTY_MOLECULE,
                    leads_to=to_build(shown, f"{NAME}:prepare"),
                    drop=self.drop(shown),
                )
            count = frame_count(shown) if placed is None else 1
            frames = (
                range(min(count, OVERLAY_MOST))
                if look["overlay"] and placed is None
                else (max(0, min(int(look["frame"]), count - 1)),)
            )
            # The camera is kept while the first frame stands, whichever frame is drawn.
            framing = structure_stamp(shown) if placed is None else source_stamp(placed[0])
            # The viewer keeps what it read from an address, so a structure rebuilt, in any frame
            # drawn, takes a new one.
            stamp = drawn_stamp(shown, frames) if placed is None else framing
            structure_url = _file_url(
                shown.name, "structure" if placed is None else "source", v=stamp
            )
            layers = shown.project.models.layers(shown.name)
            colours = self.colours(
                shown, look, [layer.colour for layer in layers], framing, positive=positive
            )
            membrane = shown.membrane()[0]
            document = scene(
                shown,
                structure_url=structure_url,
                components=components(
                    layers,
                    backbone=backbone(shown),
                    sets=[self.drawn(shown, look, layer, frames[0]) for layer in layers],
                    colours={
                        **{name: address for name, (address, _) in colours.items()},
                        "tool": colours[str(look["colour"])][0],
                    },
                ),
                form=form,
                frames=frames,
                side_on=membrane if part == "orientation" or look["clip"] else None,
                clip=bool(look["clip"]),
                transform=None if placed is None else _transform(placed[1]),
                extent=None if placed is None else placed[2],
            )
            files = {
                f"{structure_url}&frame={frame}": f"{structure_url}&frame={frame}"
                for frame in frames
            }
            for address, _ in colours.values():
                if address is not None:
                    files[address] = address
            return scenes.molecule(
                document,
                files,
                background=background,
                topics=SCENE_TOPICS,
                picked=self.picked(shown, look),
                bar=self.bar(context, shown, look, layers, colours, positive=positive),
                pick=f"{NAME}/pick",
                switches=[{"id": "cut", "label": "Cut", "on": bool(look["clip"]), "icon": "clip"}],
                switch=f"{NAME}/switch",
                context=where,
                framing=framing,
                axis=extent_a(shown),
            )

    def placed(
        self, model: MolecularModel, look: Look
    ) -> tuple[Path, Placement, tuple[float, float]] | str | None:
        """Return the draft Prepare holds as a save would place it, or why it is refused.

        None where no value is typed, and *Orientation* draws the built ensemble.
        """
        if not model.has_structure() or not draft(model).typed:
            return None
        try:
            return draft_placement(model, draft(model))
        except (NanopnpError, ValueError, OSError, RuntimeError) as error:
            # The readers' own errors too: a file the reader cannot take says so in the view.
            return plain(str(error), look, getattr(error, "case_paths", ()))

    def colours(
        self,
        model: MolecularModel,
        look: dict[str, Any],
        used: list[str],
        stamp: str,
        *,
        positive: Literal["blue", "red"],
    ) -> dict[str, tuple[str | None, bool]]:
        """Return each colouring the tool and the layers use, with its address and its rows' say.

        The address is None, and the viewer's own colours stand, where it colours no residue.
        """
        found: dict[str, tuple[str | None, bool]] = {}
        for colour in dict.fromkeys([str(look["colour"]), *used]):
            if colour in ("tool", "one"):
                continue
            rows = annotation(model, colour, positive=positive)  # type: ignore[arg-type]
            # An edit moves a residue's charge, or the residues changed, and leaves the text alone.
            tint = hashlib.sha256(json.dumps(rows).encode()).hexdigest()[:12]
            address = (
                _file_url(model.name, "colours", by=colour, v=f"{stamp}-{tint}") if rows else None
            )
            found[colour] = (address, bool(rows))
        return found

    def drawn(
        self, model: MolecularModel, look: dict[str, Any], layer: Layer, frame: int
    ) -> list[str] | None:
        """Return the keys of the residues a layer draws; None for everything or one chain."""
        if layer.draws in ("all", "chain"):
            return None
        if layer.draws == "charged":
            return charged_keys(model, frame)
        if layer.draws == "tool":
            return self.picked(model, look)
        try:
            return named(layer.of, residues(model)) if layer.of.strip() else []
        except InvalidValueError:
            # A name the structure no longer holds, as after a new file, draws nothing.
            return []

    def bar(
        self,
        context: Context,
        model: MolecularModel,
        look: dict[str, Any],
        layers: list[Layer],
        colours: dict[str, tuple[str | None, bool]],
        *,
        positive: Literal["blue", "red"],
    ) -> dict[str, Any] | None:
        """Return the colour bar of the first layer coloured by charge or variation, if any."""
        for layer in layers:
            colour = str(look["colour"]) if layer.colour == "tool" else layer.colour
            if not colours.get(colour, (None, False))[1]:
                continue
            if colour == "charge" and model.charged(colour):
                return _bar(positive, context.look.text)
            if colour == "variation" and (most := variation_most_nm(model)) is not None:
                return _variation_bar(context.look.text, most)
        return None

    def drop(self, model: MolecularModel) -> dict[str, Any] | None:
        """Return where a file dropped on the empty molecule is sent: its structure file's write.

        A model that names no file yet takes a PQR file too, by the same write. None where the
        model takes no file: one that reads a PQR file.
        """
        if model.pqr() is not None:
            return None
        return {
            "write": f"{NAME}/set",
            "context": {
                "root": str(model.project.root),
                "item": f"{NAME}/{model.name}",
                "tool": f"{NAME}:prepare",
                "field": SOURCE,
            },
            "accepts": list(_source_suffixes(model)),
        }

    def picked(self, model: MolecularModel, look: dict[str, Any]) -> list[str]:
        """Return the residues drawn selected; every chain's copy while one is edited."""
        keys = [str(each) for each in look["picked"]]
        if not keys or look.get("tool") != "edit":
            return keys
        numbers = {key.partition(":")[2] for key in keys}
        return [key for key, _ in residues(model) if key.partition(":")[2] in numbers]

    def file(
        self,
        context: Context,
        model: str,
        what: str,
        frame: str = "0",
        by: str = "chain",
        v: str = "",
    ) -> object:
        """Return a file a molecule's scene names: a frame's structure, or its colours."""
        shown = self.model(context, model)
        with shown.keyed_once():
            if what == "structure":
                try:
                    index = int(frame)
                except ValueError:
                    raise InvalidValueError(f"A frame is a whole number, not {frame}.") from None
                text, form = structure_text(shown, index)
                return Text(text, "chemical/x-mmcif" if form == "mmcif" else "chemical/x-pdb")
            if what == "source":
                text, form = source_text(shown.raw_source())
                return Text(text, "chemical/x-mmcif" if form == "mmcif" else "chemical/x-pdb")
            if what == "colours":
                if by not in (*COLOURINGS, "variation"):
                    raise InvalidValueError(
                        f"The molecule is coloured by {_choices([*COLOURINGS, 'variation'])}."
                    )
                positive = self.positive(context, self.look(shown))
                rows = annotation(shown, by, positive=positive)
                return Text(json.dumps(rows), "application/json")
        raise InvalidValueError(f"A molecule's file is its structure or its colours, not {what}.")

    def groups(self, context: Context, model: str, **_view: str) -> object:
        """Return the table of the titratable groups of the frame shown.

        A row a group, with its pKa in the frame and its lowest and highest over the frames; a
        row a residue where the protonation titrated none.
        """
        shown = self.model(context, model)
        look = self.look(shown)
        with shown.keyed_once():
            rows = titration_states(shown, int(look["frame"]))
        text = context.look.text
        charge_unit = context.look.unit("e")[0]

        def said(value: object) -> str:
            number = _number(value)
            return "" if number is None else text(number, "")

        def charge(value: object) -> float | None:
            number = _number(value)
            return None if number is None else context.look.converted(number, "e")

        cells = [
            (
                str(row["group"]),
                str(row["kind"]),
                said(row["pka"]),
                said(row["lowest"]),
                said(row["highest"]),
                said(charge(row["applied_e"])),
                "none" if row["expected_e"] is None else said(charge(row["expected_e"])),
                "left unapplied" if row["unapplied"] else "applied",
            )
            for row in rows
        ]
        values = [
            [
                None,
                None,
                _number(row["pka"]),
                _number(row["lowest"]),
                _number(row["highest"]),
                charge(row["applied_e"]),
                charge(row["expected_e"]),
                None,
            ]
            for row in rows
        ]
        return scenes.table(
            f"Titratable groups, {shown.name}",
            [
                f"{each} ({charge_unit})" if each in CHARGE_COLUMNS else each
                for each in GROUP_COLUMNS
            ],
            cells,
            values=values,
            notes=[] if rows else [UNBUILT_GROUPS if shown.has_structure() else PQR_GROUPS],
            topics=SCENE_TOPICS,
            keys=[str(row["key"]) for row in rows],
            picked=[str(each) for each in look["picked"]],
            filter=True,
            pick=f"{NAME}/pick",
            context={"root": str(shown.project.root), "model": shown.name},
            leads_to=to_build(shown, f"{NAME}:protonation"),
        )

    def titration(self, context: Context, model: str, **_view: str) -> object:
        """Return *Net charge against pH*: each frame's averaged net charge from pH 0 to 14.

        Over two frames or more, their mean, lowest and highest too. A rule marks the case's pH,
        where each frame's net charge is marked, and a marker stands for each group the curve
        titrates at its mean pKa, on the mean curve: one clicked picks its residue.
        """
        shown = self.model(context, model)
        with shown.keyed_once():
            view = protonation_view(shown)
            pqr = shown.pqr() is not None
        title = "The averaged net charge against pH"
        ph_label = "pH"
        charge_label = f"Net charge ({context.look.unit('e')[0]})"
        if view is None:
            empty = Panel(Axis(ph_label, range=PH_RANGE), Axis(charge_label, range=(-1.0, 1.0)))
            note = STEADY_PQR if pqr else UNBUILT_CURVE
            chart = Chart((empty,), notes=(note,), label=f"{title}: nothing drawn")
            leads_to = to_build(shown, f"{NAME}:protonation")
            return scenes.plot(chart, look=context.look, topics=SCENE_TOPICS, leads_to=leads_to)
        return self._titration_plot(context, shown, view, title, (ph_label, charge_label))

    def _titration_plot(
        self,
        context: Context,
        shown: MolecularModel,
        view: ProtonationView,
        title: str,
        labels: tuple[str, str],
    ) -> object:
        import numpy as np

        table = view.table
        ph = np.round(np.arange(PH_STEPS + 1) * (PH_RANGE[1] - PH_RANGE[0]) / PH_STEPS, 10)
        factor = context.look.unit("e")[1]
        curves = averaged_net_charge(table, ph) * factor
        xs = tuple(float(each) for each in ph.tolist())
        series: list[Series] = []
        several = len(curves) > 1
        for frame, curve in enumerate(curves.tolist()):
            series.append(
                Series(
                    f"frame-{frame + 1}",
                    "Frames" if several else "Net charge",
                    xs,
                    tuple(curve),
                    SERIES[1] if several else SERIES[0],
                )
            )
        if several:
            series.append(Series("mean", "Mean", xs, tuple(curves.mean(axis=0)), SERIES[0]))
            for which, values in (("lowest", curves.min(axis=0)), ("highest", curves.max(axis=0))):
                series.append(Series(which, "Range", xs, tuple(values), SERIES[2], dash=(4, 3)))
        notes: list[str] = []
        rules: list[Rule] = []
        case_ph = table.header.get("ph")
        source = view.summary.get("source")
        if source == "inputs.pqr":
            notes.append(STEADY_PQR)
        elif not view.titrated:
            notes.append(STEADY_UNTITRATED)
        if isinstance(case_ph, int | float) and not isinstance(case_ph, bool):
            at = float(case_ph)
            rules.append(Rule("ph", at, f"The case's pH, {context.look.text(at, '')}"))
            series.append(
                Series(
                    "at-ph",
                    "At the case's pH",
                    tuple(at for _ in view.q_net_e),
                    tuple(each * factor for each in view.q_net_e),
                    SERIES[3],
                    marks=True,
                    joined=False,
                )
            )
        titrated = titrated_groups(table)
        keys = group_keys(table)
        if titrated:
            means = [mean for _, mean, _, _ in titrated]
            on_curve = averaged_net_charge(table, means).mean(axis=0) * factor
            series.append(
                Series(
                    "groups",
                    "Groups' pKa",
                    tuple(means),
                    tuple(float(each) for each in on_curve.tolist()),
                    SERIES[4],
                    marks=True,
                    joined=False,
                )
            )
        chart = Chart(
            (Panel(Axis(labels[0], range=PH_RANGE), Axis(labels[1])),),
            series=tuple(series),
            rules=tuple(rules),
            notes=tuple(notes),
            label=title,
            key="above",
        )
        return scenes.plot(
            chart,
            look=context.look,
            topics=SCENE_TOPICS,
            picks={"groups": [keys[index] for index, _, _, _ in titrated]} if titrated else None,
            pick=f"{NAME}/pick" if titrated else None,
            context={"root": str(shown.project.root), "model": shown.name},
        )

    def rmsd(self, context: Context, model: str, **_view: str) -> object:
        """Return *Frames' RMSD*: each frame's RMSD from the first, as the structure's stage has it.

        The RMSD is the C-alpha fit's after superposition; a rule marks the frame shown, and a
        point clicked shows its frame.
        """
        shown = self.model(context, model)
        look = self.look(shown)
        with shown.keyed_once():
            recorded = _recorded_frames(shown)
            note = None if recorded is not None else _no_rmsd(shown)
        title = "Each frame's RMSD from the first, after superposition"
        rmsd_label = "RMSD (nm)"
        if recorded is None:
            empty = Panel(Axis("frame", range=(0.0, 1.0)), Axis(rmsd_label, range=(0.0, 1.0)))
            chart = Chart((empty,), notes=(note or UNBUILT_RMSD,), label=f"{title}: nothing drawn")
            leads_to = to_build(shown, f"{NAME}:ensemble")
            return scenes.plot(chart, look=context.look, topics=SCENE_TOPICS, leads_to=leads_to)
        numbers = tuple(float(k + 1) for k in range(len(recorded.rmsd_nm)))
        at = min(int(look["frame"]), len(numbers) - 1) + 1
        # A frame is counted whole: the chart's own ticks would fall between frames.
        step = math.ceil(len(numbers) / 10)
        ticks = numbers[::step]
        chart = Chart(
            (
                Panel(
                    Axis("frame", ticks=ticks),
                    Axis(rmsd_label, range=_rmsd_range(recorded.rmsd_nm)),
                ),
            ),
            series=(
                Series(
                    "rmsd",
                    "RMSD",
                    numbers,
                    recorded.rmsd_nm,
                    SERIES[0],
                    marks=True,
                ),
            ),
            rules=(Rule("shown", float(at), f"Frame shown, {at}"),),
            label=title,
        )
        return scenes.plot(
            chart,
            look=context.look,
            topics=SCENE_TOPICS,
            picks={"rmsd": [str(int(each)) for each in numbers]},
            pick=f"{NAME}/frame",
            context={"root": str(shown.project.root), "model": shown.name},
        )

    def exposed(self, context: Context, model: str, **_view: str) -> object:
        """Return the table of the values ``model`` exposes: each field's label, then its name."""
        return self.exposing.table(context, self.model(context, model), SCENE_TOPICS)

    # -- the writes --------------------------------------------------------------------------

    def set(  # noqa: PLR0913 - a form's write names one of these
        self,
        context: Context,
        root: str,
        item: str,
        tool: str,
        field: str | None = None,
        value: object = None,
        reset: bool = False,
        action: str | None = None,
        file: object = None,
    ) -> object:
        """Set ``field``, reset it, take a ``file`` from this computer, or run ``action``.

        ``file`` is the :class:`~nanopnp.gui.workbench.interface.Upload` a multipart write hands
        over.

        Saving a variant answers ``{select: "molecular/<name>"}``, which the host selects, and a
        PQR file names *View* beside it, the first tool whose form the file does not hold.
        """
        project = project_of(context, root)
        found = _tool(tool)
        model = self.model(context, item)
        with refused(project, context.look, field), model.keyed_once():
            if action is not None:
                return self._act(context, model, found, action)
            if field is None:
                raise InvalidValueError("A write of a form names a field or an action.")
            if file is not None:
                shows = self._take(context, model, field, file)
            else:
                shows = self._write(context, model, found, field, None if reset else value)
        return shows or True

    def shown(
        self, context: Context, root: str, item: str, tool: str, entry: int | None = None
    ) -> object:
        """Hold ``tool`` as the one shown of ``item``, which the view's picks follow.

        ``entry`` names the queue's entry whose line showed the tool; Molecular follows none.
        """
        project_of(context, root)
        found = _tool(tool)
        model = self.model(context, item)
        # The view's picks name every chain's copy while Charge edit is the tool shown.
        look = self.look(model)
        if look.get("tool") != found.id:
            self._set_look(model, tool=found.id)
            if found.id == "edit" and look["picked"]:
                # Charge edit shown takes the residue picked elsewhere as its edit's.
                with model.keyed_once():
                    self._as_edit(model, str(look["picked"][0]))
            context.changed(TOPIC)
        return True

    def switch(self, context: Context, root: str, model: str, id: str, on: bool) -> object:
        """Press a switch of the molecule's strip: ``cut`` cuts the front half away."""
        project_of(context, root)
        if id != "cut":
            raise InvalidValueError(f"The molecule has no switch {id}.")
        self._set_look(self.model(context, model), clip=bool(on))
        context.changed(TOPIC)
        return bool(on)

    def frame(self, context: Context, root: str, model: str, key: str | None = None) -> object:
        """Show the frame ``key``, counted from 1, that a point of *Frames' RMSD* names."""
        project_of(context, root)
        shown = self.model(context, model)
        with shown.keyed_once():
            count = frame_count(shown)
        number = _float(key, "Frame shown")
        if not (number.is_integer() and 1 <= number <= count):
            raise InvalidValueError(
                f"Frame shown is a whole number, 1 ≤ frame ≤ {count}, not {key}."
            )
        self._set_look(shown, frame=int(number) - 1)
        context.changed(TOPIC)
        return {"said": f"Frame shown: {int(number)}."}

    def pick(self, context: Context, root: str, model: str, key: str | None = None) -> object:
        """Pick the residue ``key``, or none; the one picked again unpicks."""
        project_of(context, root)
        shown = self.model(context, model)
        look = self.look(shown)
        picked = [] if key is None or [key] == look["picked"] else [str(key)]
        # A pick in the molecule or the table replaces the residue typed, which names another.
        self._set_look(shown, find="")
        self._picked(context, shown, picked)
        return picked[0] if picked else None

    def _picked(self, context: Context, shown: MolecularModel, picked: list[str]) -> None:
        self._set_look(shown, picked=picked)
        if picked and self.look(shown).get("tool") == "edit":
            with shown.keyed_once():
                self._as_edit(shown, picked[0])
        context.changed(TOPIC)

    def _as_edit(self, shown: MolecularModel, key: str) -> None:
        # A residue picked is the edit's: the parent residue, as an edit names it.
        named = dict(residues(shown)).get(key)
        if named is not None:
            resname, _, number = named.split(",")[0].partition(" ")
            self._set_edit(shown, residue=f"{parent_residue(resname)} {number}")

    def reads(self) -> dict[str, Handler]:
        """Return the reads by the names the page calls them by."""
        return {
            "tools": self.tools,
            "pane": self.pane,
            "states": self.states,
            "scene": self.scene,
            "file": self.file,
            "groups": self.groups,
            "titration": self.titration,
            "rmsd": self.rmsd,
            "exposed": self.exposed,
        }

    def writes(self) -> dict[str, Handler]:
        """Return the writes by the names the page calls them by."""
        return {
            "set": self.set,
            "shown": self.shown,
            "switch": self.switch,
            "pick": self.pick,
            "frame": self.frame,
        }

    # -- what the writes do ------------------------------------------------------------------

    def _act(self, context: Context, model: MolecularModel, tool: Tool, action: str) -> object:
        verb, _, what = action.partition(":")
        stage = BUILDS.get(tool.id, (None, "", ""))[0]
        if verb == "build" and stage is not None:
            self._build(context, model, stage)
        elif verb == "cancel":
            model.cancel()
            context.changed(TOPIC)
            context.changed("frame:queue")
        elif verb == "dismiss":
            model.dismiss()
            context.changed(TOPIC)
            context.changed("frame:problems")
        elif verb == "dismiss-warning" and what:
            with self.lock:
                self.dismissed.setdefault(self._key(model), set()).add(what)
            context.changed(TOPIC)
        elif verb in ("estimate", "flip"):
            _moved(model, verb)
            context.changed(TOPIC)
        elif verb in ("save-prepared", "fetch"):
            # Each writes the model's structure file: the draft saved, or the download.
            (self._save_prepared if verb == "save-prepared" else self._fetch)(context, model)
        elif verb == "chain" and what:
            self._chain(context, model, what)
        elif verb == "pick" and what:
            self.pick(context, str(model.project.root), model.name, what)
        elif verb == "add-edit":
            self._add_edit(context, model)
        elif verb == "remove-edit" and what.isdigit():
            held = model.edits()
            if int(what) >= len(held):
                raise InvalidValueError(f"The model holds no edit {int(what) + 1}.")
            del held[int(what)]
            self._put_edits(context, model, held)
        elif verb == "save-variant":
            return self._save_variant(context, model)
        elif verb in ("add-layer", "remove-layer", "reset-layers"):
            self._set_layers(context, model, acted(model.project.models.layers(model.name), action))
        elif verb == "unexpose" and what:
            self.exposing.unexpose(model, what)
            file_changed(context, TOPIC)
        else:
            raise InvalidValueError(f"Molecular's forms have no action {action}.")
        return True

    def _set_layers(
        self, context: Context, model: MolecularModel, layers: list[Layer] | None
    ) -> None:
        # A model with no structure has nothing to draw; a PQR model's atoms take layers too.
        if _empty_model(model):
            raise InvalidValueError(NO_STRUCTURE)
        model.project.models.set_layers(model.name, layers)
        context.changed(LAYERS_TOPIC)

    def _build(self, context: Context, model: MolecularModel, stage: str) -> None:
        held = NO_STRUCTURE if _empty_model(model) else model.build_held()
        if held is not None:
            raise InvalidValueError(held)
        model.build(stage)
        context.changed(TOPIC)
        context.changed("frame:queue")

    def _writable(self, model: MolecularModel, *, source: bool = False) -> None:
        # A model with neither a structure nor a PQR file takes its structure file first, and
        # ``source`` names that write: the file's field, its upload, the drop and the fetch.
        if not model.has_structure():
            if model.pqr() is not None:
                raise InvalidValueError(PQR_HELD)
            if not source:
                raise InvalidValueError(NO_STRUCTURE)

    def _chain(self, context: Context, model: MolecularModel, chain: str) -> None:
        self._writable(model)
        held = model.source_chains()
        if "+" in held:
            raise InvalidValueError(GROUPED_HELD, case_paths=(CHAINS,))
        named = [] if held == "all" else [c.strip() for c in held.split(",")]
        found = model.chains()
        chosen = [c for c in named if c] if named else list(found)
        chosen = [c for c in chosen if c != chain] if chain in chosen else [*chosen, chain]
        if not chosen:
            raise InvalidValueError("Keep at least one chain.")
        whole = set(chosen) == set(found)
        # A chain named that the file's list lacks stays named, after the file's own.
        ordered = [*(c for c in found if c in chosen), *(c for c in chosen if c not in found)]
        # Every chain is the default, which a fork over a source that names some holds itself.
        source = model.source()
        kept = ",".join(ordered) if source is None else model.chains_in(source, ",".join(ordered))
        values = {} if whole else {CHAINS: kept}
        model.project.models.set_values(
            "molecular", model.name, values, defaults=(CHAINS,) if whole else ()
        )
        model.dismiss()
        file_changed(context, TOPIC)

    def _add_edit(self, context: Context, model: MolecularModel) -> None:
        held = self.edit(model)
        residue, kind = held["residue"], str(held["kind"])
        if not residue:
            raise InvalidValueError("Choose a residue first, in the list or in the molecule.")
        value = held["state"] if kind == "state" else held["number"]
        if value is None or value == "":
            raise InvalidValueError(f"Give the {EDIT_KINDS[kind].lower()}.")
        if kind == "charge_change_e":
            change = float(str(value))
            if not change.is_integer():
                raise InvalidValueError("A charge change is a whole number of e.")
            value = int(change)
        self._put_edits(context, model, [*model.edits(), {"residue": str(residue), kind: value}])

    def _put_edits(
        self, context: Context, model: MolecularModel, edits: list[dict[str, Any]]
    ) -> None:
        if model.in_place():
            # A linked variant without a list of its own reads its source's edits.
            emptied: list[dict[str, Any]] | None = [] if model.parent() is not None else None
            model.project.models.set_value(
                "molecular", model.name, "charge.edits", edits or emptied
            )
            model.dismiss()
            file_changed(context, TOPIC)
            return
        # A model that is no variant and holds no edit stages them until they are saved as one.
        model.stage(edits[len(model.edits(staged=False)) :])
        context.changed(TOPIC)

    def _save_variant(self, context: Context, model: MolecularModel) -> object:
        staged = model.staged()
        if not staged:
            raise InvalidValueError(
                "Add an edit first: a variant holds its parent's values and its edits."
            )
        held = self.edit(model)
        name = str(held["name"] or "").strip()
        with making(self.opened, model.project):
            model.project.models.save_variant(model.name, name, staged, copy=bool(held["copy"]))
        model.stage([])
        with self.lock:
            self.edits.pop(self._key(model), None)
        file_changed(context, TOPIC)
        return {"select": f"{NAME}/{name}"}

    def _take(self, context: Context, model: MolecularModel, field: str, file: object) -> object:
        if field not in (SOURCE, TRAJECTORY):
            raise InvalidValueError(
                f"Molecular's forms take a file only as {FIELDS[SOURCE].label} or "
                f"{FIELDS[TRAJECTORY].label}."
            )
        if not isinstance(file, Upload):
            raise InvalidValueError(
                "A file from this computer is sent as a part of the write, not as a value."
            )
        name = file.name
        _named(model, field, name)
        # A model that takes no file is refused before the file is copied into the inputs.
        self._writable(model, source=field == SOURCE)
        with tempfile.TemporaryDirectory(prefix="nanopnp-upload-") as folder:
            held = file.save(Path(folder) / name)
            if field == SOURCE and _is_pqr(name):
                return self._charged(context, model, held)
            group = self._first_group(model, held) if field == SOURCE else None
            copied = model.project.inputs.add(held)
        if field == SOURCE:
            self._source(context, model, copied, group)
        else:
            self._trajectory(context, model, copied)
        return None

    def _charged(self, context: Context, model: MolecularModel, file: Path) -> object:
        """Start an empty model from a PQR file; return the model's item and *View*, to show."""
        kept = (model.project.root / INPUTS_FOLDER / file.name).is_file()
        if file.is_file():
            # Read before it is copied: a file that does not read leaves nothing.
            try:
                parse_pqr(file.read_text(encoding="utf-8"), source=file.name)
            except UnicodeDecodeError:
                raise InvalidValueError(
                    f"{file.name} does not read as a PQR file. It is not UTF-8 text."
                ) from None
        copied = model.project.inputs.add(file)
        path = model.project.inputs.path_for("molecular", copied)
        try:
            model.project.models.set_values(
                "molecular", model.name, {PQR_PATH: path, PQR_FORMAT: "pqr"}
            )
        except BaseException:
            if not kept:
                copied.unlink(missing_ok=True)
            raise
        model.dismiss()
        file_changed(context, TOPIC)
        return {"select": f"{NAME}/{model.name}", "tool": f"{NAME}:view"}

    def _first_group(self, model: MolecularModel, file: Path) -> str | None:
        """Return the point group a model's first structure file is written with, else None.

        A file absent is left to the copy, which refuses it.
        """
        if model.has_structure() or not file.is_file():
            return None
        return chain_group(file)

    def _source(
        self, context: Context, model: MolecularModel, copied: Path, group: str | None
    ) -> None:
        self._writable(model, source=True)
        path = model.project.inputs.path_for("molecular", copied)
        if group is None:
            _name_file(model, copied, path)
        else:
            # The first file and its point group form a case only together: one write.
            model.project.models.set_values(
                "molecular", model.name, {SOURCE: path, POINT_GROUP: group}
            )
        # What was typed was of the file before.
        draft(model).typed = False
        model.dismiss()
        file_changed(context, TOPIC)

    def _save_prepared(self, context: Context, model: MolecularModel) -> None:
        self._writable(model)
        written = save_prepared(model, draft(model))
        path = model.project.inputs.path_for("molecular", written)
        _name_file(model, written, path)
        model.dismiss()
        file_changed(context, TOPIC)
        self._build(context, MolecularModel(model.project, model.name, model.queue), "structure")

    def _fetch(self, context: Context, model: MolecularModel) -> None:
        # The download is the model's structure file, as a file browsed or sent would be.
        if self.opened.settings.value(FETCH_SETTING) is not True:
            raise InvalidValueError(FETCH_OFF)
        self._writable(model, source=True)
        look = self.look(model)
        pdb_id = str(look["fetch"])
        if not pdb_id:
            raise InvalidValueError(FETCH_UNTYPED)
        source: Literal["rcsb", "opm"] = "opm" if look["fetch_source"] == "opm" else "rcsb"
        assembly = None if source == "opm" else look["fetch_assembly"]
        name = fetched_name(pdb_id, assembly=assembly, source=source)
        kept = (model.project.root / INPUTS_FOLDER / name).is_file()
        fetched = model.project.inputs.fetch(pdb_id, assembly=assembly, source=source)
        try:
            group = self._first_group(model, fetched)
        except InvalidValueError:
            # A download the model cannot take is not left among the inputs.
            if not kept:
                fetched.unlink(missing_ok=True)
            raise
        self._source(context, model, fetched, group)

    def _trajectory(self, context: Context, model: MolecularModel, copied: Path) -> None:
        path = model.project.inputs.path_for("molecular", copied)
        model.project.models.set_value("molecular", model.name, TRAJECTORY, path)
        model.dismiss()
        file_changed(context, TOPIC)

    def _write(
        self, context: Context, model: MolecularModel, tool: Tool, field: str, value: object
    ) -> object:
        if field == SOURCE:
            return self._browsed(context, model, value)
        self._write_value(context, model, tool, field, value)
        return None

    def _browsed(self, context: Context, model: MolecularModel, value: object) -> object:
        if value is None:
            raise InvalidValueError("A molecular model names a structure file.")
        file = Path(str(value)).expanduser()
        _named(model, SOURCE, file.name)
        self._writable(model, source=True)
        if _is_pqr(file.name):
            return self._charged(context, model, file)
        group = self._first_group(model, file)
        self._source(context, model, model.project.inputs.add(file), group)
        return None

    def _write_value(
        self, context: Context, model: MolecularModel, tool: Tool, field: str, value: object
    ) -> None:
        if field.startswith("prepare."):
            self._writable(model)
            name = field.removeprefix("prepare.")
            if name in ("tilt", "azimuth", "centre"):
                value = None if value is None else _float(value, label_of_field(field))
            elif name == "registration":
                value = "" if value is None else str(value)
            else:
                raise InvalidValueError(f"Prepare has no value {name}.")
            held_draft = draft(model)
            if name == "centre":
                # A height typed takes the place of the file's own, which an empty box gives back.
                held_draft.update(
                    keep_height=value is None and placed_in_membrane(model.raw_source())
                )
                value = 0.0 if value is None else value
            held_draft.update(**{name: value, "typed": True})
            context.changed(TOPIC)
            return
        if field.startswith(("look.", "fetch.")):
            self._look(context, model, field, value)
            return
        if field.startswith("layers."):
            held = model.project.models.layers(model.name)
            self._set_layers(context, model, written(held, field, value, residues(model)))
            return
        if field.startswith(("edit.", "variant.")):
            self._edit_field(context, model, field, value)
            return
        if field == EXPOSE:
            self.exposing.expose(model, value)
        elif field.startswith("exposed:"):
            self.exposing.write(model, field, value, context.look)
        elif field == TRAJECTORY and field in tool.fields and value is not None:
            _named(model, field, Path(str(value)).name)
            self._writable(model)
            self._trajectory(context, model, model.project.inputs.add(str(value)))
            return
        elif field in tool.fields:
            self._writable(model)
            if value is None and _value_of(model.written(), field) is None:
                return
            model.project.models.set_value(
                "molecular", model.name, field, typed(field, value, context.look)
            )
        else:
            raise InvalidValueError(f"Molecular's forms have no field {field}.")
        model.dismiss()
        file_changed(context, TOPIC)

    def _look(self, context: Context, model: MolecularModel, field: str, value: object) -> None:
        name = field.removeprefix("look.")
        if field == FETCH_ID:
            self._writable(model, source=True)
            # The ID is held as the residue typed is: the fetch reads it, and says what an ID is.
            self._set_look(model, fetch="" if value is None else str(value).strip())
        elif field == FETCH_SOURCE:
            self._writable(model, source=True)
            if value not in FETCH_SOURCES:
                raise InvalidValueError(f"The source is {_choices(FETCH_SOURCES.values())}.")
            self._set_look(model, fetch_source=value)
        elif field == FETCH_ASSEMBLY:
            self._writable(model, source=True)
            number = None if value is None else _float(value, "The biological assembly")
            if number is not None and not (number.is_integer() and number >= 1):
                raise InvalidValueError("A biological assembly is a whole number ≥ 1.")
            self._set_look(model, fetch_assembly=None if number is None else int(number))
        elif field in LOOKS:
            if value is not None and value not in LOOKS[field]:
                raise InvalidValueError(
                    f"{label_of_field(field)} is one of {_choices(LOOKS[field])}."
                )
            held = None if value in (None, SETTING) else str(value)
            if name == "colour" and held is None:
                with self.lock:
                    self.looks.get(self._key(model), {}).pop(name, None)
            else:
                self._set_look(model, **{name: held})
        elif name == "frame":
            number = 1 if value is None else int(_float(value, "Frame shown"))
            self._set_look(model, frame=max(0, number - 1))
        elif name == "overlay":
            self._set_look(model, overlay=bool(value))
        elif name == "find":
            text = "" if value is None else str(value).strip()
            # A residue the structure lacks is refused before the box or the pick changes.
            found = _found(model, text) if text else None
            self._set_look(model, find=text)
            self._picked(context, model, [] if found is None else [found])
        else:
            raise InvalidValueError(f"The view has no value {name}.")
        context.changed(TOPIC)

    def _edit_field(
        self, context: Context, model: MolecularModel, field: str, value: object
    ) -> None:
        name = field.partition(".")[2]
        if field == "edit.residue":
            named = model.residue_choices()
            if value is not None and value not in named:
                raise InvalidValueError(f"The structure has no residue {value}.")
            self._set_edit(model, residue=value)
            if value is not None:
                self._set_look(model, picked=[named[str(value)]], find="")
        elif field == "edit.kind":
            if value not in EDIT_KINDS:
                raise InvalidValueError(f"An edit sets {_choices(EDIT_KINDS.values())}.")
            self._set_edit(model, kind=value, number=None)
        elif field == "edit.state":
            if value is not None and value not in EDIT_STATES:
                raise InvalidValueError(f"A state is {_choices(EDIT_STATES)}.")
            self._set_edit(model, state=value)
        elif field == "edit.number":
            self._set_edit(model, number=None if value is None else _float(value, "The value"))
        elif field == "variant.name":
            self._set_edit(model, name="" if value is None else str(value))
        elif field == "variant.kind":
            if value not in (None, "linked", "copy"):
                raise InvalidValueError("A variant is linked or a full copy.")
            self._set_edit(model, copy=value == "copy")
        else:
            raise InvalidValueError(f"Charge edit has no value {name}.")
        context.changed(TOPIC)


# One tool's form of one model, read once: the sections the host draws.
class _Form:
    def __init__(
        self, side: MolecularSide, context: Context, model: MolecularModel, tool: Tool
    ) -> None:
        self.side = side
        self.context = context
        self.model = model
        self.tool = tool
        self.look = side.look(model)
        self.body = model.written()
        self.loads = model.loads()
        self.unloaded = "" if self.loads else unloaded(model)
        try:
            found = model.project.changes("molecular", model.name)
        except (*REFUSED, OSError):
            found = ()
        self.changes = {change.path: change.kind for change in found}
        self.fork = fork_of(context.look, model.project, "molecular", model.name, found)
        self.problem = model.problem()
        self.refusal = model.refusal()
        self.said = None if self.refusal is None else said(self.refusal[1], self.context.look.text)
        self.usable = self.loads and self.problem is None
        self.unusable = self.unloaded or f"{MODEL_BLOCKED}. Correct it first."
        self.structure = self.usable and model.has_structure()
        self.pqr = self.usable and not self.structure and model.pqr() is not None
        # A new model that names neither a structure nor a PQR file takes its structure first.
        self.empty = self.usable and not self.structure and not self.pqr

    def text(self, value: object, unit: str = "") -> str:
        if not isinstance(value, int | float) or isinstance(value, bool):
            return "unknown"
        return self.context.look.text(float(value), unit)

    def held(self, *, path: str | None = None) -> str | None:
        """Return why the tool's values cannot be set: the file, or a PQR model.

        A model with no structure yet holds every value but ``path`` the structure file's.
        """
        if not self.loads:
            return self.unloaded
        if self.pqr:
            return PQR_HELD
        if self.empty and path != SOURCE:
            return NO_STRUCTURE
        return None

    def sections(self) -> list[FormSection]:
        """Return the form: its notes and build, the tool's own, then what is built and recorded."""
        drawn = getattr(self, f"_{self.tool.id}")()
        built = [] if self.tool.id == "exposed" else [self.built()]
        record = recorded(self.model, self.tool.id, self.context.look)
        return [self.notes(), *drawn, *built, *record]

    # -- the notes and the build -------------------------------------------------------------

    def notes(self) -> FormSection:
        model = self.model
        notes = []
        if self.fork is not None and self.tool.id != "exposed":
            notes.append(self.fork.note())
        if self.pqr and self.tool.id != "exposed":
            notes.append(
                FormNote(
                    id="pqr",
                    tone="info",
                    lines=[
                        "A PQR file supplies the atoms and charges: nothing to prepare, align "
                        "or protonate.",
                        PQR_NO_OUTLINE,
                    ],
                )
            )
        progress = model.progress()
        if progress is not None:
            k, n, title, began = progress
            if began is None:
                words = f"Waiting for the queue: the build walks {n} stages"
            else:
                started = time.strftime("%H:%M:%S", time.localtime(began))
                words = f"Building: stage {k} of {n}, {title}, started at {started}"
            notes.append(FormNote(id="progress", tone="info", lines=[f"{words}."]))
        if self.problem is not None:
            notes.append(
                FormNote(
                    id="problem",
                    tone="error",
                    title="No case",
                    lines=[problem_words(self.model, self.problem, self.context.look)],
                )
            )
        if self.structure and self.tool.id == "view" and (missing := model.not_built()):
            # The protonation's build walks through the ensemble's.
            waits = to_build(model, f"{NAME}:protonation")
            notes.append(
                FormNote(
                    id="unbuilt",
                    tone="info",
                    lines=[f"Not built: {listed(missing, 'and')}. Build it in its tool."],
                    actions=[] if waits is None else [waits],
                )
            )
        if self.usable:
            dismissed = self.side.dismissed_of(model)
            for key, words in model.warnings(self.tool.id, self.text):
                if key in dismissed:
                    continue
                notes.append(
                    FormNote(
                        id=f"warning-{hashlib.sha256(key.encode()).hexdigest()[:8]}",
                        tone="warning",
                        lines=[plain(words, self.context.look)],
                        actions=[Action(id=f"dismiss-warning:{key}", label="Dismiss")],
                    )
                )
        if self.refusal is not None:
            notes.append(self.blocked(*self.refusal))
        return FormSection(notes=notes, actions=self.actions(progress is not None))

    def blocked(self, stage: str, refusal: Refusal) -> FormNote:
        # A check the workbench words keeps the library's message one click away (RUL-8.07-3).
        message = plain(refusal.message, self.context.look, refusal.case_paths)
        worded = self.said
        if worded is None:
            title = f"The build of the {STAGE_TITLES.get(stage, stage).lower()} stopped"
            lines, detail = [message], None
            field = self.model.refused_path(refusal)
        else:
            title, lines, detail, field = worded.title, list(worded.lines), [message], worded.field
        links = (
            [] if field not in FIELDS else [Action(id="show", label=label_of(field), field=field)]
        )
        return FormNote(
            id="refusal",
            tone="error",
            title=title,
            lines=lines,
            detail=detail,
            actions=[*links, Action(id="dismiss", label="Dismiss")],
            verdict=True,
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
            else NO_STRUCTURE
            if self.empty
            else self.model.build_held()
        )
        found = []
        if self.tool.id == "prepare":
            source = self.model.raw_source() if self.structure else None
            found.append(
                Action(
                    id="save-prepared",
                    label="Save prepared structure",
                    beside=True,
                    held=held or self.held() or (None if source is not None else NO_STRUCTURE),
                )
            )
        found.append(Action(id="build", label=label, primary=True, held=held))
        if building:
            found.append(Action(id="cancel", label="Cancel"))
        return found

    # -- a field ---------------------------------------------------------------------------

    def field(self, path: str, *, label: str | None = None) -> FormField:
        spec = FIELDS[path]
        own = _value_of(self.body, path)
        shown = own if own is not None else default(path)
        options = [str(option) for option in options_at(path) or ()]
        value: Any
        kind: Literal["number", "text", "choice", "toggle", "file"]
        choices = None
        if spec.kind == "switch":
            kind, value = "toggle", bool(shown)
        elif spec.kind == "number":
            kind, value = "number", number_held(shown)
        elif options:
            kind, value = "choice", None if shown is None else str(shown)
            choices = [Choice(value=option, label=option) for option in options]
        else:
            kind, value = "text", None if shown is None else str(shown)
        extra: dict[str, Any] = {}
        if path in (SOURCE, TRAJECTORY):
            kind = "file"
            extra = {
                "accepts": list(
                    _source_suffixes(self.model) if path == SOURCE else TRAJECTORY_SUFFIXES
                ),
                "folder": str(self.model.project.root / INPUTS_FOLDER),
            }
        field = FormField(
            id=path,
            label=label or spec.label,
            kind=kind,
            value=value,
            unit=spec.unit or None,
            choices=choices,
            default=shown_default(path),
            changed=self.changes.get(path),
            hint=spec.hint if value is None and spec.hint else None,
            held=self.held(path=path),
            resets=own is not None and path != SOURCE,
            help=(
                EMPTY_SOURCE_HELP
                if self.empty and path == SOURCE
                else HELPS.get(path) or spec.help or None
            ),
            terms=TERMS.get(path),
            **extra,
            **self.refused_at(path),
        )
        if self.fork is not None:
            field = self.fork.field(field)
        return field.model_copy(update=misread_field(self.model, path, self.context.look))

    def refused_at(self, path: str) -> dict[str, Any]:
        """Return the field's refusal and its tone where the file's problem or a build names it."""
        named = [
            *(() if self.problem is None else self.problem.case_paths),
            *(() if self.refusal is None else self.refusal[1].case_paths),
            *(() if self.said is None or self.said.field is None else (self.said.field,)),
        ]
        if path not in named:
            return {}
        unset = _value_of(self.body, path) is None and default(path) is None
        return {"refusal": "Type a value." if unset else "Change this value.", "tone": "blocks"}

    def own(  # noqa: PLR0913 - a field of the side's own, each part a keyword
        self,
        id: str,
        label: str,
        kind: Literal["number", "text", "choice", "toggle"],
        value: object,
        *,
        choices: list[Choice] | None = None,
        unit: str | None = None,
        help: str | None = None,
        hint: str | None = None,
        held: str | None = None,
        step: float | None = None,
        search: bool = False,
        keeps_unit: bool = False,
    ) -> FormField:
        return FormField(
            id=id,
            label=label,
            kind=kind,
            value=value if isinstance(value, float | int | str | bool) else None,
            choices=choices,
            unit=unit,
            keeps_unit=keeps_unit,
            help=help,
            hint=hint,
            held=held,
            step=step,
            search=search,
            terms=TERMS.get(id),
        )

    def colour(self) -> FormField:
        return self.own(
            "look.colour",
            "Colour by",
            "choice",
            self.look["colour"],
            choices=[Choice(value=k, label=v) for k, v in COLOURINGS.items()],
            held=None if self.usable else self.unusable,
        )

    def find(self) -> FormField:
        return self.own(
            "look.find",
            "Find a residue",
            "text",
            self.look["find"] or None,
            help="As GLU 57, 57 or A:57.",
            held=None
            if self.structure or self.pqr
            else NO_STRUCTURE
            if self.empty
            else self.unusable,
        )

    def built(self) -> FormSection:
        rows = [
            TableRow(id=name, label=name, lines=[value])
            for name, value, _ in (
                self.model.readout(self.tool.id, self.text) if self.usable else []
            )
        ]
        # Each row's value stands under its figure, so one head names the column.
        empty = PQR_BUILT if self.pqr else "Not built yet."
        waits = to_structure(self.model.name) if self.empty else None
        if self.structure and self.tool.id == "view":
            # The view's own form builds nothing; the protonation's build walks through both.
            waits = to_build(self.model, f"{NAME}:protonation")
        table = FormTable(
            id="built",
            title="Built",
            columns=["Value"],
            rows=rows,
            empty=empty,
            next=None if rows else waits,
        )
        return FormSection(title="Built", tables=[table])

    # -- each tool's sections ----------------------------------------------------------------

    def _prepare(self) -> list[FormSection]:
        model = self.model
        held = self.held()
        found = model.chains() if self.structure else ()
        chosen = model.source_chains()
        named = (
            set(found)
            if chosen == "all"
            else {c.strip() for c in chosen.replace("+", ",").split(",")}
        )
        source = model.source() if self.structure else None
        renamed = {
            chain: here
            for chain in found
            if source is not None and (here := model.chains_in(source, chain)) != chain
        }
        # A row toggles one chain, which would break a group apart.
        toggles = held or (GROUPED_HELD if "+" in chosen else None)
        chains = FormTable(
            id="chains",
            title="Chains",
            columns=["Chain"],
            rows=[
                TableRow(
                    id=chain,
                    label=chain,
                    lines=[f"Chain {renamed[chain]} of the prepared file"]
                    if chain in renamed
                    else [],
                    pressed=chain in named,
                    actions=[Action(id=f"chain:{chain}", label=f"Use chain {chain}", held=toggles)],
                )
                for chain in found
            ],
            empty=None
            if found
            else "A PQR file is read whole."
            if self.pqr
            else "The file is read once a structure is named.",
            next=to_structure(model.name) if self.empty else None,
            folds=True,
            folded=True,
        )
        fields = [self.field(path) for path in self.tool.fields]
        held_draft = draft(model) if self.structure else None
        # No angle or height takes a step: the field would snap an estimated or typed value to it.
        orientation = [
            self.own(
                "prepare.tilt",
                "Tilt",
                "number",
                None if held_draft is None else held_draft.tilt,
                unit="°",
                hint="Blank: the axis is estimated when the structure is saved.",
                held=held,
            ),
            self.own(
                "prepare.azimuth",
                "Azimuth",
                "number",
                None if held_draft is None else held_draft.azimuth,
                unit="°",
                held=held,
            ),
        ]
        cis = FormNote(
            id="cis",
            tone="info",
            lines=[
                model.orientation_note() if self.structure else NO_STRUCTURE,
                *(
                    []
                    if held_draft is None
                    else [
                        f"{held_draft.cis()[:1].upper()}{held_draft.cis()[1:]}.",
                        "Flip makes the other end cis: cis and trans change places.",
                    ]
                ),
            ],
            terms=TERMS["cis"],
        )
        membrane = [
            self.own(
                "prepare.registration",
                "Registration residues",
                "text",
                None if held_draft is None else held_draft.registration or None,
                help="First and last, as 164:186.",
                held=held,
            ),
            self.own(
                "prepare.centre",
                "Centre, z",
                "number",
                None if held_draft is None else centre_shown(model, held_draft),
                unit="nm",
                hint=None if held_draft is None else _height_hint(model, held_draft.keep_height),
                held=held,
            ),
        ]
        leaflets = FormNote(
            id="leaflets",
            tone="info",
            lines=[
                "The registration residues' centre, or all C-alphas', sits at this height.",
                *([model.leaflets(self.text)] if self.usable else []),
            ],
            terms=TERMS["prepare.registration"],
        )
        moves = [
            Action(
                id="estimate",
                label="Estimate",
                held=held or (None if self.structure else NO_STRUCTURE),
            ),
            Action(
                id="flip", label="Flip", held=held or (None if self.structure else NO_STRUCTURE)
            ),
        ]
        return [
            FormSection(fields=fields, tables=[chains]),
            *self.fetch(),
            FormSection(title="Orientation", notes=[cis], fields=orientation, actions=moves),
            FormSection(title="Membrane", notes=[leaflets], fields=membrane),
        ]

    def fetch(self) -> list[FormSection]:
        """Return *PDB ID* and *Fetch* where the setting allows a fetch, else nothing."""
        if self.side.opened.settings.value(FETCH_SETTING) is not True:
            return []
        held = self.held(path=SOURCE)
        typed = str(self.look["fetch"])
        opm = self.look["fetch_source"] == "opm"
        fields = [
            self.own(
                FETCH_ID,
                "PDB ID",
                "text",
                typed or None,
                help="Four characters, such as 2WCD. The download becomes the structure file.",
                held=held,
            ),
            self.own(
                FETCH_SOURCE,
                "Source",
                "choice",
                self.look["fetch_source"],
                choices=[Choice(value=k, label=v) for k, v in FETCH_SOURCES.items()],
                help="OPM holds membrane proteins only. Its files put the membrane's centre at "
                "z = 0.",
                hint=OPM_CITE if opm else None,
                held=held,
            ),
            self.own(
                FETCH_ASSEMBLY,
                "Biological assembly",
                "number",
                None if opm else self.look["fetch_assembly"],
                help="The number of an assembly of the entry, which holds the whole pore where "
                "the deposited entry holds a part of its ring.",
                hint=None if opm else "Blank: the entry as deposited.",
                held=held or (ONE_FILE if opm else None),
                step=1,
            ),
        ]
        action = Action(
            id="fetch",
            label="Fetch",
            held=held or (None if typed else FETCH_UNTYPED),
        )
        return [FormSection(title="PDB ID", fields=fields, actions=[action])]

    def _ensemble(self) -> list[FormSection]:
        count = frame_count(self.model) if self.structure else 1
        at = min(int(self.look["frame"]), count - 1)
        # One frame has no span for a slider to move along: its box is held instead.
        frame = FormField(
            id="look.frame",
            label="Frame shown",
            kind="slider" if count > 1 else "number",
            value=at + 1,
            min=1 if count > 1 else None,
            max=count if count > 1 else None,
            step=1,
            hint=self.frame_hint(at, count),
            held=None if count > 1 else ONE_FRAME,
            terms=TERMS.get("look.frame"),
        )
        overlay = self.own(
            "look.overlay",
            f"Overlay first {OVERLAY_MOST} frames",
            "toggle",
            bool(self.look["overlay"]),
            held=None if count > 1 else ONE_FRAME,
        )
        return [
            FormSection(fields=[self.field(path) for path in self.tool.fields]),
            FormSection(title="Frames", fields=[frame, overlay]),
        ]

    def frame_hint(self, at: int, count: int) -> str | None:
        """Say which frame of the file the frame shown is, and its time, where the slider does not.

        None where the ensemble kept each of the file's frames and the file records no time: the
        slider's value is then the file's frame.
        """
        recorded = _recorded_frames(self.model) if self.structure else None
        if recorded is None or at >= len(recorded.indices):
            return f"1 to {count}."
        case = self.model.case()
        structure = None if case is None else case.structure
        # A file with no trajectory records no times: MDAnalysis gives its models 1 ps apart.
        timed = structure is not None and structure.ensemble.trajectory is not None
        if not timed and recorded.indices == tuple(range(recorded.available)):
            return None
        said = f"The file's frame {recorded.indices[at] + 1} of {recorded.available}"
        if timed:
            said += f", at {self.text(recorded.times_ns[at], 'ns')}"
        return f"{said}."

    def _protonation(self) -> list[FormSection]:
        # Before the protonation is built, no table can say that it found none.
        found = self.pqr or "protonation" in self.model.artefacts()
        none = "None." if found else "Not built yet."
        waits = to_structure(self.model.name) if self.empty else None
        unapplied = self.model.unapplied(self.text) if self.usable else []
        picked = set(self.look["picked"])
        states = FormTable(
            id="unapplied",
            title="Unapplied states",
            columns=["State"],
            rows=[
                TableRow(
                    id=key,
                    label=line,
                    pressed=key in picked,
                    actions=[Action(id=f"pick:{key}", label="Pick residue")],
                )
                for line, key in unapplied
            ],
            empty=none,
            next=waits,
            folds=True,
        )
        warned = self.model.protonation_warnings() if self.usable else []
        warnings = FormTable(
            id="warnings",
            title="Warnings",
            columns=["Warning"],
            rows=[
                TableRow(id=str(k), label=line.removeprefix("● ")) for k, line in enumerate(warned)
            ],
            empty=none,
            next=waits,
            folds=True,
        )
        differed = self.model.chain_differences(self.text) if self.usable else []
        differences = FormTable(
            id="differences",
            title="Differences",
            columns=["Residue"],
            rows=[TableRow(id=str(k), label=line) for k, line in enumerate(differed)],
            empty=none,
            next=waits,
            folds=True,
        )
        return [
            FormSection(fields=[self.field(path) for path in self.tool.fields]),
            FormSection(
                title="Molecule",
                fields=[self.colour(), self.find()],
                notes=self.picked_residue(),
                tables=[states, warnings, differences],
            ),
        ]

    def picked_residue(self) -> list[FormNote]:
        """Name the residue picked, with a link to Charge edit that takes it as the edit's."""
        picked = [str(each) for each in self.look["picked"]]
        if not picked or not self.structure:
            return []
        named = dict(residues(self.model))
        return [
            FormNote(
                id="picked",
                tone="info",
                title="Picked residue",
                lines=[named.get(picked[0], picked[0])],
                actions=[
                    Action(
                        id="show-edit",
                        label="Edit in Charge edit",
                        command="app:show-tool",
                        args={"item": f"{NAME}/{self.model.name}", "tool": f"{NAME}:edit"},
                    )
                ],
            )
        ]

    # The button of an empty list of edits: to the residue of the first, once the ensemble that
    # lists the residues is built.
    def _first_edit(self) -> Action | None:
        if self.empty:
            return to_structure(self.model.name)
        if self.pqr:
            return None
        if not self.model.residue_choices():
            return to_build(self.model, f"{NAME}:prepare")
        item = f"{NAME}/{self.model.name}"
        return to_box(item, "edit.residue", f"{NAME}:edit", "Choose a residue")

    def _edit(self) -> list[FormSection]:
        model = self.model
        held = self.held()
        edit = self.side.edit(model)
        named = model.residue_choices() if self.structure else {}
        kind = str(edit["kind"])
        fields = [
            self.own(
                "edit.residue",
                "Residue",
                "choice",
                edit["residue"],
                choices=[Choice(value=label, label=label) for label in named],
                help="Type to find one, or pick one in the molecule or the titratable groups.",
                search=True,
                held=held
                or (None if named else "Build the ensemble first: its residues are listed."),
            ),
            self.own(
                "edit.kind",
                "Edit",
                "choice",
                kind,
                choices=[Choice(value=k, label=v) for k, v in EDIT_KINDS.items()],
                held=held,
            ),
        ]
        if kind == "state":
            fields.append(
                self.own(
                    "edit.state",
                    "State",
                    "choice",
                    edit["state"],
                    choices=[Choice(value=s, label=s) for s in EDIT_STATES],
                    held=held,
                )
            )
        else:
            fields.append(
                self.own(
                    "edit.number",
                    EDIT_KINDS[kind],
                    "number",
                    edit["number"],
                    unit="e" if kind == "charge_change_e" else "\u00d7",
                    keeps_unit=kind == "charge_change_e",
                    step=1 if kind == "charge_change_e" else None,
                    held=held,
                )
            )
        listed_edits = model.edits() if self.usable else []
        staged = model.staged()
        in_hand = _in_hand(edit)
        changes = (
            net_changes(model, [*listed_edits, in_hand]) if self.structure and not held else None
        )
        said = [] if changes is None else [self.net_change(each) for each in changes]
        rows = [
            TableRow(
                id=str(index),
                label=edit_text(entry),
                lines=[line for line in said[index : index + 1] if line],
                actions=[
                    Action(
                        id=f"remove-edit:{index}",
                        label=f"Remove the edit of {entry.get('residue', '?')}",
                        icon="remove",
                        held=held,
                    )
                ],
            )
            for index, entry in enumerate(listed_edits)
        ]
        edits = FormTable(
            id="edits",
            title="Edits",
            columns=["Edit"],
            rows=rows,
            empty="None.",
            next=None if rows else self._first_edit(),
        )
        notes = (
            [
                FormNote(
                    id="staged", tone="warning", lines=["Not saved yet: save them as a variant."]
                )
            ]
            if staged
            else []
        )
        if changes is None:
            change = [UNBUILT_CHANGE] if self.structure and not held else []
        else:
            change = [line for line in said[-1:] if line]
        sections = [
            FormSection(
                title="New edit",
                notes=[
                    FormNote(
                        id="every",
                        tone="info",
                        lines=["An edit acts on the residue in every chain and frame."],
                    ),
                    *([FormNote(id="net-change", tone="info", lines=change)] if change else []),
                ],
                fields=fields,
                actions=[Action(id="add-edit", label="Add edit", held=held)],
            ),
            FormSection(notes=notes, tables=[edits]),
        ]
        if self.structure and not model.in_place():
            variant = [
                self.own("variant.name", "Name", "text", edit["name"]),
                self.own(
                    "variant.kind",
                    "Kind",
                    "choice",
                    "copy" if edit["copy"] else "linked",
                    choices=[
                        Choice(value="linked", label="Linked: follows its parent's values"),
                        Choice(value="copy", label="Full copy: holds every value itself"),
                    ],
                ),
            ]
            save = Action(
                id="save-variant",
                label="Save as variant",
                held=None if staged else "Add an edit first: a variant holds its edits.",
            )
            sections.append(FormSection(title="Variant", fields=variant, actions=[save]))
        sections.append(FormSection(title="Molecule", fields=[self.colour()]))
        return sections

    def net_change(self, found: NetChange | None) -> str | None:
        """Say an edit's copies and how it moves the net charge."""
        if found is None:
            return None
        if found.refusal is not None:
            return found.refusal
        change = _over_frames(found.change_e, self.text, signed=True)
        before = _over_frames(found.before_e, self.text)
        after = _over_frames(found.after_e, self.text)
        return f"{found.copies} copies: {change}, the net charge from {before} to {after}."

    def _view(self) -> list[FormSection]:
        held = None if self.structure or self.pqr else NO_STRUCTURE if self.empty else self.unusable
        settings = self.side.opened.settings
        fields = [
            self.colour(),
            self.setting("look.background", "viewer_background", self.look["background"], settings),
            self.setting("look.charges", "charge_colours", self.look["charges"], settings),
            self.find(),
        ]
        return [
            FormSection(fields=fields),
            section(self.model.project.models.layers(self.model.name), held),
        ]

    def setting(self, id: str, setting: str, value: object, settings: Any) -> FormField:  # noqa: ANN401 - the window's settings
        declared = SETTINGS[setting]
        offered = declared.choices or {}
        current = str(settings.value(setting))
        return self.own(
            id,
            declared.title.replace("3D view background", "Background"),
            "choice",
            value or SETTING,
            choices=[
                Choice(
                    value=SETTING, label=f"As in the settings ({offered.get(current, current)})"
                ),
                *(Choice(value=k, label=v) for k, v in offered.items()),
            ],
        )

    def _exposed(self) -> list[FormSection]:
        return [
            self.side.exposing.section(
                self.model, self.context.look, loads=self.loads, terms=TERMS[EXPOSE]
            )
        ]


def label_of_field(field: str) -> str:
    """Return the words a field of Molecular's forms is named by."""
    words = field.rpartition(".")[2].replace("_", " ")
    return f"{words[:1].upper()}{words[1:]}"


def _found(model: MolecularModel, text: str) -> str:
    # A residue typed as A:57, GLU 57 or 57: the first chain's that matches.
    drawn = residues(model)
    wanted = text.upper().replace(",", " ").split()
    for key, _ in drawn:
        if key.upper() == text.upper():
            return key
    if wanted:
        number = wanted[-1]
        name = wanted[0] if len(wanted) > 1 else None
        for key, label in drawn:
            resname, _, rest = label.partition(" ")
            if rest.split(",")[0].upper() == number and (name is None or resname.upper() == name):
                return key
    raise InvalidValueError(f"The structure has no residue {text}. Give one as GLU 57, 57 or A:57.")


def _bar(positive: str, text: Any) -> dict[str, Any]:  # noqa: ANN401 - the look's text
    colours = lookup_table("diverging")
    if positive == "blue":
        colours = colours[::-1]
    last = len(colours) - 1
    stops = [colours[round(k * last / (BAR_STOPS - 1))] for k in range(BAR_STOPS)]
    return {
        "title": "Residue charge",
        "low": f"\N{LESS-THAN OR EQUAL TO} {text(-1.0, 'e')}",
        "high": f"\N{GREATER-THAN OR EQUAL TO} +{text(1.0, 'e')}",
        "stops": [f"#{int(c[0]):02x}{int(c[1]):02x}{int(c[2]):02x}" for c in stops],
    }


def _transform(placed: Placement) -> dict[str, object]:
    # MolViewSpec's rotation is the matrix in column-major order; the shift is in Å.
    return {
        "rotation": [float(each) for each in placed.rotation.T.reshape(-1)],
        "translation": [float(each) for each in placed.shift_a],
    }


def _moved(model: MolecularModel, verb: str) -> None:
    # Prepare's draft turned: flipped end for end, or onto the estimated axis.
    if verb == "flip":
        draft(model).flip()
        return
    tilt, azimuth, _ = estimate(model, draft(model))
    draft(model).update(tilt=tilt, azimuth=azimuth, typed=True)


def _variation_bar(text: Any, most_nm: float) -> dict[str, Any]:  # noqa: ANN401 - the look's text
    colours = lookup_table("viridis")
    last = len(colours) - 1
    stops = [colours[round(k * last / (BAR_STOPS - 1))] for k in range(BAR_STOPS)]
    return {
        "title": "Variation over the frames",
        "low": text(0.0, "nm"),
        "high": text(most_nm, "nm"),
        "stops": [f"#{int(c[0]):02x}{int(c[1]):02x}{int(c[2]):02x}" for c in stops],
    }


@dataclass(frozen=True)
class _Frames:
    # The frames the structure's stage recorded: each one's RMSD, index in the file and time.
    rmsd_nm: tuple[float, ...]
    indices: tuple[int, ...]
    times_ns: tuple[float, ...]
    available: int


def _recorded_frames(model: MolecularModel) -> _Frames | None:
    stored = model.artefacts().get("structure")
    if stored is None:
        return None
    summary = stored.summary
    rmsd = (summary.get("superposition") or {}).get("rmsd_nm")
    frames = summary.get("frames") or {}
    indices = frames.get("indices")
    times = frames.get("times_ns")
    if not (isinstance(rmsd, list) and isinstance(indices, list) and isinstance(times, list)):
        return None
    if not rmsd or len(rmsd) != len(indices) or len(times) != len(indices):
        return None
    return _Frames(
        rmsd_nm=tuple(float(each) for each in rmsd),
        indices=tuple(int(each) for each in indices),
        times_ns=tuple(float(each) for each in times),
        available=int(frames.get("available", len(indices))),
    )


def _rmsd_range(rmsd_nm: tuple[float, ...] | list[float]) -> tuple[float, float]:
    # From just below zero, so the first frame's marker shows whole, in round steps: a fitted
    # range's six figures, as -0.00137225, outgrew its box.
    top = max(rmsd_nm, default=0.0)
    if top <= 0.0:
        return (-0.05, 1.0)
    least = top / 20.0
    power = 10.0 ** math.floor(math.log10(least))
    pad = next(step * power for step in (1.0, 2.0, 5.0, 10.0) if step * power >= least)
    return (-pad, (math.ceil(top / pad) + 1) * pad)


def _no_rmsd(model: MolecularModel) -> str:
    if model.pqr() is not None and not model.has_structure():
        return PQR_RMSD
    return UNBUILT_RMSD if model.has_structure() else EMPTY_ELSEWHERE


def _in_hand(edit: dict[str, Any]) -> dict[str, object] | None:
    # Charge edit's edit in hand as an entry of the model's edits; None until it is whole.
    residue, kind = edit["residue"], str(edit["kind"])
    value = edit["state"] if kind == "state" else edit["number"]
    if not residue or value is None or value == "":
        return None
    if kind == "charge_change_e":
        number = float(str(value))
        if not number.is_integer():
            return None
        value = int(number)
    return {"residue": str(residue), kind: value}


def _over_frames(values: tuple[float, ...], text: Any, *, signed: bool = False) -> str:  # noqa: ANN401 - the look's text
    # One value where every frame shares it, else the frames' lowest and highest.
    def said(value: float) -> str:
        shown = str(text(value, "e"))
        return f"+{shown}" if signed and value > 0 else shown

    if not values:
        return "unknown"
    low, high = min(values), max(values)
    return said(low) if low == high else f"{said(low)} to {said(high)} over the frames"


def _empty() -> dict[str, Any]:
    return {"metadata": {"version": "1.4"}, "root": {"kind": "root", "children": []}}


def _chains_as(model: MolecularModel, file: Path) -> dict[str, str]:
    # The model's chains as the file it comes to name calls them, where it names any.
    chains = model.chains_in(file)
    return {} if chains == "all" else {CHAINS: chains}


def _height_hint(model: MolecularModel, kept: bool) -> str | None:
    # What the box *Centre, z* holds, or an empty one would, where the file's height counts.
    opm = placed_in_membrane(model.raw_source())
    if kept:
        return (
            "Kept from the OPM file: its membrane's centre is z = 0."
            if opm
            else "Kept from the source file."
        )
    return "Blank: the membrane's place in the OPM file is kept." if opm else None


def _name_file(model: MolecularModel, file: Path, path: str) -> None:
    # The model comes to name the file, and each linked variant that reads the file through it
    # with chains of its own names them as the file does.
    project = model.project
    renamed: dict[str, str] = {}
    for name in project.items("molecular"):
        variant = MolecularModel(project, name, model.queue)
        # A variant that is refused as it stands does not hold up its parent's file.
        if variant.parent() != model.name or variant.case() is None:
            continue
        own = written_body(project.path("molecular", name))
        chains = _value_of(own, CHAINS)
        if _value_of(own, SOURCE) is None and isinstance(chains, str):
            here = model.chains_in(file, model.source_chains(chains))
            if here != chains:
                renamed[name] = here
    project.models.set_values("molecular", model.name, {SOURCE: path, **_chains_as(model, file)})
    for name, chains in renamed.items():
        project.models.set_value("molecular", name, CHAINS, chains)


def _empty_model(model: MolecularModel) -> bool:
    # A model whose file loads and names neither a structure nor a PQR file.
    return model.case() is not None and not model.has_structure() and model.pqr() is None


def _source_suffixes(model: MolecularModel) -> tuple[str, ...]:
    # What the structure file's field takes: a PQR file too, while the model reads no file.
    return (*STRUCTURE_SUFFIXES, PQR_SUFFIX) if _empty_model(model) else STRUCTURE_SUFFIXES


def _is_pqr(name: str) -> bool:
    return name.lower().endswith(PQR_SUFFIX)


def _named(model: MolecularModel, field: str, name: str) -> None:
    # A file whose name is no structure, or no trajectory, is refused before it is copied.
    structure = field == SOURCE
    if structure and _is_pqr(name):
        if model.has_structure():
            raise InvalidValueError(HAS_STRUCTURE)
        # One that reads a PQR file already refuses every file, in words of its own.
        return
    suffixes = _source_suffixes(model) if structure else TRAJECTORY_SUFFIXES
    if not name.lower().endswith(suffixes):
        what = "structure file" if structure else "trajectory"
        raise InvalidValueError(f"A {what} is {listed(suffixes, 'or')}, not {name or 'unnamed'}.")


def _file_url(model: str, what: str, **query: str) -> str:
    return f"api/read/{NAME}/file?{urlencode({'model': model, 'what': what, **query})}"


def _choices(values: Any) -> str:  # noqa: ANN401 - any iterable of words
    return listed([str(value) for value in values], "or")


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


def _number(value: object) -> float | None:
    return float(value) if isinstance(value, int | float) and not isinstance(value, bool) else None


def _value_of(body: object, path: str) -> object:
    cursor = body
    for part in path.split("."):
        if not isinstance(cursor, dict) or part not in cursor:
            return None
        cursor = cursor[part]
    return cursor


def _suite_tools() -> tuple[Tool, ...]:
    return next(each for each in SUITES if each.id == NAME).tools


def _tool(tool: str) -> Tool:
    noun = tool.removeprefix(f"{NAME}:")
    found = next((each for each in _suite_tools() if each.id == noun), None)
    if found is None:
        raise UnknownNameError(f"Molecular has no tool {tool}.")
    return found
