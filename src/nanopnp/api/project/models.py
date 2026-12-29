"""A project's models: made, edited, derived, and built alone into cases."""

from __future__ import annotations

import copy
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, replace
from functools import cache, partial
from pathlib import Path
from typing import Any, Literal

import yaml
from pydantic_core import to_jsonable_python

from nanopnp.api.case import Case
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
from nanopnp.api.project.runs import ProjectRuns
from nanopnp.api.project.studies import ProjectStudies
from nanopnp.api.project.window import without_views
from nanopnp.core.errors import InvalidValueError, UnknownNameError
from nanopnp.io import case as schema
from nanopnp.io.case import SCHEMA, CaseValidationError, FieldValue
from nanopnp.io.case_paths import UnknownCasePathError, field_at, rebase_inputs, schema_default
from nanopnp.io.defaults import VALIDATED_CORRECTIONS
from nanopnp.io.models import (
    EXPOSED,
    HEADER_KEYS,
    MODEL_KINDS,
    SCHEMAS,
    VARIANT_PATH,
    ModelKind,
    Origin,
    _holder,
    _is_default,
    _put,
    _value_in,
    exposed_values,
    leaves,
    merge_layers,
    owner_of,
    read_model_file,
    upgraded_model,
)
from nanopnp.io.project import MAX_LAYERS, Layer, item_reference
from nanopnp.io.runs import RunRecord, held_record
from nanopnp.io.store import _flush, atomic_write_bytes
from nanopnp.io.switches import SWITCHES
from nanopnp.materials.corrections import load_corrections
from nanopnp.physics.registry import declaration

__all__ = [
    "BUILD_LAYER",
    "BUILD_UPTO",
    "OWN_OUTLINE",
    "BuiltOn",
    "Impact",
    "ModelUsers",
    "ProjectModels",
    "SentBack",
    "own_outline",
    "read_corrections",
]

# What a model lacks of a whole case, so that it validates and walks alone. No stage up to a
# kind's ``BUILD_UPTO`` reads a value of it, so a model built alone keys as its studies do.
BUILD_LAYER: Mapping[str, Any] = {
    "electrolyte": {
        "species": [{"name": "Na+", "z": 1}, {"name": "Cl-", "z": -1}],
        "concentration_M": 0.15,
    },
    "boundary_conditions": {"bias_V": 0.0},
}

type _Role = Literal["study", "sweep", "fork", "copy"]

# The last stage a model of each kind builds alone; a kind without a row is built by its studies.
BUILD_UPTO: Mapping[ModelKind, str] = {"molecular": "protonation", "continuum": "mesh"}

_SOURCE, _CHAINS = "structure.source.path", "structure.source.chains"

OWN_OUTLINE: tuple[str, ...] = ("geometry.pore", "inputs.profile", "inputs.mesh")
"""The values with which a continuum model draws its own pore, and reads no molecular model."""


@dataclass(frozen=True)
class _Naming:
    # One place a file names a model: the model's kind and file, and the item naming it, whose
    # file, body, and the mapping or list and key holding the name let a caller rewrite it in place.
    kind: ModelKind
    target: Path
    role: _Role
    name: str
    location: Path
    body: dict[str, Any]
    holder: Any
    key: str | int


@dataclass(frozen=True)
class ModelUsers:
    """What uses a model, each by its name.

    Parameters
    ----------
    sweeps
        Each study whose sweep names the model.
    forks
        The linked variants that read their other values from the model.
    pairings
        The continuum models built alone over the model by choice.
    """

    studies: tuple[str, ...] = ()
    sweeps: tuple[str, ...] = ()
    forks: tuple[str, ...] = ()
    pairings: tuple[str, ...] = ()

    @property
    def any(self) -> bool:
        """Whether anything uses the model."""
        return bool(self.studies or self.sweeps or self.forks or self.pairings)

    def summary(self) -> dict[str, Any]:
        """Return this record as plain data."""
        return {
            "studies": list(self.studies),
            "sweeps": list(self.sweeps),
            "forks": list(self.forks),
            "pairings": list(self.pairings),
        }


@dataclass(frozen=True)
class BuiltOn:
    """What a model is built on.

    Parameters
    ----------
    source
        The model a fork follows, or None.
    copy_of
        The model a full copy was made from, or None.
    molecular
        The molecular model a continuum model is built alone over; None where it draws its own
        outline, the project holds none, or the model is of another kind.
    origin
        The source outside the project the model was taken from, or None.
    """

    source: str | None = None
    copy_of: str | None = None
    molecular: str | None = None
    origin: Origin | None = None

    def summary(self) -> dict[str, Any]:
        """Return this record as plain data."""
        return {
            "source": self.source,
            "copy_of": self.copy_of,
            "molecular": self.molecular,
            "origin": None if self.origin is None else self.origin.summary(),
        }


@dataclass(frozen=True)
class Impact:
    """What an edit of a model reaches.

    Parameters
    ----------
    studies
        The studies that name the model or a fork of it, by a sweep too.
    runs
        The folders, relative to the project, of the finished runs the edit makes out of date.
    """

    studies: tuple[str, ...] = ()
    runs: tuple[str, ...] = ()

    def summary(self) -> dict[str, Any]:
        """Return this record as plain data."""
        return {"studies": list(self.studies), "runs": list(self.runs)}


