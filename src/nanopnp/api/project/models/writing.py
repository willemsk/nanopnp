"""The writes of a model's file, each checked with the forks that follow it."""

from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping, Sequence
from functools import partial
from pathlib import Path
from typing import Any

import yaml
from pydantic_core import to_jsonable_python

from nanopnp.api.project.folder import (
    ProjectError,
    ProjectFolder,
    _body,
    _changing,
    _copied,
    _corrected,
    _delete,
    _holds,
    _linked,
    _text,
)
from nanopnp.api.project.models.helpers import (
    _check_fields,
    _check_leaf,
    _exposes,
    _listed,
    _named_for,
    _own_layer,
    _replaced,
    _same_as_source,
    _validated,
    _without_header,
)
from nanopnp.api.project.models.read import _ModelRead
from nanopnp.api.project.models.records import SentBack, _Naming
from nanopnp.api.project.runs import ProjectRuns
from nanopnp.api.project.studies import ProjectStudies
from nanopnp.api.project.window import without_views
from nanopnp.io.case import CaseValidationError, FieldValue
from nanopnp.io.case_paths import schema_default
from nanopnp.io.models import (
    EXPOSED,
    HEADER_KEYS,
    SCHEMAS,
    VARIANT_PATH,
    ModelKind,
    _holder,
    _put,
    _value_in,
    exposed_values,
    leaves,
    merge_layers,
    owner_of,
    read_model_file,
    refuse_earlier_model,
)
from nanopnp.io.project import item_reference
from nanopnp.io.store import _flush, atomic_write_bytes

_SOURCE, _CHAINS = "structure.source.path", "structure.source.chains"


