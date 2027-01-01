"""Physics' side of the workbench: its reads and writes, and what each tab holds of a model."""

from __future__ import annotations

import re
import tempfile
import threading
from pathlib import Path
from typing import TYPE_CHECKING, Any

from nanopnp.core.errors import InvalidValueError, UnknownNameError
from nanopnp.core.paths import correction_source
from nanopnp.gui.web.fields import plain
from nanopnp.gui.web.physics import (
    CORRECTIONS,
    MODEL,
    NAMES,
    ORDERS,
    PARAMETERS,
    PERMITTIVITIES,
    STERIC,
    PhysicsModel,
    held_chosen,
    hold_chosen,
)
from nanopnp.gui.web.plane import SOLID_PICK
from nanopnp.gui.web.screens import CORRECTED
from nanopnp.gui.web.study import text_of
from nanopnp.gui.workbench import scenes
from nanopnp.gui.workbench.forms import ServedForm
from nanopnp.gui.workbench.held import forget_folder, rekey
from nanopnp.gui.workbench.history import Holder
from nanopnp.gui.workbench.interface import Upload
from nanopnp.gui.workbench.suites.physics.form import (
    MESH,
    PRESETS,
    SET_FILE,
    SET_TEXT,
    SHOWN_IN,
    _Form,
)
from nanopnp.gui.workbench.suites.physics.words import (
    CANNOT_RUN,
    NAME,
    SCENE_TOPICS,
    _components,
    _equations,
    _followed,
    _paths,
    _picked_field,
    _presets_held,
    _read_set,
    _set_text,
    _suite_tools,
    _table,
    _tool,
    _unit,
    _waits,
    _write_table,
    _write_terms,
)
from nanopnp.gui.workbench.suites.served import (
    EXPOSE,
    ITEM_TOPICS,
    Exposing,
    default,
    file_changed,
    number_typed,
    project_of,
    refused,
    to_box,
    tool_entries,
    typed,
    write_value,
)
from nanopnp.io.defaults import VALIDATED_CORRECTIONS
from nanopnp.io.project import INPUTS_FOLDER
from nanopnp.io.store import atomic_write_bytes
from nanopnp.materials.electrolyte import NO_STERIC_MODEL, VALIDATED_STERIC_MODEL
from nanopnp.mesh.ingest import BOUNDARY_VOCABULARY
from nanopnp.physics.registry import TERMS_PATH
from nanopnp.post.definitions import DefinitionError, field_names

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.core.plugins import Handler
    from nanopnp.gui.workbench.interface import Context
    from nanopnp.gui.workbench.opened import Opened


TOPIC = ITEM_TOPICS["physics"]
"""The topic a write of a physics model names; Physics' forms and views read again on it."""


