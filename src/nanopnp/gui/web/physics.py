"""A physics model in the workbench: the study it is shown in, and the case it runs there."""

from __future__ import annotations

from dataclasses import dataclass, replace
from pathlib import Path
from typing import TYPE_CHECKING, Any, ClassVar

import yaml
from pydantic import ValidationError

from nanopnp.core.errors import Refusal, refusal_of
from nanopnp.gui.web.builds import REFUSED, BuiltModel, StageState, relative
from nanopnp.io import case as schema
from nanopnp.io.case_paths import UnknownCasePathError, schema_default
from nanopnp.io.models import ModelKind, leaves, owner_of
from nanopnp.pipeline.case import block_electrolyte, resolve
from nanopnp.pipeline.run import keyed_walk

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.api.case import Case
    from nanopnp.io.artefact import Artefact
    from nanopnp.io.resolved import ResolvedCase
    from nanopnp.materials.electrolyte import Electrolyte

__all__ = ["PhysicsModel"]


@dataclass
class PhysicsModel(BuiltModel):
    """One physics model of a project, shown inside a study: it builds nothing alone.

    Parameters
    ----------
    shown_in
        The study the window shows the model in, or None for the one ``within`` picks.
    """

    shown_in: str | None = None

    kind: ClassVar[ModelKind] = "physics"
    stages: ClassVar[tuple[str, ...]] = ()

    def within(self) -> str | None:
        """Return the study the model is shown in, or None where the project holds no study.

        It is ``shown_in`` while that names a study; else the first study that names this
        model; else the project's first study.
        """
        return self._once("within", self._within)

    def _within(self) -> str | None:
        studies = self.project.items("study")
        if self.shown_in in studies:
            return self.shown_in
        own = next((study for study in studies if self.names_this(study)), None)
        return own if own is not None else (studies[0] if studies else None)

    def names_this(self, study: str) -> bool:
        """Return whether a study's own physics model is this one, so it runs with it."""
        location = self.project.path("study", study)
        named = _read(location).get("models")
        physics = named.get("physics") if isinstance(named, dict) else None
        target = self.project.path(self.kind, self.name).resolve()
        return isinstance(physics, str) and (location.parent / physics).resolve() == target

    def _built_case(self) -> Case | Refusal:
        study = self.within()
        try:
            case = self.project.models.physics_case(self.name, study)
            # A study refuses a model its own values cannot run with once it resolves, and its
            # stages' checks, such as a mesh's solids against the permittivities, once it keys.
            resolved = resolve(case, base=case.source.base)
            keyed_walk(resolved, store=self.project.session().store, planned=set())
        except REFUSED as error:
            # The case's own label, such as "<study S with physics model P>", names what the
            # study's place says.
            said = relative(refusal_of(error), self.project.root)
            file = None if said.file is not None and said.file.startswith("<") else said.file
            place = None if study is None else f"In study {study}"
            return replace(said, file=": ".join(part for part in (place, file) if part) or None)
        return case

    def resolved(self) -> ResolvedCase | None:
        """Return the shown case resolved, or None where it does not resolve."""
        return self._once("resolved", self._resolved)

    def _resolved(self) -> ResolvedCase | None:
        # The shown case as it resolves, though a later stage's check, such as the mesh's
        # solids, refuses it: what it holds is shown beside the refusal.
        try:
            case = self.project.models.physics_case(self.name, self.within())
            return resolve(case, base=case.source.base)
        except REFUSED:
            return None

    def own_electrolyte(self) -> Electrolyte | None:
        """Return the electrolyte the model's own block gives, its salt aside, or None.

        A model that sets no salt forms no case, yet its corrections are its own: they are
        resolved at a stand-in salt, which only the curves against the wall's distance read.
        """
        block = self._once("body", self.body).get("electrolyte")
        if not isinstance(block, dict):
            return None
        try:
            given = schema.Electrolyte.model_validate({"concentration_M": 1.0, **block})
            base = self.project.path(self.kind, self.name).parent
            return block_electrolyte(given, base)
        except (*REFUSED, ValidationError):
            return None

    def refused_path(self, refusal: Refusal) -> str | None:
        """Return the case path a refusal is about: a value the model's choice refuses, else any."""
        own = [path for path in refusal.case_paths if self.owns(path)]
        # A refusal of the model's switch names the model and the switch: the switch is the
        # field to change, as Undo or another model is the other way out. A value of another
        # model is named where it is held.
        return next((path for path in own if path != "physics.model"), None) or next(
            iter((*own, *refusal.case_paths)), None
        )

    def study_values(self) -> dict[str, Any]:
        """Return the shown study's own values of the model's keys, which the shown case leaves out.

        Each is keyed by its dotted leaf path, as the study's file writes it.
        """
        return dict(self._once("study_values", self._study_values))

    def _study_values(self) -> dict[str, Any]:
        study = self.within()
        if study is None:
            return {}
        body = _read(self.project.path("study", study))
        return {path: value for path, value in leaves(body) if owner_of(path) == self.kind}

    def shown(self, path: str) -> Any:  # noqa: ANN401 - whatever the field holds
        """Return the value the model gives a path: its own, else the schema's default, or None."""
        cursor: Any = self._once("body", self.body)
        for part in path.split("."):
            if not isinstance(cursor, dict) or part not in cursor:
                cursor = None
                break
            cursor = cursor[part]
        if cursor is not None:
            return cursor
        try:
            has_default, default = schema_default(path)
        except UnknownCasePathError:
            return None
        return default if has_default else None

    def walked(self) -> tuple[str, ...]:
        """Return no stage: a physics model is built by the studies that name it."""
        return ()

    def artefacts(self) -> dict[str, Artefact]:
        """Return nothing: no stage is the physics model's alone."""
        return {}

    def states(self) -> dict[str, StageState]:
        """Return no stage's state: the suite builds nothing."""
        return {}


def _read(location: Path) -> dict[str, Any]:
    try:
        raw = yaml.safe_load(location.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError):
        return {}
    return raw if isinstance(raw, dict) else {}
