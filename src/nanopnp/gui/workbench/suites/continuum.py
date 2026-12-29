"""Continuum's Python side: the reads that build its tools' forms and views, and its writes."""

from __future__ import annotations

import importlib.util
import threading
import time
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal

from nanopnp.core.errors import InvalidValueError, UnknownNameError, listed
from nanopnp.gui.web.builds import BUILDS, MODEL_BLOCKED, REFUSED, STAGE_TITLES
from nanopnp.gui.web.checks import said
from nanopnp.gui.web.continuum import (
    DOMAIN_FIELDS,
    GLOBAL,
    IDEALISED_FIXED,
    PART_ROWS,
    PORE_RADIUS,
    WALL,
    ContinuumModel,
)
from nanopnp.gui.web.fields import FIELDS, label_of, plain
from nanopnp.gui.web.plane import (
    CENTRE,
    COLOURINGS,
    DOMAINS,
    PARTS,
    QUALITY_TITLES,
    RESERVOIR,
    THICKNESS,
    band_key,
    handle_value,
    mesh_element_at,
    mesh_material,
    mesh_quality,
    mesh_worst,
    parse_band,
    plane,
    quality_chart,
    quality_picks,
    region_handles,
    region_preview,
    region_reach_nm,
)
from nanopnp.gui.web.screens import SUITES
from nanopnp.gui.web.study import number_held, text_of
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
from nanopnp.gui.workbench.held import forget_folder, rekey
from nanopnp.gui.workbench.suites.served import (
    EXPOSE,
    ITEM_TOPICS,
    Exposing,
    default,
    every_state,
    file_changed,
    fork_of,
    misread_field,
    point_nm,
    problem_words,
    project_of,
    recorded,
    refused,
    shown_default,
    states_of,
    to_build,
    typed,
    unloaded,
    write_value,
)
from nanopnp.mesh.meshers import GMSH_EXTRA
from nanopnp.mesh.quality import QUALITY_FLOOR, quality_histogram
from nanopnp.mesh.sizing import SIZES
from nanopnp.pipeline.checks import options_at

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.core.errors import Refusal
    from nanopnp.core.plugins import Handler
    from nanopnp.gui.web.screens import Tool
    from nanopnp.gui.workbench.interface import Context, Look
    from nanopnp.gui.workbench.opened import Opened

__all__ = ["MARKS_TOPIC", "NAME", "REBUILD_PAUSE_S", "SCENE_TOPICS", "TOPIC", "ContinuumSide"]

NAME = "continuum"
"""The plugin Continuum's front end reads and writes through."""

TOPIC = ITEM_TOPICS["continuum"]
"""The topic a write of a continuum model names; Continuum's forms and views read again on it."""

MARKS_TOPIC = f"{NAME}:marks"
"""The topic of Mesh's probe, which its marks alone are read again on."""

SCENE_TOPICS = (TOPIC, "frame:queue", "frame:store")
"""The topics on which Continuum's views read their scenes again."""

REBUILD_PAUSE_S = 0.5
"""How long after a grip's last move Region's build starts, in seconds."""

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
REGION_LATER = "Drawing the domains by hand comes in a later phase."
MESH_LATER = "Refinement regions and boundary layers come in a later phase."
WALL_HINT = f"Blank: a fifth of the Debye length, at most 0.05 nm, {TIMES} the size scale."
IDEALISED_HELD = "An idealised pore sits at z = 0 and is meshed by netgen."
MESHER = "numerics.mesh.backend"
GMSH_HELD = "Not installed. Install the gmsh extra."
"""Why the mesher ``gmsh`` cannot be chosen where its extra's module is not found."""
SETS = {THICKNESS: "thickness", CENTRE: "centre", RESERVOIR: "radius", PORE_RADIUS: "radius"}
"""What each grip's value is, as its text names it."""
UNREAD_HELD = "The model supplies its outline, so this value is not read."
TERMS = {
    BUILT_OVER: ["molecular-model"],
    EXPOSE: ["exposed-value"],
    COLOUR: ["sicn", "gamma", "gate"],
}
"""The glossary's terms each field names."""

Key = tuple[str, str]


