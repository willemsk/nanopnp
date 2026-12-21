"""A project's models: made, edited, derived, and built alone into cases."""

from __future__ import annotations

import copy
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from functools import cache
from pathlib import Path
from typing import Any, Literal

import yaml

from nanopnp.api.case import Case
from nanopnp.api.project.folder import (
    ProjectError,
    ProjectFolder,
    _body,
    _copied,
    _delete,
    _holds,
    _linked,
    _text,
)
from nanopnp.api.project.window import without_views
from nanopnp.core.errors import InvalidValueError
from nanopnp.io import case as schema
from nanopnp.io.case import SCHEMA, CaseValidationError, FieldValue
from nanopnp.io.case_paths import UnknownCasePathError, field_at, schema_default
from nanopnp.io.models import (
    EARLIER_MODEL_SCHEMAS,
    EXPOSED,
    MODEL_KINDS,
    SCHEMAS,
    VARIANT_PATH,
    ModelKind,
    Origin,
    _holder,
    _put,
    leaves,
    merge_layers,
    owner_of,
    read_model_file,
)
from nanopnp.io.project import MAX_LAYERS, SWEEPS_FOLDER, Layer, item_reference
from nanopnp.io.store import atomic_write_bytes
from nanopnp.io.switches import SWITCHES
from nanopnp.materials.corrections import load_corrections
from nanopnp.physics.registry import declaration

