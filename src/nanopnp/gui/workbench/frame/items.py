"""The writes of the project's studies and models: made, cloned, forked, renamed, deleted."""

from __future__ import annotations

import tempfile
from pathlib import Path

from nanopnp.core.errors import InvalidValueError, UnknownNameError, listed
from nanopnp.core.paths import structure_file
from nanopnp.gui.web.library import free_name, ladder_line, steps_without_ladder
from nanopnp.gui.web.tree import named_models
from nanopnp.gui.workbench.frame.views import (
    _files_changed,
    _model_item,
    _one,
    _plugin_item,
    _project,
)
from nanopnp.gui.workbench.held import disown_runs, forget_retry, making, move_model, refuse_busy
from nanopnp.gui.workbench.history import TOPIC as HISTORY
from nanopnp.gui.workbench.interface import Context, Upload
from nanopnp.gui.workbench.opened import Opened
from nanopnp.gui.workbench.suites import OWN
from nanopnp.gui.workbench.suites.molecular import FETCH_OFF, FETCH_SETTING
from nanopnp.gui.workbench.suites.served import FILE_TOPICS, refused
from nanopnp.io.models import MODEL_KINDS
from nanopnp.io.project import is_plugin_kind
from nanopnp.structure.fetch import fetch_structure

_PROJECT_TOPICS = (
    "frame:project",
    "frame:problems",
    "frame:changes",
    "frame:settings",
    "frame:store",
    HISTORY,
)

EXAMPLE_PORE = "clya-2wcd.pdb.gz"
"""The shipped structure of *Use the example pore*: one ring of the deposited ClyA pore."""

NEW_STUDY_TOOL = "study:overview"
"""The tool a study just made is shown at."""


