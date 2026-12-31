"""What uses a model, what an edit of it reaches, and its renaming and deletion."""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import replace
from pathlib import Path
from typing import Any

from nanopnp.api.project.folder import ProjectError, ProjectFolder, _changing, _linked, _text
from nanopnp.api.project.models.helpers import (
    _check_leaf,
    _own_layer,
    _read,
    _renamed,
    _used_by,
    own_outline,
)
from nanopnp.api.project.models.read import _ModelRead
from nanopnp.api.project.models.records import BuiltOn, Impact, ModelUsers
from nanopnp.api.project.models.writing import _ModelWriting
from nanopnp.api.project.runs import ProjectRuns
from nanopnp.api.project.window import without_views
from nanopnp.io.case import FieldValue
from nanopnp.io.models import MODEL_KINDS, ModelKind, merge_layers, read_model_file
from nanopnp.io.project import item_reference
from nanopnp.io.runs import RunRecord, held_record
from nanopnp.io.store import atomic_write_bytes


class _ModelUse:
    def __init__(self, folder: ProjectFolder, reads: _ModelRead, writing: _ModelWriting) -> None:
        self._folder = folder
        self._reads = reads
        self._writing = writing

    @_changing
    def rename(self, kind: ModelKind, old: str, new: str) -> Path:
        folder = self._folder
        if old not in folder.names(kind):
            raise ProjectError(f"The project holds no {kind} model {old!r}.")
        folder.free_name(kind, new)
        source = folder.path(kind, old)
        body = {key: (new if key == "name" else item) for key, item in _read(source).items()}
        followers: dict[Path, dict[str, Any]] = {}
        for naming in self._reads._naming(kind, old):
            naming.holder[naming.key] = _renamed(naming.holder[naming.key], new)
            followers[naming.location] = naming.body
        # The new file first and the old last: a stop between any two writes leaves both files,
        # which the next opening indexes, and no name of a missing one; each write is whole.
        target = folder.path(kind, new)
        # Noted before any other write: a noted rename of a model still held leads nowhere.
        folder.note_rename(kind, old, new)
        atomic_write_bytes(target, _text(body).encode("utf-8"))
        for location, other in followers.items():
            atomic_write_bytes(location, _text(other).encode("utf-8"))
        file = folder.file
        names = folder.names(kind)
        names[names.index(old)] = new
        file.built_with = {
            (new if kind == "continuum" and key == old else key): (
                new if kind == "molecular" and value == old else value
            )
            for key, value in file.built_with.items()
        }
        if kind == "molecular" and old in file.layers:
            file.layers = {
                (new if key == old else key): value for key, value in file.layers.items()
            }
        before, after = item_reference(kind, old), item_reference(kind, new)
        file.open[:] = [after if entry == before else entry for entry in file.open]
        if file.current == before:
            file.current = after
        file.workspace = without_views(file.workspace, before)
        folder.gone(source)
        return target

    @_changing
    def delete(self, kind: ModelKind, name: str, *, check: bool = False) -> None:
        self._reads._held(kind, name)
        namings = self._reads._naming(kind, name)
        said = _used_by(name, self._reads._users(namings, kind, name))
        if said:
            raise ProjectError(f"{said} Choose another model there first.")
        if not check:
            self._writing._remove([(kind, name)], namings)

    def used_by(self, kind: ModelKind, name: str) -> ModelUsers:
        self._reads._held(kind, name)
        return self._reads._users(self._reads._naming(kind, name), kind, name)

    def built_on(self, kind: ModelKind, name: str) -> BuiltOn:
        self._reads._held(kind, name)
        found = read_model_file(kind, self._folder.path(kind, name), rebase=False)
        named = Path(found.variant_of.model).stem if found.variant_of is not None else None
        linked = found.variant_of is not None and found.variant_of.linked
        alone = kind == "continuum" and own_outline(found.body) is None
        return BuiltOn(
            source=named if linked else None,
            copy_of=None if linked else named,
            molecular=self._reads.molecular_for(name) if alone else None,
            origin=found.origin,
        )

    def studies_of(self, kind: ModelKind, name: str) -> tuple[str, ...]:
        self._reads._held(kind, name)
        return self._reads._reaching(self._reads._namings((kind,)), kind, name)

    def studies_by_model(self) -> dict[tuple[ModelKind, str], tuple[str, ...]]:
        namings = self._reads._namings()
        return {
            (kind, name): self._reads._reaching(namings, kind, name)
            for kind in MODEL_KINDS
            for name in self._folder.names(kind)
        }

    def impact(
        self,
        kind: ModelKind,
        name: str,
        values: Mapping[str, FieldValue] | None = None,
    ) -> Impact:
        self._reads._held(kind, name)
        forks = self.used_by(kind, name).forks
        edited = None if values is None else self._layers_with(kind, name, values, forks)
        runs = ProjectRuns(self._folder)
        return Impact(self.studies_of(kind, name), runs._reached(kind, (name, *forks), edited))

    def impacts(
        self, *, read: Callable[[Path], RunRecord | None] = held_record
    ) -> dict[tuple[ModelKind, str], Impact]:
        namings = self._reads._namings()
        current, unread = ProjectRuns(self._folder)._current(read)
        found: dict[tuple[ModelKind, str], Impact] = {}
        for kind in MODEL_KINDS:
            for name in self._folder.names(kind):
                names = {name, *self._reads._users(namings, kind, name).forks}
                if any((kind, each) in unread for each in names):
                    continue
                runs = tuple(run for run, models in current.items() if models.get(kind) in names)
                found[kind, name] = Impact(self._reads._reaching(namings, kind, name), runs)
        return found

    def _layers_with(
        self,
        kind: ModelKind,
        name: str,
        values: Mapping[str, FieldValue],
        forks: Sequence[str],
    ) -> dict[tuple[ModelKind, str], Mapping[str, Any]]:
        # What a study would merge of the model and of each fork of it, were the values set.
        location = self._folder.path(kind, name)
        body = self._writing._edited(kind, name, values)
        for path, value in values.items():
            if value is not None:
                _check_leaf(path, value, location)
        own = _own_layer(body, location)
        if _linked(body):
            source = read_model_file(kind, location.parent / body["variant_of"]["model"]).body
            own = merge_layers([source, own])
        return self._reads._layers_over(kind, name, own, forks)

    def unused(self) -> tuple[tuple[ModelKind, str], ...]:
        namings = self._reads._namings()
        users = {
            (kind, name): self._reads._users(namings, kind, name)
            for kind in MODEL_KINDS
            for name in self._folder.names(kind)
        }
        used = {model for model, found in users.items() if found.studies or found.sweeps}
        grown = True
        while grown:
            reached = {
                (kind, name)
                for (kind, name), found in users.items()
                if any((kind, fork) in used for fork in found.forks)
                or any(("continuum", pairing) in used for pairing in found.pairings)
            }
            grown = not reached <= used
            used |= reached
        return tuple(model for model in users if model not in used)

    @_changing
    def tidy(self, models: Sequence[tuple[ModelKind, str]], *, check: bool = False) -> None:
        listed = list(dict.fromkeys(models))
        for kind, name in listed:
            self._reads._held(kind, name)
        namings = self._reads._namings()
        refused: list[str] = []
        forks: set[tuple[ModelKind, str]] = set()
        for kind, name in listed:
            users = self._reads._users(namings, kind, name)
            forks.update((kind, fork) for fork in users.forks)
            kept = replace(
                users,
                forks=tuple(fork for fork in users.forks if (kind, fork) not in listed),
                pairings=tuple(key for key in users.pairings if ("continuum", key) not in listed),
            )
            said = _used_by(name, kept)
            if said:
                refused.append(said)
        if refused:
            raise ProjectError(
                f"{' '.join(refused)} No model was deleted. Choose another model there first, or "
                "leave the used models out."
            )
        if check:
            return
        # A model goes before the one it reads, so a stop between two leaves none without it.
        listed.sort(key=lambda model: (model[0] == "molecular", model not in forks))
        self._writing._remove(listed, namings)
