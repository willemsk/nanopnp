"""What names each model of a project, and the case each builds alone."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from nanopnp.api.case import Case
from nanopnp.api.project.folder import ProjectError, ProjectFolder, _body, _holds, _text
from nanopnp.api.project.models.helpers import (
    _build_layer,
    _own_layer,
    _read,
    _sweep_names,
    own_outline,
)
from nanopnp.api.project.models.records import ModelUsers, _Naming, _Role
from nanopnp.io.case import SCHEMA
from nanopnp.io.models import MODEL_KINDS, ModelKind, merge_layers, read_model_file

# The last stage a model of each kind builds alone; a kind without a row is built by its studies.
BUILD_UPTO: Mapping[ModelKind, str] = {"molecular": "protonation", "continuum": "mesh"}


class _ModelRead:
    def __init__(self, folder: ProjectFolder) -> None:
        self._folder = folder

    def molecular_for(self, name: str) -> str | None:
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

    def _reaching(self, namings: Sequence[_Naming], kind: ModelKind, name: str) -> tuple[str, ...]:
        users = self._users(namings, kind, name)
        found: set[str] = set()
        for one in (users, *(self._users(namings, kind, fork) for fork in users.forks)):
            found.update(one.studies, one.sweeps)
        return tuple(study for study in self._folder.names("study") if study in found)

    def _layers_over(
        self, kind: ModelKind, name: str, layer: Mapping[str, Any], forks: Sequence[str]
    ) -> dict[tuple[ModelKind, str], Mapping[str, Any]]:
        # The model's layer, and with it each fork's as the fork's file now holds its own values.
        found: dict[tuple[ModelKind, str], Mapping[str, Any]] = {(kind, name): layer}
        for fork in forks:
            beside = self._folder.path(kind, fork)
            held = _body(beside)
            found[kind, fork] = merge_layers([layer, _own_layer(held, beside)])
        return found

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
