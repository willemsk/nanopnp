"""The reads: Molecular's tools, their states and forms, its molecule and its tables."""

from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal

from nanopnp.charge.titration import averaged_net_charge, titrated_groups
from nanopnp.core.errors import InvalidValueError, NanopnpError
from nanopnp.gui.web.chart import Axis, Chart, Panel, Rule, Series
from nanopnp.gui.web.fields import plain
from nanopnp.gui.web.layers import components, named
from nanopnp.gui.web.layers import drawn as drawn_layers
from nanopnp.gui.web.molecular import OVERLAY_MOST, MolecularModel, draft, draft_placement
from nanopnp.gui.web.molview import (
    COLOURINGS,
    annotation,
    backbone,
    charged_keys,
    drawn_stamp,
    extent_a,
    frame_count,
    group_keys,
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
from nanopnp.gui.workbench import scenes
from nanopnp.gui.workbench.forms import ServedForm
from nanopnp.gui.workbench.interface import Text
from nanopnp.gui.workbench.suites.molecular.form import _Form
from nanopnp.gui.workbench.suites.molecular.read import TOPIC, _MolecularRead
from nanopnp.gui.workbench.suites.molecular.words import (
    NAME,
    SOURCE,
    UNBUILT_RMSD,
    _bar,
    _choices,
    _empty,
    _file_url,
    _no_rmsd,
    _number,
    _recorded_frames,
    _rmsd_range,
    _source_suffixes,
    _suite_tools,
    _tool,
    _transform,
    _variation_bar,
)
from nanopnp.gui.workbench.suites.served import (
    item_states,
    states_of,
    to_build,
    to_tool,
    tool_entries,
)

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.gui.charge import ProtonationView
    from nanopnp.gui.workbench.interface import Context, Look
    from nanopnp.io.project import Layer
    from nanopnp.structure.orient import Placement

LAYERS_TOPIC = "molecular:layers"
"""The topic a write of a molecular model's layers names; Molecular's and Meso's molecules read
again on it."""

SCENE_TOPICS = (TOPIC, LAYERS_TOPIC, "frame:queue", "frame:store", "frame:settings")
"""The topics on which Molecular's views read their scenes again."""
EMPTY_MOLECULE = "No structure yet. Drop a file here, or choose it in Prepare structure."
UNBUILT_GROUPS = "Build the protonation to see the titratable groups."
PQR_GROUPS = "No titratable groups."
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
STEADY_PQR = "The net charge does not depend on the pH, because the PQR file sets every charge."
STEADY_UNTITRATED = "The net charge does not depend on the pH, because no group was titrated."
PH_RANGE = (0.0, 14.0)
PH_STEPS = 140
"""*Net charge against pH* from pH 0 to 14 in steps of 0.1."""


class _MolecularScenes:
    def __init__(self, read: _MolecularRead) -> None:
        self._read = read

    def tools(self, context: Context) -> object:
        """Return Molecular's tools in their order, each with its title, case paths and topics."""
        return tool_entries(NAME, _suite_tools(), SCENE_TOPICS)

    def pane(self, context: Context, item: str, tool: str) -> object:
        """Return the form of ``tool`` for the molecular model ``item``."""
        found = _tool(tool)
        model = self._read.model(context, item)
        with model.keyed_once():
            sections = _Form(self._read, context, model, found).sections()
        return ServedForm(sections=sections).shown_in(context.look).model_dump(mode="json")

    def states(self, context: Context, item: str = "") -> object:
        """Return each tool's state for ``item``, or with no item each model's, by item."""
        return item_states(context, NAME, item, lambda each: self._states(context, each))

    def _states(self, context: Context, item: str) -> object:
        model = self._read.model(context, item)
        tools = _suite_tools()
        # The PQR file sets the values of each tool whose stage it takes the place of.
        held = {tool.id for tool in tools if model.unbuilt(tool.id) is not None}
        return states_of(model, NAME, tools, context.look, held)

    def scene(self, context: Context, model: str, part: str = "structure", **_view: str) -> object:
        """Return the molecule's scene: ``orientation`` for Prepare, else ``structure``.

        A pick or a look that keeps the structure names the same files, so the view reads none
        again.
        """
        if part not in ("structure", "orientation"):
            raise InvalidValueError(f"A molecule's view is structure or orientation, not {part}.")
        shown = self._read.model(context, model)
        look = self._read.look(shown)
        positive = self._read.positive(context, look)
        where = {"root": str(shown.project.root), "model": shown.name}
        with shown.keyed_once():
            background = self._read.background(context, look)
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
            layers = drawn_layers(shown.project.models.layers(shown.name))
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
            files.update(
                {address: address for address, _ in colours.values() if address is not None}
            )
            return scenes.molecule(
                document,
                files,
                background=background,
                topics=SCENE_TOPICS,
                picked=self._read.picked(shown, look),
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
            return self._read.picked(model, look)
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
        shown = self._read.model(context, model)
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
                positive = self._read.positive(context, self._read.look(shown))
                rows = annotation(shown, by, positive=positive)
                return Text(json.dumps(rows), "application/json")
        raise InvalidValueError(f"A molecule's file is its structure or its colours, not {what}.")

    def groups(self, context: Context, model: str, **_view: str) -> object:
        """Return the table of the titratable groups of the frame shown.

        A row a group, with its pKa in the frame and its lowest and highest over the frames; a
        row a residue where the protonation titrated none.
        """
        shown = self._read.model(context, model)
        look = self._read.look(shown)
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
        shown = self._read.model(context, model)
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
            rules.append(Rule("ph", at, f"The case's pH, {context.look.text(at, '', exact=True)}"))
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
                    computed=True,
                )
            )
        chart = Chart(
            (Panel(Axis(labels[0], range=PH_RANGE, exact=True), Axis(labels[1])),),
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
        shown = self._read.model(context, model)
        look = self._read.look(shown)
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
                    Axis("frame", ticks=ticks, exact=True),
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
        return self._read.exposing.table(context, self._read.model(context, model), SCENE_TOPICS)