@dataclass(frozen=True)
class SentBack:
    """What a fork's values, sent back, change in the model it follows.

    Parameters
    ----------
    values
        Each value the fork held, as its case path, the source's value, None where the source
        held none, and the fork's.
    studies
        The studies whose models the values change: the source's, and those of its other forks
        that do not hold every one of the values themselves. A study's sweep counts too.
    runs
        The folders, relative to the project, of the finished runs the values make out of date.
    """

    values: tuple[tuple[str, FieldValue, FieldValue], ...] = ()
    studies: tuple[str, ...] = ()
    runs: tuple[str, ...] = ()

    def summary(self) -> dict[str, Any]:
        """Return this record as plain data."""
        return {
            "values": [
                {"path": path, "source": source, "fork": fork} for path, source, fork in self.values
            ],
            "studies": list(self.studies),
            "runs": list(self.runs),
        }


class ProjectModels:
    """The molecular, continuum and physics models of a project, and the cases built of them."""

    def __init__(self, folder: ProjectFolder) -> None:
        self._folder = folder

    def build_case(self, kind: ModelKind, name: str) -> Case:
        """Return the case that builds one model alone, up to ``BUILD_UPTO`` of its kind.

        The case is the model's own values over ``BUILD_LAYER`` and its parameter set's solid
        permittivities, merged as a study merges, so its stages key as they do in every study
        that names the model at 0.15 M NaCl. A continuum model is built over the values of the
        molecular model :meth:`molecular_for` names, unless it declares an idealised pore or
        supplies its outline or mesh.

        Raises
        ------
        ProjectError
            If a model of this kind is built only by its studies.
        CaseValidationError
            If the model's file is refused or its values form no case.
        """
        return self._build_case(kind, name, self._folder.path(kind, name))

    def charge_case(self, name: str) -> Case:
        """Return the case that deposits the charge continuum model ``name`` is shown with.

        It is the model's build case to ``charge``: its values over ``BUILD_LAYER`` and the
        molecular model :meth:`molecular_for` names, layered under a supplied outline too, so
        stage 7 deposits that molecule's charge in the outline's frame.

        Raises
        ------
        ProjectError
            If the model draws an idealised pore or supplies its mesh, or the project holds no
            molecular model.
        CaseValidationError
            If the model's file is refused or its values form no case.
        """
        location = self._folder.path("continuum", name)
        body = read_model_file("continuum", location).body
        if _holds(body, "geometry.pore") or _holds(body, "inputs.mesh"):
            raise ProjectError(
                f"Continuum model {name} draws its own pore. It deposits no molecule's charge."
            )
        molecular = self.molecular_for(name)
        if molecular is None:
            raise ProjectError(
                f"Continuum model {name} has no molecular model to deposit the charge of. The "
                "project holds none."
            )
        layers = [
            _build_layer(idealised=False),
            read_model_file("molecular", self._folder.path("molecular", molecular)).body,
            body,
        ]
        document = {"schema": SCHEMA, "name": name, **merge_layers(layers)}
        return Case.loads(
            _text(document),
            base=location.parent,
            source=f"<continuum model {name} charged over molecular model {molecular}>",
        )

    def molecular_for(self, name: str) -> str | None:
        """Return the molecular model continuum model ``name`` is built alone over, or None.

        It is the one :meth:`set_built_with` chose; else the molecular model of the first study
        that names the continuum model with one; else the project's first molecular model.
        """
        folder = self._folder
        molecules = folder.names("molecular")
        held = folder.file.built_with.get(name)
        if held is not None and held in molecules:
            return held
        target = folder.path("continuum", name).resolve()
        by_file = {folder.path("molecular", other).resolve(): other for other in molecules}
        for study in folder.names("study"):
            location = folder.path("study", study)
            named = _body(location).get("models") if location.is_file() else None
            if not isinstance(named, dict):
                continue
            continuum, molecular = named.get("continuum"), named.get("molecular")
            if not isinstance(continuum, str) or not isinstance(molecular, str):
                continue
            if (location.parent / continuum).resolve() != target:
                continue
            found = by_file.get((location.parent / molecular).resolve())
            if found is not None:
                return found
        return molecules[0] if molecules else None

    def physics_case(self, name: str, study: str | None = None) -> Case:
        """Return the case physics model ``name`` is shown in.

        With ``study``, the study with this model in place of its own physics model and
        without the study's own values of the physics model's keys; without, the model over the
        project's current continuum model, else its first, and the molecular model that model
        is built alone over.

        Raises
        ------
        ProjectError
            If no study is given and the project holds no continuum model.
        CaseValidationError
            If the case is refused.
        """
        folder = self._folder
        model = str(folder.path("physics", name).resolve())
        if study is not None:
            location = folder.path("study", study)
            body = _body(location)
            for path, _ in list(leaves(body)):
                if owner_of(path) == "physics":
                    _delete(body, path)
            named = body.get("models")
            body["models"] = {**(named if isinstance(named, dict) else {}), "physics": model}
            return Case.loads(
                _text(body),
                base=location.parent,
                source=f"<study {study} with physics model {name}>",
            )
        continuum = self._shown_continuum()
        models = {"continuum": str(folder.path("continuum", continuum).resolve()), "physics": model}
        shown = read_model_file("continuum", folder.path("continuum", continuum))
        if own_outline(shown.body) is None:
            molecular = self.molecular_for(continuum)
            if molecular is not None:
                models["molecular"] = str(folder.path("molecular", molecular).resolve())
        document = {"schema": SCHEMA, "name": name, "models": models}
        return Case.loads(
            _text(document),
            base=folder.path("physics", name).parent,
            source=f"<physics model {name} over continuum model {continuum}>",
        )

    @_changing
    def choose_physics(self, name: str, model: str) -> dict[str, FieldValue | None]:
        """Set physics model ``name``'s registered model, and every value it must change with it.

        Each switch the model does not honour takes the first value it honours, and each value
        it refuses is removed: a leaf it does not read set away from its default, the solid
        permittivities where it carries no solid, a wall charge where it takes none, and the
        list of terms, which is one model's, where the model is another. A fork
        holds its default instead, so that it does not read its source's. All are written at
        once; nothing is written if refused.

        Returns
        -------
        dict
            Each changed path's earlier value, None where the model's own file held none;
            :meth:`set_value` with
            each restores the model.

        Raises
        ------
        UnknownNameError
            If no model is registered as ``model``.
        CaseValidationError
            If the edited model is refused.
        """
        declared = declaration(model)
        location = self._folder.path("physics", name)
        held = upgraded_model("physics", _body(location))
        own = dict(leaves(read_model_file("physics", location, rebase=False).body))
        wanted: dict[str, FieldValue | None] = {"physics.model": model}
        for record in SWITCHES:
            path = record.path
            honoured = declared.switches[record.name]
            value = own[path] if path in own else schema_default(path)[1]
            if value not in honoured:
                _, default = schema_default(path)
                wanted[path] = None if honoured[0] == default else honoured[0]
        for path, value in own.items():
            if path in declared.unread:
                has_default, default = schema_default(path)
                if has_default and value != default:
                    wanted[path] = None
        if not declared.solids and "physics.solid_permittivities" in own:
            wanted["physics.solid_permittivities"] = None
        if "surface_charge" not in declared.coefficients and (
            "boundary_conditions.wall_charge_C_m2" in own
        ):
            wanted["boundary_conditions.wall_charge_C_m2"] = None
        before = own.get("physics.model", schema_default("physics.model")[1])
        if model != before and own.get("physics.terms") is not None:
            wanted["physics.terms"] = None
        earlier: dict[str, FieldValue | None] = {}
        changed: dict[str, FieldValue] = {}
        defaults: list[str] = []
        linked = _linked(held)
        itself = dict(leaves(held))
        for path, value in wanted.items():
            # Without a value of its own a fork reads its source's, the one refused here.
            default = to_jsonable_python(schema_default(path)[1]) if linked else None
            if own.get(path) == (default if value is None else value):
                continue
            earlier[path] = itself.get(path)
            if value is None:
                defaults.append(path)
            else:
                changed[path] = value
        if earlier:
            self.set_values("physics", name, changed, defaults=defaults)
        return earlier

    @_changing
    def set_built_with(self, name: str, molecular: str | None) -> None:
        """Choose the molecular model continuum model ``name`` is built alone over.

        ``None`` returns the choice to :meth:`molecular_for`'s default.

        Raises
        ------
        ProjectError
            If the project holds no such continuum or molecular model.
        """
        file = self._folder.file
        if name not in file.names("continuum"):
            raise ProjectError(f"The project holds no continuum {name!r}.")
        if molecular is None:
            file.built_with.pop(name, None)
        elif molecular not in file.names("molecular"):
            raise ProjectError(f"The project holds no molecular {molecular!r}.")
        else:
            file.built_with[name] = molecular

    def layers(self, name: str) -> list[Layer]:
        """Return the layers molecular model ``name`` is drawn in: its own, else one cartoon."""
        return list(self._folder.file.layers.get(name, [Layer()]))

    @_changing
    def set_layers(self, name: str, layers: Sequence[Layer] | None) -> None:
        """Set the layers molecular model ``name`` is drawn in; ``None`` returns the default.

        Raises
        ------
        ProjectError
            If the project holds no such molecular model.
        InvalidValueError
            If the list holds no layer or more than :data:`MAX_LAYERS`.
        """
        file = self._folder.file
        if name not in file.names("molecular"):
            raise ProjectError(f"The project holds no molecular {name!r}.")
        if layers is None:
            file.layers.pop(name, None)
        elif not 1 <= len(layers) <= MAX_LAYERS:
            raise InvalidValueError(
                f"A structure is drawn in 1 to {MAX_LAYERS} layers. The list holds {len(layers)}."
            )
        else:
            file.layers[name] = list(layers)

    @_changing
    def new(self, kind: ModelKind, name: str) -> Path:
        """Create a model that exposes its kind's list; return its file.

        A physics model holds the validated corrections, since a correction that no file sets is
        off, and no other value; any other model holds no value yet.

        Raises
        ------
        ProjectError
            If the name is not an item name or the project holds a model of it.
        """
        self._folder.free_name(kind, name)
        exposes = [{"name": label, "path": path} for label, path in EXPOSED[kind]]
        body: dict[str, Any] = {"schema": SCHEMAS[kind], "name": name, "exposes": exposes}
        if kind == "physics":
            for path, value in VALIDATED_CORRECTIONS.items():
                _put(body, path, value)
        return self._folder.write_item(kind, name, body)

    @_changing
    def rename(self, kind: ModelKind, old: str, new: str) -> Path:
        """Rename a model, and every name of it the project holds; return its new file.

        Each study's ``models.<kind>``, each value of a study's sweep over it and each variant's
        ``variant_of`` that names the model follows it, as do its pairing, its place among the
        open items and the current one. Its views leave the saved dock. The rename is noted
        beside the project file, so that a run that recorded the old name finds the model. Every
        file is read before any is written.

        Raises
        ------
        ProjectError
            If the project holds no such model, the new name is refused, or a file that may name
            the model cannot be read.
        """
        folder = self._folder
        if old not in folder.names(kind):
            raise ProjectError(f"The project holds no {kind} model {old!r}.")
        folder.free_name(kind, new)
        source = folder.path(kind, old)
        body = {key: (new if key == "name" else item) for key, item in _read(source).items()}
        followers: dict[Path, dict[str, Any]] = {}
        for naming in self._naming(kind, old):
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
        """Delete a model that nothing in the project names: its file and its index entry.

        Its own pairing goes, a copied variant of it keeps its values without its
        ``variant_of``, and it leaves the open items, the current one and the saved dock. With
        ``check``, the model is refused as its deletion would be, and nothing is deleted.

        Raises
        ------
        ProjectError
            If the project holds no such model, or a study, a study's sweep, a linked variant
            or a continuum model's pairing names it; the refusal names each, and nothing is written.
        """
        self._held(kind, name)
        namings = self._naming(kind, name)
        said = _used_by(name, self._users(namings, kind, name))
        if said:
            raise ProjectError(f"{said} Choose another model there first.")
        if not check:
            self._remove([(kind, name)], namings)

    def used_by(self, kind: ModelKind, name: str) -> ModelUsers:
        """Return what uses a model: its studies, their sweeps, its forks and its pairings.

        A copy of the model holds every value itself, so it is no user.

        Raises
        ------
        ProjectError
            If the project holds no such model, or a file that may name it cannot be read.
        """
        self._held(kind, name)
        return self._users(self._naming(kind, name), kind, name)

    def built_on(self, kind: ModelKind, name: str) -> BuiltOn:
        """Return what a model is built on: its source, its molecular model and its origin.

        Raises
        ------
        ProjectError
            If the project holds no such model.
        CaseValidationError
            If the model's file is refused.
        """
        self._held(kind, name)
        found = read_model_file(kind, self._folder.path(kind, name), rebase=False)
        named = Path(found.variant_of.model).stem if found.variant_of is not None else None
        linked = found.variant_of is not None and found.variant_of.linked
        alone = kind == "continuum" and own_outline(found.body) is None
        return BuiltOn(
            source=named if linked else None,
            copy_of=None if linked else named,
            molecular=self.molecular_for(name) if alone else None,
            origin=found.origin,
        )

    def studies_of(self, kind: ModelKind, name: str) -> tuple[str, ...]:
        """Return each study that names a model or a fork of it, itself or by its sweep.

        Raises
        ------
        ProjectError
            If the project holds no such model, or a file that may name it cannot be read.
        """
        self._held(kind, name)
        return self._reaching(self._namings((kind,)), kind, name)

    def studies_by_model(self) -> dict[tuple[ModelKind, str], tuple[str, ...]]:
        """Return what :meth:`studies_of` gives for every model of the project, in one read.

        Raises
        ------
        ProjectError
            If a file that may name a model cannot be read.
        """
        namings = self._namings()
        return {
            (kind, name): self._reaching(namings, kind, name)
            for kind in MODEL_KINDS
            for name in self._folder.names(kind)
        }

    def _reaching(self, namings: Sequence[_Naming], kind: ModelKind, name: str) -> tuple[str, ...]:
        users = self._users(namings, kind, name)
        found: set[str] = set()
        for one in (users, *(self._users(namings, kind, fork) for fork in users.forks)):
            found.update(one.studies, one.sweeps)
        return tuple(study for study in self._folder.names("study") if study in found)

    def impact(
        self,
        kind: ModelKind,
        name: str,
        values: Mapping[str, FieldValue] | None = None,
    ) -> Impact:
        """Return the studies and the finished runs an edit of a model reaches; write nothing.

        The runs are those that recorded the model or a fork of it, a sweep's points among
        them, and are not yet out of date. With ``values``, each as :meth:`set_values` takes
        it, they are the ones those values would make out of date.

        Raises
        ------
        ProjectError
            If the project holds no such model, or another kind of model owns one of the paths.
        CaseValidationError
            If a value is refused.
        """
        self._held(kind, name)
        forks = self.used_by(kind, name).forks
        edited = None if values is None else self._layers_with(kind, name, values, forks)
        runs = ProjectRuns(self._folder)
        return Impact(self.studies_of(kind, name), runs._reached(kind, (name, *forks), edited))

    def impacts(
        self, *, read: Callable[[Path], RunRecord | None] = held_record
    ) -> dict[tuple[ModelKind, str], Impact]:
        """Return what :meth:`impact` gives for every model of the project, reading each run once.

        A model whose runs do not all read is left out, as :meth:`impact` would raise for it.
        ``read`` reads each run folder's record.

        Raises
        ------
        ProjectError
            If a file that may name a model cannot be read.
        """
        namings = self._namings()
        current, unread = ProjectRuns(self._folder)._current(read)
        found: dict[tuple[ModelKind, str], Impact] = {}
        for kind in MODEL_KINDS:
            for name in self._folder.names(kind):
                names = {name, *self._users(namings, kind, name).forks}
                if any((kind, each) in unread for each in names):
                    continue
                runs = tuple(run for run, models in current.items() if models.get(kind) in names)
                found[kind, name] = Impact(self._reaching(namings, kind, name), runs)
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
        body = self._edited(kind, name, values)
        for path, value in values.items():
            if value is not None:
                _check_leaf(path, value, location)
        own = _own_layer(body, location)
        if _linked(body):
            source = read_model_file(kind, location.parent / body["variant_of"]["model"]).body
            own = merge_layers([source, own])
        return self._layers_over(kind, name, own, forks)

    def _layers_over(
        self, kind: ModelKind, name: str, layer: Mapping[str, Any], forks: Sequence[str]
    ) -> dict[tuple[ModelKind, str], Mapping[str, Any]]:
        # The model's layer, and with it each fork's as the fork's file now holds its own values.
        found: dict[tuple[ModelKind, str], Mapping[str, Any]] = {(kind, name): layer}
        for fork in forks:
            beside = self._folder.path(kind, fork)
            held = upgraded_model(kind, _body(beside))
            found[kind, fork] = merge_layers([layer, _own_layer(held, beside)])
        return found

    def unused(self) -> tuple[tuple[ModelKind, str], ...]:
        """Return the kind and name of each model not in use.

        A model is in use where a study or its sweep names it, a fork in use follows it, or a
        continuum model in use is paired with it.

        Raises
        ------
        ProjectError
            If a file that may name a model cannot be read.
        """
        namings = self._namings()
        users = {
            (kind, name): self._users(namings, kind, name)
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
    def tidy(self, models: Sequence[tuple[ModelKind, str]]) -> None:
        """Delete the listed models in one step, or refuse them all.

        A model may be listed with the forks that follow it and the continuum models paired
        with it, as :meth:`unused` lists them.

        Raises
        ------
        ProjectError
            If the project holds no such model, or a study, a study's sweep, or a fork or a
            pairing of a model not listed names one; the refusal names each, and nothing is
            written.
        """
        listed = list(dict.fromkeys(models))
        for kind, name in listed:
            self._held(kind, name)
        namings = self._namings()
        refused: list[str] = []
        forks: set[tuple[ModelKind, str]] = set()
        for kind, name in listed:
            users = self._users(namings, kind, name)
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
        # A model goes before the one it reads, so a stop between two leaves none without it.
        listed.sort(key=lambda model: (model[0] == "molecular", model not in forks))
        self._remove(listed, namings)

    def set_value(self, kind: ModelKind, name: str, path: str, value: FieldValue) -> None:
        """Set one value of a model, or with ``None`` remove it; nothing is written if refused.

        On a fork, ``None`` removes the fork's own value, so that it follows its source again.

        Raises
        ------
        ProjectError
            If another kind of model owns the path, or the model sets no such value to remove.
        CaseValidationError
            If the edited model is refused, or its values no longer form a case.
        """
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
        """Set several values of a model in one write, ``None`` removing one; all or none.

        Each value is checked as :meth:`set_value` checks it, and the model is checked once
        with every value in place, so a pair that forms a case only together, such as a first
        structure file and its point group, is written as one edit. A fork keeps no value equal
        to its source's. A model already refused for one of these values and for another is
        written too, still refused for the other.

        Parameters
        ----------
        defaults
            Paths the model is to read at their defaults, set or not. A fork whose source sets one
            holds the default itself; where there is no default, it follows its source again.
        resets
            Paths returned as ``defaults`` are, but that a fork which holds a value of its own at
            one loses that value and follows its source again, and that a correction which the
            model reads takes its validated value, written into the file, since one that no file
            sets is off.

        Raises
        ------
        ProjectError
            If another kind of model owns a path, the model sets no such value to remove, or a
            fork is to leave out a value that it reads from its source and that has no default.
        CaseValidationError
            If the edited model or a fork of it is refused, or its values no longer form a case.
        """
        defaults, resets = tuple(defaults), tuple(resets)
        body = self._edited(kind, name, values, defaults=defaults, resets=resets)
        self._checked_write(kind, name, body, edited=(*values, *defaults, *resets))

    @_changing
    def name_structure(
        self, name: str, values: Mapping[str, FieldValue], renamed: Callable[[str], str]
    ) -> None:
        """Set a molecular model's structure file, and rename its variants' chains with it.

        A linked variant that reads the file through the model keeps chains of its own in the
        file's names, also where it is refused for another value. Every file is written or none.

        Parameters
        ----------
        values
            The model's ``structure.source.path`` and its chains, as :meth:`set_values` takes them.
        renamed
            Gives a value of ``structure.source.chains`` in the names of the file set.

        Raises
        ------
        CaseValidationError
            If the edited model or a fork of it is refused; nothing is written.
        """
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
            body = upgraded_model(kind, _body(self._folder.path(kind, name)))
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
        """List a value of a model among those its studies see first, or take it off the list.

        An entry already listed for the path is replaced in its place.

        Parameters
        ----------
        label
            The entry's name; the last part of its path when None.
        span
            The entry's range, low then high, an open end None, written ``null``; the field's
            schema bounds when None.

        Raises
        ------
        ProjectError
            If another exposed value already has that name.
        CaseValidationError
            If the path is not a numeric value of this kind of model, or the range is refused,
            by the model's own value or by that of a fork that reads its list.
        """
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
        """Save a molecular model with residue edits as a variant of ``parent``; return its file.

        A linked variant is a :meth:`fork` that holds only ``edits`` and reads every other value
        from its parent, so a change to the parent reaches it. With ``copy`` the variant holds
        every value itself.

        Parameters
        ----------
        edits
            The whole ``charge.edits`` list of the variant, as a model file writes it.

        Raises
        ------
        ProjectError
            If the name is taken or is not an item name, or the project holds no such parent.
        CaseValidationError
            If the variant is refused, or its values form no case; nothing is written.
        """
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
        """Fork a model: a new one that follows ``source`` and holds only what it changes.

        A fork of a fork follows the first one's source and holds the first one's own values.

        Parameters
        ----------
        values
            The values the fork changes, each as :meth:`set_values` sets it.

        Raises
        ------
        ProjectError
            If the name is taken or is not an item name, the project holds no such source, or
            another kind of model owns one of the paths.
        CaseValidationError
            If the fork is refused; nothing is written.
        """
        folder = self._folder
        folder.free_name(kind, name)
        self._held(kind, source)
        body: dict[str, Any] = {"schema": SCHEMAS[kind], "name": name}
        held = upgraded_model(kind, _body(folder.path(kind, source)))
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
        """Fork the model of ``kind`` a study names, and name the fork in the study.

        The study keeps its values and resolves as it did; its models stay as they were for
        every other study.

        Raises
        ------
        ProjectError
            If the project holds no such study, the study names no model of the kind that the
            project holds, or the new name is refused.
        CaseValidationError
            If the study or the fork is refused; nothing is written.
        """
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
        """Move every value a fork holds into the model it follows; return what that changes.

        The fork then holds no value and reads as it did. Its source and each other fork of it
        read the values, so their studies change with them. With ``check`` nothing is written.

        Raises
        ------
        ProjectError
            If the project holds no such model, or the model is no fork.
        CaseValidationError
            If the fork no longer reads, or the source or another fork of it is refused with the
            values; nothing is written.
        """
        self._held(kind, name)
        folder = self._folder
        location = folder.path(kind, name)
        body = upgraded_model(kind, _body(location))
        if not _linked(body):
            raise ProjectError(
                f"{kind} {name!r} is no fork. Only a fork sends its values back to its source."
            )
        # Refuses a fork whose source is gone or is itself a fork, and any value the source would
        # be refused with: once they are sent, the source holds every value the fork reads now.
        self._check_file(kind, name, location, location)
        source = Path(body["variant_of"]["model"]).stem
        beside = folder.path(kind, source)
        own = _without_header(body)
        if not own:
            return SentBack()
        held = upgraded_model(kind, _body(beside))
        merged = {**held, **merge_layers([_without_header(held), own])}
        exposed_values(kind, merged, str(beside))
        self._check_forks(kind, source, merged)
        namings = self._namings((kind,))
        forks = self._users(namings, kind, source).forks
        after = self._layers_over(kind, source, _own_layer(merged, beside), forks)
        changed = [
            other
            for (_, other), layer in after.items()
            if read_model_file(kind, folder.path(kind, other)).body != layer
        ]
        studies: set[str] = set()
        for other in changed:
            users = self._users(namings, kind, other)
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
        """Save a copy of ``parent`` with values set or removed as a new model; return its file.

        The copy holds the parent's own values, and a fork's with its source's, and the exposed
        list. Each entry of ``values`` sets its path, or with ``None`` removes it where the
        parent sets it.

        Raises
        ------
        ProjectError
            If the name is taken or is not an item name, the project holds no such parent, or
            another kind of model owns one of the paths.
        CaseValidationError
            If the derived model is refused: a molecular model whose values form no case, or a
            continuum model one of whose values is refused alone; nothing is written.
        """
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

    def _build_case(self, kind: ModelKind, name: str, location: Path) -> Case:
        if kind not in BUILD_UPTO:
            raise ProjectError(
                f"A {kind} model is built by the studies that name it. It is not built alone."
            )
        body = read_model_file(kind, location).body
        layers: list[Mapping[str, Any]] = [_build_layer(idealised=_holds(body, "geometry.pore"))]
        source = f"<{kind} model {name} built alone>"
        molecular = None
        if kind == "continuum" and own_outline(body) is None:
            molecular = self.molecular_for(name)
        if molecular is not None:
            layers.append(
                read_model_file("molecular", self._folder.path("molecular", molecular)).body
            )
            source = f"<continuum model {name} built alone over molecular model {molecular}>"
        document = {"schema": SCHEMA, "name": name, **merge_layers([*layers, body])}
        return Case.loads(_text(document), base=location.parent, source=source)

    def _shown_continuum(self) -> str:
        names = self._folder.names("continuum")
        if not names:
            raise ProjectError(
                "The project holds no continuum model to show a physics model over. Import a "
                "case, or add a continuum model."
            )
        current = self._folder.file.current
        if current is not None:
            kind, _, held = current.partition("/")
            if kind == "continuum" and held in names:
                return held
        return names[0]

    def _naming(self, kind: ModelKind, name: str) -> list[_Naming]:
        # Each naming of one model; a file that names it twice stands in each with the one body.
        target = self._folder.path(kind, name).resolve()
        return [naming for naming in self._namings((kind,)) if naming.target == target]

    def _namings(self, kinds: Sequence[ModelKind] = MODEL_KINDS) -> list[_Naming]:
        folder = self._folder
        found: list[_Naming] = []
        for study in folder.names("study"):
            location = folder.path("study", study)
            if location.is_file():
                body = _read(location)
                named = body.get("models")
                for kind in kinds:
                    if isinstance(named, dict) and isinstance(named.get(kind), str):
                        target = folder.resolved("study", named[kind])
                        found.append(
                            _Naming(kind, target, "study", study, location, body, named, kind)
                        )
            sweep = folder.sweep_file(study)
            if not sweep.is_file():
                continue
            body = _read(sweep)
            # A sweep's model files are named from beside its base, the study.
            base = body.get("base")
            beside = (sweep.parent / base).parent if isinstance(base, str) else location.parent
            for kind in kinds:
                for holder, key in _sweep_names(body, f"models.{kind}"):
                    value = Path(holder[key])
                    target = (value if value.is_absolute() else beside / value).resolve()
                    found.append(_Naming(kind, target, "sweep", study, sweep, body, holder, key))
        for kind in kinds:
            for other in folder.names(kind):
                location = folder.path(kind, other)
                if not location.is_file():
                    continue
                body = _read(location)
                link = body.get("variant_of")
                if isinstance(link, dict) and isinstance(link.get("model"), str):
                    target = folder.resolved(kind, link["model"])
                    if target != location.resolve():
                        role: _Role = "fork" if link.get("linked") is True else "copy"
                        found.append(
                            _Naming(kind, target, role, other, location, body, link, "model")
                        )
        return found

    def _users(self, namings: Sequence[_Naming], kind: ModelKind, name: str) -> ModelUsers:
        target = self._folder.path(kind, name).resolve()
        by_role: dict[str, dict[str, None]] = {"study": {}, "sweep": {}, "fork": {}, "copy": {}}
        for naming in namings:
            if naming.kind == kind and naming.target == target:
                by_role[naming.role][naming.name] = None
        built_with = self._folder.file.built_with
        return ModelUsers(
            studies=tuple(by_role["study"]),
            sweeps=tuple(by_role["sweep"]),
            forks=tuple(by_role["fork"]),
            pairings=tuple(key for key, value in built_with.items() if value == name)
            if kind == "molecular"
            else (),
        )

    def _held(self, kind: ModelKind, name: str) -> None:
        if name not in self._folder.names(kind):
            raise ProjectError(f"The project holds no {kind} model {name!r}.")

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
                    f"The fork {fork} of {kind} model {name!r} cannot be read after this edit. "
                    f"{error.message}",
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
            self._build_case(kind, name, file)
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
        location.parent.mkdir(parents=True, exist_ok=True)
        # Written under the identifier whose keys it may now hold.
        body = upgraded_model(kind, body)
        staged = location.with_name(f".{location.name}.staged")
        staged.write_bytes(_text(body).encode("utf-8"))
        try:
            if check:
                try:
                    self._check_file(kind, name, staged, location)
                except CaseValidationError as error:
                    held = partial(self._check_file, kind, name, location, location)
                    if not _corrected(edited, held, error):
                        raise
            _flush(staged)
        except BaseException:
            staged.unlink(missing_ok=True)
            raise
        return staged, location


def _replaced(staged: Sequence[tuple[Path, Path]]) -> None:
    # Each staged file put in its place; where one cannot be, those before it are put back.
    before = [(place, place.read_bytes()) for _, place in staged]
    for count, (ready, place) in enumerate(staged):
        try:
            ready.replace(place)
        except OSError:
            for put, content in before[:count]:
                atomic_write_bytes(put, content)
            raise


def own_outline(body: Mapping[str, Any]) -> str | None:
    """Return the value of :data:`OWN_OUTLINE` a continuum model's body sets, or None."""
    return next((path for path in OWN_OUTLINE if _holds(body, path)), None)


def read_corrections(body: Mapping[str, Any]) -> Mapping[str, str]:
    """Return each validated correction that the equations of a physics model's body read."""
    model = str(_value_in(body, "physics.model") or schema_default("physics.model")[1])
    try:
        unread = declaration(model).unread
    except UnknownNameError:  # the body is refused for its model, and nothing else is known of it
        return {}
    return {path: value for path, value in VALIDATED_CORRECTIONS.items() if path not in unread}


def _validated(kind: ModelKind, body: Mapping[str, Any], paths: Iterable[str]) -> dict[str, str]:
    # The validated value of each path that is a correction the body's equations read.
    if kind != "physics":
        return {}
    read = read_corrections(body)
    return {path: read[path] for path in paths if path in read}


def _own_layer(body: Mapping[str, Any], location: Path) -> dict[str, Any]:
    # The values a model's file holds itself, each input path absolute, as a study merges them.
    return rebase_inputs(_copied(_without_header(body)), location.parent)


def _without_header(body: Mapping[str, Any]) -> dict[str, Any]:
    return {key: value for key, value in body.items() if key not in HEADER_KEYS}


def _listed(location: Path, body: Mapping[str, Any]) -> list[Any] | None:
    # The exposed list a study reads: the file's, else for a linked variant its source's.
    listed = body.get("exposes")
    if not isinstance(listed, list) and _linked(body):
        listed = _body(location.parent / str(body["variant_of"].get("model"))).get("exposes")
    return listed if isinstance(listed, list) else None


def _same_as_source(source: Mapping[str, Any], path: str, value: FieldValue) -> bool:
    # Whether a linked variant reads the value from its source without holding it. A source with
    # no value reads the schema's default, unless it lacks an optional block that the value would
    # switch on, as `charge` for the pH.
    if _holds(source, path):
        return bool(_value_in(source, path) == value)
    if value in ([], {}):
        return _is_default(path, value)
    parts = path.split(".")
    for depth in range(1, len(parts)):
        block = ".".join(parts[:depth])
        if not _holds(source, block) and schema_default(block) == (True, None):
            return False
    return _is_default(path, value)


def _read(location: Path) -> dict[str, Any]:
    try:
        return _body(location)
    except ProjectError:
        raise ProjectError(
            f"{location.name} cannot be read as a YAML mapping, so whether it names the model "
            "is unknown. Repair the file first.",
            file=str(location),
        ) from None


def _renamed(value: str, new: str) -> str:
    # The path keeps its folder and takes the new name as its file's.
    return f"{value[: len(value) - len(Path(value).name)]}{new}.yaml"


def _sweep_names(body: Mapping[str, Any], path: str) -> list[tuple[Any, str | int]]:
    # Each place a sweep's axes set the path to a file: a value of the single-path form, by its
    # list and index, or an assignment, by its mapping and the path.
    found: list[tuple[Any, str | int]] = []
    axes = body.get("axes")
    for axis in axes if isinstance(axes, list) else []:
        if not isinstance(axis, dict):
            continue
        values = axis.get("values")
        if axis.get("path") == path and isinstance(values, list):
            found.extend(
                (values, index) for index, value in enumerate(values) if isinstance(value, str)
            )
        assignments = axis.get("assignments")
        found.extend(
            (assignment, path)
            for assignment in (assignments if isinstance(assignments, list) else [])
            if isinstance(assignment, dict) and isinstance(assignment.get(path), str)
        )
    return found


def _used_by(name: str, users: ModelUsers) -> str:
    # The sentence that names a model's users; empty where it has none.
    words = [
        words
        for words in (
            _named("the study", "the studies", users.studies),
            _named("the sweep of the study", "the sweeps of the studies", users.sweeps),
            _named("the linked variant", "the linked variants", users.forks),
            _named("the continuum model", "the continuum models", users.pairings),
        )
        if words
    ]
    return f"{name} is used by {_and(words)}." if words else ""


def _named(one: str, many: str, names: Sequence[str]) -> str:
    if not names:
        return ""
    return f"{one if len(names) == 1 else many} {_and(names)}"


def _and(words: Sequence[str]) -> str:
    return words[0] if len(words) == 1 else f"{', '.join(words[:-1])} and {words[-1]}"


def _exposes(entry: object, path: str) -> bool:
    return isinstance(entry, dict) and entry.get("path") == path


@cache
def _permittivities() -> Mapping[str, float]:
    parameters = schema.Electrolyte.model_fields["parameters"].default
    dielectrics = load_corrections(parameters).dielectrics
    return {"protein": dielectrics.protein, "membrane": dielectrics.membrane}


def _build_layer(*, idealised: bool) -> dict[str, Any]:
    # An idealised pore's only solid is the membrane.
    solids = {
        name: value
        for name, value in _permittivities().items()
        if name == "membrane" or not idealised
    }
    layer = copy.deepcopy(dict(BUILD_LAYER))
    layer["physics"] = {"solid_permittivities": solids}
    return layer


def _check_leaf(path: str, value: FieldValue, location: Path) -> None:
    try:
        field_at(path).validate(value)
    except UnknownCasePathError as error:
        raise CaseValidationError(
            f"{path}: {error}", case_paths=(path,), file=str(location)
        ) from None
