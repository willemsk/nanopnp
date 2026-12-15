"""Continuum's Python side: the reads that build its tools' forms and views, and its writes."""

from __future__ import annotations

import threading
import time
from typing import TYPE_CHECKING, Any, Literal

from nanopnp.core.errors import InvalidValueError, UnknownNameError, listed
from nanopnp.gui.web.builds import BUILDS, REFUSED, STAGE_TITLES, tool_states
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
    COLOURINGS,
    DOMAINS,
    PARTS,
    QUALITY_TITLES,
    handle_value,
    mesh_element_at,
    mesh_material,
    mesh_quality,
    plane,
    quality_chart,
    region_handles,
    region_preview,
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
    ToolState,
)
from nanopnp.gui.workbench.suites.served import (
    EXPOSE,
    UNLOADED,
    Exposing,
    default,
    every_state,
    file_changed,
    point_nm,
    project_of,
    refused,
    shown_default,
    typed,
)
from nanopnp.mesh.quality import QUALITY_FLOOR, quality_histogram
from nanopnp.mesh.sizing import SIZES
from nanopnp.pipeline.checks import options_at

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.core.errors import Refusal
    from nanopnp.core.plugins import Handler
    from nanopnp.gui.web.screens import Tool
    from nanopnp.gui.workbench.interface import Context, Look
    from nanopnp.gui.workbench.opened import Opened

__all__ = ["NAME", "REBUILD_PAUSE_S", "SCENE_TOPICS", "TOPIC", "ContinuumSide"]

NAME = "continuum"
"""The plugin Continuum's front end reads and writes through."""

TOPIC = "continuum:model"
"""The topic a write of a continuum model names; Continuum's forms and views read again on it."""

