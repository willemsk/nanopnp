"""The writes of Molecular's forms, and what the tab picks and shows."""

from __future__ import annotations

import tempfile
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal

from nanopnp.charge.pqr import parse_pqr
from nanopnp.core.errors import InvalidValueError
from nanopnp.gui.web.builds import BUILDS
from nanopnp.gui.web.fields import FIELDS, value_in
from nanopnp.gui.web.layers import acted, written
from nanopnp.gui.web.molecular import (
    EDIT_KINDS,
    EDIT_STATES,
    MolecularModel,
    draft,
    placed_in_membrane,
    save_prepared,
)
from nanopnp.gui.web.molview import COLOURINGS, frame_count, residues
from nanopnp.gui.workbench.held import making
from nanopnp.gui.workbench.interface import Upload
from nanopnp.gui.workbench.suites.molecular.form import (
    FETCH_ASSEMBLY,
    FETCH_ID,
    FETCH_SETTING,
    FETCH_SOURCE,
    FETCH_SOURCES,
    FETCH_UNTYPED,
    GROUPED_HELD,
    NO_STRUCTURE,
    PQR_HELD,
    SETTING,
    TRAJECTORY,
)
from nanopnp.gui.workbench.suites.molecular.read import BACKGROUNDS, CHARGES, TOPIC, _MolecularRead
from nanopnp.gui.workbench.suites.molecular.scenes import LAYERS_TOPIC
from nanopnp.gui.workbench.suites.molecular.words import (
    CHAINS,
    NAME,
    SOURCE,
    _choices,
    _empty_model,
    _float,
    _found,
    _is_pqr,
    _moved,
    _name_file,
    _named,
    _tool,
    label_of_field,
)
from nanopnp.gui.workbench.suites.served import (
    EXPOSE,
    end_build,
    file_changed,
    project_of,
    refused,
    start_build,
    typed,
)
from nanopnp.io.project import INPUTS_FOLDER
from nanopnp.structure.fetch import fetched_name
from nanopnp.structure.orient import chain_group

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.gui.web.screens import Tool
    from nanopnp.gui.workbench.interface import Context
    from nanopnp.gui.workbench.opened import Opened
    from nanopnp.gui.workbench.suites.molecular.side import MolecularSide
    from nanopnp.io.project import Layer

POINT_GROUP = "structure.symmetry.point_group"
PQR_PATH = "inputs.pqr.path"
PQR_FORMAT = "inputs.pqr.format"
FETCH_OFF = "Fetching by PDB ID is off. Switch on Fetch structures by PDB ID in Settings, Network."
LOOKS: dict[str, tuple[str, ...]] = {
    "look.colour": tuple(COLOURINGS),
    "look.background": (SETTING, *BACKGROUNDS),
    "look.charges": (SETTING, *CHARGES),
}
"""The look's choices, by field."""


