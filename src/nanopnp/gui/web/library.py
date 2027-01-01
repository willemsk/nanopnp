"""The library of models in words: what each model is, who uses it, and how two of a kind differ."""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from itertools import combinations
from math import gcd
from pathlib import Path
from typing import TYPE_CHECKING, Any

import yaml

from nanopnp.api.project import own_outline
from nanopnp.core.documents import load_yaml
from nanopnp.core.errors import UnknownNameError
from nanopnp.core.errors import listed as listed_words
from nanopnp.core.paths import PRESETS_DIR, library_root, without_root
from nanopnp.gui.web.builds import REFUSED
from nanopnp.gui.web.changes import unit_of
from nanopnp.gui.web.fields import label_of, plain
from nanopnp.io.case_paths import schema_default
from nanopnp.io.models import HEADER_KEYS, MODEL_KINDS, ModelKind, leaves, read_model_file
from nanopnp.io.project import split_item
from nanopnp.physics.registry import composition, declaration

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.api.project import Project
    from nanopnp.api.project.library import LibraryModel, ModelSource
    from nanopnp.gui.web.look import Look

__all__ = [
    "KINDS",
    "NO_STUDY",
    "SOURCES",
    "ListedModel",
    "Listing",
    "composition_words",
    "difference_row",
    "equations_of",
    "free_name",
    "ladder_line",
    "listing",
    "model_file",
    "split_model",
    "steps_without_ladder",
    "terms_of",
    "value_words",
    "what_it_is",
    "words_apart",
]

SOURCES: Mapping[ModelSource, str] = {
    "project": "This project",
    "user": "My library",
    "presets": "Built-in",
}
"""Each source of models as the Library and the chooser call it, in their order."""

KINDS: Mapping[ModelKind, str] = {
    "molecular": "Molecular models",
    "continuum": "Continuum models",
    "physics": "Physics models",
}
"""The heading of each kind of model."""

NO_STUDY = "This project has no study, so no model counts as unused."
"""Why nothing is counted as unused in a project of models alone."""

UNREAD = "The file cannot be loaded"
"""What a model whose file is refused is said to be."""

_LONGEST = 64
_EVERY_FIGURE = 17
_CONCENTRATION = "electrolyte.concentration_M"
_TRANS = "electrolyte.trans_concentration_M"


def model_file(project: Project, source: ModelSource, kind: ModelKind, name: str) -> Path:
    """Return the file of a model of the project, the user's library or the shipped models."""
    if source == "project":
        return project.path(kind, name)
    root = PRESETS_DIR if source == "presets" else library_root()
    return root / "models" / kind / f"{name}.yaml"


def what_it_is(project: Project | None, kind: ModelKind, path: Path, look: Look) -> str:
    """Return one line saying what a model is, written from the values its file holds now.

    ``project`` is the project that holds the model, by which a continuum model names the
    molecular model it is built on; None for a model of another source.

    Raises
    ------
    CaseValidationError
        If the model's file, or that of the model it follows, is refused.
    """
    found = read_model_file(kind, path)
    if found.variant_of is not None and found.variant_of.linked:
        count = _own_values(path)
        return (
            f"linked copy of {Path(found.variant_of.model).stem}, {count} "
            f"{'value' if count == 1 else 'values'} changed"
        )
    if kind == "physics":
        return _physics_line(found.body, look)
    if kind == "continuum":
        alone = project is not None and own_outline(found.body) is None
        built = _built_words(project, path.stem) if project is not None and alone else ""
        return _continuum_line(found.body, built or "no outline yet", look)
    return _molecular_line(found.body, look)


def equations_of(path: Path) -> str:
    """Return the registered name of the equations a physics model's file names, or the default."""
    return str(_read(read_model_file("physics", path).body, "physics.model"))


def terms_of(path: Path) -> list[str] | None:
    """Return the terms a physics model's file names, or None where it takes its model's own."""
    found = _read(read_model_file("physics", path).body, "physics.terms")
    return [str(each) for each in found] if isinstance(found, list) else None


def _own_values(path: Path) -> int:
    body: Any = load_yaml(path.read_text(encoding="utf-8"))
    return sum(1 for _ in leaves({k: v for k, v in body.items() if k not in HEADER_KEYS}))


