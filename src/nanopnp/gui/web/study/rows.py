"""A study's values and who sets each, its physics, and the pairing its charge map asks for."""

from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Literal

import yaml

from nanopnp.api.project.studies import StudyValue
from nanopnp.core.errors import NanopnpError
from nanopnp.gui.web.library import composition_words
from nanopnp.gui.web.screens import SUITES
from nanopnp.gui.web.study.model import PHYSICS_SHOWN, StudyModel
from nanopnp.gui.web.study.sweeps import default_of, models, sets
from nanopnp.io.case_paths import UnknownCasePathError, value_at
from nanopnp.io.models import METADATA_KEYS

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.api.case import Case


def physics_rows(model: StudyModel) -> list[tuple[str, str, object, str]] | None:
    """Return the physics a run uses: each path, its name, its value and who sets it in words.

    None where the study forms no case. A study's override is said with the outlined diamond.
    """
    case = model.case()
    if case is None:
        return None
    rows: list[tuple[str, str, object, str]] = []
    for path, label in PHYSICS_SHOWN:
        try:
            value = value_at(case, path)
        except UnknownCasePathError:
            continue
        rows.append((path, label, value, owner_of(model, case, path)))
    composed = composition_words(case.physics.model, case.physics.terms)
    if composed:
        # Under the model it composes, the first row.
        owner = owner_of(model, case, "physics.terms")
        rows.insert(1, ("physics.terms", "Terms", "; ".join(composed), owner))
    return rows


def owner_of(model: StudyModel, case: Case, path: str) -> str:
    """Return who sets a case path in words: the study, a model by kind and name, or the default.

    A study's override is said with the outlined diamond. A list's member is set by whoever sets
    its list.
    """
    kept = path.split(".")
    while kept and any(part.isdigit() for part in kept):
        kept.pop()
    owned = ".".join(kept)
    if owned in case.overrides:
        return "\u25c7 the study"
    if sets(model.body(), owned):
        return "the study"
    record = case.models_record
    files = () if record is None else record.files
    return next(
        (f"{file.kind} model {file.name}" for file in files if sets(file.body, owned)), "default"
    )


def case_rows(model: StudyModel, case: Case, *, whole: bool) -> list[tuple[str, object, str]]:
    """Return each leaf of the case the study runs: its path, its value and who sets it.

    The values the files set, or with ``whole`` every value, each default among them; a list's
    members are leaves of their own, by their index.
    """
    loaded = yaml.safe_load(case.dumps(set_only=not whole))
    rows: list[tuple[str, object, str]] = []

    def walk(node: object, at: str) -> None:
        if isinstance(node, Mapping) and node:
            for key, each in node.items():
                walk(each, f"{at}.{key}" if at else str(key))
        elif isinstance(node, list) and node and any(isinstance(each, Mapping) for each in node):
            for index, each in enumerate(node):
                walk(each, f"{at}.{index}")
        elif at.split(".", 1)[0] not in METADATA_KEYS:
            rows.append((at, node, owner_of(model, case, at)))

    walk(loaded if isinstance(loaded, Mapping) else {}, "")
    return rows


def value_mark(value: StudyValue) -> Literal["value", "override"] | None:
    """Return a value's changed mark: an override of a model's, a value away from its default."""
    default = default_of(value.path)
    if value.own:
        return "value" if value.kind == "study" else "override"
    if value.model is not None and default is not None and value.model != default:
        return "value"
    return None


# -- the study's parts ------------------------------------------------------------------------


def first_tool(suite: str) -> str:
    """Return the id of a suite's first tool, which an item opened alone shows."""
    return f"{suite}:{next(each for each in SUITES if each.id == suite).tools[0].id}"


def _pairing(model: StudyModel) -> tuple[str | None, str | None, bool]:
    named = models(model)
    continuum, molecular = named.get("continuum"), named.get("molecular")
    if continuum is None or molecular is None:
        return continuum, molecular, False
    try:
        differs = model.project.models.molecular_for(continuum) != molecular
    except (NanopnpError, ValueError):
        differs = False
    return continuum, molecular, differs


def pair_question(model: StudyModel) -> str:
    """Return what *Charge map* asks before it pairs a study's two models anew; empty for none."""
    continuum, molecular, differs = _pairing(model)
    if not differs:
        return ""
    return (
        f"The continuum model {continuum} is built over another molecular model. To show its "
        f"charge map for this study, it will be paired with {molecular} and stay paired with it."
    )


def pair_charge_map(model: StudyModel, *, pair: bool = True) -> str | None:
    """Pair the study's continuum model with its molecular model, as its charge map is shown over.

    Return the continuum model, or None where the study names none. With ``pair`` false the
    pairing is read and nothing is written.

    Raises
    ------
    NanopnpError, ValueError
        If the continuum model's pairing cannot be read or written.
    """
    named = models(model)
    continuum, molecular = named.get("continuum"), named.get("molecular")
    if continuum is None or molecular is None:
        return continuum
    # The map's question is drawn quietly; the cell pressed says why the pairing is not read.
    if model.project.models.molecular_for(continuum) != molecular and pair:
        model.project.models.set_built_with(continuum, molecular)
    return continuum
