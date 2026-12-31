"""The cases a model is shown in, its registered model, its pairing and its layers."""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path
from typing import Any

from pydantic_core import to_jsonable_python

from nanopnp.api.case import Case
from nanopnp.api.project.folder import (
    ProjectError,
    ProjectFolder,
    _body,
    _changing,
    _delete,
    _holds,
    _linked,
    _text,
)
from nanopnp.api.project.models.helpers import _build_layer, own_outline
from nanopnp.api.project.models.read import _ModelRead
from nanopnp.api.project.models.writing import _ModelWriting
from nanopnp.core.errors import InvalidValueError
from nanopnp.io.case import SCHEMA, FieldValue
from nanopnp.io.case_paths import read_default, schema_default
from nanopnp.io.defaults import VALIDATED_CORRECTIONS
from nanopnp.io.models import (
    EXPOSED,
    SCHEMAS,
    ModelKind,
    _put,
    leaves,
    merge_layers,
    owner_of,
    read_model_file,
)
from nanopnp.io.project import MAX_LAYERS, Layer
from nanopnp.io.switches import SWITCHES
from nanopnp.physics.registry import declaration


class _ModelCases:
    def __init__(self, folder: ProjectFolder, reads: _ModelRead, writing: _ModelWriting) -> None:
        self._folder = folder
        self._reads = reads
        self._writing = writing

    def build_case(self, kind: ModelKind, name: str) -> Case:
        return self._reads._build_case(kind, name, self._folder.path(kind, name))

    def charge_case(self, name: str) -> Case:
        location = self._folder.path("continuum", name)
        body = read_model_file("continuum", location).body
        if _holds(body, "geometry.pore") or _holds(body, "inputs.mesh"):
            raise ProjectError(
                f"Continuum model {name} draws its own pore. It deposits no molecule's charge."
            )
        molecular = self._reads.molecular_for(name)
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

    def physics_case(self, name: str, study: str | None = None) -> Case:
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
        continuum = self._reads._shown_continuum()
        models = {"continuum": str(folder.path("continuum", continuum).resolve()), "physics": model}
        shown = read_model_file("continuum", folder.path("continuum", continuum))
        if own_outline(shown.body) is None:
            molecular = self._reads.molecular_for(continuum)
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
        declared = declaration(model)
        location = self._folder.path("physics", name)
        held = _body(location)
        own = dict(leaves(read_model_file("physics", location, rebase=False).body))
        wanted: dict[str, FieldValue | None] = {"physics.model": model}
        dropped: dict[str, FieldValue | None] = {}
        for path, value in own.items():
            if path in declared.unread:
                has_default, default = schema_default(path)
                if has_default and value != default:
                    dropped[path] = None
        for record in SWITCHES:
            path = record.path
            honoured = declared.switches[record.name]
            # What the model reads unset, beside the values that are set for it above and without
            # those that it does not read.
            _, unset = read_default(path, {**own, **dropped, **wanted}.get)
            value = unset if own.get(path) is None else own[path]
            if value not in honoured:
                wanted[path] = None if honoured[0] == unset else honoured[0]
        wanted.update(dropped)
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
            self._writing.set_values("physics", name, changed, defaults=defaults)
        return earlier

    @_changing
    def set_built_with(self, name: str, molecular: str | None) -> None:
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
        return list(self._folder.file.layers.get(name, [Layer()]))

    @_changing
    def set_layers(self, name: str, layers: Sequence[Layer] | None) -> None:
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
        self._folder.free_name(kind, name)
        exposes = [{"name": label, "path": path} for label, path in EXPOSED[kind]]
        body: dict[str, Any] = {"schema": SCHEMAS[kind], "name": name, "exposes": exposes}
        if kind == "physics":
            for path, value in VALIDATED_CORRECTIONS.items():
                _put(body, path, value)
        return self._folder.write_item(kind, name, body)