def _read(body: Mapping[str, Any], path: str) -> Any:  # noqa: ANN401 - whatever the case holds there
    # The body's value at a path, else the schema's default; None where there is neither.
    found: Any = body
    for part in path.split("."):
        if not isinstance(found, Mapping) or part not in found:
            return schema_default(path)[1]
        found = found[part]
    return found


def _equations(name: str) -> str:
    # A registered model's title, else the name itself: a package that is gone titles none.
    try:
        return declaration(name).title or name
    except UnknownNameError:
        return name


def composition_words(model: str, terms: Sequence[str] | None) -> list[str]:
    """Return what a list of terms leaves out of the registered ``model`` and adds to it, in words.

    Nothing without a list, for a list of the model's own terms, and for a model that no package
    registers.
    """
    if terms is None:
        return []
    try:
        left_out, added = composition(model, terms)
    except UnknownNameError:
        return []
    return [
        f"{word} {listed_words(names)}"
        for word, names in (("without", left_out), ("with", added))
        if names
    ]


def _physics_line(body: Mapping[str, Any], look: Look) -> str:
    model = str(_read(body, "physics.model"))
    try:
        unread = declaration(model).unread
    except UnknownNameError:
        unread = frozenset()
    species = (body.get("electrolyte") or {}).get("species")
    terms = _read(body, "physics.terms")
    parts = [
        _equations(model),
        *composition_words(model, terms if isinstance(terms, list) else None),
        _salt(species) if species else "salt not set",
    ]
    cis, trans = (
        None if path in unread else _read(body, path) for path in (_CONCENTRATION, _TRANS)
    )
    if cis is not None:
        amount = _amount(look, cis, "M")
        parts.append(
            amount if trans is None else f"{amount} cis, {_amount(look, trans, 'M')} trans"
        )
    return ", ".join(parts)


def _salt(species: Sequence[Mapping[str, Any]]) -> str:
    # A cation and an anion as their salt's formula, such as NaCl or CaCl₂; other ions listed.
    ions = [(str(each["name"]), int(each["z"])) for each in species]
    cations = [ion for ion in ions if ion[1] > 0]
    anions = [ion for ion in ions if ion[1] < 0]
    if len(ions) != 2 or len(cations) != 1:
        return ", ".join(name for name, _ in ions)
    (cation, plus), (anion, minus) = cations[0], anions[0] if anions else ("", 0)
    if not minus:
        return ", ".join(name for name, _ in ions)
    shared = gcd(plus, -minus)
    return _times(_bare(cation, plus), -minus // shared) + _times(
        _bare(anion, minus), plus // shared
    )


def _bare(name: str, z: int) -> str:
    sign, size = ("+" if z > 0 else "-"), abs(z)
    for charge in (f"{size}{sign}", f"{sign}{size}", sign * size, sign):
        if name.endswith(charge) and name != charge:
            return name.removesuffix(charge)
    return name