class _FrameItems:
    def __init__(self, opened: Opened) -> None:
        self.opened = opened

    def new_study(
        self,
        context: Context,
        name: str,
        molecular: str,
        continuum: str,
        physics: str,
        root: str | None = None,
    ) -> object:
        """Create the study ``name`` over one model of each kind; answer it and its Overview."""
        current = _project(context, root)
        with refused(current, context.look):
            current.studies.new(name, molecular, continuum, physics)
        made = self._study_made(context, current.root, f"created study {name}", name)
        if steps_without_ladder(current, name):
            self.opened.bench.queue.say(ladder_line(name, physics))
        return made

    def first_study(
        self,
        context: Context,
        file: object = None,
        path: str = "",
        pdb_id: str = "",
        example: bool = False,
        root: str | None = None,
    ) -> object:
        """Make a project's first study of one structure; answer it, and its model to prepare.

        The structure is a ``file`` sent from the user's computer, the ``path`` of one on the
        workbench's, the entry of a ``pdb_id``, or with ``example`` the shipped pore.
        """
        current = _project(context, root)
        if sum(map(bool, (file, path, pdb_id.strip(), example))) != 1:
            raise InvalidValueError(
                "The first study needs one structure: a file, a PDB ID or the example pore."
            )
        if pdb_id and self.opened.settings.value(FETCH_SETTING) is not True:
            raise InvalidValueError(FETCH_OFF)
        with (
            tempfile.TemporaryDirectory(prefix="nanopnp-first-") as folder,
            refused(current, context.look),
        ):
            # Sent or fetched beside the project, so that a file refused leaves nothing in it.
            if isinstance(file, Upload):
                structure = file.save(Path(folder) / file.name)
            elif file:
                raise InvalidValueError(
                    "A file from this computer is sent as a part of the write, not as a value."
                )
            elif pdb_id:
                structure = fetch_structure(pdb_id.strip(), folder)
            else:
                structure = structure_file(EXAMPLE_PORE) if example else Path(path)
            with making(self.opened, current):
                name = current.first_study(structure)
        self._study_made(context, current.root, f"created study {name} from {structure.name}", name)
        _files_changed(context, *MODEL_KINDS, "input")
        return {"select": f"molecular/{name}", "tool": "molecular:prepare", "study": name}

    def clone_study(
        self, context: Context, study: str, name: str, root: str | None = None
    ) -> object:
        """Copy a study and its sweep into ``name``, over the same three models, with no run."""
        current = _project(context, root)
        with refused(current, context.look):
            current.studies.clone(study, name)
        line = f"duplicated study {study} as {name}"
        return self._study_made(context, current.root, line, name)

    def delete_study(
        self, context: Context, study: str, root: str | None = None, check: bool = False
    ) -> object:
        """Delete a study and its sweep's setup, refused while a run of it waits or runs.

        Its runs stay, listed as a deleted study's, until ``clear-deleted`` removes them. With
        ``check``, nothing is deleted. Either way it answers how many ``runs`` and ``sweeps`` stay.
        """
        current = _project(context, root)
        refuse_busy(self.opened.bench.queue, f"study/{study}", "delete")
        gone = current.studies.delete(study, check=check)
        kept = {"runs": len(gone.runs), "sweeps": len(gone.sweeps)}
        if check:
            return kept
        move_model(self.opened, current.root, "study", study, None)
        self._model_changed(context, f"deleted study {study}", None, "study")
        # Analysis's tree lists its runs under another name, and the store's size its runs.
        _files_changed(context, "run", "store")
        return kept

    def fork_for_study(
        self, context: Context, study: str, kind: str, name: str = "", root: str | None = None
    ) -> object:
        """Fork the model of ``kind`` a study names, and name the fork in that study alone.

        With no ``name`` the fork is named for its model and the study.
        """
        current = _project(context, root)
        model_kind = next((each for each in MODEL_KINDS if each == kind), None)
        if model_kind is None:
            raise InvalidValueError(f"{kind} is no kind of model.")
        if study not in current.items("study"):
            raise UnknownNameError(f"The project has no study {study}.")
        named = named_models(current, study).get(model_kind)
        source = kind if named is None else named.name
        wanted = name or free_name(current, model_kind, f"{source}-{study}")
        with refused(current, context.look):
            current.models.fork_for_study(study, model_kind, wanted)
        move_model(self.opened, current.root, model_kind, wanted, None)
        _files_changed(context, "study")
        line = f"copied {kind}/{source} as {wanted} for study {study}"
        return self._model_changed(context, line, f"{kind}/{wanted}", kind)

    def _study_new(self, root: Path, name: str) -> None:
        # What is held of an earlier study of the name is not the new one's.
        move_model(self.opened, root, "study", name, None)
        disown_runs(self.opened.queues_for(root), name)

    def _study_made(self, context: Context, root: Path, line: str, name: str) -> object:
        self._study_new(root, name)
        self.opened.bench.queue.say(line)
        for topic in (*_PROJECT_TOPICS, "frame:log"):
            context.changed(topic)
        _files_changed(context, "study")
        return {"select": f"study/{name}", "tool": NEW_STUDY_TOOL}

    def open_item(self, context: Context, item: str, root: str | None = None) -> object:
        """Make an item, ``<kind>/<name>``, the project's current one."""
        _project(context, root).window.open_item(item)
        context.changed("frame:project")
        return item

    def new_model(self, context: Context, kind: str, name: str, root: str | None = None) -> object:
        """Make a model of the defaults named ``name``; answer it.

        A molecular model is made empty: it names no structure until its first file is
        written. A plugin's kind, ``<plugin>:<noun>``, makes an item of its template.
        """
        current = _project(context, root)
        if is_plugin_kind(kind):
            current.plugin_items.new(kind, name)
            return self._model_changed(context, f"made {_one(kind)} {name}", f"{kind}/{name}", kind)
        made = [k.kind for _, kinds in OWN.values() for k in kinds if k.add == "app:new-model"]
        model_kind = next((each for each in MODEL_KINDS if each == kind and each in made), None)
        if model_kind is None:
            makes = listed([f"a {each}" for each in made], "or")
            raise InvalidValueError(f"The tree makes {makes} model, not a {kind} model.")
        current.models.new(model_kind, name)
        move_model(self.opened, current.root, model_kind, name, None)
        return self._model_changed(context, f"made {kind} model {name}", f"{kind}/{name}", kind)

    def clone_model(
        self, context: Context, item: str, name: str, root: str | None = None
    ) -> object:
        """Copy a model's own values, or a plugin's item, into a new one named ``name``."""
        current = _project(context, root)
        plugin_item = _plugin_item(current, item)
        if plugin_item is not None:
            current.plugin_items.clone(*plugin_item, name)
            kind = plugin_item[0]
            line = f"duplicated {item} as {name}"
            return self._model_changed(context, line, f"{kind}/{name}", kind)
        kind, parent = _model_item(current, item)
        current.models.derive(kind, parent, name, {})
        move_model(self.opened, current.root, kind, name, None)
        return self._model_changed(context, f"duplicated {item} as {name}", f"{kind}/{name}", kind)

    def rename_model(
        self, context: Context, item: str, name: str, root: str | None = None
    ) -> object:
        """Rename a model, and every name of it the project holds; answer it by its new name.

        A plugin's item is renamed with its place among the open items and the current one.
        """
        current = _project(context, root)
        plugin_item = _plugin_item(current, item)
        if plugin_item is not None:
            refuse_busy(self.opened.bench.queue, item, "rename")
            current.plugin_items.rename(*plugin_item, name)
            forget_retry(self.opened.bench.queue, item)
            self._move_plugin_held(current.root, *plugin_item, name)
            renamed = f"{plugin_item[0]}/{name}"
            return self._model_changed(
                context, f"renamed {item} to {name}", renamed, plugin_item[0]
            )
        kind, old = _model_item(current, item)
        refuse_busy(self.opened.bench.queue, item, "rename")
        current.models.rename(kind, old, name)
        move_model(self.opened, current.root, kind, old, name)
        # The studies that name the model are written with its new name.
        _files_changed(context, "study")
        return self._model_changed(context, f"renamed {item} to {name}", f"{kind}/{name}", kind)

    def delete_model(
        self, context: Context, item: str, root: str | None = None, check: bool = False
    ) -> object:
        """Delete a model that nothing in the project names, or a plugin's item.

        With ``check``, the item is refused as its deletion would be, and nothing is deleted.
        """
        current = _project(context, root)
        plugin_item = _plugin_item(current, item)
        if plugin_item is not None:
            refuse_busy(self.opened.bench.queue, item, "delete")
            if check:
                return None
            current.plugin_items.delete(*plugin_item)
            forget_retry(self.opened.bench.queue, item)
            self._move_plugin_held(current.root, *plugin_item, None)
            self._model_changed(context, f"deleted {item}", None, plugin_item[0])
            return None
        kind, name = _model_item(current, item)
        refuse_busy(self.opened.bench.queue, item, "delete")
        current.models.delete(kind, name, check=check)
        if check:
            return None
        move_model(self.opened, current.root, kind, name, None)
        self._model_changed(context, f"deleted {item}", None, kind)
        return None

    def _move_plugin_held(self, root: Path, kind: str, name: str, new: str | None) -> None:
        # What a plugin's holders hold of the item goes with its file, as a model's draft does:
        # each value keyed by its name, or by ``<name>:<more>``, moves to the new name, or goes.
        for holder in list(self.opened.holders.values()):
            if holder.kind != kind:
                continue
            held = holder.held(root)
            keys = [key for key in held if key == name or key.startswith(f"{name}:")]
            if not keys:
                continue
            moved: dict[str, object | None] = dict.fromkeys(keys)
            if new is not None:
                moved.update({f"{new}{key[len(name) :]}": held[key] for key in keys})
            holder.hold(root, moved)

    def _model_changed(self, context: Context, line: str, select: str | None, kind: str) -> object:
        self.opened.bench.queue.say(line)
        for topic in (*FILE_TOPICS, "frame:log"):
            context.changed(topic)
        _files_changed(context, "plugin" if is_plugin_kind(kind) else kind)
        return None if select is None else {"select": select}
