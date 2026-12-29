"""A study file: what it declares, how it is checked, and its base case pinned to its files."""

from __future__ import annotations

import hashlib
from collections.abc import Collection, Mapping, Sequence
from pathlib import Path
from typing import Final, Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

from nanopnp.core.documents import load_yaml
from nanopnp.core.errors import InvalidValueError, listed
from nanopnp.io.case import CaseDocument, FieldValue, render_problems, validate_mapping
from nanopnp.physics.registry import TERMS_PATH
from nanopnp.pipeline.case import resolve
from nanopnp.pipeline.checks import PROTONATION_KEYS

STUDY_SCHEMA: Final = "nanopnp/explainer/v0.1"

Group = Literal["presets", "each switch off"]
Part = Literal["equations", "currents", "shares", "maps", "profile", "curve", "table"]


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True)


class TermSwitch(_Strict):
    """A term that the study takes into the model's list of terms and out of it."""

    term: str


class StudyAxis(_Strict):
    """One axis of the study: the values of one case path, or a list of assignments.

    Parameters
    ----------
    start
        The value that is solved first and from which the others are reached; None takes the
        value of least magnitude, such as a bias of zero.
    """

    path: str | None = None
    values: list[FieldValue] | None = Field(default=None, min_length=1)
    start: FieldValue = None
    assignments: list[dict[str, FieldValue]] | None = Field(default=None, min_length=1)

    @model_validator(mode="after")
    def _one_form(self) -> StudyAxis:
        if (self.path is None) != (self.values is None) or (
            (self.values is None) == (self.assignments is None)
        ):
            raise ValueError("An axis gives path: with values:, or assignments: alone.")
        if self.start is not None and self.start not in (self.values or ()):
            raise ValueError(f"The axis starts at {self.start}, which is none of its values.")
        return self

    def points(self) -> tuple[Mapping[str, FieldValue], ...]:
        """Return the assignments of each of the axis's points, in order."""
        if self.assignments is not None:
            return tuple(self.assignments)
        return tuple({str(self.path): value} for value in self.values or ())

    def first(self) -> int:
        """Return the index of the point that is solved first."""
        if self.start is not None and self.values is not None:
            return self.values.index(self.start)
        return _nearest(self.points())


class Coupling(_Strict):
    """A switch that takes others off with it, and why.

    Turning ``switch`` off turns each of ``takes`` off, and turning one of those back on turns
    ``switch`` back on, so no state has ``switch`` off and one of ``takes`` on.
    """

    switch: str
    takes: list[str] = Field(min_length=1)
    why: str = Field(min_length=1)


class Claim(_Strict):
    """A group of states that depends on fewer switches than the study has, and why."""

    when: dict[str, bool] = Field(min_length=1)
    depends_on: list[str] = Field(default_factory=list)
    sample: int = Field(ge=1)
    why: str = Field(min_length=1)


class Preset(_Strict):
    """A named setting of the switches: every one on, except those it names."""

    corrections: Literal["none"] | None = None
    without: list[str] = Field(default_factory=list)


class MeshCheck(_Strict):
    """A second mesh of the same pore, and the states solved on it as well."""

    set: dict[str, FieldValue] = Field(min_length=1)
    of: list[Group | dict[str, FieldValue]] = Field(min_length=1)


class MapField(_Strict):
    """A field on the maps, with how its bytes are spaced and the range of its colours.

    Parameters
    ----------
    field
        ``concentrations``, ``potential``, ``velocity``, or the key of any other solved field.
    scale
        None takes the field's own: even steps, of the logarithm for a concentration and of the
        signed square root for a velocity.
    limits
        None takes what the presets span.
    """

    field: str
    scale: Literal["linear", "log", "signed"] | None = None
    limits: tuple[float, float] | None = None


class Grid(_Strict):
    """The points of the maps: a regular grid from the axis outwards, in nm."""

    step_nm: float = Field(gt=0.0)
    r_max_nm: float = Field(gt=0.0)
    z_nm: tuple[float, float]

    @model_validator(mode="after")
    def _upwards(self) -> Grid:
        if not self.z_nm[0] < self.z_nm[1]:
            raise ValueError("The grid's z_nm must increase.")
        return self

    def steps(self) -> tuple[int, int]:
        """Return the number of points in r and in z."""
        low, high = self.z_nm
        return round(self.r_max_nm / self.step_nm) + 1, round((high - low) / self.step_nm) + 1