def _times(ion: str, count: int) -> str:
    if count == 1:
        return ion
    # An ion of several atoms stands in brackets, as in Mg(NO3)₂.
    held = f"({ion})" if len(re.findall(r"[A-Z]", ion)) > 1 else ion
    return held + str(count).translate(str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉"))


def _built_words(project: Project, name: str) -> str:
    # What a continuum model with no outline of its own is built on; empty for nothing.
    try:
        molecular = project.models.molecular_for(name)
    except REFUSED:
        # Another file, a study's, does not read: that says nothing of this model's own.
        return "molecular model not known"
    return "" if molecular is None else f"built on {molecular}"


def _continuum_line(body: Mapping[str, Any], built: str, look: Look) -> str:
    inputs, pore = body.get("inputs") or {}, (body.get("geometry") or {}).get("pore")
    if pore is not None:
        radius = pore.get("radius_nm")
        size = "" if radius is None else f", {_amount(look, radius, 'nm')}"
        outline = f"own pore, {pore['shape']}{size}"
    elif inputs.get("profile") is not None:
        outline = f"own profile, {_file(inputs['profile'])}"
    elif inputs.get("mesh") is not None:
        outline = f"own mesh, {_file(inputs['mesh'])}"
    else:
        outline = built
    size_nm = _read(body, "numerics.mesh.maxh_nm")
    if size_nm is not None:
        return f"{outline}, mesh {_amount(look, size_nm, 'nm')}"
    return (
        f"{outline}, mesh size \u00d7 {_amount(look, _read(body, 'numerics.mesh.size_scale'), '')}"
    )


def _molecular_line(body: Mapping[str, Any], look: Look) -> str:
    inputs = body.get("inputs") or {}
    source = (body.get("structure") or {}).get("source")
    if source is None:
        return (
            "no structure" if inputs.get("pqr") is None else f"{_file(inputs['pqr'])}, a PQR file"
        )
    if body.get("charge") is None:
        return f"{_file(source)}, no charge"
    return f"{_file(source)}, pH {_amount(look, _read(body, 'charge.ph'), '')}"


def _amount(look: Look, value: object, unit: str) -> str:
    # A number as the scenes write it, in the unit its box holds; an expression as it is typed.
    if isinstance(value, int | float):
        return look.text(value, unit, exact=True)
    return str(value)


def _file(value: object) -> str:
    # The name of an input's file, given alone or as a block that holds its path.
    return Path(str(value["path"] if isinstance(value, Mapping) else value)).name


def value_words(look: Look, path: str, value: object) -> str:
    """Return a model's value in words: a number with its unit, a switch as on or off.

    A file is named without its folder, and a value a model leaves out with no default reads
    "not set".
    """
    if isinstance(value, bool):
        return "on" if value else "off"
    if path == "physics.model":
        return _equations(str(value))
    if isinstance(value, str) and "/" in value:
        return Path(value).name
    return look.words(value, unit_of(path), exact=True)


def words_apart(look: Look, path: str, *values: object) -> list[str]:
    """Return a value two or more models hold in words, unlike ones never in the same words.

    Where two would read alike, a number takes the figures that tell them apart, and a text, as
    the path of a file whose name another folder holds too, is written whole.
    """
    words = [value_words(look, path, value) for value in values]
    for figures in range(look.figures + 1, _EVERY_FIGURE + 1):
        pairs = combinations(zip(words, values, strict=True), 2)
        if not any(one[0] == other[0] and one[1] != other[1] for one, other in pairs):
            break
        finer = replace(look, figures=figures)
        words = [
            value if isinstance(value, str) else value_words(finer, path, value) for value in values
        ]
    return words


def difference_row(look: Look, path: str, *values: object) -> dict[str, Any]:
    """Return a value two models hold apart as a row: its label and each value in words."""
    return {
        "path": path,
        "label": label_of(path),
        "values": words_apart(look, path, *values),
    }


def steps_without_ladder(project: Project, study: str) -> bool:
    """Return whether a study's file turns continuation off for the study itself."""
    try:
        body: Any = load_yaml(project.path("study", study).read_text(encoding="utf-8"))
        return bool(body["numerics"]["continuation"] == "none")
    except (OSError, ValueError, KeyError, TypeError, yaml.YAMLError):
        return False


def ladder_line(study: str, physics: str) -> str:
    """Return the log's line where a study's continuation was turned off for its physics model."""
    return (
        f"turned continuation off for study {study}, because {physics} can only be solved in one "
        "step"
    )


def free_name(project: Project, kind: ModelKind, wanted: str) -> str:
    """Return ``wanted``, cut to a name's length, or its first free ``<name>-2`` onwards."""
    held = set(project.items(kind))
    count, found = 1, wanted[:_LONGEST]
    while found in held:
        count += 1
        ending = f"-{count}"
        found = wanted[: _LONGEST - len(ending)] + ending
    return found


@dataclass(frozen=True)
class ListedModel:
    """One model as the Library's table and the chooser list it.

    Parameters
    ----------
    model
        The library's own record of it.
    what
        The line :func:`what_it_is` writes, or that its file does not load.
    studies
        The studies that use it, itself or by a fork; None where it is not known, and for a
        model of another source.
    used
        Whether the project uses it, None as ``studies``.
    taken
        The project's models taken from it, for a model of another source.
    """

    model: LibraryModel
    what: str
    studies: tuple[str, ...] | None = None
    used: bool | None = None
    taken: tuple[str, ...] = ()

    @property
    def key(self) -> str:
        """The model's name over every source, ``<source>/<kind>/<name>``."""
        return f"{self.model.source}/{self.model.kind}/{self.model.name}"

    @property
    def state(self) -> str:
        """The model's state in words; empty where it has none to say."""
        if self.model.source != "project":
            return "copied" if self.taken else ""
        if self.model.newer:
            return "update offered"
        return "" if self.used is None else "in use" if self.used else "unused"

    @property
    def users(self) -> str:
        """The studies that use the model, by name up to two, else their count."""
        if self.studies is None:
            return ""
        return ", ".join(self.studies) if len(self.studies) < 3 else f"{len(self.studies)} studies"

    @property
    def source(self) -> str:
        """Where the model is kept, and for a copied one where it came from, with the version."""
        words = {"project": "this project", "user": "my library", "presets": "nanopnp"}
        model = self.model
        if model.source != "project":
            return f"{words[model.source]}, version {model.version}"
        if model.origin is None:
            return words["project"]
        return f"this project, from {words[model.origin.library]}, version {model.origin.version}"


@dataclass(frozen=True)
class Listing:
    """Every model the project may use, by source, and what is not known of them.

    Parameters
    ----------
    models
        The models of each source that reads, the project's first, each source's by kind.
    refusals
        Why a source does not read, by source.
    unused
        The project's models nothing uses; None where that is not known or not asked, as in a
        project that holds no study.
    unknown
        Why ``unused`` is None, in words; empty where it is known.
    """

    models: tuple[ListedModel, ...]
    refusals: Mapping[str, str]
    unused: tuple[tuple[ModelKind, str], ...] | None
    unknown: str = ""

    def of(self, node: str) -> tuple[ListedModel, ...]:
        """Return the rows of one source, ``all`` of them, or of a filter of the project's own.

        The filters are ``in-use``, ``unused`` and ``updates``.
        """
        if node == "all":
            return self.models
        if node in SOURCES:
            return tuple(each for each in self.models if each.model.source == node)
        own = self.of("project")
        if node == "updates":
            return tuple(each for each in own if each.model.newer)
        return tuple(each for each in own if each.used is (node == "in-use"))

    def find(self, key: str) -> ListedModel | None:
        """Return the model of a key, ``<source>/<kind>/<name>``, or None."""
        return next((each for each in self.models if each.key == key), None)


def listing(project: Project, look: Look, kind: ModelKind | None = None) -> Listing:
    """Return every model of the project, the user's library and the shipped models, in words.

    Each source is read alone, so that one that is refused leaves the others listed. With
    ``kind`` the models of that kind alone are listed.
    """
    found: dict[ModelSource, tuple[LibraryModel, ...]] = {}
    refusals: dict[str, str] = {}
    for source in SOURCES:
        try:
            found[source] = project.library.models(source)
        except REFUSED as error:
            found[source], refusals[source] = (), plain(str(error), look)
    unused, unknown = _unused(project, look)
    try:
        users = project.models.studies_by_model()
    except REFUSED:
        users = None
    taken: dict[tuple[str, ModelKind, str], list[str]] = {}
    for model in found["project"]:
        if model.origin is not None:
            taken.setdefault((model.origin.library, model.kind, model.origin.name), []).append(
                model.name
            )
    listed = []
    for source, models in found.items():
        for model in models:
            if kind is not None and model.kind != kind:
                continue
            own = source == "project"
            try:
                path = model_file(project, source, model.kind, model.name)
                what = what_it_is(project if own else None, model.kind, path, look)
            except REFUSED:
                what = UNREAD
            listed.append(
                ListedModel(
                    model=model,
                    what=what,
                    studies=users.get((model.kind, model.name)) if own and users else None,
                    used=(model.kind, model.name) not in unused
                    if own and unused is not None
                    else None,
                    taken=tuple(taken.get((source, model.kind, model.name), ())),
                )
            )
    return Listing(tuple(listed), refusals, unused, unknown)


def _unused(project: Project, look: Look) -> tuple[tuple[tuple[ModelKind, str], ...] | None, str]:
    if not project.items("study"):
        return None, NO_STUDY
    try:
        return project.models.unused(), ""
    except REFUSED as error:
        return None, plain(without_root(str(error), project.root), look)


def split_model(item: str) -> tuple[ModelKind, str]:
    """Return the kind and the name of a model's item, ``<kind>/<name>``."""
    kind, name = split_item(item)
    if kind not in MODEL_KINDS:
        raise UnknownNameError(f"{item} is not a model.")
    return kind, name
