"""Continuum's side of the workbench: its reads and writes, and what it holds of a model."""

from __future__ import annotations

import threading
from pathlib import Path
from typing import TYPE_CHECKING, Any

from nanopnp.core.errors import InvalidValueError, UnknownNameError, listed
from nanopnp.gui.web.builds import BUILDS
from nanopnp.gui.web.continuum import ContinuumModel
from nanopnp.gui.web.fields import value_in
from nanopnp.gui.web.plane import (
    COLOURINGS,
    DOMAINS,
    PARTS,
    QUALITY_TITLES,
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
from nanopnp.gui.web.study import text_of
from nanopnp.gui.workbench import scenes
from nanopnp.gui.workbench.forms import ServedForm
from nanopnp.gui.workbench.held import forget_folder, rekey
from nanopnp.gui.workbench.suites.continuum.form import (
    ALL_DOMAINS,
    BUILT_OVER,
    COLOUR,
    COLOUR_TITLES,
    DOMAIN,
    _Form,
)
from nanopnp.gui.workbench.suites.continuum.words import (
    NAME,
    _handle_mark,
    _held_reason,
    _paths,
    _probe_mark,
    _suite_tools,
    _tool,
)
from nanopnp.gui.workbench.suites.served import (
    EXPOSE,
    ITEM_TOPICS,
    Exposing,
    end_build,
    file_changed,
    item_states,
    point_nm,
    project_of,
    refused,
    start_build,
    states_of,
    to_build,
    tool_entries,
    typed,
    write_value,
)

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.core.plugins import Handler
    from nanopnp.gui.web.screens import Tool
    from nanopnp.gui.workbench.interface import Context
    from nanopnp.gui.workbench.opened import Opened

TOPIC = ITEM_TOPICS["continuum"]
"""The topic a write of a continuum model names; Continuum's forms and views read again on it."""

MARKS_TOPIC = f"{NAME}:marks"
"""The topic of Mesh's probe, which its marks alone are read again on."""

SCENE_TOPICS = (TOPIC, "frame:queue", "frame:store")
"""The topics on which Continuum's views read their scenes again."""

REBUILD_PAUSE_S = 0.5
"""How long after a grip's last move Region's build starts, in seconds."""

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
        return tool_entries(NAME, _suite_tools(), SCENE_TOPICS)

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
        return item_states(context, NAME, item, lambda each: self._states(context, each))

    def _states(self, context: Context, item: str) -> object:
        return states_of(self.model(context, item), NAME, _suite_tools(), context.look)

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
            start_build(context, model, stage, model.build_held(), TOPIC)
        elif verb in ("cancel", "dismiss"):
            end_build(context, model, verb, TOPIC)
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
            if value is None and value_in(model.written(), field) is None:
                return
            write_value(
                model.project, "continuum", model.name, field, typed(field, value, context.look)
            )
        else:
            raise InvalidValueError(f"Continuum's forms have no field {field}.")
        model.dismiss()
        file_changed(context, TOPIC)