class ContinuumSide:
    """Continuum's reads and writes, each over the project ``opened`` holds when it is called.

    A read takes the item, ``continuum/<name>``, or the model's name, and a write the folder of
    the project its page laid out, ``root``: one that names another project acts on nothing.
    What is shown, Region's domain, Mesh's part, colouring, band, element, edges and probe, is
    held here by project and model: every tab shares it, and a restart forgets it.
    """

    def __init__(self, opened: Opened) -> None:
        self.opened = opened
        self.lock = threading.Lock()
        self.domain: dict[Key, str] = {}
        self.part: dict[Key, str] = {}
        self.colour: dict[Key, str] = {}
        self.bands: dict[Key, tuple[str, float, float]] = {}
        self.element: dict[Key, int] = {}
        self.edgeless: set[Key] = set()
        self.probes: dict[Key, tuple[float, float]] = {}
        self.exposing = Exposing("continuum")
        opened.follows("continuum", self._moved)
        opened.forgets(self._forget)

    def _moved(self, root: Path, name: str, new: str | None) -> None:
        with self.lock:
            rekey(self._tables(), root, name, new)

    def _forget(self, root: Path) -> None:
        with self.lock:
            forget_folder(self._tables(), root)

    def _tables(self) -> tuple[dict[Any, Any] | set[Any], ...]:
        held = (self.domain, self.part, self.colour, self.bands, self.element, self.edgeless)
        return (*held, self.probes)

    # -- the model a call names ------------------------------------------------------------

    def model(self, context: Context, item: str) -> ContinuumModel:
        """Return the continuum model ``item`` names, over the window's queue."""
        project = context.project
        if project is None:
            raise InvalidValueError("No project is open. Open or create one first.")
        name = item.removeprefix(f"{NAME}/")
        if name not in project.items("continuum"):
            raise UnknownNameError(f"The project has no continuum model {name}.")
        return ContinuumModel(project, name, self.opened.bench.queue)

    def _key(self, model: ContinuumModel) -> Key:
        return str(model.project.root), model.name

    def look(self, model: ContinuumModel) -> dict[str, Any]:
        """Return what is shown of the model: domain, part, colouring, band, element, edges, probe.

        The band is ``(measure, low, high)``; the element the one outlined alone, where no band
        is; the edges whether the mesh's cells' edges are drawn.
        """
        key = self._key(model)
        with self.lock:
            return {
                "domain": self.domain.get(key, ""),
                "part": self.part.get(key, ""),
                "colour": self.colour.get(key, "material"),
                "band": self.bands.get(key),
                "element": self.element.get(key),
                "edges": key not in self.edgeless,
                "probe": self.probes.get(key),
            }

    # -- the reads ---------------------------------------------------------------------------

    def tools(self, context: Context) -> object:
        """Return Continuum's tools in their order, each with its title, case paths and topics."""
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
        """Return the form of ``tool`` for the continuum model ``item``."""
        found = _tool(tool)
        model = self.model(context, item)
        with model.keyed_once():
            sections = _Form(context, model, found, self.look(model), self.exposing).sections()
        return ServedForm(sections=sections).shown_in(context.look).model_dump(mode="json")

    def states(self, context: Context, item: str = "") -> object:
        """Return each tool's state for ``item``, by tool id; none for an item not a continuum's.

        With no item, each continuum model's, by item.
        """
        if not item:
            return every_state(context, NAME, lambda each: self.states(context, each))
        if not item.startswith(f"{NAME}/"):
            return {}
        return states_of(self.model(context, item), NAME, _suite_tools())

    def region(self, context: Context, model: str, **view: str) -> object:
        """Return Region's map: the region's faces once built, else the lines its values draw."""
        shown = self.model(context, model)
        domain = self.look(shown)["domain"]
        with shown.keyed_once():
            drawn = (
                plane(shown, "region", pick=domain, labels=False)
                if "region" in shown.artefacts()
                else region_preview(shown)
            )
            case = shown.case()
            places = []
            if case is not None and case.geometry is not None and drawn.layers:
                # The region opens on the pore; the reservoir's edge stands out of that view.
                radius, reach = region_reach_nm(shown)
                places = [
                    {
                        "id": "whole",
                        "label": "Whole region",
                        "window_nm": [0.0, radius, -reach, reach],
                    },
                    {"id": "pore", "label": "Pore", "window_nm": list(drawn.extent_nm)},
                ]
            return scenes.from_plane(
                drawn,
                look=context.look,
                title=f"Region, {shown.name}",
                colours=scenes.colours_of(view),
                marks=f"{NAME}/marks",
                topics=SCENE_TOPICS,
                places=places,
                leads_to=None
                if "region" in shown.artefacts()
                else to_build(shown, f"{NAME}:region", shown.molecular()),
            )

    def mesh(self, context: Context, model: str, **view: str) -> object:
        """Return Mesh's map: the elements by material or quality, the part picked drawn over."""
        shown = self.model(context, model)
        look = self.look(shown)
        with shown.keyed_once():
            drawn = plane(
                shown,
                "mesh",
                colour=look["colour"],
                band=look["band"],
                element=look["element"],
                edges=look["edges"],
                pick=look["part"],
            )
            worst = mesh_worst(shown) or []
            places = [
                {
                    "id": f"worst-{k}",
                    "label": f"Worst element {k}: {each.index}",
                    "window_nm": list(each.window_nm),
                }
                for k, each in enumerate(worst, start=1)
            ]
            edges = scenes.chooser(
                "edges",
                "Edges",
                "edges",
                [("edges", "Edges")],
                write=f"{NAME}/edges",
                context={"root": str(shown.project.root), "model": shown.name},
                key="key",
                checked=["edges"] if look["edges"] else [],
            )
            return scenes.from_plane(
                drawn,
                look=context.look,
                title=f"Mesh, {shown.name}",
                colours=scenes.colours_of(view),
                marks=f"{NAME}/marks",
                values=f"{NAME}/value",
                topics=SCENE_TOPICS,
                places=places,
                choosers=[edges],
                leads_to=None
                if "mesh" in shown.artefacts()
                else to_build(shown, f"{NAME}:mesh", shown.molecular()),
            )

    def quality(self, context: Context, model: str, **_view: str) -> object:
        """Return the histograms of SICN and gamma, whatever the colouring; a bar picks its band."""
        shown = self.model(context, model)
        with shown.keyed_once():
            return scenes.plot(
                quality_chart(shown),
                look=context.look,
                topics=SCENE_TOPICS,
                picks=quality_picks(shown),
                pick=f"{NAME}/band",
                context={"root": str(shown.project.root), "model": shown.name, "tool": "mesh"},
                leads_to=to_build(shown, f"{NAME}:mesh", shown.molecular()),
            )

    def marks(self, context: Context, model: str, tool: str = "region", **_view: str) -> object:
        """Return the map's marks: Region's grips and its pick, Mesh's probe, pick and clear."""
        shown = self.model(context, model)
        noun = _tool(tool).id
        where = {"root": str(shown.project.root), "model": shown.name, "tool": noun}
        if noun == "region":
            with shown.keyed_once():
                handles = [
                    _handle_mark(shown, handle, context.look) for handle in region_handles(shown)
                ]
            return scenes.marks(
                handles=handles,
                writes={"handle": f"{NAME}/handle", "pick": f"{NAME}/pick"},
                topics=[TOPIC],
                context=where,
            )
        probes = []
        look = self.look(shown)
        if noun == "mesh" and look["probe"] is not None:
            with shown.keyed_once():
                probes.append(_probe_mark(shown, look["probe"], look["colour"]))
        return scenes.marks(
            probes=probes,
            writes={"probe": f"{NAME}/probe", "pick": f"{NAME}/pick", "clear": f"{NAME}/clear"},
            topics=[TOPIC, MARKS_TOPIC],
            context=where,
        )

    def value(
        self,
        context: Context,
        model: str,
        r_nm: object,
        z_nm: object,
        tool: str = "mesh",
        **_view: str,
    ) -> object:
        """Return the value under the pointer on Mesh's map: the element's colour, said."""
        _tool(tool)
        r, z = point_nm(r_nm, z_nm)
        shown = self.model(context, model)
        colour = self.look(shown)["colour"]
        with shown.keyed_once():
            element = mesh_element_at(shown, r, z)
            if element is None:
                return scenes.hovered(None, "No element here.")
            if colour == "material":
                return scenes.hovered(None, mesh_material(shown, element) or "")
            quality = mesh_quality(shown, colour)
            if quality is None:
                return scenes.hovered(None, "No element here.")
            found = float(quality[element])
            return scenes.hovered(found, f"{QUALITY_TITLES[colour]} {context.look.text(found, '')}")

    def exposed(self, context: Context, model: str, **_view: str) -> object:
        """Return the table of the values ``model`` exposes: each field's label, then its name."""
        return self.exposing.table(context, self.model(context, model), SCENE_TOPICS)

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
        """Set ``field``, reset it, or run ``action``, in ``tool``'s form of ``item``."""
        project = project_of(context, root)
        found = _tool(tool)
        model = self.model(context, item)
        with refused(project, context.look, field):
            if action is not None:
                self._act(context, model, found, action)
            elif field is None:
                raise InvalidValueError("A write of a form names a field or an action.")
            else:
                self._write(context, model, field, None if reset else value)
        return True

    def pick(
        self,
        context: Context,
        root: str,
        model: str,
        tool: str = "region",
        id: str | None = None,
    ) -> object:
        """Pick Region's domain or Mesh's part ``id``, or none; the one picked again unpicks."""
        project_of(context, root)
        shown = self.model(context, model)
        return self._pick(context, shown, _tool(tool).id, id)

    def handle(
        self,
        context: Context,
        root: str,
        model: str,
        id: str,
        at_nm: object,
        tool: str = "region",
    ) -> object:
        """Set the value a grip moved to ``at_nm`` gives, and rebuild the region after a pause.

        The model's build running is cancelled; Region's build starts :data:`REBUILD_PAUSE_S`
        after the last move, a later move putting it off again.
        """
        project = project_of(context, root)
        _tool(tool)
        shown = self.model(context, model)
        if not isinstance(at_nm, int | float) or isinstance(at_nm, bool):
            raise InvalidValueError(f"A grip's position is a number, not {text_of(at_nm)}.")
        with shown.keyed_once():
            path, value = handle_value(shown, id, float(at_nm))
        with refused(project, context.look, path):
            project.models.set_value("continuum", shown.name, path, value)
        shown.dismiss()
        shown.cancel()
        root_text, name = self._key(shown)
        self.opened.later(
            (NAME, root_text, name), REBUILD_PAUSE_S, lambda: self._rebuild(root_text, name)
        )
        file_changed(context, TOPIC)
        return value

    def probe(
        self,
        context: Context,
        root: str,
        model: str,
        r_nm: float,
        z_nm: float,
        tool: str = "mesh",
    ) -> object:
        """Place Mesh's probe at (r, z): the element that holds it says its two qualities."""
        project_of(context, root)
        _tool(tool)
        shown = self.model(context, model)
        places: tuple[object, ...] = (r_nm, z_nm)
        for each in places:
            if not isinstance(each, int | float) or isinstance(each, bool):
                raise InvalidValueError(f"A probe's place is a number, not {text_of(each)}.")
        with self.lock:
            self.probes[self._key(shown)] = (float(r_nm), float(z_nm))
        context.changed(MARKS_TOPIC)
        return True

    def band(self, context: Context, root: str, model: str, key: str, tool: str = "mesh") -> object:
        """Outline the elements of the bar ``key``, ``<measure>:<low>,<high>``; again, none."""
        project_of(context, root)
        _tool(tool)
        self._band(context, self.model(context, model), key)
        return True

    def edges(
        self, context: Context, root: str, model: str, key: str = "edges", tool: str = "mesh"
    ) -> object:
        """Hide the mesh's cells' edges, or draw them again."""
        project_of(context, root)
        _tool(tool)
        held = self._key(self.model(context, model))
        with self.lock:
            if held in self.edgeless:
                self.edgeless.discard(held)
            else:
                self.edgeless.add(held)
        context.changed(TOPIC)
        return True

    def clear(self, context: Context, root: str, model: str, tool: str = "mesh") -> object:
        """Remove Mesh's probe."""
        project_of(context, root)
        _tool(tool)
        shown = self.model(context, model)
        with self.lock:
            self.probes.pop(self._key(shown), None)
        context.changed(MARKS_TOPIC)
        return True

    def reads(self) -> dict[str, Handler]:
        """Return the reads by the names the page calls them by."""
        return {
            "tools": self.tools,
            "pane": self.pane,
            "states": self.states,
            "region": self.region,
            "mesh": self.mesh,
            "quality": self.quality,
            "marks": self.marks,
            "value": self.value,
            "exposed": self.exposed,
        }

    def writes(self) -> dict[str, Handler]:
        """Return the writes by the names the page calls them by."""
        return {
            "set": self.set,
            "pick": self.pick,
            "handle": self.handle,
            "probe": self.probe,
            "clear": self.clear,
            "band": self.band,
            "edges": self.edges,
        }

    # -- what the writes do ------------------------------------------------------------------

    def _rebuild(self, root: str, name: str) -> None:
        """Build the model's region, after a grip's pause; while a build ends, try again."""
        project = self.opened.project
        if project is None or str(project.root) != root or name not in project.items("continuum"):
            return
        model = ContinuumModel(project, name, self.opened.bench.queue)
        # A held edit's reason stands on Build region; a file that forms no case, in its note.
        if model.build_held() is not None or model.case() is None:
            return
        if model.building:
            # A cancelled build holds the model until the queue reads its end.
            self.opened.later((NAME, root, name), 0.0, lambda: self._rebuild(root, name))
            return
        model.build("region")

    def _pick(self, context: Context, model: ContinuumModel, noun: str, id: str | None) -> str:
        key = self._key(model)
        held, names = (self.domain, DOMAINS) if noun == "region" else (self.part, PARTS)
        with self.lock:
            if id is None or id not in names or held.get(key) == id:
                held.pop(key, None)
            else:
                held[key] = id
            picked = held.get(key, "")
        context.changed(TOPIC)
        return picked

    def _act(self, context: Context, model: ContinuumModel, tool: Tool, action: str) -> None:
        verb, _, what = action.partition(":")
        stage = BUILDS.get(tool.id, (None, "", ""))[0]
        if verb == "build" and stage is not None:
            held = model.build_held()
            if held is not None:
                raise InvalidValueError(held)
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
        elif verb == "pick" and what:
            self._pick(context, model, tool.id, what)
        elif verb == "band" and what:
            self._band(context, model, what)
        elif verb == "element" and what:
            self._element(context, model, what)
        elif verb == "unexpose" and what:
            self.exposing.unexpose(model, what)
            file_changed(context, TOPIC)
        else:
            raise InvalidValueError(f"Continuum's forms have no action {action}.")

    def _band(self, context: Context, model: ContinuumModel, what: str) -> None:
        band = parse_band(what)
        key = self._key(model)
        with self.lock:
            self.element.pop(key, None)
            if self.bands.get(key) == band:
                self.bands.pop(key)
            else:
                self.bands[key] = band
        context.changed(TOPIC)

    def _element(self, context: Context, model: ContinuumModel, what: str) -> None:
        try:
            element = int(what)
        except ValueError:
            raise InvalidValueError(f"An element is a whole number, not {what}.") from None
        key = self._key(model)
        with self.lock:
            self.bands.pop(key, None)
            if self.element.get(key) == element:
                self.element.pop(key)
            else:
                self.element[key] = element
        context.changed(TOPIC)

    def _write(self, context: Context, model: ContinuumModel, field: str, value: object) -> None:
        key = self._key(model)
        if field == DOMAIN:
            self._pick(context, model, "region", None if value == ALL_DOMAINS else str(value))
            return
        if field == COLOUR:
            if value is not None and value not in COLOURINGS:
                titles = listed((COLOUR_TITLES[name] for name in COLOURINGS), "or")
                raise InvalidValueError(f"The elements are coloured by {titles}, not {value}.")
            with self.lock:
                self.colour[key] = str(value or "material")
            context.changed(TOPIC)
            return
        if field == BUILT_OVER:
            model.pair(None if value is None else str(value))
        elif field == EXPOSE:
            self.exposing.expose(model, value)
        elif field.startswith("exposed:"):
            self.exposing.write(model, field, value, context.look)
        elif field in _paths():
            if model.held(field):
                raise InvalidValueError(_held_reason(model, field))
            if value is None and _value_of(model.written(), field) is None:
                return
            write_value(
                model.project, "continuum", model.name, field, typed(field, value, context.look)
            )
        else:
            raise InvalidValueError(f"Continuum's forms have no field {field}.")
        model.dismiss()
        file_changed(context, TOPIC)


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
        self.said = None if self.refusal is None else said(self.refusal[1], self.context.look.text)
        self.usable = self.loads and self.problem is None
        self.unusable = self.unloaded or f"{MODEL_BLOCKED}. Correct it first."

    def text(self, value: object, unit: str = "") -> str:
        if not isinstance(value, int | float) or isinstance(value, bool):
            return "unknown"
        return self.context.look.text(float(value), unit)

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
            else "Not used: the model draws its own pore."
            if supplied is not None
            else None
            if names
            else "The project holds no molecular model."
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
            help=(
                "The molecular model this model is built over outside a study. "
                "A study names its own."
            ),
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
                said = f"Waiting for the queue: the build walks {n} stages"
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

    def gate(self) -> FormNote:
        found = self.model.gate() if self.usable else None
        if found is None:
            return FormNote(
                id="gate",
                tone="info",
                title="Quality gate",
                lines=[f"SICN and gamma each above {QUALITY_FLOOR:g}. The mesh is not built yet."],
                terms=["gate"],
                verdict=True,
            )
        sicn, gamma, floor = found
        return FormNote(
            id="gate",
            tone="ok",
            verdict=True,
            title="Quality gate passed",
            lines=[
                f"Least SICN {self.text(sicn)}, least gamma {self.text(gamma)}. Each is above "
                f"{self.text(floor)}."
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
        own = _value_of(self.body, path)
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
            held=held,
            resets=own is not None,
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
            help="Or pick one on the map.",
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
        said = "Size used" if built else "Size the build uses"
        column = f"{said}, {TIMES} {scale:g}"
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
                size = self.text(table.get(row or "", base * scale), "nm")
            lines = [f"{size}, {SOURCES.get(source, source)}" if source else size]
            fields = []
            if part == "membrane":
                lines.append("The membrane takes the global size.")
            elif part in used or not usable:
                fields.append(self.part_field(path, row))
            elif model.own_outline() == "inputs.mesh":
                lines.append("The model supplies its mesh, so no size is read.")
            else:
                lines.append("An idealised pore's mesh reads only the global and wall sizes.")
            rows.append(
                TableRow(
                    id=part,
                    label=PARTS[part],
                    lines=lines,
                    fields=fields,
                    pressed=self.look["part"] == part,
                    actions=[Action(id=f"pick:{part}", label=f"Pick {PARTS[part].lower()}")],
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
            salt = self.text(case.electrolyte.concentration_M, "M")
            notes.append(
                FormNote(
                    id="salt",
                    tone="info",
                    lines=[f"Built alone at {salt}. A study at another salt builds its own mesh."],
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
        hint = None if table is None else f"Blank uses the default, {table:g} nm."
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
            empty="The mesh is not built yet: build it to see its quality.",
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
            empty="The mesh is not built yet: build it to see its worst elements.",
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


def _handle_mark(model: ContinuumModel, handle: Any, look: Look) -> dict[str, object]:  # noqa: ANN401
    # The grip's text names its place and the value it sets: a face's thickness 2|z|, the
    # centre's z in the file, an edge's or a wall's radius.
    _, value = handle_value(model, handle.id, handle.at_nm)
    place = look.text(handle.at_nm, "nm")
    return {
        "id": handle.id,
        "label": handle.label,
        "axis": handle.axis,
        "at_nm": handle.at_nm,
        "span_nm": list(handle.span_nm),
        "text": f"{handle.label} at {handle.axis} = {place}: {SETS[handle.path]} "
        f"{look.text(value, 'nm')}",
        # The centre stands at z = 0 whatever its value, so a move gives the centre plus its step.
        "relative": handle.path == CENTRE,
    }


def _probe_mark(model: ContinuumModel, at: tuple[float, float], colour: str) -> dict[str, object]:
    # The probe's value is the quality the elements are coloured by; SICN by material.
    r_nm, z_nm = at
    element = mesh_element_at(model, r_nm, z_nm)
    sicn, gamma = mesh_quality(model, "sicn"), mesh_quality(model, "gamma")
    if element is None or sicn is None or gamma is None:
        return {"r_nm": r_nm, "z_nm": z_nm, "value": None, "text": "No element here."}
    return {
        "r_nm": r_nm,
        "z_nm": z_nm,
        "value": float((gamma if colour == "gamma" else sicn)[element]),
        "text": f"Element {element}: SICN {sicn[element]:.3f}, gamma {gamma[element]:.3f}",
    }


def _held_reason(model: ContinuumModel, path: str) -> str:
    if path in IDEALISED_FIXED and model.own_outline() == "geometry.pore":
        return IDEALISED_HELD
    return UNREAD_HELD


def _option_held(path: str, option: str) -> str | None:
    # Only the spec is looked for: the GPL mesher is never imported to read a form.
    if path == MESHER and option == GMSH_EXTRA and importlib.util.find_spec(GMSH_EXTRA) is None:
        return GMSH_HELD
    return None


def _symbol(unit: str) -> str:
    return "" if unit == "dimensionless" else unit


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
        raise UnknownNameError(f"Continuum has no tool {tool}.")
    return found


def _paths() -> frozenset[str]:
    return frozenset(
        path for tool in _suite_tools() for path in (*tool.fields, *tool.parts, *tool.conditional)
    )