class _ModelWriting:
    def __init__(self, folder: ProjectFolder, reads: _ModelRead) -> None:
        self._folder = folder
        self._reads = reads

    def set_value(self, kind: ModelKind, name: str, path: str, value: FieldValue) -> None:
        self.set_values(kind, name, {path: value})

    @_changing
    def set_values(
        self,
        kind: ModelKind,
        name: str,
        values: Mapping[str, FieldValue],
        *,
        defaults: Iterable[str] = (),
        resets: Iterable[str] = (),
    ) -> None:
        defaults, resets = tuple(defaults), tuple(resets)
        body = self._edited(kind, name, values, defaults=defaults, resets=resets)
        self._checked_write(kind, name, body, edited=(*values, *defaults, *resets))

    @_changing
    def name_structure(
        self, name: str, values: Mapping[str, FieldValue], renamed: Callable[[str], str]
    ) -> None:
        kind: ModelKind = "molecular"
        body = self._edited(kind, name, values)
        self._check_forks(kind, name, body)
        staged: list[tuple[Path, Path]] = []
        try:
            staged.append(self._staged(kind, name, body, edited=tuple(values)))
            for variant, own in self._linked_to(kind, name):
                chains = _value_in(own, _CHAINS)
                if _value_in(own, _SOURCE) is not None or not isinstance(chains, str):
                    continue
                here = renamed(chains)
                if here != chains:
                    _put(own, _CHAINS, here)
                    # It selects the atoms it did, over the file not yet named: it is not read.
                    staged.append(self._staged(kind, variant, own, check=False))
            _replaced(staged)
        finally:
            for ready, _ in staged:
                ready.unlink(missing_ok=True)
        self._folder.add_to_index(kind, name)

    def _linked_to(self, kind: ModelKind, name: str) -> list[tuple[str, dict[str, Any]]]:
        # Each linked variant of a model, by name, with its own file's body; one refused included.
        folder = self._folder
        place = folder.path(kind, name).resolve()
        found = []
        for each in folder.names(kind):
            try:
                body = _body(folder.path(kind, each))
                if _linked(body) and (
                    folder.resolved(kind, str(body["variant_of"].get("model"))) == place
                ):
                    found.append((each, body))
            except (ProjectError, OSError):
                continue
        return found

    def _edited(
        self,
        kind: ModelKind,
        name: str,
        values: Mapping[str, FieldValue],
        body: dict[str, Any] | None = None,
        defaults: Iterable[str] = (),
        resets: Iterable[str] = (),
    ) -> dict[str, Any]:
        # The model's file, or ``body`` in its place, with the values set and nothing written. A
        # linked variant keeps no value equal to its source's.
        if body is None:
            body = _body(self._folder.path(kind, name))
        resets = tuple(resets)
        defaults = (*defaults, *resets)
        for path in (*values, *defaults):
            if owner_of(path) != kind:
                raise ProjectError(
                    f"{path} belongs to {_holder(owner_of(path))}, not to the {kind} model "
                    f"{name!r}.",
                    case_paths=(path,),
                )
        own = {path for path in defaults if _delete(body, path)}
        _check_fields(path for path in defaults if path not in own)
        for path, value in values.items():
            if value is None:
                if not _delete(body, path):
                    raise ProjectError(f"{kind} {name!r} sets no {path}.", case_paths=(path,))
            else:
                _put(body, path, _copied(value))
        if _linked(body):
            beside = self._folder.path(kind, name).parent
            source = read_model_file(kind, beside / body["variant_of"]["model"], rebase=False).body
            self._cover(kind, name, body, source, values)
            validated = _validated(kind, merge_layers([source, _without_header(body)]), resets)
            for path in defaults:
                if path in resets and path in own:
                    continue
                if path in validated:
                    _put(body, path, validated[path])
                elif _holds(source, path):
                    self._put_default(kind, name, body, path, own)
            for leaf, value in list(leaves(body)):
                if any(
                    leaf == path or leaf.startswith(f"{path}.") for path in (*values, *defaults)
                ) and _same_as_source(source, leaf, value):
                    _delete(body, leaf)
        else:
            for path, value in _validated(kind, body, resets).items():
                _put(body, path, value)
        return body

    def _put_default(
        self, kind: ModelKind, name: str, body: dict[str, Any], path: str, own: set[str]
    ) -> None:
        # A fork holds the default of a value that its source sets, else it would read that one.
        has_default, default = schema_default(path)
        if has_default:
            _put(body, path, to_jsonable_python(default))
        elif path not in own:
            raise ProjectError(
                f"{kind} {name!r} reads {path} from its source, "
                f"{Path(body['variant_of']['model']).stem}, and the value has no default. "
                "Set it here, or change it in the source.",
                case_paths=(path,),
            )

    def _cover(
        self,
        kind: ModelKind,
        name: str,
        body: dict[str, Any],
        source: Mapping[str, Any],
        values: Mapping[str, FieldValue],
    ) -> None:
        # A fork merges a block key by key, so a value of the source that a block set whole leaves
        # out is written at its default; else the fork would read the source's.
        blocks = [path for path, value in values.items() if isinstance(value, Mapping)]
        for leaf, value in leaves(source):
            if value is None or _holds(body, leaf):
                continue
            if not any(leaf.startswith(f"{path}.") for path in blocks):
                continue
            has_default, default = schema_default(leaf)
            if not has_default:
                raise ProjectError(
                    f"{kind} {name!r} reads {leaf} from its source, and the value has no default "
                    "to leave it out by. Set it, or save the model as a full copy.",
                    case_paths=(leaf,),
                )
            _put(body, leaf, to_jsonable_python(default))

    @_changing
    def set_exposed(
        self,
        kind: ModelKind,
        name: str,
        path: str,
        on: bool,
        *,
        label: str | None = None,
        span: tuple[float | None, float | None] | None = None,
    ) -> None:
        location = self._folder.path(kind, name)
        body = _body(location)
        listed = _listed(location, body)
        if not isinstance(listed, list):
            listed = [{"name": label, "path": default} for label, default in EXPOSED[kind]]
        kept = [entry for entry in listed if not _exposes(entry, path)]
        if on:
            entry: dict[str, Any] = {"name": label or path.rsplit(".", 1)[-1], "path": path}
            if span is not None:
                entry["range"] = list(span)
            if any(
                isinstance(other, dict) and other.get("name") == entry["name"] for other in kept
            ):
                raise ProjectError(
                    f"{kind} {name!r} already exposes a value named {entry['name']!r}. Rename "
                    f"it before you expose {path} under that name.",
                    case_paths=(path,),
                )
            at = next((k for k, other in enumerate(listed) if _exposes(other, path)), len(kept))
            kept.insert(at, entry)
        head: dict[str, Any] = {key: body[key] for key in ("schema", "name") if key in body}
        rest = {key: item for key, item in body.items() if key not in (*head, "exposes")}
        self._checked_write(kind, name, {**head, "exposes": kept, **rest})

    @_changing
    def save_variant(
        self,
        parent: str,
        name: str,
        edits: list[dict[str, Any]],
        *,
        copy: bool = False,
    ) -> Path:
        values = {VARIANT_PATH: edits}
        if copy:
            link = {"model": f"{parent}.yaml", "linked": False}
            return self._copy("molecular", parent, name, values, {"variant_of": link})
        return self.fork("molecular", parent, name, values)

    @_changing
    def fork(
        self,
        kind: ModelKind,
        source: str,
        name: str,
        values: Mapping[str, FieldValue] | None = None,
    ) -> Path:
        folder = self._folder
        folder.free_name(kind, name)
        self._reads._held(kind, source)
        body: dict[str, Any] = {"schema": SCHEMAS[kind], "name": name}
        held = _body(folder.path(kind, source))
        if _linked(held):
            own = _without_header(held)
            if "exposes" in held:
                body["exposes"] = held["exposes"]
            body["variant_of"] = {"model": held["variant_of"]["model"], "linked": True}
            body.update(own)
        else:
            body["variant_of"] = {"model": f"{source}.yaml", "linked": True}
        return self._checked_write(kind, name, self._edited(kind, name, values or {}, body))

    @_changing
    def fork_for_study(self, study: str, kind: ModelKind, name: str) -> Path:
        folder = self._folder
        if study not in folder.names("study"):
            raise ProjectError(f"The project holds no study {study!r}.")
        named = _body(folder.path("study", study)).get("models")
        value = named.get(kind) if isinstance(named, dict) else None
        location = folder.resolved("study", value) if isinstance(value, str) else None
        source = next(
            (held for held in folder.names(kind) if folder.path(kind, held).resolve() == location),
            None,
        )
        if source is None:
            raise ProjectError(f"The study {study} names no {kind} model of the project.")
        written = self.fork(kind, source, name)
        try:
            ProjectStudies(folder).set_value(study, f"models.{kind}", name)
        except Exception:
            # The change under way puts its index back itself.
            written.unlink(missing_ok=True)
            raise
        return written

    @_changing
    def send_back(self, kind: ModelKind, name: str, *, check: bool = False) -> SentBack:
        self._reads._held(kind, name)
        folder = self._folder
        location = folder.path(kind, name)
        body = _body(location)
        if not _linked(body):
            raise ProjectError(
                f"{kind} {name!r} is no linked copy. Only a linked copy sends its values back."
            )
        # Refuses a fork whose source is gone or is itself a fork, and any value the source would
        # be refused with: once they are sent, the source holds every value the fork reads now.
        self._check_file(kind, name, location, location)
        source = Path(body["variant_of"]["model"]).stem
        beside = folder.path(kind, source)
        own = _without_header(body)
        if not own:
            return SentBack()
        held = _body(beside)
        merged = {**held, **merge_layers([_without_header(held), own])}
        exposed_values(kind, merged, str(beside))
        self._check_forks(kind, source, merged)
        namings = self._reads._namings((kind,))
        forks = self._reads._users(namings, kind, source).forks
        after = self._reads._layers_over(kind, source, _own_layer(merged, beside), forks)
        changed = [
            other
            for (_, other), layer in after.items()
            if read_model_file(kind, folder.path(kind, other)).body != layer
        ]
        studies: set[str] = set()
        for other in changed:
            users = self._reads._users(namings, kind, other)
            studies.update(users.studies, users.sweeps)
        sent = SentBack(
            tuple((path, _value_in(held, path), value) for path, value in leaves(own)),
            tuple(study for study in folder.names("study") if study in studies),
            ProjectRuns(folder)._reached(kind, changed, after),
        )
        if not check:
            emptied = {key: value for key, value in body.items() if key in HEADER_KEYS}
            staged: list[tuple[Path, Path]] = []
            try:
                staged.append(self._staged(kind, source, merged))
                # The fork reads as it did, but over the source not yet replaced, so it is not read.
                staged.append(self._staged(kind, name, emptied, check=False))
                # The source first: a stop between the two leaves the fork's values in both files,
                # and every study reading what it is to read.
                for ready, place in staged:
                    ready.replace(place)
            finally:
                for ready, _ in staged:
                    ready.unlink(missing_ok=True)
        return sent

    @_changing
    def derive(
        self,
        kind: ModelKind,
        parent: str,
        name: str,
        values: Mapping[str, FieldValue | None],
    ) -> Path:
        return self._copy(kind, parent, name, values, {})

    def _copy(
        self,
        kind: ModelKind,
        parent: str,
        name: str,
        values: Mapping[str, FieldValue | None],
        header: Mapping[str, Any],
    ) -> Path:
        folder = self._folder
        folder.free_name(kind, name)
        if parent not in folder.names(kind):
            raise ProjectError(f"The project holds no {kind} {parent!r}.")
        for path in values:
            if owner_of(path) != kind:
                raise ProjectError(
                    f"{path} belongs to {_holder(owner_of(path))}, not to a {kind} model.",
                    case_paths=(path,),
                )
        location = folder.path(kind, parent)
        body: dict[str, Any] = {"schema": SCHEMAS[kind], "name": name}
        exposes = _listed(location, _body(location))
        if exposes is not None:
            body["exposes"] = exposes
        body.update(header)
        body.update(_copied(read_model_file(kind, location, rebase=False).body))
        for path, value in values.items():
            if value is None:
                _delete(body, path)
            else:
                _put(body, path, _copied(value))
        return self._checked_write(kind, name, body)

    def _remove(self, listed: Sequence[tuple[ModelKind, str]], namings: Sequence[_Naming]) -> None:
        # The models' files, index entries and every name of them the project keeps, in one write
        # of the project file. Nothing listed may still be in use.
        folder = self._folder
        file = folder.file
        targets = {folder.path(kind, name).resolve() for kind, name in listed}
        for naming in namings:
            if naming.role == "copy" and naming.target in targets:
                if naming.location.resolve() in targets:
                    continue
                del naming.body["variant_of"]
                atomic_write_bytes(naming.location, _text(naming.body).encode("utf-8"))
        for kind, name in listed:
            folder.names(kind).remove(name)
            if kind == "continuum":
                file.built_with.pop(name, None)
            if kind == "molecular":
                file.layers.pop(name, None)
            reference = item_reference(kind, name)
            file.open[:] = [entry for entry in file.open if entry != reference]
            if file.current == reference:
                file.current = None
            file.workspace = without_views(file.workspace, reference)
        for kind, name in listed:
            folder.gone(folder.path(kind, name))

    def _checked_write(
        self, kind: ModelKind, name: str, body: Mapping[str, Any], *, edited: tuple[str, ...] = ()
    ) -> Path:
        self._check_forks(kind, name, body)
        staged, location = self._staged(kind, name, body, edited=edited)
        try:
            staged.replace(location)
        finally:
            staged.unlink(missing_ok=True)
        self._folder.add_to_index(kind, name)
        return location

    def _check_forks(self, kind: ModelKind, name: str, body: Mapping[str, Any]) -> None:
        # A fork reads its source's exposed list, or its own over the source's values, so an edit of
        # the source may leave one refused; it is refused here, naming the fork. A fork refused
        # already is no reason to refuse the edit that may repair it.
        folder = self._folder
        place = folder.path(kind, name).resolve()
        for fork in folder.names(kind):
            location = folder.path(kind, fork)
            try:
                held = _body(location)
                if not _linked(held) or (
                    folder.resolved(kind, str(held["variant_of"].get("model"))) != place
                ):
                    continue
                read_model_file(kind, location, rebase=False)
            except (ProjectError, CaseValidationError, OSError, ValueError, yaml.YAMLError):
                continue
            merged = merge_layers([_without_header(body), _without_header(held)])
            listed = held if isinstance(held.get("exposes"), list) else body
            if listed.get("exposes") is not None:
                merged["exposes"] = listed["exposes"]
            try:
                exposed_values(kind, merged, str(location))
            except CaseValidationError as error:
                raise CaseValidationError(
                    f"The linked copy {fork} of {kind} model {name!r} cannot be read "
                    f"after this edit. {error.message}",
                    case_paths=error.case_paths,
                    file=str(location),
                ) from None

    def _check_file(self, kind: ModelKind, name: str, file: Path, location: Path) -> None:
        # Refuses a file, staged for ``location`` or in its place, that does not read as a model
        # or, for a kind built alone, as a case.
        body = read_model_file(kind, file, rebase=False).body
        # A continuum model is checked by its values alone: its build reads a molecular model,
        # whose own refusal is no reason to refuse this edit.
        if kind == "molecular":
            self._reads._build_case(kind, name, file)
        else:
            for path, value in leaves(body):
                _check_leaf(path, value, location)

    def _staged(
        self,
        kind: ModelKind,
        name: str,
        body: Mapping[str, Any],
        *,
        check: bool = True,
        edited: tuple[str, ...] = (),
    ) -> tuple[Path, Path]:
        # Written beside the item, where a linked variant finds its parent, and kept only where it
        # reads as a model and, for a kind built alone, as a case, or where the paths ``edited``
        # put right one refused value of several. Returns it and its place.
        location = self._folder.path(kind, name)
        if location.is_file():
            refuse_earlier_model(kind, _body(location), str(location))
        location.parent.mkdir(parents=True, exist_ok=True)
        staged = location.with_name(f".{location.name}.staged")
        staged.write_bytes(_text(body).encode("utf-8"))
        try:
            if check:
                try:
                    self._check_file(kind, name, staged, location)
                except CaseValidationError as error:
                    held = partial(self._check_file, kind, name, location, location)
                    if not _corrected(edited, held, error):
                        raise _named_for(error, staged, location) from None
            _flush(staged)
        except BaseException:
            staged.unlink(missing_ok=True)
            raise
        return staged, location