SCENE_TOPICS = (TOPIC, "frame:queue")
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
REGION_LATER = (
    "Later: drawing and editing the domains by hand, with CAD tools, comes with the sketcher in "
    "a later phase."
)
MESH_LATER = "Later: refinement regions drawn by hand, and boundary layers, come in a later phase."
WALL_HINT = (
    "Blank is auto: a fifth of the Debye length at the salt the mesh is sized for, at most "
    f"0.05 nm, {TIMES} the size scale."
)
IDEALISED_HELD = "An idealised pore sits at z = 0 and is meshed by netgen."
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
    What is shown, Region's domain, Mesh's part, colouring, band and probe, is held here by
    project and model: every tab shares it, and a restart forgets it.
    """

    def __init__(self, opened: Opened) -> None:
        self.opened = opened
        self.lock = threading.Lock()
        self.domain: dict[Key, str] = {}
        self.part: dict[Key, str] = {}
        self.colour: dict[Key, str] = {}
        self.band: dict[Key, tuple[float, float]] = {}
        self.probes: dict[Key, tuple[float, float]] = {}
        self.exposing = Exposing("continuum")
        opened.hold("continuum:ends", self.exposing.holder())

    # -- the model a call names ------------------------------------------------------------

    def model(self, context: Context, item: str) -> ContinuumModel:
        """Return the continuum model ``item`` names, over the window's queue."""
        project = context.project
        if project is None:
            raise InvalidValueError("No project is open. Open or create one first.")
        name = item.removeprefix(f"{NAME}/")
        if name not in project.items("continuum"):
            raise UnknownNameError(f"The project has no continuum model {name!r}.")
        return ContinuumModel(project, name, self.opened.bench.queue)

    def _key(self, model: ContinuumModel) -> Key:
        return str(model.project.root), model.name

    def look(self, model: ContinuumModel) -> dict[str, Any]:
        """Return what is shown of the model: domain, part, colouring, band and probe."""
        key = self._key(model)
        with self.lock:
            return {
                "domain": self.domain.get(key, ""),
                "part": self.part.get(key, ""),
                "colour": self.colour.get(key, "material"),
                "band": self.band.get(key),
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
                topics=[TOPIC, "frame:queue"],
            ).model_dump(mode="json")
            for tool in _suite_tools()
        ]

    def pane(self, context: Context, item: str, tool: str) -> object:
        """Return the form of ``tool`` for the continuum model ``item``."""
        found = _tool(tool)
        model = self.model(context, item)
        with model.keyed_once():
            sections = _Form(context, model, found, self.look(model), self.exposing).sections()
        return ServedForm(sections=sections).model_dump(mode="json")

    def states(self, context: Context, item: str = "") -> object:
        """Return each tool's state for ``item``, by tool id; none for an item not a continuum's.

        With no item, each continuum model's, by item.
        """
        if not item:
            return every_state(context, NAME, lambda each: self.states(context, each))
        if not item.startswith(f"{NAME}/"):
            return {}
        model = self.model(context, item)
        with model.keyed_once():
            found = tool_states(model, _suite_tools())
        return {
            f"{NAME}:{tool}": ToolState(state=state, word=word).model_dump(mode="json")
            for tool, (state, word) in found.items()
        }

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
            return scenes.from_plane(
                drawn,
                look=context.look,
                title=f"Region, {shown.name}",
                colours=scenes.colours_of(view),
                marks=f"{NAME}/marks",
                topics=SCENE_TOPICS,
            )

    def mesh(self, context: Context, model: str, **view: str) -> object:
        """Return Mesh's map: the elements by material or quality, the part picked drawn over."""
        shown = self.model(context, model)
        look = self.look(shown)
        with shown.keyed_once():
            drawn = plane(
                shown, "mesh", colour=look["colour"], band=look["band"], pick=look["part"]
            )
            return scenes.from_plane(
                drawn,
                look=context.look,
                title=f"Mesh, {shown.name}",
                colours=scenes.colours_of(view),
                marks=f"{NAME}/marks",
                values=f"{NAME}/value",
                topics=SCENE_TOPICS,
            )

    def quality(self, context: Context, model: str, **_view: str) -> object:
        """Return the histogram of the quality the elements are coloured by."""
        shown = self.model(context, model)
        colour = self.look(shown)["colour"]
        with shown.keyed_once():
            return scenes.plot(quality_chart(shown, colour), look=context.look, topics=SCENE_TOPICS)

    def marks(self, context: Context, model: str, tool: str = "region", **_view: str) -> object:
        """Return the map's marks: Region's grips and its pick, Mesh's probe, pick and clear."""
        shown = self.model(context, model)
        noun = _tool(tool).id
        where = {"root": str(shown.project.root), "model": shown.name, "tool": noun}
        if noun == "region":
            with shown.keyed_once():
                handles = [_handle_mark(handle, context.look) for handle in region_handles(shown)]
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
            topics=[TOPIC],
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
        with refused(project, field):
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
        at_nm: float,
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
            raise InvalidValueError(f"A grip's position is a number, not {at_nm!r}.")
        with shown.keyed_once():
            path, value = handle_value(shown, id, float(at_nm))
        with refused(project, path):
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
        for each in (r_nm, z_nm):
            if not isinstance(each, int | float) or isinstance(each, bool):
                raise InvalidValueError(f"A probe's place is a number, not {each!r}.")
        with self.lock:
            self.probes[self._key(shown)] = (float(r_nm), float(z_nm))
        context.changed(TOPIC)
        return True

    def clear(self, context: Context, root: str, model: str, tool: str = "mesh") -> object:
        """Remove Mesh's probe."""
        project_of(context, root)
        _tool(tool)
        shown = self.model(context, model)
        with self.lock:
            self.probes.pop(self._key(shown), None)
        context.changed(TOPIC)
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
        elif verb == "unexpose" and what:
            self.exposing.unexpose(model, what)
            file_changed(context, TOPIC)
        else:
            raise InvalidValueError(f"Continuum's forms have no action {action!r}.")

    def _band(self, context: Context, model: ContinuumModel, what: str) -> None:
        low, _, high = what.partition(",")
        try:
            band = (float(low), float(high))
        except ValueError:
            raise InvalidValueError(f"A band is two numbers, not {what!r}.") from None
        key = self._key(model)
        with self.lock:
            if self.band.get(key) == band:
                self.band.pop(key)
            else:
                self.band[key] = band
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
                self.band.pop(key, None)
            context.changed(TOPIC)
            return
        if field == BUILT_OVER:
            model.pair(None if value is None else str(value))
        elif field == EXPOSE:
            self.exposing.expose(model, value)
        elif field.startswith("exposed:"):
            self.exposing.write(model, field, value)
        elif field in _paths():
            if model.held(field):
                raise InvalidValueError(_held_reason(model, field))
            if value is None and _value_of(model.body(), field) is None:
                return
            model.project.models.set_value("continuum", model.name, field, typed(field, value))
        else:
            raise InvalidValueError(f"Continuum's forms have no field {field!r}.")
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
        self.body = model.body()
        self.loads = model.loads()
        try:
            listed = model.project.changes("continuum", model.name)
        except (*REFUSED, OSError):
            listed = ()
        self.changes = {change.path: change.kind for change in listed}
        self.problem = model.problem()
        self.refusal = model.refusal()
        self.said = None if self.refusal is None else said(self.refusal[1], self.context.look.text)
        self.usable = self.loads and self.problem is None

    def text(self, value: object, unit: str = "") -> str:
        if not isinstance(value, int | float) or isinstance(value, bool):
            return "unknown"
        return self.context.look.text(float(value), unit)

    def sections(self) -> list[FormSection]:
        """Return the form: what it is built over, its notes and build, then the tool's own."""
        drawn = getattr(self, f"_{self.tool.id}")()
        return [self.head(), self.notes(), *drawn]

    # -- the head, the notes and the build -------------------------------------------------

    def head(self) -> FormSection:
        model = self.model
        names = list(model.project.items("molecular"))
        supplied = model.own_outline() if self.usable else None
        held = (
            UNLOADED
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
            label="Built over",
            kind="choice",
            value=chosen if chosen in names else None,
            choices=[Choice(value=name, label=name) for name in names],
            terms=TERMS[BUILT_OVER],
            held=held,
            help="The molecular model the continuum model is built over, outside any study.",
        )
        return FormSection(fields=[built_over])

    def notes(self) -> FormSection:
        model = self.model
        # What the model is built over, or that it draws its own pore, is said at Built over alone.
        notes = []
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
                    title="The model's file forms no case",
                    lines=[plain(self.problem.message)],
                )
            )
        if self.refusal is not None:
            notes.append(self.blocked(*self.refusal))
        return FormSection(notes=notes, actions=self.actions(progress is not None))

    def blocked(self, stage: str, refusal: Refusal) -> FormNote:
        # A check the workbench words keeps the library's message one click away (RUL-8.07-3).
        message = plain(refusal.message)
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
            UNLOADED
            if not self.loads
            else "The model's file forms no case."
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
            kind = "number"
            value = (
                shown if isinstance(shown, int | float) and not isinstance(shown, bool) else None
            )
        elif options:
            kind, value = "choice", None if shown is None else str(shown)
            choices = [Choice(value=option, label=option) for option in options]
        else:
            kind, value = "text", None if shown is None else str(shown)
        if hint is None and value is None and spec.hint:
            hint = spec.hint
        held = UNLOADED if not self.loads else None
        if held is None and self.usable and self.model.held(path):
            held = _held_reason(self.model, path)
        return FormField(
            id=path,
            label=label or spec.label,
            kind=kind,
            value=value,
            unit=spec.unit or None,
            choices=choices,
            default=shown_default(path),
            changed=self.changes.get(path),
            hint=hint,
            held=held,
            resets=own is not None,
            **self.refused_at(path),
        )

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
        # Each row's value stands under its figure, so one head names the column.
        table = FormTable(
            id="built",
            title="Built",
            columns=["Figure"],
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
            held=None if self.usable else UNLOADED,
            help="The domain whose values the form shows first; pick one on the map too.",
        )
        paths = list(self.tool.fields)
        if self.usable and model.own_outline() == "geometry.pore":
            # An idealised pore is declared by its radius, which only such a model holds.
            paths.append(PORE_RADIUS)
        first = [path for path in DOMAIN_FIELDS.get(picked, ()) if path in paths]
        ordered = [*first, *(path for path in paths if path not in first)]
        return [
            FormSection(fields=[domain, *(self.field(path) for path in ordered)]),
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
        rows: dict[str, list[TableRow]] = {group: [] for group in GROUPS}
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
            rows[group or "Global"].append(
                TableRow(
                    id=part,
                    label=PARTS[part],
                    lines=lines,
                    fields=fields,
                    pressed=self.look["part"] == part,
                    actions=[Action(id=f"pick:{part}", label=f"Pick {PARTS[part].lower()}")],
                )
            )
        tables = [
            FormTable(
                id=f"parts-{group.lower()}",
                title=group,
                columns=["Part", column],
                rows=rows[group],
                folds=True,
            )
            for group in GROUPS
        ]
        notes = []
        case = model.case() if usable else None
        if case is not None and case.electrolyte is not None:
            salt = self.text(case.electrolyte.concentration_M, "M")
            notes.append(
                FormNote(
                    id="salt",
                    tone="info",
                    lines=[
                        f"Built alone at {salt}: the wall is sized for that salt. A study at "
                        "another salt builds a mesh of its own."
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
            held=None if self.usable else UNLOADED,
            help="What the map colours the elements by; SICN and gamma are their qualities.",
        )
        rows = []
        quality = (
            mesh_quality(self.model, colour) if self.usable and colour in QUALITY_TITLES else None
        )
        empty = "Colour the elements by SICN or gamma to see their spread."
        if quality is None and colour in QUALITY_TITLES:
            empty = "The mesh is not built yet: build it to see its quality."
        if quality is not None:
            histogram = quality_histogram(quality)
            band = self.look["band"]
            for low, high, count in zip(
                histogram.edges[:-1], histogram.edges[1:], histogram.counts, strict=True
            ):
                said = f"{low:.1f} to {high:.1f}"
                rows.append(
                    TableRow(
                        id=f"{float(low)},{float(high)}",
                        label=said,
                        lines=[f"{int(count)} elements"],
                        pressed=band == (float(low), float(high)),
                        actions=[
                            Action(
                                id=f"band:{float(low)},{float(high)}",
                                label=f"Outline the elements from {said}",
                            )
                        ],
                    )
                )
        bands = FormTable(
            id="bands",
            title=COLOUR_TITLES[colour],
            # Each band's count stands under its range, so one head names the column.
            columns=["Quality"],
            rows=rows,
            empty=empty,
            folds=True,
        )
        return FormSection(title="Elements", fields=[choice], tables=[bands])

    def _exposed(self) -> list[FormSection]:
        if self.exposing is None:
            return []
        return [self.exposing.section(self.model, loads=self.loads, terms=TERMS[EXPOSE])]


def _handle_mark(handle: Any, look: Look) -> dict[str, object]:  # noqa: ANN401
    # The grip stands at the file's value: a face at t/2, an edge or a wall at its radius.
    value = 2.0 * abs(handle.at_nm) if handle.id.startswith("thickness:") else handle.at_nm
    return {
        "id": handle.id,
        "label": handle.label,
        "axis": handle.axis,
        "at_nm": handle.at_nm,
        "span_nm": list(handle.span_nm),
        "text": f"{FIELDS[handle.path].label} {look.text(value, 'nm')}",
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
        raise UnknownNameError(f"Continuum has no tool {tool!r}.")
    return found


def _paths() -> frozenset[str]:
    return frozenset(
        path for tool in _suite_tools() for path in (*tool.fields, *tool.parts, *tool.conditional)
    )