__all__ = [
    "BUILD_LAYER",
    "BUILD_UPTO",
    "OWN_OUTLINE",
    "BuiltOn",
    "ModelUsers",
    "ProjectModels",
    "own_outline",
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

# A study's sweep is kept in the sweeps folder under the study's name and this suffix.
_SWEEP_SUFFIX = ".sweep.yaml"

type _Role = Literal["study", "sweep", "fork", "copy"]

# The last stage a model of each kind builds alone; a kind without a row is built by its studies.
BUILD_UPTO: Mapping[ModelKind, str] = {"molecular": "protonation", "continuum": "mesh"}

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
        if own_outline(_body(folder.path("continuum", continuum))) is None:
            molecular = self.molecular_for(continuum)
            if molecular is not None:
                models["molecular"] = str(folder.path("molecular", molecular).resolve())
        document = {"schema": SCHEMA, "name": name, "models": models}
        return Case.loads(
            _text(document),
            base=folder.path("physics", name).parent,
            source=f"<physics model {name} over continuum model {continuum}>",
        )

    def choose_physics(self, name: str, model: str) -> dict[str, FieldValue | None]:
        """Set physics model ``name``'s registered model, and every value it must change with it.

        Each switch the model does not honour takes the first value it honours, and each value
        it refuses is removed: a leaf it does not read set away from its default, the solid
        permittivities where it carries no solid, and a wall charge where it takes none. All are
        written at once; nothing is written if refused.

        Returns
        -------
        dict
            Each changed path's earlier value, None where it was unset; :meth:`set_value` with
            each restores the model.

        Raises
        ------
        UnknownNameError
            If no model is registered as ``model``.
        CaseValidationError
            If the edited model is refused.
        """
        declared = declaration(model)
        body = _body(self._folder.path("physics", name))
        own = dict(leaves(body))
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
        earlier: dict[str, FieldValue | None] = {}
        for path, value in wanted.items():
            if own.get(path) == value:
                continue
            earlier[path] = own.get(path)
            if value is None:
                _delete(body, path)
            else:
                _put(body, path, value)
        if earlier:
            self._checked_write("physics", name, body)
        return earlier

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
        self._folder.write()

    def layers(self, name: str) -> list[Layer]:
        """Return the layers molecular model ``name`` is drawn in: its own, else one cartoon."""
        return list(self._folder.file.layers.get(name, [Layer()]))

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
        self._folder.write()

    def new(self, kind: ModelKind, name: str) -> Path:
        """Create a model that holds no value yet and exposes its kind's list; return its file.

        Raises
        ------
        ProjectError
            If the name is not an item name or the project holds a model of it.
        """
        self._folder.free_name(kind, name)
        exposes = [{"name": label, "path": path} for label, path in EXPOSED[kind]]
        location = self._folder.write_item(
            kind, name, {"schema": SCHEMAS[kind], "name": name, "exposes": exposes}
        )
        self._folder.write()
        return location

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
        folder.write()
        source.unlink()
        return target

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
        namings = self._namings((kind,))
        users = self._users(namings, kind, name)
        found: set[str] = set()
        for one in (users, *(self._users(namings, kind, fork) for fork in users.forks)):
            found.update(one.studies, one.sweeps)
        return tuple(study for study in self._folder.names("study") if study in found)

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

        Raises
        ------
        ProjectError
            If another kind of model owns the path, the model sets no such value to remove, or
            the value is one a linked variant reads from its parent or leaves to its variants.
        CaseValidationError
            If the edited model is refused, or its values no longer form a case.
        """
        self.set_values(kind, name, {path: value})

    def set_values(self, kind: ModelKind, name: str, values: Mapping[str, FieldValue]) -> None:
        """Set several values of a model in one write, ``None`` removing one; all or none.

        Each value is checked as :meth:`set_value` checks it, and the model is checked once
        with every value in place, so a pair that forms a case only together, such as a first
        structure file and its point group, is written as one edit.

        Raises
        ------
        ProjectError
            If another kind of model owns a path, the model sets no such value to remove, or
            a value is one a linked variant reads from its parent or leaves to its variants.
        CaseValidationError
            If the edited model is refused, or its values no longer form a case.
        """
        body = _body(self._folder.path(kind, name))
        children = self._linked_variants(kind, name)
        for path, value in values.items():
            if owner_of(path) != kind:
                raise ProjectError(
                    f"{path} belongs to {_holder(owner_of(path))}, not to the {kind} model "
                    f"{name!r}.",
                    case_paths=(path,),
                )
            if _linked(body) and path != VARIANT_PATH:
                raise ProjectError(
                    f"{kind} {name!r} is a linked variant of {body['variant_of']['model']} and "
                    f"reads {path} from it. Set the value there, or save the variant as a full "
                    "copy.",
                    case_paths=(path,),
                )
            if children and path == VARIANT_PATH:
                raise ProjectError(
                    f"{kind} {name!r} is the parent of the linked variant {children[0]!r}. The "
                    f"variant holds its own {VARIANT_PATH}. Edit the variant.",
                    case_paths=(VARIANT_PATH,),
                )
            if value is None:
                if not _delete(body, path):
                    raise ProjectError(f"{kind} {name!r} sets no {path}.", case_paths=(path,))
            else:
                _put(body, path, value)
        self._checked_write(kind, name, body)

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
            If the path is not a numeric value of this kind of model, or the range is refused.
        """
        location = self._folder.path(kind, name)
        body = _body(location)
        listed = body.get("exposes")
        if not isinstance(listed, list) and _linked(body):
            # A linked variant without a list of its own exposes its parent's, as a study reads it.
            listed = _body(location.parent / str(body["variant_of"].get("model"))).get("exposes")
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

    def save_variant(
        self,
        parent: str,
        name: str,
        edits: list[dict[str, Any]],
        *,
        copy: bool = False,
    ) -> Path:
        """Save a molecular model with residue edits as a variant of ``parent``; return its file.

        A linked variant holds only ``edits`` and reads every other value from its parent, so a
        change to the parent reaches it. With ``copy`` the variant holds every value itself.

        Parameters
        ----------
        edits
            The whole ``charge.edits`` list of the variant, as a model file writes it.

        Raises
        ------
        ProjectError
            If the name is taken or is not an item name, or a linked variant is asked of a
            parent that is itself a variant or holds edits.
        CaseValidationError
            If the variant is refused, or its values form no case; nothing is written.
        """
        kind: ModelKind = "molecular"
        folder = self._folder
        folder.free_name(kind, name)
        if parent not in folder.names(kind):
            raise ProjectError(f"The project holds no {kind} {parent!r}.")
        source = read_model_file(kind, folder.path(kind, parent), rebase=False)
        head: dict[str, Any] = {"schema": SCHEMAS[kind], "name": name}
        link = {"model": f"{parent}.yaml", "linked": not copy}
        body: dict[str, Any]
        if copy:
            exposes = _body(folder.path(kind, parent)).get("exposes")
            if exposes is not None:
                head["exposes"] = exposes
            body = {**head, "variant_of": link, **_copied(source.body)}
        else:
            if source.variant_of is not None or source.body.get("charge", {}).get("edits"):
                raise ProjectError(
                    f"{kind} {parent!r} is itself a variant or holds {VARIANT_PATH}. A linked "
                    "variant follows an unedited model. Save a full copy instead.",
                    case_paths=(VARIANT_PATH,),
                )
            body = {**head, "variant_of": link}
        _put(body, VARIANT_PATH, _copied(edits))
        location = self._checked_write(kind, name, body)
        folder.write()
        return location

    def derive(
        self,
        kind: ModelKind,
        parent: str,
        name: str,
        values: Mapping[str, FieldValue | None],
    ) -> Path:
        """Save a copy of ``parent`` with values set or removed as a new model; return its file.

        The copy holds the parent's own values and exposed list. Each entry of ``values`` sets
        its path, or with ``None`` removes it where the parent sets it.

        Raises
        ------
        ProjectError
            If the name is taken or is not an item name, the project holds no such parent, or
            another kind of model owns one of the paths.
        CaseValidationError
            If the derived model is refused: a molecular model whose values form no case, or a
            continuum model one of whose values is refused alone; nothing is written.
        """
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
        exposes = _body(location).get("exposes")
        if exposes is not None:
            body["exposes"] = exposes
        body.update(_copied(read_model_file(kind, location, rebase=False).body))
        for path, value in values.items():
            if value is None:
                _delete(body, path)
            else:
                _put(body, path, _copied(value))
        written = self._checked_write(kind, name, body)
        folder.write()
        return written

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

    def _linked_variants(self, kind: ModelKind, name: str) -> list[str]:
        found: list[str] = []
        for other in self._folder.names(kind):
            location = self._folder.path(kind, other)
            if other == name or not location.is_file():
                continue
            body = _body(location)
            if _linked(body) and body["variant_of"].get("model") == f"{name}.yaml":
                found.append(other)
        return found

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
            sweep = folder.root / SWEEPS_FOLDER / f"{study}{_SWEEP_SUFFIX}"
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
        folder.write()
        for kind, name in listed:
            folder.path(kind, name).unlink(missing_ok=True)

    def _checked_write(self, kind: ModelKind, name: str, body: Mapping[str, Any]) -> Path:
        # Staged beside the item, where a linked variant finds its parent, and moved into place
        # only once it reads as a model and, for a kind built alone, as a case.
        location = self._folder.path(kind, name)
        location.parent.mkdir(parents=True, exist_ok=True)
        if body.get("schema") in EARLIER_MODEL_SCHEMAS.get(kind, ()):
            # Written under the identifier whose keys it may now hold.
            body = {**body, "schema": SCHEMAS[kind]}
        staged = location.with_name(f".{location.name}.staged")
        staged.write_text(_text(body), encoding="utf-8")
        try:
            read_model_file(kind, staged, rebase=False)
            # A continuum model is checked by its values alone: its build reads a molecular
            # model, whose own refusal is no reason to refuse this edit.
            if kind == "molecular":
                self._build_case(kind, name, staged)
            else:
                for path, value in leaves(read_model_file(kind, staged, rebase=False).body):
                    _check_leaf(path, value, location)
            staged.replace(location)
        finally:
            staged.unlink(missing_ok=True)
        names = self._folder.names(kind)
        if name not in names:
            names.append(name)
        return location


def own_outline(body: Mapping[str, Any]) -> str | None:
    """Return the value of :data:`OWN_OUTLINE` a continuum model's body sets, or None."""
    return next((path for path in OWN_OUTLINE if _holds(body, path)), None)


def _read(location: Path) -> dict[str, Any]:
    try:
        return _body(location)
    except yaml.YAMLError:
        raise ProjectError(
            f"{location.name} cannot be read as YAML, so whether it names the model is unknown. "
            "Repair the file first.",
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
        for assignment in assignments if isinstance(assignments, list) else []:
            if isinstance(assignment, dict) and isinstance(assignment.get(path), str):
                found.append((assignment, path))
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