class Study(_Strict):
    """One explainer as its file declares it.

    Parameters
    ----------
    base
        The case every state is a setting of, beside the study's file.
    switches
        What a reader turns off and on: case paths, and terms of the model's list.
    axes
        What else the states vary. A computation is divided at the points of the first.
    budget
        The most states solved at one point of the axes.
    confirm
        The states solved again to compare the program with the stored data: named groups, at the
        ends of the axes, or points of the axes with every switch on.
    """

    schema_: Literal["nanopnp/explainer/v0.1"] = Field(alias="schema")
    name: str = Field(pattern=r"^[a-z][a-z0-9-]*$")
    base: Path
    switches: list[str | TermSwitch] = Field(default_factory=list, max_length=14)
    axes: list[StudyAxis] = Field(default_factory=list)
    couplings: list[Coupling] = Field(default_factory=list)
    claims: list[Claim] = Field(default_factory=list)
    budget: int = Field(ge=1)
    confirm: list[Group | dict[str, FieldValue]] = Field(min_length=1)
    presets: dict[str, Literal["all"] | Preset] = Field(min_length=1)
    mesh_check: MeshCheck
    fields: list[str | MapField] = Field(min_length=1)
    grid: Grid
    page: list[Part] = Field(min_length=1)
    _source: Path = Path()
    _digest: str = ""

    @property
    def source(self) -> Path:
        """The file the study was read from."""
        return self._source

    @property
    def digest(self) -> str:
        """The SHA-256 of the study's file and of its base case's, as they were read."""
        return self._digest

    @property
    def keys(self) -> tuple[str, ...]:
        """The switches by the name that the study's other keys use: a path, or a term."""
        return tuple(each if isinstance(each, str) else each.term for each in self.switches)

    @property
    def terms(self) -> tuple[str, ...]:
        """The terms the study switches in the model's list."""
        return tuple(each.term for each in self.switches if isinstance(each, TermSwitch))

    @property
    def paths(self) -> tuple[str, ...]:
        """The case paths the study switches."""
        return tuple(each for each in self.switches if isinstance(each, str))

    def closed(self, off: Collection[str]) -> frozenset[str]:
        """Return the switches that are off where those of ``off`` are, by the couplings."""
        found = set(off)
        while (
            more := {key for each in self.couplings if each.switch in found for key in each.takes}
            - found
        ):
            found |= more
        return frozenset(found)

    def base_path(self) -> Path:
        """Return the base case's file."""
        return (self._source.parent / self.base).resolve()

    @model_validator(mode="after")
    def _names_are_switches(self) -> Study:
        keys = self.keys
        twice = sorted({key for key in keys if keys.count(key) > 1})
        if twice:
            raise ValueError(f"The study names the switch {listed(twice)} more than once.")
        named = {
            "couplings": [key for each in self.couplings for key in (each.switch, *each.takes)],
            "claims": [key for each in self.claims for key in (*each.when, *each.depends_on)],
            "presets": [
                key
                for each in self.presets.values()
                if isinstance(each, Preset)
                for key in each.without
            ],
        }
        for where, used in named.items():
            unknown = sorted(set(used) - set(keys))
            if unknown:
                raise ValueError(f"{where} names {listed(unknown)}, which is no switch of it.")
        itself = sorted(each.switch for each in self.couplings if each.switch in each.takes)
        if itself:
            raise ValueError(f"The switch {listed(itself)} takes itself off in couplings.")
        varied = {path for axis in self.axes for point in axis.points() for path in point}
        both = sorted(varied & {*keys, TERMS_PATH})
        if both:
            raise ValueError(f"The study sets {listed(both)} in two places.")
        return self


def load_study(path: str | Path) -> Study:
    """Read a study's file strictly.

    Raises
    ------
    InvalidValueError
        The file is no study; the message names each key that is wrong.
    """
    source = Path(path).resolve()
    held = source.read_bytes()
    try:
        study = Study.model_validate(load_yaml(held.decode("utf-8")))
    except ValidationError as error:
        raise InvalidValueError(render_problems(str(path), error)) from None
    study._source = source
    # Each by its own digest, so that no text can move from one file to the other unseen.
    parts = (held, study.base_path().read_bytes())
    digests = "\n".join(hashlib.sha256(each).hexdigest() for each in parts)
    study._digest = hashlib.sha256(digests.encode("ascii")).hexdigest()
    return study


def pinned(base: CaseDocument, mesh: Path, pqr: Path | None = None) -> CaseDocument:
    """Return the case that the states are solved from: ``base`` on a mesh and atoms made before.

    Parameters
    ----------
    mesh, pqr
        The exported mesh and, for a pore built from a structure, the protonated atoms.

    Raises
    ------
    CaseValidationError
        ``base`` sets a key that the program does not take beside these inputs; the message
        names it.
    """
    body = base.model_dump(by_alias=True, mode="json", exclude_unset=True)
    for section in ("structure", "geometry"):
        body.pop(section, None)
    body.get("numerics", {}).pop("mesh", None)
    if pqr is not None:
        charge = body.get("charge") or {}
        for key in PROTONATION_KEYS:
            charge.pop(key, None)
        if not charge:
            body.pop("charge", None)
    inputs = {key: held for key, held in (body.get("inputs") or {}).items() if held is not None}
    inputs["mesh"] = {"path": str(mesh), "format": "msh"}
    if pqr is not None:
        inputs["pqr"] = {"path": str(pqr), "format": "pqr"}
    body["inputs"] = inputs
    found = validate_mapping(body, f"<{base.name}, pinned>")
    resolve(found, base=Path(mesh).parent)
    return found


def _nearest(points: Sequence[Mapping[str, FieldValue]]) -> int:
    # A solve is easiest from the least value of one number, such as a bias of zero.
    values = [next(iter(point.values())) for point in points if len(point) == 1]
    if len(values) != len(points) or not all(isinstance(each, float | int) for each in values):
        return 0
    return min(range(len(values)), key=lambda index: abs(values[index]))