class _MolecularWrites:
    def __init__(self, opened: Opened, side: MolecularSide, read: _MolecularRead) -> None:
        self.opened = opened
        self._side = side
        self._read = read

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
        """Set ``field``, reset it, take a ``file`` or run ``action``, in ``tool``'s form."""
        project = project_of(context, root)
        found = _tool(tool)
        model = self._read.model(context, item)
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
        model = self._read.model(context, item)
        # The view's picks name every chain's copy while Charge edit is the tool shown.
        look = self._read.look(model)
        if look.get("tool") != found.id:
            self._read._set_look(model, tool=found.id)
            if found.id == "edit" and look["picked"]:
                # Charge edit shown takes the residue picked elsewhere as its edit's.
                with model.keyed_once():
                    self._read._as_edit(model, str(look["picked"][0]))
            context.changed(TOPIC)
        return True

    def switch(self, context: Context, root: str, model: str, id: str, on: bool) -> object:
        """Press a switch of the molecule's strip: ``cut`` cuts the front half away."""
        project_of(context, root)
        if id != "cut":
            raise InvalidValueError(f"The molecule has no switch {id}.")
        self._read._set_look(self._read.model(context, model), clip=bool(on))
        context.changed(TOPIC)
        return bool(on)

    def frame(self, context: Context, root: str, model: str, key: str | None = None) -> object:
        """Show the frame ``key``, counted from 1, that a point of *Frames' RMSD* names."""
        project_of(context, root)
        shown = self._read.model(context, model)
        with shown.keyed_once():
            count = frame_count(shown)
        number = _float(key, "Frame shown")
        if not (number.is_integer() and 1 <= number <= count):
            raise InvalidValueError(
                f"Frame shown is a whole number, 1 ≤ frame ≤ {count}, not {key}."
            )
        self._read._set_look(shown, frame=int(number) - 1)
        context.changed(TOPIC)
        return {"said": f"Frame shown: {int(number)}."}

    def pick(self, context: Context, root: str, model: str, key: str | None = None) -> object:
        """Pick the residue ``key``, or none; the one picked again unpicks."""
        project_of(context, root)
        shown = self._read.model(context, model)
        look = self._read.look(shown)
        picked = [] if key is None or [key] == look["picked"] else [str(key)]
        # A pick in the molecule or the table replaces the residue typed, which names another.
        self._read._set_look(shown, find="")
        self._read._picked(context, shown, picked)
        return picked[0] if picked else None

    def _act(self, context: Context, model: MolecularModel, tool: Tool, action: str) -> object:
        verb, _, what = action.partition(":")
        stage = BUILDS.get(tool.id, (None, "", ""))[0]
        if verb == "build" and stage is not None:
            self._build(context, model, stage)
        elif verb in ("cancel", "dismiss"):
            end_build(context, model, verb, TOPIC)
        elif verb == "dismiss-warning" and what:
            with self._side.lock:
                self._side.dismissed.setdefault(self._read._key(model), set()).add(what)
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
            self._read.exposing.unexpose(model, what)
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
        start_build(context, model, stage, held, TOPIC)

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
        held = model.kept_chains()
        if "+" in held:
            raise InvalidValueError(GROUPED_HELD, case_paths=(CHAINS,))
        named = [] if held == "all" else [c.strip() for c in held.split(",")]
        found = model.chains()
        chosen = [c for c in named if c] if named else list(found)
        chosen = [c for c in chosen if c != chain] if chain in chosen else [*chosen, chain]
        if not chosen:
            raise InvalidValueError("Keep at least one chain.")
        # ``all`` is the chains that the model's own file holds. Where a prepared one lacks some,
        # they are named, and a build refuses them until the structure is prepared again.
        whole = set(chosen) == set(found) and model.prepared_chains() is None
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
        held = self._read.edit(model)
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
        held = self._read.edit(model)
        name = str(held["name"] or "").strip()
        with making(self.opened, model.project):
            model.project.models.save_variant(model.name, name, staged, copy=bool(held["copy"]))
        model.stage([])
        with self._side.lock:
            self._side.edits.pop(self._read._key(model), None)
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
        look = self._read.look(model)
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
            self._read.exposing.expose(model, value)
        elif field.startswith("exposed:"):
            self._read.exposing.write(model, field, value, context.look)
        elif field == TRAJECTORY and field in tool.fields and value is not None:
            _named(model, field, Path(str(value)).name)
            self._writable(model)
            self._trajectory(context, model, model.project.inputs.add(str(value)))
            return
        elif field in tool.fields:
            self._writable(model)
            if value is None and value_in(model.written(), field) is None:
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
            self._read._set_look(model, fetch="" if value is None else str(value).strip())
        elif field == FETCH_SOURCE:
            self._writable(model, source=True)
            if value not in FETCH_SOURCES:
                raise InvalidValueError(f"The source is {_choices(FETCH_SOURCES.values())}.")
            self._read._set_look(model, fetch_source=value)
        elif field == FETCH_ASSEMBLY:
            self._writable(model, source=True)
            number = None if value is None else _float(value, "The biological assembly")
            if number is not None and not (number.is_integer() and number >= 1):
                raise InvalidValueError("A biological assembly is a whole number ≥ 1.")
            self._read._set_look(model, fetch_assembly=None if number is None else int(number))
        elif field in LOOKS:
            if value is not None and value not in LOOKS[field]:
                raise InvalidValueError(
                    f"{label_of_field(field)} is one of {_choices(LOOKS[field])}."
                )
            held = None if value in (None, SETTING) else str(value)
            if name == "colour" and held is None:
                with self._side.lock:
                    self._side.looks.get(self._read._key(model), {}).pop(name, None)
            else:
                self._read._set_look(model, **{name: held})
        elif name == "frame":
            number = 1 if value is None else int(_float(value, "Frame shown"))
            self._read._set_look(model, frame=max(0, number - 1))
        elif name == "overlay":
            self._read._set_look(model, overlay=bool(value))
        elif name == "find":
            text = "" if value is None else str(value).strip()
            # A residue the structure lacks is refused before the box or the pick changes.
            found = _found(model, text) if text else None
            self._read._set_look(model, find=text)
            self._read._picked(context, model, [] if found is None else [found])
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
            self._read._set_edit(model, residue=value)
            if value is not None:
                self._read._set_look(model, picked=[named[str(value)]], find="")
        elif field == "edit.kind":
            if value not in EDIT_KINDS:
                raise InvalidValueError(f"An edit sets {_choices(EDIT_KINDS.values())}.")
            self._read._set_edit(model, kind=value, number=None)
        elif field == "edit.state":
            if value is not None and value not in EDIT_STATES:
                raise InvalidValueError(f"A state is {_choices(EDIT_STATES)}.")
            self._read._set_edit(model, state=value)
        elif field == "edit.number":
            self._read._set_edit(
                model, number=None if value is None else _float(value, "The value")
            )
        elif field == "variant.name":
            self._read._set_edit(model, name="" if value is None else str(value))
        elif field == "variant.kind":
            if value not in (None, "linked", "copy"):
                raise InvalidValueError("A variant is linked or a full copy.")
            self._read._set_edit(model, copy=value == "copy")
        else:
            raise InvalidValueError(f"Charge edit has no value {name}.")
        context.changed(TOPIC)