class PhysicsSide:
    """Physics' reads and writes, each over the project ``opened`` holds when it is called.

    A read takes the item, ``physics/<name>``, or the model's name, and a write the folder of the
    project its page laid out, ``root``: one that names another project acts on nothing. What is
    shown, the study a model is shown in, the part picked and the mesh, is held here by browser
    tab, project and model (``Context.tab``): each tab keeps its own, and a restart forgets it.
    """

    def __init__(self, opened: Opened) -> None:
        self.opened = opened
        self.lock = threading.Lock()
        self.shown_in: dict[tuple[str, str, str], str] = {}
        self.picked: dict[tuple[str, str, str], str] = {}
        self.meshed: set[tuple[str, str, str]] = set()
        self.exposing = Exposing("physics")
        opened.hold("chosen", Holder("Model chosen", "physics", held_chosen, hold_chosen))
        opened.follows("physics", self._moved)
        opened.follows("study", self._study_moved)
        opened.forgets(self._forget)

    def _moved(self, root: Path, name: str, new: str | None) -> None:
        with self.lock:
            rekey((self.shown_in, self.picked, self.meshed), root, name, new)

    def _study_moved(self, root: Path, name: str, new: str | None) -> None:
        # Each model shown in the study: it is shown in the first again, or in the study renamed.
        with self.lock:
            for key, study in list(self.shown_in.items()):
                if key[1] != str(root) or study != name:
                    continue
                if new is None:
                    del self.shown_in[key]
                else:
                    self.shown_in[key] = new

    def _forget(self, root: Path) -> None:
        with self.lock:
            forget_folder((self.shown_in, self.picked, self.meshed), root)

    # -- the model a call names ------------------------------------------------------------

    def model(self, context: Context, item: str) -> PhysicsModel:
        """Return the physics model ``item`` names, shown in the study this side holds for it."""
        project = context.project
        if project is None:
            raise InvalidValueError("No project is open. Open or create one first.")
        name = item.removeprefix(f"{NAME}/")
        if name not in project.items("physics"):
            raise UnknownNameError(f"The project has no physics model {name}.")
        with self.lock:
            shown_in = self.shown_in.get((context.tab, str(project.root), name))
        return PhysicsModel(project, name, self.opened.bench.queue, shown_in=shown_in)

    def _key(self, context: Context, model: PhysicsModel) -> tuple[str, str, str]:
        return context.tab, str(model.project.root), model.name

    def look(self, context: Context, model: PhysicsModel) -> tuple[str | None, bool]:
        """Return the part picked on the model's map in the calling tab, and whether its mesh shows.

        The part is a boundary's role or ``solid:<name>``, or None.
        """
        key = self._key(context, model)
        with self.lock:
            return self.picked.get(key), key in self.meshed

    # -- the reads ---------------------------------------------------------------------------

    def tools(self, context: Context) -> object:
        """Return Physics' tools in their order, each with its title, case paths and topics."""
        return tool_entries(NAME, _suite_tools(), [*ITEM_TOPICS.values(), "frame:store"])

    def pane(self, context: Context, item: str, tool: str) -> object:
        """Return the form of ``tool`` for the physics model ``item``."""
        found = _tool(tool)
        model = self.model(context, item)
        with model.keyed_once():
            picked, meshed = self.look(context, model)
            sections = _Form(self, model, found, picked, meshed, context.look).sections()
        return ServedForm(sections=sections).shown_in(context.look).model_dump(mode="json")

    def equations(self, context: Context, model: str, **_view: str) -> object:
        """Return the equations' scene of the physics model ``model``."""
        shown = self.model(context, model)
        with shown.keyed_once():
            form = _Form(self, shown, _tool("equations"), None, False, context.look)
            return _equations(shown, context.look, form)

    def electrolyte(self, context: Context, model: str, **_view: str) -> object:
        """Return the plot's scene of the electrolyte's corrections of ``model``."""
        shown = self.model(context, model)
        with shown.keyed_once():
            return scenes.plot(
                shown.chart(context.look),
                look=context.look,
                topics=SCENE_TOPICS,
                leads_to=_waits(shown, context.look),
            )

    def conditions(self, context: Context, model: str, **view: str) -> object:
        """Return the map's scene of the boundaries ``model`` sets, on the shown study's plane."""
        shown = self.model(context, model)
        picked, meshed = self.look(context, shown)
        with shown.keyed_once():
            plane = shown.plane(pick=picked, mesh=meshed)
            return scenes.from_plane(
                plane,
                look=context.look,
                title=f"Conditions, {shown.name}",
                colours=scenes.colours_of(view),
                marks=f"{NAME}/marks",
                topics=SCENE_TOPICS,
                leads_to=None if plane.layers else _waits(shown, context.look),
            )

    def marks(self, context: Context, model: str, **_view: str) -> object:
        """Return the conditions map's marks: the write that picks a boundary, and its context."""
        shown = self.model(context, model)
        return scenes.marks(
            writes={"pick": f"{NAME}/pick"},
            topics=[TOPIC],
            context={"root": str(shown.project.root), "model": shown.name},
        )

    def names(self, context: Context, model: str, **_view: str) -> object:
        """Return the table of the names a formula reads ``model``'s fields by, with their units.

        Where the shown study cannot run, its note says why, and the fields are the model's own.
        """
        shown = self.model(context, model)
        columns = ("Name", "Library name", "Field", "Unit")
        notes = []
        with shown.keyed_once():
            resolved, keys, words = shown.named_fields()
            problem = shown.problem()
        if resolved is None:
            why = (
                ""
                if problem is None
                else f" {plain(problem.message, context.look, problem.case_paths)}"
            )
            notes.append(f"{CANNOT_RUN}.{why}")
        table = shown.names_table() if resolved is None else resolved.document.physics.names
        try:
            read = field_names(keys, table)
            library = field_names(keys, {})
        except DefinitionError as error:
            return scenes.table(
                "Variable names",
                columns,
                [],
                notes=[*notes, str(error)],
                topics=SCENE_TOPICS,
                leads_to=to_box(f"{NAME}/{shown.name}", NAMES, f"{NAME}:names", "Go to the names"),
            )
        rows = [
            (
                _components(read[key], keys[key]),
                _components(library[key], keys[key]),
                words.get(key, key),
                _unit(key),
            )
            for key in keys
        ]
        if not rows:
            notes.append("No field is listed.")
        return scenes.table(
            "Variable names",
            columns,
            rows,
            notes=notes,
            topics=SCENE_TOPICS,
            leads_to=None if rows else _waits(shown, context.look),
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
        over, a parameter set added to the project's inputs.
        """
        project = project_of(context, root)
        _tool(tool)
        model = self.model(context, item)
        with refused(project, context.look, field):
            if action is not None:
                self._act(context, model, action)
            elif field is None:
                raise InvalidValueError("A write of a form names a field or an action.")
            elif file is not None:
                self._take(context, model, field, file)
            else:
                self._write(context, model, field, None if reset else value, reset=reset)
        return True

    def pick(self, context: Context, root: str, model: str, id: str | None = None) -> object:
        """Pick the part ``id`` on ``model``'s map, or none; the one picked again unpicks.

        ``id`` is a boundary's role or ``solid:<name>``; one that names neither, as a click on the
        electrolyte sends, picks none. A pick of a part that has a value answers
        ``{item, field}``, the field the map then shows; any other answers None.
        """
        project_of(context, root)
        shown = self.model(context, model)
        picked = self._pick(context, shown, id)
        field = None if picked is None else _picked_field(shown, picked)
        return None if field is None else {"item": f"{NAME}/{shown.name}", "field": field}

    def _pick(self, context: Context, model: PhysicsModel, part: str | None) -> str | None:
        key = self._key(context, model)
        solid = (part or "").removeprefix(SOLID_PICK)
        known = part in BOUNDARY_VOCABULARY or (
            part is not None and part.startswith(SOLID_PICK) and solid in model.solids()
        )
        with self.lock:
            if not known or self.picked.get(key) == part:
                self.picked.pop(key, None)
            else:
                self.picked[key] = str(part)
            picked = self.picked.get(key)
        context.changed(TOPIC)
        return picked

    def _act(self, context: Context, model: PhysicsModel, action: str) -> None:
        verb, _, what = action.partition(":")
        if verb == "undo":
            refused = model.undo()
            file_changed(context, TOPIC)
            if refused:
                raise InvalidValueError("; ".join(refused))
        elif verb == "dismiss":
            model.forget()
            context.changed(TOPIC)
        elif verb == "pick" and what:
            self._pick(context, model, what)
        elif verb == "remove" and what:
            self._rename(context, model, what, "")
        elif verb == "unexpose" and what:
            self.exposing.unexpose(model, what)
            file_changed(context, TOPIC)
        elif verb == "terms" and what == "all":
            _write_terms(model, None, reset=False)
            model.dismiss()
            file_changed(context, TOPIC)
        elif verb == "clone" and not what:
            self._clone(context, model)
            model.dismiss()
            file_changed(context, TOPIC)
        elif verb == "preset" and what in PRESETS:
            self._preset(context, model, what)
            model.dismiss()
            file_changed(context, TOPIC)
        else:
            raise InvalidValueError(f"Physics' forms have no action {action}.")

    def _write(
        self, context: Context, model: PhysicsModel, field: str, value: object, *, reset: bool
    ) -> None:
        if field in (SHOWN_IN, MESH):
            self._show(context, model, field, value)
            return
        if field == EXPOSE:
            self.exposing.expose(model, value)
        elif field.startswith("exposed:"):
            self.exposing.write(model, field, value, context.look)
        elif field == MODEL:
            model.choose(str(default(MODEL) if value is None else value))
        elif field == TERMS_PATH:
            _write_terms(model, value, reset=reset)
        elif field in ORDERS:
            self._orders(model, field, value)
        elif field.startswith(f"{PERMITTIVITIES}."):
            self._material(model, field.removeprefix(f"{PERMITTIVITIES}."), value)
        elif field.startswith(f"{NAMES}."):
            self._rename(context, model, field.removeprefix(f"{NAMES}."), value or "")
            return
        elif field in (PARAMETERS, SET_FILE, SET_TEXT):
            self._set_write(context, model, field, value)
        elif field in _paths():
            # An unset correction that the model reads is off, so its reset still writes.
            settable = field in VALIDATED_CORRECTIONS and not model.unread(field)
            if value is None and model.own(field) is None and not settable:
                return
            write_value(
                model.project, "physics", model.name, field, typed(field, value, context.look)
            )
        else:
            raise InvalidValueError(f"Physics' forms have no field {field}.")
        model.dismiss()
        file_changed(context, TOPIC)

    def _show(self, context: Context, model: PhysicsModel, field: str, value: object) -> None:
        # What the calling tab shows of the model, which no file holds.
        key = self._key(context, model)
        studies = model.project.items("study")
        with self.lock:
            if field == MESH:
                self.meshed.discard(key)
                if value:
                    self.meshed.add(key)
            elif isinstance(value, str) and value in studies:
                self.shown_in[key] = value
            elif value is None:
                self.shown_in.pop(key, None)
            else:
                raise InvalidValueError(f"The project has no study {value}.")
        context.changed(TOPIC)

    # -- the parameter set -------------------------------------------------------------------

    def _set_write(self, context: Context, model: PhysicsModel, field: str, value: object) -> None:
        if field == PARAMETERS:
            self._choose_set(model, None if value is None else str(value))
        elif field == SET_FILE:
            if not isinstance(value, str) or not value:
                raise InvalidValueError("Choose a parameter set's file.")
            self._add_set(model, Path(value).expanduser())
        else:
            self._save_text(context, model, value)

    def _choose_set(self, model: PhysicsModel, chosen: str | None) -> None:
        # Each correction that named the earlier set moves with it in the same write, so that
        # the base values and the fits are read from one file.
        earlier = str(model.shown(PARAMETERS))
        target = chosen or str(_followed(model, PARAMETERS) or default(PARAMETERS))
        values: dict[str, Any] = {}
        resets = [PARAMETERS] if chosen is None and model.own(PARAMETERS) is not None else []
        if chosen is not None:
            values[PARAMETERS] = chosen
        if target != earlier:
            for name in CORRECTED:
                path = f"{CORRECTIONS}.{name}.model"
                if model.own(path) == earlier:
                    values[path] = target
        if values or resets:
            model.project.models.set_values("physics", model.name, values, resets=resets)

    def _take(self, context: Context, model: PhysicsModel, field: str, file: object) -> None:
        if field != SET_FILE:
            raise InvalidValueError("Physics' forms take a file only as a parameter set.")
        if not isinstance(file, Upload):
            raise InvalidValueError(
                "A file from this computer is sent as a part of the write, not as a value."
            )
        with tempfile.TemporaryDirectory(prefix="nanopnp-upload-") as folder:
            self._add_set(model, file.save(Path(folder) / file.name))
        model.dismiss()
        file_changed(context, TOPIC)

    def _add_set(self, model: PhysicsModel, source: Path) -> None:
        # A file that is no parameter set is refused before it is copied into the inputs.
        if source.suffix != ".yaml":
            raise InvalidValueError(f"{source.name} is not a parameter set. Choose a .yaml file.")
        _read_set(_set_text(source), source.name)
        copied = model.project.inputs.add(source)
        self._choose_set(model, model.project.inputs.path_for("physics", copied))

    def _clone(self, context: Context, model: PhysicsModel) -> None:
        source = correction_source(model.parameter_set())
        folder = model.project.root / INPUTS_FOLDER
        stem = f"{source.stem}-copy"
        count = 1
        while (folder / f"{stem}.yaml").exists():
            count += 1
            stem = f"{source.stem}-copy-{count}"
        text = _set_text(source)
        # The copy names itself; every other byte, its comments with them, is the set's.
        named = f"name: {stem}"
        cloned = re.sub(r"^name: [^\r\n]*", lambda _: named, text, count=1, flags=re.MULTILINE)
        _read_set(cloned, f"{INPUTS_FOLDER}/{stem}.yaml")
        folder.mkdir(parents=True, exist_ok=True)
        target = folder / f"{stem}.yaml"
        atomic_write_bytes(target, cloned.encode("utf-8"))
        context.named(f"Duplicate parameter set {source.stem}")
        self._choose_set(model, model.project.inputs.path_for("physics", target))

    def _save_text(self, context: Context, model: PhysicsModel, value: object) -> None:
        own = model.own_set()
        if own is None:
            raise InvalidValueError(
                "The project does not own this parameter set. Duplicate it to edit its text."
            )
        if not isinstance(value, str):
            raise InvalidValueError("A parameter set's text is a text.")
        _read_set(value, f"{INPUTS_FOLDER}/{own.name}")
        written = value.encode("utf-8")
        if own.read_bytes() == written:
            return
        atomic_write_bytes(own, written)
        context.named(f"Text of parameter set {own.stem}")
        model.dismiss()
        file_changed(context, TOPIC)

    def _preset(self, context: Context, model: PhysicsModel, preset: str) -> None:
        reason = _presets_held(model)
        if reason is not None:
            raise InvalidValueError(reason)
        chosen = str(model.shown(PARAMETERS))
        values: dict[str, Any] = {}
        defaults: list[str] = []

        def put(path: str, value: object) -> None:
            # A value equal to its default is removed rather than written, but in a fork, which
            # would then read its source's.
            if value == default(path):
                if model.own(path) is not None:
                    defaults.append(path)
            elif model.own(path) != value:
                values[path] = value

        for name in CORRECTED:
            base = f"{CORRECTIONS}.{name}"
            if model.unread(f"{base}.model"):
                continue
            put(f"{base}.model", chosen if preset == "all" else "none")
            if preset == "all":
                put(f"{base}.concentration", True)
                put(f"{base}.wall", True)
        if not model.unread(STERIC[0]):
            put(STERIC[0], VALIDATED_STERIC_MODEL if preset == "all" else NO_STERIC_MODEL)
        context.named(f"{PRESETS[preset]} in {model.name}")
        if values or defaults:
            model.project.models.set_values("physics", model.name, values, defaults=defaults)

    def _orders(self, model: PhysicsModel, field: str, value: object) -> None:
        # The two orders are equal or the study refuses them: the other follows, once written.
        models = model.project.models
        if value is None:
            held = [each for each in ORDERS if model.own(each) is not None]
            if held:
                models.set_values("physics", model.name, {}, resets=held)
            return
        models.set_value("physics", model.name, field, str(value))
        other = ORDERS[1 - ORDERS.index(field)]
        if model.shown(field) == value and model.shown(other) != value:
            models.set_value("physics", model.name, other, str(value))

    def _material(self, model: PhysicsModel, solid: str, value: object) -> None:
        held = model.own(PERMITTIVITIES)
        mapping = dict(held) if isinstance(held, dict) else {}
        if isinstance(value, str):
            # A number box sends the text typed.
            value = number_typed(value, f"{PERMITTIVITIES}.{solid}")
        if isinstance(value, int | float) and not isinstance(value, bool):
            mapping[solid] = float(value)
        elif value is None:
            if solid not in mapping:
                return
            own = mapping.pop(solid)
            given = _table(_followed(model, PERMITTIVITIES)).get(solid)
            if given is not None and given != own:
                mapping[solid] = given
        else:
            raise InvalidValueError(
                f"The permittivity of the {solid} is a number, not {text_of(value)}."
            )
        _write_table(model, PERMITTIVITIES, mapping)

    def _rename(self, context: Context, model: PhysicsModel, library: str, name: object) -> None:
        if not isinstance(name, str):
            raise InvalidValueError(f"A field's name is a word, not {text_of(name)}.")
        table = model.names_table()
        given = _table(_followed(model, NAMES)).get(library)
        own = table.get(library)
        table[library] = name.strip() or (str(given) if given is not None and given != own else "")
        kept = {key: value for key, value in table.items() if value and value != key}
        if not kept and model.own(NAMES) is None:
            return
        _write_table(model, NAMES, kept)
        model.dismiss()
        file_changed(context, TOPIC)

    def reads(self) -> dict[str, Handler]:
        """Return the reads by the names the page calls them by."""
        return {
            "tools": self.tools,
            "pane": self.pane,
            "equations": self.equations,
            "electrolyte": self.electrolyte,
            "conditions": self.conditions,
            "marks": self.marks,
            "names": self.names,
            "exposed": self.exposed,
        }

    def writes(self) -> dict[str, Handler]:
        """Return the writes by the names the page calls them by."""
        return {"set": self.set, "pick": self.pick}
